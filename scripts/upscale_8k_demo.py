import sys
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter

INPUT_IMG = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_bunny_05_4k_overlay_replace\irelia_bunny_print_replace_01.jpg")
OUTPUT_IMG = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\irelia_bunny_8k_upscale_demo.jpg")

def main():
    if not INPUT_IMG.exists():
        print("Input image not found!")
        return 1

    print(f"Loading {INPUT_IMG.name}...")
    im = Image.open(INPUT_IMG).convert("RGB")
    
    # Current size should be 2800x3920. We will double it to 5600x7840 (8K)
    current_w, current_h = im.size
    target_w, target_h = current_w * 2, current_h * 2
    
    print(f"Upscaling from {current_w}x{current_h} to {target_w}x{target_h} using LANCZOS...")
    # LANCZOS is the highest quality mathematical resampling filter in PIL
    im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    print("Applying professional Unsharp Mask for extreme print crispness...")
    # Radius 2, percent 150, threshold 3 to make edges pop without introducing too much noise
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=3))
    
    print("Saving 8K Master File...")
    im.save(OUTPUT_IMG, quality=100, subsampling=0)
    print(f"Done! Saved to {OUTPUT_IMG}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
