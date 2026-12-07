#!/usr/bin/env python3
"""Make the site icons from the "S" and "T" of the Some Total logo.

Usage: python3 scripts/make-favicons.py [style]
  style: plain (default; the original typed "ST", orange on black, matching
         the inline SVG in _includes/head.html), ember (the logo's ST, orange
         on black), orange, paper or black

Writes favicon.ico and favicon-32.png (browser tabs) and apple-touch-icon.png,
icon-192.png and icon-512.png (phones, iMessage; "SOME TOTAL" in the plain style) to the repo root, and
images/some-total-share.png, the default link-preview image.
Needs Pillow and numpy (pip install pillow numpy).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter, ImageOps

STYLES = {  # background, letters
    "ember": ("#111111", "#ff4a1c"),
    "orange": ("#ff4a1c", "#111111"),
    "paper": ("#f1efe9", "#111111"),
    "black": ("#111111", "#f1efe9"),
}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Archivo at weight 900, the site's display font (SIL Open Font License).
FONT = os.path.join(ROOT, "scripts", "fonts", "Archivo-900.ttf")
LOGO = os.path.join(ROOT, "images", "some-total-400sq.jpg")
# Where the S of SOME and the T of TOTAL sit in the 400px logo.
S_BOX = (46, 104, 117, 197)
T_BOX = (26, 197, 106, 297)


def static(w, h, grain=2, lo=110, hi=245, seed=7):
    """Grey TV static: random grain, smeared a little sideways, with row flicker."""
    rng = np.random.default_rng(seed)
    n = rng.random((h // grain + 1, w // grain + 1))
    n = 0.6 * n + 0.4 * np.roll(n, 1, axis=1)
    n = np.clip(n + rng.normal(0, 0.08, (n.shape[0], 1)), 0, 1)
    return Image.fromarray((lo + (hi - lo) * n).astype("uint8"), "L").resize((w, h), Image.NEAREST).convert("RGB")


def ink_mask():
    src = Image.open(LOGO).convert("L")
    # Drop the cloud texture: dark ink stays, light grey goes to white.
    return ImageOps.invert(src.point(lambda v: 0 if v < 40 else 255 if v > 150 else int((v - 40) * 255 / 110)))


def sharpen_up(m, width):
    """Upscale a mask, then re-sharpen the edges the logo's 400px size leaves soft."""
    sc = width / m.width
    m = m.resize((width, round(m.height * sc)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(max(1, sc * 0.7)))
    return m.point(lambda v: max(0, min(255, (v - 128) * 6 + 128)))


def paste_center(bg, mask, color="#111111"):
    bg.paste(Image.new("RGB", mask.size, color), ((bg.width - mask.width) // 2, (bg.height - mask.height) // 2), mask)
    return bg


def letters():
    """The S and T side by side, as a mask (white = ink), at 1024px wide."""
    ink = ink_mask()

    def glyph(box):
        g = ink.crop(box)
        return g.crop(g.point(lambda v: 255 if v > 60 else 0).getbbox())

    s, t = glyph(S_BOX), glyph(T_BOX)
    gap, h = 6, max(s.height, t.height)
    m = Image.new("L", (s.width + gap + t.width, h), 0)
    m.paste(s, (0, (h - s.height) // 2))
    m.paste(t, (s.width + gap, (h - t.height) // 2))
    return sharpen_up(m, 1024)


def tile(mask, size, bg, fg, pad=0.12):
    """bg "static" means TV static (grain sized for a phone icon)."""
    w = 1024
    inner = int(w * (1 - 2 * pad))
    sc = inner / max(mask.size)
    m = mask.resize((round(mask.width * sc), round(mask.height * sc)), Image.LANCZOS)
    img = static(w, w, grain=6) if bg == "static" else Image.new("RGB", (w, w), bg)
    return paste_center(img, m, fg).resize((size, size), Image.LANCZOS)


def plain(size):
    """The original icon: bold "ST" in orange on black (see the SVG in head.html)."""
    from PIL import ImageDraw, ImageFont
    w = 512
    img = Image.new("RGB", (w, w), "#111111")
    font = ImageFont.truetype(FONT, w * 18 // 32)
    ImageDraw.Draw(img).text((w // 2, w * 23 // 32), "ST", font=font, fill="#ff4a1c", anchor="ms")
    return img.resize((size, size), Image.LANCZOS)


def wordmark(size, height=None):
    """ "SOME / TOTAL" in orange on black: the phone icon (square) and, wider,
    the default link-preview image."""
    from PIL import ImageDraw, ImageFont
    w = 1024
    h = round(w * height / size) if height else w
    img = Image.new("RGB", (w, h), "#111111")
    d = ImageDraw.Draw(img)
    path = FONT
    # Size the type so TOTAL (the wider word) fills 78% of the width.
    font = ImageFont.truetype(path, 100)
    font = ImageFont.truetype(path, int(100 * min(w * 0.8, h * 1.0) / d.textlength("TOTAL", font=font)))
    asc = font.getbbox("SOME")[3] - font.getbbox("SOME")[1]
    gap = asc * 0.22
    top = (h - (2 * asc + gap)) / 2
    d.text((w / 2, top + asc), "SOME", font=font, fill="#ff4a1c", anchor="ms")
    d.text((w / 2, top + 2 * asc + gap), "TOTAL", font=font, fill="#ff4a1c", anchor="ms")
    return img.resize((size, height or size), Image.LANCZOS)


def stacked(size, margin=0.08, gap=0.05, stretch=1.2):
    """Phone icon: SOME over TOTAL, justified. Both words are the same height
    and the same width: SOME, the shorter word, is letter-spaced out to match
    TOTAL. `stretch` makes the letters that much taller than normal."""
    from PIL import ImageDraw, ImageFont
    font = ImageFont.truetype(FONT, 800)

    def glyph(ch):
        bb = font.getbbox(ch)
        m = Image.new("L", (bb[2] + 50, bb[3] + 50), 0)
        ImageDraw.Draw(m).text((0, 0), ch, font=font, fill=255)
        return m.crop(m.getbbox())

    w = 1024
    inner, g = w * (1 - 2 * margin), w * gap
    # Lay TOTAL out normally (with the font's own spacing and kerning).
    bb = font.getbbox("TOTAL")
    total = Image.new("L", (bb[2] + 50, bb[3] + 50), 0)
    ImageDraw.Draw(total).text((0, 0), "TOTAL", font=font, fill=255)
    total = total.crop(total.getbbox())
    scale = inner / total.width
    cap = total.height  # cap height at size 800
    # SOME: same size, letters spread evenly so the word is as wide as TOTAL.
    letters = [glyph(c) for c in "SOME"]
    space = (total.width - sum(x.width for x in letters)) / (len(letters) - 1)
    some = Image.new("L", total.size, 0)
    x = 0.0
    for gl in letters:
        some.paste(gl, (round(x), cap - gl.height if gl.height <= cap else 0))
        x += gl.width + space
    some = some.crop(some.getbbox())
    words = [some, total]
    h = round(cap * scale * stretch)
    words = [x.resize((round(inner), round(x.height * scale * stretch)), Image.LANCZOS) for x in words]
    img = Image.new("RGB", (w, w), "#111111")
    y = (w - 2 * h - g) / 2
    for x in words:
        img.paste(Image.new("RGB", x.size, "#ff4a1c"), (round((w - x.width) / 2), round(y)), x)
        y += h + g
    return img.resize((size, size), Image.LANCZOS)


def main():
    style = sys.argv[1] if len(sys.argv) > 1 else "plain"
    mask = letters()
    if style == "plain":
        small = plain
    else:
        bg, fg = STYLES[style]
        small = lambda size: tile(mask, size, bg, fg)
    small(256).save(os.path.join(ROOT, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    small(32).save(os.path.join(ROOT, "favicon-32.png"))
    big = stacked if style == "plain" else small
    big(180).save(os.path.join(ROOT, "apple-touch-icon.png"))
    big(192).save(os.path.join(ROOT, "icon-192.png"))
    big(512).save(os.path.join(ROOT, "icon-512.png"))
    wordmark(1200, 630).save(os.path.join(ROOT, "images", "some-total-share.png"))
    print(f"Made the {style} icons.")


if __name__ == "__main__":
    main()
