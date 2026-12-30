#!/usr/bin/env python3
"""Reproducible Colab orchestration for canonical character prototype production.

The runner pins Blender 4.0.2, caches its official archive on Drive, verifies all
canonical LFS references, generates a fresh run directory, validates every
artifact, and creates a portable ZIP backup. It does not claim final likeness,
production rigging, or visual approval.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

REPOSITORY = "https://github.com/bulanramadhan/Lorong-Yang-Tidak-Ada-Di-Peta.git"
BRANCH = "feature/character-pipeline-batch-completion"
WORKDIR = Path("/content/Lorong-Yang-Tidak-Ada-Di-Peta")
DRIVE_ROOT = Path("/content/drive/MyDrive/Lorong-Yang-Tidak-Ada-Di-Peta")
OUTPUT_ROOT = DRIVE_ROOT / "character-prototypes"
DRIVE_TOOLCHAIN = DRIVE_ROOT / "toolchains"
BLENDER_VERSION = "4.0.2"
BLENDER_ARCHIVE_NAME = f"blender-{BLENDER_VERSION}-linux-x64.tar.xz"
BLENDER_URL = f"https://download.blender.org/release/Blender4.0/{BLENDER_ARCHIVE_NAME}"
BLENDER_CACHE = DRIVE_TOOLCHAIN / BLENDER_ARCHIVE_NAME
BLENDER_HOME = Path("/content/colab-toolchains") / f"blender-{BLENDER_VERSION}-linux-x64"
BLENDER_BIN = BLENDER_HOME / "blender"
CHARACTER_IDS = {"CHAR-CLARA", "CHAR-XANDRIA", "CHAR-NANA", "CHAR-KIRA"}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
GLB_SIGNATURE = b"glTF"
BLEND_SIGNATURE = b"BLENDER"


class TeeStream:
    """Mirror Colab output to the live console and the persistent Drive run log."""
    def __init__(self, *streams):
        self.streams = streams

    def write(self, value: str) -> int:
        for stream in self.streams:
            stream.write(value)
            stream.flush()
        return len(value)

    def flush(self) -> None:
        for stream in self.streams:
            stream.flush()

    def isatty(self) -> bool:
        return any(getattr(stream, "isatty", lambda: False)() for stream in self.streams)


def run(command: list[str], *, cwd: Path | None = None, env: dict | None = None) -> None:
    print("\n$ " + " ".join(map(str, command)), flush=True)
    result = subprocess.run(
        command, cwd=cwd, check=False, text=True, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    if result.stdout:
        print(result.stdout, end="" if result.stdout.endswith("\n") else "\n", flush=True)
    if result.returncode:
        raise subprocess.CalledProcessError(result.returncode, command, output=result.stdout)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require_t4() -> None:
    result = subprocess.run(
        ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
        check=True, capture_output=True, text=True,
    )
    names = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    print("[GPU]", " | ".join(names), flush=True)
    if not names or not all("T4" in name.upper() for name in names):
        raise RuntimeError("GPU NVIDIA Tesla T4 wajib tersedia. Tidak ada fallback CPU.")


def ensure_blender() -> Path:
    DRIVE_TOOLCHAIN.mkdir(parents=True, exist_ok=True)
    BLENDER_HOME.parent.mkdir(parents=True, exist_ok=True)

    if not BLENDER_CACHE.is_file() or BLENDER_CACHE.stat().st_size < 100_000_000:
        partial = BLENDER_CACHE.with_suffix(BLENDER_CACHE.suffix + ".part")
        partial.unlink(missing_ok=True)
        print("[BLENDER] Mengunduh arsip resmi Blender", BLENDER_VERSION, flush=True)
        request = urllib.request.Request(
            BLENDER_URL, headers={"User-Agent": "LorongCharacterPipeline/1.0"}
        )
        with urllib.request.urlopen(request, timeout=120) as response, partial.open("wb") as out:
            shutil.copyfileobj(response, out)
        if partial.stat().st_size < 100_000_000:
            partial.unlink(missing_ok=True)
            raise RuntimeError("Arsip Blender terlalu kecil; unduhan dianggap tidak valid.")
        partial.replace(BLENDER_CACHE)
    else:
        print("[BLENDER] Menggunakan arsip Drive yang sudah tersedia.", flush=True)

    if not BLENDER_BIN.is_file():
        if BLENDER_HOME.exists():
            shutil.rmtree(BLENDER_HOME)
        with tarfile.open(BLENDER_CACHE, "r:xz") as archive:
            archive.extractall(BLENDER_HOME.parent)

    if not BLENDER_BIN.is_file():
        raise RuntimeError(f"Binary Blender tidak ditemukan: {BLENDER_BIN}")
    version = subprocess.run(
        [str(BLENDER_BIN), "--version"], check=True, capture_output=True, text=True
    ).stdout.splitlines()[0]
    print("[BLENDER_VERSION]", version, flush=True)
    if BLENDER_VERSION not in version:
        raise RuntimeError(f"Versi Blender harus {BLENDER_VERSION}; terdeteksi: {version}")
    return BLENDER_BIN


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
        raise RuntimeError(
            "Character sheet tidak terdaftar di assets/manifest.json: "
            + ", ".join(missing_ids)
        )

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
        digest = sha256(path)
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


def create_reference_comparisons(repo: Path, output: Path, source_revision: str, run_id: str) -> None:
    """Create honest side-by-side boards using the full canonical sheet and front render."""
    try:
        from PIL import Image, ImageDraw, ImageOps
    except ImportError:
        run([sys.executable, "-m", "pip", "install", "Pillow"])
        from PIL import Image, ImageDraw, ImageOps

    labels = {
        "CHAR-CLARA": "Clara",
        "CHAR-XANDRIA": "Xandria",
        "CHAR-NANA": "Nana",
        "CHAR-KIRA": "Kira",
    }
    metadata_path = output / "review-metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    by_id = {item["character_id"]: item for item in metadata.get("characters", [])}
    for character_id, name in labels.items():
        source = repo / "assets" / f"character-sheet-{name.lower()}.png"
        render = output / f"{character_id.lower()}-front.png"
        if not source.is_file() or not render.is_file():
            raise RuntimeError(f"Reference comparison source/render missing for {character_id}")
        canvas = Image.new("RGB", (2400, 1240), (24, 27, 34))
        draw = ImageDraw.Draw(canvas)
        draw.text((40, 24), f"{name} | CANONICAL REFERENCE SHEET", fill=(240, 240, 240))
        draw.text((1240, 24), f"{name} | PROCEDURAL BLOCKING FRONT", fill=(240, 240, 240))
        with Image.open(source) as image:
            reference_panel = ImageOps.contain(image.convert("RGB"), (1120, 1120))
        with Image.open(render) as image:
            render_panel = ImageOps.contain(image.convert("RGB"), (1120, 1120))
        canvas.paste(reference_panel, (40 + (1120 - reference_panel.width) // 2,
                                       80 + (1120 - reference_panel.height) // 2))
        canvas.paste(render_panel, (1240 + (1120 - render_panel.width) // 2,
                                    80 + (1120 - render_panel.height) // 2))
        filename = f"{character_id.lower()}-reference-comparison.png"
        canvas.save(output / filename, format="PNG", optimize=True)
        by_id[character_id]["comparison_image"] = filename
        by_id[character_id]["comparison_status"] = "PENDING_HUMAN_VISUAL_REVIEW"
    metadata["source_revision"] = source_revision
    metadata["run_id"] = run_id
    metadata["comparison_method"] = "FULL_CANONICAL_SHEET_AND_UNCROPPED_FRONT_RENDER_SIDE_BY_SIDE"
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")


def validate_outputs(output: Path, revision: str) -> dict:
    expected = {
        "canonical-character-references.blend": BLEND_SIGNATURE,
        "canonical-character-references.report.json": None,
        "reference-validation.json": None,
        "four-character-prototypes.blend": BLEND_SIGNATURE,
        "four-character-rigged-blocking.blend": BLEND_SIGNATURE,
        "rigging-report.json": None,
        "char-clara-rigged-blocking.glb": GLB_SIGNATURE,
        "char-xandria-rigged-blocking.glb": GLB_SIGNATURE,
        "char-nana-rigged-blocking.glb": GLB_SIGNATURE,
        "char-kira-rigged-blocking.glb": GLB_SIGNATURE,
        "character-lineup.png": PNG_SIGNATURE,
        "manifest.json": None,
        "review-metadata.json": None,
        "character-rigging.log": None,
        "character-generator.log": None,
        "reference-workspace.log": None,
        "char-clara-prototype.glb": GLB_SIGNATURE,
        "char-xandria-prototype.glb": GLB_SIGNATURE,
        "char-nana-prototype.glb": GLB_SIGNATURE,
        "char-kira-prototype.glb": GLB_SIGNATURE,
        "char-clara-front.png": PNG_SIGNATURE,
        "char-clara-side.png": PNG_SIGNATURE,
        "char-clara-back.png": PNG_SIGNATURE,
        "char-clara-three-quarter.png": PNG_SIGNATURE,
        "char-clara-face.png": PNG_SIGNATURE,
        "char-clara-accessory.png": PNG_SIGNATURE,
        "char-clara-reference-comparison.png": PNG_SIGNATURE,
        "char-xandria-front.png": PNG_SIGNATURE,
        "char-xandria-side.png": PNG_SIGNATURE,
        "char-xandria-back.png": PNG_SIGNATURE,
        "char-xandria-three-quarter.png": PNG_SIGNATURE,
        "char-xandria-face.png": PNG_SIGNATURE,
        "char-xandria-accessory.png": PNG_SIGNATURE,
        "char-xandria-reference-comparison.png": PNG_SIGNATURE,
        "char-nana-front.png": PNG_SIGNATURE,
        "char-nana-side.png": PNG_SIGNATURE,
        "char-nana-back.png": PNG_SIGNATURE,
        "char-nana-three-quarter.png": PNG_SIGNATURE,
        "char-nana-face.png": PNG_SIGNATURE,
        "char-nana-accessory.png": PNG_SIGNATURE,
        "char-nana-reference-comparison.png": PNG_SIGNATURE,
        "char-kira-front.png": PNG_SIGNATURE,
        "char-kira-side.png": PNG_SIGNATURE,
        "char-kira-back.png": PNG_SIGNATURE,
        "char-kira-three-quarter.png": PNG_SIGNATURE,
        "char-kira-face.png": PNG_SIGNATURE,
        "char-kira-accessory.png": PNG_SIGNATURE,
        "char-kira-reference-comparison.png": PNG_SIGNATURE,
    }
    missing = [name for name in expected if not (output / name).is_file()]
    if missing:
        raise RuntimeError("Output tidak lengkap: " + ", ".join(missing))

    checksums = {}
    for name, signature in expected.items():
        path = output / name
        with path.open("rb") as handle:
            header = handle.read(8)
        if signature and not header.startswith(signature):
            raise RuntimeError(f"Signature file tidak valid: {name}")
        if path.stat().st_size == 0:
            raise RuntimeError(f"Output kosong: {name}")
        checksums[name] = {
            "size_bytes": path.stat().st_size,
            "sha256": sha256(path),
        }
        print(f"[OUTPUT_OK] {name} | {path.stat().st_size:,} bytes", flush=True)

    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    generated_ids = {item.get("character_id") for item in manifest.get("characters", [])}
    if generated_ids != CHARACTER_IDS:
        raise RuntimeError(f"Daftar karakter hasil tidak lengkap: {sorted(generated_ids)}")
    for character in manifest.get("characters", []):
        views = set(character.get("render_files", {}))
        required_views = {"front", "side", "back", "three-quarter", "face", "accessory"}
        if views != required_views:
            raise RuntimeError(f"Review views tidak lengkap untuk {character.get('character_id')}: {sorted(views)}")

    review_metadata = json.loads((output / "review-metadata.json").read_text(encoding="utf-8"))
    if review_metadata.get("blender_version", "").find(BLENDER_VERSION) < 0:
        raise RuntimeError("Review metadata tidak mencatat versi Blender yang dipin.")
    if review_metadata.get("source_revision") != revision:
        raise RuntimeError("Review metadata tidak cocok dengan source revision aktif.")
    if review_metadata.get("run_id") != output.name.removeprefix("run-"):
        raise RuntimeError("Review metadata tidak cocok dengan run ID aktif.")
    review_ids = {item.get("character_id") for item in review_metadata.get("characters", [])}
    if review_ids != CHARACTER_IDS:
        raise RuntimeError(f"Review metadata tidak lengkap: {sorted(review_ids)}")
    for character in review_metadata.get("characters", []):
        if set(character.get("images", {})) != {"front", "side", "back", "three-quarter", "face", "accessory"}:
            raise RuntimeError(f"Metadata gambar review tidak lengkap: {character.get('character_id')}")
        if not character.get("comparison_image") or character.get("comparison_status") != "PENDING_HUMAN_VISUAL_REVIEW":
            raise RuntimeError(f"Reference comparison belum direkam: {character.get('character_id')}")

    rig_report = json.loads((output / "rigging-report.json").read_text(encoding="utf-8"))
    rig_ids = {item.get("character_id") for item in rig_report.get("characters", [])}
    if rig_ids != CHARACTER_IDS:
        raise RuntimeError(f"Rigging report tidak lengkap: {sorted(rig_ids)}")
    for rig_character in rig_report.get("characters", []):
        low = float(rig_character.get("vertex_weight_sum_min", 0.0))
        high = float(rig_character.get("vertex_weight_sum_max", 0.0))
        if abs(low - 1.0) > 1e-5 or abs(high - 1.0) > 1e-5:
            raise RuntimeError(f"Vertex weights tidak ternormalisasi: {rig_character.get('character_id')} [{low}, {high}]")
        if int(rig_character.get("converted_curve_objects", 0)) < 1:
            raise RuntimeError(f"Accessory curves tidak dikonversi untuk rig: {rig_character.get('character_id')}")

    def read_glb_document(path: Path) -> dict:
        data = path.read_bytes()
        if len(data) < 20 or data[:4] != GLB_SIGNATURE:
            raise RuntimeError(f"GLB header tidak valid: {path.name}")
        version, declared_length = struct.unpack_from("<II", data, 4)
        if version != 2 or declared_length != len(data):
            raise RuntimeError(f"GLB container length/version invalid: {path.name}")
        chunk_length, chunk_type = struct.unpack_from("<II", data, 12)
        if chunk_type != 0x4E4F534A or 20 + chunk_length > len(data):
            raise RuntimeError(f"GLB JSON chunk tidak valid: {path.name}")
        return json.loads(data[20:20 + chunk_length].decode("utf-8").rstrip(" \\t\\r\\n\\0"))

    for character_id in sorted(CHARACTER_IDS):
        glb_path = output / f"{character_id.lower()}-rigged-blocking.glb"
        document = read_glb_document(glb_path)
        if not document.get("skins"):
            raise RuntimeError(f"Rigged GLB tidak memiliki skin/armature: {glb_path.name}")
        animation_names = {item.get("name", "") for item in document.get("animations", [])}
        expected_animations = {
            f"{character_id.removeprefix('CHAR-').title()} | idle-breathing-smoke",
            f"{character_id.removeprefix('CHAR-').title()} | head-turn-smoke",
            f"{character_id.removeprefix('CHAR-').title()} | limb-joint-smoke",
        }
        if not expected_animations.issubset(animation_names):
            raise RuntimeError(f"Smoke actions hilang dari GLB {glb_path.name}: {sorted(animation_names)}")

    return checksums


def main() -> None:
    require_t4()
    try:
        from google.colab import drive
    except ImportError as exc:
        raise RuntimeError("Runner ini harus dijalankan di Google Colab.") from exc

    drive.mount("/content/drive")
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = OUTPUT_ROOT / f"run-{run_id}"
    output.mkdir(parents=True, exist_ok=False)
    log_path = output / "pipeline.log"
    log_handle = log_path.open("a", encoding="utf-8", buffering=1)
    original_stdout, original_stderr = sys.stdout, sys.stderr
    sys.stdout = TeeStream(original_stdout, log_handle)
    sys.stderr = TeeStream(original_stderr, log_handle)
    print("[RUN_ID]", run_id, flush=True)

    run(["apt-get", "update", "-qq"])
    run(["apt-get", "install", "-y", "git-lfs", "libx11-6", "libxi6", "libxrender1", "libxxf86vm1", "libxfixes3", "libxkbcommon0", "libsm6", "libice6", "libgl1", "libegl1", "libglib2.0-0", "libdbus-1-3", "libfontconfig1", "libfreetype6", "libxext6", "libxrandr2", "libxinerama1", "libxcursor1", "libxcomposite1"])
    run(["git", "lfs", "install", "--skip-repo"])
    blender = ensure_blender()

    if WORKDIR.exists():
        shutil.rmtree(WORKDIR)
    run(
        ["git", "clone", "--depth", "1", "--single-branch", "--branch", BRANCH,
         REPOSITORY, str(WORKDIR)],
        env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1"},
    )
    run(
        ["git", "lfs", "fetch", "origin", BRANCH, "--include=assets/character-sheet-*.png"],
        cwd=WORKDIR,
    )
    run(
        ["git", "lfs", "checkout", "assets/character-sheet-clara.png",
         "assets/character-sheet-xandria.png", "assets/character-sheet-nana.png",
         "assets/character-sheet-kira.png"],
        cwd=WORKDIR,
    )
    revision = subprocess.check_output(
        ["git", "-C", str(WORKDIR), "rev-parse", "HEAD"], text=True
    ).strip()
    print("[SOURCE_REVISION]", revision, flush=True)

    audit_script = WORKDIR / "scripts/characters/audit_character_pipeline.py"
    run([sys.executable, str(audit_script)], cwd=WORKDIR)

    verified = verify_character_references(WORKDIR)
    (output / "reference-validation.json").write_text(
        json.dumps({"source_revision": revision, "characters": verified}, indent=2),
        encoding="utf-8",
    )

    reference_builder = WORKDIR / "scripts/characters/prepare_reference_workspace.py"
    reference_output = output / "canonical-character-references.blend"
    command = [
        str(blender), "--background", "--python", str(reference_builder), "--",
        "--project-root", str(WORKDIR), "--output", str(reference_output),
    ]
    result = subprocess.run(
        command, cwd=WORKDIR, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    (output / "reference-workspace.log").write_text(result.stdout, encoding="utf-8")
    print(result.stdout[-30000:], flush=True)
    if result.returncode:
        raise RuntimeError(f"Reference workspace gagal dibuat (exit {result.returncode}).")
    if not reference_output.is_file():
        raise RuntimeError("File canonical-character-references.blend tidak terbentuk.")

    generator = WORKDIR / "scripts/characters/build_character_prototypes.py"
    command = [
        str(blender), "--background", "--python", str(generator), "--",
        "--output-dir", str(output), "--render",
    ]
    result = subprocess.run(
        command, cwd=WORKDIR, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    (output / "character-generator.log").write_text(result.stdout, encoding="utf-8")
    print(result.stdout[-30000:], flush=True)
    if result.returncode:
        raise RuntimeError(f"Blender prototype generator gagal (exit {result.returncode}).")

    create_reference_comparisons(WORKDIR, output, revision, run_id)

    rig_builder = WORKDIR / "scripts/characters/build_character_rigs.py"
    rig_command = [
        str(blender), "--background", "--python", str(rig_builder), "--",
        "--blend", str(output / "four-character-prototypes.blend"),
        "--output-dir", str(output),
    ]
    rig_result = subprocess.run(
        rig_command, cwd=WORKDIR, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    (output / "character-rigging.log").write_text(rig_result.stdout, encoding="utf-8")
    print(rig_result.stdout[-30000:], flush=True)
    if rig_result.returncode:
        raise RuntimeError(f"Blocking rig builder gagal (exit {rig_result.returncode}).")

    checksums = validate_outputs(output, revision)
    (output / "checksums.json").write_text(
        json.dumps({"source_revision": revision, "blender_version": BLENDER_VERSION,
                    "run_id": run_id, "files": checksums}, indent=2),
        encoding="utf-8",
    )
    (output / "run-summary.json").write_text(
        json.dumps({
            "run_id": run_id,
            "source_revision": revision,
            "blender_version": BLENDER_VERSION,
            "gpu": "NVIDIA Tesla T4",
            "status": "BLOCKING_MODELS_AND_RIGS_GENERATED_PENDING_VISUAL_REVIEW",
            "character_count": len(CHARACTER_IDS),
            "rigging_status": "BLOCKING_DISTANCE_WEIGHTS_PENDING_DEFORMATION_REVIEW",
            "approval": "NOT_APPROVED",
        }, indent=2),
        encoding="utf-8",
    )

    backup_dir = OUTPUT_ROOT / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup = backup_dir / f"character-prototypes-{run_id}.zip"
    with zipfile.ZipFile(backup, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(output.rglob("*")):
            if path.is_file() and path != log_path:
                archive.write(path, path.relative_to(output))
    (OUTPUT_ROOT / "latest-run.txt").write_text(
        f"{run_id}\n{output.as_posix()}\n{backup.as_posix()}\n", encoding="utf-8"
    )
    print("[DRIVE_OUTPUT]", output, flush=True)
    print("[DRIVE_BACKUP]", backup, flush=True)
    print("[STATUS] Prototype/blocking only; likeness, production deformation rigging, and visual approval remain pending.", flush=True)
    log_handle.flush()
    with zipfile.ZipFile(backup, "a", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        archive.write(log_path, "pipeline.log")
    log_handle.flush()
    log_handle.close()
    sys.stdout, sys.stderr = original_stdout, original_stderr


if __name__ == "__main__":
    main()
