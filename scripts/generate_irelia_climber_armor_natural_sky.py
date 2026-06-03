import sys
import os
from pathlib import Path
from PIL import Image
from google import genai

WORKSPACE_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = WORKSPACE_DIR / "api_key.txt"
OUTPUT_DIR = WORKSPACE_DIR / "generated_outputs"
MODEL_NAME = "gemini-3-pro-image-preview"

# Path to the visual reference image chosen by the user
REFERENCE_IMAGE_PATH = OUTPUT_DIR / "irelia_climber_edit_v2_01.jpg"

def generate_natural_sky(prompt: str, filename: str) -> bool:
    """Performs an image-to-image edit to remove glass shards and add a natural sky background."""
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
    
    # Initialize the GenAI Client
    client = genai.Client(api_key=api_key)
    
    print(f"Sending image-to-image edit prompt to {MODEL_NAME} (AI nano banana pro)...")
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
    print("Starting Programmatic Sleek Armor Natural Sky Transition...", flush=True)
    
    # The prompt explicitly instructs the model to preserve 100% of the character and her sleek armor,
    # including the crimson tunic/red robes and silver chestplate elements, while only removing the glass
    # shards and replacing the background with a natural, hand-drawn sky background.
    
    prompt = (
        "Perform a highly conservative image-to-image edit on the provided reference image 'irelia_climber_edit_v2_01.jpg'. "
        "You MUST preserve 100% of the character silhouette, her serene face, calm expression, hair, hand, and dandelion flower perfectly. "
        "You MUST keep the exact clothing and armor design and colors: her curving silver metal chestplate with the cyan gem, "
        "the upward-curving silver crescent pauldrons on her shoulders, and her beautiful crimson tunic (deep red/maroon robes) "
        "underneath the silver metal chestplate. Do NOT change her armor design or colors to grey/silver. Her clothing MUST remain crimson and silver. "
        "Keep the exact hand-drawn pen-and-ink stippled linework and dense dot graininess completely identical. "
        "PERFORM ONLY THESE TWO EDITS:\n"
        "1. REMOVE GLASS: Completely remove all floating, shattered, reflective glass shards from the entire image. "
        "2. NATURAL SKY BACKGROUND: Replace the solid deep-blue background with a gorgeous, natural sky background "
        "featuring soft, luminous clouds, drawn in the same hand-drawn stippled and cross-hatched manga art style "
        "to maintain style consistency with the character."
    )
    
    success = generate_natural_sky(prompt=prompt, filename="irelia_climber_armor_sky_natural")
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
