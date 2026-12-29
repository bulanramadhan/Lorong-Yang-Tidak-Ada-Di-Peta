# Storyboard and Shot Specification

**Status:** Initial production template; story/shot breakdown pending  
**Version:** 1.0  
**Applies to:** Prolog and Episodes 1–12  
**Depends on:** `docs/story-bible.md`, `docs/production/semi-3d-visual-bible.md`, canonical character sheets.

## 1. Purpose

This specification defines the minimum information required to plan, generate, review, and reproduce a storyboard frame or video shot. It is a production contract, not a rewrite of the screenplay. Screenplay events and dialogue remain authoritative.

A shot is approved only when its story beat, staging, character identity, continuity, and technical output are all reviewable.

## 2. Identifier convention

Use stable IDs:
- Episode: `PROLOGUE`, `E01` … `E12`.
- Scene: `E01-SC001`, `E01-SC002` …
- Shot: `E01-SC001-SH001`, `E01-SC001-SH002` …

Never recycle an ID after deleting a shot. Mark it `cancelled` and create a new ID if the shot is replaced materially. IDs are independent of edit order and filenames.

## 3. Required shot fields

| Field | Requirement |
|---|---|
| `shot_id` | Stable unique ID |
| `episode_id` | Prologue or E01–E12 |
| `scene_id` | Stable scene ID |
| `screenplay_anchor` | Exact heading/action/dialogue anchor; do not paraphrase dialogue |
| `story_beat` | What changes in this shot |
| `characters` | Canonical character IDs visible or audible |
| `location` | Canonical location name and state |
| `time_and_weather` | Story time, lighting conditions, weather |
| `shot_size` | Establishing, wide, medium, close-up, extreme close-up, insert |
| `camera` | Angle, lens intent, movement, screen direction |
| `blocking` | Character positions, movement, eyelines, hands |
| `performance` | Emotion and observable behavior; use Story Bible micro-habits |
| `props_and_continuity` | Prop IDs, hand, side, state before/after |
| `visual_prompt` | Generation prompt after all factual fields are locked |
| `negative_prompt` | Identity, story, composition, and rendering exclusions |
| `audio_refs` | Dialogue IDs, ambience/SFX cue IDs when assigned |
| `duration_seconds` | Planned shot duration; may remain null during boards |
| `aspect_ratio` | Default 16:9 unless delivery format requires another |
| `status` | `planned`, `prompt_ready`, `generated`, `review`, `approved`, `rejected`, `cancelled` |
| `review_notes` | Specific acceptance/rejection reasons |

## 4. Scene continuity rules

- Every shot must cite a screenplay anchor. Do not invent events to fill visual gaps.
- Preserve the script's hook/transitions in second-person audience framing and scene blocking in third person. Do not visualize audience-facing “kamu” as an extra character unless the screenplay explicitly establishes a visible POV.
- A/B choices are engagement prompts, not alternate canonical story branches. Do not create alternate continuity versions for comments.
- Track time, weather, light direction, location state, costume state, injuries, wetness, dirt, and carried props between adjacent shots.
- For the Ratri photo, explicitly record whether it is in Kira's pocket, on the inner threshold, or beside the radio. Follow the canonical Episode 8–12 continuity; never teleport it.
- Three knocks must be represented as exactly three distinct single impacts with intentional pauses where the screenplay specifies them. Do not create a four-knock rhythm.
- Respect the world rules in the Story Bible. Do not visually stage a character speaking or repeating a name where the canon requires silence.
- KRL video references are global style references only, not story footage or evidence of scene geography.

## 5. Character identity requirements

Every shot containing Clara, Xandria, Nana, or Kira must list the canonical character ID and use the approved character sheet as a visual reference input. Text-only prompting is insufficient when a reference image can be attached.

- Clara: short dark bob, white shirt, loose patterned tie, dark trousers, dark backpack, light sneakers; 165 cm athletic build.
- Xandria: messy dark hair, black oversized hoodie with pale ornamental graphic, loose light-gray wide-leg jeans, light sneakers; 178 cm slim build.
- Nana: white hijab, black outer garment, long white layered dress, light footwear, shoulder bag, tasbih. Do not invent height.
- Kira: dark layered hair, thin dark-framed glasses, black hoodie with red graphic, black trousers, backpack, sneakers; 178 cm slim build.

Do not infer a missing character from a generic archetype. A failed identity match must be rejected, not added to the canon.

## 6. Camera and image-generation policy

- Use neutral model-sheet lighting for turnarounds and identity approval.
- Use motivated cinematic lighting for story frames, while retaining facial and costume readability.
- Use one principal visual action per shot. Split complex action into multiple shots rather than asking a generator to depict several sequential moments in one still.
- Avoid text in generated frames unless the shot specifically requires readable diegetic text. Add titles, captions, subtitles, and UI overlays in post-production.
- Do not rely on generated lettering for rules, signs, labels, or dialogue. Specify exact text separately for post-production.
- Do not generate a final scene frame until the character model references used in that frame have passed approval.

## 7. Review gates

### Gate A — Story correctness
- [ ] Screenplay anchor exists and is exact.
- [ ] No new event, dialogue, rule, or character motivation has been introduced.
- [ ] World-rule and chronology constraints are respected.

### Gate B — Character and continuity
- [ ] Character identity matches the canonical sheet.
- [ ] Hair/hijab, face, proportions, costume, graphics, and accessories are stable.
- [ ] Blocking, props, hands, eyelines, weather, and costume state match adjacent shots.

### Gate C — Cinematic and technical
- [ ] Semi-realistic 3D target is achieved.
- [ ] Faces and identifying costume details remain readable.
- [ ] Framing, aspect ratio, focus, and exposure are suitable for intended delivery.
- [ ] No malformed anatomy, duplicate limbs, accidental text, or unwanted objects.

### Gate D — Approval
- [ ] Reviewer notes are resolved.
- [ ] Approved source image/model reference and prompt version are recorded.
- [ ] Output file and checksum are recorded in the asset manifest before production use.

## 8. Generation status semantics

- `planned`: shot exists in breakdown; no prompt is ready.
- `prompt_ready`: required factual fields and prompt have been reviewed.
- `generated`: one or more candidate outputs exist; not approved.
- `review`: candidates are awaiting human review.
- `approved`: explicit human approval; eligible for downstream assembly.
- `rejected`: candidate failed a documented gate.
- `cancelled`: shot intentionally removed from production.

A prompt, generated candidate, or automated score is never equivalent to human approval.
