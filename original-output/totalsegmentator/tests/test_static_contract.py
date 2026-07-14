from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


class IdCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if name == "id" and value:
                self.ids.append(value)


def test_javascript_id_references_exist_and_ids_are_unique() -> None:
    parser = IdCollector()
    parser.feed((ROOT / "static" / "index.html").read_text(encoding="utf-8"))
    assert len(parser.ids) == len(set(parser.ids))

    javascript = (ROOT / "static" / "app.js").read_text(encoding="utf-8")
    references = set(re.findall(r'\$\("#([A-Za-z][A-Za-z0-9_-]*)"\)', javascript))
    assert references <= set(parser.ids)


def test_airads_control_contains_all_five_scores() -> None:
    html = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
    for score in range(1, 6):
        assert f'name="airads" value="{score}"' in html
