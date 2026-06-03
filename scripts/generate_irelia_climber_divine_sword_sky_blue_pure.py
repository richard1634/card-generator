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

def edit_image_pure(prompt: str, filename: str) -> bool:
    """Performs surgical image-to-image editing using only the base stippled reference image."""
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
    
    print(f"Sending surgical image-to-image edit prompt to {MODEL_NAME}...")
    print(f"Prompt: {prompt}\n", flush=True)
    
    try:
        # Call the Google GenAI model passing ONLY the single stippled reference image and the text edit prompt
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
    print("Starting Programmatic Surgical Image-to-Image Edit of Irelia Climber Iter 32...", flush=True)
    
    # By passing ONLY 'irelia_climber_iter32_01.jpg' as the visual seed, we enforce 100% style and face preservation.
    # The text prompt tells the model to remove shards, set a solid sky-blue background, and change robes strictly 
    # to the Divine Sword wuxia design.
    
    prompt_v1 = (
        "Perform a surgical high-fidelity image-to-image edit on the provided stippled pen-and-ink reference image 'irelia_climber_iter32_01.jpg'. "
        "You MUST keep her exact face, serene expression, technical stippled outlines, cross-hatch stippling shadows on her face and hair, "
        "and her raised hand holding the large upside-down dandelion wildflower in the extreme foreground 100% identical. Do NOT change her face or linework. "
        "Surgically make the following exact edits to the background and her clothing:\n"
        "1. REMOVE GLASS SHARDS: Completely remove all floating shattered glass shards from the frame. The scene should be clean with zero glass pieces.\n"
        "2. SKY BLUE BACKGROUND: Replace the dark deep-blue background with a clean, solid, luminous light sky-blue background color.\n"
        "3. DIVINE SWORD OUTFIT: Change her robes to match the official 'Divine Sword Irelia' skin:\n"
        "   - Flowing Chinese xianxia silk robes in a delicate palette of pure white and soft pastel lavender/violet silk.\n"
        "   - Add her signature metallic golden choker/collar piece framing her neck, and the thin golden wing-shaped guards (pauldrons) on her shoulders.\n"
        "   - Nestled beautifully in her hairline, add the gold floral forehead wuxia ornament (crest) and gold hairpin on the side.\n"
        "Maintain the pure stippled Climber pen-and-ink cover art style for the entire image."
    )
    
    prompt_v2 = (
        "Perform a surgical image-to-image modification using ONLY the stippled reference image 'irelia_climber_iter32_01.jpg' as your visual seed. "
        "Maintain her stippled face, direct serene gaze, and stippling linework density perfectly. "
        "Make only these three changes:\n"
        "1. Remove all floating glass shards completely.\n"
        "2. Replace the solid deep-blue background with a solid light sky blue backdrop.\n"
        "3. Change her clothing to her majestic 'Divine Sword Irelia' xianxia robes: white and lavender flowing silk robes with her distinctive golden neck collar trim framing her neck, thin golden feather-shaped shoulder pauldrons, and a gold hairline forehead ornament.\n"
        "Keep the Climber pen-and-ink cover art style absolutely pure."
    )
    
    print("\n--- Generating Shard-Free Sky-Blue Divine Sword Masterpiece Variant A (Surgical Seed Edit) ---", flush=True)
    successA = edit_image_pure(prompt=prompt_v1, filename="irelia_climber_divine_sword_sky_pure_v1")
    
    print("\n--- Generating Shard-Free Sky-Blue Divine Sword Masterpiece Variant B (Alt Surgical Seed Edit) ---", flush=True)
    successB = edit_image_pure(prompt=prompt_v2, filename="irelia_climber_divine_sword_sky_pure_v2")
    
    sys.exit(0 if (successA or successB) else 1)

if __name__ == "__main__":
    main()
