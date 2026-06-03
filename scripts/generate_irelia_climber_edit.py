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

def edit_image(prompt: str, filename: str) -> bool:
    """Performs image-to-image editing using the reference image and prompt."""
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
    
    # Initialize the official GenAI Client using the user's API key
    client = genai.Client(api_key=api_key)
    
    print(f"Sending image-to-image edit prompt to {MODEL_NAME}...")
    print(f"Prompt: {prompt}\n", flush=True)
    
    try:
        # Call the Google GenAI model passing BOTH the reference image and the text edit prompt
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
    print("Starting Programmatic Image-to-Image Edit of Irelia Climber Iter 32...", flush=True)
    
    # We are performing direct image-to-image editing on the locked-in baseline 'irelia_climber_iter32_01.jpg'.
    # The prompt explicitly instructs the model to preserve her exact face, expression, stippled linework, 
    # and foreground large-flower perspective, while only editing her head and clothing to add her tiara and battle armor.
    
    edit_prompt = (
        "Perform a high-fidelity image-to-image edit on the provided reference image 'irelia_climber_iter32_01.jpg'. "
        "You MUST preserve the exact face, expression, stippled fineliner linework style, solid deep-blue cover background, "
        "floating shattered reflective glass shards, and the exact hand and large dandelion flower foreground perspective "
        "from the reference image. The ONLY changes you should make are to edit her head and clothing: "
        "1. Add her signature silver metal tiara headcrest nestled in her dark flowing locks: it features a central "
        "downward-pointing V-crest framing her forehead and sweeping, aerodynamic silver metal wing points framing the sides "
        "of her head above her ears, as shown on Irelia's official character design. "
        "2. Change her high-collar silk robes to her classic, form-fitting Ionian battle armor designed by Jason Chan: "
        "a sleek curving organic silver metal chestplate with a glowing cyan diamond-shaped gem in her collarbone area, "
        "and sweeping, thin crescent-shaped silver horn pauldrons (shoulder guards) curving upwards from her shoulders, leaving "
        "the tops of her shoulders exposed. Underneath, she wears her sleek sleeveless crimson tunic bordered with thin silver metal trim. "
        "Ensure the stippled Climber art style remains completely pure and identical to the reference image."
    )
    
    # Run the generator to produce 3 high-quality edited variations
    print("\n--- Editing Variant A ---", flush=True)
    successA = edit_image(prompt=edit_prompt, filename="irelia_climber_edit_v1")
    
    # We run slightly varied prompts to give the model slight visual space for perfect alignment
    edit_prompt_alt = (
        "Surgically edit the provided image 'irelia_climber_iter32_01.jpg' using image-to-image generation. "
        "Maintain the exact stippled technical outlines, dark hair locks, solid deep-blue background, floating glass shards, "
        "and the exact close-up face position and foreground dandelion flower perspective from the original image. "
        "Add her iconic silver forehead tiara crest with sweeping wing points above her ears. "
        "Change her silk robes to her sleek, form-fitting crimson and silver Ionian battle armor (sleek curving silver chestplate "
        "with collarbone cyan crystal gem, sleeveless crimson tunic, and upward-curving crescent silver pauldrons). "
        "Keep the Climber art style completely identical."
    )
    
    print("\n--- Editing Variant B (Alt Prompt) ---", flush=True)
    successB = edit_image(prompt=edit_prompt_alt, filename="irelia_climber_edit_v2")
    
    sys.exit(0 if (successA or successB) else 1)

if __name__ == "__main__":
    main()
