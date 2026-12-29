# Generated Audio Assets

This directory is reserved for approved or review-pending audio delivered from Gemini.

## Expected layout

```text
production/audio/
├── README.md
├── manifest.template.json
├── references/
│   ├── narrator/
│   ├── clara/
│   ├── xandria/
│   ├── nana/
│   ├── kira/
│   ├── ratri/
│   ├── pak-wiryo/
│   └── sulastri/
├── prolog/
├── episode-01/
├── episode-02/
└── ...
```

The directory layout is a convention; create episode folders only when files are delivered. Do not commit generated binary audio to Git by default. First inspect file size, license/provenance, and storage quota. Use an external artifact location or Google Drive for large/high-volume audio while retaining stable asset IDs and metadata in the manifest.

Keep original Gemini exports unchanged. Converted, denoised, normalized, or processed versions must be stored as separate derivative assets with parent asset IDs.
