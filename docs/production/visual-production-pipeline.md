# Visual Production Pipeline — Blender to Raea

**Status:** Architecture draft; runtime integration and visual approvals pending  
**Scope:** Reusable 3D characters, locations, props, shot composition, and final episode assembly.

## 1. Tool responsibilities

| Stage | Tool | Owns | Does not own |
|---|---|---|---|
| Canon and planning | This repository | Story, character sheets, shot IDs, continuity, approvals | Generated model truth without review |
| 3D asset authoring | Blender | Character/location/prop geometry, UVs, materials, rigging, animation, glTF export | Screenplay or story-rule changes |
| Scene composition | Raea (conditional) | Shot timing, camera composition, 2D/3D layers, frame rendering | Canonical model identity or source asset ownership |
| Audio preparation | Gemini handoff + approved audio masters | Dialogue/voice references, ambience, SFX deliveries | Unapproved dialogue rewrites |
| Finishing | FFmpeg | Muxing, delivery encoding, audio normalization, subtitle burn-in when requested | Replacing source masters |
| Transcription/subtitles | Whisper workflow (planned) | Transcription draft, timing, subtitle review | Editing canonical dialogue |

Raea remains a conditional renderer until the dedicated Colab GPU/Vulkan smoke test passes.

## 2. Asset lifecycle

`planned → proxy_not_approved → candidate → approved`

A rejected candidate becomes `rejected`; replaced assets become `deprecated`. Never skip review states.

Every asset must have:
- Stable ID (for example `CHR-CLARA-001`, `LOC-KIRA-HOUSE`, `PROP-RADIO-OLD-001`).
- Version and provenance/source references.
- Explicit scale policy: measured, provisional, or not applicable.
- Native Blender source and exported glTF path once created.
- Preview images and review decision.
- Continuity notes and known unresolved questions.

## 3. Blender project conventions

- Blender scene units: metric; 1 Blender unit = 1 meter for approved measured assets.
- Object names begin with stable asset IDs or role names; avoid default names such as `Cube.001`.
- Apply transforms before export; keep object origins intentional.
- Use named materials and texture files; avoid procedural-only materials unless the target renderer supports the exact node graph.
- Use glTF 2.0 for interchange. Test a round-trip import into a clean Blender file before marking an export valid.
- Keep source .blend files, textures, and exports in separate directories; do not commit generated binary renders or large models to ordinary Git.
- Use low-poly graybox geometry for layout review; replace only after camera axes and dimensions are approved.

## 4. Character pipeline

1. Use the canonical sheet as image reference and record its checksum.
2. Build a neutral base mesh and matching silhouette.
3. Approve front, side, back, and 3/4 turnarounds.
4. Add costume geometry, graphics, glasses, hijab, bags, shoes, and accessories.
5. Rig and test neutral pose, walk, turn, and facial expression shapes.
6. Export glTF and verify materials, skeleton, scale, and animation clips.
7. Review the imported asset in a neutral lighting setup against the source sheet.
8. Only then mark the asset approved.

Do not build four characters from one generic base and merely swap hair/clothes if that compromises their distinct proportions or silhouettes.

## 5. Location pipeline

1. Generate or model the graybox from the Location Visual Bible.
2. Confirm entrances, exits, windows, corridors, door positions, sightlines, and recurring landmarks.
3. Approve the top-down plan and camera axes.
4. Replace proxy geometry with detailed architectural meshes and materials.
5. Create named lighting states where the same location changes across story beats.
6. Export a separate glTF per reusable location or logically independent set.
7. Review all recurring angles for spatial continuity.

For Kira's house, the interior floorplan is intentionally unresolved until the shot blocking is reviewed. The current procedural generator only provides an exterior massing proxy.

## 6. Shot-to-render mapping

Each shotlist row is the source for a render shot:
- `shot_id`: stable editorial/render identifier.
- `scene_id`: screenplay scene anchor.
- `location_asset_id`: reusable environment.
- `character_asset_ids`: visible character models.
- `prop_asset_ids`: story-critical props.
- `camera`: shot size, lens/framing, angle, movement, and target.
- `blocking`: character positions/actions and screen direction.
- `duration_seconds`: editorial estimate until animatic approval.
- `audio_cue_ids`: links to approved dialogue/SFX/ambience.
- `continuity_in` / `continuity_out`: state carried across cuts.

A Raea composition should reference these IDs rather than duplicating asset names or silently inventing a new character/location variant.

## 7. Delivery layout

Suggested generated-output layout (outside Git where binaries are large):

```text
production-output/
  assets/
    characters/<asset-id>/<version>/
    locations/<asset-id>/<version>/
    props/<asset-id>/<version>/
  episodes/
    E01/
      shots/<shot-id>/
      audio/
      previews/
      final/
  reports/
    asset-validation/
    render-validation/
```

Store source manifests, prompts, metadata, checksums, and small review documents in Git. Store large .blend, .glb, textures, audio, and rendered video in the configured persistent artifact storage with checksum manifests.

## 8. Production gates

- **Asset gate:** source reference, stable ID, version, preview, and owner approval.
- **Geometry gate:** scale, silhouette, dimensions, and spatial continuity reviewed.
- **Export gate:** glTF round-trip succeeds; materials and animation survive.
- **Renderer gate:** Raea Colab smoke test passes on the actual GPU/Vulkan runtime.
- **Shot gate:** shot IDs map to approved assets, camera/blocking, and audio cues.
- **Episode gate:** frame count, frame rate, dimensions, audio sync, subtitles, and output checksum pass validation.

A prepared script, prompt, or schema is not evidence that a model, scene, or final episode has been produced.
