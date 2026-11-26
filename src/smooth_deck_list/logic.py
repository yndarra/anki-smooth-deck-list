"""Чистые функции без Anki — их проверяют тесты (tests/test_logic.py).

Anki рисует строку колоды так (aqt/deckbrowser.py, _render_deck_node):

    <tr class='deck current' id='123' onclick='if(event.shiftKey) return pycmd("select:123")'>
      <td class=decktd colspan=5>отступ<a class=collapse href=# onclick='return pycmd("collapse:123")'>-</a>…

и сразу за ней — строки подколод, но ТОЛЬКО если колода раскрыта. У свёрнутой
колоды подколод в HTML нет вообще, поэтому раскрыть её без перерисовки
страницы нельзя.

Поэтому дополнение рисует подколоды всегда, а у свёрнутой колоды прячет их
классом sdb-hidden (display: none). Каждая строка получает:
    data-sdb-p — id родительской колоды (0 у верхнего уровня);
    data-sdb-c — 1, если колода свёрнута, 0 — раскрыта ("" — подколод нет).
По ним скрипт раскрывает/сворачивает строки на месте.
"""

from __future__ import annotations

import re

HIDDEN_CLASS = "sdb-hidden"


def _first_row_end(html: str) -> int:
    """Конец первой строки <tr>…</tr> (строки колоды не вложены друг в друга)."""
    end = html.find("</tr>")
    return len(html) if end < 0 else end + len("</tr>")


def mark_node_html(
    html: str, deck_id: int, parent_id: int, collapsed: bool, has_children: bool
) -> str:
    """Разметить HTML, который Anki нарисовала для колоды и её подколод.

    html — вывод _render_deck_node для колоды, нарисованной РАСКРЫТОЙ (даже если
    на самом деле она свёрнута): первая строка — сама колода, дальше подколоды.
    """
    cut = _first_row_end(html)
    first, rest = html[:cut], html[cut:]
    state = ("1" if collapsed else "0") if has_children else ""
    first = first.replace(
        "<tr class=", f"<tr data-sdb-p='{parent_id}' data-sdb-c='{state}' class=", 1
    )
    if collapsed and has_children:
        # Значок свёртки: колода нарисована раскрытой ("-"), а на деле свёрнута.
        first = re.sub(
            r"""(collapse:%d["']\)['"]>)-(</a>)""" % deck_id, r"\g<1>+\g<2>", first, count=1
        )
        # Все строки ниже (подколоды любой глубины) — скрыты.
        rest = re.sub(
            r"""<tr (data-sdb-p='\d+' data-sdb-c='\d?' )?class=(['"])""",
            lambda m: f"<tr {m.group(1) or ''}class={m.group(2)}{HIDDEN_CLASS} ",
            rest,
        )
    return first + rest


def parse_select(message: str) -> int | None:
    """'sdb_select:123' → 123."""
    if not message.startswith("sdb_select:"):
        return None
    try:
        return int(message.split(":", 1)[1])
    except ValueError:
        return None


def parse_collapse(message: str) -> tuple[int, bool] | None:
    """'sdb_collapse:123:1' → (123, True)."""
    if not message.startswith("sdb_collapse:"):
        return None
    parts = message.split(":")
    if len(parts) != 3 or parts[2] not in ("0", "1"):
        return None
    try:
        return int(parts[1]), parts[2] == "1"
    except ValueError:
        return None
