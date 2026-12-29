# Media Asset Audit

**Source commit:** `612bb3a50925cc7c80739746913e95b7ca4fd9b2`  
**Audit date:** 2026-12-29  
**Scope:** repository tree, Git LFS pointer OIDs, declared sizes, filenames, and story mapping.

## Inventory

| Group | Count | Declared bytes | Approx. MiB |
|---|---:|---:|---:|
| Character sheets | 4 | 2,367,475 | 2.26 |
| Unclassified PNG | 2 | 5,852,412 | 5.58 |
| KRL TERAKHIR MP4 references | 10 | 78,287,872 | 74.64 |
| **Total** | **16** | **95,130,759** | **90.72** |

## Findings
- All 16 media paths are present in the repository tree and have Git LFS pointer blobs.
- Each pointer contains a SHA-256 OID and declared object size. Values are recorded in `assets/manifest.json`.
- Four character-sheet filenames map clearly to Clara, Kira, Nana, and Xandria.
- `image1.png` and `image3.png` have generic filenames and cannot be safely assigned to a scene or episode from repository metadata.
- All ten videos are named `KRL TERAKHIR - NN.mp4`. The title does not establish whether these are visual references, unrelated source footage, or episode-specific assets. They remain unassigned.
- The GitHub connector returned pointer text (131–133 bytes), not the underlying binary files. Therefore visual content, playback, codec, dimensions, duration, frame rate, audio, and remote LFS object availability are **not verified**.

## Required follow-up for full media review
1. Confirm `git lfs pull` succeeds for all 16 objects in the user's local clone.
2. Generate a media probe report (SHA-256, MIME, dimensions, duration, frame rate, audio streams).
3. Create contact sheets for the six PNGs and representative frames for each MP4.
4. Classify each generic image and video by subject, visual style, intended use, and relevant episode/scene/shot.
5. Update `assets/manifest.json` with episode IDs and scene IDs only after visual review.
6. Confirm licensing/source/provenance for the KRL TERAKHIR clips before using them in published output.

## Status
- [x] Repository paths inventoried.
- [x] LFS pointer metadata recorded.
- [x] Character sheet filenames mapped to character IDs.
- [ ] Binary object retrieval verified.
- [ ] Visual inspection completed.
- [ ] Video technical probe completed.
- [ ] Episode/scene mappings confirmed.
- [ ] Rights/provenance reviewed.
