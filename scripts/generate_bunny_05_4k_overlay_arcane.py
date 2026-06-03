import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_bunny_05_4k_overlay_arcane"

REF_IMG = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_bunny_05_4k_final_blades\irelia_bunny_4k_final_blades_02.jpg")
OVERLAY_IMG = Path(r"C:\Users\leric\Downloads\rift.jpg")

CARD_SIZE = (2800, 3920)

def crop_and_sharpen(raw_path: Path, target_path: Path) -> Path:
    from PIL import ImageEnhance, ImageFilter, ImageDraw, ImageFont
    import os
    
    im = Image.open(raw_path).convert("RGB")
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

    # Resize with Lanczos
    im = im.resize(CARD_SIZE, Image.Resampling.LANCZOS)
    
    # Apply Unsharp Mask for extreme crispness for printing
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=3))
    
    # Slight contrast boost to make UI pop
    enhancer = ImageEnhance.Contrast(im)
    im = enhancer.enhance(1.05)
    
    # BACKUP TEXT OVERLAY: In case the AI misspelled "Arcane Labs", we will also draw it perfectly
    # as a sleek watermark/text in the bottom right corner using a system font.
    draw = ImageDraw.Draw(im)
    font_path = "C:\\Windows\\Fonts\\segoeui.ttf" # standard windows sleek font
    if not os.path.exists(font_path):
        font_path = "C:\\Windows\\Fonts\\arial.ttf"
    
    try:
        font = ImageFont.truetype(font_path, 60)
        text = "ARCANE LABS"
        # Calculate text bounding box
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        
        # Position in bottom right, with some padding
        padding = 100
        x = CARD_SIZE[0] - tw - padding
        y = CARD_SIZE[1] - th - padding
        
        # Draw soft drop shadow for readability
        draw.text((x+4, y+4), text, font=font, fill=(0, 0, 0, 200))
        # Draw crisp white text
        draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))
    except Exception as e:
        print(f"Warning: Could not draw PIL text: {e}")
    
    im.save(target_path, quality=100, subsampling=0)
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    try:
        ref_image = Image.open(REF_IMG).convert("RGB")
        overlay_image = Image.open(OVERLAY_IMG).convert("RGB")
    except Exception as e:
        print(f"ERROR loading reference images: {e}")
        return 1
    
    print("Starting generation of 5 Final Print-Ready Overlay Concepts (with Arcane Labs) at 4K...", flush=True)
    
    prompt = """You are a master 3D character artist and graphic designer for high-end League of Legends physical trading cards.

Input Image 1: EXACT CHARACTER ARTWORK REFERENCE. You MUST flawlessly recreate this exact image.
Input Image 2: TRADING CARD UI OVERLAY REFERENCE. 

Apply the following CRITICAL tweaks to Image 1:

1. ADD CARD OVERLAY UI (CRITICAL FIX): Take the UI elements, borders, text layout, and overall trading card design framework from Input Image 2 and superimpose it perfectly onto Image 1. Blend the UI beautifully so it looks like an official, ultra-premium printed trading card. 
2. ARCANE LABS TEXT (CRITICAL NEW FIX): You MUST write the text 'ARCANE LABS' clearly in the bottom right corner of the card UI overlay. Make it look like an official studio watermark or publisher logo.
3. PRESERVE THE CHARACTER ART PERFECTLY: You MUST perfectly preserve the character artwork from Image 1. Keep her beautiful face, the face mic, the distressed denim bunny hat (NO TEXT ON THE HAT), the white 'IONIA' crop top, the neon stage screen, and her massive halo of highly reflective, slightly worn-down hiltless blades. Change nothing about her art.
4. PRINT-READY SHARPNESS & QUALITY: Render the final image with maximum possible crispness, sharpness, and ultra-high resolution details. It must look like a flawless print-ready master file. Render it at maximum 4K quality.

CRITICAL NEGATIVE PROMPT: DO NOT put any text on the hat itself. DO NOT change her pose or blades. DO NOT draw hilts on the blades.

CRITICAL FRAMING:
- Maintain the exact vertical portrait aspect ratio (5:7).
- Make sure the UI perfectly frames the artwork.
"""
    
    total_images = 5
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"irelia_bunny_print_arcane_{idx:02d}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating 4K Print Arcane Concept {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[prompt, ref_image, overlay_image],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_arcane_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_and_sharpen(raw_path, final_path)
                        print(f"Successfully generated Print Arcane concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < total_images:
                        time.sleep(15)
                    break 
                    
            except Exception as e:
                print(f"Attempt {attempt} failed with error: {e}", flush=True)
                if attempt < max_attempts:
                    time.sleep(backoff_sec)
                    backoff_sec *= 1.5
                    
    print("Batch generation complete!", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
