"""Render a local review sheet. Inputs are never changed or named on the sheet."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

SIZES = (28, 32, 64)
THEMES = (("#f6f7fa", "#263244"), ("#1d2634", "#edf2fa"))
PANEL = 420
ROW = 88
HEADER = 48


def read_square(path):
    with Image.open(path) as source:
        transposed = ImageOps.exif_transpose(source)
        if transposed.width != transposed.height:
            raise ValueError(f"{path.name}: expected a square image")
        return transposed.convert("RGBA")


def mask(size, circle):
    # Render the mask at 4x for antialiased edges at actual icon size.
    side = size * 4
    layer = Image.new("L", (side, side))
    draw = ImageDraw.Draw(layer)
    bounds = (0, 0, side - 1, side - 1)
    if circle:
        draw.ellipse(bounds, fill=255)
    else:
        draw.rounded_rectangle(bounds, radius=side // 4, fill=255)
    return layer.resize((size, size), Image.Resampling.LANCZOS)


def render(paths):
    if not paths:
        raise ValueError("provide at least one input")
    height = HEADER + ROW * len(paths)
    sheet = Image.new("RGB", (PANEL * len(THEMES), height))
    draw = ImageDraw.Draw(sheet)
    masks = {(s, c): mask(s, c) for s in SIZES for c in (False, True)}
    for theme, (bg, fg) in enumerate(THEMES):
        left = theme * PANEL
        draw.rectangle((left, 0, left + PANEL - 1, height - 1), fill=bg)
        draw.text((left + 12, 18), "ID", fill=fg)
        for size, mid in zip(SIZES, (90, 192, 326)):
            draw.text((left + mid - 12, 18), f"{size}px", fill=fg)
    for row, path in enumerate(paths):
        original = read_square(path)
        y = HEADER + ROW * row + ROW // 2
        for theme, (bg, fg) in enumerate(THEMES):
            left = theme * PANEL
            draw.text((left + 12, y - 6), f"{row + 1:02}", fill=fg)
            for size, mid in zip(SIZES, (90, 192, 326)):
                icon = original.resize((size, size), Image.Resampling.LANCZOS)
                flat = Image.new("RGB", icon.size, bg)
                flat.paste(icon, mask=icon.getchannel("A"))
                for circle in (False, True):
                    x = left + mid + (6 if circle else -size - 6)
                    sheet.paste(flat, (x, y - size // 2), masks[size, circle])
    return sheet


def format_error(exc):
    if isinstance(exc, OSError) and getattr(exc, "filename", None):
        label = Path(exc.filename).name or "path"
        reason = exc.strerror or exc.__class__.__name__
        return f"{label}: {reason}"
    return str(exc)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", nargs="+", type=Path)
    parser.add_argument("--out", required=True, type=Path, help="new PNG file")
    args = parser.parse_args()
    if args.out.suffix.lower() != ".png":
        parser.error("choose a .png output")
    try:
        sheet = render(args.images)
        with args.out.open("xb") as handle:
            sheet.save(handle, "PNG")
    except (ValueError, OSError, Image.DecompressionBombError) as exc:
        parser.error(format_error(exc))


if __name__ == "__main__":
    main()
