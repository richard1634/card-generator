#!/usr/bin/env python3
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


def cover_resize(image, size):
    sw, sh = image.size
    dw, dh = size
    scale = max(dw / sw, dh / sh)
    nw, nh = round(sw * scale), round(sh * scale)
    resized = image.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - dw) // 2
    top = (nh - dh) // 2
    return resized.crop((left, top, left + dw, top + dh))


src = Image.open("ai_overlay_attempts_chroma/overlay_ai_attempt_02_01.jpg").convert("RGBA")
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

        # Colored UI: gold, green, gem/icons.
        if sat > 26:
            keep = True

        # White text/numbers.
        if r > 205 and g > 205 and b > 195 and (yr > 0.48 or yr < 0.18):
            keep = True

        # Black type strip/name strip only; avoid lower checker panel.
        if 0.515 < yr < 0.655 and mx < 85:
            keep = True

        # Footer text.
        if yr > 0.955 and mx > 150:
            keep = True

        if keep:
            apix[x, y] = 255

# Smooth jagged JPEG key edges lightly.
alpha = alpha.filter(ImageFilter.GaussianBlur(0.35))
overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
overlay.paste(src, (0, 0), alpha)

panel = Image.new("RGBA", (w, h), (0, 0, 0, 0))
d = ImageDraw.Draw(panel)
d.rectangle((0, round(h * 0.635), w, round(h * 0.949)), fill=(17, 12, 38, 142))
d.rectangle((0, round(h * 0.805), w, round(h * 0.949)), fill=(43, 20, 90, 118))
d.rectangle((round(w * 0.055), round(h * 0.807), round(w * 0.83), round(h * 0.875)), fill=(30, 30, 34, 104))
d.rectangle((0, round(h * 0.532), round(w * 0.54), round(h * 0.642)), fill=(17, 13, 34, 112))
panel = panel.filter(ImageFilter.GaussianBlur(1.0))

out_dir = Path("final_cards")
out_dir.mkdir(exist_ok=True)
overlay.save(out_dir / "hybrid_ai_overlay_clean.png")
art = cover_resize(Image.open(r"C:\Users\leric\Downloads\irel1.jpg").convert("RGBA"), (w, h))
result = Image.alpha_composite(art, panel)
result = Image.alpha_composite(result, overlay)
draw = ImageDraw.Draw(result)
draw.rounded_rectangle((2, 2, w - 3, h - 3), radius=30, outline=(22, 17, 45, 255), width=5)
result.convert("RGB").save(out_dir / "irelia_hybrid_ai_overlay_final.png", quality=96)
print(out_dir / "hybrid_ai_overlay_clean.png")
print(out_dir / "irelia_hybrid_ai_overlay_final.png")
