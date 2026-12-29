# Visual Prompt Versioning and Asset Traceability

**Status:** Initial process specification  
**Version:** 1.0

## 1. Goals

Every generated visual candidate must be traceable to the exact story beat, shot, character references, prompt text, generation settings, and review decision that produced it. A new prompt revision must not silently overwrite a previously approved visual.

## 2. Stable identifiers

- Shot IDs follow `PROLOGUE-SC###-SH###` and `E##-SC###-SH###`.
- Prompt IDs follow `VIS-{SHOT_ID}-P{MAJOR}.{MINOR}.{PATCH}`.
- Asset IDs follow `VIS-{SHOT_ID}-CAND-{NNN}` for candidates and `VIS-{SHOT_ID}-APPROVED` only after explicit approval.
- Character reference IDs remain `CHR-CLARA-001`, `CHR-XANDRIA-001`, `CHR-NANA-001`, and `CHR-KIRA-001`.

## 3. Version rules

- **MAJOR:** identity constraints, shot intent, blocking, or visual interpretation changes materially. Requires a new review.
- **MINOR:** meaningful prompt improvement that changes composition, camera, lighting, materials, or performance while preserving the same shot intent. Requires candidate review.
- **PATCH:** typo/formatting or non-semantic clarity correction. Record it, but it does not by itself approve an image.
- Never edit an approved prompt in place. Create a new version and retain the previous prompt and asset record.
- Never promote a generated candidate to approved automatically. Approval is a human decision.

## 4. Required record per candidate

Record:
- shot ID and screenplay anchor;
- prompt ID/version and complete prompt text or immutable prompt file reference;
- canonical character-sheet IDs and exact reference asset hashes when available;
- model/provider and model version;
- generation date/time, aspect ratio, resolution, seed if supported, and relevant settings;
- output filename, file size, SHA-256;
- reviewer, review date, gate results, decision, and notes;
- parent candidate ID when the output is a revision of an earlier candidate.

Do not record secrets, API keys, private credentials, or access tokens in manifests or prompts.

## 5. Approval states

`planned` → `prompt_ready` → `generated` → `review` → `approved`

A candidate may instead become `rejected` or `needs_revision`. A rejected candidate remains in the audit trail. A revised candidate receives a new candidate ID and prompt version.

## 6. Immutable asset handling

- Preserve source character sheets; do not overwrite them with generated derivatives.
- Keep candidate outputs separate from approved assets.
- Store large binaries in the project's chosen asset storage/LFS; keep manifests and prompt text as ordinary Git files.
- Record SHA-256 for every binary before it is referenced by a production scene.
- If an asset changes bytes, its checksum and review record must change too.

## 7. Review gates

1. Story correctness against exact screenplay anchor.
2. Character identity against canonical sheet and approved model reference.
3. Continuity against adjacent shots and prop-state records.
4. Semi-3D visual quality and cinematic readability.
5. Technical integrity: aspect ratio, resolution, file opens, no corruption.
6. Explicit human approval.

A model score or automated similarity check can flag a candidate, but cannot grant final approval.
