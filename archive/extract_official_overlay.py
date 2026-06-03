#!/usr/bin/env python3
"""Composite an extracted official Riftbound-style card overlay onto custom art.

This is intentionally different from make_card_overlay.py: it uses pixels from
an official card image for the UI/text/ornaments wherever possible, then uses a
small measured translucent panel reconstruction for the dark rules area where a
pure pixel copy would drag the official artwork along with it.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


REF_SIZE = (744, 1039)
OUTPUT_H = 2400
OUTPUT_W = round(OUTPUT_H * REF_SIZE[0] / REF_SIZE[1])


def parse_args():
    parser = argparse.ArgumentParser(description="Extract official card overlay pixels onto custom art.")
    parser.add_argument("--art", default="C:/Users/leric/Downloads/irel1.jpg")
    parser.add_argument("--reference", default="reference_irelia_fervent_card.webp")
    parser.add_argument("--out", default="final_cards/irelia_official_overlay_extracted.png")
    parser.add_argument("--debug-mask", default="final_cards/irelia_official_overlay_mask.png")
    return parser.parse_args()


def cover_resize(image: Image.Image, size: tuple[int, int], y_bias: float = 0.0) -> Image.Image:
    src_w, src_h = image.size
    dst_w, dst_h = size
    scale = max(dst_w / src_w, dst_h / src_h)
    new_w, new_h = round(src_w * scale), round(src_h * scale)
    resized = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - dst_w) // 2
    top = round((new_h - dst_h) * (0.5 + y_bias))
    top = max(0, min(new_h - dst_h, top))
    return resized.crop((left, top, left + dst_w, top + dst_h))


def rounded_card_mask(size: tuple[int, int]) -> Image.Image:
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    r = round(size[0] * 0.037)
    draw.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=r, fill=255)
    return mask


def scale_box(box):
    sx = OUTPUT_W / REF_SIZE[0]
    sy = OUTPUT_H / REF_SIZE[1]
    x1, y1, x2, y2 = box
    return (round(x1 * sx), round(y1 * sy), round(x2 * sx), round(y2 * sy))


def add_region(mask: Image.Image, box, value=255):
    draw = ImageDraw.Draw(mask)
    draw.rectangle(scale_box(box), fill=value)


def build_color_mask(ref_scaled: Image.Image) -> Image.Image:
    """Detect hard UI pixels: gold, green nameplate, white text, and black bars."""
    rgba = ref_scaled.convert("RGBA")
    pix = rgba.load()
    w, h = rgba.size
    mask = Image.new("L", (w, h), 0)
    out = mask.load()

    for y in range(h):
        yr = y / h
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a < 20:
                continue
            mx = 0

            # Gold UI strokes, numbers, corner ornaments, footer gem. Keep it
            # mostly to real UI zones so character/art gold does not leak in.
            in_gold_ui_zone = (
                yr < 0.18
                or yr > 0.50
                or x < w * 0.08
                or x > w * 0.92
            )
            if in_gold_ui_zone and r > 145 and g > 105 and b < 100 and abs(r - g) < 105:
                mx = 255

            # Green nameplate and keyword box.
            if g > 95 and g > r * 1.15 and g > b * 1.25:
                mx = 255

            # White rules/name/footer text, constrained away from pale art area.
            if r > 215 and g > 215 and b > 200 and yr > 0.50:
                mx = 255

            # Dark type bar and some dark lower panel UI.
            if r < 38 and g < 35 and b < 60 and 0.49 < yr < 0.62:
                mx = 255

            if mx:
                out[x, y] = mx

    # Clean up isolated art speckles, but keep thin UI strokes.
    mask = mask.filter(ImageFilter.MaxFilter(3))
    mask = mask.filter(ImageFilter.MinFilter(3))
    return mask


def build_measured_masks(ref_scaled: Image.Image) -> tuple[Image.Image, Image.Image]:
    hard_mask = build_color_mask(ref_scaled)
    panel_mask = Image.new("L", (OUTPUT_W, OUTPUT_H), 0)

    # Measured from the official reference card. These regions are where the
    # source uses translucent panels; copying pixels would include source art, so
    # we reconstruct their translucency while still using official text pixels.
    panel_regions = [
        (0, 550, 744, 875),    # main rules panel
        (48, 761, 672, 838),   # flavor strip
        (0, 524, 460, 606),    # type/name transition backing
    ]
    for box in panel_regions:
        add_region(panel_mask, box, 255)

    # Regions where we deliberately copy entire official pixels because they are
    # mostly opaque UI and this preserves exact shapes.
    hard_regions = [
        (0, 0, 160, 156),      # cost widget
        (548, 24, 733, 150),   # stat widget
        (0, 520, 475, 635),    # type bar + green nameplate
        (10, 900, 735, 1039),  # bottom gold frame/footer
    ]
    for box in hard_regions:
        add_region(hard_mask, box, 255)

    return hard_mask, panel_mask


def reconstruct_panels(size: tuple[int, int]) -> Image.Image:
    overlay = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    sx = size[0] / REF_SIZE[0]
    sy = size[1] / REF_SIZE[1]

    def rect(ref_box, color):
        x1, y1, x2, y2 = scale_box(ref_box)
        draw.rectangle((x1, y1, x2, y2), fill=color)

    # Color/alpha tuned from official card. These are deliberately close to
    # the printed panels, while avoiding source-art contamination.
    rect((0, 550, 744, 875), (18, 13, 44, 178))
    rect((0, 710, 744, 875), (42, 20, 88, 165))
    rect((48, 761, 672, 838), (35, 35, 40, 112))
    rect((0, 524, 460, 606), (20, 16, 32, 150))
    return overlay.filter(ImageFilter.GaussianBlur(max(0.4, sx * 0.2)))


def composite(reference_path: Path, art_path: Path, out_path: Path, debug_mask_path: Path):
    ref = Image.open(reference_path).convert("RGBA")
    ref_scaled = ref.resize((OUTPUT_W, OUTPUT_H), Image.Resampling.LANCZOS)
    art = cover_resize(Image.open(art_path).convert("RGBA"), (OUTPUT_W, OUTPUT_H), y_bias=0.0)

    hard_mask, panel_mask = build_measured_masks(ref_scaled)
    hard_mask = hard_mask.filter(ImageFilter.GaussianBlur(0.25))

    base = Image.alpha_composite(art, reconstruct_panels((OUTPUT_W, OUTPUT_H)))
    extracted = Image.new("RGBA", (OUTPUT_W, OUTPUT_H), (0, 0, 0, 0))
    extracted.paste(ref_scaled, (0, 0), hard_mask)
    result = Image.alpha_composite(base, extracted)

    # Use exact official rounded-corner silhouette and border from the source.
    card_mask = rounded_card_mask((OUTPUT_W, OUTPUT_H))
    shaped = Image.new("RGBA", (OUTPUT_W, OUTPUT_H), (0, 0, 0, 0))
    shaped.paste(result, (0, 0), card_mask)
    border_mask = build_color_mask(ref_scaled.crop((0, 0, OUTPUT_W, OUTPUT_H)))
    # The edge border is part of the official art but not always detected, so
    # draw a subtle final outline matching the reference's dark card edge.
    bdraw = ImageDraw.Draw(shaped)
    bdraw.rounded_rectangle((2, 2, OUTPUT_W - 3, OUTPUT_H - 3), radius=round(OUTPUT_W * 0.037), outline=(20, 16, 42, 255), width=max(4, round(OUTPUT_W * 0.006)))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    shaped.convert("RGB").save(out_path, quality=96)

    debug = Image.merge("RGBA", [hard_mask, panel_mask, Image.new("L", hard_mask.size, 0), Image.new("L", hard_mask.size, 210)])
    debug.save(debug_mask_path)


def main() -> int:
    args = parse_args()
    composite(Path(args.reference), Path(args.art), Path(args.out), Path(args.debug_mask))
    print(f"Wrote {args.out}")
    print(f"Wrote {args.debug_mask}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
