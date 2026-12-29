# Raea Colab Smoke Test

This is an isolated compatibility probe for the Raea CLI. It is not a production render project and does not modify canonical assets.

## Pinned upstream target

- Release: Raea v0.2.0
- Platform artifact: Linux x86_64 AppImage
- Published SHA-256: `b267c56a7af3b48ccecbe10301db6798385361683d0bd3a5815f43d9509a6372`
- License: FSL-1.1-ALv2

## Run

Open `notebooks/raea-colab-smoke.ipynb` in Google Colab, select a GPU runtime, and run the notebook from top to bottom. Mount Google Drive when prompted.

The notebook checks architecture, glibc, NVIDIA driver, Vulkan device, official binary checksum, 2D still render, 3D still render, short MP4 render, media probe, and Drive persistence. It stops before downloading the large binary if the runtime fails the architecture/ABI/GPU/Vulkan preflight.

A successful notebook run is evidence only for the exact Colab runtime used. Record the GPU model, driver, glibc, Vulkan device, Raea version, and output checksums in the run report.

## Known boundaries

- The Linux binary is x86_64; it is not for Android/ARM64/Termux.
- Upstream documents glibc 2.39+ for the Ubuntu 24.04 Linux release.
- CUDA/NVIDIA visibility alone does not prove Vulkan is available.
- This smoke test does not generate character models or approve any visual assets.
