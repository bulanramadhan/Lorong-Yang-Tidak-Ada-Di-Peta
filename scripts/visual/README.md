# Blender location blockout pipeline

This folder contains a procedural **graybox generator**, not finished environments.

## Requirements

- Blender 4.2+ with Python API and glTF exporter enabled.
- Python is bundled with Blender; no third-party Python packages are required.

## Run

```bash
blender -b --python scripts/visual/build_location_blockouts.py -- --output artifacts/location-blockouts --engine BLENDER_WORKBENCH
```

The generator writes one `.blend`, `.glb`, and `.png` preview per location plus `blockout-manifest.json`. The default `BLENDER_WORKBENCH` engine is recommended for reliable headless graybox previews; `BLENDER_EEVEE_NEXT` is optional when a working GPU context is available.

## Google Colab via Termux

Use the Python runner and Termux launcher (the notebook workflow has been replaced):

```bash
bash scripts/visual/blender_location_blockout.sh
```

The launcher checks/creates the `blender-blockout` Colab session, checks Google Drive, mounts it when needed, injects the local configuration into the Python runner, and executes with unlimited timeout. The Python runner caches the official Blender archive in Drive, checks runtime libraries, generates all seven locations, validates GLB/PNG signatures, creates SHA-256 records, and backs up each run into a unique Drive folder with a ZIP archive.

Default Drive output:
`/content/drive/MyDrive/Lorong-Yang-Tidak-Ada-Di-Peta/production-output/location-blockouts`

Default Blender archive cache:
`/content/drive/MyDrive/Lorong-Yang-Tidak-Ada-Di-Peta/cache/blender`

The launcher accepts a custom Drive output folder and preview resolution (320–4096).

## Included location proxies

- `LOC-KARANGWENI-ROAD`
- `LOC-KIRA-HOUSE`
- `LOC-BACKYARD-WELL`
- `LOC-OLD-SCHOOL`
- `LOC-MIRROR-CORRIDOR`
- `LOC-CLARA-HOME-PORCH`
- `LOC-CITY-COFFEE-SHOP`

## Important limitations

- All dimensions are provisional graybox units. The screenplay and Location Visual Bible do not define a measured floorplan.
- The Kira house is currently an exterior massing proxy; its interior floor plan and camera axes still require owner-approved blocking.
- The school, corridor, porch, and cafe geometry are placeholders for spatial review, not final art.
- Signage is represented by blank backplates. Add exact Indonesian text in post or approved scene assets; do not rely on generated lettering.
- Bamboo, tree canopies, desks, mirrors, and furniture are simplified proxy geometry.
- No characters, rigging, animation, final materials, textures, or sound are generated.
- Every exported object is tagged `PROXY_NOT_APPROVED`; these assets must not be mistaken for production-ready models.

## Review gate

Review each PNG/GLB against the canonical Location Visual Bible. Record accepted dimensions and camera axes before replacing proxies with detailed geometry. Do not promote a proxy to canonical status without explicit approval.
