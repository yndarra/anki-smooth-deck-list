"""Smooth Deck List — плавный список колод на главном экране Anki.

Что не так в самой Anki:
  • Shift+клик по колоде (выделить, не открывая) и +/− (раскрыть подколоды)
    идут через CollectionOp. После неё Anki перерисовывает ВЕСЬ главный экран:
    заново считает дерево колод с числами в фоне, заново грузит страницу и
    все дополнения на ней (тепловая карта, размеры колод…). Отсюда заметная
    задержка, дёрганье и прыжок прокрутки.
  • Пока страница перегружается, следующие щелчки теряются, а Shift+клик
    по самому названию открывает колоду вместо выделения.

Что делает дополнение:
  • Подколоды рисуются всегда; у свёрнутой колоды они просто скрыты
    (logic.mark_node_html). Поэтому +/− раскрывает и сворачивает строки
    прямо на странице, а в коллекцию тихо записывается новое состояние
    (decks.set_collapsed — без операции и без перерисовки).
  • Shift+нажатие на строку (в любом месте, включая название) сразу
    выделяет колоду на странице и тихо делает её текущей
    (decks.set_current). Выделение срабатывает на нажатии кнопки мыши,
    поэтому не теряется, и текст при этом не выделяется.
  • Остальное — открытие колоды, шестерёнка, перетаскивание — как в Anki.

Другие дополнения списка колод (Deck Size Column, Deck List Column Headers,
Wrap Long Deck Names) обрабатывают и скрытые строки при отрисовке, поэтому
раскрытые подколоды показываются уже со всеми столбцами.
"""

from __future__ import annotations

import os
from typing import Any

from anki.decks import DeckCollapseScope, DeckId
from aqt import gui_hooks, mw
from aqt.deckbrowser import DeckBrowser, DeckBrowserContent

from .logic import HIDDEN_CLASS, mark_node_html, parse_collapse, parse_select

_JS_PATH = os.path.join(os.path.dirname(__file__), "smooth_deck_list.js")
_CSS = f"<style>tr.deck.{HIDDEN_CLASS} {{ display: none; }}</style>"

# --- отрисовка: подколоды есть всегда, у свёрнутых — скрыты -------------------

_original_render_node = DeckBrowser._render_deck_node
_parents: list[int] = []  # стек колод, внутри которых сейчас рисуем


def _render_deck_node(self: DeckBrowser, node: Any, ctx: Any) -> str:
    parent_id = _parents[-1] if _parents else 0
    collapsed = bool(node.collapsed)
    has_children = len(node.children) > 0
    _parents.append(node.deck_id)
    try:
        if collapsed and has_children:
            node.collapsed = False  # пусть Anki нарисует и подколоды
            try:
                html = _original_render_node(self, node, ctx)
            finally:
                node.collapsed = True
        else:
            html = _original_render_node(self, node, ctx)
    finally:
        _parents.pop()
    try:
        return mark_node_html(html, node.deck_id, parent_id, collapsed, has_children)
    except Exception as err:  # разметка не удалась — пусть хотя бы рисуется как в Anki
        print("Smooth Deck List: markup failed:", err)
        return html


DeckBrowser._render_deck_node = _render_deck_node  # type: ignore[method-assign]


def _on_will_render(_deck_browser: DeckBrowser, content: DeckBrowserContent) -> None:
    with open(_JS_PATH, encoding="utf-8") as f:
        script = f.read()
    content.stats += _CSS + "<script>" + script + "</script>"


gui_hooks.deck_browser_will_render_content.append(_on_will_render)

# --- команды со страницы: записать в коллекцию без перерисовки -----------------


def _cached_tree(deck_browser: DeckBrowser) -> Any:
    data = getattr(deck_browser, "_render_data", None)
    return getattr(data, "tree", None)


def _on_js_message(handled: tuple[bool, Any], message: str, context: Any) -> tuple[bool, Any]:
    if not isinstance(context, DeckBrowser) or mw.col is None:
        return handled

    did = parse_select(message)
    if did is not None:
        mw.col.decks.set_current(DeckId(did))
        data = getattr(context, "_render_data", None)
        if data is not None and hasattr(data, "current_deck_id"):
            data.current_deck_id = did
        return True, None

    col = parse_collapse(message)
    if col is not None:
        did, collapsed = col
        mw.col.decks.set_collapsed(
            deck_id=DeckId(did), collapsed=collapsed, scope=DeckCollapseScope.REVIEWER
        )
        # Кэш дерева тоже обновляем: если страница позже перерисуется
        # без нового запроса к коллекции, состояние не откатится.
        tree = _cached_tree(context)
        if tree is not None:
            node = mw.col.decks.find_deck_in_tree(tree, DeckId(did))
            if node is not None:
                node.collapsed = collapsed
        return True, None

    return handled


gui_hooks.webview_did_receive_js_message.append(_on_js_message)
