import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "wedding_outputs_5"

# Input References
COUPLE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779496204298.jpg")
DOG1_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779498498093.jpg") # Wheelchair dog
DOG2_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779498514103.jpg") # Fluffy white dog

CARD_SIZE = (745, 1043) # Exact 5:7 ratio

BASE_PROMPT = """You are a master 2D illustrator. Your task is to create a breathtaking 'Full-Art Pokémon Card' masterpiece perfectly formatted for a 5:7 vertical layout.
Input Image 1: The Asian couple (use their exact likeness).
Input Image 2: Their dog (small brown/white dog with a blue wheelchair harness).
Input Image 3: Their second dog (fluffy white dog).

CRITICAL QUALITY INSTRUCTIONS (AVOID AI LOOK):
- This artwork must NOT look like a generic AI generation. It must look like a meticulously hand-drawn, highly realistic cinematic anime masterpiece by a professional veteran artist.
- Ensure anatomical correctness, flawless lighting, and rich depth. 
- The couple's outfits must be logically constructed formal/fantasy wedding attire.

SCENE: An intimate, cinematic medium close-up of the couple standing on the scenic stone bridge holding hands, looking deeply into each other's eyes.
- Their two dogs (from Image 2 and Image 3) MUST be prominently featured sitting or playing near their feet. Include the blue wheelchair harness perfectly on the first dog.
- Incorporate a small amount of Pokémon (not too many, keep it focused). The dogs should be interacting playfully with the Pokémon.
- No physical card borders or text, just the edge-to-edge illustration."""

VARIANTS = [
    "Variant 1: Golden hour sunset lighting. The two dogs are happily playing with a single cute Eevee on the stone bridge next to the couple. Warm, romantic, and highly detailed.",
    "Variant 2: Serene twilight lighting with soft glowing particles in the air. The dogs are sitting calmly beside the couple, while a Pikachu playfully sniffs the fluffy white dog. Beautiful, premium anime realism.",
    "Variant 3: Magical sunset reflection on the lake below. The dogs are eagerly greeting a friendly Togepi on the bridge. The lighting casts beautiful, anatomically correct shadows on the characters. Masterpiece quality."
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
    
    couple_img = Image.open(COUPLE_REF).convert("RGB")
    dog1_img = Image.open(DOG1_REF).convert("RGB")
    dog2_img = Image.open(DOG2_REF).convert("RGB")
    
    print("Starting generation of 3 concepts incorporating Lili and Bobo...", flush=True)
    
    for i, concept in enumerate(VARIANTS):
        idx = i + 1
        final_path = OUT_DIR / f"dog_wedding_concept_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"{BASE_PROMPT}\n\n{concept}"
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Dog Concept {idx}/3...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, couple_img, dog1_img, dog2_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_dog_concept_{idx:02d}.{ext}"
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
