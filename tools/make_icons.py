#!/usr/bin/env python3
"""Render the launcher icon icons/*/cleanfish.png (first draft).

A robot vacuum seen from above with the tail of a fish, on the base shape of
Sailfish OS (circle with one square corner). No manufacturer logo is used.
Requires Pillow:  python3 tools/make_icons.py
"""

import pathlib

from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
SIZES = (86, 108, 128, 172)
N = 1032                            # drawing size, scaled down for smooth edges
TOP_RIGHT, BOTTOM_LEFT = (64, 206, 170), (12, 104, 140)
WHITE, SHADE, DARK = (246, 250, 251), (205, 222, 228), (24, 66, 88)


def main() -> None:
    """Draw the icon and write all sizes."""
    mask = Image.new("L", (N, N), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((4, 4, N - 4, N - 4), fill=255)
    draw.rounded_rectangle((N // 2, 4, N - 4, N // 2 + 40), radius=36, fill=255)

    # diagonal gradient: scale up a tiny picture of its corners
    corners = Image.new("RGB", (2, 2))
    middle = tuple((a + b) // 2 for a, b in zip(TOP_RIGHT, BOTTOM_LEFT))
    corners.putdata([middle, TOP_RIGHT, BOTTOM_LEFT, middle])
    icon = corners.resize((N, N), Image.BILINEAR)

    draw = ImageDraw.Draw(icon)
    draw.polygon([(610, 516), (890, 330), (835, 516), (890, 702)], fill=SHADE)    # tail
    draw.ellipse((170, 236, 730, 796), fill=WHITE)                                # body
    draw.arc((214, 280, 686, 752), 110, 250, fill=SHADE, width=26)                # bumper
    draw.ellipse((400, 426, 580, 606), fill=SHADE)                                # sensor tower
    draw.ellipse((440, 466, 540, 566), fill=DARK)
    draw.ellipse((292, 404, 352, 464), fill=DARK)                                 # eye

    icon.putalpha(mask)
    for size in SIZES:
        path = ROOT / "icons" / f"{size}x{size}" / "cleanfish.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        icon.resize((size, size), Image.LANCZOS).save(path)


if __name__ == "__main__":
    main()
