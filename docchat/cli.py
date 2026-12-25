"""python -m docchat.cli "your question" [--docs folder] [--mode offline|claude|auto]"""

from __future__ import annotations

import argparse
from pathlib import Path

from .answer import ask
from .loader import load_folder
from .search import Index


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--docs", default=str(Path(__file__).resolve().parent.parent / "sample_data" / "docs"))
    ap.add_argument("--mode", choices=["auto", "offline", "claude"], default="auto")
    args = ap.parse_args()
    ans = ask(Index(load_folder(args.docs)), args.question, mode=args.mode)
    print(ans.text)
    for s in ans.sources:
        print(f"  [{s.passage.label}] {s.quote}")


if __name__ == "__main__":
    main()
