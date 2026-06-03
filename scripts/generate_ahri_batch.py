import sys
import time
import random
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"

# Input Images
ART_PATH = Path(r"C:\Users\leric\.gemini\antigravity\brain\ff4af9f2-63c6-4f5e-84a4-c4a7a2167555\media__1779475142562.jpg")
OVERLAY_PATH = Path(r"C:\Users\leric\.gemini\antigravity\brain\ff4af9f2-63c6-4f5e-84a4-c4a7a2167555\media__1779475147046.jpg")

OUT_DIR = ROOT / "ahri_outputs"

PROMPT = """Image 1 is the base art. Image 2 is the TCG card UI overlay reference. 

Task: Transfer the exact UI overlays, borders, icons, and text from Image 2 onto the base art from Image 1.
1. The final output MUST be a 5:7 aspect ratio card.
2. DO NOT change, alter, or distort the character or art from Image 1 in any way. Keep it identical.
3. Transfer all card details exactly as they appear in Image 2, including the yellow line art borders, the top-left '3' mana crystal, the top-right '3' stat icon, and the main text box.
4. Reduce the amount of dark/black gradient filter at the bottom of the card. Make it only subtly dark—just enough so the text is readable, but preserving as much of the vibrant art underneath as possible.
5. Ensure the text 'Ahri' and 'INQUISITIVE' are clear and sharp. Ensure 'CHAMPION UNIT • AHRI • IONIA' is clear and sharp. All body text ("When I attack or defend, give an enemy unit here -2 this turn, to a minimum of 1.") and flavor text must be clear and sharp.
6. In the bottom right-hand corner, replace 'Kudos Productions' with 'Arcane Labs'. Keep the copyright © symbol and styling identical, just change the text to 'Arcane Labs'."""

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at {API_KEY_PATH}", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    art_img = Image.open(ART_PATH).convert("RGB")
    overlay_img = Image.open(OVERLAY_PATH).convert("RGB")

    print("Starting batch generation of 5 Ahri concepts...", flush=True)
    
    for i in range(1, 6):
        final_path = OUT_DIR / f"ahri_concept_{i:02d}.jpg"
        if final_path.exists():
            print(f"Skipping Concept {i}, already exists.", flush=True)
            continue
            
        max_attempts = 15
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Ahri Concept {i}/5 (Attempt {attempt}/{max_attempts})...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[PROMPT, art_img, overlay_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        out_path = OUT_DIR / f"ahri_concept_{i:02d}.{ext}"
                        out_path.write_bytes(part.inline_data.data)
                        print(f"Successfully generated concept {i} at: {out_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if i < 5:
                        print("Cooldown sleep for 15 seconds before next concept...", flush=True)
                        time.sleep(15)
                    break # Break retry loop
                    
            except Exception as e:
                print(f"Attempt {attempt} failed with error: {e}", flush=True)
                if attempt < max_attempts:
                    sleep_time = min(backoff_sec + random.uniform(1.5, 4.5), 55)
                    print(f"Sleeping {sleep_time:.2f}s before retry...", flush=True)
                    time.sleep(sleep_time)
                    backoff_sec = min(backoff_sec * 1.5, 50)
                    
    print("Batch generation complete!", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
