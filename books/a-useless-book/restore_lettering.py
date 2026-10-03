#!/usr/bin/env python3
"""
Build clips-final/ from the raw Kling clips in clips/.

Kling warps large display type (page 04 came back reading "redding" and
"unexpeoted") and greys the white page. For each page in LETTERING_BANDS this
lifts every frame's background back to white and composites the source
spread's lettering boxes over it, leaving the video only where the characters
touch the text. Every other clip is copied across unchanged.

Usage (from repo root):
    python books/a-useless-book/restore_lettering.py          # all pages
    python books/a-useless-book/restore_lettering.py 04       # one page
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageFilter

BOOK = Path(__file__).parent

# Rows (in clip pixels) that contain only lettering, per page.
LETTERING_BANDS = {
    "04": [(0, 200), (820, 1024)],
}


def restore(page: str, raw: Path, out: Path) -> None:
    src_path = next((BOOK / "images").glob(f"page-{page}-*.jpg"))
    ff = imageio_ffmpeg.get_ffmpeg_exe()

    probe = subprocess.run([ff, "-i", str(raw)], capture_output=True, text=True).stderr
    w, h = map(int, re.search(r"Video:.*?, (\d{2,5})x(\d{2,5})", probe).groups())

    src = Image.open(src_path).convert("RGB").resize((w, h), Image.LANCZOS)
    sa = np.asarray(src).astype(np.float32)
    lum = sa.mean(2)
    sat = sa.max(2) - sa.min(2)
    colour = Image.fromarray(((sat > 40) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(15))
    text = (lum < 170) & (np.asarray(colour) == 0)

    box = np.zeros((h, w), bool)
    for lo, hi in LETTERING_BANDS[page]:
        yy, xx = np.where(text[lo:hi])
        box[lo + yy.min() - 14: lo + yy.max() + 15, xx.min() - 14: xx.max() + 15] = True
    keep_video = np.asarray(colour.filter(ImageFilter.MaxFilter(5))) > 0
    mask = Image.fromarray(((box & ~keep_video) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
    alpha = (np.asarray(mask).astype(np.float32) / 255)[..., None]

    dec = subprocess.Popen([ff, "-loglevel", "error", "-i", str(raw), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen([ff, "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                            "-r", "24", "-i", "-", "-i", str(raw), "-map", "0:v", "-map", "1:a?",
                            "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
                            "-c:a", "copy", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    frames = 0
    while len(buf := dec.stdout.read(w * h * 3)) == w * h * 3:
        f = np.frombuffer(buf, np.uint8).reshape(h, w, 3).astype(np.float32)
        corners = [f[10:50, 10:50], f[10:50, -50:-10], f[-50:-10, 10:50], f[-50:-10, -50:-10]]
        bg = np.median(np.concatenate([c.reshape(-1, 3) for c in corners]), 0)
        f = np.clip(f * (255.0 / np.maximum(bg, 1)), 0, 255)
        f = f * (1 - alpha) + sa * alpha
        enc.stdin.write(f.astype(np.uint8).tobytes())
        frames += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print(f"  [{page}] restored lettering on {frames} frames → {out.relative_to(Path.cwd())}")


def main() -> None:
    clips, final = BOOK / "clips", BOOK / "clips-final"
    final.mkdir(exist_ok=True)
    pages = sys.argv[1:] or sorted(p.stem.removeprefix("page-") for p in clips.glob("page-*.mp4"))
    for page in pages:
        raw, out = clips / f"page-{page}.mp4", final / f"page-{page}.mp4"
        if not raw.exists():
            print(f"  [{page}] no raw clip — skipping")
        elif page in LETTERING_BANDS:
            restore(page, raw, out)
        else:
            shutil.copy2(raw, out)
            print(f"  [{page}] copied unchanged")


if __name__ == "__main__":
    main()
