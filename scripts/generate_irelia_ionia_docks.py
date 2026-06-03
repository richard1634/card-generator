import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_ionia_docks_outputs"

# References
STYLE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779644639659.jpg")
CHAR_REF = Path(r"C:\Users\leric\Downloads\663441_in_1000x1000.jpg")
SCENE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779650046441.png")

CARD_SIZE = (745, 1043) # 5:7 ratio, ~1K

VARIATIONS = [
    "She is sitting on the edge of the soaring stone decks, legs dangling off the side, while a curious white cat peers over the edge next to her.",
    "She is walking along the grand bridge of the decks, carrying a sleepy ginger tabby cat in her arms against the backdrop of the massive stone arches.",
    "She is kneeling on the ancient stone pathways of the docks, offering a treat to a small calico kitten, with the towering Ionian architecture behind her.",
    "She is leaning casually against one of the massive stone pillars of the decks, a fluffy black cat rubbing affectionately against her leg.",
    "She is relaxing on a woven mat laid out on the high stone terraces of the docks, watching the sunset while stroking a tuxedo cat.",
    "She is playing with a feather wand toy for an energetic grey tabby on the wide, mist-covered stone pathways of the majestic Ionian decks.",
    "She is taking a casual selfie while standing near the edge of the majestic stone docks, a majestic long-haired white cat perched on her shoulder.",
    "She is meditating peacefully near the towering pillars of the docks, completely ignoring a tiny orange kitten trying to climb onto her lap.",
    "She is standing proudly on the massive stone archways, wind blowing her hair, holding a beautiful tortoiseshell cat like a baby.",
    "She is sitting cross-legged on the majestic stone decks of Ionia at dawn, gently brushing the fur of a large fluffy cat resting in her lap."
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
    scene_img = Image.open(SCENE_REF).convert("RGB")
    
    print("Starting generation of 10 Irelia Docks Concepts...", flush=True)
    
    for idx, variation in enumerate(VARIATIONS, start=1):
        final_path = OUT_DIR / f"irelia_ionia_docks_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"""You are a master 3D CGI artist and cinematographer. Create a BRAND NEW IMAGE from scratch.
Input Image 1: STRICTLY FOR ART STYLE. You MUST replicate this high-end, 3D CGI, photorealistic rendering style exactly. Avoid generic AI looks—make it look like a multi-million dollar cinematic render.
Input Image 2: CHARACTER REFERENCE. This is Irelia. Keep her facial structure, hair color, and general identity.
Input Image 3: SCENE AND ARCHITECTURE REFERENCE. The environment MUST closely resemble these soaring Ionian stone decks/docks and pillars.

SCENE DESCRIPTION:
Irelia is outside at the majestic Ionian stone decks/docks (matching Input Image 3) on her day off, playing with her cat.
Specific detail for this image: {variation}

CRITICAL INSTRUCTIONS:
- Generate a completely new scene from scratch.
- The art style MUST perfectly match the photorealistic 3D render style and quality of Input Image 1.
- The background architecture MUST feature the towering stone pillars and misty heights of the Ionia decks shown in Input Image 3.
- Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Irelia Docks Concept {idx}/10...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, style_img, char_img, scene_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_irelia_docks_{idx:02d}.{ext}"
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
