#!/usr/bin/env python3
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter


def cover_resize(image, size):
    sw, sh = image.size
    dw, dh = size
    scale = max(dw / sw, dh / sh)
    nw, nh = round(sw * scale), round(sh * scale)
    resized = image.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - dw) // 2
    top = (nh - dh) // 2
    return resized.crop((left, top, left + dw, top + dh))


def chroma_key(src: Image.Image, key: tuple[int, int, int], tolerance=88, spill=55) -> Image.Image:
    src = src.convert("RGBA")
    w, h = src.size
    pix = src.load()
    alpha = Image.new("L", (w, h), 0)
    apix = alpha.load()
    kr, kg, kb = key
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            dist = ((r - kr) ** 2 + (g - kg) ** 2 + (b - kb) ** 2) ** 0.5
            # Strong blue/green/magenta backgrounds disappear. UI/text remains.
            if dist < tolerance or (b > 135 and b > r * 1.25 and b > g * 1.15):
                aa = 0
            elif dist < tolerance + spill:
                aa = round(255 * (dist - tolerance) / spill)
            else:
                aa = 255

            # Keep deliberate blue mana icon if it is small and in rules area by
            # preserving saturated cyan/teal pixels that are not pure key blue.
            if 0.58 < y / h < 0.75 and b > 120 and g > 70 and r < 110:
                if abs(b - g) < 95:
                    aa = max(aa, 235)
            apix[x, y] = aa
    alpha = alpha.filter(ImageFilter.GaussianBlur(0.6))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(src, (0, 0), alpha)
    return out


def remove_art_remnants(overlay: Image.Image) -> Image.Image:
    """Manually mask obvious silhouette remnants from chroma attempt 5."""
    mask = overlay.getchannel("A")
    draw = ImageDraw.Draw(mask)
    w, h = overlay.size
    # Attempt 5 has a remaining dark silhouette near lower right; erase most of
    # it while keeping official lower panels/text.
    draw.polygon(
        [
            (round(w * 0.62), round(h * 0.54)),
            (round(w * 0.95), round(h * 0.54)),
            (round(w * 0.95), round(h * 0.78)),
            (round(w * 0.82), round(h * 0.76)),
            (round(w * 0.70), round(h * 0.70)),
            (round(w * 0.62), round(h * 0.62)),
        ],
        fill=0,
    )
    # Restore the right gold vertical line area after erasing silhouette.
    # It is left intact by source alpha elsewhere.
    overlay.putalpha(mask)
    return overlay


def main():
    out_dir = Path("final_cards")
    out_dir.mkdir(exist_ok=True)
    src = Image.open("ai_overlay_attempts_chroma/overlay_ai_attempt_05_01.jpg")
    overlay = chroma_key(src, (0, 0, 255), tolerance=105, spill=72)
    # Do not over-mask by default; attempt 5 is mostly clean.
    art = cover_resize(Image.open(r"C:\Users\leric\Downloads\irel1.jpg").convert("RGBA"), overlay.size)
    panel = Image.new("RGBA", overlay.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(panel)
    w, h = overlay.size
    # Restore official-like translucent dark areas that chroma keying removes.
    d.rectangle((0, round(h * 0.626), w, round(h * 0.944)), fill=(15, 11, 35, 122))
    d.rectangle((0, round(h * 0.804), w, round(h * 0.944)), fill=(42, 20, 86, 112))
    d.rectangle((round(w * 0.06), round(h * 0.804), round(w * 0.83), round(h * 0.875)), fill=(25, 25, 30, 92))
    d.rectangle((0, round(h * 0.542), round(w * 0.53), round(h * 0.625)), fill=(16, 13, 30, 110))
    panel = panel.filter(ImageFilter.GaussianBlur(1.2))
    result = Image.alpha_composite(art, panel)
    result = Image.alpha_composite(result, overlay)

    overlay.save(out_dir / "ai_overlay_attempt_05_keyed.png")
    result.convert("RGB").save(out_dir / "irelia_ai_overlay_attempt_05_composite.png", quality=96)
    print(out_dir / "ai_overlay_attempt_05_keyed.png")
    print(out_dir / "irelia_ai_overlay_attempt_05_composite.png")


if __name__ == "__main__":
    main()
