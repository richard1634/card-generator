import sys
from pathlib import Path
from PIL import Image

# Identify the uploaded image path
img_path = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1780170719044.jpg")
out_dir = Path(r"C:\Users\leric\.gemini\antigravity\scratch\chaewon-osama-generator\generated_outputs")
brain_dir = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657")

def crop_card():
    if not img_path.exists():
        print(f"Error: Image not found at: {img_path}")
        return 1
        
    im = Image.open(img_path).convert("RGB")
    w, h = im.size
    print(f"Original image size: {w} x {h}")
    
    # 5:7 vertical aspect ratio crop
    # Width should be h * (5 / 7)
    target_ratio = 5 / 7
    new_w = round(h * target_ratio)
    
    if new_w > w:
        # If the target width is wider than the image width, we scale the height instead
        new_h = round(w / target_ratio)
        top = (h - new_h) // 2
        crop_box = (0, top, w, top + new_h)
    else:
        # Center horizontally
        left = (w - new_w) // 2
        crop_box = (left, 0, left + new_w, h)
        
    print(f"Crop box: {crop_box}")
    cropped_im = im.crop(crop_box)
    
    # Let's upscale it to a high-quality print resolution (e.g. 1000 x 1400 or larger)
    # 2000 x 2800 is a standard pristine photocard print dimension
    print_size = (2000, 2800)
    cropped_im_resized = cropped_im.resize(print_size, Image.Resampling.LANCZOS)
    
    # Make sure output directories exist
    out_dir.mkdir(parents=True, exist_ok=True)
    
    out_path = out_dir / "chaewon_osama_photocard_5x7.jpg"
    brain_path = brain_dir / "chaewon_osama_photocard_5x7.jpg"
    
    # Save the files with highest quality
    cropped_im_resized.save(out_path, "JPEG", quality=100, subsampling=0)
    cropped_im_resized.save(brain_path, "JPEG", quality=100, subsampling=0)
    
    print(f"Successfully cropped and saved 5:7 photocard to:")
    print(f"  Local Scratch: {out_path}")
    print(f"  Brain Artifacts: {brain_path}")
    print(f"Final dimensions: {print_size[0]} x {print_size[1]}")
    return 0

if __name__ == "__main__":
    sys.exit(crop_card())
