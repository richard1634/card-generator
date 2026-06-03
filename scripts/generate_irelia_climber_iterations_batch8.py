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
    print("Starting Batch 8 of style-pure Irelia Climber iterations (Foreground Hand/Large Flower Perspective, Restored Robes)...", flush=True)
    
    # We are returning to the EXACT baseline clothing and style structure of irelia_climber_iter1_01.jpg:
    # 1. Elegant high-collar blue and red Ionian silk robes (absolutely no armor pauldrons or plates).
    # 2. Solid deep-blue cover backgrounds and floating shattered geometric glass shards.
    # 3. Dramatic foreground perspective: hand closer to the camera, dandelion flower significantly larger in the extreme foreground, creating a strong depth-of-field perspective.
    
    # Iteration 32: Foreground hand and large flower (Silk Robes, No Tiara - Exact Iter 1 match)
    prompt_iter32 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no battle armor, no chestplates, no pauldrons, no winter gear, and no climbing clothes. Her face is perfectly clean. "
        "FOREGROUND PERSPECTIVE GEOMETRY: Her elegant, detailed hand is positioned in the extreme foreground, very close to the camera lens. "
        "She holds the top of a thin green plant stem. The stem hangs down along the left side of the frame in the foreground, with the single "
        "bright yellow dandelion flower hanging upside-down near her jawline, appearing significantly larger, highly detailed, and three-dimensional "
        "in the extreme foreground. This creates a dramatic depth-of-field perspective where the foreground hand and large flower cast soft, "
        "realistic watercolor shadows on her cheek, while Irelia's beautiful, serene face remains in sharp, clear close-up focus in the midground, "
        "looking straight at the viewer. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 33: Foreground hand and large flower (Silk Robes + Delicate Forehead Tiara Crest)
    prompt_iter33 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no battle armor, no chestplates, no pauldrons, no winter gear, and no climbing clothes. Her face is perfectly clean. "
        "SIGNATURE TIARA: She wears her iconic, elegant silver Ionian tiara and headcrest nestled beautifully in her dark flowing hair locks, "
        "framing her forehead with sharp blade-like points. "
        "FOREGROUND PERSPECTIVE GEOMETRY: Her elegant, detailed hand is positioned in the extreme foreground, very close to the camera lens. "
        "She holds the top of a thin green plant stem. The stem hangs down along the left side of the frame in the foreground, with the single "
        "bright yellow dandelion flower hanging upside-down near her jawline, appearing significantly larger, highly detailed, and three-dimensional "
        "in the extreme foreground. This creates a dramatic depth-of-field perspective where the foreground hand and large flower cast soft, "
        "realistic watercolor shadows on her cheek, while Irelia's beautiful, serene face remains in sharp, clear close-up focus in the midground, "
        "looking straight at the viewer. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 34: Mirrored Right-Side Foreground hand and large flower (Silk Robes, No Tiara)
    prompt_iter34 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no battle armor, no chestplates, no pauldrons, no winter gear, and no climbing clothes. Her face is perfectly clean. "
        "FOREGROUND PERSPECTIVE GEOMETRY: Her elegant, detailed hand is positioned in the extreme foreground, very close to the camera lens "
        "on the right side of the frame. She holds the top of a thin green plant stem. The stem hangs down vertically in the foreground along "
        "the right side of her face, with the single bright yellow dandelion flower hanging upside-down near her right jawline, appearing "
        "significantly larger, highly detailed, and three-dimensional in the extreme foreground. This creates a beautiful depth-of-field perspective "
        "where the foreground hand and large flower cast soft, realistic watercolor shadows on her cheek, while Irelia's serene face remains in "
        "sharp, clear close-up focus in the midground, looking straight at the viewer. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 35: Foreground hand and large flower (Silk Robes, Deep Teal Backdrop, No Tiara)
    prompt_iter35 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no battle armor, no chestplates, no pauldrons, no winter gear, and no climbing clothes. Her face is perfectly clean. "
        "FOREGROUND PERSPECTIVE GEOMETRY: Her elegant, detailed hand is positioned in the extreme foreground, very close to the camera lens. "
        "She holds the top of a thin green plant stem. The stem hangs down along the left side of the frame in the foreground, with the single "
        "bright yellow dandelion flower hanging upside-down near her jawline, appearing significantly larger, highly detailed, and three-dimensional "
        "in the extreme foreground. This creates a dramatic depth-of-field perspective where the foreground hand and large flower cast soft, "
        "realistic watercolor shadows on her cheek, while Irelia's beautiful, serene face remains in sharp, clear close-up focus in the midground, "
        "looking straight at the viewer. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep teal background. High fidelity 1024x1024."
    )
    
    # Iteration 36: Foreground hand and large flower (Silk Robes + Delicate Forehead Tiara, Deep Teal Backdrop)
    prompt_iter36 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no battle armor, no chestplates, no pauldrons, no winter gear, and no climbing clothes. Her face is perfectly clean. "
        "SIGNATURE TIARA: She wears her iconic, elegant silver Ionian tiara and headcrest nestled beautifully in her dark flowing hair locks, "
        "framing her forehead with sharp blade-like points. "
        "FOREGROUND PERSPECTIVE GEOMETRY: Her elegant, detailed hand is positioned in the extreme foreground, very close to the camera lens. "
        "She holds the top of a thin green plant stem. The stem hangs down along the left side of the frame in the foreground, with the single "
        "bright yellow dandelion flower hanging upside-down near her jawline, appearing significantly larger, highly detailed, and three-dimensional "
        "in the extreme foreground. This creates a dramatic depth-of-field perspective where the foreground hand and large flower cast soft, "
        "realistic watercolor shadows on her cheek, while Irelia's beautiful, serene face remains in sharp, clear close-up focus in the midground, "
        "looking straight at the viewer. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep teal background. High fidelity 1024x1024."
    )
    
    print("--- Generating Irelia Climber Iteration 32 (Robes, Large Foreground Flower) ---", flush=True)
    success32 = generate_image(prompt=prompt_iter32, filename="irelia_climber_iter32")
    
    print("\n--- Generating Irelia Climber Iteration 33 (Robes & Tiara, Large Foreground Flower) ---", flush=True)
    success33 = generate_image(prompt=prompt_iter33, filename="irelia_climber_iter33")
    
    print("\n--- Generating Irelia Climber Iteration 34 (Robes, Right-Side Large Flower) ---", flush=True)
    success34 = generate_image(prompt=prompt_iter34, filename="irelia_climber_iter34")
    
    print("\n--- Generating Irelia Climber Iteration 35 (Robes, Curved Teal, Large Flower) ---", flush=True)
    success35 = generate_image(prompt=prompt_iter35, filename="irelia_climber_iter35")
    
    print("\n--- Generating Irelia Climber Iteration 36 (Robes & Tiara, Curved Teal, Large Flower) ---", flush=True)
    success36 = generate_image(prompt=prompt_iter36, filename="irelia_climber_iter36")
    
    sys.exit(0 if (success32 and success33 and success34 and success35 and success36) else 1)

if __name__ == "__main__":
    main()
