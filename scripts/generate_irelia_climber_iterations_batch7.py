import sys
import os
from pathlib import Path
from google import genai

WORKSPACE_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = WORKSPACE_DIR / "api_key.txt"
OUTPUT_DIR = WORKSPACE_DIR / "generated_outputs"
MODEL_NAME = "gemini-3-pro-image-preview"

def generate_image(prompt: str, filename: str) -> bool:
    """Generates an image based on the prompt and saves it to the output folder."""
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at: {API_KEY_PATH}", file=sys.stderr)
        return False
        
    # Read API Key
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    
    # Initialize the official GenAI Client using the user's API key
    client = genai.Client(api_key=api_key)
    
    print(f"Sending prompt to {MODEL_NAME}...")
    print(f"Prompt: {prompt}\n", flush=True)
    
    try:
        # Call the Google GenAI model
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        
        saved = False
        for idx, part in enumerate(response.parts):
            if part.inline_data:
                save_path = OUTPUT_DIR / f"{filename}_{idx+1:02d}.jpg"
                save_path.write_bytes(part.inline_data.data)
                print(f"Success! Image saved to: {save_path.resolve()}", flush=True)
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
    print("Starting Batch 7 of style-pure Irelia Climber iterations (Jason Chan Armor Reference, Tiara, Restored Style)...", flush=True)
    
    # We are preserving the EXACT masterpiece cover-illustration art style of iter1 and iter4
    # and strictly implementing the precise, elegant battle armor design by Jason Chan:
    # 1. Curve organic silver chestplate with glowing cyan diamond-shaped gem in collarbone area.
    # 2. Sweeping, thin crescent-shaped silver horn pauldrons curving upwards from exposed shoulders.
    # 3. Sleek sleeveless crimson-red fabric tunic bordered with thin silver metal trim.
    # 4. Signature silver tiara headcrest wrapping around her forehead with sweeping wing points above her ears.
    # 5. Saturated deep-blue backgrounds and floating shattered geometric glass shards.
    
    # Iteration 27: Left temple curved stem + Jason Chan Armor & Tiara (Restored Style)
    prompt_iter27 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her iconic, form-fitting Ionian battle armor designed by Jason Chan: a sleek, curving organic "
        "silver metal chestplate with a brilliant glowing cyan diamond-shaped gem set into her collarbone area, and sweeping, "
        "thin crescent-shaped silver horn pauldrons (shoulder guards) that curve upwards from her shoulders, leaving the tops of her shoulders exposed. "
        "Underneath, she wears a sleek, sleeveless crimson-red fabric tunic bordered with thin silver metal trim, over textured dark-grey sleeves "
        "(no winter gear, no climbing clothes, no mountains, no snow, and no ice). Her face is perfectly clean. "
        "SIGNATURE TIARA: She wears her iconic silver metal tiara headcrest nestled in her dark hair: a central downward-pointing V-shape "
        "on her forehead, wrapping around with sweeping, aerodynamic silver metal wing points framing the sides of her head above her ears. "
        "OFF-CENTER FLOWER GEOMETRY: Her elegant, detailed hand is raised near her temple, holding the top of a thin green plant stem "
        "off-center, to the left side of her face. The stem hangs vertically down along the left side of her face (near her cheek/ear), "
        "keeping her nose, mouth, and the center of her face completely clear and fully visible. At the very bottom of the hanging stem, "
        "a single small bright yellow dandelion flower hangs upside-down near her jawline. The hand and stem cast a soft, realistic "
        "watercolor shadow on her cheek. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 28: Right temple cheekbone grip + Jason Chan Armor & Tiara (Restored Style)
    prompt_iter28 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her iconic, form-fitting Ionian battle armor designed by Jason Chan: a sleek, curving organic "
        "silver metal chestplate with a brilliant glowing cyan diamond-shaped gem set into her collarbone area, and sweeping, "
        "thin crescent-shaped silver horn pauldrons (shoulder guards) that curve upwards from her shoulders, leaving the tops of her shoulders exposed. "
        "Underneath, she wears a sleek, sleeveless crimson-red fabric tunic bordered with thin silver metal trim, over textured dark-grey sleeves "
        "(no winter gear, no climbing clothes, no mountains, no snow, and no ice). Her face is perfectly clean. "
        "SIGNATURE TIARA: She wears her iconic silver metal tiara headcrest nestled in her dark hair: a central downward-pointing V-shape "
        "on her forehead, wrapping around with sweeping, aerodynamic silver metal wing points framing the sides of her head above her ears. "
        "OFF-CENTER FLOWER GEOMETRY: Her elegant, detailed hand is raised near her temple, holding the top of a thin green plant stem "
        "off-center, to the right side of her face. The stem hangs vertically down along the right side of her face (near her cheek/ear), "
        "keeping her nose, mouth, and the center of her face completely clear and fully visible. At the very bottom of the hanging stem, "
        "a single small bright yellow dandelion flower hangs upside-down near her right jawline. The hand and stem cast a soft, realistic "
        "watercolor shadow on her cheek. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 29: Foreground focus depth-of-field + Jason Chan Armor & Tiara (Restored Style)
    prompt_iter29 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her iconic, form-fitting Ionian battle armor designed by Jason Chan: a sleek, curving organic "
        "silver metal chestplate with a brilliant glowing cyan diamond-shaped gem set into her collarbone area, and sweeping, "
        "thin crescent-shaped silver horn pauldrons (shoulder guards) that curve upwards from her shoulders, leaving the tops of her shoulders exposed. "
        "Underneath, she wears a sleek, sleeveless crimson-red fabric tunic bordered with thin silver metal trim, over textured dark-grey sleeves "
        "(no winter gear, no climbing clothes, no mountains, no snow, and no ice). Her face is perfectly clean. "
        "SIGNATURE TIARA: She wears her iconic silver metal tiara headcrest nestled in her dark hair: a central downward-pointing V-shape "
        "on her forehead, wrapping around with sweeping, aerodynamic silver metal wing points framing the sides of her head above her ears. "
        "OFF-CENTER FLOWER GEOMETRY: Her elegant, detailed hand is positioned slightly more forward in the foreground near her temple, "
        "creating a beautiful depth-of-field perspective. She holds the top of the thin green plant stem in sharp, hyper-detailed focus. "
        "The stem hangs vertically down along the left side of her face, with the single small bright yellow dandelion flower "
        "hanging upside-down near her jaw, appearing slightly larger and more three-dimensional in the frame. Her nose, mouth, and center of "
        "her face remain completely clear and fully visible. The hand and stem cast a soft, realistic watercolor shadow on her cheek. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 30: Gentle curved stem + Jason Chan Armor & Tiara (Restored Style, Deep Teal Backdrop)
    prompt_iter30 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her iconic, form-fitting Ionian battle armor designed by Jason Chan: a sleek, curving organic "
        "silver metal chestplate with a brilliant glowing cyan diamond-shaped gem set into her collarbone area, and sweeping, "
        "thin crescent-shaped silver horn pauldrons (shoulder guards) that curve upwards from her shoulders, leaving the tops of her shoulders exposed. "
        "Underneath, she wears a sleek, sleeveless crimson-red fabric tunic bordered with thin silver metal trim, over textured dark-grey sleeves "
        "(no winter gear, no climbing clothes, no mountains, no snow, and no ice). Her face is perfectly clean. "
        "SIGNATURE TIARA: She wears her iconic silver metal tiara headcrest nestled in her dark hair: a central downward-pointing V-shape "
        "on her forehead, wrapping around with sweeping, aerodynamic silver metal wing points framing the sides of her head above her ears. "
        "OFF-CENTER FLOWER GEOMETRY: Her elegant, detailed hand is raised near her temple with slightly relaxed, bent fingers, "
        "holding the top of a thin green plant stem. The stem hangs down with a very gentle, soft curve along the left side of "
        "her face (near her cheek/ear), keeping her nose, mouth, and the center of her face completely clear and fully visible. "
        "At the very bottom of the hanging stem, a single small bright yellow dandelion flower hangs upside-down near her jaw, "
        "tilted slightly towards her chin. The hand, curved stem, and tilted blossom cast a soft, realistic watercolor shadow on her cheek. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep teal background. High fidelity 1024x1024."
    )
    
    # Iteration 31: Chin framing lower grip + Jason Chan Armor & Tiara (Restored Style)
    prompt_iter31 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her iconic, form-fitting Ionian battle armor designed by Jason Chan: a sleek, curving organic "
        "silver metal chestplate with a brilliant glowing cyan diamond-shaped gem set into her collarbone area, and sweeping, "
        "thin crescent-shaped silver horn pauldrons (shoulder guards) that curve upwards from her shoulders, leaving the tops of her shoulders exposed. "
        "Underneath, she wears a sleek, sleeveless crimson-red fabric tunic bordered with thin silver metal trim, over textured dark-grey sleeves "
        "(no winter gear, no climbing clothes, no mountains, no snow, and no ice). Her face is perfectly clean. "
        "SIGNATURE TIARA: She wears her iconic silver metal tiara headcrest nestled in her dark hair: a central downward-pointing V-shape "
        "on her forehead, wrapping around with sweeping, aerodynamic silver metal wing points framing the sides of her head above her ears. "
        "OFF-CENTER FLOWER GEOMETRY: Her elegant, detailed hand is positioned lower, raised gently near her left jaw, holding the thin "
        "green plant stem from the bottom. The stem curves slightly, allowing the single small bright yellow dandelion flower to hang "
        "upside-down just below her chin, framing her lips from below while keeping her nose and central face completely clear and fully visible. "
        "The hand and curved stem cast a soft, realistic watercolor shadow on her cheek and chin. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    print("--- Generating Irelia Climber Iteration 27 (Jason Chan Armor - Restored Style) ---", flush=True)
    success27 = generate_image(prompt=prompt_iter27, filename="irelia_climber_iter27")
    
    print("\n--- Generating Irelia Climber Iteration 28 (Jason Chan Armor - Right Cheek) ---", flush=True)
    success28 = generate_image(prompt=prompt_iter28, filename="irelia_climber_iter28")
    
    print("\n--- Generating Irelia Climber Iteration 29 (Jason Chan Armor - Depth Focus) ---", flush=True)
    success29 = generate_image(prompt=prompt_iter29, filename="irelia_climber_iter29")
    
    print("\n--- Generating Irelia Climber Iteration 30 (Jason Chan Armor - Curved Teal) ---", flush=True)
    success30 = generate_image(prompt=prompt_iter30, filename="irelia_climber_iter30")
    
    print("\n--- Generating Irelia Climber Iteration 31 (Jason Chan Armor - Chin Frame) ---", flush=True)
    success31 = generate_image(prompt=prompt_iter31, filename="irelia_climber_iter31")
    
    sys.exit(0 if (success27 and success28 and success29 and success30 and success31) else 1)

if __name__ == "__main__":
    main()
