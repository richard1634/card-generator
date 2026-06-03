import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "kpop_outputs"

# Input References
KAISA_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779602887793.jpg")

CARD_SIZE = (745, 1043) # Exact 5:7 ratio for photocard

BASE_PROMPT = """You are a master 3D/CGI artist and photographer. Your task is to create a breathtaking K-Pop photocard selfie.
Input Image 1: The reference character (Kai'Sa). Use her exact facial features, hairstyle, makeup, and likeness from the reference.

CRITICAL QUALITY INSTRUCTIONS:
- SCENE: The character is in a professional recording studio or dance practice room, taking a cute/cool selfie with her phone.
- AESTHETIC: This must be the actual output of her phone's camera (selfie perspective). High-quality smartphone photography look, but featuring a premium 3D/CGI render of the character.
- LIKENESS: She must look EXACTLY like the reference photo (purple hair buns, makeup, facial structure). 
- OUTFIT: Stylish K-Pop idol casual/practice wear (e.g., crop top, sweatpants, or trendy streetwear).
- Perfect 5:7 vertical layout for a photocard. No physical borders or text.

Make it look exactly like a highly coveted, ultra-rare K-Pop idol selfie photocard."""

VARIANTS = [
    "Variant 1: She is holding the phone high, giving a slight wink and a peace sign. Background is a dimly lit recording booth with a microphone stand. Stylish black crop top.",
    "Variant 2: Mirror selfie in a bright dance practice room. She is looking at her phone screen, smiling softly. Trendy oversized hoodie and sweatpants.",
    "Variant 3: Close-up selfie, she is making a cute 'finger heart' gesture to the camera. Bright, flattering studio lighting.",
    "Variant 4: Cool, confident selfie angle from slightly below. She has one hand resting on her headphones around her neck. Neon studio lights in the background.",
    "Variant 5: Playful selfie, sticking her tongue out slightly with a peace sign near her eye. Warm, inviting lighting in a vocal recording room."
]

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
    
    kaisa_img = Image.open(KAISA_REF).convert("RGB")
    
    print("Starting generation of 5 K-Pop Selfie concepts...", flush=True)
    
    for i, concept in enumerate(VARIANTS):
        idx = i + 1
        final_path = OUT_DIR / f"kpop_selfie_concept_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"{BASE_PROMPT}\n\n{concept}"
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Selfie Concept {idx}/5...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, kaisa_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_selfie_{idx:02d}.{ext}"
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
