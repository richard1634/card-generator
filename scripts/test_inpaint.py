import sys
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
CARD_PATH = ROOT / "irelia_climber_card_outputs" / "irelia_climber_card_01.jpg"
OUT_PATH = ROOT / "irelia_climber_card_outputs" / "inpaint_test.png"

def main():
    if not CARD_PATH.exists():
        print(f"Error: {CARD_PATH} not found")
        return 1
        
    img = cv2.imread(str(CARD_PATH))
    h, w, c = img.shape
    
    # 1. Define ROI for "Pandart Studio"
    # x: 1610 to 2070, y: 3820 to 3935
    x1, x2 = 1610, 2075
    y1, y2 = 3820, 3935
    
    roi = img[y1:y2, x1:x2]
    
    # Convert to grayscale to create a text mask
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    
    # Threshold: text pixels are very bright (above 150)
    _, mask = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    
    # Dilate mask slightly to cover the anti-aliased font edges cleanly
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    mask = cv2.dilate(mask, kernel, iterations=1)
    
    # Run Telea Inpainting
    inpainted_roi = cv2.inpaint(roi, mask, inpaintRadius=7, flags=cv2.INPAINT_TELEA)
    
    # Place back
    img[y1:y2, x1:x2] = inpainted_roi
    
    # Save a crop of the bottom bar around the edit area for inspection
    crop_img = img[h-200:h-50, w-1500:w-200]
    cv2.imwrite(str(OUT_PATH), crop_img)
    print(f"Inpainting test crop saved to: {OUT_PATH}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
