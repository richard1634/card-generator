import sys
import os
from pathlib import Path
from PIL import Image
from google import genai

WORKSPACE_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = WORKSPACE_DIR / "api_key.txt"
OUTPUT_DIR = WORKSPACE_DIR / "generated_outputs"
MODEL_NAME = "gemini-3-pro-image-preview"

# Paths to references
COMPOSITION_REFERENCE_PATH = OUTPUT_DIR / "irelia_climber_iter32_01.jpg"
APPEARANCE_REFERENCE_PATH = Path(r"C:\Users\leric\Downloads\Skin_Loading_Screen_Divine_Sword_Irelia.webp")

def edit_image_with_ref(prompt: str, filename: str) -> bool:
    """Performs image-to-image editing using composition and appearance references."""
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at: {API_KEY_PATH}", file=sys.stderr)
        return False
        
    if not COMPOSITION_REFERENCE_PATH.exists():
        print(f"ERROR: Composition reference image not found at: {COMPOSITION_REFERENCE_PATH}", file=sys.stderr)
        return False
        
    if not APPEARANCE_REFERENCE_PATH.exists():
        print(f"ERROR: Appearance reference image not found at: {APPEARANCE_REFERENCE_PATH}", file=sys.stderr)
        return False
        
    # Read API Key
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    
    # Load both reference images
    print(f"Loading composition/style reference from: {COMPOSITION_REFERENCE_PATH.resolve()}", flush=True)
    comp_image = Image.open(COMPOSITION_REFERENCE_PATH)
    
    print(f"Loading appearance reference from: {APPEARANCE_REFERENCE_PATH.resolve()}", flush=True)
    app_image = Image.open(APPEARANCE_REFERENCE_PATH)
    
    # Initialize the official GenAI Client using the user's API key
    client = genai.Client(api_key=api_key)
    
    print(f"Sending image-to-image edit prompt to {MODEL_NAME} with dual references...")
    print(f"Prompt: {prompt}\n", flush=True)
    
    try:
        # Pass BOTH the style-composition image and the splash art image as contents
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[comp_image, app_image, prompt],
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
    print("Starting Programmatic Image-to-Image Edit of Irelia Climber Iter 32 using Official Divine Sword Reference...", flush=True)
    
    # We explicitly guide the model to use the first image as the strict standard for the face, stippled linework, 
    # and overall composition, and the second image strictly as the blueprint for her outfit colors and design.
    prompt_v1 = (
        "We are providing two reference images:\n"
        "1. The first image ('irelia_climber_iter32_01.jpg') is your composition, face, pose, and style template. "
        "You MUST preserve the exact close-up face, the calm/serene expression, the technical stippled linework, "
        "chiaroscuro stippling shading style, solid deep-blue background, floating shattered glass shards, "
        "and the foreground hand holding the large upside-down dandelion stem near her jaw from this image.\n"
        "2. The second image ('Skin_Loading_Screen_Divine_Sword_Irelia.webp') is your appearance, clothing, and headgear blueprint. "
        "You MUST surgically change her robes and headpiece in the stippled image to match the official 'Divine Sword Irelia' outfit shown in this splash art: "
        "- Outfit: Translate the elegant high-collar silk robes, featuring the exact colors (soft lavender, pale violet, white, and subtle pink silk), "
        "the detailed golden neck collar trim/choker, and the elegant, thin golden wing-shaped pauldrons (shoulder guards) on her shoulders.\n"
        "- Headgear: Replace her forehead hair area with the exact golden floral wuxia forehead crest (with its detailed leaf-like or wing-like patterns) "
        "nestled perfectly in her hairline, along with the golden hairpin visible on the side.\n"
        "Crucially: Maintain the pure, hand-drawn stippled linework and composition of the first image. Do NOT adopt the semi-realistic paint style of the second image; "
        "only translate the outfit designs and color schemes into the stippled pen-and-ink Climber art style."
    )
    
    prompt_v2 = (
        "Perform a high-fidelity image-to-image edit where you combine the style and composition of the first image "
        "('irelia_climber_iter32_01.jpg') with the exact character outfit designs of the second image "
        "('Skin_Loading_Screen_Divine_Sword_Irelia.webp').\n"
        "Keep the close-up face, stippled fineliner cover art style, solid blue backdrop, hand, and foreground wildflower perspective "
        "completely unchanged from the first image. "
        "Surgically update her robes and headpiece to match the official 'Divine Sword Irelia' splash art: "
        "- Change her clothing to her flowing lavender, white, and pale pink silk robes, matching the wing-shaped golden shoulder pauldrons "
        "and the golden choker trim framing her neck.\n"
        "- Place the exact gold forehead ornament (floral crest) from the splash art onto her hairline.\n"
        "Translate these outfits into the stippled cover art medium, keeping the linework completely clean."
    )
    
    print("\n--- Generating Divine Sword Crossover Variant A (Strict Alignment) ---", flush=True)
    successA = edit_image_with_ref(prompt=prompt_v1, filename="irelia_climber_divine_sword_splash_v1")
    
    print("\n--- Generating Divine Sword Crossover Variant B (Alt Blended Prompt) ---", flush=True)
    successB = edit_image_with_ref(prompt=prompt_v2, filename="irelia_climber_divine_sword_splash_v2")
    
    sys.exit(0 if (successA or successB) else 1)

if __name__ == "__main__":
    main()
