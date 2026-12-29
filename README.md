# Lorong Yang Tidak Ada Di Peta

An AI-assisted horror storytelling and video production studio. This repository is the source of truth for application code, story assets, prompts, production manifests, and project documentation.

## Project goals

- Develop original horror stories into production-ready screenplays and storyboards.
- Generate visual, video, voice, music, and sound-effect assets through replaceable AI providers.
- Preserve character, location, visual-style, and audio continuity across scenes.
- Track generation jobs, assets, revisions, and approvals.
- Resume interrupted productions without repeating completed work.
- Assemble approved scene assets into publishable videos.

## Repository principles

1. Provider-agnostic architecture: no single AI vendor is mandatory.
2. Reproducibility: record prompts, provider/model identifiers, parameters, seeds (when supported), and outputs.
3. Asset provenance: every generated asset has a manifest and references its source prompt and production scene.
4. Secrets never enter Git: credentials are supplied through environment variables or secret managers.
5. Large media uses Git LFS or documented external artifact storage, subject to quota and licensing constraints.
6. Human approval gates are supported before expensive generation and final publication.

## Current status

**Phase 0 — project foundation established.** Architecture, repository conventions, story bible baseline, initial asset manifest, and audit findings are documented. Backend implementation and AI provider integrations have not started. The screenplay continuity corrections have been applied and documented; binary media inspection and episode/scene mapping remain pending because LFS payloads are not exposed in this session.

- [Architecture](docs/architecture/overview.md)
- [Implementation roadmap](docs/ROADMAP.md)
- [Story workspace conventions](stories/README.md)
- [Canonical story bible](docs/story-bible.md)
- [Story continuity audit](docs/audits/story-continuity-audit.md)
- [Asset manifest](assets/manifest.json)
- [Media asset audit and runbook](docs/audits/asset-audit.md)
- [Media probe tool](scripts/audit_media.py)
- [Prompt library conventions](prompts/README.md)
- [Asset storage conventions](assets/README.md)
