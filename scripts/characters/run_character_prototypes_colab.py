#!/usr/bin/env python3
"""Colab-side orchestration for character prototypes; Blender generator stays separate."""
from __future__ import annotations
import shutil, subprocess
from pathlib import Path

REPOSITORY = "https://github.com/bulanramadhan/Lorong-Yang-Tidak-Ada-Di-Peta.git"
BRANCH = "feature/cinematic-location-environments"
WORKDIR = Path("/content/Lorong-Yang-Tidak-Ada-Di-Peta")
OUTPUT = Path("/content/drive/MyDrive/Lorong-Yang-Tidak-Ada-Di-Peta/character-prototypes")

def run(command):
    print("\\n$", " ".join(command), flush=True)
    return subprocess.run(command, check=True, text=True)

def require_t4():
    result = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                            check=True, capture_output=True, text=True)
    names = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    print("[GPU]", " | ".join(names), flush=True)
    if not names or not all("T4" in name.upper() for name in names):
        raise RuntimeError("GPU NVIDIA Tesla T4 wajib tersedia. Tidak ada fallback CPU.")

def main():
    require_t4()
    try:
        from google.colab import drive
    except ImportError as exc:
        raise RuntimeError("Runner ini harus dijalankan di Google Colab.") from exc
    drive.mount("/content/drive")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    if not shutil.which("blender"):
        run(["apt-get", "update", "-qq"])
        run(["apt-get", "install", "-y", "blender"])
    blender = shutil.which("blender")
    if not blender:
        raise RuntimeError("Blender tidak ditemukan setelah instalasi.")
    if WORKDIR.exists():
        shutil.rmtree(WORKDIR)
    run(["git", "clone", "--depth", "1", "--single-branch", "--branch", BRANCH, REPOSITORY, str(WORKDIR)])
    revision = subprocess.check_output(["git", "-C", str(WORKDIR), "rev-parse", "HEAD"], text=True).strip()
    print("[SOURCE_REVISION]", revision, flush=True)
    generator = WORKDIR / "scripts/characters/build_character_prototypes.py"
    command = [blender, "--background", "--python", str(generator), "--", "--output-dir", str(OUTPUT), "--render"]
    result = subprocess.run(command, cwd=WORKDIR, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(result.stdout[-30000:], flush=True)
    if result.returncode:
        raise RuntimeError(f"Blender generator gagal (exit {result.returncode}).")
    expected = ["four-character-prototypes.blend", "character-lineup.png", "manifest.json",
                "char-clara-prototype.glb", "char-xandria-prototype.glb",
                "char-nana-prototype.glb", "char-kira-prototype.glb"]
    missing = [name for name in expected if not (OUTPUT / name).is_file()]
    if missing:
        raise RuntimeError("Output tidak lengkap: " + ", ".join(missing))
    print("\\n[VALIDASI] Semua output tersedia:")
    for name in expected:
        item = OUTPUT / name
        print(f"[OK] {name} | {item.stat().st_size:,} bytes")
    print("[DRIVE_OUTPUT]", OUTPUT, flush=True)

if __name__ == "__main__":
    main()
