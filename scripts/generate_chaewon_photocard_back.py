import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = Path(r"C:\Users\leric\.gemini\antigravity\scratch\chaewon-osama-generator\generated_outputs")

CARD_SIZE = (1000, 1400) # Standard high-quality 5:7 vertical photocard back

# Beautiful, diverse concepts for K-pop photocard backs
PROMPTS = [
    # Concept 1: Y2K Holographic Mint & Chrome Celestial Starburst
    "A premium, vector-style K-pop photocard back design for Kim Chaewon. "
    "Theme: Y2K Holographic Mint and Chrome Celestial Dream. "
    "Center: A highly detailed, shiny liquid metal chrome starburst emblem with elegant clean lines. "
    "Typography: The name 'CHAEWON' in a sleek modern sans-serif font, accompanied by a delicate, elegant cursive signature. "
    "Background: A luxurious smooth holographic gradient with soft pastel mint green, lavender, iridescent silver, and cool metallic grey. "
    "Border: Subtle retro-futuristic geometric frames. "
    "Clean vector-style graphic design, extremely high resolution, vertical 5:7 layout, flat background design, no photo.",

    # Concept 2: Elegant Midnight Sapphire & Holographic Gold Constellations
    "A luxurious, elegant K-pop photocard back design for Kim Chaewon. "
    "Theme: Velvet Midnight and Holographic Constellations. "
    "Center: A beautiful stylized moon phase and star constellation layout in polished metallic gold. "
    "Typography: Elegant serif typeface reading 'Kim Chaewon' and 'LE SSERAFIM'. "
    "Background: Deep velvet royal blue and dark navy with a subtle dusting of iridescent purple starlight. "
    "Border: Thin, delicate gold foil line frames. "
    "Premium graphic design, elegant luxury aesthetic, vertical 5:7 layout, flat background design, no photo.",

    # Concept 3: Y2K Cyberpunk Pink Chrome & Liquid Metal Cheetah
    "An aesthetic, vibrant y2k K-pop photocard back design for Kim Chaewon. "
    "Theme: Y2K Cyberpunk Pink Chrome. "
    "Center: A stylized minimalist cheetah mascot silhouette rendered in reflective pink chrome liquid metal. "
    "Typography: Stylized futuristic tech font reading 'CHAEWON'. "
    "Background: Vibrant holographic neon pink, soft purple, and chrome liquid gradients. "
    "Borders: Cyberpunk vector accents and glowing grid lines. "
    "High-energy, futuristic, modern graphic design, vertical 5:7 layout, flat background design, no photo.",

    # Concept 4: Soft Pastel Peach Blossom & Gold Leaf Mandala
    "A beautiful, soft K-pop photocard back design for Kim Chaewon. "
    "Theme: Soft Pastel Peach Blossom and Gold Leaf. "
    "Center: A delicate geometric sakura lotus mandala pattern made of shining gold foil. "
    "Typography: Elegant, clean typography reading 'CHAEWON' and a warm handwritten cursive message 'FEARLESS'. "
    "Background: A soft pastel peach-to-pink watercolor gradient with delicate cream textures. "
    "Border: Soft gold leaf borders. "
    "Gentle, high-aesthetic, dreamy graphic design, vertical 5:7 layout, flat background design, no photo.",

    # Concept 5: Neo-Noir Holographic Monochrome Techwear Monogram
    "A bold, high-fashion K-pop photocard back design for Kim Chaewon. "
    "Theme: Neo-Noir Holographic Monochrome. "
    "Center: A bold, stylized geometric 'C' monogram in glossy onyx black chrome. "
    "Typography: Bold, high-fashion techwear-style print reading 'CHAEWON' and a clean layout. "
    "Background: A dark carbon fiber texture and metallic silver gradient with sharp neon blue accents. "
    "Border: Tactical industrial framing lines. "
    "Edgy, high-fidelity graphic design, premium aesthetic, vertical 5:7 layout, flat background design, no photo."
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

    # Resize to exact card size using Lanczos upscaling for pristine sharpness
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
    
    print("Starting generation of 5 Premium Chaewon Photocard Back Designs...", flush=True)
    
    for idx, prompt in enumerate(PROMPTS, 1):
        final_path = OUT_DIR / f"chaewon_back_design_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Design {idx}/5 (Attempt {attempt})...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=prompt,
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        raw_path = OUT_DIR / f"raw_back_{idx:02d}.jpg"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"SUCCESS! Design {idx} saved to: {final_path.name}", flush=True)
                        
                        # Cleanup raw file
                        if raw_path.exists():
                            raw_path.unlink()
                        success = True
                        break
                        
                if success:
                    if idx < len(PROMPTS):
                        time.sleep(15) # Rate limiting backoff
                    break 
                    
            except Exception as e:
                print(f"Attempt {attempt} failed with error: {e}", flush=True)
                if attempt < max_attempts:
                    time.sleep(backoff_sec)
                    backoff_sec *= 1.5
                    
    print("\nAll 5 premium card back designs completed successfully!", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
