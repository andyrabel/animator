#!/usr/bin/env python3
"""Letterbox the lettered 3400x1700 slides from poemtobook into 1920x1080 images/page-NN-<slug>.jpg.

Source: ~/github/poemtobook/kingirving/build/slides/ (00-front-cover, NN-spread-NN, 15-the-end),
rebuilt by tools/build_fullbleed_slides.py there, so rerun this after any layout change.
The 2:1 slide is contain-fitted (1920x960) and padded top/bottom with the page colour:
white for the spreads, the cover's sky blue for the cover.
"""
import sys
from pathlib import Path
from PIL import Image

BOOK = Path(__file__).parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "github/poemtobook/kingirving/build/slides"
TARGET = (1920, 1080)
SLUGS = {
    0: "cover", 1: "king-irving", 2: "viking-king", 3: "juggling", 4: "duckling",
    5: "laughing-duckling", 6: "filming-the-king", 7: "dripping-pudding", 8: "juggling-pudding",
    9: "filming-the-pudding", 10: "dripping-duckling", 11: "washing-duckling",
    12: "watching-the-film", 13: "sparkling-pudding", 14: "amazing-ending", 15: "the-end",
}

for n, slug in SLUGS.items():
    src = next(SRC.glob(f"{n:02d}-*.png"))
    im = Image.open(src).convert("RGB")
    scale = min(TARGET[0] / im.width, TARGET[1] / im.height)
    fit = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    edge = im.getpixel((5, 5)) if n == 0 else (255, 255, 255)  # cover is flat sky blue
    out = Image.new("RGB", TARGET, edge)
    out.paste(fit, ((TARGET[0] - fit.width) // 2, (TARGET[1] - fit.height) // 2))
    dest = BOOK / "images" / f"page-{n:02d}-{slug}.jpg"
    out.save(dest, quality=95)
    print(f"{src.name} -> {dest.name}  pad={edge}")
