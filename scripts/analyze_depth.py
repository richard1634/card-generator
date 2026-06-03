import sys
from pathlib import Path
from PIL import Image
import numpy as np

DEPTH_MAP = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779765913457.png")

def main():
    im = Image.open(DEPTH_MAP).convert("L")
    arr = np.array(im)
    
    print(f"Depth map shape: {arr.shape}")
    print(f"Max value: {np.max(arr)}")
    print(f"Min value: {np.min(arr)}")
    
    # Check bottom text area
    h, w = arr.shape
    bottom_half = arr[int(h*0.6):, :]
    print(f"Bottom half max: {np.max(bottom_half)}")
    
    # Count pixels > 240
    bright_pixels = np.sum(arr > 240)
    print(f"Pixels > 240: {bright_pixels}")

if __name__ == "__main__":
    main()
