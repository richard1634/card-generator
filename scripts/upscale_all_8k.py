import sys
import os
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter

INPUT_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_bunny_05_4k_overlay_replace")
OUTPUT_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_bunny_8k_master_prints")

def upscale_image(input_path, output_path):
    print(f"Loading {input_path.name}...")
    im = Image.open(input_path).convert("RGB")
    
    current_w, current_h = im.size
    target_w, target_h = current_w * 2, current_h * 2
    
    print(f"Upscaling to {target_w}x{target_h} (8K)...")
    im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    print("Applying Unsharp Mask...")
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=3))
    
    print(f"Saving to {output_path.name}...")
    im.save(output_path, quality=100, subsampling=0)

def main():
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    
    for i in range(1, 4):
        in_file = INPUT_DIR / f"irelia_bunny_print_replace_{i:02d}.jpg"
        out_file = OUTPUT_DIR / f"irelia_bunny_8K_MASTER_{i:02d}.jpg"
        
        if in_file.exists():
            upscale_image(in_file, out_file)
            
    print(f"\nAll 8K files saved to: {OUTPUT_DIR}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
