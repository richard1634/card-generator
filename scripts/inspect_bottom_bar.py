import sys
from pathlib import Path
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
CARD_PATH = ROOT / "irelia_climber_card_outputs" / "irelia_climber_card_01.jpg"
OUT_PATH = ROOT / "irelia_climber_card_outputs" / "bottom_bar_inspect.png"

def main():
    if not CARD_PATH.exists():
        print(f"Error: {CARD_PATH} not found")
        return 1
        
    im = Image.open(CARD_PATH)
    w, h = im.size
    print(f"Image size: {w}x{h}")
    
    # Bottom margin is usually the last 5-10% of the image.
    # Let's crop the bottom right corner where the credits are.
    # Bottom margin text is in the lower region, let's crop [w-1000, h-200, w, h]
    crop_box = (w - 1200, h - 200, w, h)
    cropped = im.crop(crop_box)
    cropped.save(OUT_PATH)
    print(f"Inspection crop saved to: {OUT_PATH}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
