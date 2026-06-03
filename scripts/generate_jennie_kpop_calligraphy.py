import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = Path(r"C:\Users\leric\.gemini\antigravity\scratch\chaewon-osama-generator\generated_outputs")

CARD_SIZE = (1000, 1400)

# A highly aesthetic, clean K-pop photocard back design combining elegant Arabic calligraphy of "Inshallah" with Jennie-inspired gold arabesque art
PROMPT = (
    "A premium, minimalist K-pop photocard back design for Jennie. "
    "Theme: Modern Clean K-Pop Elegant Calligraphy. "
    "Center: Exquisite, flowing Arabic calligraphy of the phrase 'إن شاء الله' (Inshallah) rendered in a highly polished gold leaf texture. "
    "Typography: The name 'JENNIE' printed in an ultra-clean, elegant, editorial serif font (resembling a high-end K-pop album cover) below the calligraphy. "
    "Background: A luxurious, soft cream-to-sandy gold paper texture, with extremely subtle pastel sand-dune gradients and delicate, clean Middle Eastern geometric pattern highlights. "
    "Border: A single, ultra-thin, elegant gold arabesque geometric border outlining the card. "
    "Overall Style: Minimalist, dreamy, high-fashion K-pop agency print, extremely clean, modern, and aesthetically pleasing, vertical 5:7 layout, flat background art, no photos, no weapons, no tactical gear."
)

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
    im.save(target_path, quality=100, subsampling=0)
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    print("Starting generation of 3 Clean Jennie K-Pop Calligraphy Card Backs...", flush=True)
    
    total = 3
    for idx in range(1, total + 1):
        final_path = OUT_DIR / f"jennie_kpop_calligraphy_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Jennie Calligraphy Design {idx}/{total} (Attempt {attempt})...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=PROMPT,
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        raw_path = OUT_DIR / f"raw_jennie_calligraphy_{idx:02d}.jpg"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"SUCCESS! Jennie Calligraphy Design {idx} saved to: {final_path.name}", flush=True)
                        
                        if raw_path.exists():
                            raw_path.unlink()
                        success = True
                        break
                        
                if success:
                    if idx < total:
                        time.sleep(15)
                    break 
                    
            except Exception as e:
                print(f"Attempt {attempt} failed with error: {e}", flush=True)
                if attempt < max_attempts:
                    time.sleep(backoff_sec)
                    backoff_sec *= 1.5
                    
    print("\nJennie K-Pop calligraphy card back designs completed successfully!", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
