# Implementation Roadmap

Status: NOT STARTED, IN PROGRESS, BLOCKED, DONE.

## Phase 0 — Repository foundation
- [x] Establish project purpose and scope.
- [x] Define initial modular architecture.
- [x] Add repository hygiene and media tracking rules.
- [x] Create initial canonical story bible and character continuity baseline.
- [x] Inventory media paths, record Git LFS pointer metadata, and create asset manifest.
- [ ] Pull LFS binaries, complete visual/audio inspection, probe video metadata, and confirm media-to-episode/scene mapping (runbook and script ready; execution pending).
- [x] Apply screenplay continuity corrections and record editorial decisions (see story audit).
- [ ] Decide final providers, platform, and output profiles.
- [ ] Define contribution and release conventions.

## Phase 1 — Backend foundation
- [ ] Select backend framework and runtime.
- [ ] Define typed models for projects, stories, episodes, scenes, shots, prompts, assets, jobs, and approvals.
- [ ] Implement project/story/scene APIs.
- [ ] Implement asset registry and storage abstraction.
- [ ] Implement job lifecycle, retries, cancellation, and checkpoints.
- [ ] Add structured logs and health/status endpoints.
- [ ] Add unit and integration tests.

## Phase 2 — Creative pre-production
- [x] Establish initial story bible and character canon (draft; see audit findings).
- [x] Apply identified screenplay continuity corrections; exact elapsed-hour timeline and final editorial approval remain pending.
- [x] Define initial audio voice bible, sound palette, and Gemini handoff prompt.
- [x] Create episode-level audio cue sheet and audio delivery manifest template.
- [x] Define character-first production order and canonical 3D character acceptance gates.
- [x] Add machine-readable 3D character production manifest for Clara, Xandria, Nana, and Kira.
- [x] Add Blender reference-workspace preparation script (requires actual Git LFS binaries).
- [x] Add procedural first-pass Blender character prototype generator for all four cast members (execution and visual review pending).
- [x] Pin the Colab Blender runtime to 4.0.2 and cache its official archive in Drive.
- [x] Add per-character review renders, output signature checks, SHA-256 reports, unique run folders, and ZIP backups.
- [x] Add a Blender-independent static audit for Python syntax, manifests, LFS metadata, and the runner output contract (execution pending).
- [x] Add detailed reference-driven modeling briefs for Clara, Xandria, Nana, and Kira, including per-character construction notes, unresolved-detail rules, required review views, and REF-to-APPROVED production gates.
- [x] Add deterministic blocking UV unwraps, curve-accessory skin binding, normalized vertex weights, and a humanoid armature stage, distance-weighted mesh binding, technical idle/head-turn smoke actions, and per-character rigged GLB exports (deformation review pending).
- [ ] Retrieve and visually inspect all four canonical character sheets.
- [ ] Approve full visual turnarounds and resolve unseen/ambiguous design details.
- [ ] Inspect and correct blocking rig weights/joint deformations against the canonical references.
- [ ] Build and approve one production-quality 3D character benchmark.
- [ ] Complete remaining three character models to the same quality bar.
- [ ] Complete body rig, facial controls, deformation tests, and export round-trip tests.
- [ ] Complete line-by-line dialogue breakdown with stable audio IDs and approved pronunciation notes.
- [ ] Complete exact episode chronology and scene/shot breakdown.
- [ ] Complete visual media review and approve visual canon.
- [ ] Approve screenplay, voice references, and production direction.
- [ ] Define storyboard schema, prompt versioning, and human review gates.

## Phase 3 — AI provider integrations
- [ ] Text/story provider adapter.
- [ ] Image generation adapter.
- [ ] Video generation adapter.
- [ ] Text-to-speech and voice adapter (Gemini audio generation currently planned as an owner-operated step; no API integration assumed).
- [ ] Music and sound-effect adapters.
- [ ] Provider capability, cost, and quota tracking.

## Phase 4 — Production orchestration
- [ ] Dependency-aware generation graph.
- [ ] Concurrency and rate limiting.
- [ ] Retry and resume behavior.
- [ ] Character/location/style reference propagation.
- [ ] Asset review, selection, and revision history.
- [ ] Asset provenance and external storage adapter for large audio/video deliverables.

## Phase 5 — Editing and export
- [ ] Evaluate Raea compatibility with the selected Google Colab runtime and GPU.
- [ ] Define FFmpeg processing, mixing, and encoding profiles.
- [ ] Define Whisper transcription and subtitle workflow.
- [ ] Timeline and scene assembly model.
- [ ] Voice, dialogue, ambience, music, and subtitle tracks.
- [ ] Preview rendering and final render validation.
- [ ] Python-based Colab runner for reproducible setup, resume, render, and artifact backup (paired with the repository shell entry point; no notebook).

## Phase 6 — User interface and operations
- [ ] Production dashboard.
- [ ] Story and storyboard editor.
- [ ] Asset browser and review queue.
- [ ] Job monitor and failure diagnostics.
- [ ] Deployment and backup procedures.

## Phase 7 — Detailed location production
- [ ] Reconcile the earlier location blockout work against current `develop` before porting any code.
- [ ] Build detailed environments using the approved character visual style and scale.
- [ ] Create cinematic lighting, camera, and render profiles.
- [ ] Review all seven location assets and approve visual canon.

## Completion policy

A phase is DONE only after implementation, relevant automated tests, and documented evidence pass. Manual verification gaps must be listed separately. A prepared prompt, reference workspace, or successful file export is not evidence that a finished character model, rig, external audio generation, or final render has succeeded.


### Colab execution convention

The production workflow follows the repository's established two-part convention: run `scripts/characters/blender_character_prototypes.sh` from Termux; it manages the named Colab session, requires and verifies an NVIDIA Tesla T4 (no CPU fallback), checks Drive, and submits `scripts/characters/run_character_prototypes_colab.py`. The Colab-side Python runner mounts Drive, installs Blender if absent, checks the T4 again, clones this feature branch, and invokes the Blender-native generator `scripts/characters/build_character_prototypes.py`. No notebook and no single-file replacement runner are used.

From the repository root after updating the branch:

```bash
git pull --ff-only origin feature/character-pipeline-batch-completion
bash scripts/characters/blender_character_prototypes.sh
```
