#!/usr/bin/env python3
"""Letterbox the lettered 3400x1700 slides from poemtobook into 1920x1080 images/page-NN-<slug>.jpg.

Source: ~/github/poemtobook/zacwithabasket/build/slides/NN-spread-NN.png (rebuilt by
tools/build_fullbleed_slides.py there, so rerun this after any layout change).
The 2:1 slide is contain-fitted (1920x960) and padded top/bottom with white,
the page colour.
"""
import sys
from pathlib import Path
from PIL import Image

BOOK = Path(__file__).parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "github/poemtobook/zacwithabasket/build/slides"
TARGET = (1920, 1080)
stems = sorted(p.stem for p in (BOOK / "prompts").glob("page-*.md"))

for stem in stems:
    n = int(stem.split("-")[1][:2])
    src = SRC / f"{n:02d}-spread-{n:02d}.png"
    im = Image.open(src).convert("RGB")
    scale = min(TARGET[0] / im.width, TARGET[1] / im.height)
    fit = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    edge = (255, 255, 255)  # the page is white; spreads 01/08 have art on the top edge, so don't sample
    out = Image.new("RGB", TARGET, edge)
    out.paste(fit, ((TARGET[0] - fit.width) // 2, (TARGET[1] - fit.height) // 2))
    dest = BOOK / "images" / f"{stem}.jpg"
    out.save(dest, quality=95)
    print(f"{src.name} -> {dest.name}  pad={edge}")
