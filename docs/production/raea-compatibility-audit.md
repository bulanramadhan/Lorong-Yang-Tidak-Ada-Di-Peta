# Raea Render Engine — Compatibility and Integration Audit

**Audit date:** 2026-12-29  
**Upstream:** [shinyobjectz/raea](https://github.com/shinyobjectz/raea)  
**Audited upstream main commit:** `5f761ae65c7e409565887e58dceea9791af5322e`  
**Latest inspected release:** `v0.2.0` (published 2026-12-13)  
**Status:** CONDITIONAL CANDIDATE — Colab runtime verification pending

## 1. Executive decision

Raea is a credible candidate for the project's **offline composition and rendering stage**, not a confirmed end-to-end production solution yet.

Its public engine supports:
- React + TypeScript compositions rendered frame-by-frame;
- GPU-composited 2D motion graphics, text, footage, and audio;
- 3D scenes rendered by Bevy 0.20, including meshes, cameras, lights, materials, glTF models, and post effects;
- MP4 export and still-frame rendering through the `raea render` CLI;
- quality checks on exported media;
- manual timeline editing in its desktop application.

The recommended first integration is the **standalone Raea CLI**, not the desktop editor. The CLI can render a composition and a 3D frame headlessly on Linux according to the upstream release-check script. The upstream script explicitly tests Linux 3D rendering with no display.

**Important:** This is repository/documentation analysis only. No Raea binary was run in Google Colab during this audit. Do not mark Raea as Colab-compatible until the GPU/Vulkan and ABI smoke tests pass on the actual Colab runtime.

## 2. Upstream evidence

| Item | Observed evidence |
|---|---|
| Main commit | `5f761ae65c7e409565887e58dceea9791af5322e` |
| Latest release inspected | `v0.2.0` |
| Engine architecture | Rust + Bevy 0.20 + wgpu; React/TypeScript SDK |
| Linux target | x86_64 |
| Linux graphics backend | Vulkan through wgpu |
| Linux release artifacts | x86_64 AppImage and tar.gz |
| CLI render | `raea render FILE.tsx -o OUTPUT.mp4` |
| 3D assets | glTF models supported |
| Headless evidence | `tools/release-check.sh` renders a 3D frame on Linux without a display |
| License | Functional Source License 1.1, Apache-2.0 future license (FSL-1.1-ALv2) |

Primary upstream files:
- [README](https://github.com/shinyobjectz/raea/blob/5f761ae65c7e409565887e58dceea9791af5322e/README.md)
- [Render engine](https://github.com/shinyobjectz/raea/blob/5f761ae65c7e409565887e58dceea9791af5322e/engine/runtime/render/README.md)
- [3D guide](https://github.com/shinyobjectz/raea/blob/5f761ae65c7e409565887e58dceea9791af5322e/skills/raea/3d.md)
- [3D limits](https://github.com/shinyobjectz/raea/blob/5f761ae65c7e409565887e58dceea9791af5322e/skills/raea/3d/limits.md)
- [Release checks](https://github.com/shinyobjectz/raea/blob/5f761ae65c7e409565887e58dceea9791af5322e/tools/release-check.sh)
- [Linux release requirements](https://github.com/shinyobjectz/raea/blob/5f761ae65c7e409565887e58dceea9791af5322e/tools/release/README.md)
- [License](https://github.com/shinyobjectz/raea/blob/5f761ae65c7e409565887e58dceea9791af5322e/LICENSE)

## 3. Fit for this project

| Production need | Raea fit | Decision |
|---|---|---|
| Semi-3D cinematic composition | Bevy 3D plus React composition and GPU render | Candidate |
| Reusable environments and props | glTF models, meshes, materials, lights, cameras | Candidate |
| Character animation | 3D models and animation clips are supported; character identity must come from approved external models | Partial |
| Scene camera and lighting | Native 3D camera/light/material/post-effect guides | Candidate |
| 2D overlays, title, subtitles | React composition and page rendering | Candidate |
| Audio layers and mixing | One render composition mixes sound; project still needs approved dialogue/SFX assets | Candidate |
| MP4 export | `raea render` | Candidate |
| Review/quality checks | `raea check` and render checks | Candidate |
| Timeline hand-editing | Desktop app timeline | Optional; not required for Colab CLI |
| Automatic image-sheet-to-final-character model | Not established by inspected documentation | Not approved as a capability |

Raea does not remove the need to create and approve the four canonical 3D character models. Clara, Xandria, Nana, and Kira must be modeled or generated through a separately validated asset workflow, then imported as stable assets (for example glTF) and tested against the character sheets.

## 4. Platform constraints and risks

### 4.1 Architecture

The documented Linux release targets **x86_64**. It is not an Android ARM64/Termux binary. Do not attempt to use the Linux AppImage as an Android ARM64 executable.

Google Colab runtimes are typically Linux x86_64, but the actual runtime architecture must be probed. Colab is the only proposed execution target for the first integration test.

### 4.2 GPU and Vulkan

Raea uses wgpu and Vulkan on Linux. The upstream release checks show that a Linux 3D render can run without X11/Wayland display, but still requires a working GPU backend. A CPU-only or missing Vulkan device is not sufficient evidence of a viable 3D pipeline.

The following remain unverified in Colab:
- NVIDIA driver exposes a Vulkan-capable physical device;
- Vulkan loader and ICD are present and usable;
- wgpu selects the correct adapter;
- Bevy 3D render produces a non-black image;
- MP4 render and readback work under Colab's headless runtime.

Do not infer Vulkan support from `nvidia-smi` alone; CUDA availability does not prove Vulkan availability.

### 4.3 ABI and system dependencies

The inspected Linux release recipe is built on Ubuntu 24.04 and documents **glibc 2.39 or newer**. It also documents a Vulkan loader/driver and host runtime libraries such as ALSA and fontconfig; the release-check process uses Xvfb for windowed checks.

A Colab runtime may not match the release ABI. Probe `ldd --version`, required shared libraries, and the release checksum before choosing the AppImage/tarball. If the prebuilt binary cannot run, a source build may be evaluated, but it requires the pinned Rust toolchain `1.99.1`, Bun, CMake, NASM, and Linux development libraries. Source compilation is a fallback, not the first test.

### 4.4 Resource and stability

- The inspected `v0.2.0` Linux AppImage is approximately 328 MB; the tar.gz is approximately 363 MB. Keep downloads cached in Drive and verify SHA-256.
- 3D scenes can consume substantial GPU memory. Upstream's own guide warns that high-resolution shadow maps, environment maps, Gaussian splats, and long animated 3D compositions can be expensive.
- Start with 720p, 24 fps, one simple 3D object, one camera, one light, and a very short render. Raise quality only after repeated successful runs.
- Colab runtime resets require persistent source, toolchain, caches, logs, and render outputs on mounted Google Drive.

## 5. License and usage boundary

The repository declares **FSL-1.1-ALv2**, not a conventional OSI-approved open-source license at the current audited revision.

The license text explicitly permits internal use and access, non-commercial education/research, and professional services provided using the software under the license. It restricts a competing use that makes the software available in a commercial product/service substituting for Raea or offering substantially similar functionality.

For this project, the proposed use is to run Raea internally as a rendering tool and export the resulting film/video files. That appears consistent with the license's stated internal-use permission. Do not redistribute or bundle the Raea engine/editor as part of another product without a separate license review. Preserve notices if redistributing copies or derivatives. Re-check the license before any commercial product integration.

## 6. Proposed rendering architecture

1. **Canonical assets:** approved 3D character models, location blockouts, props, textures, and animation clips.
2. **Shot data:** episode shotlists provide shot ID, screenplay anchor, camera, blocking, duration, audio refs, and continuity.
3. **Raea composition:** one TSX composition per episode or sequence; reusable components for recurring characters, locations, props, titles, and camera setups.
4. **Audio:** import approved dialogue, ambience, and SFX masters from the Gemini handoff; do not generate placeholder dialogue in the render project.
5. **Render:** Raea CLI renders frames and MP4; output and manifest are written to persistent Drive storage.
6. **Review:** render stills at key frames, inspect character identity and continuity, run `raea check`, and record human approval.
7. **Final assembly:** use FFmpeg only for explicitly defined finishing operations (for example final mux, delivery encode, or subtitles) after preserving the source render.

Raea should not become the source of truth for screenplay, story rules, character appearance, or asset ownership. Those remain in this repository.

## 7. Colab smoke-test gate

Run only after mounting Google Drive and checking that enough free disk and GPU memory are available. The test must be isolated from final project assets.

### Gate A — Runtime identity
- [ ] `uname -m` reports `x86_64`.
- [ ] `ldd --version` satisfies the selected binary's glibc requirement.
- [ ] `nvidia-smi` reports the expected GPU/driver (if a GPU runtime is selected).
- [ ] Vulkan loader and NVIDIA ICD are present.
- [ ] `vulkaninfo --summary` lists a usable physical device.

### Gate B — Binary integrity and startup
- [ ] Download only the official release asset.
- [ ] Verify the published SHA-256 checksum.
- [ ] Confirm required shared libraries with `ldd`.
- [ ] `raea --version` and `raea --help` succeed.

### Gate C — Render correctness
- [ ] Render one 2D still.
- [ ] Render one 3D still with a camera, light, and mesh.
- [ ] Verify the 3D still is not all black and has the expected dimensions.
- [ ] Render a short MP4.
- [ ] Probe the MP4 with FFprobe and confirm frame count, frame rate, dimensions, duration, and audio streams.
- [ ] Repeat the same 3D render at least three times to catch intermittent startup/exit failures.

### Gate D — Persistence
- [ ] Source, toolchain, caches, logs, manifests, and output are stored on Google Drive.
- [ ] Runtime recreation does not require downloading verified artifacts again.
- [ ] A resumed session can verify hashes and continue from the last completed gate.

**Pass condition:** all gates A–D pass in a real Colab GPU runtime. Until then the status remains CONDITIONAL CANDIDATE, not COLAB-VERIFIED.

## 8. Reproducible smoke-test assets

The repository now contains an isolated Colab smoke-test notebook at `notebooks/raea-colab-smoke.ipynb` and minimal 2D/3D compositions under `production/visual/raea-smoke/`. The notebook pins Raea v0.2.0 by SHA-256, checks runtime prerequisites before downloading the large binary, renders a 2D still, a 3D still, and a short MP4, then writes a JSON report to Google Drive. The notebook has been structurally reviewed and its JSON is valid; it has **not** been executed in a real Colab runtime. The compatibility status therefore remains conditional.

## 9. Current decision and next action

**Decision:** Keep Raea as the preferred candidate for a controlled Colab rendering experiment. Do not make it a hard dependency of the production workflow until Gate A–D pass.

**Next engineering task:** add a minimal Raea smoke project and a Colab notebook that probes runtime architecture, glibc, GPU, Vulkan, binary checksum, 2D render, 3D render, MP4 output, and Drive persistence. The notebook must report only failures and must never overwrite canonical assets.
