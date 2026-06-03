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
    print("Starting Masterpiece-Level Irelia Climber Face Panel generations via API...", flush=True)
    
    # We will generate 3 highly refined, ultra-sharp variations which re-introduce the absolute signature
    # freezing alpine details of Shin-ichi Sakamoto's Climber master style, while keeping the strict close-up face panel layout.
    
    # Variation 1: Direct portrait, frost on eyelashes, reflection of ice peaks in her wide glassy eyes
    prompt_v1 = (
        "A supreme masterpiece, hyper-realistic manga close-up facial panel of Irelia (from League of Legends) "
        "as a solitary blade-dancer facing a freezing alpine windstorm. The composition is a direct, intense close-up face shot "
        "looking straight at the camera. Her face is covered in light frost and delicate snow crystals that cling to her dark eyelashes, "
        "thick eyebrows, and stray locks of dark hair. Extreme cold windburn and raw, physical exhaustion are meticulously detailed on her skin. "
        "Her wide, glassy, expressive dark eyes look directly at the viewer, reflecting the towering, blinding, vertical ice peaks. "
        "Drawn in Shin-ichi Sakamoto's signature Climber (Kokou no Hito) manga style: hypersharp technical pen linework resembling "
        "0.05mm fineliner ink drawings, meticulous manual cross-hatching, stippling, and dense digital zip-a-tone screentones. "
        "Her floating silver blades frame her head, covered in frost and thin layers of glistening ice, drawn with razor-sharp lines. "
        "Intense chiaroscuro lighting, with high-glare white snow glare and deep, pitch-black shadows. Absolutely clean, zero muddy textures, "
        "zero blur, high fidelity black-and-white print. 1024x1024."
    )
    
    # Variation 2: Deep psychological chiaroscuro shading & frost details
    prompt_v2 = (
        "A breathtaking, masterpiece high-contrast manga close-up facial portrait of the champion Irelia in the high freezing alpine altitude. "
        "Close-up panel looking directly at the camera, her expression is silent, intense, and highly detailed. "
        "Wind-swept dark hair strands are covered in delicate frost and frozen snow particles. Delicate ice crystals cling to her eyebrows "
        "and eyelashes. Extreme cold windburn on her skin is rendered through meticulous, razor-thin technical pen cross-hatching, stippling, "
        "and layered digital zip-a-tone screentones. Her signature floating silver blades frame her face, glistening with layers of frost. "
        "Dramatic chiaroscuro with pitch-black shadows covering one side of her face, and blinding high-glare white highlights on the other. "
        "Shin-ichi Sakamoto's The Climber cover art style. High fidelity black-and-white. 1024x1024."
    )
    
    # Variation 3: Serene gaze with frozen floating blades framing her face in sharp fineliner detail
    prompt_v3 = (
        "An iconic, hyper-detailed black-and-white close-up manga facial panel of Irelia. "
        "The composition shows her face looking straight at the viewer, with her signature sharp floating silver blades framing her face "
        "in a circular fan pattern. The blades are detailed with glinting ice reflections and frost patterns. "
        "Delicate frost dusts her cheeks, eyebrows, and long wind-swept dark hair locks, capturing the cold, quiet vertical scale. "
        "Drawn in Shin-ichi Sakamoto's highly technical Climber art style: micro-detailed fineliner cross-hatching, stippling, "
        "and textured digital screentones for shadows. Razor-sharp technical pen outlines on her facial features, lips, and deep, wide, "
        "glassy dark eyes. High contrast black-and-white. Masterpiece quality, absolutely clean. 1024x1024."
    )
    
    print("--- Generating Irelia Climber Master Face Variation 1 ---", flush=True)
    success1 = generate_image(prompt=prompt_v1, filename="irelia_climber_master_v1")
    
    print("\n--- Generating Irelia Climber Master Face Variation 2 ---", flush=True)
    success2 = generate_image(prompt=prompt_v2, filename="irelia_climber_master_v2")
    
    print("\n--- Generating Irelia Climber Master Face Variation 3 ---", flush=True)
    success3 = generate_image(prompt=prompt_v3, filename="irelia_climber_master_v3")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)

if __name__ == "__main__":
    main()
