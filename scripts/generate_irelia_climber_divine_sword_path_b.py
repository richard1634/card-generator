import sys
import os
from pathlib import Path
from PIL import Image
from google import genai

WORKSPACE_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = WORKSPACE_DIR / "api_key.txt"
OUTPUT_DIR = WORKSPACE_DIR / "generated_outputs"
MODEL_NAME = "gemini-3-pro-image-preview"

def generate_image_path_b(prompt: str, filename: str) -> bool:
    """Performs Path B Text-to-Image generation from scratch in the Climber stippling style."""
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at: {API_KEY_PATH}", file=sys.stderr)
        return False
        
    # Read API Key
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    
    # Initialize Client
    client = genai.Client(api_key=api_key)
    
    print(f"Sending Path B Text-to-Image prompt to {MODEL_NAME}...")
    print(f"Prompt: {prompt}\n", flush=True)
    
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        
        saved = False
        for idx, part in enumerate(response.parts):
            if part.inline_data:
                save_path = OUTPUT_DIR / f"{filename}_{idx+1:02d}.jpg"
                save_path.write_bytes(part.inline_data.data)
                print(f"Success! Generated image saved to: {save_path.resolve()}", flush=True)
                saved = True
                break
                
        if not saved:
            print("WARNING: Response completed but no image bytes were found.", file=sys.stderr, flush=True)
            return False
            
    except Exception as e:
        print(f"ERROR during image generation: {e}", file=sys.stderr, flush=True)
        return False
        
    return True

def main():
    print("Starting Programmatic Path B (New Unblocked Composition) Generation...", flush=True)
    
    # We construct an ultra-detailed text-to-image prompt mapping her official outfit, unblocked pose, 
    # white-silver hair, and swords strictly to Shin-ichi Sakamoto's The Climber cover art stippled style.
    
    prompt_v1 = (
        "A supreme, masterfully crafted digital-hybrid manga cover illustration of 'Divine Sword Irelia' in her official character design, "
        "rendered strictly in Shin-ichi Sakamoto's 'The Climber' (Kokou no Hito) technical manga cover art style. "
        "A direct close-up facial and bust shot looking straight at the camera. "
        "UNBLOCKED WUXIA POSE: Her shoulders are bare and her hands are down/open, displaying her full sleeveless bodice and shoulder ornaments cleanly with zero obstruction.\n"
        "CHARACTER ATTRIBUTES:\n"
        "- Face: Hyper-detailed, serene, and calm expressive eyes filled with intense human focus and elegance, consistent with the stippled Climber style.\n"
        "- Hair: Breathtaking, long flowing white-silver/pastel hair locks blowing gently in the wind, decorated with her golden wuxia hairline floral crest and hairpins.\n"
        "- Outfit: Form-fitting, sleeveless white-and-purple silk qipao bodice with detailed golden borders, a solid metallic golden neck collar choker framing her neck, "
        "and sweeping, elegant golden wing-shaped pauldrons (shoulder guards) on her bare shoulders. Detached translucent light-purple/white silk sleeves float from her lower arms.\n"
        "- Blades: Six majestic, sleek, glowing celestial silver swords float in a perfect symmetrical orbit in the background behind her head.\n"
        "ART STYLE DETAILS: High-contrast chiaroscuro, utilizing hypersharp, razor-thin 0.05mm fineliner ink lines, micro-detailed cross-hatching, stippling, "
        "and dense sheets of dot-shading. Solid, clean, luminous light sky-blue background. High-glare white highlights and crushing black shadows. "
        "High fidelity black-and-white stipple density with sky blue color accents. 1024x1024."
    )
    
    prompt_v2 = (
        "A supreme, stippled manga cover illustration of Irelia in her 'Divine Sword' demigoddess outfit, "
        "rendered in Shin-ichi Sakamoto's Kokou no Hito (The Climber) cover style.\n"
        "- Composition: A close-up portrait of Irelia looking forward. Her pose is completely open and unblocked (no hands covering her face, neck, or shoulders).\n"
        "- Clothes: Form-fitting sleeveless lavender and white bodice, gold neck collar choker ring, bare shoulders with gold wing pauldrons, detached floating silk sashes, and white-silver hair.\n"
        "- Background: Solid clean light sky-blue with six glowing silver celestial swords floating in a ring formation.\n"
        "- Style: Razor-thin pen linework, dense stippled ink textures, heavy chiaroscuro shading, and premium Climber cover aesthetic."
    )
    
    print("\n--- Generating Path B Divine Sword Crossover (Strict Splash-Bodice Model) ---", flush=True)
    successA = generate_image_path_b(prompt=prompt_v1, filename="irelia_climber_divine_sword_path_b_v1")
    
    print("\n--- Generating Path B Divine Sword Crossover (Alt Style Blend) ---", flush=True)
    successB = generate_image_path_b(prompt=prompt_v2, filename="irelia_climber_divine_sword_path_b_v2")
    
    sys.exit(0 if (successA or successB) else 1)

if __name__ == "__main__":
    main()
