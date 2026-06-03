import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_ionian_glass_5k"

# References
BASE_REF = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_quiet_grace_4k_final\irelia_quiet_grace_4k_05.jpg")

# 5K resolution at 5:7 aspect ratio
CARD_SIZE = (3571, 5000) 

# 10 simple Asian/Ionian inspired stained glass designs
STYLES = [
    ("Minimalist Ionian Crest", "A very simple, minimalist stained glass pattern resembling an Ionian crest, using soft pastel pinks and whites that fade gently outward."),
    ("Elegant Bamboo", "A simple, elegant design of bamboo shoots and leaves translated into minimalist green and gold stained glass panes that fade into white."),
    ("Swirling Clouds", "Soft, swirling wind and cloud motifs inspired by traditional Asian ink wash paintings, rendered in smooth frosted stained glass fading to white edges."),
    ("Lotus Blooming", "Very simple, large lotus flower petals blooming across the stained glass in muted pastel pinks and golds, fading cleanly into the white background."),
    ("Cresting Waves", "Gentle, abstract cresting waves in muted pastel blues and teals, made of large simple glass panels that dissolve into white space."),
    ("Soaring Crane", "A single elegant origami crane motif surrounded by abstract, simple geometric stained glass shards in soft sunset colors, fading out to white."),
    ("Temple Archway", "A minimalist silhouette of a traditional Asian temple archway (Torii) translated into warm, simple pastel stained glass fading into a clean white edge."),
    ("Falling Sakura", "Simple falling cherry blossom (sakura) petals frozen in clear and pale pink stained glass panels, keeping the design extremely clean and fading to white."),
    ("Spiritual Ribbons", "Sweeping, elegant ribbons of soft purple and gold spiritual Ionian magic, captured in simple sweeping stained glass panes fading to white."),
    ("Zen Garden Ripples", "Abstract, concentric circular ripples mimicking a Zen sand garden, translated into beautifully simple frosted and pastel stained glass fading completely to white.")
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

    # High-quality Lanczos upscaling to 5K
    im = im.resize(CARD_SIZE, Image.Resampling.LANCZOS)
    im.save(target_path, quality=100)
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    base_img = Image.open(BASE_REF).convert("RGB")
    
    print("Starting generation of 10 Simple Ionian Glass Concepts at 5K...", flush=True)
    
    for idx, (name, bg_desc) in enumerate(STYLES, start=1):
        prefix = name.lower().replace(" ", "_")
        final_path = OUT_DIR / f"irelia_5k_glass_{idx:02d}_{prefix}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"""You are a master illustrator and photo editor. Output at the absolute maximum 5K resolution, highest possible fidelity.
Input Image 1: BASE ARTWORK. This is the exact artwork image you must use.

CRITICAL INSTRUCTIONS:
- You must PERFECTLY maintain the character (Irelia), her exact pose, the elegant Asian art style, her expression, and the framing from Input Image 1. DO NOT change the character at all.
- THE ONLY CHANGE: Replace the stained glass pattern behind her with this new design: {bg_desc}
- The new stained glass must still completely cover the background behind her, keeping the same beautiful fade-to-white aesthetic at the edges.
- Keep the stained glass design VERY SIMPLE and elegant so it does not distract from the character.
- Render in the highest possible quality, ensuring crisp lines.
- Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating 5K Concept {idx}/10 ({name})...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, base_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_5k_glass_{idx:02d}.{ext}"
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
