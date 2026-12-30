#!/usr/bin/env python3
"""Static, Blender-independent audit for the character production pipeline."""
from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY_FILES = (
    ROOT / "scripts/characters/prepare_reference_workspace.py",
    ROOT / "scripts/characters/build_character_prototypes.py",
    ROOT / "scripts/characters/build_character_rigs.py",
    ROOT / "scripts/characters/run_character_prototypes_colab.py",
    ROOT / "scripts/characters/audit_character_pipeline.py",
)
SHELL_FILE = ROOT / "scripts/characters/blender_character_prototypes.sh"
ASSET_MANIFEST = ROOT / "assets/manifest.json"
MODEL_MANIFEST = ROOT / "production/characters/manifest.json"
EXPECTED = {
    "CHAR-CLARA": "Clara",
    "CHAR-XANDRIA": "Xandria",
    "CHAR-NANA": "Nana",
    "CHAR-KIRA": "Kira",
}
REQUIRED_OUTPUTS = {
    "canonical-character-references.blend",
    "canonical-character-references.report.json",
    "reference-validation.json",
    "four-character-prototypes.blend",
    "four-character-rigged-blocking.blend",
    "rigging-report.json",
    "char-clara-rigged-blocking.glb",
    "char-xandria-rigged-blocking.glb",
    "char-nana-rigged-blocking.glb",
    "char-kira-rigged-blocking.glb",
    "character-lineup.png",
    "manifest.json",
    "review-metadata.json",
    "reference-workspace.log",
    "character-generator.log",
    "character-rigging.log",
    "char-clara-prototype.glb",
    "char-xandria-prototype.glb",
    "char-nana-prototype.glb",
    "char-kira-prototype.glb",
    "char-clara-front.png",
    "char-clara-side.png",
    "char-clara-back.png",
    "char-clara-three-quarter.png",
    "char-clara-face.png",
    "char-clara-accessory.png",
    "char-clara-reference-comparison.png",
    "char-xandria-front.png",
    "char-xandria-side.png",
    "char-xandria-back.png",
    "char-xandria-three-quarter.png",
    "char-xandria-face.png",
    "char-xandria-accessory.png",
    "char-xandria-reference-comparison.png",
    "char-nana-front.png",
    "char-nana-side.png",
    "char-nana-back.png",
    "char-nana-three-quarter.png",
    "char-nana-face.png",
    "char-nana-accessory.png",
    "char-nana-reference-comparison.png",
    "char-kira-front.png",
    "char-kira-side.png",
    "char-kira-back.png",
    "char-kira-three-quarter.png",
    "char-kira-face.png",
    "char-kira-accessory.png",
    "char-kira-reference-comparison.png",
}


def fail(message: str) -> None:
    raise SystemExit("[FAIL] " + message)


def main() -> int:
    checks = []
    parsed = {}
    for path in PY_FILES:
        if not path.is_file():
            fail(f"Python entry point missing: {path.relative_to(ROOT)}")
        source = path.read_text(encoding="utf-8")
        try:
            parsed[path.name] = ast.parse(source, filename=str(path))
        except SyntaxError as exc:
            fail(f"Python syntax error in {path.name}:{exc.lineno}: {exc.msg}")
        checks.append(f"Python syntax: {path.name}")

    if not SHELL_FILE.is_file():
        fail("Termux launcher missing.")
    shell = SHELL_FILE.read_text(encoding="utf-8")
    if "run_character_prototypes_colab.py" not in shell:
        fail("Termux launcher does not invoke the Colab Python runner.")
    if ".ipynb" in shell or any(".ipynb" in path.read_text(encoding="utf-8") for path in PY_FILES[:-1]):
        fail("Notebook workflow detected; this pipeline must remain .sh + .py.")
    checks.append("Termux .sh -> Colab .py workflow")

    asset_data = json.loads(ASSET_MANIFEST.read_text(encoding="utf-8"))
    sheets = {
        item.get("character_id"): item
        for item in asset_data.get("assets", [])
        if item.get("category") == "character_sheet"
    }
    if set(sheets) & set(EXPECTED) != set(EXPECTED):
        fail("Asset manifest does not contain all four canonical character sheets.")
    for character_id in EXPECTED:
        item = sheets[character_id]
        if not item.get("path", "").startswith("assets/character-sheet-"):
            fail(f"Unexpected canonical reference path for {character_id}.")
        lfs = item.get("lfs", {})
        if not lfs.get("oid", "").startswith("sha256:") or not lfs.get("size_bytes"):
            fail(f"Missing LFS SHA-256/size metadata for {character_id}.")
    checks.append("Four canonical LFS reference records")

    model_data = json.loads(MODEL_MANIFEST.read_text(encoding="utf-8"))
    model_ids = {item.get("character_id") for item in model_data.get("characters", [])}
    if model_ids != set(EXPECTED):
        fail("Production character manifest IDs do not match the canonical cast.")
    checks.append("Production character manifest")

    runner = (ROOT / "scripts/characters/run_character_prototypes_colab.py").read_text(encoding="utf-8")
    version = re.search(r'^BLENDER_VERSION\s*=\s*"([^"]+)"', runner, re.M)
    if not version or version.group(1) != "4.0.2":
        fail("Colab runner must pin Blender 4.0.2.")
    if 'BRANCH = "feature/character-pipeline-batch-completion"' not in runner:
        fail("Colab runner must clone the exact feature branch containing this batch.")
    if "build_character_rigs.py" not in runner:
        fail("Colab runner does not invoke the blocking rig builder.")
    if "create_reference_comparisons" not in runner or "FULL_CANONICAL_SHEET_AND_UNCROPPED_FRONT_RENDER_SIDE_BY_SIDE" not in runner:
        fail("Colab runner does not create canonical-sheet comparison boards.")
    if "class TeeStream" not in runner or 'archive.write(log_path, "pipeline.log")' not in runner:
        fail("Colab runner does not persist full run logs to Drive and the ZIP backup.")
    for filename in REQUIRED_OUTPUTS:
        if filename not in runner:
            fail(f"Colab validation list is missing expected output: {filename}")
    checks.append("Pinned Blender runtime and output contract")

    generator = (ROOT / "scripts/characters/build_character_prototypes.py").read_text(encoding="utf-8")
    if "-prototype.glb" not in generator or "-front.png" not in generator:
        fail("Generator does not declare GLB and front review render output stems.")
    if "def unwrap_character_meshes(collection)" not in generator or "bpy.ops.uv.smart_project" not in generator:
        fail("Generator does not create UV maps for character mesh objects.")
    if '"uv_status":"SMART_PROJECTED_BLOCKING_UV_REQUIRES_REVIEW"' not in generator:
        fail("Generator does not record provisional UV review status.")
    for view in ("front", "side", "back", "three-quarter", "face", "accessory"):
        if f'"{view}":' not in generator:
            fail(f"Generator is missing the {view} review camera.")
    if "scene.render.filepath = str(out / filename)" not in generator:
        fail("Generator does not render the per-character review images.")
    if '"render_file":f\'{spec["id"].lower()}-front.png\' if a.render else None' not in generator:
        fail("Character render manifest must only declare front images when rendering is enabled.")
    rig_builder = ROOT / "scripts/characters/build_character_rigs.py"
    rig_source = rig_builder.read_text(encoding="utf-8")
    for required in ("root", "spine", "chest", "clavicle.L", "head", "upper_arm.L", "finger_1.L", "toe.R", "thigh.R", "idle-breathing-smoke", "head-turn-smoke", "limb-joint-smoke", "nla_tracks.new()", "export_nla_strips=True", "export_current_frame=False", "ALL_MESH_VERTICES_NORMALIZED_TO_ONE", "vertex_weight_sum_min", "converted_curve_objects", "bpy.ops.object.convert(target=\"MESH\")", "bpy.ops.uv.smart_project(island_margin=0.02)"):
        if required not in rig_source:
            fail(f"Blocking rig builder is missing required element: {required}")
    checks.append("Generator, rig builder, and runner output contract")

    spec_path = ROOT / "docs/production/character-modeling-spec.md"
    if not spec_path.is_file():
        fail("Detailed character modeling specification is missing.")
    spec = spec_path.read_text(encoding="utf-8")
    for name in EXPECTED.values():
        if f"### {name}" not in spec:
            fail(f"Detailed modeling brief is missing for {name}.")
    for gate in ("REF", "BLOCK", "HIGH", "RETOPO", "LOOK", "RIG", "ANIM", "EXPORT", "APPROVED"):
        if f"| {gate} |" not in spec:
            fail(f"Modeling specification is missing production stage {gate}.")
    checks.append("Detailed per-character briefs and production acceptance gates")

    print("[OK] Character pipeline static audit passed.")
    for item in checks:
        print("[OK]", item)
    print(f"[SUMMARY] {len(checks)} checks passed; Blender runtime/render not executed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
