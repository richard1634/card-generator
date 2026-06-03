import sys
import time
from pathlib import Path
from google import genai

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "akali_newjeans_concept_01"

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    print("Starting generation of 7 K/DA Akali TCG Concepts...", flush=True)
    
    prompt = """MASTERPIECE, ultra-high resolution 8k digital art for a premium physical TCG trading card. 

CHARACTER: K/DA Akali from League of Legends. 
STYLE/OUTFIT: She is wearing an incredibly stylish, modern K-pop streetwear outfit heavily inspired by the "NewJeans" aesthetic. Think trendy, hypebeast streetwear: perhaps an oversized stylish jacket, a trendy crop top, baggy cargo pants, chunky premium sneakers, and cool accessories like a distressed baseball cap or her signature neon face mask. The fashion is highly detailed and incredibly cool.
WEAPONS: She is holding her signature dual daggers (a kama and a kunai). The daggers should look highly reflective, sharp, and premium—catching the neon stage lights. DO NOT include flying or floating swords. 
BACKGROUND/SETTING: A dynamic, glossy, neon-lit K-pop stadium stage or urban cyberpunk concert environment. Vibrant neon stage lights (purples, pinks, cyans) illuminating her from behind (rim lighting).
VIBE: Extreme premium gloss, highly dynamic pose, meant to look like an ultra-rare chase card in a physical TCG. Stunning color grading, deep contrast, and razor-sharp details.
"""
    
    total_images = 7
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"akali_concept_{idx:02d}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Akali Concept {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[prompt],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_akali_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        # We will resize to standard card ratio 5:7
                        from PIL import Image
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
                        
                        # Resize to high-res standard card
                        im = im.resize((1500, 2100), Image.Resampling.LANCZOS)
                        im.save(final_path, quality=98)
                        
                        print(f"Successfully generated Akali concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < total_images:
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
