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
    print("Starting Batch 4 of targeted Irelia Climber iterations (Traditional Armor, No Glass, Tiara, Ionian Backgrounds)...", flush=True)
    
    # We are preserving the EXACT masterpiece prompt structure of the baseline
    # but strictly implementing:
    # 1. Traditional red and silver blade-dancer battle armor plates and pauldrons.
    # 2. Removing the glass shards completely.
    # 3. Irelia's signature silver Ionian tiara/headcrest.
    # 4. 5 distinct beautiful Ionian background elements.
    
    # Iteration 12: Sakura Breeze + Full Battle Armor
    prompt_iter12 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her classic, traditional red and silver Ionian blade-dancer battle armor, including sharp "
        "crimson-lacquered pauldrons on her shoulders and elegant silver chest-plates with cyan trim, worn over her high-collar "
        "blue and red Ionian silk robes (no winter gear, no climbing clothes, no mountains, no snow, and no ice). Her face is perfectly clean. "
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
        "Absolutely no floating glass shards. Absolutely no music sheets or music notes. "
        "IONIAN BACKGROUND: Soft pastel-tinted sky with delicate pink cherry blossom petals (sakura) floating in a gentle breeze "
        "in the out-of-focus background. High fidelity 1024x1024."
    )
    
    # Iteration 13: Garden Pavilion + Full Battle Armor
    prompt_iter13 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her classic, traditional red and silver Ionian blade-dancer battle armor, including sharp "
        "crimson-lacquered pauldrons on her shoulders and elegant silver chest-plates with cyan trim, worn over her high-collar "
        "blue and red Ionian silk robes (no winter gear, no climbing clothes, no mountains, no snow, and no ice). Her face is perfectly clean. "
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
        "Absolutely no floating glass shards. Absolutely no music sheets or music notes. "
        "IONIAN BACKGROUND: Beautifully blurred, soft-focused background showing the intricate wooden lattices, organic curved arches, "
        "and green bamboo leaves of a traditional Ionian garden pavilion. High fidelity 1024x1024."
    )
    
    # Iteration 14: Spiritual Misty Mountain Peaks + Full Battle Armor
    prompt_iter14 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her classic, traditional red and silver Ionian blade-dancer battle armor, including sharp "
        "crimson-lacquered pauldrons on her shoulders and elegant silver chest-plates with cyan trim, worn over her high-collar "
        "blue and red Ionian silk robes (no winter gear, no climbing clothes, no mountains, no snow, and no ice). Her face is perfectly clean. "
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
        "Absolutely no floating glass shards. Absolutely no music sheets or music notes. "
        "IONIAN BACKGROUND: Majestic, soft-focused sacred mountain peaks of Ionia shrouded in soft spiritual mist and white morning clouds "
        "under a soft teal sky. High fidelity 1024x1024."
    )
    
    # Iteration 15: Floating Blade Mandala + Full Battle Armor
    prompt_iter15 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her classic, traditional red and silver Ionian blade-dancer battle armor, including sharp "
        "crimson-lacquered pauldrons on her shoulders and elegant silver chest-plates with cyan trim, worn over her high-collar "
        "blue and red Ionian silk robes (no winter gear, no climbing clothes, no mountains, no snow, and no ice). Her face is perfectly clean. "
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
        "Absolutely no floating glass shards. Absolutely no music sheets or music notes. "
        "IONIAN BACKGROUND: Her floating sharp silver blades are arrayed behind her head in a beautiful, circular fan pattern representing "
        "an elegant, soft-focused blade-mandala against a clean, deep navy-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 16: Spiritual Temple Lantern Glow + Full Battle Armor
    prompt_iter16 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her classic, traditional red and silver Ionian blade-dancer battle armor, including sharp "
        "crimson-lacquered pauldrons on her shoulders and elegant silver chest-plates with cyan trim, worn over her high-collar "
        "blue and red Ionian silk robes (no winter gear, no climbing clothes, no mountains, no snow, and no ice). Her face is perfectly clean. "
        "SIGNATURE TIARA: She wears her iconic, elegant silver Ionian tiara and headcrest (headpiece) nestled beautifully "
        "in her dark flowing hair locks, framing her forehead with sharp blade-like points. "
        "OFF-CENTER FLOWER GEOMETRY: Her elegant, detailed hand is positioned lower, raised gently near her left jaw, holding the thin "
        "green plant stem from the bottom. The stem curves slightly, allowing the single small bright yellow dandelion flower to hang "
        "upside-down just below her chin, framing her lips from below while keeping her nose and central face completely clear and fully visible. "
        "The hand and curved stem cast a soft, realistic watercolor shadow on her cheek and chin. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Absolutely no floating glass shards. Absolutely no music sheets or music notes. "
        "IONIAN BACKGROUND: Soft glowing, out-of-focus traditional Ionian temple lanterns casting a warm, magical golden light in the "
        "soft-focused misty evening garden background. High fidelity 1024x1024."
    )
    
    print("--- Generating Irelia Climber Iteration 12 (Sakura + Armor) ---", flush=True)
    success12 = generate_image(prompt=prompt_iter12, filename="irelia_climber_iter12")
    
    print("\n--- Generating Irelia Climber Iteration 13 (Pavilion + Armor) ---", flush=True)
    success13 = generate_image(prompt=prompt_iter13, filename="irelia_climber_iter13")
    
    print("\n--- Generating Irelia Climber Iteration 14 (Mountains + Armor) ---", flush=True)
    success14 = generate_image(prompt=prompt_iter14, filename="irelia_climber_iter14")
    
    print("\n--- Generating Irelia Climber Iteration 15 (Mandala + Armor) ---", flush=True)
    success15 = generate_image(prompt=prompt_iter15, filename="irelia_climber_iter15")
    
    print("\n--- Generating Irelia Climber Iteration 16 (Lanterns + Armor) ---", flush=True)
    success16 = generate_image(prompt=prompt_iter16, filename="irelia_climber_iter16")
    
    sys.exit(0 if (success12 and success13 and success14 and success15 and success16) else 1)

if __name__ == "__main__":
    main()
