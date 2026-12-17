"""Write the entry picture to /output/entry.png (1024x1024 PNG).

The artwork ships beside this file as picture.jpg; this program
normalises it to the exact size and format the bounty asks for:
one square picture, no larger than 1 MiB, every run identical.
"""

from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ASSET = HERE / "picture.jpg"
OUTPUT = Path("/output/entry.png")
SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024


def load_picture() -> Image.Image:
    """Open the bundled picture (the cat, mid-denial) as RGB."""
    with Image.open(ASSET) as img:
        return img.convert("RGB")


def fit_square(img: Image.Image) -> Image.Image:
    """Centre-crop to a square, then resize to the target size."""
    side = min(img.size)
    left = (img.width - side) // 2
    top = (img.height - side) // 2
    img = img.crop((left, top, left + side, top + side))
    if img.size != SIZE:
        img = img.resize(SIZE, Image.LANCZOS)
    return img


def save_entry(img: Image.Image) -> int:
    """Save as PNG, shrinking the palette only if over the byte cap."""
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUTPUT, "PNG", optimize=True)
    if OUTPUT.stat().st_size > MAX_BYTES:
        img.quantize(colors=256).save(OUTPUT, "PNG", optimize=True)
    return OUTPUT.stat().st_size


def main() -> None:
    picture = fit_square(load_picture())
    assert picture.size == SIZE, picture.size
    written = save_entry(picture)
    assert written <= MAX_BYTES, written
    print(f"wrote {OUTPUT} {picture.width}x{picture.height} {written} bytes")


if __name__ == "__main__":
    main()
