#!/usr/bin/env python3
"""Prepare a Blender reference-board workspace from canonical character sheets.

Run inside Blender's Python environment:
  blender --background --python scripts/characters/prepare_reference_workspace.py -- \
    --project-root . --output production/characters/workspace/character-references.blend

The script deliberately does not generate character geometry. It creates one scene
per canonical character, loads the actual LFS image as a reference board, and
sets up a neutral camera/light stage for subsequent human-led modeling.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

CHARACTERS = (
    ("CHAR-CLARA", "Clara", "assets/character-sheet-clara.png"),
    ("CHAR-XANDRIA", "Xandria", "assets/character-sheet-xandria.png"),
    ("CHAR-NANA", "Nana", "assets/character-sheet-nana.png"),
    ("CHAR-KIRA", "Kira", "assets/character-sheet-kira.png"),
)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", default=".")
    parser.add_argument(
        "--output",
        default="production/characters/workspace/character-references.blend",
    )
    return parser.parse_args(argv)


def is_lfs_pointer(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            head = handle.read(256)
        return b"git-lfs.github.com/spec/v1" in head
    except OSError:
        return False


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require_blender():
    try:
        import bpy  # noqa: F401
    except ImportError as exc:
        raise SystemExit("Run this script with Blender's bundled Python.") from exc


def choose_render_engine(scene) -> str:
    """Select the best Eevee engine supported by the installed Blender version."""
    available = {item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items}
    for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if candidate in available:
            scene.render.engine = candidate
            return candidate
    raise RuntimeError(
        "Blender tidak menyediakan Eevee. Engine tersedia: " + ", ".join(sorted(available))
    )


def build_scene(bpy, character_id: str, name: str, image_path: Path):
    scene = bpy.data.scenes.new(f"{character_id} | {name}")
    choose_render_engine(scene)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    collection = bpy.data.collections.new(f"REFERENCE | {character_id}")
    scene.collection.children.link(collection)

    image = bpy.data.images.load(str(image_path), check_existing=True)
    image.pack()
    board = bpy.data.objects.new(f"{character_id} | CANONICAL SHEET", None)
    board.empty_display_type = "IMAGE"
    board.data = image
    board.empty_display_size = 5.0
    board.empty_image_side = "DOUBLE_SIDED"
    board.location = (0.0, 0.0, 2.2)
    board.rotation_euler[0] = 1.57079632679
    collection.objects.link(board)
    board["asset_role"] = "canonical_character_reference"
    board["character_id"] = character_id
    board["source_file"] = image_path.as_posix()
    board.hide_render = True

    camera_data = bpy.data.cameras.new(f"{character_id} | Review Camera")
    camera = bpy.data.objects.new(f"{character_id} | Review Camera", camera_data)
    camera.location = (0.0, -10.0, 2.2)
    camera.rotation_euler = (1.57079632679, 0.0, 0.0)
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = 7.0
    collection.objects.link(camera)
    scene.camera = camera

    world = bpy.data.worlds.new(f"{character_id} | Neutral World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (
        0.18, 0.18, 0.18, 1.0
    )
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
    scene.world = world

    light_data = bpy.data.lights.new(f"{character_id} | Softbox", "AREA")
    light = bpy.data.objects.new(f"{character_id} | Softbox", light_data)
    light.location = (0.0, -4.0, 6.0)
    light_data.energy = 700
    light_data.shape = "DISK"
    light_data.size = 5.0
    collection.objects.link(light)

    scene["character_id"] = character_id
    scene["character_name"] = name
    scene["workspace_status"] = "REFERENCE_BOARD_ONLY_NO_MODEL_GEOMETRY"
    return scene


def main():
    args = parse_args()
    require_blender()
    import bpy

    root = Path(args.project_root).resolve()
    output = (root / args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    report = {
        "schema_version": "1.0.0",
        "status": "FAILED",
        "workspace_file": output.as_posix(),
        "characters": [],
    }
    missing = []
    for character_id, name, relative in CHARACTERS:
        source = root / relative
        entry = {
            "character_id": character_id,
            "name": name,
            "source": relative,
            "exists": source.is_file(),
        }
        if not source.is_file():
            entry["status"] = "MISSING_REFERENCE"
            missing.append(relative)
        elif is_lfs_pointer(source):
            entry["status"] = "LFS_POINTER_NOT_DOWNLOADED"
            missing.append(relative)
        else:
            entry["sha256"] = sha256(source)
            entry["status"] = "REFERENCE_READY"
        report["characters"].append(entry)

    if missing:
        report["missing_or_unavailable"] = missing
        report_path = output.with_suffix(".report.json")
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        raise SystemExit(
            "Canonical character images are unavailable or still LFS pointers: "
            + ", ".join(missing)
            + f". See {report_path}"
        )

    # Start with a clean file so repeated runs are deterministic.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for character_id, name, relative in CHARACTERS:
        build_scene(bpy, character_id, name, root / relative)

    bpy.ops.wm.save_as_mainfile(filepath=str(output))
    report["status"] = "REFERENCE_WORKSPACE_CREATED"
    report["scenes"] = [f"{cid} | {name}" for cid, name, _ in CHARACTERS]
    report_path = output.with_suffix(".report.json")
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
