import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "wedding_outputs_9"

# Input References
COUPLE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779500351912.jpg")
BOBO_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779498498093.jpg")
LILO_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779498805228.jpg")

CARD_SIZE = (745, 1043) # Exact 5:7 ratio

BASE_PROMPT = """You are a master 3D/CGI artist and photographer. Your task is to create a breathtaking 'Full-Art Pokémon Card' masterpiece for a couple's wedding.
Input Image 1: The Asian couple (use their exact facial features and likeness).
Input Image 2: Their dog Bobo (small brown/white dog with a blue wheelchair harness).
Input Image 3: Their dog Lilo (small white dog with pointy ears and black nose).

CRITICAL QUALITY INSTRUCTIONS - HYPER REALISM:
- AESTHETIC: This must NOT look like anime. It must be HYPER-REALISTIC. Incredible photorealistic skin textures, lifelike hair, realistic fabric materials, and ultra-high-definition cinematic photography.
- CLOTHING: The couple must be wearing elegant, formal attire suitable for a wedding card, subtly styled like Elite Pokémon Champions (e.g., a sharp tailored suit and an elegant flowing dress). DO NOT put Poké Balls on their clothing. The fabrics should look photorealistic.
- LIKENESS: The two people must look EXACTLY like the reference photo with photorealistic fidelity. 
- THE DOGS & POKÉMON: Both dogs (Lilo and Bobo in his harness) MUST be seamlessly integrated in the scene looking photorealistic. Eevee and Pikachu must also be rendered in a highly realistic, lifelike, premium 3D/CGI style (like Detective Pikachu movie style but more elegant).
- Perfect 5:7 vertical layout. No physical borders or text.

SCENE: A beautiful, romantic hyper-realistic lake setting with a stone bridge."""

VARIANTS = [
    "Variant 1: Hyper-realistic golden hour lighting. The couple is standing gracefully together. Photorealistic sunlight illuminating their faces perfectly. Lilo and Bobo are happily playing with a highly lifelike Eevee and Pikachu at their feet. Unbelievable detail.",
    "Variant 2: Hyper-realistic serene twilight lighting with soft glowing particles. The couple is sharing a romantic moment. A highly detailed, fluffy Eevee is affectionately nuzzling Bobo in his wheelchair, while a lifelike Pikachu sits with Lilo. Cinematic depth of field.",
    "Variant 3: Epic hyper-realistic sunset reflection on the water. The couple looks stunning in their formal attire with crisp, photorealistic fabric textures. The dogs and the two Pokémon are sitting happily in a row near them. Ray-traced lighting quality."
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
    
    print("Starting generation of 3 HYPER REALISTIC Champion Wedding concepts...", flush=True)
    
    for i, concept in enumerate(VARIANTS):
        idx = i + 1
        final_path = OUT_DIR / f"hyper_realistic_concept_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"{BASE_PROMPT}\n\n{concept}"
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Hyper-Realistic Concept {idx}/3...", flush=True)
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
                        raw_path = OUT_DIR / f"raw_hyper_realistic_{idx:02d}.{ext}"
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
