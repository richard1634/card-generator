import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "kpop_outputs_card3"

# Input References
BASE_REF = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\kpop_outputs_cannons_real\raw_realistic_cannons_01.jpg")
CARD_REF = Path(r"C:\Users\leric\Downloads\652812_in_1000x1000 (1).jpg")

CARD_SIZE = (745, 1043) # Exact 5:7 ratio for photocard

BASE_PROMPT = """You are a master graphic designer and photo editor.
Input Image 1: The main base image (Kai'Sa taking a selfie with cannons).
Input Image 2: A new reference trading card layout.

CRITICAL QUALITY INSTRUCTIONS:
- Reproduce Input Image 1 EXACTLY pixel for pixel as the background art. Do not change her face, pose, clothing, or the studio.
- Apply the EXACT graphical UI overlays from Input Image 2 over the top of Input Image 1.
- CRITICAL COLOR CORRECTION: You MUST completely remove any residual purple tints, purple borders, or purple artifacts from previous card designs. The UI overlays MUST perfectly match the exact crisp colors found in Input Image 2 ONLY. Do NOT blend old purple UI elements into this design.
- You must perfectly recreate all UI borders, stat boxes, and graphic elements from Input 2. 
- You must perfectly recreate all text from Input 2, keeping the text incredibly SHARP, crisp, and legible. 
- IMPORTANT TEXT CHANGE: At the bottom where it says the author/creator, change it to say "Arcane Labs".
- The final image should look exactly like a fully printed, professional trading card with razor-sharp vector-quality UI on top of the selfie artwork.
- Perfect 5:7 vertical layout."""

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
    card_img = Image.open(CARD_REF).convert("RGB")
    
    print("Starting generation of 5 NO-PURPLE Card Overlay edits...", flush=True)
    
    for idx in range(1, 6):
        final_path = OUT_DIR / f"kda_clean_card_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"{BASE_PROMPT}\n\nAttempt {idx}: CRITICAL: ZERO PURPLE UI ELEMENTS. The UI must match the exact colors of Input Image 2. Make sure the text is razor sharp and the creator credit reads 'Arcane Labs'."
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Clean Card Edit {idx}/5...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, base_img, card_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_clean_card_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < 5:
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
