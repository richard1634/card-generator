import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_outputs"

# References
STYLE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779644639659.jpg")
CHAR_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779644645668.jpg")

PROMPT = """You are a master character artist and illustrator.
Input Image 1: The target character (Irelia, woman with purple hair, horns, and flying blades).
Input Image 2: A style and environment reference (a photorealistic casual selfie of a woman with purple hair in a dance studio).

CRITICAL INSTRUCTIONS:
- Take the character from Input Image 1 (Irelia) and completely reimagine her as if she exists inside the universe of Input Image 2.
- She should look like a real human being taking a casual selfie in a bright, modern dance studio.
- Maintain her core visual identity: purple hair (but styled more casually/modern), her facial features, and her general vibe.
- Give her modern, casual clothing (like a crop top or athleisure wear) instead of her fantasy armor.
- The lighting, texture, camera angle, and background should perfectly match the photorealistic, slightly softened smartphone-camera aesthetic of Input Image 2.
- It should look like a highly realistic cosplay or a modern alternate universe version of Irelia."""

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    char_img = Image.open(CHAR_REF).convert("RGB")
    style_img = Image.open(STYLE_REF).convert("RGB")
    
    print("Starting generation of 5 Irelia Modern Concepts...", flush=True)
    
    for idx in range(1, 6):
        final_path = OUT_DIR / f"irelia_modern_concept_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"{PROMPT}\n\nAttempt {idx}: Ensure it looks like a realistic human selfie matching the style reference, but unmistakably features Irelia."
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Irelia Concept {idx}/5...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, char_img, style_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_irelia_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        # Convert to standard JPEG for consistency
                        im = Image.open(raw_path).convert("RGB")
                        im.save(final_path, quality=95)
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
