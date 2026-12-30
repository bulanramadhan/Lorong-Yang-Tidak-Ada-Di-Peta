# Character Production Plan

**Project:** Lorong Yang Tidak Ada Di Peta  
**Status:** PIPELINE IMPLEMENTED — Colab runtime and visual review pending  
**Priority:** Character production before detailed location production  
**Style target:** Stylized semi-realistic 3D, cinematic animated horror

## 1. Production order

1. Retrieve the four canonical character sheets from Git LFS and verify their SHA-256 values against `assets/manifest.json`.
2. Inspect each sheet at full resolution. Record front/side/back views, proportions, face, hair, clothing, footwear, accessories, palette, and any ambiguous details. Do not infer unseen details as canon.
3. Approve a model sheet / turnaround specification for each character.
4. Build one benchmark character to the agreed quality bar; review silhouette, likeness, materials, deformation, and render consistency.
5. Lock the reusable modeling, shading, rigging, and export conventions.
6. Apply the approved pipeline to the remaining three characters.
7. Create facial expression controls and body animation tests.
8. Integrate approved characters into location and shot production.

## 2. Canonical cast and story constraints

| Character | Canonical story traits | Continuity anchors |
|---|---|---|
| Clara | Brave, sarcastic, skeptical; acts quickly; dry, concise dialogue. | Taps the steering wheel/table with her thumb when thinking or anxious. |
| Xandria | Anxious, fearful, talkative; jokes/flirts as a defense; informal speech. | Voice pitch may crack slightly at the end of a nervous sentence; do not make him effortlessly fearless. |
| Nana | Calm, gentle, pattern-sensitive; wears a hijab. | Regulates/counts her breathing in three beats before speaking. Hijab is not her only identity marker. |
| Kira | Quiet, thoughtful, guarded; carries guilt about Ratri. | Touches Ratri's photograph in her pocket before important decisions. |

These are story-level facts, not a substitute for visual inspection of the character sheets. The character sheets remain the authority for appearance.

## 3. Detailed character modeling specification

The character-by-character modeling brief, confirmed visual anchors, construction breakdowns, required review views, and REF-to-APPROVED acceptance gates are maintained in [`character-modeling-spec.md`](character-modeling-spec.md). It explicitly separates canonical details from unresolved design decisions and blocking placeholders.

## 4. Modeling requirements

- Preserve each character's recognizable silhouette, face shape, proportions, hairstyle/head covering, clothing layers, footwear, and accessories from the approved sheet.
- Build clean, animation-ready topology with deformation-aware edge flow around shoulders, elbows, wrists, hips, knees, ankles, neck, jaw, and eyelids.
- Separate meshes/material slots where practical for clothing, skin, hair, eyes, footwear, and accessories.
- Use physically based materials with restrained stylization; avoid plastic-looking skin and excessively glossy fabric.
- Keep facial proportions and identifying marks stable across all expressions and camera angles.
- Create a neutral A-pose or T-pose only if it does not distort the approved design; record the selected rigging pose.
- Do not invent tattoos, jewelry, logos, scars, exact garment construction, or hidden/back-side details not supported by the reference or explicit approval.
- Do not add horror wounds, supernatural transformations, or alternate costumes to the base model. Those belong to separately approved shot/variant assets.

## 5. Rig and animation requirements

**Body rig:** root, pelvis, spine, chest, neck, head, clavicles, arms, hands, fingers, legs, feet, and IK/FK controls as appropriate.

**Face rig:** brows, eyelids, eye aim, cheeks, jaw, lips/mouth shapes, and expression controls suitable for dialogue and fear reactions. A blendshape/shape-key workflow is acceptable if naming and export are documented.

**Minimum motion tests:** neutral idle, breathing, blink, head turn, look-at, walk cycle, run cycle, hand gesture, and a short fear reaction. Character-specific micro-behaviors must be testable without replacing general acting.

## 6. Benchmark acceptance gate

A character is not production-approved until all of these are evidenced:

- [ ] Full-resolution reference sheet inspected and review notes recorded.
- [ ] Front, side, and back appearance approved; unknown views explicitly marked.
- [ ] Face and silhouette match the approved reference.
- [ ] Materials and colors pass neutral and cinematic lighting checks.
- [ ] Topology and deformation pass body movement tests.
- [ ] Facial controls pass expression and dialogue tests.
- [ ] Export/re-import test preserves materials, armature, actions, and scale.
- [ ] Asset manifest contains stable ID, source reference, version, checksums, and review status.
- [ ] Human visual approval recorded.

A workspace file, base mesh, or successful export alone does not satisfy this gate.

## 7. Asset IDs and deliverables

| Character | Character ID | Canonical reference | Planned model asset ID |
|---|---|---|---|
| Clara | CHAR-CLARA | `assets/character-sheet-clara.png` | CHR3D-CLARA-001 |
| Xandria | CHAR-XANDRIA | `assets/character-sheet-xandria.png` | CHR3D-XANDRIA-001 |
| Nana | CHAR-NANA | `assets/character-sheet-nana.png` | CHR3D-NANA-001 |
| Kira | CHAR-KIRA | `assets/character-sheet-kira.png` | CHR3D-KIRA-001 |

Planned deliverables per approved character: editable Blender source, interchange export (glTF/GLB where compatible), texture/material package, rig, expression/action test set, turntable renders, validation report, and checksums. Large binaries belong in configured artifact storage or an explicitly approved LFS path, not ordinary Git history.

## 8. Current blockers and honest status

The repository confirms four canonical PNG paths and their LFS pointer OIDs/sizes. The current GitHub file connector returns pointer text rather than the binary images. Therefore the sheets have not been visually inspected in this work session. Do not generate final likeness models from filenames or story descriptions alone.

The implementation batch now pins Blender 4.0.2 (instead of relying on the variable Ubuntu apt Blender version), caches the official archive in Drive, preserves each run in a unique output folder, verifies LFS objects, validates .blend/GLB/PNG signatures, records checksums, persists the full console log and complete per-stage Blender logs to Drive, and creates a ZIP backup containing all logs. The generator now emits six review views per character (front, side, back, three-quarter, face close-up, and signature-accessory close-up), alongside the lineup. The runner creates a full canonical-sheet versus uncropped front-render comparison board per character, validates every expected image, Blender source, GLB export, and report before creating checksums and the Drive ZIP backup. A Blender-independent static audit is available at `scripts/characters/audit_character_pipeline.py`. These are code-level capabilities only; Colab execution and visual review remain pending.

## 9. Relationship to location production

Detailed environment production is intentionally sequenced after the character benchmark. The existing location branch/work is not discarded; it remains separate and must be reconciled against current `develop` before integration. Character and location pipelines should share the same visual style, scale convention, lighting/render profile, asset registry, and approval policy.


## 10. First procedural prototype pass

A first-pass Blender generator is available at `scripts/characters/build_character_prototypes.py`; a follow-on blocking rig builder is available at `scripts/characters/build_character_rigs.py`. It creates separate character collections and GLB exports for all four cast members, with a shared editable Blender scene. It includes initial silhouettes, neutral facial features, costume blocks, and the documented signature accessories (Clara's loose tie/backpack, Xandria's hoodie, Nana's hijab/long dress/crossbody bag/beads, and Kira's glasses/red hoodie motif/backpack).

Run after installing Blender and retrieving any required canonical reference binaries:

```bash
blender --background --python scripts/characters/build_character_prototypes.py -- \
  --output-dir production/characters/generated --render
```

The generated geometry, provisional Smart UV maps, and rig are explicitly a **prototype/blocking pass**. The rig stage creates a humanoid blocking skeleton with chest/clavicle, finger/thumb, and toe bones, normalized distance-based weights on mesh and converted curve accessories, three technical smoke actions (idle breathing, head turn, and limb-joint deformation), stored in NLA tracks for interchange export, and one rigged GLB per character. These weights are only an initial technical binding for disconnected blocking meshes; they require joint-deformation review and are not production skinning. The work does not yet include likeness-matched facial sculpting, clean production topology, facial blendshapes, detailed finger controls, IK/FK controls, corrective shapes, final acting animation, or visual approval. The script has been committed but has not been executed in Blender in this session; output files are therefore not claimed to exist yet. Compare every result with the original character sheets before promoting any model.


### Colab execution convention

The production workflow follows the repository's established two-part convention: run `scripts/characters/blender_character_prototypes.sh` from Termux; it manages the named Colab session, requires and verifies an NVIDIA Tesla T4 (no CPU fallback), checks Drive, and submits `scripts/characters/run_character_prototypes_colab.py`. The Colab-side Python runner mounts Drive, installs Blender if absent, checks the T4 again, clones this feature branch, and invokes the Blender-native generator `scripts/characters/build_character_prototypes.py`. No notebook and no single-file replacement runner are used.

From the repository root after updating the branch:

```bash
git pull --ff-only origin feature/character-pipeline-batch-completion
bash scripts/characters/blender_character_prototypes.sh
```
