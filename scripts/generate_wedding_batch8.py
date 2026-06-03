import sys
import time
import random
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "wedding_outputs_8"

# Input References
COUPLE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779500351912.jpg")
BOBO_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779498498093.jpg")
LILO_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779498805228.jpg")

CARD_SIZE = (745, 1043) # Exact 5:7 ratio

BASE_PROMPT = """You are a master 2D illustrator. Your task is to create a breathtaking 'Full-Art Pokémon Card' masterpiece for a couple's wedding.
Input Image 1: The Asian couple (use their exact facial features and likeness).
Input Image 2: Their dog Bobo (small brown/white dog with a blue wheelchair harness).
Input Image 3: Their dog Lilo (small white dog with pointy ears and black nose).

CRITICAL QUALITY INSTRUCTIONS:
- CLOTHING: The couple must be wearing elegant, formal attire suitable for a wedding card, but subtly styled like Elite Pokémon Champions (e.g., a sharp tailored suit and an elegant flowing dress). DO NOT put Poké Balls on their clothing. It must look natural, high-end, and hand-drawn, NOT forced or AI-generated.
- LIKENESS: The two people must look EXACTLY like the reference photo. 
- THE DOGS: Both dogs (Lilo and Bobo in his harness) MUST be seamlessly integrated in the scene.
- AESTHETIC: A highly realistic cinematic anime masterpiece. Perfect 5:7 vertical layout. No physical borders or text.

SCENE: A beautiful, romantic lake setting with a stone bridge (inspired by the reference photo)."""

VARIANTS = [
    "Variation 1: Golden hour glow. The couple is standing gracefully together. Lilo and Bobo are happily playing with an Eevee and Pikachu at their feet.",
    "Variation 2: Serene twilight lighting with soft glowing particles. The couple is sharing a romantic moment. Eevee is affectionately nuzzling Bobo in his wheelchair, while Pikachu sits with Lilo.",
    "Variation 3: Epic sunset reflection on the water. The couple looks stunning in their formal attire. The dogs and the two Pokémon are sitting happily in a row near them.",
    "Variation 4: High-angle cinematic shot from above the bridge. The couple walks hand-in-hand while Pikachu rides on the man's shoulder. Lilo and Bobo trot alongside them with Eevee.",
    "Variation 5: A close-up intimate portrait. The couple holds hands, perfectly capturing their likeness. Bobo and Lilo are resting peacefully on the stone wall behind them next to Eevee.",
    "Variation 6: Starry night sky reflecting off the calm lake. The couple is silhouetted slightly by the moonlight but highly detailed. Pikachu is using a tiny spark to illuminate the path for Lilo and Bobo.",
    "Variation 7: A wide establishing shot of the majestic stone bridge at dawn. The couple looks out over the water. The two dogs are happily greeting a Luvdisc that leaped from the lake.",
    "Variation 8: Mid-day bright and joyful anime lighting with cherry blossoms falling. The couple is laughing together. Eevee and Pikachu are playfully chasing Lilo around Bobo's wheelchair.",
    "Variation 9: A magical fantasy atmosphere with floating lanterns in the background. The couple is framed beautifully in the center. The dogs and Pokémon watch the lanterns together.",
    "Variation 10: Deep romantic crimson sunset. The couple is looking into each other's eyes. Bobo is looking up at them happily, while Lilo is asleep next to a resting Eevee."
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
    
    print("Starting generation of 10 slightly varied Champion Wedding concepts...", flush=True)
    
    for i, concept in enumerate(VARIANTS):
        idx = i + 1
        final_path = OUT_DIR / f"champion_variation_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"{BASE_PROMPT}\n\n{concept}"
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Variation {idx}/10...", flush=True)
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
                        raw_path = OUT_DIR / f"raw_variation_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < 10:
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
