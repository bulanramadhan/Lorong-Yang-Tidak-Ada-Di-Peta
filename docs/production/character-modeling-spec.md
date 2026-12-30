# Character Modeling Specification

**Project:** Lorong Yang Tidak Ada Di Peta  
**Pipeline stage:** Canonical-reference-driven character production  
**Visual target:** Stylized semi-realistic 3D, cinematic animated horror  
**Authority:** The four supplied canonical character sheets. This document records only confirmed identity cues and production constraints; it does not replace image inspection.

## 1. Non-negotiable reference rules

1. The canonical character sheet is the source of truth for visible appearance.
2. Do not infer unseen back views, shoe design, garment seams, logos, jewelry, body measurements, skin tone, eye color, or facial proportions.
3. Any feature not legible in the sheet must be marked `UNRESOLVED`, not silently designed as canon.
4. The current procedural geometry is a blocking proxy. Its dimensions, face, body proportions, and material values are not approved design decisions.
5. Keep the four characters distinguishable by their approved silhouette and signature costume/accessory cues, not by exaggerated stereotypes.
6. Horror styling belongs to lighting, acting, staging, and separately approved variants. Do not add injuries, supernatural mutations, or dirt/blood to the neutral base models.

## 2. Character-specific modeling briefs

### Clara — CHR3D-CLARA-001

**Confirmed visual anchors**
- Short black bob haircut.
- White shirt.
- Loose tie.
- Dark pants.
- Backpack.

**Modeling breakdown**
- Hair: build a recognizable short bob silhouette with a clean outer contour; separate cap, side masses, and fringe only where the reference supports those shapes.
- Shirt: create a fitted but natural shirt volume with a readable collar and front opening/placket only if visible in the sheet.
- Tie: keep it visibly loose rather than perfectly centered/formal; match its width, length, angle, and knot to the reference after inspection.
- Pants: dark trousers with a readable waist, crotch, knees, and ankle silhouette; do not invent pockets or decorative seams.
- Backpack: separate wearable asset with shoulder straps and body volume; match size, shape, and strap routing to the sheet.
- Preserve a practical, alert silhouette. Do not add extra jewelry or props.

**Review checklist**
- [ ] Bob length and fringe silhouette match the sheet.
- [ ] Shirt collar and fit match the sheet.
- [ ] Tie looseness, knot, and length match the sheet.
- [ ] Pants silhouette and hem match the sheet.
- [ ] Backpack shape, scale, and straps match the sheet.

### Xandria — CHR3D-XANDRIA-001

**Confirmed visual anchors**
- Messy black hair.
- Black graphic hoodie.
- Loose gray pants.

**Modeling breakdown**
- Hair: use an irregular, layered silhouette rather than a smooth generic cap; match the direction, volume, and length of the canonical hair.
- Hoodie: construct a hood, torso, sleeves, cuffs, and hem as readable garment forms. The chest graphic is an identity feature; reproduce only what is actually visible and legible in the supplied sheet. Do not substitute a new logo or invented text.
- Pants: loose gray trousers with visible volume around hips, thighs, knees, and lower legs. Avoid a slim-fit silhouette.
- Keep the overall silhouette relaxed and slightly oversized in accordance with the reference.
- Do not add a backpack, jewelry, or extra accessories unless the canonical sheet confirms them.

**Review checklist**
- [ ] Messy hair silhouette and volume match the sheet.
- [ ] Hoodie hood, shoulder drop, sleeve width, and hem match the sheet.
- [ ] Chest graphic is copied from the reference, not invented.
- [ ] Pants read as loose gray trousers from front and side.
- [ ] No unreferenced accessories were introduced.

### Nana — CHR3D-NANA-001

**Confirmed visual anchors**
- White hijab.
- Black outerwear.
- Long white dress.
- Crossbody bag.
- Prayer beads.

**Modeling breakdown**
- Hijab: model a continuous, believable cloth silhouette around the head and neck, with drape and folds guided by the sheet. Keep the face opening and coverage faithful to the reference.
- Outerwear: separate black outer layer with the correct length, opening, sleeve shape, and overlap over the dress.
- Dress: long white garment with a modest continuous silhouette. The hem and volume must follow the reference rather than a generic cone.
- Crossbody bag: separate prop with a clearly readable strap path, body, flap/closure only if visible, and correct resting position.
- Prayer beads: a connected strand with bead spacing and loop size based on the sheet; do not use a random floating cluster.
- Avoid treating the hijab as the character's only identity feature; maintain the full costume and calm, grounded silhouette.

**Review checklist**
- [ ] Hijab face opening, coverage, drape, and folds match the sheet.
- [ ] Outerwear silhouette and length match the sheet.
- [ ] Dress length, volume, and hem match the sheet.
- [ ] Crossbody strap path and bag placement match the sheet.
- [ ] Bead strand shape and placement match the sheet.

### Kira — CHR3D-KIRA-001

**Confirmed visual anchors**
- Black hair.
- Glasses.
- Black hoodie with a red graphic.
- Black pants.
- Backpack.

**Modeling breakdown**
- Hair: reproduce the canonical black hairstyle and silhouette; do not assume it matches Xandria's messy hairstyle.
- Glasses: build a complete wearable frame with two lenses/rims, bridge, and side arms. Match frame proportions and position to the face in the sheet.
- Hoodie: black hooded garment with sleeves, cuffs, hem, and a red chest graphic. The graphic must be reference-derived; do not create a replacement logo or text.
- Pants: black trousers with the reference's fit and leg silhouette.
- Backpack: separate prop with straps and body volume; match its scale and placement.
- Glasses must remain readable in front and three-quarter renders without intersecting the face.

**Review checklist**
- [ ] Hairstyle matches Kira's own reference, not another character's.
- [ ] Glasses shape, thickness, bridge, and position match the sheet.
- [ ] Hoodie silhouette and red graphic match the sheet.
- [ ] Pants fit and silhouette match the sheet.
- [ ] Backpack shape, straps, and placement match the sheet.

## 3. Shared geometry and topology requirements

### Body
- Establish consistent scene scale and documented character height only after measuring the canonical sheets or receiving approved dimensions.
- Build a clean neutral base body with deformation-aware edge flow at shoulders, elbows, wrists, hips, knees, ankles, neck, jaw, and eyelids.
- Use separate garment meshes with enough clearance to avoid visible body intersections.
- Hands need readable palms and separated fingers for close and medium shots.
- Feet must fit the approved footwear; do not finalize footwear from a silhouette-only or obscured reference.

### Head and face
- Establish head silhouette, jaw, cheek volume, nose, ears, eyes, eyelids, brows, and mouth from the reference.
- Avoid the current generic placeholder face as a final asset.
- Preserve asymmetry only when it is visible in the source.
- Provide sufficient geometry for close-up acting; facial controls are a separate acceptance gate.

### Clothing and accessories
- Model garments as garments, not only colored primitive blocks. Include thickness, hems, cuffs, collars, folds, and seams where visible.
- Keep straps, bags, glasses, beads, and other props as named objects or collections so they can be adjusted independently.
- Use material slots for skin, hair, fabric, footwear, glasses/hardware, and accessories.
- Keep shader values physically plausible and restrained; color values must be sampled from the canonical sheets under a documented color-management setup.

## 4. Required review views per character

Each character review package must include:
1. Front orthographic full-body.
2. Side orthographic full-body.
3. Back orthographic full-body (only approved details; unresolved areas remain flagged).
4. Front three-quarter portrait.
5. Face close-up.
6. Signature-accessory close-up.
6. Accessory close-ups for signature items.
7. Neutral studio render and cinematic low-key render.
8. Reference/model comparison sheet with matching framing and scale.

Every image must include character ID, model version, Blender version, render profile, and review status in its metadata or companion JSON.

## 5. Production asset stages

| Stage | Required deliverable | Exit condition |
|---|---|---|
| REF | Verified canonical PNG and reference report | SHA-256 matches asset manifest; sheet visually inspected |
| BLOCK | Full-body silhouette and costume blocking | All signature cues present; proportions not yet final |
| HIGH | Refined sculpt/mesh and garment/accessory detail | Front/side/three-quarter match reviewed |
| RETOPO | Clean production topology and UVs | Deformation loops and UV checks pass |
| LOOK | Approved materials and texture maps | Palette and shader review pass |
| RIG | Body rig, skin weights, facial controls | Body and face deformation tests pass |
| ANIM | Character action and expression test set | Idle, blink, walk, run, gesture, fear/dialogue tests pass |
| EXPORT | Blender source and interchange package | Export/re-import preserves scale, materials, rig, and actions |
| APPROVED | Signed review record and checksums | Human approval explicitly recorded |

## 6. Current implementation boundary

The existing Blender generator creates a procedural blocking pass and per-character GLB/render outputs. It is useful for testing the production pipeline and checking broad costume differentiation. It does **not** satisfy HIGH, RETOPO, LOOK, RIG, ANIM, EXPORT, or APPROVED. The generated placeholder measurements, face, and colors must not be treated as canon.

The next detailed modeling work is to use the actual canonical PNGs to create measured front/side proportion guides and reference-derived material palettes, then refine Clara as the benchmark character before applying the approved construction standard to Xandria, Nana, and Kira.


## 11. Blocking rig implementation status

The implementation batch now includes `scripts/characters/build_character_rigs.py`. It creates a shared neutral humanoid armature template for each cast member, binds the current blocking mesh objects using smooth inverse-distance weights to nearby bone segments, authors technical idle-breathing and head-turn smoke actions, and exports a rigged blocking GLB per character. The Colab runner validates all four rigged GLB signatures and stores the rigging report in the run archive.

This is deliberately a **technical blocking rig**, not a production rig. Because the current model is made of separate primitive mesh objects, distance-based weights are only a first pass; shoulder, elbow, wrist, hip, knee, neck, and garment deformation must be reviewed and corrected after Blender execution. Facial controls, finger controls, IK/FK, corrective shapes, final animation, and approval remain open gates.


## 12. Expanded geometry and interchange review batch

The blocking generator now adds separate tailored garment shells over the neutral anatomy: shirt torso and sleeves for Clara; hoodie torso, sleeves, and hood collar shells for Xandria and Kira; loose trouser-leg shells for the trouser-wearing characters; and a flared long-dress shell for Nana. Hands include simple separated finger and thumb blockouts. Clara's backpack straps receive edge guides, Nana's prayer beads have a connecting strand, and Kira's glasses include side temples as well as rims and bridge.

These are structured geometry passes, not final cloth simulation or production topology. Kira's exact hairstyle is intentionally left as a neutral cap placeholder until the canonical sheet is inspected; Xandria's messy hair silhouette remains distinct. Unconfirmed footwear and accessory palette values are explicitly marked provisional rather than canon.

The review set now includes six images per character: front, side, back, three-quarter, face, and signature accessory. review-metadata.json records Blender/model version, render engine, resolution, color-management transform, review state, and image paths. Rig smoke actions are stored in NLA tracks and the runner inspects the rigged GLB JSON chunk for skins and all three animation clips before accepting the output.


## 13. UV and expanded blocking skeleton

Every mesh object in each character collection now receives a deterministic Smart UV Project unwrap with a named UVMap. This provides a usable interchange baseline for material/texture authoring, but seams, texel density, overlaps, and texture painting still require review. The blocking skeleton now includes pelvis/spine/chest/neck/head, clavicles, upper/lower arms, hands, simple finger/thumb chains, thighs, shins, feet, and toe bones. It remains a provisional hierarchy with distance-based weights; no production deformation approval is implied.


## 14. Canonical reference comparison artifacts

The Colab runner now creates one comparison board per character by placing the complete canonical sheet beside the uncropped generated front render. It does not assume or crop individual views from the reference sheet. The comparison filename and pending human-review state are written into review-metadata.json and are included in the run checksum/Drive backup. These boards are intended for a human to inspect likeness and silhouette; they do not automatically approve a character.


## 15. Accessory binding and weight integrity

Before rig weighting, curve-based details (straps, drawstrings, bead strand, mouth/seam guides, and glasses components) are converted to meshes so they can receive armature modifiers and vertex groups. Every mesh vertex is assigned to its three nearest bone segments using normalized inverse-distance weights; the rig report records minimum and maximum per-vertex weight sums, and the Colab validator requires both to be approximately 1.0. The runner also checks that curve accessories were converted and that the two named smoke clips are present in each rigged GLB. These are structural checks only; they do not replace deformation inspection.


## 16. Limb-joint smoke animation

Each blocking rig now contains a third technical NLA clip that samples a left shoulder raise, left elbow bend, right hip movement, and right knee bend. It is intended to expose gross weighting/intersection problems at the first Blender review. It is not a walk cycle, final performance, or approved range-of-motion test.


## 17. Persistent execution log

The Colab runner mirrors standard output and standard error to the live session and a per-run pipeline.log in the Drive output folder. On successful completion, the final log is appended to the ZIP backup as pipeline.log. Failed runs retain the partial log in their unique Drive run folder for diagnosis.


## 18. Full Blender stage logs

In addition to pipeline.log, the runner saves the complete stdout/stderr capture for the reference workspace, character generator, and rigging stages as reference-workspace.log, character-generator.log, and character-rigging.log. Console output remains tail-limited for readability, while the full files are checksummed and included in the Drive ZIP backup.
