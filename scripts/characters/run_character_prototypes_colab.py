#!/usr/bin/env python3
"""Colab orchestration for canonical character references and Blender outputs."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

REPOSITORY = "https://github.com/bulanramadhan/Lorong-Yang-Tidak-Ada-Di-Peta.git"
BRANCH = "feature/cinematic-location-environments"
WORKDIR = Path("/content/Lorong-Yang-Tidak-Ada-Di-Peta")
OUTPUT = Path("/content/drive/MyDrive/Lorong-Yang-Tidak-Ada-Di-Peta/character-prototypes")
CHARACTER_IDS = {"CHAR-CLARA", "CHAR-XANDRIA", "CHAR-NANA", "CHAR-KIRA"}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def run(command: list[str], *, cwd: Path | None = None, env: dict | None = None) -> None:
    print("\n$ " + " ".join(map(str, command)), flush=True)
    subprocess.run(command, cwd=cwd, check=True, text=True, env=env)


def require_t4() -> None:
    result = subprocess.run(
        ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
        check=True, capture_output=True, text=True,
    )
    names = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    print("[GPU]", " | ".join(names), flush=True)
    if not names or not all("T4" in name.upper() for name in names):
        raise RuntimeError("GPU NVIDIA Tesla T4 wajib tersedia. Tidak ada fallback CPU.")


def verify_character_references(repo: Path) -> list[dict]:
    manifest_path = repo / "assets/manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = [
        item for item in manifest.get("assets", [])
        if item.get("category") == "character_sheet"
        and item.get("character_id") in CHARACTER_IDS
    ]
    by_id = {item["character_id"]: item for item in entries}
    missing_ids = sorted(CHARACTER_IDS - by_id.keys())
    if missing_ids:
        raise RuntimeError("Character sheet tidak terdaftar di assets/manifest.json: " + ", ".join(missing_ids))

    verified = []
    for character_id in sorted(CHARACTER_IDS):
        item = by_id[character_id]
        path = repo / item["path"]
        if not path.is_file():
            raise RuntimeError(f"Character sheet tidak ditemukan: {item['path']}")
        with path.open("rb") as handle:
            signature = handle.read(8)
        if signature != PNG_SIGNATURE:
            raise RuntimeError(
                f"{item['path']} bukan PNG asli (kemungkinan Git LFS pointer). "
                "Periksa instalasi Git LFS dan akses objek."
            )
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        expected = item.get("lfs", {}).get("oid", "").removeprefix("sha256:")
        expected_size = item.get("lfs", {}).get("size_bytes")
        actual_size = path.stat().st_size
        if expected and digest != expected:
            raise RuntimeError(f"SHA-256 tidak cocok untuk {item['path']}: {digest} != {expected}")
        if expected_size is not None and actual_size != expected_size:
            raise RuntimeError(f"Ukuran tidak cocok untuk {item['path']}: {actual_size} != {expected_size}")
        verified.append({
            "character_id": character_id,
            "path": item["path"],
            "sha256": digest,
            "size_bytes": actual_size,
            "status": "REFERENCE_BINARY_VERIFIED",
        })
        print(f"[REFERENCE_OK] {character_id} | {actual_size:,} bytes | sha256={digest}", flush=True)
    return verified


def main() -> None:
    require_t4()
    try:
        from google.colab import drive
    except ImportError as exc:
        raise RuntimeError("Runner ini harus dijalankan di Google Colab.") from exc

    drive.mount("/content/drive")
    OUTPUT.mkdir(parents=True, exist_ok=True)

    # Install tools first; fetch only the four canonical character-sheet LFS objects.
    run(["apt-get", "update", "-qq"])
    run(["apt-get", "install", "-y", "blender", "git-lfs"])
    run(["git", "lfs", "install", "--skip-repo"])

    if WORKDIR.exists():
        shutil.rmtree(WORKDIR)
    run(["git", "clone", "--depth", "1", "--single-branch", "--branch", BRANCH, REPOSITORY, str(WORKDIR)], env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1"})
    run(["git", "lfs", "fetch", "origin", BRANCH, "--include=assets/character-sheet-*.png"], cwd=WORKDIR)
    run(["git", "lfs", "checkout", "assets/character-sheet-clara.png", "assets/character-sheet-xandria.png", "assets/character-sheet-nana.png", "assets/character-sheet-kira.png"], cwd=WORKDIR)
    revision = subprocess.check_output(
        ["git", "-C", str(WORKDIR), "rev-parse", "HEAD"], text=True
    ).strip()
    print("[SOURCE_REVISION]", revision, flush=True)

    verified = verify_character_references(WORKDIR)
    (OUTPUT / "reference-validation.json").write_text(
        json.dumps({"source_revision": revision, "characters": verified}, indent=2),
        encoding="utf-8",
    )

    blender = shutil.which("blender")
    if not blender:
        raise RuntimeError("Blender tidak ditemukan setelah instalasi.")

    reference_builder = WORKDIR / "scripts/characters/prepare_reference_workspace.py"
    reference_output = OUTPUT / "canonical-character-references.blend"
    command = [
        blender, "--background", "--python", str(reference_builder), "--",
        "--project-root", str(WORKDIR), "--output", str(reference_output),
    ]
    result = subprocess.run(
        command, cwd=WORKDIR, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    print(result.stdout[-30000:], flush=True)
    if result.returncode:
        raise RuntimeError(f"Reference workspace gagal dibuat (exit {result.returncode}).")
    if not reference_output.is_file():
        raise RuntimeError("File canonical-character-references.blend tidak terbentuk.")

    # The procedural generator remains a clearly labelled blocking pass, not final likeness.
    generator = WORKDIR / "scripts/characters/build_character_prototypes.py"
    command = [
        blender, "--background", "--python", str(generator), "--",
        "--output-dir", str(OUTPUT), "--render",
    ]
    result = subprocess.run(
        command, cwd=WORKDIR, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    print(result.stdout[-30000:], flush=True)
    if result.returncode:
        raise RuntimeError(f"Blender prototype generator gagal (exit {result.returncode}).")

    expected = [
        "canonical-character-references.blend",
        "canonical-character-references.report.json",
        "reference-validation.json",
        "four-character-prototypes.blend",
        "character-lineup.png",
        "manifest.json",
        "char-clara-prototype.glb",
        "char-xandria-prototype.glb",
        "char-nana-prototype.glb",
        "char-kira-prototype.glb",
    ]
    missing = [name for name in expected if not (OUTPUT / name).is_file()]
    if missing:
        raise RuntimeError("Output tidak lengkap: " + ", ".join(missing))

    checksums = {}
    for name in expected:
        path = OUTPUT / name
        checksums[name] = {
            "size_bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        print(f"[OUTPUT_OK] {name} | {path.stat().st_size:,} bytes", flush=True)
    (OUTPUT / "checksums.json").write_text(
        json.dumps({"source_revision": revision, "files": checksums}, indent=2),
        encoding="utf-8",
    )
    print("[DRIVE_OUTPUT]", OUTPUT, flush=True)
    print("[STATUS] Prototype/blocking only; visual likeness and production approval remain pending.", flush=True)


if __name__ == "__main__":
    main()
