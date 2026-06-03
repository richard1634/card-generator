import sys
import os
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np
import rembg

# Inputs
OUT_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_bunny_05_foil_map_math")
RIFT_IMG = Path(r"C:\Users\leric\Downloads\rift.jpg")
DEPTH_MAP = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779765913457.png")
CHAR_IMG = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_bunny_05_4k_overlay_replace\irelia_bunny_print_replace_01.jpg")

CARD_SIZE = (2800, 3920)

def crop_and_resize(img_path):
    im = Image.open(img_path)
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
    return im

def create_ui_mask():
    im = crop_and_resize(RIFT_IMG).convert("L")
    arr = np.array(im)
    mask = arr > 100
    mask_img = Image.fromarray((mask * 255).astype(np.uint8))
    mask_img = mask_img.filter(ImageFilter.MaxFilter(15)) # Dilate to cover text completely
    return np.array(mask_img) > 128

def create_char_mask():
    print("Running rembg to perfectly isolate the character...")
    im = crop_and_resize(CHAR_IMG).convert("RGB")
    # rembg outputs RGBA where A is the character mask
    out = rembg.remove(im)
    alpha = np.array(out.split()[-1])
    return alpha > 128

def get_procedural_pattern(w, h, variation):
    x = np.arange(w)
    y = np.arange(h)
    X, Y = np.meshgrid(x, y)
    
    # We want "small tiny lines that repeat"
    # To make grooves smaller, we raise the sine to a higher power
    
    if variation == 1:
        # Diagonal / (Medium spacing)
        pat = (np.sin((X + Y) / 10.0) + 1) / 2.0
    elif variation == 2:
        # Diagonal \ (Medium-small spacing)
        pat = (np.sin((X - Y) / 8.0) + 1) / 2.0
    elif variation == 3:
        # Concentric circles from center
        cx, cy = w/2, h/2
        R = np.sqrt((X - cx)**2 + (Y - cy)**2)
        pat = (np.sin(R / 12.0) + 1) / 2.0
    elif variation == 4:
        # High frequency diagonal / (tiny lines)
        pat = (np.sin((X + Y) / 5.0) + 1) / 2.0
    else:
        # Diamond grid
        pat1 = (np.sin((X + Y) / 12.0) + 1) / 2.0
        pat2 = (np.sin((X - Y) / 12.0) + 1) / 2.0
        pat = pat1 * pat2
        
    # Sharpen the grooves (make lines thinner/more distinct)
    pat = pat ** 2.5
    return pat

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    ui_mask = create_ui_mask()
    char_mask = create_char_mask()
    
    # Manual box for the bottom text area just to be 100% safe
    manual_mask = np.zeros(CARD_SIZE[::-1], dtype=bool)
    manual_mask[2400:, :] = True
    manual_mask[:1000, :700] = True
    manual_mask[:50, :] = True
    manual_mask[-50:, :] = True
    manual_mask[:, :50] = True
    manual_mask[:, -50:] = True
    
    # Combine masks: True means BLACKOUT (0)
    full_blackout = ui_mask | char_mask | manual_mask
    
    print("Loading original depth map...")
    depth_im = crop_and_resize(DEPTH_MAP).convert("L")
    depth_arr = np.array(depth_im).astype(np.float32)
    
    # "generally make the depth map darker too"
    base_dark = depth_arr * 0.65
    
    w, h = CARD_SIZE
    
    for i in range(1, 6):
        print(f"Applying mathematical procedural pattern {i}...")
        pat = get_procedural_pattern(w, h, i)
        
        # Blend: Keep the dark depth map, but add bright gloss where the pattern is
        # We multiply the pattern by the original depth so gloss is stronger on closer objects (like blades)
        final_arr = base_dark + (pat * depth_arr * 0.6)
        
        # Apply full blackout
        final_arr[full_blackout] = 0
        
        final_arr = np.clip(final_arr, 0, 255).astype(np.uint8)
        out_path = OUT_DIR / f"irelia_bunny_pure_depth_foil_{i:02d}.jpg"
        Image.fromarray(final_arr).save(out_path, quality=100, subsampling=0)
        
    print(f"All 5 math-based depth foils saved to {OUT_DIR}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
