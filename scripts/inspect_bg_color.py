import os
from pathlib import Path
from PIL import Image
import numpy as np

WORKSPACE_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
OUTPUT_DIR = WORKSPACE_DIR / "generated_outputs"
REFERENCE_IMAGE_PATH = OUTPUT_DIR / "irelia_climber_edit_v2_01.jpg"

def main():
    if not REFERENCE_IMAGE_PATH.exists():
        print(f"ERROR: Reference image not found at: {REFERENCE_IMAGE_PATH}")
        return
        
    img = Image.open(REFERENCE_IMAGE_PATH).convert("RGB")
    arr = np.array(img)
    
    # Let's inspect the corner pixels which are guaranteed to be the solid background
    corners = [
        arr[10, 10],   # Top-left
        arr[10, 1010],  # Top-right
        arr[1010, 10],  # Bottom-left
        arr[1010, 1010] # Bottom-right
    ]
    
    print("\n--- Background RGB Values in Corners ---")
    for idx, color in enumerate(corners):
        print(f"Corner {idx+1}: RGB = {color}")
    print("----------------------------------------\n")

if __name__ == "__main__":
    main()
