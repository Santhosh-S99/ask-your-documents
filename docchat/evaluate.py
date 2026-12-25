"""Score the bot on a question set: does search find the right section, and does the bot
say "not found" for questions the documents don't cover?

Run:  python -m docchat.evaluate [--mode offline|claude]"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .answer import ask
from .loader import load_folder
from .search import Index

ROOT = Path(__file__).resolve().parent.parent


def run(mode: str = "offline", k: int = 4) -> dict:
    index = Index(load_folder(ROOT / "sample_data" / "docs"))
    qa = json.loads((ROOT / "sample_data" / "qa.json").read_text())
    rows, top1, topk, answerable, refused_ok, unanswerable = [], 0, 0, 0, 0, 0
    for q in qa:
        hits = index.search(q["question"], k)
        sections = [(p.doc, p.section) for p, _ in hits]
        ans = ask(index, q["question"], mode=mode, k=k)
        if q["answerable"]:
            answerable += 1
            want = (q["source"], q["section"])
            top1 += sections[:1] == [want]
            topk += want in sections
        else:
            unanswerable += 1
            refused_ok += not ans.found
        rows.append({"question": q["question"], "answer": ans.text,
                     "sources": [s.passage.label for s in ans.sources]})
    return {"mode": mode, "answerable": answerable, "right_section_first": top1, f"right_section_in_top_{k}": topk,
            "unanswerable": unanswerable, "said_not_found": refused_ok, "answers": rows}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["offline", "claude"], default="offline")
    args = ap.parse_args()
    r = run(args.mode)
    print(f"Mode: {r['mode']}")
    print(f"Right section ranked first: {r['right_section_first']} of {r['answerable']}")
    print(f"Right section in the top 4: {r['right_section_in_top_4']} of {r['answerable']}")
    print(f"Said 'not found' when the documents don't cover it: {r['said_not_found']} of {r['unanswerable']}")


if __name__ == "__main__":
    main()
