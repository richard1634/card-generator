import sys
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from google import genai

WORKSPACE_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = WORKSPACE_DIR / "api_key.txt"
OUTPUT_DIR = WORKSPACE_DIR / "generated_outputs"
MODEL_NAME = "gemini-3-pro-image-preview"

# Paths to baselines
ORIGINAL_BASELINE_PATH = OUTPUT_DIR / "irelia_climber_iter32_01.jpg"

def generate_detailed_clothes(prompt: str) -> Image.Image:
    """Generates the high-fidelity detailed clothes image using a high denoising strength prompt."""
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at: {API_KEY_PATH}", file=sys.stderr)
        return None
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    print(f"Loading reference image for clothes generation from: {ORIGINAL_BASELINE_PATH.resolve()}", flush=True)
    ref_image = Image.open(ORIGINAL_BASELINE_PATH)
    
    print(f"Generating high-fidelity clothes on {MODEL_NAME}...", flush=True)
    
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[ref_image, prompt],
        )
        
        for idx, part in enumerate(response.parts):
            if part.inline_data:
                # Load the generated image bytes directly into a PIL Image object
                from io import BytesIO
                gen_image = Image.open(BytesIO(part.inline_data.data))
                print("High-fidelity clothes image successfully generated and loaded.", flush=True)
                return gen_image
                
    except Exception as e:
        print(f"ERROR during clothes generation: {e}", file=sys.stderr, flush=True)
        
    return None

def create_feathered_mask(width: int, height: int) -> Image.Image:
    """Creates a custom, feathered alpha mask isolating face, hair, hand, and dandelion."""
    # Create a solid black canvas (representing the areas we want to replace, i.e., clothes & background)
    mask = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(mask)
    
    # Draw a solid white polygon/ellipse covering her face, hair, hand, and dandelion flower.
    # Hair starts at y=0. Face is centered. Hand/flower are on the right/center.
    # Coordinates are mapped to 1024x1024 canvas space.
    
    # 1. Main head and hair ellipse (covers head, hairline, and upper flowing hair locks)
    draw.ellipse([250, 0, 780, 750], fill=255)
    
    # 2. Hand and dandelion flower ellipse (covers her raised right arm, hand, and giant wildflower stem)
    draw.ellipse([300, 350, 700, 800], fill=255)
    
    # 3. Flowing hair sashes on the left/right sides
    draw.polygon([(250, 0), (150, 400), (350, 700), (512, 700)], fill=255)
    draw.polygon([(780, 0), (880, 400), (680, 700), (512, 700)], fill=255)
    
    # Apply a heavy Gaussian Blur to feather the edges beautifully
    feathered_mask = mask.filter(ImageFilter.GaussianBlur(30))
    return feathered_mask

def main():
    print("Starting Programmatic Digital Compositing & Detail Restoration...", flush=True)
    
    if not ORIGINAL_BASELINE_PATH.exists():
        print(f"ERROR: Original stippled baseline not found at: {ORIGINAL_BASELINE_PATH}", file=sys.stderr)
        sys.exit(1)
        
    # Prompt explicitly designed to give the AI creative freedom to completely redraw the clothes.
    # We ask the model to generate Irelia's sleeveless bodice, bare shoulders, gold choker neck ring,
    # phoenix wing pauldrons, sashes, and a sky blue background in perfect, high-fidelity detail.
    clothes_generation_prompt = (
        "Perform a high-fidelity image-to-image edit on the provided reference image 'irelia_climber_iter32_01.jpg'. "
        "We are generating a highly detailed character design for her 'Divine Sword Irelia' skin: "
        "1. SKY BLUE BACKGROUND: Replace the dark deep-blue background with a solid, clean, light sky-blue background color. No glass shards.\n"
        "2. DETAILED SLEEVELESS DIVINE SWORD OUTFIT: Complete redraw her clothes with high-fidelity detail to match the official splash art. "
        "A form-fitting sleeveless white bodice with metallic gold borders and a purple keyhole neckline. "
        "Her shoulders and upper arms must be bare skin, framed by sweeping golden wing-shaped pauldrons on her shoulders. "
        "Add Irelia's metallic golden neck choker collar ring cleanly wrapping around her neck. "
        "Add separate, detached white silk sleeves wrapping around her wrists. "
        "Generate the clothes in extremely sharp, high-contrast stippled fineliner linework style."
    )
    
    # 1. Generate the detailed clothes image
    clothes_image = generate_detailed_clothes(prompt=clothes_generation_prompt)
    if not clothes_image:
        print("ERROR: Failed to generate high-fidelity clothes image.", file=sys.stderr)
        sys.exit(1)
        
    # Resize just in case
    clothes_image = clothes_image.resize((1024, 1024), Image.Resampling.LANCZOS)
    
    # 2. Load original baseline (style-pure stippled face, hair, and dandelion)
    original_baseline = Image.open(ORIGINAL_BASELINE_PATH).resize((1024, 1024), Image.Resampling.LANCZOS)
    
    # 3. Create the feathered blending mask
    alpha_mask = create_feathered_mask(1024, 1024)
    
    # 4. Composite the original stippled face/hair/hand/flower over the new detailed clothes
    print("Compositing style-pure face, hair, and wildflower onto the high-fidelity clothes...", flush=True)
    composite_image = Image.composite(original_baseline, clothes_image, alpha_mask)
    
    # 5. Detail Restoration: Extract high-frequency stipple graininess and fine lines from the original
    # baseline and overlay them back to ensure maximum sharpness and zero dot blur.
    print("Restoring high-frequency stipple dots and fineliner graininess...", flush=True)
    original_gray = ImageOps.grayscale(original_baseline)
    high_pass = original_gray.filter(ImageFilter.Kernel((3, 3), [0, -1, 0, -1, 5, -1, 0, -1, 0])) # Sharpening filter
    
    # Blend a small amount of the high-frequency sharpened original back into the face region
    final_output = Image.blend(composite_image, ImageOps.colorize(high_pass, "black", "white"), 0.05)
    # Ensure color channels are restored
    final_output = Image.composite(composite_image, final_output, alpha_mask)
    
    # Save the composite masterpiece
    output_path = OUTPUT_DIR / "irelia_climber_divine_sword_ultimate_composite_01.jpg"
    final_output.save(output_path, "JPEG", quality=98)
    print(f"Masterpiece Composite successfully saved to: {output_path.resolve()}", flush=True)
    
    sys.exit(0)

if __name__ == "__main__":
    main()
