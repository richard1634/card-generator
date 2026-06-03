import sys
import os
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np

# Inputs
IN_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_bunny_05_foil_map_v3")
OUT_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_bunny_05_foil_map_refined_v3")
RIFT_IMG = Path(r"C:\Users\leric\Downloads\rift.jpg")
DEPTH_MAP = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779765913457.png")

CARD_SIZE = (2800, 3920)

def create_ui_blackout_mask():
    im = Image.open(RIFT_IMG).convert("L")
    w, h = im.size
    target_ratio = 5 / 7

    if w / h > target_ratio:
        new_w = round(h * target_ratio)
        left = (w - new_w) // 2
        im = im.crop((left, 0, left + new_w, h))
    else:
        new_h = round(w / target_ratio)
        top = (h - new_h) // 2
        im = im.crop((0, top, w, top + new_h))

    im = im.resize(CARD_SIZE, Image.Resampling.LANCZOS)
    arr = np.array(im)
    
    mask = arr > 100
    mask_img = Image.fromarray((mask * 255).astype(np.uint8))
    mask_img = mask_img.filter(ImageFilter.MaxFilter(15)) # 15px dilation to cover text perfectly
    
    return np.array(mask_img) > 128

def create_character_blackout_mask():
    manual_mask = np.zeros(CARD_SIZE[::-1], dtype=bool)
    # Ensure text box bg is covered
    manual_mask[2400:, :] = True
    # Ensure top icons are covered
    manual_mask[:1000, :700] = True
    # Outer border
    manual_mask[:50, :] = True
    manual_mask[-50:, :] = True
    manual_mask[:, :50] = True
    manual_mask[:, -50:] = True
    return manual_mask

def process_foil_map(in_path, out_path, ui_mask, manual_mask):
    im = Image.open(in_path).convert("L")
    arr = np.array(im).astype(np.float32)
    
    # Just darken it slightly as requested, without the severe curve since we requested bigger lines
    arr = arr * 0.7
    
    # Apply Mathematical UI Blackout
    arr[ui_mask] = 0
    arr[manual_mask] = 0
    
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    
    out_im = Image.fromarray(arr)
    out_im.save(out_path, quality=100, subsampling=0)

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    print("Generating mathematical UI blackout masks...")
    ui_mask = create_ui_blackout_mask()
    manual_mask = create_character_blackout_mask()
    
    print("Processing generated foil maps (v3)...")
    for i in range(1, 6):
        in_file = IN_DIR / f"irelia_bunny_foil_mask_v3_{i:02d}.jpg"
        out_file = OUT_DIR / f"irelia_bunny_foil_math_refined_v3_{i:02d}.jpg"
        
        if in_file.exists():
            print(f"Refining {in_file.name}...")
            process_foil_map(in_file, out_file, ui_mask, manual_mask)
            
    print("Done!")
    return 0

if __name__ == "__main__":
    sys.exit(main())
