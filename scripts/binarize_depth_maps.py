import os
from PIL import Image

def binarize_image(input_path, output_jpg_path, output_png_path, threshold=128):
    print(f"Binarizing {input_path}...")
    try:
        # Load image and convert to grayscale
        img = Image.open(input_path).convert("L")
        
        # Apply thresholding: values < threshold become 0, >= threshold become 255
        binarized = img.point(lambda p: 255 if p >= threshold else 0)
        
        # Save as lossless PNG (highest print quality)
        binarized.save(output_png_path, format="PNG")
        print(f"  Saved lossless PNG to: {output_png_path}")
        
        # Save as high-quality JPG
        binarized.convert("RGB").save(output_jpg_path, format="JPEG", quality=100, subsampling=0)
        print(f"  Saved high-quality JPG to: {output_jpg_path}")
        
    except Exception as e:
        print(f"Error processing {input_path}: {e}")

def main():
    dir_path = r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\akali_gloss_maps_v4"
    
    for i in range(1, 4):
        input_file = os.path.join(dir_path, f"akali_depth_map_{i:02d}.jpg")
        output_jpg = os.path.join(dir_path, f"akali_depth_map_{i:02d}_pure.jpg")
        output_png = os.path.join(dir_path, f"akali_depth_map_{i:02d}_pure.png")
        
        if os.path.exists(input_file):
            binarize_image(input_file, output_jpg, output_png)
        else:
            print(f"Input file not found: {input_file}")

if __name__ == "__main__":
    main()
