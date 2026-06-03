#!/usr/bin/env python3
"""Build a cleaner Riftbound-style Irelia card from template assets and live text."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "final_cards"
W, H = 745, 1040

ART_PATH = Path(r"C:\Users\leric\Downloads\irel1.jpg")
TEMPLATE_PATH = ROOT / "template_champion_calm.png"
REF_PATH = ROOT / "reference_irelia_fervent_card.webp"

FONTS = ROOT / "maker_fonts"
BEBAS = FONTS / "0f58fb07ab5ab6ae-s.p.ttf"
GALDER = FONTS / "c153a59176b32890-s.p.ttf"
HACK = FONTS / "3c13bf98480b8e31-s.p.ttf"
GEORGIA_BOLD = Path(r"C:\Windows\Fonts\georgiab.ttf")
ARIAL_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")

WHITE = (250, 248, 236, 255)
GOLD = (218, 179, 55, 255)
LIME = (184, 213, 50, 255)


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", size)


def cover_resize(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    sw, sh = image.size
    dw, dh = size
    scale = max(dw / sw, dh / sh)
    nw, nh = math.ceil(sw * scale), math.ceil(sh * scale)
    resized = image.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - dw) // 2
    top = (nh - dh) // 2
    return resized.crop((left, top, left + dw, top + dh))


def xy(scale: int, *values: int | float) -> tuple[int, ...]:
    return tuple(round(v * scale) for v in values)


def draw_text(
    draw: ImageDraw.ImageDraw,
    pos: tuple[int, int],
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill=WHITE,
    anchor: str | None = None,
    stroke: int = 0,
    stroke_fill=(0, 0, 0, 165),
) -> None:
    draw.text(pos, text, font=fnt, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)


def cleaned_template(scale: int) -> Image.Image:
    template = Image.open(TEMPLATE_PATH).convert("RGBA").resize((W * scale, H * scale), Image.Resampling.LANCZOS)
    pix = template.load()
    for y in range(template.height):
        for x in range(template.width):
            r, g, b, a = pix[x, y]
            # The fan template has an opaque black base. Remove only that base;
            # keep translucent lower panels and colored/gold UI pixels.
            if a > 245 and r < 10 and g < 10 and b < 10:
                pix[x, y] = (r, g, b, 0)
    return template


def icon_crop(ref: Image.Image, box: tuple[int, int, int, int], scale: int) -> Image.Image:
    icon = ref.crop(box).convert("RGBA")
    pix = icon.load()
    for y in range(icon.height):
        for x in range(icon.width):
            r, g, b, a = pix[x, y]
            keep = max(r, g, b) > 110 and (abs(r - g) > 18 or abs(g - b) > 18 or max(r, g, b) > 215)
            pix[x, y] = (r, g, b, 255 if keep else 0)
    icon = icon.filter(ImageFilter.UnsharpMask(radius=0.6, percent=180, threshold=2))
    return icon.resize((icon.width * scale, icon.height * scale), Image.Resampling.LANCZOS)


def draw_shield_icon(draw: ImageDraw.ImageDraw, x: int, y: int, scale: int, fill=WHITE) -> None:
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
    draw.line(pts + [pts[0]], fill=fill, width=max(1, 2 * scale), joint="curve")
    draw.line((x + 12 * scale, y + 7 * scale, x + 12 * scale, y + 24 * scale), fill=fill, width=max(1, 2 * scale))


def draw_diamond(draw: ImageDraw.ImageDraw, cx: int, cy: int, scale: int, fill=GOLD) -> None:
    r = 4 * scale
    draw.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=fill)


def render_overlay(scale: int = 4) -> Image.Image:
    overlay = Image.new("RGBA", (W * scale, H * scale), (0, 0, 0, 0))
    overlay.alpha_composite(cleaned_template(scale))
    draw = ImageDraw.Draw(overlay)

    # Remove the template placeholder type text, then rebuild the official line.
    draw.polygon(
        [xy(scale, 73, 542), xy(scale, 430, 542), xy(scale, 415, 578), xy(scale, 73, 578)],
        fill=(10, 10, 18, 238),
    )

    panel = Image.new("RGBA", overlay.size, (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(panel)
    pdraw.rectangle(xy(scale, 0, 658, W, 940), fill=(10, 8, 28, 112))
    pdraw.rectangle(xy(scale, 0, 808, W, 940), fill=(42, 18, 84, 82))
    pdraw.rectangle(xy(scale, 62, 887, 606, 943), fill=(13, 14, 20, 126))
    panel = panel.filter(ImageFilter.GaussianBlur(1.2 * scale))
    overlay.alpha_composite(panel)
    draw = ImageDraw.Draw(overlay)

    name_font = font(GEORGIA_BOLD, 41 * scale)
    bebas_22 = font(BEBAS, 22 * scale)
    bebas_26 = font(BEBAS, 26 * scale)
    number_font = font(ARIAL_BOLD, 54 * scale)
    body = font(GALDER, 31 * scale)
    body_small = font(GALDER, 28 * scale)
    keyword = font(BEBAS, 28 * scale)
    footer = font(HACK, 13 * scale)

    draw.ellipse(xy(scale, 52, 48, 121, 118), fill=(31, 27, 56, 238))
    draw_text(draw, xy(scale, 86, 83), "5", number_font, fill=WHITE, anchor="mm", stroke=1 * scale)
    draw_text(draw, xy(scale, 642, 84), "4", number_font, fill=GOLD, anchor="mm")

    draw_text(draw, xy(scale, 83, 548), "CHAMPION UNIT", bebas_22, fill=GOLD, stroke=1 * scale)
    draw_diamond(draw, *xy(scale, 199, 561), scale=scale)
    draw_text(draw, xy(scale, 214, 548), "IRELIA", bebas_22, fill=GOLD, stroke=1 * scale)
    draw_diamond(draw, *xy(scale, 275, 561), scale=scale)
    draw_text(draw, xy(scale, 290, 548), "IONIA", bebas_22, fill=GOLD, stroke=1 * scale)
    draw_text(draw, xy(scale, 83, 602), "Irelia", name_font, fill=WHITE, stroke=1 * scale)
    draw_text(draw, xy(scale, 83, 642), "FERVENT", bebas_26, fill=WHITE, stroke=1 * scale)

    kx, ky = xy(scale, 82, 714)
    kw, kh = xy(scale, 98, 31)
    draw.polygon([(kx, ky), (kx + kw, ky), (kx + kw - 9 * scale, ky + kh), (kx - 7 * scale, ky + kh)], fill=LIME)
    draw_text(draw, (kx + 7 * scale, ky - 3 * scale), "DEFLECT", keyword, fill=(28, 37, 34, 255))

    ref = Image.open(REF_PATH).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    rune = icon_crop(ref, (424, 708, 449, 733), scale)

    italic = font(GALDER, 30 * scale)
    draw_text(draw, xy(scale, 188, 704), "(Opponents must pay", italic, fill=WHITE, stroke=1 * scale)
    overlay.alpha_composite(rune, xy(scale, 417, 707))
    draw_text(draw, xy(scale, 454, 704), "to choose me", italic, fill=WHITE, stroke=1 * scale)
    draw_text(draw, xy(scale, 82, 738), "with a spell or ability.)", italic, fill=WHITE, stroke=1 * scale)

    draw_text(draw, xy(scale, 82, 790), "When you choose or ready me, give me +1", body, fill=WHITE, stroke=1 * scale)
    draw_shield_icon(draw, *xy(scale, 550, 786), scale=scale)
    draw_text(draw, xy(scale, 82, 830), "this turn.", body, fill=WHITE, stroke=1 * scale)
    draw_text(draw, xy(scale, 86, 907), '"Everyone has a purpose."', body_small, fill=(236, 235, 226, 255), stroke=1 * scale)

    draw_text(draw, xy(scale, 36, 1005), "SFD  -  225*/221", footer, fill=WHITE)
    draw_text(draw, xy(scale, 532, 1005), "/ Bo Chen  -  (c)2025 RGI", footer, fill=WHITE)
    return overlay


def render_card(scale: int = 4) -> tuple[Image.Image, Image.Image]:
    overlay = render_overlay(scale)
    art = cover_resize(Image.open(ART_PATH).convert("RGBA"), (W * scale, H * scale))

    vignette = Image.new("RGBA", art.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette)
    for y in range(H * scale):
        t = max(0, (y - 560 * scale) / (420 * scale))
        if t:
            vd.line((0, y, W * scale, y), fill=(0, 0, 0, min(95, round(t * 82))))
    art = Image.alpha_composite(art, vignette)
    return overlay, Image.alpha_composite(art, overlay)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    overlay4, card4 = render_card(scale=4)
    overlay1 = overlay4.resize((W, H), Image.Resampling.LANCZOS)
    card1 = card4.resize((W, H), Image.Resampling.LANCZOS)
    overlay2 = overlay4.resize((W * 2, H * 2), Image.Resampling.LANCZOS)
    card2 = card4.resize((W * 2, H * 2), Image.Resampling.LANCZOS)

    overlay1.save(OUT / "irelia_hybrid_template_text_overlay.png")
    card1.save(OUT / "irelia_hybrid_template_text_card.png")
    overlay2.save(OUT / "irelia_hybrid_template_text_overlay_2x.png")
    card2.save(OUT / "irelia_hybrid_template_text_card_2x.png")
    print(OUT / "irelia_hybrid_template_text_overlay.png")
    print(OUT / "irelia_hybrid_template_text_card.png")
    print(OUT / "irelia_hybrid_template_text_overlay_2x.png")
    print(OUT / "irelia_hybrid_template_text_card_2x.png")


if __name__ == "__main__":
    main()
