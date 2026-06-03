import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
IN_IMG = ROOT / "akali_card_overlay_custom_v2_4k" / "akali_custom_card_v2_02.jpg"
OUT_DIR = ROOT / "akali_card_final_python_artist"

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    try:
        im = Image.open(IN_IMG).convert("RGB")
    except Exception as e:
        print(f"ERROR loading image: {e}")
        return 1
        
    w, h = im.size
    
    draw = ImageDraw.Draw(im)
    
    # Bottom right corner is roughly the last 350x80 pixels.
    # Let's sample a color from just above the text area to use as the background cover.
    # The image is 2857x4000. 
    # Let's fill a rectangle in the bottom right.
    bg_color = im.getpixel((w - 200, h - 80))
    
    # We will draw a rectangle over the old text.
    # Adjust these coordinates to cover the "sugar free" text.
    rect_x1 = w - 450
    rect_y1 = h - 120
    rect_x2 = w - 30
    rect_y2 = h - 20
    
    draw.rectangle([rect_x1, rect_y1, rect_x2, rect_y2], fill=bg_color)
    
    # Load a font. Windows has standard fonts. Let's use a nice sans-serif.
    font_path = "C:/Windows/Fonts/arialbd.ttf"
    try:
        font = ImageFont.truetype(font_path, 36)
    except IOError:
        font = ImageFont.load_default()
        
    text = "Arcane Labs"
    
    # Get text size to right-align it
    # Use textbbox instead of textsize
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    
    # Place it with a nice margin
    margin_x = 50
    margin_y = 60
    text_x = w - text_w - margin_x
    text_y = h - text_h - margin_y
    
    draw.text((text_x, text_y), text, font=font, fill=(255, 255, 255))
    
    out_path = OUT_DIR / "akali_final_python_artist_01.jpg"
    im.save(out_path, quality=100, subsampling=0)
    print(f"Successfully saved to {out_path}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
