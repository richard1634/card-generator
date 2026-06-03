import sys
import os
from pathlib import Path
from PIL import Image
from google import genai

WORKSPACE_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = WORKSPACE_DIR / "api_key.txt"
OUTPUT_DIR = WORKSPACE_DIR / "generated_outputs"
MODEL_NAME = "gemini-3-pro-image-preview"

# Path to the locked-in champion baseline reference image
REFERENCE_IMAGE_PATH = OUTPUT_DIR / "irelia_climber_iter32_01.jpg"

def edit_image_path_a(prompt: str, filename: str) -> bool:
    """Performs Path A surgical image-to-image editing treating hand/flower as foreground layers."""
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at: {API_KEY_PATH}", file=sys.stderr)
        return False
        
    if not REFERENCE_IMAGE_PATH.exists():
        print(f"ERROR: Locked-in reference image not found at: {REFERENCE_IMAGE_PATH}", file=sys.stderr)
        return False
        
    # Read API Key
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    
    # Load Reference Image
    print(f"Loading reference image from: {REFERENCE_IMAGE_PATH.resolve()}", flush=True)
    ref_image = Image.open(REFERENCE_IMAGE_PATH)
    
    # Initialize Client
    client = genai.Client(api_key=api_key)
    
    print(f"Sending Path A surgical edit prompt to {MODEL_NAME}...")
    print(f"Prompt: {prompt}\n", flush=True)
    
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[ref_image, prompt],
        )
        
        saved = False
        for idx, part in enumerate(response.parts):
            if part.inline_data:
                save_path = OUTPUT_DIR / f"{filename}_{idx+1:02d}.jpg"
                save_path.write_bytes(part.inline_data.data)
                print(f"Success! Edited image saved to: {save_path.resolve()}", flush=True)
                saved = True
                break
                
        if not saved:
            print("WARNING: Response completed but no image bytes were found.", file=sys.stderr, flush=True)
            return False
            
    except Exception as e:
        print(f"ERROR during image editing: {e}", file=sys.stderr, flush=True)
        return False
        
    return True

def main():
    print("Starting Programmatic Path A (Surgical Foreground Layering) Edit...", flush=True)
    
    # The prompt explicitly instructs the model that the raised hand, wrist, and dandelion flower 
    # are strict foreground layers, and that the gold neck choker, bare shoulder, and gold wing pauldron
    # must be drawn behind them in the stippled style.
    
    prompt_v1 = (
        "Perform a surgical high-fidelity image-to-image edit on the stippled pen-and-ink reference image 'irelia_climber_iter32_01.jpg'. "
        "You MUST keep her exact face, serene expression, technical stippled linework style, solid light sky-blue background, "
        "and her raised hand holding the large upside-down dandelion stem 100% identical. "
        "CRITICAL FOREGROUND LAYERING INSTRUCTIONS:\n"
        "1. Her raised right hand, wrist, and the large dandelion flower with its stem are **strict foreground layers**. "
        "Do NOT paint any clothes, collars, or shoulder guards over them. Keep them perfectly clean.\n"
        "2. The **golden choker collar ring** around her neck must be drawn **strictly behind** her raised wrist and dandelion stem, wrapping cleanly around the neck in the background.\n"
        "3. Her right shoulder must be redrawn as **bare skin** (sleeveless bodice silhouette), but it sits **strictly behind** her raised upper arm and hand. "
        "Place the golden wing-shaped pauldron (shoulder guard) on her shoulder, positioned cleanly in the background behind her raised arm.\n"
        "4. Her clothes must be her sleeveless form-fitting white-and-purple Divine Sword bodice with its gold lining, "
        "nestled behind the dandelion flower. The fabric on her raised arm is a detached lavender silk sleeve starting below the bare shoulder.\n"
        "5. Completely remove all floating glass shards. Background must be solid, luminous light sky-blue.\n"
        "Maintain the Climber stippled fineliner art style with 100% fidelity."
    )
    
    print("\n--- Generating Path A Divine Sword Masterpiece Variant A ---", flush=True)
    success = edit_image_path_a(prompt=prompt_v1, filename="irelia_climber_divine_sword_path_a")
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
