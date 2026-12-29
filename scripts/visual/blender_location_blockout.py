#!/usr/bin/env python3
"""Run the Blender location graybox pipeline in a Google Colab runtime.

This script is intended to be launched from Termux through the project's
blender_location_blockout.sh wrapper. It deliberately keeps all generated
results in a unique Google Drive run directory.

The generated environments are provisional grayboxes, not approved canon.
"""
import hashlib
import json
import os
import shutil
import subprocess
import tarfile
import time
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

BLOCKOUT_CONFIG = globals().get("BLOCKOUT_CONFIG", {})

REPOSITORY = BLOCKOUT_CONFIG.get(
    "repository",
    "https://github.com/bulanramadhan/Lorong-Yang-Tidak-Ada-Di-Peta.git",
).strip()
BRANCH = BLOCKOUT_CONFIG.get(
    "branch", "feature/blender-location-blockout-pipeline"
).strip()
DRIVE_OUTPUT = Path(BLOCKOUT_CONFIG.get(
    "drive_output",
    "/content/drive/MyDrive/Lorong-Yang-Tidak-Ada-Di-Peta/production-output/location-blockouts",
))
BLENDER_VERSION = BLOCKOUT_CONFIG.get("blender_version", "4.2.0").strip()
RESOLUTION = int(BLOCKOUT_CONFIG.get("resolution", 960))
RENDER_ENGINE = BLOCKOUT_CONFIG.get("render_engine", "BLENDER_WORKBENCH").strip()

CONTENT_ROOT = Path("/content")
DRIVE_ROOT = Path("/content/drive")
CACHE_DIR = DRIVE_ROOT / "MyDrive/Lorong-Yang-Tidak-Ada-Di-Peta" / "cache" / "blender"
REPO_DIR = CONTENT_ROOT / "Lorong-Yang-Tidak-Ada-Di-Peta"
LOCAL_RUN = CONTENT_ROOT / "location-blockout-run"
ARCHIVE_NAME = f"blender-{BLENDER_VERSION}-linux-x64.tar.xz"
ARCHIVE_URL = f"https://download.blender.org/release/Blender4.2/{ARCHIVE_NAME}"
BLENDER_DIR = CONTENT_ROOT / f"blender-{BLENDER_VERSION}-linux-x64"
BLENDER_BIN = BLENDER_DIR / "blender"


def log(message: str) -> None:
    print(message, flush=True)


def heading(message: str) -> None:
    log("\n" + "=" * 68)
    log(message)
    log("=" * 68)


def run(command: list[str], label: str, env: dict | None = None) -> None:
    log(f"\n[{label}] {' '.join(command)}")
    subprocess.run(command, check=True, env=env)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require_environment() -> list[str]:
    heading("VALIDASI LINGKUNGAN")
    if not CONTENT_ROOT.is_dir():
        raise RuntimeError("Script ini harus dijalankan di Google Colab (/content tidak ditemukan).")
    if not (DRIVE_ROOT / "MyDrive").is_dir():
        raise RuntimeError("Google Drive belum ter-mount di /content/drive/MyDrive.")
    try:
        gpu_names = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
            text=True, stderr=subprocess.STDOUT,
        ).splitlines()
    except (FileNotFoundError, subprocess.CalledProcessError) as error:
        raise RuntimeError("GPU NVIDIA tidak terdeteksi; runtime T4 wajib.") from error
    gpu_names = [name.strip() for name in gpu_names if name.strip()]
    if not gpu_names or not all("T4" in name.upper() for name in gpu_names):
        raise RuntimeError("Runtime wajib NVIDIA T4. GPU terdeteksi: " + ", ".join(gpu_names or ["none"]))
    log("[OK] GPU terverifikasi: " + ", ".join(gpu_names))
    if not REPOSITORY.startswith("https://github.com/"):
        raise ValueError("Repository harus menggunakan URL HTTPS GitHub.")
    if not BRANCH:
        raise ValueError("Nama branch source kosong.")
    if RESOLUTION < 320 or RESOLUTION > 4096:
        raise ValueError("Resolution harus berada di antara 320 dan 4096.")
    if RENDER_ENGINE not in {"BLENDER_WORKBENCH", "BLENDER_EEVEE_NEXT"}:
        raise ValueError(f"Render engine tidak didukung: {RENDER_ENGINE}")
    DRIVE_OUTPUT.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    LOCAL_RUN.mkdir(parents=True, exist_ok=True)
    log(f"[OK] Drive: {DRIVE_ROOT / 'MyDrive'}")
    log(f"[OK] Output: {DRIVE_OUTPUT}")
    log(f"[OK] Branch: {BRANCH}")
    return gpu_names


def install_runtime_libraries() -> None:
    heading("MENYIAPKAN LIBRARY BLENDER")
    packages = [
        "libxrender1", "libxi6", "libxxf86vm1", "libxfixes3",
        "libxkbcommon0", "libsm6", "libgl1", "libegl1",
    ]
    run(["apt-get", "update", "-qq"], "APT UPDATE")
    run(["apt-get", "install", "-y", "-qq", *packages], "APT INSTALL")


def checkout_source() -> Path:
    heading("MENGAMBIL SOURCE GENERATOR")
    env = os.environ.copy()
    env["GIT_LFS_SKIP_SMUDGE"] = "1"
    if REPO_DIR.exists():
        run(["git", "-C", str(REPO_DIR), "fetch", "origin", BRANCH, "--depth", "1"], "GIT FETCH", env)
        run(["git", "-C", str(REPO_DIR), "checkout", BRANCH], "GIT CHECKOUT", env)
        run(["git", "-C", str(REPO_DIR), "reset", "--hard", f"origin/{BRANCH}"], "GIT RESET", env)
    else:
        run([
            "git", "clone", "--depth", "1", "--single-branch",
            "--branch", BRANCH, REPOSITORY, str(REPO_DIR),
        ], "GIT CLONE", env)

    generator = REPO_DIR / "scripts" / "visual" / "build_location_blockouts.py"
    if not generator.is_file():
        raise FileNotFoundError(f"Generator tidak ditemukan: {generator}")
    revision = subprocess.check_output(
        ["git", "-C", str(REPO_DIR), "rev-parse", "HEAD"], text=True
    ).strip()
    log(f"[OK] Source revision: {revision}")
    return generator


def prepare_blender() -> None:
    heading("MENYIAPKAN BLENDER " + BLENDER_VERSION)
    archive_path = CACHE_DIR / ARCHIVE_NAME
    if not archive_path.is_file() or archive_path.stat().st_size < 100_000_000:
        partial = archive_path.with_name(archive_path.name + ".part")
        partial.unlink(missing_ok=True)
        log(f"[INFO] Mengunduh Blender resmi: {ARCHIVE_URL}")
        urllib.request.urlretrieve(ARCHIVE_URL, partial)
        if partial.stat().st_size < 100_000_000:
            raise RuntimeError("Arsip Blender terlalu kecil; unduhan tidak lengkap.")
        partial.replace(archive_path)
    else:
        log(f"[OK] Menggunakan cache Drive: {archive_path}")

    if not BLENDER_BIN.is_file():
        log("[INFO] Mengekstrak Blender ke /content ...")
        with tarfile.open(archive_path, "r:xz") as archive:
            root = CONTENT_ROOT.resolve()
            for member in archive.getmembers():
                target = (CONTENT_ROOT / member.name).resolve()
                if target != root and root not in target.parents:
                    raise RuntimeError(f"Path arsip tidak aman: {member.name}")
            archive.extractall(CONTENT_ROOT, filter="data")

    if not BLENDER_BIN.is_file():
        raise FileNotFoundError(f"Blender binary tidak ditemukan: {BLENDER_BIN}")

    version_text = subprocess.check_output(
        [str(BLENDER_BIN), "--version"], text=True, stderr=subprocess.STDOUT
    )
    if BLENDER_VERSION not in version_text.splitlines()[0]:
        raise RuntimeError("Versi Blender hasil ekstraksi tidak sesuai.")
    log("[OK] " + version_text.splitlines()[0])

    ldd = subprocess.check_output(
        ["ldd", str(BLENDER_BIN)], text=True, stderr=subprocess.STDOUT
    )
    missing = [line.strip() for line in ldd.splitlines() if "not found" in line]
    if missing:
        raise RuntimeError("Library Blender belum lengkap:\n" + "\n".join(missing))
    log("[OK] Semua shared library Blender ditemukan.")


def generate(generator: Path, local_output: Path) -> None:
    heading("MEMBUAT TUJUH LOKASI GRAYBOX")
    local_output.mkdir(parents=True, exist_ok=False)
    command = [
        str(BLENDER_BIN), "--background", "--factory-startup",
        "--python", str(generator), "--",
        "--output", str(local_output),
        "--resolution", str(RESOLUTION),
        "--engine", RENDER_ENGINE,
    ]
    run(command, "BLENDER GENERATOR")


def validate_outputs(local_output: Path, revision: str, started: str, gpu_names: list[str]) -> dict:
    heading("VALIDASI DAN CHECKSUM")
    manifest_path = local_output / "blockout-manifest.json"
    if not manifest_path.is_file():
        raise RuntimeError("blockout-manifest.json tidak dibuat.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assets = manifest.get("assets", [])
    if len(assets) != 7:
        raise RuntimeError(f"Diharapkan 7 lokasi, ditemukan {len(assets)}.")

    checks = []
    for asset in assets:
        if asset.get("status") != "PROXY_NOT_APPROVED":
            raise RuntimeError(f"Status aset tidak aman: {asset.get('asset_id')}")
        for key in ("blend", "glb", "preview"):
            path = local_output / asset[key]
            if not path.is_file() or path.stat().st_size == 0:
                raise RuntimeError(f"File hilang/kosong: {path}")
        if (local_output / asset["glb"]).read_bytes()[:4] != b"glTF":
            raise RuntimeError(f"Header GLB tidak valid: {asset['glb']}")
        if (local_output / asset["preview"]).read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
            raise RuntimeError(f"Signature PNG tidak valid: {asset['preview']}")
        for key in ("blend", "glb", "preview"):
            path = local_output / asset[key]
            checks.append({
                "asset_id": asset["asset_id"],
                "file": path.name,
                "bytes": path.stat().st_size,
                "sha256": sha256(path),
            })

    report = {
        "run_started_utc": started,
        "run_finished_utc": datetime.now(timezone.utc).isoformat(),
        "repository": REPOSITORY,
        "branch": BRANCH,
        "git_revision": revision,
        "blender_version": BLENDER_VERSION,
        "render_engine": RENDER_ENGINE,
        "gpu": gpu_names,
        "resolution": RESOLUTION,
        "status": "GENERATED_UNREVIEWED_PROXY",
        "location_count": len(assets),
        "file_count": len(checks),
        "files": checks,
    }
    (local_output / "run-report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    log(f"[OK] {len(assets)} lokasi dan {len(checks)} file tervalidasi.")
    return report


def backup_to_drive(local_output: Path, report: dict, run_id: str) -> Path:
    heading("BACKUP HASIL KE GOOGLE DRIVE")
    destination = DRIVE_OUTPUT / run_id
    destination.mkdir(parents=True, exist_ok=False)
    drive_assets = destination / "assets"
    shutil.copytree(local_output, drive_assets)

    zip_path = destination / f"location-blockouts-{run_id}.zip"
    with zipfile.ZipFile(
        zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
    ) as archive:
        for path in sorted(drive_assets.rglob("*")):
            if path.is_file():
                archive.write(path, arcname=str(path.relative_to(destination)))

    backup_report = {
        "run_id": run_id,
        "drive_folder": str(destination),
        "zip_file": str(zip_path),
        "zip_bytes": zip_path.stat().st_size,
        "zip_sha256": sha256(zip_path),
        "status": "BACKED_UP_UNREVIEWED_PROXY",
        "generation_status": report["status"],
    }
    (destination / "drive-backup-report.json").write_text(
        json.dumps(backup_report, indent=2), encoding="utf-8"
    )
    log(json.dumps(backup_report, indent=2))
    return destination


def main() -> None:
    started = datetime.now(timezone.utc).isoformat()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    start_time = time.monotonic()
    heading("BLENDER LOCATION BLOCKOUT — COLAB")
    log(f"Run ID: {run_id}")
    gpu_names = require_environment()
    install_runtime_libraries()
    generator = checkout_source()
    revision = subprocess.check_output(
        ["git", "-C", str(REPO_DIR), "rev-parse", "HEAD"], text=True
    ).strip()
    prepare_blender()
    local_output = LOCAL_RUN / run_id / "assets"
    generate(generator, local_output)
    report = validate_outputs(local_output, revision, started, gpu_names)
    drive_destination = backup_to_drive(local_output, report, run_id)

    heading("SELESAI")
    log("[OK] Generator selesai dan backup Drive terverifikasi.")
    log(f"[OK] Lokasi: {report['location_count']}")
    log(f"[OK] File: {report['file_count']}")
    log(f"[OK] Drive: {drive_destination}")
    log(f"[OK] Durasi: {time.monotonic() - start_time:.1f} detik")
    log("[INFO] Semua lokasi tetap berstatus PROXY_NOT_APPROVED hingga review visual.")


if __name__ == "__main__":
    main()
