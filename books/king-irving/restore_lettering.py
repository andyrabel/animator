#!/usr/bin/env python3
"""
Repair King Irving Kling clips: pin lettering Kling dropped, and lift clips that came out grey.

- TEXT_BOXES: Kling erased burned-in text by the end of some clips (00 lost "By Andrew Abel",
  09 lost its whole verse). The source page's text panel is composited, feathered, over every
  frame so the lettering stays put.
- WHITE_POINT: Kling rendered some clips on grey paper (11 at ~230 instead of 255). Every frame
  is scaled by 255/white_point (clipped) so the paper is white again, like the source.

The untouched Kling output is kept as clips/page-NN-raw.mp4 (created on the first run);
clips/page-NN.mp4 is rewritten from it, so re-running is safe.

Usage (from repo root):
    python books/king-irving/restore_lettering.py          # all listed pages
    python books/king-irving/restore_lettering.py 09       # one page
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

# Text patches in 1920x1080 clip pixels: a rectangle (x0, y0, x1, y1) or a polygon [(x, y), ...].
TEXT_BOXES = {
    "00": [(740, 915, 1180, 1005)],      # "By Andrew Abel" on the sky blue
    "09": [(130, 130, 800, 355)],        # three-line verse; art starts at y~370
}
WHITE_POINT = {
    "11": 230,
    "15": 235,
}
FEATHER = 2


def restore(page: str, raw: Path, out: Path) -> None:
    src_path = next((BOOK / "images").glob(f"page-{page}-*.jpg"))
    ff = imageio_ffmpeg.get_ffmpeg_exe()

    probe = subprocess.run([ff, "-i", str(raw)], capture_output=True, text=True).stderr
    w, h = map(int, re.search(r"Video:.*?, (\d{2,5})x(\d{2,5})", probe).groups())
    fps = re.search(r"([\d.]+) fps", probe).group(1)

    sa = np.asarray(Image.open(src_path).convert("RGB").resize((w, h), Image.LANCZOS)).astype(np.float32)
    gain = 255.0 / WHITE_POINT.get(page, 255)
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    for shape in TEXT_BOXES.get(page, []):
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
        f = np.minimum(np.frombuffer(buf, np.uint8).reshape(h, w, 3).astype(np.float32) * gain, 255)
        enc.stdin.write((f * (1 - alpha) + sa * alpha).astype(np.uint8).tobytes())
        frames += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print(f"  [{page}] repaired {frames} frames (gain {gain:.3f}) -> {out.relative_to(BOOK)}")


def main() -> None:
    clips = BOOK / "clips"
    for page in sys.argv[1:] or sorted({*TEXT_BOXES, *WHITE_POINT}):
        clip, raw = clips / f"page-{page}.mp4", clips / f"page-{page}-raw.mp4"
        if not raw.exists():
            if not clip.exists():
                print(f"  [{page}] no clip - skipping")
                continue
            shutil.copy2(clip, raw)
        restore(page, raw, clip)


if __name__ == "__main__":
    main()
