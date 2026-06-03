import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "wedding_outputs_3"

# User's uploaded reference photo of the couple
REF_IMG_PATH = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779496204298.jpg")

CARD_SIZE = (745, 1043) # Exact 5:7 ratio

BASE_PROMPT = """Input Image 1 is a reference photo of an Asian couple standing on a bridge. 
TASK: You are a professional Trading Card Game illustrator. Your job is to create a 'Full-Art Tag Team Pokémon Card' illustration. 
1. Use the EXACT likeness, facial features, and hairstyles of the couple from the reference photo. Transform them into stylish, heroic Pokémon Trainers in the classic high-fidelity, vibrant anime TCG art style.
2. The artwork MUST fill the entire canvas (Full-Art card aesthetic) with dynamic action, glowing effects, and a highly polished finish. 
3. DO NOT include physical card borders or text (we will add those later). Just create the edge-to-edge illustration perfectly suited for a 5:7 vertical card."""

VARIANTS = [
    "Concept Direction 1: The couple is standing back-to-back in dynamic, confident Pokémon battle poses. They are dressed in elegant, wedding-inspired trainer outfits (e.g., a sleek white suit and a flowing white dress adapted for a fantasy journey). Swirling cherry blossom petals surround them in the air.",
    "Concept Direction 2: An adventurous, romantic scene. The couple is riding a stylish tandem bicycle with 'Just Married' tin cans trailing behind. They are tossing a single Poké Ball into the sky that bursts into a glowing heart shape. Joyful and highly energetic anime style.",
    "Concept Direction 3: A breathtaking, serene full-art scene. The couple is standing on a beautiful stone bridge over a peaceful lake at sunset. They are holding hands, looking at each other warmly. Subtle, magical lighting with floating Luvdiscs in the water below."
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
    if not REF_IMG_PATH.exists():
        print(f"ERROR: Reference image not found at {REF_IMG_PATH}", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    ref_img = Image.open(REF_IMG_PATH).convert("RGB")
    
    print("Starting batch generation of 3 new Wedding concepts with REFERENCE IMAGE...", flush=True)
    
    for i, concept in enumerate(VARIANTS):
        idx = i + 1
        final_path = OUT_DIR / f"final_wedding_concept_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"{BASE_PROMPT}\n\n{concept}"
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Final Wedding Concept {idx}/3...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, ref_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_final_concept_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated and cropped concept {idx} at: {final_path.name}", flush=True)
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
