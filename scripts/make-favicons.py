#!/usr/bin/env python3
"""Make the site icons from the "S" and "T" of the Some Total logo.

Usage: python3 scripts/make-favicons.py [style]
  style: ember (default; orange on black), orange, paper or black

Writes favicon.ico, favicon-32.png, apple-touch-icon.png, icon-192.png and
icon-512.png to the repo root. Needs Pillow (pip install pillow).
"""
import os
import sys

from PIL import Image, ImageFilter, ImageOps

STYLES = {  # background, letters
    "ember": ("#111111", "#ff4a1c"),
    "orange": ("#ff4a1c", "#111111"),
    "paper": ("#f1efe9", "#111111"),
    "black": ("#111111", "#f1efe9"),
}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(ROOT, "images", "some-total-400sq.jpg")
# Where the S of SOME and the T of TOTAL sit in the 400px logo.
S_BOX = (46, 104, 117, 197)
T_BOX = (26, 197, 106, 297)


def letters():
    """The S and T side by side, as a mask (white = ink), at 1024px wide."""
    src = Image.open(LOGO).convert("L")
    # Drop the cloud texture: dark ink stays, light grey goes to white.
    ink = ImageOps.invert(src.point(lambda v: 0 if v < 40 else 255 if v > 150 else int((v - 40) * 255 / 110)))

    def glyph(box):
        g = ink.crop(box)
        return g.crop(g.point(lambda v: 255 if v > 60 else 0).getbbox())

    s, t = glyph(S_BOX), glyph(T_BOX)
    gap, h = 6, max(s.height, t.height)
    m = Image.new("L", (s.width + gap + t.width, h), 0)
    m.paste(s, (0, (h - s.height) // 2))
    m.paste(t, (s.width + gap, (h - t.height) // 2))
    # Upscale, then re-sharpen the edges the logo's 400px size leaves soft.
    scale = 1024 / m.width
    m = m.resize((1024, round(m.height * scale)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
    return m.point(lambda v: max(0, min(255, (v - 128) * 6 + 128)))


def tile(mask, size, bg, fg, pad=0.12):
    w = 2048
    inner = int(w * (1 - 2 * pad))
    sc = inner / max(mask.size)
    m = mask.resize((round(mask.width * sc), round(mask.height * sc)), Image.LANCZOS)
    img = Image.new("RGB", (w, w), bg)
    img.paste(Image.new("RGB", m.size, fg), ((w - m.width) // 2, (w - m.height) // 2), m)
    return img.resize((size, size), Image.LANCZOS)


def main():
    style = sys.argv[1] if len(sys.argv) > 1 else "ember"
    bg, fg = STYLES[style]
    mask = letters()
    tile(mask, 256, bg, fg).save(os.path.join(ROOT, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    tile(mask, 32, bg, fg).save(os.path.join(ROOT, "favicon-32.png"))
    tile(mask, 180, bg, fg).save(os.path.join(ROOT, "apple-touch-icon.png"))
    tile(mask, 192, bg, fg).save(os.path.join(ROOT, "icon-192.png"))
    tile(mask, 512, bg, fg).save(os.path.join(ROOT, "icon-512.png"))
    print(f"Made the {style} icons.")


if __name__ == "__main__":
    main()
