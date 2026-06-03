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
    print("Starting Batch 6 of style-pure Irelia Climber iterations (De-emphasized armor, silk robes restored, tiara only)...", flush=True)
    
    # We are returning to the EXACT clothing foundation of irelia_climber_iter1_01.jpg and irelia_climber_iter4_01.jpg:
    # - Elegant, lightweight high-collar Ionian silk robes (no heavy battle armor plates or pauldrons).
    # - Solid, saturated deep-blue background.
    # - Floating shattered geometric shards of pristine, dark-reflective glass.
    # - Subtle silver tiara headcrest nestled in her dark flowing locks.
    
    # Iteration 22: Left temple curved stem + Tiara & Silk Robes (No Armor Pauldrons)
    prompt_iter22 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no heavy battle armor, no metal chestplates, no pauldrons, no winter gear, and no climbing clothes. "
        "SIGNATURE TIARA: She wears her iconic, elegant silver Ionian tiara and headcrest (headpiece) nestled beautifully "
        "in her dark flowing hair locks, framing her forehead with sharp blade-like points. "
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
    
    # Iteration 23: Right temple cheekbone grip + Tiara & Silk Robes (No Armor Pauldrons)
    prompt_iter23 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no heavy battle armor, no metal chestplates, no pauldrons, no winter gear, and no climbing clothes. "
        "SIGNATURE TIARA: She wears her iconic, elegant silver Ionian tiara and headcrest (headpiece) nestled beautifully "
        "in her dark flowing hair locks, framing her forehead with sharp blade-like points. "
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
    
    # Iteration 24: Foreground focus depth-of-field + Tiara & Silk Robes (No Armor Pauldrons)
    prompt_iter24 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no heavy battle armor, no metal chestplates, no pauldrons, no winter gear, and no climbing clothes. "
        "SIGNATURE TIARA: She wears her iconic, elegant silver Ionian tiara and headcrest (headpiece) nestled beautifully "
        "in her dark flowing hair locks, framing her forehead with sharp blade-like points. "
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
    
    # Iteration 25: Gentle curved stem + Tiara & Silk Robes (No Armor Pauldrons, Deep Teal Backdrop)
    prompt_iter25 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no heavy battle armor, no metal chestplates, no pauldrons, no winter gear, and no climbing clothes. "
        "SIGNATURE TIARA: She wears her iconic, elegant silver Ionian tiara and headcrest (headpiece) nestled beautifully "
        "in her dark flowing hair locks, framing her forehead with sharp blade-like points. "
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
    
    # Iteration 26: Chin framing lower grip + Tiara & Silk Robes (No Armor Pauldrons)
    prompt_iter26 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no heavy battle armor, no metal chestplates, no pauldrons, no winter gear, and no climbing clothes. "
        "SIGNATURE TIARA: She wears her iconic, elegant silver Ionian tiara and headcrest (headpiece) nestled beautifully "
        "in her dark flowing hair locks, framing her forehead with sharp blade-like points. "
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
    
    print("--- Generating Irelia Climber Iteration 22 (Tiara & Robes - No Armor) ---", flush=True)
    success22 = generate_image(prompt=prompt_iter22, filename="irelia_climber_iter22")
    
    print("\n--- Generating Irelia Climber Iteration 23 (Tiara & Robes - Right Cheek) ---", flush=True)
    success23 = generate_image(prompt=prompt_iter23, filename="irelia_climber_iter23")
    
    print("\n--- Generating Irelia Climber Iteration 24 (Tiara & Robes - Depth focus) ---", flush=True)
    success24 = generate_image(prompt=prompt_iter24, filename="irelia_climber_iter24")
    
    print("\n--- Generating Irelia Climber Iteration 25 (Tiara & Robes - Curved Teal) ---", flush=True)
    success25 = generate_image(prompt=prompt_iter25, filename="irelia_climber_iter25")
    
    print("\n--- Generating Irelia Climber Iteration 26 (Tiara & Robes - Chin Frame) ---", flush=True)
    success26 = generate_image(prompt=prompt_iter26, filename="irelia_climber_iter26")
    
    sys.exit(0 if (success22 and success23 and success24 and success25 and success26) else 1)

if __name__ == "__main__":
    main()
