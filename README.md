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

**Foundation and screenplay continuity baseline are in develop.** The character-first Blender pipeline now includes a pinned Blender 4.0.2 Colab runner, verified Git LFS reference retrieval, reference-board generation, four-character blocking prototype generation, six review renders per character (front/side/back/three-quarter/face/accessory), deterministic humanoid blocking armatures, distance-weighted mesh binding, technical idle/head-turn smoke actions, rigged GLB exports, output validation, checksums, and Drive ZIP backups. A Blender-independent static audit is included. The implementation batch is still under review; no Colab runtime pass, reference-matched sculpt, likeness approval, production rig, or finished character model is claimed yet.

- [Architecture](docs/architecture/overview.md)
- [Implementation roadmap](docs/ROADMAP.md)
- [Story workspace conventions](stories/README.md)
- [Canonical story bible](docs/story-bible.md)
- [Story continuity audit](docs/audits/story-continuity-audit.md)
- [Asset manifest](assets/manifest.json)
- [Media asset audit and runbook](docs/audits/asset-audit.md)
- [Media probe tool](scripts/audit_media.py)
- [Character production plan](docs/production/character-production-plan.md)
- [3D character manifest](production/characters/manifest.json)
- [Blender reference workspace tool](scripts/characters/prepare_reference_workspace.py)
- [Blender 3D character prototype generator](scripts/characters/build_character_prototypes.py)
- [Blocking character rig and smoke-action builder](scripts/characters/build_character_rigs.py)
- [Blender-independent character pipeline audit](scripts/characters/audit_character_pipeline.py)
- [Detailed character modeling specification](docs/production/character-modeling-spec.md)
- [Audio production plan](docs/production/audio-production-plan.md)
- [Episode audio cue sheet](docs/production/episode-audio-cue-sheet.md)
- [Gemini audio handoff](docs/production/GEMINI-AUDIO-HANDOFF.md)
- [Gemini audio generation prompt](prompts/audio/gemini-audio-generation-brief.md)
- [Audio asset manifest template](production/audio/manifest.template.json)
- [Prompt library conventions](prompts/README.md)
- [Asset storage conventions](assets/README.md)

- [Python-only Google Colab character build runner](scripts/characters/blender_character_prototypes.sh + scripts/characters/run_character_prototypes_colab.py)


### Colab execution convention

The production workflow follows the repository's established two-part convention: run `scripts/characters/blender_character_prototypes.sh` from Termux; it manages the named Colab session, requires and verifies an NVIDIA Tesla T4 (no CPU fallback), checks Drive, and submits `scripts/characters/run_character_prototypes_colab.py`. The Colab-side Python runner mounts Drive, installs Blender if absent, checks the T4 again, clones this feature branch, and invokes the Blender-native generator `scripts/characters/build_character_prototypes.py`. No notebook and no single-file replacement runner are used.

From the repository root after updating the branch:

```bash
git pull --ff-only origin feature/character-pipeline-batch-completion
bash scripts/characters/blender_character_prototypes.sh
```


The latest character batch also adds structured garment shells, hand/finger blockouts, signature-accessory geometry refinements, six-view review images, render metadata, and NLA-preserved rig smoke actions. These remain provisional blocking assets pending canonical visual comparison and deformation review.

The current source batch also creates provisional UV maps for all character mesh objects and expands the blocking skeleton with chest/clavicle, finger/thumb, and toe bones. UV quality and skin weights remain subject to Blender review.

The runner also generates a full-sheet-versus-front-render comparison board for each character and records the pending human review state in review-metadata.json. These boards support review but do not constitute approval.

Curve-based accessories are converted to mesh geometry before skinning, and the rig report/runner validate normalized per-vertex weights plus the named idle/head-turn clips in each rigged GLB.

Colab standard output and errors are mirrored to pipeline.log in each Drive run folder; successful ZIP backups include the completed log for later diagnosis.

Full Blender output is preserved separately as reference-workspace.log, character-generator.log, and character-rigging.log; console display is shortened, but the complete stage logs are checksummed and backed up.
