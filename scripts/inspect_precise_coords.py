import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
CARD_PATH = ROOT / "irelia_climber_card_outputs" / "irelia_climber_card_01.jpg"
GRID_PATH = ROOT / "irelia_climber_card_outputs" / "bottom_bar_grid.png"

def main():
    if not CARD_PATH.exists():
        print(f"Error: {CARD_PATH} not found")
        return 1
        
    im = Image.open(CARD_PATH)
    w, h = im.size
    
    # We want to inspect the region: w-1600 to w-200 horizontally, h-200 to h-50 vertically
    crop_x1 = w - 1600
    crop_y1 = h - 200
    crop_x2 = w
    crop_y2 = h
    
    cropped = im.crop((crop_x1, crop_y1, crop_x2, crop_y2)).convert("RGBA")
    draw = ImageDraw.Draw(cropped)
    
    # Draw a coordinate grid on the cropped area
    # Draw vertical lines every 50 pixels
    font = ImageFont.load_default()
    
    for x in range(0, 1600, 50):
        # Line
        draw.line([(x, 0), (x, 200)], fill=(255, 0, 0, 128), width=1)
        # Label (relative to cropped, i.e. 0 to 1600)
        # Also absolute coordinate w - 1600 + x
        abs_x = crop_x1 + x
        draw.text((x + 2, 5), f"{abs_x}", fill=(255, 255, 0, 255), font=font)
        
    for y in range(0, 200, 20):
        draw.line([(0, y), (1600, y)], fill=(0, 0, 255, 128), width=1)
        abs_y = crop_y1 + y
        draw.text((5, y + 2), f"{abs_y}", fill=(0, 255, 255, 255), font=font)
        
    cropped.save(GRID_PATH)
    print(f"Grid inspection crop saved to: {GRID_PATH}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
