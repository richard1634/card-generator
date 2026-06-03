import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = Path(r"C:\Users\leric\.gemini\antigravity\scratch\chaewon-osama-generator\generated_outputs")

CARD_SIZE = (1000, 1400)

# 5 distinct tactical card backs, each physically rendering its specific version name
PROMPTS = [
    # Design 1: "LOCKED & LOADED VERSION" (Holographic Mint & Chrome)
    "A premium, vector-style K-pop photocard back design for Kim Chaewon. "
    "Theme: Y2K Holographic Mint and Chrome Celestial. "
    "Center: A highly detailed liquid chrome AK-47 rifle silhouette emblem. "
    "Typography: The text 'CHAEWON' and 'LOCKED & LOADED VERSION' must be printed clearly in a sleek, modern chrome sans-serif font. "
    "Background: A luxurious smooth holographic gradient of mint green, lavender, and silver. "
    "Border: Subtle retro-futuristic geometric frames. "
    "Flat vector-style print, vertical 5:7 layout, premium modern aesthetic, no photo.",

    # Design 2: "POINT & SHOOT VERSION" (Velvet Midnight Sapphire & Gold Constellations)
    "A luxurious, elegant K-pop photocard back design for Kim Chaewon. "
    "Theme: Velvet Midnight Sapphire and Constellations. "
    "Center: A beautiful gold foil AK-47 rifle silhouette. "
    "Typography: Elegant gold foil typography reading 'CHAEWON' and 'POINT & SHOOT VERSION' printed clearly in the center. "
    "Background: Deep velvet royal blue and dark navy with a subtle dusting of gold stardust. "
    "Border: Thin gold foil border frames. "
    "Premium graphic design, elegant luxury aesthetic, vertical 5:7 layout, no photo.",

    # Design 3: "ARMED & DANGEROUS VERSION" (Y2K Cyberpunk Pink Chrome)
    "An aesthetic, vibrant y2k K-pop photocard back design for Kim Chaewon. "
    "Theme: Y2K Cyberpunk Pink Chrome. "
    "Center: A stylized pink chrome liquid metal cheetah mascot silhouette next to a miniature chrome rifle silhouette. "
    "Typography: Reflective pink chrome typography reading 'CHAEWON' and 'ARMED & DANGEROUS VERSION' printed clearly in the center. "
    "Background: Vibrant holographic neon pink, soft purple, and chrome liquid gradients. "
    "Borders: Cyberpunk vector accents and glowing grid lines. "
    "High-energy modern graphic design, vertical 5:7 layout, no photo.",

    # Design 4: "TACTICAL HUD VERSION" (Holographic Grid & Neon Laser HUD)
    "A premium K-pop photocard back design for Kim Chaewon. "
    "Theme: Tactical Laser HUD. "
    "Center: A stylized chrome outline of an AK-47 rifle, overlaid with a glowing neon red laser gunsight crosshair. "
    "Typography: Neon red vector typography reading 'CHAEWON' and 'TACTICAL HUD VERSION' printed clearly. "
    "Background: Obsidian black carbon texture with glowing neon red grid lines. "
    "Border: Technical cybernetic HUD border. "
    "Flat vector-style print, vertical 5:7 layout, high-energy cyber aesthetic, no photo.",

    # Design 5: "STEALTH ONYX VERSION" (Stealth Onyx Monochrome)
    "A sleek, minimalist K-pop photocard back design for Kim Chaewon. "
    "Theme: Stealth Monochrome. "
    "Center: A beautiful, glossy jet-black reflective silhouette of an AK-47 rifle. "
    "Typography: Clean matte-silver typography reading 'CHAEWON' and 'STEALTH ONYX VERSION' printed clearly. "
    "Background: A luxurious matte onyx-black background with subtle geometric dark grey textures. "
    "Border: Ultra-thin glossy black border lines. "
    "Premium stealth luxury aesthetic, vertical 5:7 layout, no photo."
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
    im.save(target_path, quality=100, subsampling=0)
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    print("Starting generation of 5 Tactical v3 (Version Text Printed) Photocard Back Designs...", flush=True)
    
    total = 5
    for idx, prompt in enumerate(PROMPTS, 1):
        final_path = OUT_DIR / f"chaewon_tactical_v3_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Tactical v3 Design {idx}/{total} (Attempt {attempt})...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=prompt,
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        raw_path = OUT_DIR / f"raw_tactical_v3_{idx:02d}.jpg"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"SUCCESS! Tactical v3 Design {idx} saved to: {final_path.name}", flush=True)
                        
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
                    
    print("\nAll 5 Tactical v3 card back designs completed successfully!", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
