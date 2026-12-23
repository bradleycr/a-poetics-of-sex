#!/usr/bin/env python3
"""Check the structure of a Rogues Gallery web edition.

No third-party packages. Run from anywhere:

    python3 scripts/check.py
"""
from __future__ import annotations

import argparse
import html
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


def norm(text: str) -> str:
    """Collapse whitespace and unescape entities for comparison."""
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


class Leaf:
    def __init__(self, tag: str, attrs: dict[str, str]):
        self.tag = tag
        self.attrs = attrs
        self.classes = attrs.get("class", "").split()
        self.folio: str | None = None
        self.folio_depth: int | None = None
        self.folio_parts: list[str] = []
        self.text_parts: list[str] = []

    @property
    def cls(self) -> str:
        return " ".join(self.classes)


class PagesParser(HTMLParser):
    """Collect the direct children of #pages without needing a DOM library."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.in_pages = False
        self.pages_depth: int | None = None
        self.leaves: list[Leaf] = []
        self.current: Leaf | None = None

    def handle_starttag(self, tag: str, attrs) -> None:
        attrd = dict(attrs)
        depth = len(self.stack)

        if (
            not self.in_pages
            and tag == "div"
            and attrd.get("id") == "pages"
        ):
            self.in_pages = True
            self.pages_depth = depth
        elif (
            self.in_pages
            and self.current is None
            and depth == self.pages_depth + 1
        ):
            self.current = Leaf(tag, attrd)

        if self.current is not None:
            if tag == "div" and "folio" in attrd.get("class", "").split():
                self.current.folio_depth = depth
                self.current.folio_parts = []

        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag: str, attrs) -> None:
        # Self-closing tags do not affect nesting.
        pass

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID:
            return
        if not self.stack:
            return
        if self.stack[-1] == tag:
            self.stack.pop()
        else:
            # Be forgiving about optional/omitted end tags in hand-written HTML.
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
                if self.stack:
                    self.stack.pop()

        depth = len(self.stack)
        if self.current is not None:
            if (
                self.current.folio_depth is not None
                and depth == self.current.folio_depth
            ):
                self.current.folio = norm("".join(self.current.folio_parts))
                self.current.folio_depth = None
            if depth == self.pages_depth + 1:
                self.leaves.append(self.current)
                self.current = None
        if self.in_pages and depth == self.pages_depth:
            self.in_pages = False

    def handle_data(self, data: str) -> None:
        if self.current is not None:
            self.current.text_parts.append(data)
            if self.current.folio_depth is not None:
                self.current.folio_parts.append(data)


def parse_toc_data(source: str) -> list[tuple[str, str, bool]]:
    """Return [(folio, title, is_incipit)] from #toc-data."""
    m = re.search(
        r'<div[^>]*\bid="toc-data"[^>]*>(.*?)</div>',
        source,
        re.S | re.I,
    )
    if not m:
        raise ValueError('missing <div id="toc-data">')
    rows = re.findall(r"<li\s+data-folio=[\"'](\d+)[\"']\s*>(.*?)</li>", m.group(1), re.S | re.I)
    out = []
    for folio, body in rows:
        incipit = bool(re.search(r"<i\b", body, re.I))
        title = norm(re.sub(r"<[^>]+>", " ", body))
        out.append((folio, title, incipit))
    return out


def parse_visible_toc(source: str) -> list[tuple[str, str, bool]]:
    """Return [(folio, title, is_incipit)] from the Contents leaf."""
    m = re.search(r'<div[^>]*\bclass=["\'][^"\']*\bcontents\b[^"\']*["\'][^>]*>(.*?)</div>', source, re.S | re.I)
    if not m:
        raise ValueError('missing <div class="contents">')
    rows = re.findall(r"<li\b[^>]*>(.*?)</li>", m.group(1), re.S | re.I)
    out = []
    for body in rows:
        ct = re.search(r'<span[^>]*\bclass=["\'][^"\']*\bct\b[^"\']*["\'][^>]*>(.*?)</span>', body, re.S | re.I)
        cf = re.search(r'<span[^>]*\bclass=["\'][^"\']*\bcf\b[^"\']*["\'][^>]*>(.*?)</span>', body, re.S | re.I)
        if not ct or not cf:
            raise ValueError("Contents entry is missing .ct or .cf")
        incipit = bool(re.search(r'<span[^>]*\bclass=["\'][^"\']*\binc\b', ct.group(0), re.I))
        title = norm(re.sub(r"<[^>]+>", " ", ct.group(1)))
        out.append((norm(cf.group(1)), title, incipit))
    return out


def check(source: str) -> list[str]:
    errors: list[str] = []

    def need(condition: bool, message: str) -> None:
        if not condition:
            errors.append(message)

    title = re.search(r"<title\b[^>]*>(.*?)</title>", source, re.S | re.I)
    need(bool(title and norm(title.group(1))), "missing or empty <title>")
    need(bool(re.search(r"<html\b[^>]*\blang=[\"']", source, re.I)), "<html> needs a lang attribute")
    need(bool(re.search(r'<meta\b[^>]*\bname=["\']viewport["\']', source, re.I)), "missing viewport meta tag")

    # Self-contained promise: no external scripts/stylesheets/imports/fetches.
    need(not re.search(r"<script\b[^>]*\bsrc=", source, re.I), "external <script src> found; the edition should be self-contained")
    need(not re.search(r"<link\b[^>]*\brel=[\"']stylesheet[\"']", source, re.I), "external stylesheet found; keep CSS inline")
    need(not re.search(r"@import\b|url\(\s*[\"']?https?://", source, re.I), "external CSS import or URL found; keep assets inline")
    need(not re.search(r"\b(fetch|XMLHttpRequest)\s*\(", source), "network fetch found; the reader should not depend on the network")

    parser = PagesParser()
    parser.feed(source)
    leaves = parser.leaves

    if not leaves:
        errors.append('no leaves found inside <div id="pages">')
    else:
        for name in ("half", "col"):
            if not any(name in leaf.classes for leaf in leaves):
                errors.append(f'no leaf with class "{name}" found in #pages')
        if not re.search(r'<div\b[^>]*\bclass=["\'][^"\']*\bcontents\b', source, re.I):
            errors.append('no <div class="contents"> leaf found in #pages')

        previous_side = None
        for i, leaf in enumerate(leaves, 1):
            if "leaf" not in leaf.classes:
                errors.append(f"#pages child {i} is not a .leaf ({leaf.cls or leaf.tag})")
            sides = [s for s in ("recto", "verso") if s in leaf.classes]
            if len(sides) != 1:
                errors.append(f"#pages child {i} needs exactly one of recto/verso (got {leaf.cls})")
                continue
            side = sides[0]
            if i == 1:
                if side != "recto":
                    errors.append("first leaf must be recto")
            elif previous_side is not None and side == previous_side:
                errors.append(f"leaf {i} repeats {side}; leaves must alternate recto/verso")
            previous_side = side
        if previous_side != "verso":
            errors.append("last leaf should be verso so the book closes on a spread")

        poem_leaves = [leaf for leaf in leaves if "poem-page" in leaf.classes]
        poem_folios: list[int] = []
        for i, leaf in enumerate(poem_leaves, 1):
            if leaf.folio:
                try:
                    folio = int(leaf.folio)
                except ValueError:
                    errors.append(f"poem leaf {i} has non-numeric folio {leaf.folio!r}")
                    continue
                if folio in poem_folios:
                    errors.append(f"duplicate folio {folio}")
                poem_folios.append(folio)
        if poem_folios != sorted(poem_folios):
            errors.append("poem folios are not in ascending order")

    try:
        hidden = parse_toc_data(source)
    except ValueError as exc:
        errors.append(str(exc))
        hidden = []
    try:
        visible = parse_visible_toc(source)
    except ValueError as exc:
        errors.append(str(exc))
        visible = []

    if hidden and visible and hidden != visible:
        errors.append("#toc-data and the visible Contents leaf differ")
        for i, (a, b) in enumerate(zip(hidden, visible), 1):
            if a != b:
                errors.append(f"  entry {i}: hidden={a!r} visible={b!r}")
    if hidden and len(hidden) != len(visible):
        errors.append(f"#toc-data has {len(hidden)} entries but visible Contents has {len(visible)}")

    if hidden:
        folios = [int(f) for f, _, _ in hidden]
        if folios != sorted(folios) or len(set(folios)) != len(folios):
            errors.append("TOC folios must be unique and ascending")
        poem_set = {leaf.folio for leaf in leaves if "poem-page" in leaf.classes and leaf.folio}
        for folio, title_text, _ in hidden:
            if folio not in poem_set:
                errors.append(f'TOC entry "{title_text}" points to folio {folio}, but no poem page has that folio')

    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("index", nargs="?", default=str(Path(__file__).resolve().parent.parent / "index.html"))
    args = ap.parse_args()
    path = Path(args.index)
    if not path.is_file():
        print(f"error: {path} not found", file=sys.stderr)
        return 2
    errors = check(path.read_text(encoding="utf-8"))
    if errors:
        print(f"FAIL {path}")
        for error in errors:
            print(f"  - {error}")
        return 1
    parser = PagesParser()
    parser.feed(path.read_text(encoding="utf-8"))
    print(f"OK {path}: {len(parser.leaves)} leaves, contents and folios agree")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
