import sys
import os
from pathlib import Path
from PIL import Image
from google import genai

WORKSPACE_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = WORKSPACE_DIR / "api_key.txt"
OUTPUT_DIR = WORKSPACE_DIR / "generated_outputs"
MODEL_NAME = "gemini-3-pro-image-preview"

# Path to the user-selected source reference image
REFERENCE_IMAGE_PATH = OUTPUT_DIR / "irelia_climber_divine_sword_v2_01.jpg"

def edit_image_batch(prompt: str, filename_base: str, num_variations: int = 4) -> bool:
    """Performs batch image-to-image edits using the specified source reference."""
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at: {API_KEY_PATH}", file=sys.stderr)
        return False
        
    if not REFERENCE_IMAGE_PATH.exists():
        print(f"ERROR: Source reference image not found at: {REFERENCE_IMAGE_PATH}", file=sys.stderr)
        return False
        
    # Read API Key
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    
    # Load Reference Image
    print(f"Loading source reference image from: {REFERENCE_IMAGE_PATH.resolve()}", flush=True)
    ref_image = Image.open(REFERENCE_IMAGE_PATH)
    
    # Initialize Client
    client = genai.Client(api_key=api_key)
    
    print(f"Starting batch of {num_variations} surgical edits on {MODEL_NAME}...")
    
    success_count = 0
    for i in range(num_variations):
        variation_filename = f"{filename_base}_var{i+1}"
        print(f"\n--- Generating Variation {i+1} of {num_variations} ---", flush=True)
        print(f"Prompt: {prompt}", flush=True)
        
        try:
            # We run the edit with slight variations in random seeds or identical prompts to yield beautiful choices
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[ref_image, prompt],
            )
            
            saved = False
            for idx, part in enumerate(response.parts):
                if part.inline_data:
                    save_path = OUTPUT_DIR / f"{variation_filename}_01.jpg"
                    save_path.write_bytes(part.inline_data.data)
                    print(f"Success! Variation {i+1} saved to: {save_path.resolve()}", flush=True)
                    saved = True
                    success_count += 1
                    break
                    
            if not saved:
                print(f"WARNING: Variation {i+1} completed but no image bytes were found.", file=sys.stderr, flush=True)
                
        except Exception as e:
            print(f"ERROR during Variation {i+1}: {e}", file=sys.stderr, flush=True)
            
    return success_count > 0

def main():
    print("Starting Programmatic Batch of Surgical Path A Edits using Irelia Climber Divine Sword V2 as Source...", flush=True)
    
    # Prompt is highly detailed and specific to Path A surgical layering, removing shards, and setting solid sky blue,
    # utilizing the pre-existing gold forehead ornament from v2_01.jpg
    
    prompt = (
        "Perform a surgical high-fidelity image-to-image edit on the provided stippled pen-and-ink reference image 'irelia_climber_divine_sword_v2_01.jpg'. "
        "You MUST keep her exact face, serene expression, technical stippled linework style, and her raised hand holding the large upside-down dandelion stem 100% identical. "
        "Preserve the gorgeous golden floral forehead ornament nestled at her hairline from the reference image perfectly.\n"
        "REQUIRED CHANGES:\n"
        "1. REMOVE GLASS SHARDS: Completely remove all floating, shattered reflective glass shards from the frame. The background must be clean and free of shards.\n"
        "2. SKY BLUE BACKGROUND: Replace the dark deep-blue background with a clean, solid, luminous light sky-blue background color.\n"
        "3. FOREGROUND LAYERING: Her raised right hand, wrist, and the giant dandelion stem are **strict foreground layers**. Do not draw any clothes, collars, or shoulders over them.\n"
        "4. DETACHED SLEEVES & GOLD COLLAR: The solid metallic golden collar piece framing her neck, her bare shoulders, and the gold wing-shaped pauldrons (shoulder guards) "
        "must be drawn **strictly behind** her raised arm, wrist, and dandelion stem in the background.\n"
        "5. The robes are flowing white and soft lavender/pink silk drapes, with a separate detached sleeve wrapping around her lower arm, leaving her upper arm/shoulder bare.\n"
        "Maintain the Climber stippled pen-and-ink cover art style with 100% fidelity."
    )
    
    success = edit_image_batch(prompt=prompt, filename_base="irelia_climber_divine_sword_ultimate", num_variations=4)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
