"""Load documents and split them into passages small enough to quote."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List

SUPPORTED = {".md", ".txt", ".pdf"}
MAX_WORDS = 160


@dataclass
class Passage:
    id: int
    doc: str          # file name without extension
    title: str        # document title
    section: str      # heading the passage sits under ("" if none)
    page: int | None  # PDF page number, 1-based
    text: str

    @property
    def label(self) -> str:
        where = self.section or (f"page {self.page}" if self.page else "")
        return f"{self.title} > {where}" if where else self.title


def _split_long(text: str) -> List[str]:
    words = text.split()
    if len(words) <= MAX_WORDS:
        return [text]
    parts, step = [], MAX_WORDS - 30  # 30-word overlap so a sentence isn't lost at a cut
    for start in range(0, len(words), step):
        parts.append(" ".join(words[start:start + MAX_WORDS]))
        if start + MAX_WORDS >= len(words):
            break
    return parts


def _from_markdown(doc: str, text: str) -> List[tuple]:
    title, section, buf, out = doc, "", [], []

    def flush():
        body = "\n".join(buf).strip()
        if body:
            out.extend((title, section, None, part) for part in _split_long(body))
        buf.clear()

    for line in text.splitlines():
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            flush()
            if len(m.group(1)) == 1:
                title = m.group(2).strip()
            else:
                section = m.group(2).strip()
            continue
        buf.append(line)
    flush()
    return out


def _from_pdf(doc: str, path: Path) -> List[tuple]:
    from pypdf import PdfReader

    out = []
    for page_no, page in enumerate(PdfReader(str(path)).pages, start=1):
        text = (page.extract_text() or "").strip()
        out.extend((doc, "", page_no, part) for part in _split_long(text) if part)
    return out


def load(paths) -> List[Passage]:
    rows = []
    for path in map(Path, paths):
        suffix = path.suffix.lower()
        if suffix not in SUPPORTED:
            continue
        if suffix == ".pdf":
            rows.extend((path.stem, *r[1:]) if False else (path.stem,) + r for r in _from_pdf(path.stem, path))
        else:
            rows.extend((path.stem,) + r for r in _from_markdown(path.stem, path.read_text(encoding="utf-8")))
    return [Passage(i, doc, title, section, page, text) for i, (doc, title, section, page, text) in enumerate(rows)]


def load_folder(folder) -> List[Passage]:
    return load(sorted(p for p in Path(folder).iterdir() if p.suffix.lower() in SUPPORTED))
