import sys
from pathlib import Path
from PIL import Image
import numpy as np

RIFT_IMG = Path(r"C:\Users\leric\Downloads\rift.jpg")

def main():
    if not RIFT_IMG.exists():
        print("rift.jpg not found!")
        return
    im = Image.open(RIFT_IMG).convert("L")
    arr = np.array(im)
    print(f"rift.jpg shape: {arr.shape}")
    print(f"Max value: {np.max(arr)}")
    print(f"Min value: {np.min(arr)}")

if __name__ == "__main__":
    main()
