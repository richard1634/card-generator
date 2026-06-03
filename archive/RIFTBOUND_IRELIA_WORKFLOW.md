# Riftbound Irelia Custom Card Workflow

## User Preference

The preferred workflow is now:

1. Ask Gemini/Nano Banana to directly apply an official-looking Riftbound Irelia Fervent card overlay onto the custom art.
2. Generate multiple batched attempts.
3. Pick the best visual result.
4. Only do deterministic/manual cleanup afterward if needed, especially for text, footer, icons, or small layout issues.

The user originally wanted a modular overlay kit with separate assets, but with no original PSD/layered files available, direct AI application currently gives the most polished visual result. Treat AI direct overlay as the main path, and modularization as a slower secondary effort.

## Key Files

- Custom art:
  - `C:\Users\leric\Downloads\irel1.jpg`
- Prepared 5:7-ish art canvas:
  - `prepared\irel1_card_canvas_745x1040.png`
- Official flattened Irelia Fervent reference:
  - `reference_irelia_fervent_card.webp`
- Best direct AI batch folder:
  - `ai_direct_final_batch\`
- Contact sheet for direct batch:
  - `final_cards\ai_direct_final_batch_contact.jpg`
- Current direct-batch script:
  - `gemini_direct_final_card_batch.py`
- Useful card-maker fonts downloaded from fan site:
  - `maker_fonts\`
- Fan-maker transparent template assets:
  - `template_champion_calm.png`
  - `template_champion_body.png`
  - `template_champion_chaos.png`
  - `template_champion_fury.png`
  - `template_champion_mind.png`
  - `template_champion_order.png`
  - `rare.png`

## What Worked Best

Direct Gemini final-card generation worked best visually.

Best current approach:

```text
Use image 1 as the exact custom art.
Use image 2 as the official Irelia Fervent reference.
Apply the full official-looking overlay directly to image 1.
Preserve the custom art.
Match the official overlay style, frame, green banner, stat widgets, rules panel, footer, and card proportions.
Generate many variants.
```

This gives the most coherent overlay polish and avoids matte/keying artifacts.

## Critical Prompt Requirements

Future direct Gemini prompts should enforce:

- Exact `5:7` card aspect ratio.
- Match the official reference proportions, not just "portrait".
- No tall/narrow phone-card drift.
- Preserve custom artwork from `irel1.jpg` / `prepared\irel1_card_canvas_745x1040.png`.
- Do not replace the custom art with the official reference art.
- Apply official-looking Riftbound/Irelia Fervent overlay directly.
- Keep text printed-card sharp.
- No softened, smeared, painterly, fake, or pseudo text.
- Batch generate several outputs, ideally 8-20 attempts.

Recommended output framing language:

```text
The final image must be exactly 5:7 aspect ratio, matching the official reference card proportions.
Do not output a taller/narrower portrait crop.
Compose the UI as a standard trading card canvas, not a phone wallpaper or poster.
All typography must be crisp, high-resolution, printed-card sharp, and readable at native size.
```

## Exact Card Text

Use this text when prompting or restamping:

```text
Top-left cost: 5
Top-right might: 4
Type strip: CHAMPION UNIT • IRELIA • IONIA
Name: Irelia
Subtitle: FERVENT
Rules: DEFLECT (Opponents must pay [rainbow rune icon] to choose me with a spell or ability.) When you choose or ready me, give me +1 [shield icon] this turn.
Flavor: "Everyone has a purpose."
Footer: SFD • 225*/221     Bo Chen     ©2025 RGI
```

## What Did Not Work Well

### Manual Pillow Overlay Recreation

File:

- `make_card_overlay.py`

Result: too approximate. User rejected because it did not look close enough to the official overlay.

Do not continue with hand-drawn approximations unless making targeted measured refinements.

### Pixel Extraction From Flattened Official Card

Files/scripts:

- `extract_official_overlay.py`
- `final_cards\irelia_official_overlay_extracted_v*.png`

Problem: captures official UI/text, but drags chunks of original official artwork because source is flattened.

### Chroma/White/Black Overlay Extraction

Files/scripts:

- `gemini_extract_overlay.py`
- `gemini_extract_overlay_round2.py`
- `key_chroma_overlay.py`
- `key_white_overlay_and_restamp.py`
- `merge_bw_overlays.py`
- `ai_overlay_attempts_chroma\`
- `ai_overlay_bw\`

Problem: AI-generated mattes are not reliably clean or aligned. White matte leaves gray haze. Black and white generated in separate calls do not align, causing double borders and ghosting when merged.

Important lesson:

Separate AI calls cannot be assumed pixel-aligned. Do not merge separately generated white/black matte overlays unless they are produced in one single output with identical geometry.

### Fan Card Maker Template

Useful but not exact.

Assets:

- `template_champion_calm.png`
- `rare.png`

Problem: template is clean alpha, but not the exact official Irelia Fervent showcase overlay. Text rendering and layout look fan-made/rough.

Use fan template assets only as fallback components or for modular-kit experiments, not as the main final-card method.

## Modularization Strategy

The user still likes the idea of a modular overlay kit, but it should be built gradually.

Do not try to recreate the full official overlay in one leap. Instead, build components over time:

- gold frame and corner ornaments
- top-left cost medallion
- top-right might box
- black type strip
- green nameplate
- dark rules panel
- flavor strip
- footer
- rarity gem
- bottom-right green icon
- rainbow rune icon
- shield icon
- font choices

Use the official reference for measurement and the fan template/AI outputs for visual hints. Replace AI-rendered pieces with clean deterministic pieces only when they are good enough.

Long-term ideal:

1. AI applies/polishes full card overlay for visual cohesion.
2. Deterministic script restamps exact text/icons where AI fails.
3. Over time, more UI parts become modular clean assets.
4. Eventually AI is used mostly for art/finish, while the overlay becomes controlled.

## Best Current Script To Continue From

Use:

```powershell
python gemini_direct_final_card_batch.py
```

Then inspect:

```text
ai_direct_final_batch\
final_cards\ai_direct_final_batch_contact.jpg
```

Before running another batch, update the prompt in `gemini_direct_final_card_batch.py` to strongly enforce exact `5:7` aspect ratio and official reference proportions.

## Practical Next Step

For the next run:

1. Modify `gemini_direct_final_card_batch.py`.
2. Enforce exact `5:7` ratio.
3. Generate 8-20 variants.
4. Make a contact sheet.
5. Select the best coherent card.
6. Only then consider restamping bad text/footer/icons.

Do not spend more time on black/white matte merge unless both mattes are generated as a single aligned paired output.
