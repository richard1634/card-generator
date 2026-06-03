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

def edit_image_sleeveless(prompt: str, filename: str) -> bool:
    """Performs image-to-image editing to surgically alter the sleeve silhouette to sleeveless."""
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
    
    print(f"Sending sleeveless surgical image edit prompt to {MODEL_NAME}...")
    print(f"Prompt: {prompt}\n", flush=True)
    
    try:
        # Call the Google GenAI model passing ONLY the single reference image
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
    print("Starting Programmatic Sleeveless/Detached Sleeve Edit of Irelia Climber Iter 32...", flush=True)
    
    # The prompt explicitly addresses the sleeve and shoulder silhouette difference.
    # It instructs the model to redraw her shoulders/upper arm as bare skin, change the long sleeve
    # on her raised arm into a detached flowing sleeve, add the gold choker neck ring, and remove all shards.
    
    prompt_v1 = (
        "Perform a surgical high-fidelity image-to-image edit on the stippled pen-and-ink reference image 'irelia_climber_iter32_01.jpg'. "
        "You MUST keep her exact face, serene expression, stippled fineliner linework style, solid light sky-blue background, "
        "and her raised hand holding the large upside-down dandelion stem 100% identical. "
        "Surgically update her clothing silhouette to match the official 'Divine Sword Irelia' skin:\n"
        "1. REMOVE GLASS SHARDS: Ensure there are no floating glass shards in the composition.\n"
        "2. SKY BLUE BACKGROUND: The background must be a solid, clean, luminous light sky-blue.\n"
        "3. SLEEVELESS SILHOUETTE & BARE SHOULDERS: Break the long-sleeve silhouette of the reference image. "
        "Redraw her shoulders and upper arms as bare skin. Her shoulders must be completely bare, framed only by the golden wing-shaped pauldrons (shoulder guards).\n"
        "4. DETACHED FLOWING SLEEVES: Change the fabric on her raised arm so that it is a separate, detached flowing sleeve. "
        "The sleeve should start below her shoulder (leaving the upper arm and shoulder exposed) and wrap loosely around her lower arm, "
        "flowing down in soft, lightweight lavender and white silk ribbons.\n"
        "5. GOLD COLLAR & BODICE: Replace her high collar with Irelia's sleeveless form-fitting white bodice, anchored by a solid metallic golden neck ring (choker) framing her neck.\n"
        "6. HAIRLINE CREST: Keep the delicate gold floral wuxia crest at her hairline.\n"
        "Maintain the hand-drawn stippled linework and pen shading for the entire image."
    )
    
    prompt_v2 = (
        "Perform a surgical image-to-image edit of the stippled image 'irelia_climber_iter32_01.jpg' to strictly align her outfit silhouette with the official 'Divine Sword Irelia' skin:\n"
        "- Completely remove all glass shards against a solid light sky blue background.\n"
        "- Redraw her clothing silhouette to be sleeveless with bare shoulders: the high collar is replaced with a sleeveless white bodice and a solid gold collar neck ring (choker).\n"
        "- Redraw her shoulders and upper arms as bare skin, framed only by golden wing pauldrons.\n"
        "- Transform the sleeve on her raised arm into a detached flowing sleeve that wraps around her lower arm/wrist, leaving her upper arm exposed.\n"
        "- Preserve her stippled face, direct serenity, dandelion wildflower, and pen-and-ink cover art style with 100% fidelity."
    )
    
    print("\n--- Generating Sleeveless Divine Sword Sky Pure Masterpiece Variant A ---", flush=True)
    successA = edit_image_sleeveless(prompt=prompt_v1, filename="irelia_climber_divine_sword_sky_sleeveless_v1")
    
    print("\n--- Generating Sleeveless Divine Sword Sky Pure Masterpiece Variant B ---", flush=True)
    successB = edit_image_sleeveless(prompt=prompt_v2, filename="irelia_climber_divine_sword_sky_sleeveless_v2")
    
    sys.exit(0 if (successA or successB) else 1)

if __name__ == "__main__":
    main()
