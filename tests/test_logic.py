"""Тесты разметки строк списка колод. Запуск: run_tests.bat."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "smooth_deck_list"))
from logic import mark_node_html, parse_collapse, parse_select  # noqa: E402


def row(did: int, sign: str | None = "-", current: bool = False) -> str:
    """Строка колоды в точности как в aqt/deckbrowser.py (Anki 26.09)."""
    klass = "deck current" if current else "deck"
    coll = (
        f"<a class=collapse href=# onclick='return pycmd(\"collapse:{did}\")'>{sign}</a>"
        if sign else "<span class=collapse></span>"
    )
    return (
        f"<tr class='{klass}' id='{did}' onclick='if(event.shiftKey) return pycmd(\"select:{did}\")'>"
        f"<td class=decktd colspan=5>{coll}<a class=\"deck \" href=# onclick=\"return pycmd('open:{did}')\">D{did}</a></td>"
        f"<td align=center class=opts><a onclick='return pycmd(\"opts:{did}\");'><img src='/_anki/imgs/gears.svg' class=gears></a></td></tr>"
    )


class MarkTest(unittest.TestCase):
    def test_leaf(self) -> None:
        out = mark_node_html(row(5, None), 5, 1, False, False)
        self.assertIn("<tr data-sdb-p='1' data-sdb-c='' class='deck'", out)
        self.assertNotIn("sdb-hidden", out)

    def test_expanded_parent(self) -> None:
        child = mark_node_html(row(6, None), 6, 5, False, False)
        out = mark_node_html(row(5) + child, 5, 0, False, True)
        self.assertIn("data-sdb-p='0' data-sdb-c='0'", out)
        self.assertIn(">-</a>", out)
        self.assertNotIn("sdb-hidden", out)

    def test_collapsed_parent_hides_all_descendants(self) -> None:
        grand = mark_node_html(row(7, None), 7, 6, False, False)
        child = mark_node_html(row(6) + grand, 6, 5, False, True)
        out = mark_node_html(row(5, current=True) + child, 5, 0, True, True)
        first, rest = out.split("</tr>", 1)
        self.assertIn("data-sdb-c='1' class='deck current'", first)
        self.assertIn("collapse:5\")'>+</a>", first)
        self.assertNotIn("sdb-hidden", first)
        self.assertEqual(rest.count("class='sdb-hidden deck"), 2)
        # знак у подколоды 6 (она раскрыта) не трогаем
        self.assertIn("collapse:6\")'>-</a>", rest)


class ParseTest(unittest.TestCase):
    def test_parse(self) -> None:
        self.assertEqual(parse_select("sdb_select:12"), 12)
        self.assertIsNone(parse_select("select:12"))
        self.assertEqual(parse_collapse("sdb_collapse:12:1"), (12, True))
        self.assertEqual(parse_collapse("sdb_collapse:12:0"), (12, False))
        self.assertIsNone(parse_collapse("sdb_collapse:12:x"))


if __name__ == "__main__":
    unittest.main()
