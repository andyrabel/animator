"""Build images/page-NN-Subject.jpg from the IngramSpark single-page exports.

Facing pages are joined into ~2:1 spreads (most photos run across the gutter).
The cover and the closing solar-system page are single pages on flat black, so
they are padded with their own background colour to 16:9 instead of outpainted.
Copyright and dedication pages (images 1, 2) are skipped.
"""

from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
SRC = HERE / "images" / "I Like Earth (IngramSpark Hardback) Licensed v10-images-{}.jpg"

SPREADS = {
    "01": ("I-Like-Earth", 3, 4),
    "02": ("Mercury", 5, 6),
    "03": ("Venus", 7, 8),
    "04": ("Moon", 9, 10),
    "05": ("Mars", 11, 12),
    "06": ("Jupiter", 13, 14),
    "07": ("Saturn", 15, 16),
    "08": ("Uranus", 17, 18),
    "09": ("Neptune", 19, 20),
    "10": ("Pluto", 21, 22),
    "11": ("Oceans-and-Water", 23, 24),
    "12": ("Somewhere-in-Space", 25, 26),
    "13": ("Made-for-Us-All", 27, 28),
}

SINGLES = {
    "00": ("Cover", 0),
    "14": ("Solar-System", 29),
}


def load(n: int) -> Image.Image:
    return Image.open(str(SRC).format(n)).convert("RGB")


def main() -> None:
    out = HERE / "images"
    for page_id, (subject, left, right) in SPREADS.items():
        a, b = load(left), load(right)
        spread = Image.new("RGB", (a.width + b.width, max(a.height, b.height)))
        spread.paste(a, (0, 0))
        spread.paste(b, (a.width, 0))
        spread.save(out / f"page-{page_id}-{subject}.jpg", quality=92)
        print(f"page-{page_id}-{subject}.jpg  {spread.size}")

    for page_id, (subject, n) in SINGLES.items():
        page = load(n)
        bg = page.getpixel((2, page.height // 2))
        width = round(page.height * 16 / 9)
        wide = Image.new("RGB", (width, page.height), bg)
        wide.paste(page, ((width - page.width) // 2, 0))
        wide.save(out / f"page-{page_id}-{subject}.jpg", quality=92)
        print(f"page-{page_id}-{subject}.jpg  {wide.size}  bg={bg}")


if __name__ == "__main__":
    main()
