#!/usr/bin/env python3
from pathlib import Path

from PIL import Image, ImageDraw


def cover_resize(image, size):
    sw, sh = image.size
    dw, dh = size
    scale = max(dw / sw, dh / sh)
    nw, nh = round(sw * scale), round(sh * scale)
    resized = image.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - dw) // 2
    top = (nh - dh) // 2
    return resized.crop((left, top, left + dw, top + dh))


src = Image.open("ai_overlay_attempts/overlay_ai_attempt_02_01.jpg").convert("RGBA")
w, h = src.size
pix = src.load()
alpha = Image.new("L", (w, h), 0)
apix = alpha.load()

for y in range(h):
    yr = y / h
    for x in range(w):
        r, g, b, _ = pix[x, y]
        mx, mn = max(r, g, b), min(r, g, b)
        sat = mx - mn
        keep = False

        # Colored UI: gold, green, blue/red/yellow icons.
        if sat > 28:
            keep = True

        # White text and numbers, mostly lower card plus stat/cost.
        if r > 205 and g > 205 and b > 205 and (yr > 0.48 or yr < 0.18):
            keep = True

        # Preserve translucent rules/flavor panels in measured lower regions.
        if 0.62 < yr < 0.95:
            # Avoid preserving the raw checkerboard everywhere; keep darker panel-like pixels.
            if mx < 105 or sat > 10:
                keep = True

        # Preserve top cost shadow region.
        if x < w * 0.22 and y < h * 0.18 and mx < 185:
            keep = True

        if keep:
            # Stronger alpha for UI colors, softer for panels/shadows.
            apix[x, y] = 255 if sat > 28 or mx > 180 else 175

# Smooth JPEG/checker damage.
alpha = alpha.filter(ImageFilter.MinFilter(3)) if False else alpha

overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
overlay.paste(src, (0, 0), alpha)

out_dir = Path("final_cards")
out_dir.mkdir(exist_ok=True)
overlay.save(out_dir / "ai_extracted_overlay_cleaned.png")

art = cover_resize(Image.open(r"C:\Users\leric\Downloads\irel1.jpg").convert("RGBA"), (w, h))
result = Image.alpha_composite(art, overlay)
draw = ImageDraw.Draw(result)
draw.rounded_rectangle((2, 2, w - 3, h - 3), radius=32, outline=(22, 17, 45, 255), width=5)
result.convert("RGB").save(out_dir / "irelia_ai_extracted_overlay_composite.png", quality=96)
print(out_dir / "ai_extracted_overlay_cleaned.png")
print(out_dir / "irelia_ai_extracted_overlay_composite.png")
