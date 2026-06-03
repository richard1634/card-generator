#!/usr/bin/env python3
"""Key the AI white-background overlay and restamp crisp text over user art."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "final_cards"
OVERLAY_SRC = ROOT / "ai_overlay_bw" / "overlay_white_01.jpg"
ART = Path(r"C:\Users\leric\Downloads\irel1.jpg")
REF = ROOT / "reference_irelia_fervent_card.webp"

FONTS = ROOT / "maker_fonts"
BEBAS = FONTS / "0f58fb07ab5ab6ae-s.p.ttf"
GALDER = FONTS / "c153a59176b32890-s.p.ttf"
HACK = FONTS / "3c13bf98480b8e31-s.p.ttf"
GEORGIA_BOLD = Path(r"C:\Windows\Fonts\georgiab.ttf")
ARIAL_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")

WHITE = (250, 248, 238, 255)
GOLD = (220, 180, 56, 255)
LIME = (184, 213, 50, 255)


def font(path: Path, size: int):
    return ImageFont.truetype(str(path if path.exists() else Path(r"C:\Windows\Fonts\arial.ttf")), size)


def cover_resize(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    sw, sh = image.size
    dw, dh = size
    scale = max(dw / sw, dh / sh)
    nw, nh = math.ceil(sw * scale), math.ceil(sh * scale)
    resized = image.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - dw) // 2
    top = (nh - dh) // 2
    return resized.crop((left, top, left + dw, top + dh))


def p(size, x, y):
    w, h = size
    return round(x * w / 745), round(y * h / 1040)


def box(size, x1, y1, x2, y2):
    return (*p(size, x1, y1), *p(size, x2, y2))


def key_white(src: Image.Image) -> Image.Image:
    src = src.convert("RGBA")
    w, h = src.size
    pix = src.load()
    alpha = Image.new("L", (w, h), 0)
    ap = alpha.load()
    for y in range(h):
        for x in range(w):
            r, g, b, _ = pix[x, y]
            mx, mn = max(r, g, b), min(r, g, b)
            sat = mx - mn
            # Keep colored/gold/green UI and genuinely dark panels; drop white
            # matte and pale gray shadows that Gemini left behind.
            keep = sat > 26 or mx < 160
            if keep:
                # Soften pale low-saturation shadows heavily.
                if sat < 26 and mx > 135:
                    a = 80
                else:
                    a = 255
            else:
                a = 0
            ap[x, y] = a
    alpha = alpha.filter(ImageFilter.GaussianBlur(0.45))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(src, (0, 0), alpha)
    return out


def remove_gray_haze(overlay: Image.Image) -> Image.Image:
    """Erase Gemini's soft gray matte remnants while keeping real UI panels."""
    overlay = overlay.convert("RGBA")
    pix = overlay.load()
    w, h = overlay.size
    protected = [
        box((w, h), 72, 704, 696, 858),
        box((w, h), 72, 890, 614, 944),
        box((w, h), 20, 990, 720, 1032),
    ]
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a == 0:
                continue
            in_protected = any(x1 <= x <= x2 and y1 <= y <= y2 for x1, y1, x2, y2 in protected)
            mx, mn = max(r, g, b), min(r, g, b)
            sat = mx - mn
            # Pale or mid gray haze is not real overlay. Real overlay is either
            # saturated gold/green, very dark panel, or white text/icon.
            is_gray_haze = sat < 22 and 75 < mx < 225 and not in_protected
            is_soft_edge_haze = sat < 18 and a < 160 and not in_protected
            if is_gray_haze or is_soft_edge_haze:
                pix[x, y] = (r, g, b, 0)
    return overlay


def text(draw, pos, value, fnt, fill=WHITE, anchor=None, stroke=0):
    draw.text(pos, value, font=fnt, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 175))


def icon_crop(ref: Image.Image, crop_box, target_size):
    icon = ref.crop(crop_box).convert("RGBA")
    pix = icon.load()
    for y in range(icon.height):
        for x in range(icon.width):
            r, g, b, a = pix[x, y]
            keep = max(r, g, b) > 105 and (abs(r - g) > 18 or abs(g - b) > 18 or max(r, g, b) > 210)
            pix[x, y] = (r, g, b, 255 if keep else 0)
    return icon.resize(target_size, Image.Resampling.LANCZOS)


def draw_shield(draw, x, y, scale):
    pts = [
        (x + 12 * scale, y),
        (x + 23 * scale, y + 4 * scale),
        (x + 23 * scale, y + 18 * scale),
        (x + 17 * scale, y + 27 * scale),
        (x + 12 * scale, y + 31 * scale),
        (x + 7 * scale, y + 27 * scale),
        (x + 1 * scale, y + 18 * scale),
        (x + 1 * scale, y + 4 * scale),
    ]
    pts = [(round(px), round(py)) for px, py in pts]
    width = max(2, round(2 * scale))
    draw.line(pts + [pts[0]], fill=WHITE, width=width, joint="curve")
    draw.line((round(x + 12 * scale), round(y + 7 * scale), round(x + 12 * scale), round(y + 24 * scale)), fill=WHITE, width=width)


def restamp(card: Image.Image) -> Image.Image:
    size = card.size
    sx, sy = size[0] / 745, size[1] / 1040
    sc = (sx + sy) / 2
    draw = ImageDraw.Draw(card)

    # Blank the AI's fuzzy text with panels matching the official surfaces.
    draw.ellipse(box(size, 57, 54, 116, 117), fill=(28, 24, 58, 238))
    draw.rectangle(box(size, 614, 58, 682, 121), fill=(184, 146, 50, 145))
    draw.rectangle(box(size, 77, 548, 418, 575), fill=(12, 11, 20, 236))
    draw.polygon([p(size, 77, 590), p(size, 397, 590), p(size, 374, 664), p(size, 77, 664)], fill=(60, 151, 45, 248))
    draw.rectangle(box(size, 72, 704, 696, 858), fill=(18, 16, 32, 160))
    draw.rectangle(box(size, 72, 890, 614, 944), fill=(16, 16, 22, 158))
    draw.rectangle(box(size, 26, 993, 714, 1030), fill=(25, 20, 28, 88))

    number = font(ARIAL_BOLD, round(54 * sc))
    type_f = font(BEBAS, round(22 * sc))
    name_f = font(GEORGIA_BOLD, round(42 * sc))
    sub_f = font(BEBAS, round(26 * sc))
    keyword_f = font(BEBAS, round(28 * sc))
    body_f = font(GALDER, round(30 * sc))
    body_small = font(GALDER, round(28 * sc))
    footer_f = font(HACK, round(13 * sc))

    text(draw, p(size, 86, 84), "5", number, fill=WHITE, anchor="mm", stroke=1)
    text(draw, p(size, 644, 84), "4", number, fill=GOLD, anchor="mm")

    text(draw, p(size, 83, 548), "CHAMPION UNIT", type_f, fill=GOLD, stroke=1)
    for cx in [199, 275]:
        x, y = p(size, cx, 561)
        r = max(4, round(4 * sc))
        draw.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=GOLD)
    text(draw, p(size, 214, 548), "IRELIA", type_f, fill=GOLD, stroke=1)
    text(draw, p(size, 290, 548), "IONIA", type_f, fill=GOLD, stroke=1)
    text(draw, p(size, 83, 603), "Irelia", name_f, fill=WHITE, stroke=1)
    text(draw, p(size, 84, 643), "FERVENT", sub_f, fill=WHITE, stroke=1)

    kx, ky = p(size, 82, 714)
    kw, kh = round(98 * sx), round(31 * sy)
    draw.polygon([(kx, ky), (kx + kw, ky), (kx + kw - round(9 * sx), ky + kh), (kx - round(7 * sx), ky + kh)], fill=LIME)
    text(draw, (kx + round(7 * sx), ky - round(3 * sy)), "DEFLECT", keyword_f, fill=(27, 36, 33, 255))

    ref = Image.open(REF).convert("RGBA").resize((745, 1040), Image.Resampling.LANCZOS)
    rune = icon_crop(ref, (424, 708, 449, 733), (round(24 * sx), round(25 * sy)))
    text(draw, p(size, 188, 704), "(Opponents must pay", body_f, fill=WHITE, stroke=1)
    card.alpha_composite(rune, p(size, 417, 707))
    text(draw, p(size, 454, 704), "to choose me", body_f, fill=WHITE, stroke=1)
    text(draw, p(size, 82, 738), "with a spell or ability.)", body_f, fill=WHITE, stroke=1)
    text(draw, p(size, 82, 790), "When you choose or ready me, give me +1", body_f, fill=WHITE, stroke=1)
    draw_shield(draw, *p(size, 550, 786), scale=sc)
    text(draw, p(size, 82, 830), "this turn.", body_f, fill=WHITE, stroke=1)
    text(draw, p(size, 86, 907), '"Everyone has a purpose."', body_small, fill=(236, 235, 226, 255), stroke=1)
    text(draw, p(size, 36, 1005), "SFD  -  225*/221", footer_f, fill=WHITE)
    text(draw, p(size, 532, 1005), "/ Bo Chen  -  (c)2025 RGI", footer_f, fill=WHITE)
    return card


def main() -> int:
    OUT.mkdir(exist_ok=True)
    overlay = remove_gray_haze(key_white(Image.open(OVERLAY_SRC)))
    overlay.save(OUT / "irelia_ai_white_keyed_overlay.png")
    art = cover_resize(Image.open(ART).convert("RGBA"), overlay.size)
    card = Image.alpha_composite(art, overlay)
    card = restamp(card)
    card.convert("RGB").save(OUT / "irelia_ai_white_keyed_restamped_card.png", quality=96)
    card.resize((card.width * 2, card.height * 2), Image.Resampling.LANCZOS).convert("RGB").save(
        OUT / "irelia_ai_white_keyed_restamped_card_2x.png", quality=96
    )
    print(OUT / "irelia_ai_white_keyed_overlay.png")
    print(OUT / "irelia_ai_white_keyed_restamped_card.png")
    print(OUT / "irelia_ai_white_keyed_restamped_card_2x.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
