import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = Path(r"C:\Users\leric\.gemini\antigravity\scratch\chaewon-osama-generator\generated_outputs")

CARD_SIZE = (1000, 1400)

# Clean card art on a 100% solid flat black background printing "AMERICA VERSION"
PROMPT = (
    "A premium, ultra-minimalist K-pop photocard back design for Kim Chaewon. "
    "Theme: America Version Clean Card Art. "
    "Background: Strictly solid flat black background, 100% solid pure black (#000000), completely free of any textures, carbon fiber patterns, gradients, shadows, grids, or background details. "
    "Center Card Art: A highly detailed glossy black and silver chrome AK-47 rifle silhouette emblem. "
    "Typography: The text 'CHAEWON' and 'AMERICA VERSION' must be printed clearly in a flat, crisp matte-silver sans-serif typeface. "
    "Overall Style: Extreme minimalist, high-contrast flat graphic design, print-ready asset, vertical 5:7 layout, no photo."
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
    
    print("Starting generation of 3 Clean America Version Card Art Designs (Flat Black Background)...", flush=True)
    
    total = 3
    for idx in range(1, total + 1):
        final_path = OUT_DIR / f"chaewon_america_clean_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Clean America Design {idx}/{total} (Attempt {attempt})...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=PROMPT,
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        raw_path = OUT_DIR / f"raw_america_clean_{idx:02d}.jpg"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"SUCCESS! Clean America Design {idx} saved to: {final_path.name}", flush=True)
                        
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
                    
    print("\nClean America Version card art designs completed successfully!", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
