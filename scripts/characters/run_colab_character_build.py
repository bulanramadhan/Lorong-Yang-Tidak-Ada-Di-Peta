#!/usr/bin/env python3
"""One-command Google Colab runner for the four character Blender prototypes.

Run in a Colab code cell:
!wget -q https://raw.githubusercontent.com/bulanramadhan/Lorong-Yang-Tidak-Ada-Di-Peta/feature/cinematic-location-environments/scripts/characters/run_colab_character_build.py -O /content/run_character_build.py && python /content/run_character_build.py

The script mounts Google Drive, installs Blender if missing, clones the pinned
production branch, invokes the prototype generator, and verifies Drive outputs.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPOSITORY = "https://github.com/bulanramadhan/Lorong-Yang-Tidak-Ada-Di-Peta.git"
BRANCH = "feature/cinematic-location-environments"
WORKDIR = Path("/content/lorong-character-work")
DRIVE_OUTPUT = Path("/content/drive/MyDrive/Lorong-Yang-Tidak-Ada-Di-Peta/character-prototypes")

def run(command: list[str], *, check: bool = True) -> subprocess.CompletedProcess:
    print("\n$", " ".join(command), flush=True)
    return subprocess.run(command, check=check)

def mount_drive() -> None:
    try:
        from google.colab import drive
    except ImportError as exc:
        raise RuntimeError("Skrip ini ditujukan untuk Google Colab. Jalankan dari runtime Colab.") from exc
    drive.mount("/content/drive")
    DRIVE_OUTPUT.mkdir(parents=True, exist_ok=True)

def ensure_blender() -> str:
    blender = shutil.which("blender")
    if blender:
        print("Blender tersedia:", blender)
        return blender
    print("Memasang Blender dari repositori sistem...")
    run(["apt-get", "update", "-qq"])
    run(["apt-get", "install", "-y", "blender"])
    blender = shutil.which("blender")
    if not blender:
        raise RuntimeError("Instalasi selesai tetapi executable Blender tidak ditemukan.")
    return blender

def main() -> None:
    mount_drive()
    blender = ensure_blender()
    if WORKDIR.exists():
        shutil.rmtree(WORKDIR)
    run(["git", "clone", "--depth", "1", "--single-branch", "--branch", BRANCH, REPOSITORY, str(WORKDIR)])
    revision = subprocess.check_output(["git", "-C", str(WORKDIR), "rev-parse", "HEAD"], text=True).strip()
    print("Source revision:", revision)
    generator = WORKDIR / "scripts/characters/build_character_prototypes.py"
    if not generator.is_file():
        raise FileNotFoundError(generator)
    command = [
        blender, "--background", "--python", str(generator), "--",
        "--output-dir", str(DRIVE_OUTPUT), "--render",
    ]
    result = subprocess.run(command, cwd=WORKDIR, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(result.stdout[-24000:])
    if result.returncode:
        raise RuntimeError(f"Blender gagal dengan exit code {result.returncode}")
    expected = [
        "four-character-prototypes.blend", "character-lineup.png", "manifest.json",
        "char-clara-prototype.glb", "char-xandria-prototype.glb",
        "char-nana-prototype.glb", "char-kira-prototype.glb",
    ]
    missing = [name for name in expected if not (DRIVE_OUTPUT / name).is_file()]
    if missing:
        raise RuntimeError("Output belum lengkap: " + ", ".join(missing))
    print("\n[BERHASIL] Semua output prototype terverifikasi di Google Drive:")
    for name in expected:
        path = DRIVE_OUTPUT / name
        print(f"[OK] {name} — {path.stat().st_size:,} bytes")
    print("\nFolder:", DRIVE_OUTPUT)
    print("Periksa character-lineup.png sebelum memakai GLB. Ini masih prototype, bukan model final.")

if __name__ == "__main__":
    main()
