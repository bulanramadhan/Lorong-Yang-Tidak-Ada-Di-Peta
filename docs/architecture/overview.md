# Initial Architecture

## Product shape
An AI-assisted production pipeline, not a single prompt-to-video script. Creative planning, generation, asset management, and final assembly are separate stages so each can be replaced or retried independently.

## Logical components
1. Story workspace — story bible, characters, locations, screenplay, dialogue, continuity.
2. Pre-production — scene breakdown, storyboard, shot list, prompt packages.
3. Provider adapters — replaceable text, image, video, speech, music, and sound-effect integrations.
4. Generation orchestrator — jobs, retries, rate limits, cancellation, checkpoints, approvals.
5. Asset registry — stable IDs, checksums, metadata, provenance, prompt version, provider/model, review status.
6. Continuity manager — canonical character/location/style references and per-scene constraints.
7. Assembly pipeline — timeline, voice-over, dialogue, ambience, music, subtitles, transitions, export.
8. Observability — structured logs, events, job status, errors, resumable checkpoints.

## Core workflow
Draft story → approve story bible → screenplay → scene breakdown → storyboard/prompts → generate assets → review/select takes → assemble timeline → render preview → approve → export.

Every stage produces versioned, machine-readable artifacts. Failure must not invalidate successful upstream outputs.

## Initial implementation direction
- Begin with a small, testable backend and explicit domain models.
- Keep provider integrations optional and independently testable.
- Use local filesystem storage behind an asset-storage interface initially; add Git LFS and external object storage adapters deliberately.
- Store metadata and production state separately from binary media.
- Make generation idempotent where possible.
- Require explicit configuration for paid provider calls.

## Asset storage policy
Git is for source, documentation, prompts, compact manifests, and small references. Git LFS is for selected versioned media deliverables. Large temporary renders and high-volume output may exceed GitHub LFS storage/bandwidth quotas; the storage interface must allow external object storage without changing asset IDs or manifests.

Never commit secrets, private data, unlicensed media, provider credentials, or huge temporary/intermediate files.

## Decisions still open
- AI providers and model choices.
- Backend framework and deployment target.
- Database and job-queue technology.
- First user interface: web, desktop, or CLI.
- Video resolution, aspect ratios, episode duration, and publication profiles.
