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
    print("Starting Irelia in The Climber Manga Style generations via API...", flush=True)
    
    # Variation 1: Epic full scene - climbing a monumental vertical ice wall
    prompt_v1 = (
        "A supreme masterpiece digital-hybrid manga illustration of the champion Irelia (League of Legends) "
        "as a solitary mountaineer. The composition shows her clinging to a colossal, towering, vertical ice cliff, "
        "undergoing a lethal ascent. She wears modern technical high-altitude climbing gear combined with elegant, "
        "stylized silver blade-dancer ornaments that she uses as climbing anchors on the ice. "
        "Art style is a precise recreation of Shin-ichi Sakamoto's The Climber (Kokou no Hito): "
        "hypersharp technical pen linework resembling 0.05mm fineliner ink drawings, meticulous manual cross-hatching, "
        "stippling, and dense zip-a-tone screentones. Intense chiaroscuro lighting, with high-glare sun reflecting on frost "
        "contrasting with crushing, deep pitch-black shadows. A sense of absolute scale, isolation, and quiet windblown snow powder. "
        "High fidelity black-and-white. 1024x1024."
    )
    
    # Variation 2: Extreme close-up facial shot - frost on eyelashes & raw exhaustion
    prompt_v2 = (
        "A breathtaking, hyper-realistic manga close-up facial panel of Irelia (League of Legends) "
        "as a solitary climber in the high alpine altitude. Her face is covered in cold windburn and raw, physical fatigue. "
        "Her wide, glassy, expressive dark eyes reflect the vast, sheer icy mountain peaks in the sunlight. "
        "Delicate frost, snow crystals, and ice flakes cling to her eyelashes, thick eyebrows, and stray locks of dark hair. "
        "Drawn in Shin-ichi Sakamoto's signature Climber style: razor-thin technical pen hatching, meticulous dot-stippling, "
        "and highly detailed screentone shading. High-contrast chiaroscuro lighting. High fidelity black-and-white. 1024x1024."
    )
    
    # Variation 3: Surrealist, psychological alpine allegory
    prompt_v3 = (
        "An iconic, hyper-detailed psychological manga panel of Irelia climbing a lethal frozen mountain peaks. "
        "Captures the profound sense of solitude and mental focus, representing her physical struggle as a surreal "
        "visual allegory: she climbing in a silent, freezing void surrounded by abstract geometric ice shards and floating "
        "classical music notation sheets made of frost. High-contrast chiaroscuro, hypersharp linework, dense zip-a-tone "
        "digital screentones, deep black shadows. Masterpiece quality illustration in Shin-ichi Sakamoto's The Climber art style. "
        "High fidelity black-and-white. 1024x1024."
    )
    
    print("--- Generating Irelia Climber Variation 1 (Epic Scene) ---", flush=True)
    success1 = generate_image(prompt=prompt_v1, filename="irelia_climber_v1")
    
    print("\n--- Generating Irelia Climber Variation 2 (Face Close-Up) ---", flush=True)
    success2 = generate_image(prompt=prompt_v2, filename="irelia_climber_v2")
    
    print("\n--- Generating Irelia Climber Variation 3 (Psychological Allegory) ---", flush=True)
    success3 = generate_image(prompt=prompt_v3, filename="irelia_climber_v3")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)

if __name__ == "__main__":
    main()
