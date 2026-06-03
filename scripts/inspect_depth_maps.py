import sys
from PIL import Image
import numpy as np

def inspect_image(path):
    print(f"=== Inspecting {path} ===")
    try:
        img = Image.open(path).convert("L") # Convert to grayscale to check brightness
        data = np.array(img)
        min_val = data.min()
        max_val = data.max()
        mean_val = data.mean()
        std_val = data.std()
        print(f"Grayscale value range: Min={min_val}, Max={max_val}, Mean={mean_val:.2f}, Std={std_val:.2f}")
        
        # Check percentage of pixels that are near black (e.g. < 30) and near white (e.g. > 220)
        black_percent = (data < 30).sum() / data.size * 100
        white_percent = (data > 220).sum() / data.size * 100
        mid_percent = ((data >= 30) & (data <= 220)).sum() / data.size * 100
        print(f"Pixels < 30 (near black): {black_percent:.2f}%")
        print(f"Pixels > 220 (near white): {white_percent:.2f}%")
        print(f"Pixels between 30 and 220 (gray): {mid_percent:.2f}%")
    except Exception as e:
        print(f"Error inspecting {path}: {e}")

def main():
    dir_path = r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\akali_gloss_maps_v3"
    for i in range(1, 4):
        file_path = f"{dir_path}\\akali_depth_map_{i:02d}.jpg"
        inspect_image(file_path)

if __name__ == "__main__":
    main()
