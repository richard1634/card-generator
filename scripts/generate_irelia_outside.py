import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_ionia_outside_outputs"

# References
STYLE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779644639659.jpg")
CHAR_REF = Path(r"C:\Users\leric\Downloads\663441_in_1000x1000.jpg")

CARD_SIZE = (745, 1043) # 5:7 ratio, around 1K resolution

VARIATIONS = [
    "She is sitting on the grass in a lush Ionian meadow under a giant pink Spirit Tree, laughing as a playful white kitten chases a falling petal.",
    "She is kneeling by a crystalline Ionian stream with ancient stone bridges in the background, gently petting a fluffy ginger tabby cat on a rock.",
    "She is relaxing in a sunlit Ionian courtyard garden filled with vibrant flora and floating magic, holding a sleepy black cat in her arms.",
    "She is lounging on a wooden porch outside a traditional Ionian temple on a bright sunny day, dangling a blade of grass for an energetic calico cat.",
    "She is walking through a vibrant Ionian forest with glowing spirits, and a majestic long-haired white cat is following closely at her feet.",
    "She is resting against a giant weeping willow tree in the Ionian countryside, gently stroking a grey tabby cat that is curled up in her lap.",
    "She is sitting on a stone ledge overlooking a breathtaking Ionian valley at golden hour, a tuxedo cat playfully swatting at her hair.",
    "She is in a serene outdoor meditation garden with raked sand and bonsai trees, distracted by a tiny orange kitten trying to climb her leg.",
    "She is at the edge of a lotus pond in an Ionian sanctuary. A beautiful tortoiseshell cat is batting at the water while she watches affectionately.",
    "She is exploring a vibrant outdoor Ionian market street surrounded by nature, carrying a small fluffy cat in her arms while smiling softly."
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
    style_img = Image.open(STYLE_REF).convert("RGB")
    
    print("Starting generation of 10 Irelia Outside Concepts...", flush=True)
    
    for idx, variation in enumerate(VARIATIONS, start=1):
        final_path = OUT_DIR / f"irelia_ionia_outside_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"""You are a master 3D CGI artist and cinematographer. Create a BRAND NEW IMAGE from scratch.
Input Image 1: STRICTLY FOR ART STYLE. You MUST replicate this high-end, 3D CGI, photorealistic rendering style exactly. Pay attention to the realistic skin texture, modern studio lighting, and high-quality camera lens effect. Avoid cheap, generic, or overly glossy AI looks—make it look like a multi-million dollar cinematic render or ultra-realistic cosplay photography.
Input Image 2: CHARACTER REFERENCE. This is Irelia. Keep her facial structure, hair color, and general identity.

SCENE DESCRIPTION:
Irelia is outside in Ionia (a magical, nature-filled, Asian-inspired fantasy nation) on her day off, playing with her cat.
Specific detail for this image: {variation}

CRITICAL INSTRUCTIONS:
- Generate a completely new scene from scratch. DO NOT face-swap.
- The art style MUST perfectly match the photorealistic 3D render style and quality of Input Image 1.
- She should look relaxed, off-duty, and casual in the outdoors.
- The environment should look like a beautiful, natural landscape in Ionia.
- Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Irelia Outside Concept {idx}/10...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, style_img, char_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_irelia_outside_{idx:02d}.{ext}"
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
