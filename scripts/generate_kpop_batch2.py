import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "kpop_outputs_2"

# Input References
KAISA_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779602887793.jpg")
LOGO_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779605424491.png")

CARD_SIZE = (745, 1043) # Exact 5:7 ratio for photocard

BASE_PROMPT = """You are a master 3D/CGI artist and photographer. Your task is to create a breathtaking K-Pop photocard selfie.
Input Image 1: The reference character (Kai'Sa). Use her exact facial features, hairstyle (purple buns), makeup, and likeness from the reference.
Input Image 2: The KDA logo. The character MUST have this exact logo prominently and clearly printed on her clothing (e.g., her hoodie, crop top, or shirt).

CRITICAL QUALITY INSTRUCTIONS:
- SCENE: The character is in a professional recording studio or dance practice room, taking a selfie with her phone.
- AESTHETIC: This must be the actual output of her phone's camera (selfie perspective). High-quality smartphone photography look, featuring a premium 3D/CGI render of the character.
- LIKENESS: She must look EXACTLY like the reference photo. 
- OUTFIT: Stylish K-Pop idol casual/practice wear featuring the KDA logo.
- Perfect 5:7 vertical layout for a photocard. No physical borders or text (other than the logo on her clothing)."""

VARIANTS = [
    "Variant 1 (Concept 2A): Mirror selfie in a bright dance practice room. She is looking at her phone screen, smiling softly. She is wearing a trendy oversized hoodie and sweatpants. The KDA logo is clearly visible on the hoodie.",
    "Variant 2 (Concept 2B): Mirror selfie in a bright dance practice room, slightly wider angle. She is looking at her phone screen, smiling softly. She is wearing a trendy oversized hoodie and sweatpants. The KDA logo is clearly visible on the hoodie.",
    "Variant 3 (Concept 3A): Close-up selfie, she is making a cute 'finger heart' gesture to the camera. Bright, flattering studio lighting. The KDA logo is prominently visible on her stylish shirt.",
    "Variant 4 (Concept 3B): Close-up selfie, she is making a cute 'finger heart' gesture to the camera, tilting her head slightly. Bright studio lighting. The KDA logo is prominently visible on her stylish shirt.",
    "Variant 5 (Concept 5A): Playful selfie, sticking her tongue out slightly with a peace sign near her eye. Warm, inviting lighting in a vocal recording room. The KDA logo is clearly printed on her crop top.",
    "Variant 6 (Concept 5B): Playful selfie, winking with a peace sign near her eye. Warm, inviting lighting in a vocal recording room. The KDA logo is clearly printed on her crop top."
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
    logo_img = Image.open(LOGO_REF).convert("RGB")
    
    print("Starting generation of 6 K-Pop Selfie concepts with KDA Logo...", flush=True)
    
    for i, concept in enumerate(VARIANTS):
        idx = i + 1
        final_path = OUT_DIR / f"kpop_kda_selfie_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"{BASE_PROMPT}\n\n{concept}"
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating KDA Selfie Concept {idx}/6...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, kaisa_img, logo_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_kda_selfie_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < 6:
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
