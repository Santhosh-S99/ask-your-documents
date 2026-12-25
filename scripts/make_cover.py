"""Draw docs/cover.png from real answers (offline mode) and the evaluation scores."""

from __future__ import annotations

import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from docchat.answer import ask  # noqa: E402
from docchat.evaluate import run  # noqa: E402
from docchat.loader import load_folder  # noqa: E402
from docchat.search import Index  # noqa: E402

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
OBL = REG
BG, ACCENT, INK = (17, 24, 39), (99, 102, 241), (255, 255, 255)


def f(path, size):
    return ImageFont.truetype(path, size)


def bubble(d, x, y, w, text, fill, color, font, wrap):
    lines = textwrap.wrap(text, wrap)
    h = 28 + len(lines) * (font.size + 10)
    d.rounded_rectangle((x, y, x + w, y + h), radius=22, fill=fill)
    for i, ln in enumerate(lines):
        d.text((x + 24, y + 16 + i * (font.size + 10)), ln, font=font, fill=color)
    return y + h


def main():
    index = Index(load_folder(ROOT / "sample_data" / "docs"))
    q1 = "Can I freeze my membership if I'm travelling?"
    a1 = ask(index, q1, mode="offline")
    q2 = "Do you have a swimming pool?"
    a2 = ask(index, q2, mode="offline")
    scores = run("offline")

    W, H = 1600, 1200
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.ellipse((1180, -320, 1920, 420), fill=tuple(int(a * 0.3 + b * 0.7) for a, b in zip(ACCENT, BG)))
    d.rectangle((90, 90, 108, 250), fill=ACCENT)
    d.text((140, 85), "Ask your documents", font=f(BOLD, 84), fill=INK)
    d.text((140, 190), "Answers with the exact source, or an honest \"not found\"", font=f(REG, 42), fill=(209, 213, 219))

    x0, w = 140, 1320
    y = 310
    y = bubble(d, x0 + 520, y, 800, q1, ACCENT, INK, f(REG, 30), 44) + 18
    y = bubble(d, x0, y, 900, a1.text, (243, 244, 246), (17, 24, 39), f(REG, 28), 58) + 10
    src = a1.sources[0]
    d.text((x0 + 10, y), f"Source: {src.passage.title.split(': ')[-1]} > {src.passage.section}", font=f(OBL, 24),
           fill=(165, 180, 252))
    y += 60
    y = bubble(d, x0 + 720, y, 600, q2, ACCENT, INK, f(REG, 30), 34) + 18
    y = bubble(d, x0, y, 600, a2.text, (243, 244, 246), (17, 24, 39), f(REG, 28), 40) + 50

    k = scores["answerable"]
    stats = [(f"{scores['right_section_in_top_4']}/{k}", "questions where search found\nthe right section"),
             (f"{scores['said_not_found']}/{scores['unanswerable']}", "off-topic questions answered\n\"not found\"")]
    sx = x0
    for big, small in stats:
        d.text((sx, y), big, font=f(BOLD, 64), fill=ACCENT)
        d.multiline_text((sx + int(d.textlength(big, font=f(BOLD, 64))) + 24, y + 6), small, font=f(REG, 26), fill=(209, 213, 219), spacing=6)
        sx += 720
    d.text((140, 1120), "Demo project  |  Santhosh Kumar S, AI/ML Engineer", font=f(BOLD, 30), fill=ACCENT)
    img.save(ROOT / "docs" / "cover.png")
    print("saved docs/cover.png")


if __name__ == "__main__":
    main()
