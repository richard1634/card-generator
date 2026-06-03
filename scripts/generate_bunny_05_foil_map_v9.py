import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_bunny_05_foil_map_v9"

DEPTH_MAP = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779765913457.png")

CARD_SIZE = (2800, 3920)

def crop_and_resize(raw_path: Path, target_path: Path) -> Path:
    im = Image.open(raw_path).convert("L")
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

    im = im.resize(CARD_SIZE, Image.Resampling.LANCZOS)
    im.save(target_path, quality=98)
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    depth_image = Image.open(DEPTH_MAP).convert("RGB")
    
    print("Starting generation of 5 AI Foil Texture Maps (v9 - Darker Focus, Medium Lines) at 4K...", flush=True)
    
    prompt = """You are a master graphic designer for physical TCG cards.
Input Image 1: DEPTH MAP REFERENCE.

You must generate a Black-and-White FOIL TEXTURE MASK based on this image.

CRITICAL RULE: The final output MUST STILL LOOK EXACTLY LIKE THE ORIGINAL DEPTH MAP. Do not turn the image into flat abstract shapes. You must preserve the 3D depth gradients, the lighting, the shapes, and the exact positions of the blades, character, and background from the input depth map natively.

CRITICAL INSTRUCTIONS:
1. THE CHARACTER (THE GIRL): The character should generally get less focus and be MUCH DARKER. She should fade back so the foil doesn't focus on her. DO NOT put repeating foil lines on her.
2. UI ELEMENTS: The card borders and UI text boxes MUST BE VERY DARK/BLACK. This is crucial so the foil does not mess with the physical card's text readability.
3. TCG FOIL TEXTURE OVERLAY: Carefully blend and overlay uniform TCG line textures (holographic grooves) ONLY onto the background and the floating blades. 
LINE THICKNESS: The lines should be SLIGHTLY BIGGER AND WIDER. Do not make them micro-tiny. Give them a slight boost in width and spacing so they are distinct, but don't make them too big/wide. Just a highly premium, medium-thickness uniform TCG ghost-rare texture pattern.
The line textures MUST wrap and follow the 3D contours of the original depth map natively, making it look like a textured 3D depth map. Let your creative AI engine do all the work to naturally integrate everything.

STYLE: High-contrast texture mask, strictly preserving the original 3D depth map integrity while adding slightly wider, distinct uniform TCG foil grooves to the background/blades, keeping the character and UI very dark natively.
"""
    
    total_images = 5
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"irelia_bunny_foil_mask_v9_{idx:02d}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Pure AI Foil Mask Concept {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[prompt, depth_image],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_foil_v9_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_and_resize(raw_path, final_path)
                        
                        print(f"Successfully generated Foil Mask concept {idx} at: {final_path.name}", flush=True)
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
