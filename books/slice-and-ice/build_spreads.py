"""Build images/page-NN-Subject.jpg from the IngramSpark single-page exports.

images/singles/00NN.jpg are the print pages (2588x2625), copied from
OneDrive .../Slice & Ice/Pics/Pages/Individual Pages. Facing pages are joined
into ~2:1 spreads, because most of the paintings run across the gutter.
The cover is the 2nd-edition wide cover from the "2-Wide Pages" preview
(images/singles/cover-2nd-ed-wide.jpg, 1024x520), copied through unchanged.
The title, copyright, dedication, round-logo and author pages are skipped.
"""

import shutil
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
SRC = HERE / "images" / "singles"

SPREADS = {
    "01": ("Bubba", 6, 7),
    "02": ("Princess", 8, 9),
    "03": ("Mama", 10, 11),
    "04": ("Papa", 12, 13),
    "05": ("Granny", 14, 15),
    "06": ("Grandpa", 16, 17),
    "07": ("Everyone-Is-Different", 18, 19),
    "08": ("Menu", 20, 21),
}


def load(n: int) -> Image.Image:
    return Image.open(SRC / f"{n:04d}.jpg").convert("RGB")


def main() -> None:
    out = HERE / "images"
    for page_id, (subject, left, right) in SPREADS.items():
        a, b = load(left), load(right)
        spread = Image.new("RGB", (a.width + b.width, max(a.height, b.height)))
        spread.paste(a, (0, 0))
        spread.paste(b, (a.width, 0))
        spread.save(out / f"page-{page_id}-{subject}.jpg", quality=92)
        print(f"page-{page_id}-{subject}.jpg  {spread.size}")

    shutil.copy(SRC / "cover-2nd-ed-wide.jpg", out / "page-00-Cover.jpg")
    print("page-00-Cover.jpg  (copied)")


if __name__ == "__main__":
    main()
