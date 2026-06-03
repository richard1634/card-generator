import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageStat

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
OUT_DIR = ROOT / "irelia_climber_card_outputs"

def compare_images(img1_path: Path, img2_path: Path):
    if not img1_path.exists() or not img2_path.exists():
        print(f"Error: One of the files does not exist:\n  {img1_path}\n  {img2_path}")
        return
        
    img1 = Image.open(img1_path).convert("RGB")
    img2 = Image.open(img2_path).convert("RGB")
    
    if img1.size != img2.size:
        print(f"Borders shifted! Dimensions are different:\n  Original: {img1.size}\n  New:      {img2.size}")
        return
        
    print(f"Dimensions match: {img1.size}")
    
    # Calculate difference
    diff = ImageChops.difference(img1, img2)
    
    # Let's check diff in different regions:
    # 1. Top half (rules text box and artwork) - should be 0 difference if identical
    w, h = img1.size
    top_half_box = (0, 0, w, int(h * 0.90)) # Exclude bottom 10% where the text change is
    
    img1_top = img1.crop(top_half_box)
    img2_top = img2.crop(top_half_box)
    
    top_diff = ImageChops.difference(img1_top, img2_top)
    stat = ImageStat.Stat(top_diff)
    
    # average pixel difference (0 to 255)
    avg_diff = sum(stat.mean) / 3.0
    print(f"Average pixel difference in the top 90% of the card: {avg_diff:.4f}")
    
    # Calculate percentage of pixels that are absolutely identical in the top 90%
    # We allow a small tolerance due to JPEG compression artifacts, e.g., diff < 10
    flat_diff = list(top_diff.getdata())
    exact_match = sum(1 for p in flat_diff if max(p) == 0)
    near_match = sum(1 for p in flat_diff if max(p) <= 10)
    total_pixels = len(flat_diff)
    
    print(f"Pixel-perfect identical pixels (top 90%): {exact_match / total_pixels * 100:.2f}%")
    print(f"Near-identical pixels (tolerance <= 10, top 90%): {near_match / total_pixels * 100:.2f}%")
    
    if near_match / total_pixels > 0.999:
        print("SUCCESS: Spacing and padding are completely preserved with virtually 0% warping!")
    else:
        print("WARNING: Layout warping detected! The images differ outside the text area.")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python compare_cards.py <img1> <img2>")
        sys.exit(1)
    compare_images(Path(sys.argv[1]), Path(sys.argv[2]))
