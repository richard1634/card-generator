import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
CARD_PATH = ROOT / "irelia_climber_card_outputs" / "irelia_climber_card_01.jpg"
TEST_DIR = ROOT / "irelia_climber_card_outputs"

def test_fonts():
    if not CARD_PATH.exists():
        print(f"Error: {CARD_PATH} not found")
        return 1
        
    # We will try several standard Windows fonts and sizes to find the absolute perfect match
    font_options = [
        # (Font name, Font file path, Is Bold/Semibold)
        ("Arial", "C:\\Windows\\Fonts\\arial.ttf", False),
        ("ArialBold", "C:\\Windows\\Fonts\\arialbd.ttf", True),
        ("Calibri", "C:\\Windows\\Fonts\\calibri.ttf", False),
        ("CalibriBold", "C:\\Windows\\Fonts\\calibrib.ttf", True),
        ("SegoeUI", "C:\\Windows\\Fonts\\segoeui.ttf", False),
        ("SegoeUIBold", "C:\\Windows\\Fonts\\segoeuib.ttf", True),
        ("SegoeUISemibold", "C:\\Windows\\Fonts\\segoeuisl.ttf", True), # Semibold
    ]
    
    sizes = [78, 82, 86]
    
    for font_name, path, is_bold in font_options:
        for size in sizes:
            im = Image.open(CARD_PATH).convert("RGB")
            w, h = im.size
            
            # 1. Erase "Pandart Studio"
            # Copy empty dark purple background strip from x=1350 to 1450
            bg_strip = im.crop((1350, 3820, 1450, 3935))
            
            # Stretch it to cover x=1625 to 2025 (400 pixels wide)
            bg_patch = bg_strip.resize((400, 115), Image.Resampling.LANCZOS)
            
            # Paste it back over "Pandart Studio"
            im.paste(bg_patch, (1625, 3820))
            
            # 2. Draw "Arcane Labs"
            draw = ImageDraw.Draw(im)
            try:
                font = ImageFont.truetype(path, size)
            except Exception as e:
                print(f"Skipping {font_name} due to error: {e}")
                continue
                
            # Text color is off-white, let's use the exact color from surrounding text:
            # Let's inspect the color of the letter 'o' in ©2025RGI which is around [232, 230, 235]
            text_color = (235, 235, 235)
            
            # Draw the text at x=1627 (aligned with the quill tip at 1600)
            # The baseline is around y=3845, let's adjust vertical offset based on font metrics
            # SegoeUI and Arial size 80 baseline is roughly y=3845
            draw.text((1627, 3845), "Arcane Labs", fill=text_color, font=font)
            
            # Save a crop of the bottom bar so we can inspect it immediately
            crop_box = (w - 1500, h - 200, w - 200, h - 50)
            cropped = im.crop(crop_box)
            
            out_filename = f"patch_test_{font_name}_{size}.png"
            cropped.save(TEST_DIR / out_filename)
            print(f"Saved test crop: {out_filename}")
            
    return 0

if __name__ == "__main__":
    sys.exit(test_fonts())
