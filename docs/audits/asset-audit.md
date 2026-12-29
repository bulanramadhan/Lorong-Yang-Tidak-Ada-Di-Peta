# Media Review Runbook

## What this audit covers
The repository contains 6 PNGs and 10 MP4s stored through Git LFS. The GitHub source connector can read the LFS pointer records but does not return their binary payloads. The manifest therefore keeps dimensions, duration, frame rate, and scene mapping explicitly null until a real binary review is performed.

## Run the reproducible probe
From the repository root, after pulling the feature branch:

```bash
git lfs install
git lfs pull
python -m pip install Pillow
python scripts/audit_media.py
```

The machine must also have `ffmpeg` and `ffprobe` installed and available on PATH.

The script verifies each file's SHA-256 and actual byte size, reads image/video streams, records video duration, dimensions, frame rate, codec, audio streams, and creates:
- `artifacts/media-review/probe-report.json`
- `artifacts/media-review/images-contact-sheet.jpg`
- `artifacts/media-review/videos-contact-sheet.jpg`

The script exits non-zero if an asset is missing, still an LFS pointer, or cannot be probed. Do not mark an asset reviewed merely because the pointer exists.

## Visual/editorial review
1. Inspect every image at full resolution, not only the contact sheet.
2. For each video, inspect the contact sheet and play the full clip with audio.
3. Record subject, shot/action, location, character identity, visual style, continuity risks, and any rights/provenance evidence.
4. Keep all ten `KRL TERAKHIR` clips global style references with empty `episode_ids` and `scene_ids`. Do not treat them as in-story footage. Assign story episode/scene IDs only to production assets that visibly depict those scenes.
5. Copy measured technical values into `assets/manifest.json`; retain the probe report as evidence.

## Current verified state
- 16 repository paths and LFS pointer OIDs/sizes inventoried.
- 4 character-sheet filenames linked to their character IDs (filename-level mapping only).
- 2 generic images unclassified.
- 10 `KRL TERAKHIR` clips confirmed by the user as global visual/style references only; do not map them to story episodes or scenes.
- Binary retrieval, image appearance, video playback, duration, resolution, frame rate, audio, episode/scene mapping, and licensing remain unverified in this session.
