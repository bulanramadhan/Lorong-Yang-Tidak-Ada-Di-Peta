# Canonical Character Modeling Briefs — Semi-3D

**Status:** Modeling specification draft; no 3D character model is approved.  
**Visual target:** Stylized semi-realistic 3D, cinematic animated-film finish, realistic but stylized faces.  
**Authority:** Owner-supplied four-character sheet in the current project conversation. The repository's character sheet files remain the canonical source images.

## Global model rules

1. Match each character sheet exactly before adding cinematic polish. No redesign, beautification, age shift, costume substitution, or silhouette drift.
2. Create one neutral A-pose/T-pose model and a 360-degree turnaround before facial expressions, hair simulation, cloth simulation, or animation.
3. Preserve body proportions, face shape, hairstyle/hijab, glasses, outfit silhouette, graphic placement, shoes, and accessories.
4. Keep hair, clothing, and accessories as separate controllable meshes where practical. Logos/hoodie graphics should be texture/decal assets, not invented ornaments.
5. Use physically plausible materials with restrained roughness variation. Avoid plastic skin, oversized anime eyes, chibi proportions, or hyperreal pores.
6. Create expression shapes only after the neutral model is approved. Do not let expressions alter identity.
7. Record model version, source-sheet hash, Blender version, units, scale, rig version, and approval state in the asset manifest.
8. Export glTF 2.0 with named meshes, materials, armature, and animation clips. Test round-trip import before approving.

## Clara — CHR-CLARA-001

- Female, 17–18; 165 cm; athletic build.
- Short, layered, slightly tousled dark hair; youthful face.
- White collared shirt, dark striped tie, dark loose trousers, sneakers.
- Dark backpack with visible straps; small camera/strap accessories shown on the sheet.
- Preserve tomboy/athletic silhouette and the sheet's facial proportions.
- Expression set: playful/sarcastic, stern, angry, calm, startled, sad.
- Do not lengthen hair, feminize the outfit, remove the tie/backpack, or change trouser silhouette.

## Xandria — CHR-XANDRIA-001

- Male, 17–19; 178 cm; 63 kg.
- Short messy black hair; slim youthful build.
- Black oversized hoodie with the distinctive pale ornate front/back graphic; loose light-grey jeans; sneakers.
- The front graphic and back graphic are separate, placement-sensitive visual assets.
- Expression set: teasing/comedic, smug, anxious, panic/fear, melancholy.
- Preserve the hoodie volume and wide trouser silhouette; do not replace the graphic with arbitrary text or a new logo.

## Nana — CHR-NANA-001

- Female; hijab wearer; gentle, calm expression.
- White hijab framing the face; black long outer garment; white layered dress/skirt visible beneath; white shoes.
- Small shoulder bag and tasbih as shown on the sheet.
- Preserve the hijab wrap, face opening, long modest silhouette, black/white palette, and soft proportions.
- Expression set: gentle smile, reassuring, attentive, worried, startled, quietly sad.
- Do not expose hair, change hijab color, shorten the outfit, or turn the tasbih into oversized decoration.

## Kira — CHR-KIRA-001

- Male, 17; 178 cm.
- Dark tousled hair, thin rectangular glasses, slim build.
- Black oversized hoodie with red chest graphic and distinct illustrated back print; very loose dark trousers; dark sneakers.
- Preserve glasses shape/scale and the separate front/back hoodie graphics.
- Expression set: quiet/neutral, thoughtful, uneasy, startled, frightened, quietly emotional.
- Do not remove glasses, merge the hoodie graphics, narrow the trousers, or redesign the shoes.

## Required deliverables per character

- Neutral model, front/side/back turnaround, 3/4 beauty render.
- Face close-up and five approved expression samples.
- Costume detail renders for graphics, shoes, bags, and accessories.
- Skeleton/rig preview, neutral pose, and simple walk/turn test.
- glTF export and round-trip import screenshot.
- Source sheet and model version recorded in `production/visual/manifest.template.json`.

## Approval gate

A character is not production-ready until the owner has compared front, side, back, face, proportions, costume details, and expression renders against the canonical sheet. A prompt or modeling brief is not evidence that a 3D model exists.
