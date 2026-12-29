#!/usr/bin/env python3
"""Probe Git LFS media assets and build review contact sheets.

Requires: git-lfs, ffmpeg (ffprobe + ffmpeg), Pillow.
Run from repository root after: git lfs pull
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "assets" / "manifest.json"
OUT = ROOT / "artifacts" / "media-review"


def run(args: list[str]) -> str:
    p = subprocess.run(args, cwd=ROOT, text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    if p.returncode:
        raise RuntimeError(p.stderr.strip() or "command failed: " + " ".join(args))
    return p.stdout


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path: Path) -> dict:
    raw = run(["ffprobe", "-v", "error", "-show_format", "-show_streams",
               "-of", "json", str(path)])
    data = json.loads(raw)
    video = next((x for x in data.get("streams", []) if x.get("codec_type") == "video"), None)
    audio = [x for x in data.get("streams", []) if x.get("codec_type") == "audio"]
    result = {
        "path": str(path.relative_to(ROOT)),
        "file_size_bytes": path.stat().st_size,
        "sha256": sha256(path),
        "format": data.get("format", {}).get("format_name"),
        "duration_seconds": float(data.get("format", {}).get("duration", 0) or 0),
        "video": None,
        "audio_streams": len(audio),
        "audio_codecs": [x.get("codec_name") for x in audio],
    }
    if video:
        result["video"] = {
            "codec": video.get("codec_name"),
            "width": video.get("width"),
            "height": video.get("height"),
            "frame_rate": video.get("avg_frame_rate") or video.get("r_frame_rate"),
            "frame_count": int(video.get("nb_frames")) if str(video.get("nb_frames", "")).isdigit() else None,
            "pixel_format": video.get("pix_fmt"),
        }
    return result


def make_contact_sheets(records: list[dict]) -> dict:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return {"status": "skipped", "reason": "Pillow is not installed"}
    OUT.mkdir(parents=True, exist_ok=True)
    images = []
    for item in records:
        p = ROOT / item["path"]
        if p.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            continue
        try:
            im = Image.open(p).convert("RGB")
            im.thumbnail((480, 320))
            images.append((item["path"], im.copy()))
        except Exception as exc:
            item["image_preview_error"] = str(exc)
    if images:
        w, h = 520, 370
        sheet = Image.new("RGB", (w * 2, h * ((len(images) + 1) // 2)), "white")
        draw = ImageDraw.Draw(sheet)
        for i, (name, im) in enumerate(images):
            x, y = (i % 2) * w, (i // 2) * h
            sheet.paste(im, (x + (w - im.width) // 2, y + 8))
            draw.text((x + 12, y + 335), name, fill="black")
        sheet.save(OUT / "images-contact-sheet.jpg", quality=90)

    video_frames = []
    for item in records:
        if not item.get("video"):
            continue
        p = ROOT / item["path"]
        duration = max(0.0, item.get("duration_seconds", 0))
        if duration <= 0:
            continue
        for ratio in (0.1, 0.5, 0.9):
            target = OUT / (p.stem.replace(" ", "_") + f"-{int(ratio*100)}.jpg")
            try:
                run(["ffmpeg", "-y", "-ss", str(duration * ratio), "-i", str(p),
                     "-frames:v", "1", "-vf", "scale=480:-2", str(target)])
                im = Image.open(target).convert("RGB")
                im.thumbnail((480, 270))
                video_frames.append((f'{item["path"]} @ {ratio:.0%}', im.copy()))
            except Exception as exc:
                item.setdefault("frame_extract_errors", []).append(str(exc))
    if video_frames:
        w, h = 520, 320
        sheet = Image.new("RGB", (w * 2, h * ((len(video_frames) + 1) // 2)), "white")
        draw = ImageDraw.Draw(sheet)
        for i, (name, im) in enumerate(video_frames):
            x, y = (i % 2) * w, (i // 2) * h
            sheet.paste(im, (x + (w - im.width) // 2, y + 4))
            draw.text((x + 12, y + 286), name[:78], fill="black")
        sheet.save(OUT / "videos-contact-sheet.jpg", quality=88)
    return {"status": "created", "image_frames": len(images),
            "video_frames": len(video_frames), "output_dir": str(OUT.relative_to(ROOT))}


def main() -> int:
    if not MANIFEST.exists():
        print(f"Manifest not found: {MANIFEST}", file=sys.stderr)
        return 2
    for tool in ("ffprobe", "ffmpeg"):
        if not shutil.which(tool):
            print(f"Missing dependency: {tool}", file=sys.stderr)
            return 2
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    results, failures = [], []
    for asset in manifest.get("assets", []):
        path = ROOT / asset["path"]
        row = {"asset_id": asset["asset_id"], "path": asset["path"],
               "category": asset.get("category"), "episode_ids": asset.get("episode_ids", []),
               "scene_ids": asset.get("scene_ids", [])}
        if not path.is_file():
            row["status"] = "missing_or_lfs_not_pulled"
            failures.append(row)
            results.append(row)
            continue
        try:
            row.update(probe(path))
            row["status"] = "probed"
        except Exception as exc:
            row["status"] = "probe_failed"
            row["error"] = str(exc)
            failures.append(row)
        results.append(row)
    sheet = make_contact_sheets(results)
    OUT.mkdir(parents=True, exist_ok=True)
    report = {
        "schema_version": "1.0.0",
        "manifest": "assets/manifest.json",
        "tooling": {name: run([name, "-version"]).splitlines()[0]
                    for name in ("ffprobe", "ffmpeg")},
        "asset_count": len(results),
        "probed_count": sum(x.get("status") == "probed" for x in results),
        "failed_count": len(failures),
        "contact_sheets": sheet,
        "assets": results,
        "failures": failures,
    }
    target = OUT / "probe-report.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"report": str(target.relative_to(ROOT)),
                      "probed": report["probed_count"], "failed": report["failed_count"],
                      "contact_sheets": sheet}, ensure_ascii=False, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
