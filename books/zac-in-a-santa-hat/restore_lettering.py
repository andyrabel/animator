#!/usr/bin/env python3
"""
Pin the lettering on Kling clips that made the text wobble.

Kling ignores "lettering stays perfectly still" on some pages (page 02's verse
and speech line bob and tilt by up to ~7px). For each page in TEXT_BOXES this
composites the source spread's text panels, feathered, over every frame of
the raw clip, so the lettering sits dead still like on every other page.

The untouched Kling output is kept as clips/page-NN-raw.mp4 (created on the
first run); clips/page-NN.mp4 is rewritten from it, so re-running is safe.

Usage (from repo root):
    python books/zac-in-a-santa-hat/restore_lettering.py          # all listed pages
    python books/zac-in-a-santa-hat/restore_lettering.py 02       # one page
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BOOK = Path(__file__).parent

# Text patches in 1920x1080 clip pixels, per page: a rectangle (x0, y0, x1, y1)
# or a polygon [(x, y), ...]. Patches can overlap; they are unioned.
TEXT_BOXES = {
    "02": [
        (418, 548, 700, 826),     # verse panel inside the doorway
        (1040, 728, 1440, 822),   # "Now who is that?" under the window
        # The line slopes up to the right: the end of 'that?"' rises above the
        # rectangle, between the swaying curtain hem above and the plant leaf to
        # the right, so this polygon follows the leaf's left edge.
        [(1436, 718), (1513, 718), (1520, 732), (1530, 746), (1546, 764),
         (1560, 780), (1566, 800), (1566, 822), (1436, 822)],
    ],
}
FEATHER = 2


def restore(page: str, raw: Path, out: Path) -> None:
    src_path = next((BOOK / "images").glob(f"page-{page}-*.jpg"))
    ff = imageio_ffmpeg.get_ffmpeg_exe()

    probe = subprocess.run([ff, "-i", str(raw)], capture_output=True, text=True).stderr
    w, h = map(int, re.search(r"Video:.*?, (\d{2,5})x(\d{2,5})", probe).groups())
    fps = re.search(r"([\d.]+) fps", probe).group(1)

    sa = np.asarray(Image.open(src_path).convert("RGB").resize((w, h), Image.LANCZOS)).astype(np.float32)
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    for shape in TEXT_BOXES[page]:
        if isinstance(shape, tuple):
            d.rectangle(shape, fill=255)
        else:
            d.polygon(shape, fill=255)
    alpha = (np.asarray(mask.filter(ImageFilter.GaussianBlur(FEATHER))).astype(np.float32) / 255)[..., None]

    dec = subprocess.Popen([ff, "-loglevel", "error", "-i", str(raw), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen([ff, "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                            "-r", fps, "-i", "-", "-i", str(raw), "-map", "0:v", "-map", "1:a?",
                            "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
                            "-c:a", "copy", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    frames = 0
    while len(buf := dec.stdout.read(w * h * 3)) == w * h * 3:
        f = np.frombuffer(buf, np.uint8).reshape(h, w, 3).astype(np.float32)
        enc.stdin.write((f * (1 - alpha) + sa * alpha).astype(np.uint8).tobytes())
        frames += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print(f"  [{page}] pinned lettering on {frames} frames -> {out.relative_to(BOOK)}")


def main() -> None:
    clips = BOOK / "clips"
    for page in sys.argv[1:] or sorted(TEXT_BOXES):
        clip, raw = clips / f"page-{page}.mp4", clips / f"page-{page}-raw.mp4"
        if not raw.exists():
            if not clip.exists():
                print(f"  [{page}] no clip - skipping")
                continue
            shutil.copy2(clip, raw)
        restore(page, raw, clip)


if __name__ == "__main__":
    main()
