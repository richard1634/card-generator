import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "wedding_outputs_6"

# Input References
COUPLE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779496204298.jpg")
BOBO_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779498498093.jpg") # Dog in wheelchair
LILO_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779498805228.jpg") # New Lilo white dog with pointy ears

CARD_SIZE = (745, 1043) # Exact 5:7 ratio

BASE_PROMPT = """You are a master 2D illustrator. Your task is to create a breathtaking 'Full-Art Pokémon Card' masterpiece perfectly formatted for a 5:7 vertical layout.
Input Image 1: The Asian couple (use their exact facial features and likeness).
Input Image 2: Their dog Bobo (small brown/white dog with a blue wheelchair harness).
Input Image 3: Their dog Lilo (small white dog with pointy ears and black nose).

CRITICAL QUALITY INSTRUCTIONS:
- The couple MUST be wearing authentic, stylish Pokémon Trainer outfits (e.g., cool jackets, hats, fingerless gloves, vibrant anime streetwear). DO NOT put them in wedding attire. They are Pokémon Trainers.
- The two dogs MUST perfectly match the reference images (Input 2 & 3), including Bobo's blue wheelchair harness.
- The dogs MUST be shown playfully interacting with both an Eevee and a Pikachu at the couple's feet.
- This artwork must look meticulously hand-drawn, a highly realistic cinematic anime masterpiece by a professional artist.

SCENE: A beautiful sunset over a peaceful lake with a stone bridge."""

VARIANTS = [
    "Variant 1: Dynamic and energetic lighting. The couple is striking a confident Pokémon battle pose on the bridge. Their dogs, Lilo and Bobo, are running and playing happily with an Eevee and Pikachu. High action, vibrant colors.",
    "Variant 2: Serene golden hour lighting. The couple is resting against the stone railing of the bridge. Eevee is affectionately nuzzling Bobo in his wheelchair, while Pikachu playfully chases Lilo. Extremely heartwarming and detailed.",
    "Variant 3: Epic twilight lighting with glowing fireflies. The couple stands tall looking out at the lake. The two dogs and the two Pokémon (Eevee and Pikachu) are sitting in a cozy circle together on the ground. Masterpiece quality."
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
    bobo_img = Image.open(BOBO_REF).convert("RGB")
    lilo_img = Image.open(LILO_REF).convert("RGB")
    
    print("Starting generation of 3 Trainer concepts with the correct Lilo and Bobo...", flush=True)
    
    for i, concept in enumerate(VARIANTS):
        idx = i + 1
        final_path = OUT_DIR / f"trainer_dog_concept_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"{BASE_PROMPT}\n\n{concept}"
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Trainer Dog Concept {idx}/3...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, couple_img, bobo_img, lilo_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_trainer_dog_concept_{idx:02d}.{ext}"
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
