import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_crown_4k_outputs"

# References
STYLE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779644639659.jpg")
CROWN_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779652790560.jpg")
BASE_REF = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_ionia_docks_v4_outputs\raw_v4_01.jpg")

# 4K resolution at 5:7 aspect ratio
CARD_SIZE = (2857, 4000) 

def crop_to_5x7(raw_path: Path, target_path: Path) -> Path:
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

    # High-quality Lanczos upscaling to 4K
    im = im.resize(CARD_SIZE, Image.Resampling.LANCZOS)
    im.save(target_path, quality=100) # Max quality for final images
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    style_img = Image.open(STYLE_REF).convert("RGB")
    crown_img = Image.open(CROWN_REF).convert("RGB")
    base_img = Image.open(BASE_REF).convert("RGB")
    
    print("Starting generation of 4 FINAL Irelia 4K Tiara Concepts...", flush=True)
    
    for idx in range(1, 5):
        final_path = OUT_DIR / f"irelia_4k_final_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"""You are a master photo editor and 3D CGI artist. Output at the absolute maximum 4K resolution, highest possible fidelity.
Input Image 1: STRICTLY FOR ART STYLE. Maintain this high-end, 3D CGI, photorealistic rendering style exactly.
Input Image 2: CROWN/HEADPIECE REFERENCE. Look closely at the flat, silver metallic tiara/circlet with swept-back side pieces sitting on the character's forehead in this image.
Input Image 3: BASE COMPOSITION. This is the exact image you must recreate.

CRITICAL INSTRUCTIONS:
- You must perfectly recreate Input Image 3 pixel-for-pixel. Keep the exact same pose (woman embracing the white cat), the exact same clothing (beige wrap), and the exact same background architecture.
- THE ONLY CHANGE: You must add the distinct flat silver metallic tiara/circlet from Input Image 2 onto her forehead. Ensure it fits naturally with the lighting and perspective of Input Image 3.
- Maintain the close, intimate, centered crop framing of Input Image 3.
- Render in the highest possible quality, ensuring fine textures on the cat's fur, the clothing, and the silver tiara are flawlessly sharp.
- Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating 4K Final Edit {idx}/4...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, style_img, crown_img, base_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_4k_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < 4:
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
