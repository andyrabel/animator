#!/usr/bin/env python3
"""Build Kling start frames for pages where the clip should END on the drawn spread.

    images/page-NN-slug.jpg  --(stages)-->  images-start/page-NN-slug.jpg

animate.py uses images-start/<stem>.jpg as the clip's first frame and the real spread as the
end frame, so the action plays forward and lands exactly on the artwork.

Each page is a list of stages applied in order, starting from the spread:

  ("copy", src)                 Start from images/<src>.jpg instead (e.g. the previous spread, so
                                the clip continues straight on from the last page). Free.

  ("kontext", name, prompt, shapes)
        FLUX Kontext edit (~$0.04) of a crop around `shapes` (rects/ellipses in the 1920x1080
        frame), grown to a Kontext aspect ratio and re-aligned so it lines up. Only pixels the edit
        actually changed, inside `shapes`, are taken, so lettering and the rest stay identical. Raw output is cached in images-start/cache/<stem>-<i>-<name>.png.
  ("fill", box, colour)
        Paint a box flat (a character on plain paper). Free.
  ("flood_erase", box, seed, colour[, dark, protect_box])
        Erase a picture region flooded from `seed` (stopping at very dark pixels), holes filled. Free.
  ("clone_out", box, (dx, dy), colour)
        Remove a distinctively coloured object (e.g. a yellow star) by cloning background from
        the image shifted by (dx, dy), only over the object's own pixels. Free.
  ("erase_cloud", box[, extra_shapes])
        Erase a white thought cloud and its contents inside `box` (plus `extra_shapes` for bits
        poking out of its outline), repainted as snowy sky. Free.
  ("fill_sky", box, (y0, y1))
        Repaint the doorway opening in `box` (bounded per row by the pencil lines, which are
        kept) with the median sky colour of rows y0..y1 plus a little grain. Free.
  ("strip", src, src_box, dest_box)
        Take the light (snow) pixels of `src_box` in images/<src>.jpg, resize to `dest_box` and
        lay them over the current image. Free.
  ("paste", src, box, anchor, scale)
        Cut the subject inside `box` of images/<src>.jpg out of its plain sky (largest non-sky
        blob) and paste it scaled so the box's top-right corner lands on `anchor`. Free.

Usage:
    python build_start_frames.py              # pages missing a start frame
    python build_start_frames.py --force      # rebuild, re-using cached Kontext output
    python build_start_frames.py --refresh    # rebuild and re-run Kontext (costs again)
"""
import argparse
import base64
import json
import sys
import urllib.request
from collections import deque
from io import BytesIO
from pathlib import Path

import fal_client
import numpy as np
from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageFilter

BOOK = Path(__file__).parent
OUT = BOOK / "images-start"
CACHE = OUT / "cache"
KONTEXT_ENDPOINT = "fal-ai/flux-pro/kontext"
FEATHER = 20
SKY_DIST = 45      # colour distance from the local sky that counts as "subject" in a paste

KEEP = ("Keep everything else, including the open door, door frame, window, curtains, plant and "
        "pink handwritten text, exactly as it is. Do not add any people, characters or objects.")

PAGES = {
    # Zac enters: start on p02's ending (his waving hand in an empty doorway, shallow snow).
    "page-03-it-was-zac": [
        ("kontext", "remove",
         "Remove the blue puppet in the red Santa hat and everything he is holding, so that the "
         "front door stands open with nobody in the doorway. Through the empty doorway show the "
         "same flat pale-blue sky with small white snow dots and a strip of white snow on the "
         "ground, matching the window. Redraw the hidden parts of the open door, door frame, wall "
         "and floor in the same soft grey pencil-sketch style on warm white paper. " + KEEP,
         [("rect", (0, 0, 740, 1080)), ("ellipse", (660, 170, 860, 660))]),
        ("fill_sky", (380, 770, 728, 1036), (600, 740)),
        ("strip", "page-02-opened-the-door", (412, 862, 678, 966), (376, 930, 732, 1040)),
        ("paste", "page-02-opened-the-door", (395, 345, 679, 540), (700, 370), 1.1),
    ],
    # Continues from p03: start on the p03 spread itself; Kling turns it into p04.
    "page-04-my-crew": [
        ("copy", "page-03-it-was-zac"),
    ],
    # The thought cloud (manger, crib, bed) and the "???" are not there yet.
    "page-05-sang-of-a-manger": [
        ("erase_cloud", (380, 20, 1260, 500),
         [("rect", (460, 160, 760, 250)), ("rect", (830, 455, 880, 495))]),
        ("kontext", "no-question-marks",
         "Remove the three yellow question marks. Show the complete rounded top of the dark grey "
         "flat cap and the pale-blue snowy sky behind where they were. " + KEEP,
         [("ellipse", (1360, 480, 1730, 760))]),
    ],
    # p07 is two clips (audio/pages.json parts). 07a: the night before the star appears -> spread.
    "page-07a-away-in-a-manger-1": [
        ("copy", "page-07-away-in-a-manger-1"),
        ("clone_out", (370, 95, 690, 470), (310, 0), "yellow"),
    ],
    # 07b: holds on the spread (start = end) while lines 3-4 are sung.
    "page-07b-away-in-a-manger-1": [
        ("copy", "page-07-away-in-a-manger-1"),
    ],
    # Zac is not in the picture yet; he waddles in from the bottom left toward the street.
    "page-08-caroling-down-the-street": [
        ("fill", (120, 290, 700, 1000), (255, 255, 255)),
    ],
    # Plain white page with only the verse and the narrator's cap: the stable thought blooms in.
    "page-09-whos-this-child": [
        ("flood_erase", (0, 56, 1920, 1024), (1500, 600), (255, 255, 255), 95, (0, 838, 497, 1024)),
    ],
    # Zac is not back yet: the door stands open on an empty doorway (crew + snowman in the window).
    "page-10-back-at-my-door": [
        ("kontext", "no-zac",
         "Remove the snowy blue puppet in the red Santa hat, his carol sheet and the black music "
         "notes, so that the front door stands open with nobody in the doorway. Through the empty "
         "doorway show the same flat pale-blue sky with white snow dots and a low strip of snow on "
         "the ground. Redraw the hidden parts of the open door, door frame, wall and floor in the "
         "same soft grey pencil-sketch style on warm white paper. " + KEEP,
         [("rect", (0, 200, 960, 1024))]),
        ("fill_sky", (380, 660, 712, 944), (560, 700)),       # thin the deep snow Kontext drew
        ("strip", "page-02-opened-the-door", (412, 862, 678, 966), (380, 858, 712, 946)),
    ],
    # No cocoa yet: the two steaming cups appear on "hot cocoa and cake".
    "page-11-hands-so-cold": [
        ("flood_erase", (670, 700, 1292, 1024), (1000, 900), (255, 255, 255), 95, (650, 700, 775, 905)),
        ("fill", (842, 795, 935, 895), (255, 255, 255)),      # steam over the left cup
        ("fill", (1030, 705, 1135, 800), (255, 255, 255)),    # steam over the right cup
        ("fill", (928, 840, 952, 885), (255, 255, 255)),      # a leftover fleck of steam
    ],
    # The cake is still plain: no marzipan, icing or holly yet.
    "page-12-christmas-cake": [
        ("kontext", "bare-fruitcake",
         "Remove the holly leaves and red berries, the white icing and the yellow marzipan, "
         "revealing the bare fruitcake underneath: its flat top is the same speckled golden-brown "
         "fruitcake as its sides, dotted with dark fruit pieces. Keep the sides of the cake, the gold "
         "cake board, and the cake's size and position exactly as they are. " + KEEP,
         [("rect", (700, 330, 1195, 960)), ("rect", (590, 560, 700, 960)),
          ("rect", (640, 490, 700, 560))]),
    ],
    # No thought cloud yet: the baby in the manger appears on "His love for his Savior".
    "page-13-zac-taught-me": [
        ("kontext", "no-cloud",
         "Remove the white thought cloud with the baby in the manger, and show the plain beige paper "
         "background behind it and the complete red Santa hat. " + KEEP,
         [("rect", (1440, 50, 1920, 360))]),
    ],
    # No cross cloud yet: the sunrise and three crosses appear on "God sent Him ... the way".
    "page-14-song-spoke-of-jesus": [
        ("kontext", "no-crosses",
         "Remove the black-outlined thought cloud with the sunrise and the three crosses. Show what "
         "is behind it: the plain beige paper, and the rounded edge of the golden stable picture "
         "continuing smoothly. " + KEEP,
         [("rect", (1215, 95, 1920, 560))]),
    ],
    # The fire is not lit yet: it flares up on "the fire's warming light".
    "page-15-fires-warm-light": [
        ("kontext", "unlit-fire",
         "Make the fire in the fireplace unlit: no flames and no glow, just a dark, sooty, empty "
         "hearth with a couple of unburnt logs, drawn in the same sketchy style. " + KEEP,
         [("rect", (968, 560, 1150, 1000))]),
    ],
    # p16 is four clips (audio/pages.json parts). 16a continues straight on from p15 (fireside).
    "page-16a-away-in-a-manger-2": [("copy", "page-15-fires-warm-light")],
    # 16b-d start and end on the spread while the carol is sung.
    "page-16b-away-in-a-manger-2": [("copy", "page-16-away-in-a-manger-2")],
    "page-16c-away-in-a-manger-2": [("copy", "page-16-away-in-a-manger-2")],
    "page-16d-away-in-a-manger-2": [("copy", "page-16-away-in-a-manger-2")],
    # No music notes yet: they rise and drift to the narrator as he starts humming.
    "page-06-learned-all-the-words": [
        ("kontext", "no-notes",
         "Remove the black music notes above the pink puppet and the flat cap. Fill the area with "
         "what is behind them: the pale-blue window, the window sill, the pink puppet's pigtail "
         "and the top of the flat cap, in the same style. " + KEEP,
         [("ellipse", (1120, 490, 1440, 710))]),
    ],
}


def data_url(img: Image.Image) -> str:
    buf = BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=95)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def shape_mask(size, shapes) -> Image.Image:
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    for kind, box in shapes:
        getattr(draw, "rectangle" if kind == "rect" else "ellipse")(box, fill=255)
    return mask.filter(ImageFilter.GaussianBlur(FEATHER))


RATIOS = {"21:9": 21 / 9, "16:9": 16 / 9, "3:2": 3 / 2, "4:3": 4 / 3, "1:1": 1.0,
          "3:4": 3 / 4, "2:3": 2 / 3, "9:16": 9 / 16}
MARGIN = 120


def edit_box(size, shapes):
    """Crop around the shapes (+margin) grown to a Kontext aspect ratio, so the edit comes back
    the same shape and lines up; returns (box, ratio name)."""
    W, H = size
    x0 = min(b[0] for _, b in shapes) - MARGIN
    y0 = min(b[1] for _, b in shapes) - MARGIN
    x1 = max(b[2] for _, b in shapes) + MARGIN
    y1 = max(b[3] for _, b in shapes) + MARGIN
    w, h = x1 - x0, y1 - y0
    for name, r in sorted(RATIOS.items(), key=lambda kv: abs(kv[1] - w / h)):
        cw, ch = max(w, round(h * r)), max(h, round(w / r))
        cw, ch = (cw, round(cw / r)) if cw / ch > r else (round(ch * r), ch)
        if cw <= W and ch <= H:
            cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
            bx = min(max(cx - cw // 2, 0), W - cw)
            by = min(max(cy - ch // 2, 0), H - ch)
            return (bx, by, bx + cw, by + ch), name
    return (0, 0, W, H), "16:9"


def align(edited: Image.Image, ref: Image.Image, keep: np.ndarray, r: int = 12) -> Image.Image:
    """Shift `edited` by the integer offset that best matches `ref` where nothing was edited."""
    e = np.asarray(edited.convert("L")).astype(float)
    f = np.asarray(ref.convert("L")).astype(float)
    best, bdx, bdy = None, 0, 0
    for dy in range(-r, r + 1, 2):
        for dx in range(-r, r + 1, 2):
            sh = np.roll(np.roll(e, dy, 0), dx, 1)
            sl = (slice(r, -r), slice(r, -r))
            err = (np.abs(sh - f)[sl] * keep[sl]).sum()
            if best is None or err < best:
                best, bdx, bdy = err, dx, dy
    a = np.asarray(edited)
    return Image.fromarray(np.roll(np.roll(a, bdy, 0), bdx, 1))


def change_mask(edited: Image.Image, ref: Image.Image, allowed: Image.Image) -> Image.Image:
    """Where the edit really differs from the original (grown and softened), inside `allowed`.
    Avoids tight hand-drawn masks leaving half-transparent ghosts of the removed object."""
    d = np.abs(np.asarray(edited).astype(int) - np.asarray(ref).astype(int)).max(axis=2)
    m = Image.fromarray(((d > 28) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(25))
    m = m.filter(ImageFilter.GaussianBlur(6))
    return Image.fromarray((np.asarray(m).astype(float) * np.asarray(allowed) / 255).astype(np.uint8))


def kontext(stem: str, i: int, name: str, img: Image.Image, prompt: str, shapes, refresh: bool):
    raw = CACHE / f"{stem}-{i}-{name}.png"
    meta = raw.with_suffix(".json")
    if raw.exists() and not refresh and Image.open(raw).size == img.size:   # older full-frame edit
        return Image.composite(Image.open(raw).convert("RGB"), img, shape_mask(img.size, shapes))
    if raw.exists() and not refresh and meta.exists():
        box = tuple(json.loads(meta.read_text())["box"])
        edited = Image.open(raw).convert("RGB")
    else:
        box, ratio = edit_box(img.size, shapes)
        crop = img.crop(box)
        print(f"  [{stem}] Kontext: {name} (crop {box}, {ratio}) ...", flush=True)
        result = fal_client.run(
            KONTEXT_ENDPOINT,
            arguments={"image_url": data_url(crop), "prompt": prompt, "output_format": "png",
                       "aspect_ratio": ratio},
        )
        with urllib.request.urlopen(result["images"][0]["url"]) as r:
            edited = Image.open(BytesIO(r.read())).convert("RGB").resize(crop.size, Image.LANCZOS)
        CACHE.mkdir(parents=True, exist_ok=True)
        edited.save(raw)
        meta.write_text(json.dumps({"box": box, "ratio": ratio}))
    crop = img.crop(box)
    allowed = Image.new("L", img.size, 0)
    draw = ImageDraw.Draw(allowed)
    for kind, b in shapes:
        getattr(draw, "rectangle" if kind == "rect" else "ellipse")(b, fill=255)
    allowed = allowed.crop(box)
    edited = align(edited, crop, 1.0 - np.asarray(allowed).astype(float) / 255)
    out = img.copy()
    out.paste(Image.composite(edited, crop, change_mask(edited, crop, allowed)), box[:2])
    return out


def big_blobs(fg: np.ndarray, min_size: int) -> np.ndarray:
    """Union of the connected components of `fg` with at least `min_size` pixels."""
    seen = np.zeros_like(fg)
    out = np.zeros_like(fg)
    for y0, x0 in zip(*np.nonzero(fg)):
        if seen[y0, x0]:
            continue
        blob, q = [], deque([(y0, x0)])
        seen[y0, x0] = True
        while q:
            y, x = q.popleft()
            blob.append((y, x))
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < fg.shape[0] and 0 <= nx < fg.shape[1] and fg[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        if len(blob) >= min_size:
            ys, xs = zip(*blob)
            out[list(ys), list(xs)] = True
    return out


def largest_blob(fg: np.ndarray) -> np.ndarray:
    seen = np.zeros_like(fg)
    best: list = []
    for y0, x0 in zip(*np.nonzero(fg)):
        if seen[y0, x0]:
            continue
        blob, q = [], deque([(y0, x0)])
        seen[y0, x0] = True
        while q:
            y, x = q.popleft()
            blob.append((y, x))
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < fg.shape[0] and 0 <= nx < fg.shape[1] and fg[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        if len(blob) > len(best):
            best = blob
    out = np.zeros_like(fg)
    ys, xs = zip(*best)
    out[list(ys), list(xs)] = True
    return out


def paste(img: Image.Image, src: str, box, anchor, scale) -> Image.Image:
    cut = Image.open(BOOK / "images" / f"{src}.jpg").convert("RGB").crop(box)
    a = np.asarray(cut).astype(int)
    sky = np.median(np.concatenate([a[0], a[-1], a[:, 0]]), axis=0)  # top/bottom/left edges are sky
    fg = largest_blob(np.sqrt(((a - sky) ** 2).sum(axis=2)) > SKY_DIST)
    alpha = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    alpha = alpha.filter(ImageFilter.GaussianBlur(1.2))
    size = (round(cut.width * scale), round(cut.height * scale))
    cut, alpha = cut.resize(size, Image.LANCZOS), alpha.resize(size, Image.LANCZOS)
    out = img.copy()
    out.paste(cut, (anchor[0] - size[0], anchor[1]), alpha)
    return out


def opening(img: Image.Image, box) -> np.ndarray:
    """0/1 mask of the doorway opening inside `box`: on each row, from the box centre outward to
    the first solid pencil line (3+ dark pixels), so slanted door edges and frames are respected."""
    x0, y0, x1, y1 = box
    dark = np.asarray(img).astype(float).mean(axis=2) < 125
    cx = (x0 + x1) // 2
    m = np.zeros((y1 - y0, x1 - x0))
    for y in range(y0, y1):
        lo = cx
        while lo > x0 and not dark[y, lo - 3:lo].all():
            lo -= 1
        hi = cx
        while hi < x1 and not dark[y, hi:hi + 3].all():
            hi += 1
        m[y - y0, lo - x0 + 1:hi - x0 - 1] = 1
    return m


def fill_sky(img: Image.Image, box, rows) -> Image.Image:
    """Repaint the doorway opening inside `box` with its own sky colour plus a little grain."""
    x0, y0, x1, y1 = box
    a = np.asarray(img).astype(float)
    ref = a[rows[0]:rows[1], x0:x1].reshape(-1, 3)
    sky = np.median(ref[ref[:, 2] > ref[:, 0] + 30], axis=0)          # blue-ish pixels only
    ramp = np.clip(np.arange(y1 - y0) / 25.0, 0, 1)[:, None]          # feather in at the top
    alpha = opening(img, box) * ramp
    fill = sky + np.random.default_rng(3).normal(0, 2.0, (y1 - y0, x1 - x0, 1))
    mask = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    out = img.copy()
    out.paste(Image.fromarray(np.clip(fill, 0, 255).astype(np.uint8)), (x0, y0), mask)
    return out


def strip(img: Image.Image, src: str, src_box, dest_box) -> Image.Image:
    """Lay the snow from `src_box` of images/<src>.jpg into the doorway opening at `dest_box`."""
    size = (dest_box[2] - dest_box[0], dest_box[3] - dest_box[1])
    cut = Image.open(BOOK / "images" / f"{src}.jpg").convert("RGB").crop(src_box)
    cut = cut.resize(size, Image.LANCZOS)
    a = np.asarray(cut).astype(int)
    light = (a[..., 0] > 200) & (a[..., 2] < a[..., 0] + 12)       # cream snow, not blue sky
    alpha = light * opening(img, dest_box)
    mask = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))
    out = img.copy()
    out.paste(cut, dest_box[:2], mask)
    return out


def convex_hull(points: np.ndarray) -> list:
    pts = sorted(set(map(tuple, points)))
    if len(pts) < 3:
        return pts
    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and ((h[-1][0] - h[-2][0]) * (p[1] - h[-2][1])
                                   - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0])) <= 0:
                h.pop()
            h.append(p)
        return h
    lo, hi = half(pts), half(pts[::-1])
    return lo[:-1] + hi[:-1]


def clone_out(img: Image.Image, box, offset, colour) -> Image.Image:
    """Remove an object of a distinctive colour inside `box` by cloning background from the same
    image shifted by `offset` (dx, dy), only over the object's own pixels (grown a little).
    `colour` is "yellow" for now; good for a star or sun on a textured sky. Free."""
    x0, y0, x1, y1 = box
    a = np.asarray(img).astype(int)
    reg = a[y0:y1, x0:x1]
    r, g, b = reg[..., 0], reg[..., 1], reg[..., 2]
    obj = {"yellow": (r > 150) & (g > 110) & (b < 130) & (r > b + 60)}[colour]
    m = Image.fromarray((obj * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(11))
    m = m.filter(ImageFilter.GaussianBlur(3))
    dx, dy = offset
    src = img.crop((x0 + dx, y0 + dy, x1 + dx, y1 + dy))
    out = img.copy()
    out.paste(src, (x0, y0), m)
    return out


def fill(img: Image.Image, box, colour) -> Image.Image:
    """Paint `box` a flat colour (e.g. remove a character standing on plain white paper). Free."""
    out = img.copy()
    ImageDraw.Draw(out).rectangle(box, fill=tuple(colour))
    return out


def flood_erase(img: Image.Image, box, seed, colour, dark=95, protect=None) -> Image.Image:
    """Erase a picture region: flood from `seed` through non-paper pixels inside `box`, never
    entering very dark pixels (lum < `dark`, e.g. a black cap or glasses touching the picture),
    fill enclosed holes, grow a little, and paint it `colour`. Inside the `protect` box (a
    character overlapping the picture) the flood only enters strongly golden pixels and nothing
    there is grown or hole-filled, so cap, glasses and skin survive. Free."""
    x0, y0, x1, y1 = box
    a = np.asarray(img).astype(int)[y0:y1, x0:x1]
    paper = a.min(axis=2) > 238
    lum = a.mean(axis=2)
    ok = ~paper & (lum >= dark)
    guard = np.zeros_like(ok)
    if protect:
        px0, py0, px1, py1 = protect
        guard[py0 - y0:py1 - y0, px0 - x0:px1 - x0] = True
        golden = (a[..., 0] - a[..., 2]) > 110
        ok &= ~guard | golden
    h, w = ok.shape
    region = np.zeros_like(ok)
    sy, sx = seed[1] - y0, seed[0] - x0
    region[sy, sx] = True
    q = deque([(sy, sx)])
    while q:
        y, x = q.popleft()
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= ny < h and 0 <= nx < w and ok[ny, nx] and not region[ny, nx]:
                region[ny, nx] = True
                q.append((ny, nx))
    m = Image.fromarray((region * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))
    m = m.filter(ImageFilter.MinFilter(5))                       # close small gaps (outlines)
    outside = ~(np.asarray(m) > 0)                               # fill holes enclosed by region
    reach = np.zeros_like(outside)
    q = deque((y, x) for y in range(h) for x in (0, w - 1) if outside[y, x])
    q.extend((y, x) for x in range(w) for y in (0, h - 1) if outside[y, x])
    for y, x in q:
        reach[y, x] = True
    while q:
        y, x = q.popleft()
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= ny < h and 0 <= nx < w and outside[ny, nx] and not reach[ny, nx]:
                reach[ny, nx] = True
                q.append((ny, nx))
    final = ~reach & (~guard | region)                           # in the guard: flooded pixels only
    mask = Image.fromarray((final * 255).astype(np.uint8))
    out = img.copy()
    out.paste(Image.new("RGB", (w, h), tuple(colour)), (x0, y0), mask.filter(ImageFilter.GaussianBlur(1)))
    return out


def erase_cloud(img: Image.Image, box, extra=()) -> Image.Image:
    """Erase a white thought cloud (and everything drawn inside it) within `box`, repainting it
    with the row-by-row sky colour around it plus a sprinkle of soft snow dots. The cloud area is
    the convex outline of its large white pieces, grown a little; pixels coloured like the
    characters next to it (yellow hair, red hat, blue fur) and running in from outside it are
    protected."""
    x0, y0, x1, y1 = box
    a = np.asarray(img).astype(float)
    reg = a[y0:y1, x0:x1]
    white = np.asarray(Image.fromarray(((reg.min(axis=2) > 232) * 255).astype(np.uint8))
                       .filter(ImageFilter.MinFilter(5))) > 0
    body = big_blobs(white, 2000)
    ys, xs = np.nonzero(body)
    hull = convex_hull(np.stack([xs[::7], ys[::7]], axis=1))
    area = Image.new("L", (x1 - x0, y1 - y0), 0)
    draw = ImageDraw.Draw(area)
    draw.polygon([tuple(map(int, p)) for p in hull], fill=255)
    for kind, (bx0, by0, bx1, by1) in extra:             # bits poking out of the cloud outline
        getattr(draw, "rectangle" if kind == "rect" else "ellipse")(
            (bx0 - x0, by0 - y0, bx1 - x0, by1 - y0), fill=255)
    area = area.filter(ImageFilter.MaxFilter(17))
    r, g, b = reg[..., 0], reg[..., 1], reg[..., 2]
    character = ((r > 180) & (g > 110) & (b < 120)) | ((r > 150) & (g < 90) & (b < 90)) \
        | ((b > 150) & (r < 90))
    inside = np.asarray(area).astype(bool)
    reach = character & ~inside                       # characters: colour runs in from outside
    q = deque(zip(*np.nonzero(reach)))
    while q:
        y, x = q.popleft()
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= ny < reach.shape[0] and 0 <= nx < reach.shape[1] and character[ny, nx] \
                    and not reach[ny, nx]:
                reach[ny, nx] = True
                q.append((ny, nx))
    protect = Image.fromarray((reach * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    cloud = inside & ~np.asarray(protect).astype(bool)
    sky_px = (b > r + 30) & ~np.asarray(area).astype(bool)
    rows = np.array([np.median(reg[y][sky_px[y]], axis=0) if sky_px[y].sum() > 20 else [np.nan] * 3
                     for y in range(reg.shape[0])])
    for c in range(3):                                                            # gaps: interpolate
        ok = ~np.isnan(rows[:, c])
        rows[:, c] = np.interp(np.arange(len(rows)), np.nonzero(ok)[0], rows[ok, c])
    rng = np.random.default_rng(5)
    fill = rows[:, None, :].repeat(x1 - x0, axis=1) + rng.normal(0, 2.0, (y1 - y0, x1 - x0, 1))
    sky = Image.fromarray(np.clip(fill, 0, 255).astype(np.uint8))
    dots = Image.new("L", sky.size, 0)
    d = ImageDraw.Draw(dots)
    for _ in range(int(cloud.sum() / 9000)):
        cx, cy, rad = rng.integers(0, sky.width), rng.integers(0, sky.height), rng.integers(4, 9)
        if cloud[min(cy, sky.height - 1), min(cx, sky.width - 1)]:
            d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=int(rng.integers(120, 200)))
    sky.paste(Image.new("RGB", sky.size, (240, 246, 250)), (0, 0), dots.filter(ImageFilter.GaussianBlur(2)))
    mask = Image.fromarray((cloud * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
    out = img.copy()
    out.paste(sky, (x0, y0), mask)
    return out


def build(stem: str, stages, force: bool, refresh: bool) -> None:
    dest = OUT / f"{stem}.jpg"
    if dest.exists() and not (force or refresh):
        print(f"  [{stem}] start frame exists -- skipping")
        return
    base = stages[0][1] if stages[0][0] == "copy" else stem       # parts (07a) have no own spread
    img = Image.open(BOOK / "images" / f"{base}.jpg").convert("RGB")
    for i, stage in enumerate(stages, 1):
        if stage[0] == "copy":
            img = Image.open(BOOK / "images" / f"{stage[1]}.jpg").convert("RGB")
        elif stage[0] == "kontext":
            _, name, prompt, shapes = stage
            img = kontext(stem, i, name, img, prompt, shapes, refresh)
        elif stage[0] == "fill":
            img = fill(img, *stage[1:])
        elif stage[0] == "flood_erase":
            img = flood_erase(img, *stage[1:])
        elif stage[0] == "clone_out":
            img = clone_out(img, *stage[1:])
        elif stage[0] == "erase_cloud":
            img = erase_cloud(img, *stage[1:])
        elif stage[0] == "fill_sky":
            img = fill_sky(img, *stage[1:])
        elif stage[0] == "strip":
            img = strip(img, *stage[1:])
        else:
            img = paste(img, *stage[1:])
    OUT.mkdir(exist_ok=True)
    img.save(dest, quality=95)
    print(f"  [{stem}] saved -> {dest.relative_to(BOOK)}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="rebuild, re-using cached Kontext output")
    ap.add_argument("--refresh", action="store_true", help="rebuild and re-run Kontext")
    args = ap.parse_args()
    load_dotenv()
    for stem, stages in PAGES.items():
        build(stem, stages, args.force, args.refresh)


if __name__ == "__main__":
    sys.exit(main())
