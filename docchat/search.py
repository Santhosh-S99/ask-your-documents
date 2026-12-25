"""BM25 keyword search over passages. Small, dependency-free and easy to inspect.

For large collections, swap this for embeddings plus a vector store; the rest of the app
only needs `search(question, k)` to return scored passages."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import List, Tuple

from .loader import Passage

STOP = set("""a an the and or of to in on for with at by from is are was were be been am do does did can could
i me my we our you your he she it its they them this that these those what which who whom how when where why
if not no so as about into than then there here will would should may might have has had any some""".split())


def tokens(text: str) -> List[str]:
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOP:
            continue
        for suffix in ("ing", "ed", "es", "s"):
            if len(w) > 4 and w.endswith(suffix):
                w = w[: -len(suffix)]
                break
        out.append(w)
    return out


class Index:
    def __init__(self, passages: List[Passage], k1: float = 1.5, b: float = 0.75):
        self.passages = passages
        self.k1, self.b = k1, b
        # The section heading counts as part of the passage, so "refunds" finds the Refunds section.
        self.docs = [Counter(tokens(f"{p.section} {p.section} {p.text}")) for p in passages]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.lengths) / max(len(self.lengths), 1)
        df = Counter(t for d in self.docs for t in d)
        n = len(passages)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def search(self, question: str, k: int = 4) -> List[Tuple[Passage, float]]:
        q = tokens(question)
        scored = []
        for i, d in enumerate(self.docs):
            s = 0.0
            for t in q:
                f = d.get(t)
                if f:
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.lengths[i] / self.avg))
            if s > 0:
                scored.append((self.passages[i], s))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:k]
