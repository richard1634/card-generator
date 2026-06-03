#!/usr/bin/env python3
"""Unified Jhin TCG Card Generation Script - Chiaroscuro & Ivory Mask Shift.

Generates refined Jhin concepts using gemini-3-pro-image-preview.
Art style is shifted to match the newly uploaded ivory mask with premium key lighting.
Supports running one single concept at a time or the entire batch.
All images are stored in 'jhin_outputs'.
"""

from __future__ import annotations

import sys
import argparse
import time
import random
from pathlib import Path
from google import genai
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
API_KEY_PATH = ROOT / "api_key.txt"

# Newly uploaded reference assets
CARD_REF_PATH = Path(r"C:\Users\leric\.gemini\antigravity\brain\ff4af9f2-63c6-4f5e-84a4-c4a7a2167555\media__1779346998602.png")
FACE_POSE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\ff4af9f2-63c6-4f5e-84a4-c4a7a2167555\media__1779346962773.jpg")
OFFICIAL_FACE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\ff4af9f2-63c6-4f5e-84a4-c4a7a2167555\media__1779344225254.png")

# Single folder output structure
OUT_DIR = ROOT / "jhin_outputs"
CARD_SIZE = (745, 1043)

BASE_PROMPT = """Use input_file_0 (Cinematic Mask Close-up) as the PRIMARY style, material, texture, and lighting reference.
- Match the premium, semi-realistic art style of input_file_0.
- Match the dramatic, high-contrast chiaroscuro split lighting of input_file_0 (one side of the face/mask cast in deep shadow, while the other side is illuminated by a sharp, warm shaft of key light).
- Render Jhin's white mask with the exact same bone-like ivory porcelain texture, complete with elegant organic swirling relief grooves carved into it.

Use input_file_1 as the visual reference. 
- The left part of input_file_1 is the exact pose, sniper gun, and composition reference.
- The right part of input_file_1 is the EXACT reference for Jhin's unmasked face under the mask (black slicked-back hair, calm severe expression, severe jawline, high cheekbones, and red eyes).

Illustrate Jhin in mid-air, falling dynamically through a grand cathedral/opera theater void, aiming Whisper straight at the viewer.

Key Instructions:
1. Art Style & Lighting: A high-fidelity, semi-realistic cinematic art style with super-premium volumetric rendering. Implement dramatic chiaroscuro key lighting, casting highly detailed warm shadows and bright gold highlights.
2. Face-Swap & Alignment: Jhin's face MUST perfectly match the facial structure, black slicked-back hair, calm severe expression, severe jawline, high cheekbones, and red eyes of the right part of input_file_1.
3. Partially Broken Mask: Jhin's white porcelain ivory mask is ON his face, but is naturally cracked/broken on one side (exposing Jhin's high cheekbone, severe jawline, slicked-back hair, and red eye from the face reference on the right part of input_file_1, but not shattering unnaturally into floating fragments).
4. Staging: Keep the iconic gold sniper rifle foreshortened in the foreground, with elegant gold filigree, swirling deep burgundy petals, and torn cream/gold banners in a grand opera vault.
5. No card frames, borders, watermark, or text."""

VARIANTS = [
    # --- Batch 1: 5 Standard Painterly Realism Concepts ---
    "Normal 1: Classic painterly realism with heavy chiaroscuro lighting, heavy velvet crimson drapes, Jhin falling vertically, Whisper's barrel massive in the foreground. The mask is cleanly cracked vertically down the center of the right eye, showing his calm severe expression and dark red eye illuminated by a focused spotlight.",
    "Normal 2: Dynamic diagonal fall, a gust of wind blowing gold embers and flower petals across the scene. His mask has its bottom-left quarter cleanly broken away, exposing Jhin's sharp jawline and chin matching the face reference on the right of input_file_1 under high contrast key lighting.",
    "Normal 3: Low-angle dramatic vertical fall, with stage spotlight casting deep amber glow from below. Mask is naturally cracked near the temple and forehead, exposing Jhin's severe gaze and slicked-back dark hair under high-fidelity shadow definition.",
    "Normal 4: Deep moody theatrical vignette with heavy golden dust and dark shadows. Jhin's mask is broken in two cleanly interlocking halves along a jagged diagonal fissure, revealing half of his calm unmasked face in sharp warm golden highlights.",
    "Normal 5: High-speed descent composition, cloak trailing like torn black wings. His mask is partially broken on the right side, showing a highly-faithful face swap of his severe features, dark hair, and red eyes under dramatic shadow cast.",

    # --- Batch 2: 5 Hyper-Realistic Concepts ---
    "Hyper-Realism 1: Extreme photo-realistic textures, ultra-detailed golden gun engraving, ultra-sharp rendering of materials. The mask has a clean, natural hairline crack revealing the severe official face underneath with fine facial features.",
    "Hyper-Realism 2: High-fidelity cinematic hyper-realism. Detailed fabric weave on his purple collar, reflective golden metal, and wet glistening porcelain mask shards. The mask is partially broken on the left cheek, showing photorealistic skin textures on his face swap.",
    "Hyper-Realism 3: Cinematic ultra-detail with atmospheric haze and lens flare from theater rafters. Jhin's face is rendered with hyper-realistic skin details, matching the official shape, with his white mask cleanly cracked open over his right red eye.",
    "Hyper-Realism 4: Ultra-detailed close-up focused hyper-realism. The gold engravings on Whisper are intensely sharp. Jhin's face swap is rendered with high-fidelity realistic shading, the mask cracked diagonally to reveal his severe expression and dark eyes.",
    "Hyper-Realism 5: Photorealistic dramatic painting style with extreme material contrast (matte cloth vs glossy porcelain vs polished gold). Mask has its bottom right edge cleanly cracked and chipped, revealing the unmasked severe face in extreme lifelike detail."
]


def prepare_combined_reference(face_pose_path: Path, official_face_path: Path, out_path: Path) -> Image.Image:
    # Always overwrite because the pose reference is updated
    pose_img = Image.open(face_pose_path).convert("RGB")
    face_img = Image.open(official_face_path).convert("RGB")
    
    spacing = 30
    canvas_w = pose_img.width + face_img.width + spacing
    canvas_h = max(pose_img.height, face_img.height)
    
    combined = Image.new("RGB", (canvas_w, canvas_h), "white")
    combined.paste(pose_img, (0, 0))
    face_y = (canvas_h - face_img.height) // 2
    combined.paste(face_img, (pose_img.width + spacing, face_y))
    
    out_path.parent.mkdir(exist_ok=True, parents=True)
    combined.save(out_path, quality=95)
    print(f"Created/updated combined reference image at: {out_path} ({canvas_w}x{canvas_h})", flush=True)
    return combined


def crop_to_5x7(raw_path: Path, target_path: Path) -> Path:
    im = Image.open(raw_path).convert("RGB")
    w, h = im.size
    target_ratio = 5 / 7

    if w / h > target_ratio:
        new_w = round(h * target_ratio)
        left = (w - new_w) // 2
        im = im.crop((left, 0, left + new_w, h))
    else:
        new_h = round(w / target_ratio)
        top = (h - new_h) // 2
        im = im.crop((0, top, w, top + new_h))

    im = im.resize(CARD_SIZE, Image.Resampling.LANCZOS)
    im.save(target_path, quality=95)
    print(f"Cropped and saved 5:7 final card to: {target_path.name}", flush=True)
    return target_path


def update_contact_sheet() -> None:
    cropped_paths = []
    for idx in range(1, len(VARIANTS) + 1):
        p = OUT_DIR / f"concept_{idx:02d}.jpg"
        if p.exists():
            cropped_paths.append(p)
            
    if not cropped_paths:
        return
        
    thumb_w, thumb_h = 200, 280
    label_h = 30
    cols = 5
    rows = 2
    sheet = Image.new("RGB", (thumb_w * cols, (thumb_h + label_h) * rows), "white")
    draw = ImageDraw.Draw(sheet)

    for i, path in enumerate(cropped_paths):
        if i >= 10:
            break
        try:
            concept_num = int(path.stem.split('_')[-1])
        except Exception:
            concept_num = i + 1
            
        im = Image.open(path).convert("RGB")
        im.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        col = i % cols
        row = i // cols
        x = col * thumb_w
        y = row * (thumb_h + label_h)
        
        sheet.paste(im, (x + (thumb_w - im.width) // 2, y + label_h + (thumb_h - im.height) // 2))
        draw.text((x + 8, y + 8), f"Concept {concept_num}", fill="black")

    sheet_path = OUT_DIR / "contact_sheet.jpg"
    sheet.save(sheet_path, quality=95)
    print(f"Contact sheet updated at: {sheet_path}", flush=True)


def generate_concept(i: int, variant: str, client: genai.Client, card_ref: Image.Image, combined_ref: Image.Image) -> Path | None:
    final_card_path = OUT_DIR / f"concept_{i:02d}.jpg"
    
    # In order to fully shift style, we delete existing cropped/raw files from previous style generations
    if final_card_path.exists():
        final_card_path.unlink()

    prompt = f"{BASE_PROMPT}\n\nConcept Direction {i}: {variant}"
    max_attempts = 15
    backoff_sec = 6

    for attempt in range(1, max_attempts + 1):
        print(f"Generating Jhin Premium Concept {i}/10 (Attempt {attempt}/{max_attempts})...", flush=True)
        try:
            response = client.models.generate_content(
                model="gemini-3-pro-image-preview",
                contents=[prompt, card_ref, combined_ref],
            )
            for part_index, part in enumerate(response.parts, 1):
                if part.inline_data:
                    mime = part.inline_data.mime_type or "image/jpeg"
                    ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                    
                    # Save raw uncropped image
                    raw_path = OUT_DIR / f"raw_concept_{i:02d}.{ext}"
                    raw_path.write_bytes(part.inline_data.data)
                    print(f"Successfully generated raw image: {raw_path.name}", flush=True)
                    
                    # Crop to final 5:7 TCG card size
                    cropped_path = crop_to_5x7(raw_path, final_card_path)
                    return cropped_path
                elif part.text:
                    print(f"Response text for concept {i}: {part.text}", flush=True)
        except Exception as e:
            print(f"Attempt {attempt} failed with error: {e}", flush=True)
            if attempt < max_attempts:
                sleep_time = min(backoff_sec + random.uniform(1.5, 4.5), 55)
                print(f"Sleeping {sleep_time:.2f}s before retry...", flush=True)
                time.sleep(sleep_time)
                backoff_sec = min(backoff_sec * 1.6, 50)
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Jhin TCG card concepts.")
    parser.add_argument(
        "--concept", 
        type=int, 
        choices=range(1, 11), 
        help="Generate only one specific concept (1-10) instead of the entire batch."
    )
    args = parser.parse_args()

    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    # Read API Key
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at {API_KEY_PATH}", flush=True)
        return 1
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    # Load references
    if not CARD_REF_PATH.exists():
        print(f"ERROR: Style reference not found at {CARD_REF_PATH}", flush=True)
        return 1
    card_ref = Image.open(CARD_REF_PATH).convert("RGB")
    
    combined_ref_path = ROOT / "combined_pose_face.jpg"
    combined_ref = prepare_combined_reference(FACE_POSE_REF, OFFICIAL_FACE_REF, combined_ref_path)
    
    if args.concept:
        print(f"Starting single concept generation for Concept {args.concept} of 10...", flush=True)
        res = generate_concept(args.concept, VARIANTS[args.concept - 1], client, card_ref, combined_ref)
        if res:
            update_contact_sheet()
            return 0
        else:
            print(f"Failed to generate Concept {args.concept}.", flush=True)
            return 1
    else:
        print("Starting batch generation of all 10 Jhin TCG concepts...", flush=True)
        cropped_paths: list[Path | None] = [None] * len(VARIANTS)
        for index, variant in enumerate(VARIANTS):
            i = index + 1
            try:
                res = generate_concept(i, variant, client, card_ref, combined_ref)
                if res:
                    cropped_paths[index] = res
                    update_contact_sheet()
                    if i < len(VARIANTS):
                        print("Cooldown sleep for 22 seconds...", flush=True)
                        time.sleep(22)
            except Exception as e:
                print(f"Concept {i} encountered an error: {e}", flush=True)
        return 0


if __name__ == "__main__":
    sys.exit(main())
