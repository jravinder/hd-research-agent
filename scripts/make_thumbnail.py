"""Generate the 560x280 Kaggle Writeup thumbnail for HD Research Hub.

Sunrise Hope palette: warm parchment background, amber gradient,
stone-dark headline, gold accents. No teal. No em dashes. No clip-art.

Run:
    python3 scripts/make_thumbnail.py
Writes media/kaggle-thumbnail.png (560 x 280, RGB).
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "media" / "kaggle-thumbnail.png"
OUT.parent.mkdir(exist_ok=True)

W, H = 560, 280

# Sunrise Hope palette
BG_TOP    = (255, 244, 199)  # warm cream
BG_BOTTOM = (253, 217, 137)  # warm amber wash
AMBER     = (245, 158, 11)
AMBER_DK  = (146, 64, 14)
STONE     = (28, 25, 23)
STONE_MD  = (87, 83, 78)
WHITE     = (255, 255, 255)


def _font(size: int, weight: str = "Regular") -> ImageFont.FreeTypeFont:
    candidates = [
        f"/System/Library/Fonts/Supplemental/Inter-{weight}.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Inter.ttc",
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _gradient(w: int, h: int, top: tuple, bottom: tuple) -> Image.Image:
    img = Image.new("RGB", (w, h), top)
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(top[0] * (1 - t) + bottom[0] * t)
        g = int(top[1] * (1 - t) + bottom[1] * t)
        b = int(top[2] * (1 - t) + bottom[2] * t)
        for x in range(w):
            px[x, y] = (r, g, b)
    return img


def _rounded_rect(d: ImageDraw.ImageDraw, xy, radius: int, fill, outline=None, width=1):
    d.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def main() -> None:
    img = _gradient(W, H, BG_TOP, BG_BOTTOM)
    d = ImageDraw.Draw(img, "RGBA")

    # Subtle sun ring in the upper right
    cx, cy, R = 480, 60, 100
    for i in range(R, 0, -2):
        alpha = max(0, int(40 * (1 - i / R)))
        d.ellipse((cx - i, cy - i, cx + i, cy + i), fill=(255, 230, 160, alpha))

    # Eyebrow chip — "GEMMA 4 GOOD HACKATHON · HEALTH & SCIENCES"
    eyebrow_font = _font(11, "Bold")
    eyebrow = "GEMMA 4 GOOD HACKATHON  ·  HEALTH & SCIENCES"
    ex_w = d.textlength(eyebrow, font=eyebrow_font)
    pad_x, pad_y = 14, 7
    pill_x0 = 28
    pill_y0 = 28
    pill_x1 = pill_x0 + ex_w + pad_x * 2
    pill_y1 = pill_y0 + 26
    _rounded_rect(d, (pill_x0, pill_y0, pill_x1, pill_y1), radius=999,
                  fill=(255, 255, 255, 235), outline=(245, 222, 179, 255), width=1)
    d.text((pill_x0 + pad_x, pill_y0 + pad_y + 1), eyebrow, font=eyebrow_font, fill=AMBER_DK)

    # H1 — main headline
    h1_font = _font(26, "Bold")
    h1_line_1 = "Helping people make sense of"
    h1_line_2 = "Huntington's Disease."
    d.text((28, 78), h1_line_1, font=h1_font, fill=STONE)
    d.text((28, 110), h1_line_2, font=h1_font, fill=STONE)

    # Subhead — one sentence
    sub_font = _font(13, "Regular")
    sub = "Patients, families, caregivers, researchers. Chat with the actual"
    sub2 = "papers in your language. Powered by Gemma 4."
    d.text((28, 152), sub, font=sub_font, fill=STONE_MD)
    d.text((28, 170), sub2, font=sub_font, fill=STONE_MD)

    # Bottom row — three small chip-style markers
    chip_font = _font(11, "Bold")
    chips = [
        ("Gemma 4", AMBER, WHITE),
        ("native function calling", (255, 255, 255), AMBER_DK),
        ("multimodal", (255, 255, 255), AMBER_DK),
        ("22 languages", (255, 255, 255), AMBER_DK),
    ]
    x_cursor = 28
    y_chip = 210
    for label, bg, fg in chips:
        w = d.textlength(label, font=chip_font)
        cw = int(w) + 18
        _rounded_rect(d, (x_cursor, y_chip, x_cursor + cw, y_chip + 22), radius=999,
                      fill=bg, outline=(245, 222, 179, 255), width=1)
        d.text((x_cursor + 9, y_chip + 5), label, font=chip_font, fill=fg)
        x_cursor += cw + 8

    # URL footer — bottom-right
    url_font = _font(14, "Bold")
    url = "hdresearch.xyz"
    url_w = d.textlength(url, font=url_font)
    d.text((W - url_w - 28, H - 30), url, font=url_font, fill=AMBER_DK)

    img.save(OUT, format="PNG", optimize=True)
    print(f"saved: {OUT}")


if __name__ == "__main__":
    main()
