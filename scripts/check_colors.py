import os
from PIL import Image
import numpy as np

def analyze_layout(path):
    print(f"\nAnalyzing {os.path.basename(path)}:")
    img = Image.open(path).convert("L")
    data = np.array(img)
    h, w = data.shape
    
    # Check the corners (usually background)
    corners = [
        data[10, 10], data[10, w-10],
        data[h-10, 10], data[h-10, w-10]
    ]
    print(f"  Corner values (0-255): {corners}")
    
    # Check the center (usually Akali / foreground text)
    center = data[h//2 - 20 : h//2 + 20, w//2 - 20 : w//2 + 20]
    print(f"  Center average value (0-255): {center.mean():.2f}")
    
    # Let's count how many pixels are dark vs bright
    dark_pixels = (data < 50).sum()
    bright_pixels = (data > 200).sum()
    print(f"  Dark pixels (<50): {dark_pixels} ({dark_pixels/data.size*100:.2f}%)")
    print(f"  Bright pixels (>200): {bright_pixels} ({bright_pixels/data.size*100:.2f}%)")

def main():
    dir_path = r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\akali_gloss_maps_v4"
    for i in range(1, 4):
        file_path = os.path.join(dir_path, f"akali_depth_map_{i:02d}.jpg")
        if os.path.exists(file_path):
            analyze_layout(file_path)

if __name__ == "__main__":
    main()
