import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "akali_card_overlay_4k"
REF_IMG = ROOT / "akali_newjeans_concept_13" / "akali_concept_13_03.jpg"

CARD_SIZE = (2857, 4000)

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    try:
        ref_image = Image.open(REF_IMG).convert("RGB")
    except Exception as e:
        print(f"ERROR loading reference image: {e}")
        return 1
    
    print("Starting generation of 5 Akali Riftbound Legends Cards...", flush=True)
    
    prompt = """You are a master graphic designer and UI artist for the official 'Riftbound Legends' Trading Card Game. Output at the absolute maximum 4K resolution, highest possible fidelity.

Input Image 1: BASE ARTWORK. This is the exact artwork image you must use for the background. You MUST recreate this exact beautiful image perfectly.

CRITICAL INSTRUCTIONS:
- 1. BASE ART: You must perfectly preserve the background artwork of Input Image 1 pixel-for-pixel (her exact face, the pink bunny doodle on her white crop top, the distressed hat, the blue pants, the white cloud KDA belt, the daggers, the neon background). DO NOT alter her pose or the art itself.
- 2. CARD OVERLAY: Add a stunning, ultra-premium, official-looking TCG card overlay / UI frame on top of the image. The UI should look like a highly polished digital trading card game (holographic borders, sleek futuristic or mystical text boxes, premium metallic trim).
- 3. EXACT TEXT: The overlay MUST include the following text EXACTLY, formatted cleanly and legibly:
  Name Plate (top or middle): "Akali — Rogue Assassin"
  Domains Plate (under name): "Domains: Chaos / Fury"
  Rules Text Box (at the bottom): "Passive:\nOnce per turn: When you play an Ambush unit or reveal a Hidden card during a Showdown, it gains +2 Might for that combat."
- The text must be incredibly sharp, legible, and cleanly formatted inside elegant UI boxes that frame the character perfectly without obscuring her beautiful face. Do NOT misspell the text.

CRITICAL NEGATIVE PROMPT: DO NOT change the background art. Do not alter her face or clothing. Do not misspell the rules text.
"""
    
    total_images = 5
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"akali_card_4k_{idx:02d}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Card Overlay Concept {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[prompt, ref_image]
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        raw_path = OUT_DIR / f"raw_akali_card_{idx:02d}.jpg"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        # Pure crop to 5:7 without any resizing stretch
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
                            
                        # Upscale to 4K for the final card
                        im = im.resize(CARD_SIZE, Image.Resampling.LANCZOS)
                        im.save(final_path, quality=100, subsampling=0)
                        
                        print(f"Successfully generated 4K card concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < total_images:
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
