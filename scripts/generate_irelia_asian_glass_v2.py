import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_quiet_grace_refined"

# References
CHAR_REF = Path(r"C:\Users\leric\Downloads\663441_in_1000x1000.jpg")

CARD_SIZE = (745, 1043) # 5:7 ratio, ~1K

# 4 different variations for simplifying the background
VARIATIONS = [
    ("Subtle Geometric Glass: The background is a very simple, muted stained glass window made of large, elegant geometric panels with minimal details.", "01_subtle_geometric"),
    ("Soft Pastel Glass: The background is a soft, dreamy pastel stained glass window with very few lead lines, providing a gentle, uncluttered backdrop.", "02_soft_pastel"),
    ("Elegant Monochrome Glass: The background is an elegant, monochromatic stained glass window with sleek gold lead lines, keeping the visual noise extremely low.", "03_elegant_monochrome"),
    ("Deep Moody Large-Pane Glass: The background features very large, dark, and moody stained glass panes that are heavily shadowed, ensuring the bright character pops perfectly against it.", "04_moody_large_pane")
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
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    char_img = Image.open(CHAR_REF).convert("RGB")
    
    print("Starting generation of 4 Refined Quiet Grace Concepts...", flush=True)
    
    for idx, (bg_desc, prefix) in enumerate(VARIATIONS, start=1):
        final_path = OUT_DIR / f"irelia_quiet_grace_v2_{prefix}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"""You are a master illustrator known for blending modern character design with traditional Asian art aesthetics.
Input Image 1: CHARACTER REFERENCE. This is Irelia. Keep her facial structure, hair color, clothing, and general identity.

CREATE A BRAND NEW IMAGE FROM SCRATCH based on this concept:

ART STYLE: A beautiful modern illustration style heavily influenced by traditional Asian art (like elegant ink wash painting or high-fantasy Wuxia aesthetics).
POSE: The Quiet Grace. She is kneeling or sitting elegantly in a traditional posture, her hands resting softly, her expression serene and contemplative.

BACKGROUND MODIFIER: {bg_desc}

CRITICAL COMPOSITION INSTRUCTIONS:
- FRAMING: You MUST position Irelia higher up in the shot (waist-up or chest-up portrait framing) so her head and shoulders are near the top-middle of the frame. DO NOT frame her too low at the bottom of the image.
- BACKGROUND: The stained glass MUST be directly behind her filling the entire background, but it MUST be simplified. It should NOT be "loud" or overly busy. Keep the background clean and elegant so it doesn't distract from her.
- Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Refined Concept {idx}/4 ({prefix})...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, char_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_quiet_grace_v2_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < 4:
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
