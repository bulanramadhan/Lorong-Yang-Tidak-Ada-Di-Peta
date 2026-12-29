# Assets

Store approved, versioned media deliverables here only when repository storage is appropriate.

Every asset needs a stable ID and metadata including, where applicable:
- Asset type, filename, MIME type, checksum, size, dimensions, and duration.
- Story, episode, scene, and shot references.
- Prompt ID/version and rendered prompt snapshot.
- Provider/model, generation parameters, and seed if available.
- Parent/reference assets.
- Review status, selected-take status, and revision history.
- License/provenance and generated-at timestamp.

Do not assume every generated file belongs in Git LFS. Large/high-volume output should use configured external storage when GitHub quotas make LFS unsuitable. Never commit credentials or unlicensed source material.
