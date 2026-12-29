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
- [ ] Complete line-by-line dialogue breakdown with stable audio IDs and approved pronunciation notes.
- [ ] Complete exact episode chronology and scene/shot breakdown.
- [x] Define semi-3D visual direction and canonical character locks from the owner-supplied four-character sheet (see `docs/production/semi-3d-visual-bible.md` and `prompts/visual/character-consistency.md`).
- [ ] Complete binary visual media audit and approve final 3D character models/visual canon; turnarounds and model approval remain pending.
- [ ] Approve screenplay, voice references, and production direction.
- [x] Define initial storyboard shot specification, JSON schema, reusable scene prompt template, and human review gates (see `docs/production/storyboard-shot-spec.md`, `schemas/storyboard-shot.schema.json`, and `prompts/visual/scene-shot-template.md`).
- [x] Define visual prompt versioning, candidate traceability, and approval manifest (see `prompts/visual/prompt-versioning.md` and `production/visual/manifest.template.json`).
- [x] Draft episode-by-episode shotlists for the Prologue and Episodes 1–12 (see `docs/production/shotlists/`).
- [ ] Review screenplay anchors line-by-line, resolve any timing/continuity issues in animatic, and obtain owner approval before generating final scenes.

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
- [x] Audit Raea's upstream engine, Linux target, GPU/Vulkan requirements, release ABI, and license boundary (see `docs/production/raea-compatibility-audit.md`).
- [x] Prepare a pinned Raea v0.2.0 Colab smoke notebook and minimal 2D/3D test compositions (execution remains pending).
- [ ] Run the smoke notebook in the actual Colab GPU runtime; prove Vulkan, 3D still, MP4, and Drive persistence before approving Raea.
- [ ] Define FFmpeg processing, mixing, and encoding profiles.
- [ ] Define Whisper transcription and subtitle workflow.
- [ ] Timeline and scene assembly model.
- [ ] Voice, dialogue, ambience, music, and subtitle tracks.
- [ ] Preview rendering and final render validation.
- [ ] Colab notebook for reproducible setup, resume, render, and artifact backup.

## Phase 6 — User interface and operations
- [ ] Production dashboard.
- [ ] Story and storyboard editor.
- [ ] Asset browser and review queue.
- [ ] Job monitor and failure diagnostics.
- [ ] Deployment and backup procedures.

## Completion policy

A phase is DONE only after implementation, relevant automated tests, and documented evidence pass. Manual verification gaps must be listed separately. A prepared prompt or design document is not evidence that external audio generation, rendering, or device/runtime execution has succeeded.
