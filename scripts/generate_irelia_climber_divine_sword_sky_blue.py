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

def edit_image_sky_blue(prompt: str, filename: str) -> bool:
    """Performs image-to-image editing to remove glass shards, set background to sky blue, and match robes to splash."""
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
    
    print(f"Sending sky-blue background and clothes-alignment edit prompt to {MODEL_NAME}...")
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
    print("Starting Programmatic Image-to-Image Edit of Irelia Climber Iter 32 with Sky-Blue Background and Strict Splash-Clothes Matching...", flush=True)
    
    # The prompt explicitly instructs the model to:
    # 1. Remove all floating glass shards.
    # 2. Change the solid deep-blue background to solid/clean sky blue.
    # 3. Match her robes and collar strictly to 'Skin_Loading_Screen_Divine_Sword_Irelia.webp' (including lavender/white colors, golden collar ring/trim, and pauldrons).
    # 4. Retain her face, expression, and the stippled Climber style identical to the first image.
    
    prompt_v1 = (
        "We are providing two reference images for image-to-image editing:\n"
        "1. The first image ('irelia_climber_iter32_01.jpg') is the composition, face, pose, and stippled style template. "
        "You MUST preserve her exact face, serene expression, stippled fineliner linework, stippling density, "
        "and her raised hand holding the large upside-down dandelion stem near her jaw from this image.\n"
        "2. The second image ('Skin_Loading_Screen_Divine_Sword_Irelia.webp') is the clothing and character blueprint.\n\n"
        "REQUIRED CHANGES:\n"
        "1. REMOVE GLASS SHARDS: Completely remove all floating, shattered reflective glass shards from the composition. There should be no glass pieces.\n"
        "2. SKY BLUE BACKGROUND: Replace the solid deep-blue background with a clean, solid, luminous light sky-blue background.\n"
        "3. STRICT CLOTHES MATCHING: Surgically replace her clothing in the stippled image to match the official 'Divine Sword Irelia' outfit from the splash art reference image exactly:\n"
        "   - ROBES: Flowing silk robes in a delicate palette of pure white and light lavender/pastel pink, layered exactly as shown in 'Skin_Loading_Screen_Divine_Sword_Irelia.webp'.\n"
        "   - GOLD COLLAR & pauldrons: Add the highly detailed, metallic golden collar piece/neck trim around her high-collar neckline and the thin golden wing-shaped guards on her shoulders, mirroring the exact designs from the splash art reference.\n"
        "   - HEADPIECE: Place the leaf-like golden wuxia forehead crest and side gold hairpins nestled in her hairline, matching the splash art.\n\n"
        "CRITICAL: Keep the stippled pen-and-ink Climber art style and her facial composition from the first image completely pure. Translate the clothing and headpiece elements into the stippled linework medium."
    )
    
    prompt_v2 = (
        "Perform a high-fidelity image-to-image edit combining the stippled composition of the first image "
        "('irelia_climber_iter32_01.jpg') with the precise outfit blueprint of the second image "
        "('Skin_Loading_Screen_Divine_Sword_Irelia.webp').\n\n"
        "EDIT INSTRUCTIONS:\n"
        "- Completely remove all floating glass shards from the frame.\n"
        "- Replace the deep-blue background with a solid light sky blue backdrop.\n"
        "- Match her clothes strictly to the 'Divine Sword Irelia' splash art: white and lavender flowing silk robes, "
        "with her signature golden metal collar trim framing her neck, golden wing-like pauldrons, and the exact golden floral wuxia forehead crest nestled in her hairline.\n"
        "- Keep her face, expression, stippled fineliner cover art style, and foreground hand/wildflower pose identical to the first image."
    )
    
    print("\n--- Generating Divine Sword Sky-Blue Crossover Variant A (Strict Alignment) ---", flush=True)
    successA = edit_image_sky_blue(prompt=prompt_v1, filename="irelia_climber_divine_sword_sky_v1")
    
    print("\n--- Generating Divine Sword Sky-Blue Crossover Variant B (Alt Blended Prompt) ---", flush=True)
    successB = edit_image_sky_blue(prompt=prompt_v2, filename="irelia_climber_divine_sword_sky_v2")
    
    sys.exit(0 if (successA or successB) else 1)

if __name__ == "__main__":
    main()
