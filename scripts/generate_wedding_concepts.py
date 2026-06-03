import sys
import time
import random
from pathlib import Path
from google import genai

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "wedding_outputs"

VARIANTS = [
    "Professional concept 1: NanoBananaPro high-fidelity Stained glass window art style, Pokémon Trading Card Game Tag Team art. An Asian man and an Asian woman standing side-by-side in confident, dynamic tag-team poses, holding hands. The background features beautiful stained glass cherry blossoms and an amusement park castle. Vibrant, rich colors.",
    "Professional concept 2: NanoBananaPro premium full-art illustration, Tag Team GX style, magnificent stained-glass window medium. An Asian couple standing confidently together. Radiant sunlight shining through colorful stained glass. Elements of springtime, cherry blossoms, and a fantasy castle integrated into the glass design.",
    "Professional concept 3: NanoBananaPro ultra-detailed glowing holographic Pokémon card illustration in a stained-glass style. An Asian couple, dressed in sleek heroic outfits, throwing a Poké Ball together. Intricate stained-glass mosaic of pink cherry blossoms and a majestic theme park castle.",
    "Professional concept 4: NanoBananaPro cinematic tag-team full-art illustration in a vibrant stained glass aesthetic. An Asian man with short dark hair and an Asian woman with long dark hair, holding hands and smiling. Surrounded by swirling stained glass cherry blossom petals.",
    "Professional concept 5: NanoBananaPro masterpiece stained glass art, Pokémon TCG style. A romantic but action-packed scene of two Asian trainers standing back-to-back. The stained glass panels behind them depict blooming cherry blossom trees and a fantasy castle, backlit by radiant sunlight."
]

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at {API_KEY_PATH}", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    print("Starting batch generation of 5 Wedding concepts using API...", flush=True)
    
    for i, prompt in enumerate(VARIANTS):
        idx = i + 1
        final_path = OUT_DIR / f"wedding_concept_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Wedding Concept {idx}/5...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[prompt],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        out_path = OUT_DIR / f"wedding_concept_{idx:02d}.{ext}"
                        out_path.write_bytes(part.inline_data.data)
                        print(f"Successfully generated concept {idx} at: {out_path.name}", flush=True)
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
