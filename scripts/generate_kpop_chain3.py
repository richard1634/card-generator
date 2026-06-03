import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "kpop_outputs_cannons"

# Input References
BASE_REF = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\kpop_outputs_chain2\kda_small_chain_03.jpg")
CANNON_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779607225585.png")

CARD_SIZE = (745, 1043) # Exact 5:7 ratio for photocard

BASE_PROMPT = """You are a master photo retoucher and 3D artist.
Input Image 1: The original selfie photo (which includes her delicate KDA necklace).
Input Image 2: A reference showing the character's signature floating crystalline cannons/pods.

CRITICAL QUALITY INSTRUCTIONS:
- Reproduce Input Image 1 EXACTLY. Do not change her face, her pose, the lighting, her hair, her black crop top, the KDA necklace she is wearing, or the dance studio background. 
- The ONLY modification: Add two large, floating, crystalline cannons (matching the exact style, color, and crystalline shape of the cannons in Input Image 2) hovering in the air behind her shoulders.
- The cannons MUST match the photorealism and high-quality 3D/CGI aesthetic of the main image. They should reflect the studio lighting naturally.
- Keep the overall perfect 5:7 vertical layout."""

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

    im = im.resize(CARD_SIZE, Image.Resampling.LANCZOS)
    im.save(target_path, quality=95)
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at {API_KEY_PATH}", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    base_img = Image.open(BASE_REF).convert("RGB")
    cannon_img = Image.open(CANNON_REF).convert("RGB")
    
    print("Starting generation of 3 KDA Cannon edits...", flush=True)
    
    for idx in range(1, 4):
        final_path = OUT_DIR / f"kda_cannons_edit_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"{BASE_PROMPT}\n\nAttempt {idx}: Ensure the floating crystalline cannons perfectly match the provided reference design while blending realistically into the studio background lighting."
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Cannon Edit {idx}/3...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, base_img, cannon_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_cannons_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < 3:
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
