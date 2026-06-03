import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_asian_stained_glass"

# References
CHAR_REF = Path(r"C:\Users\leric\Downloads\663441_in_1000x1000.jpg")

CARD_SIZE = (745, 1043) # 5:7 ratio, ~1K

# 5 different elegant poses
POSES = [
    ("The Blade Dance: She is mid-spin in an elegant dance, one leg lifted gracefully, her arms sweeping in a wide arc as her blades trail behind her like ribbons.", "01_blade_dance"),
    ("The Quiet Grace: She is kneeling elegantly in a traditional posture, her hands resting softly on her lap, her expression serene and contemplative.", "02_quiet_grace"),
    ("The Flowing Silk: She is standing tall with her back slightly arched, looking over her shoulder. Her sleeves and hair are caught in a dramatic, sweeping breeze that fills the frame.", "03_flowing_silk"),
    ("The Lotus Meditation: She is sitting in a graceful lotus position, her hands forming a delicate mudra, her blades floating in a perfect symmetrical circle around her like a halo.", "04_lotus_meditation"),
    ("The Defiant Stance: She is stepping forward in a deep, elegant martial arts stance, one hand extended forward with palm open, the other hand sweeping her hair back.", "05_defiant_stance")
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
    
    print("Starting generation of 5 Asian-Influenced Stained Glass Concepts...", flush=True)
    
    for idx, (pose_desc, prefix) in enumerate(POSES, start=1):
        final_path = OUT_DIR / f"irelia_asian_glass_{prefix}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"""You are a master illustrator known for blending modern character design with traditional Asian art aesthetics.
Input Image 1: CHARACTER REFERENCE. This is Irelia. Keep her facial structure, hair color, clothing, and general identity.

CREATE A BRAND NEW IMAGE FROM SCRATCH based on this concept:

ART STYLE: A beautiful modern illustration style heavily influenced by traditional Asian art (like modern Ukiyo-e, elegant ink wash painting, or high-fantasy Wuxia aesthetics). The character should look gorgeous and modern, but the rendering and line work should feel distinctly Asian in its brushwork and composition.
BACKGROUND: The background MUST be entirely filled with an intricate stained glass window, blending the traditional Asian character art with the stained glass aesthetic perfectly.

POSE DESCRIPTION: {pose_desc}

CRITICAL COMPOSITION INSTRUCTIONS:
- Irelia MUST be perfectly centered, standing front and center in the specific elegant pose described above.
- The stained glass MUST be directly behind her, filling and covering the entire background completely.
- Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Asian Stained Glass Concept {idx}/5 ({prefix})...", flush=True)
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
                        raw_path = OUT_DIR / f"raw_asian_glass_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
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
