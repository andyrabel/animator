#!/usr/bin/env python3
"""Letterbox the 2860x1440 'Zac2 - Page N&M ...' spreads into 1920x1080 images/page-NN-<slug>.jpg.

The spread is contain-fitted (1920x967) and padded top/bottom with the paper colour sampled
from its own top and bottom edges, so the bands blend into the page.
"""
import re
from pathlib import Path
from PIL import Image

BOOK = Path(__file__).parent
TARGET = (1920, 1080)
stems = sorted(p.stem for p in (BOOK / "prompts").glob("page-*.md"))

for src in sorted((BOOK / "images").glob("Zac2 - Page *.png")):
    first = int(re.match(r"Zac2 - Page (\d+)&", src.name).group(1))
    stem = stems[(first - 1) // 2]
    im = Image.open(src).convert("RGB")
    scale = min(TARGET[0] / im.width, TARGET[1] / im.height)
    fit = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    edge = fit.crop((0, 0, fit.width, 4)).resize((1, 1), Image.BOX).getpixel((0, 0))
    out = Image.new("RGB", TARGET, edge)
    out.paste(fit, ((TARGET[0] - fit.width) // 2, (TARGET[1] - fit.height) // 2))
    dest = BOOK / "images" / f"{stem}.jpg"
    out.save(dest, quality=95)
    print(f"{src.name} -> {dest.name}  pad={edge}")
