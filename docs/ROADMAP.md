# Implementation Roadmap

Status: `NOT STARTED`, `IN PROGRESS`, `BLOCKED`, `DONE`.

## Phase 0 — Repository foundation
- [x] Establish project purpose and scope.
- [x] Define initial modular architecture.
- [x] Add repository hygiene and media tracking rules.
- [x] Create initial canonical story bible and character continuity baseline.
- [x] Inventory media paths, record Git LFS pointer metadata, and create asset manifest.
- [ ] Pull LFS binaries, complete visual/audio inspection, probe video metadata, and confirm media-to-episode/scene mapping (runbook and script ready; execution pending).
- [x] Apply screenplay continuity corrections and record editorial decisions (see story audit).
- [ ] Decide providers, platform, and output profiles.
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
- [ ] Resolve story continuity findings and approve screenplay canon.
- [ ] Screenplay and dialogue workflow.
- [ ] Scene/shot breakdown and storyboard schema.
- [ ] Prompt templates and versioning.
- [ ] Human review and approval gates.

## Phase 3 — AI provider integrations
- [ ] Text/story provider adapter.
- [ ] Image generation adapter.
- [ ] Video generation adapter.
- [ ] Text-to-speech and voice adapter.
- [ ] Music and sound-effect adapters.
- [ ] Provider capability, cost, and quota tracking.

## Phase 4 — Production orchestration
- [ ] Dependency-aware generation graph.
- [ ] Concurrency and rate limiting.
- [ ] Retry and resume behavior.
- [ ] Character/location/style reference propagation.
- [ ] Asset review, selection, and revision history.

## Phase 5 — Editing and export
- [ ] Timeline and scene assembly model.
- [ ] Voice, dialogue, ambience, music, and subtitle tracks.
- [ ] Preview rendering.
- [ ] Export profiles and final render validation.

## Phase 6 — User interface and operations
- [ ] Production dashboard.
- [ ] Story and storyboard editor.
- [ ] Asset browser and review queue.
- [ ] Job monitor and failure diagnostics.
- [ ] Deployment and backup procedures.

## Completion policy
A phase is DONE only after implementation, relevant automated tests, and documented evidence pass. Manual verification gaps must be listed separately.
