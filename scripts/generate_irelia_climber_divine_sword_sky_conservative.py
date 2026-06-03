import sys
import os
from pathlib import Path
from PIL import Image
from google import genai

WORKSPACE_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = WORKSPACE_DIR / "api_key.txt"
OUTPUT_DIR = WORKSPACE_DIR / "generated_outputs"
MODEL_NAME = "gemini-3-pro-image-preview"

# Path to the source reference image (your favorite Divine Sword base)
REFERENCE_IMAGE_PATH = OUTPUT_DIR / "irelia_climber_divine_sword_v2_01.jpg"

def edit_image_conservative(prompt: str, filename: str) -> bool:
    """Performs a highly conservative image-to-image edit to preserve 100% of the stippling graininess."""
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at: {API_KEY_PATH}", file=sys.stderr)
        return False
        
    if not REFERENCE_IMAGE_PATH.exists():
        print(f"ERROR: Reference image not found at: {REFERENCE_IMAGE_PATH}", file=sys.stderr)
        return False
        
    # Read API Key
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    
    # Load Reference Image
    print(f"Loading reference image from: {REFERENCE_IMAGE_PATH.resolve()}", flush=True)
    ref_image = Image.open(REFERENCE_IMAGE_PATH)
    
    # Initialize Client
    client = genai.Client(api_key=api_key)
    
    print(f"Sending conservative image-to-image edit prompt to {MODEL_NAME}...")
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
    print("Starting Programmatic Conservative Sky-Blue Transition...", flush=True)
    
    # Highly conservative prompt: We preserve the exact stippled lines, face, hand, flower, hair, 
    # head ornaments, and long-sleeved silk robes silhouette from v2_01.jpg. 
    # We only change the background color to sky blue, remove shards, and color her robes white/lavender.
    
    prompt = (
        "Perform a highly conservative, minimal image-to-image edit on the provided stippled pen-and-ink reference image 'irelia_climber_divine_sword_v2_01.jpg'. "
        "You MUST preserve 100% of the exact face, serene expression, stippled hair locks, raised right hand, "
        "and giant dandelion flower from the reference image perfectly. "
        "Keep the exact stippled outlines, cross-hatching shading, and dense stippling pen dots completely identical. "
        "Do NOT change her face, hair, or hand in any way. Keep the exact long-sleeved silk robes silhouette completely identical.\n"
        "MAKE ONLY THESE THREE MINIMAL CHANGES:\n"
        "1. REMOVE GLASS SHARDS: Completely remove all floating, shattered reflective glass shards from the frame. "
        "2. SKY BLUE BACKGROUND: Replace the dark deep-blue background with a solid, clean, light sky-blue background color.\n"
        "3. ROBE COLOR: Color her long-sleeved silk robes in a soft, delicate palette of pure white and light lavender silk, "
        "keeping the exact fabric lines and folds of the reference image unchanged.\n"
        "Maintain the exact hand-drawn stippled pen-and-ink Climber art style and high-density graininess for the entire image."
    )
    
    success = edit_image_conservative(prompt=prompt, filename="irelia_climber_divine_sword_sky_pure_conservative")
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
