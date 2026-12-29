#!/usr/bin/env python3
"""Generate neutral, dimension-placeholder location blockouts for Blender 4.2+.

Run:
  blender -b --python scripts/visual/build_location_blockouts.py -- --output /path/to/output

Outputs one .blend, .glb, and preview .png per location. These are graybox
layout aids only; they are not final art, approved floorplans, or story canon.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def args_after_separator():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="artifacts/location-blockouts")
    parser.add_argument("--resolution", type=int, default=960)
    parser.add_argument("--engine", choices=["BLENDER_WORKBENCH", "BLENDER_EEVEE_NEXT"], default="BLENDER_WORKBENCH", help="Workbench is recommended for headless Colab graybox previews; EEVEE requires a working GPU context.")
    return parser.parse_args(raw)


def mat(name, color, roughness=0.82, alpha=1.0):
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    material.diffuse_color = (*color, alpha)
    material.roughness = roughness
    return material


MATS = {
    "ground": mat("MAT-GRAY-Ground", (0.22, 0.24, 0.27)),
    "wall": mat("MAT-GRAY-Wall", (0.55, 0.57, 0.60)),
    "dark": mat("MAT-GRAY-Dark", (0.12, 0.14, 0.17)),
    "light": mat("MAT-GRAY-Light", (0.76, 0.78, 0.80)),
    "accent": mat("MAT-GRAY-Accent", (0.34, 0.38, 0.43)),
    "glass": mat("MAT-GRAY-Glass", (0.28, 0.36, 0.42), 0.25, 0.45),
    "foliage": mat("MAT-GRAY-Foliage", (0.20, 0.28, 0.22)),
}


def tag(obj, asset_id, role):
    obj["asset_id"] = asset_id
    obj["blockout_role"] = role
    obj["approval_status"] = "PROXY_NOT_APPROVED"
    return obj


def cube(name, loc, scale, material="wall", asset_id="BLK-GENERIC", role="mass"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(MATS[material])
    return tag(obj, asset_id, role)


def cylinder(name, loc, radius, depth, material="wall", asset_id="BLK-GENERIC", vertices=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(MATS[material])
    return tag(obj, asset_id, "cylindrical_blockout")


def plane(name, loc, scale, material="ground", asset_id="BLK-GENERIC"):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(MATS[material])
    return tag(obj, asset_id, "ground_plane")


def label_block(name, loc, width, height, material="accent", asset_id="BLK-GENERIC"):
    return cube(name, loc, (width, height, 0.12), material, asset_id, "signage_placeholder_no_text")


def reset_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)


def setup_camera(target=(0, 0, 1.5), location=(10, -14, 11), ortho=19):
    bpy.ops.object.camera_add(location=location)
    camera = bpy.context.object
    camera.name = "CAM-BLOCKOUT-OVERVIEW"
    direction = Vector(target) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = ortho
    bpy.context.scene.camera = camera
    tag(camera, "CAM-BLOCKOUT-OVERVIEW", "review_camera")
    return camera


def setup_lighting():
    bpy.ops.object.light_add(type="AREA", location=(1, -6, 12))
    key = bpy.context.object
    key.name = "LGT-BLOCKOUT-KEY"
    key.data.energy = 1800
    key.data.shape = "DISK"
    key.data.size = 10
    key.rotation_euler = (math.radians(20), 0, math.radians(10))
    tag(key, "LGT-BLOCKOUT-KEY", "neutral_review_light")
    world = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.color = (0.22, 0.22, 0.22)


def common_ground(asset_id, size=24):
    plane(f"{asset_id}-GROUND", (0, 0, -0.08), (size, size, 1), "ground", asset_id)


def build_road():
    aid = "LOC-KARANGWENI-ROAD"
    common_ground(aid, 30)
    cube("ROAD-WET-ASPHALT-PROXY", (0, 0, 0.01), (5.0, 28, 0.08), "dark", aid, "road_surface")
    for side in (-1, 1):
        for i in range(11):
            y = -12 + i * 2.4
            cylinder(f"BAMBOO-{side}-{i}-TRUNK", (side * 3.5, y, 2.2), 0.11, 4.4, "foliage", aid, 10)
            cylinder(f"BAMBOO-{side}-{i}-NODE", (side * 3.5, y, 3.1), 0.125, 0.08, "accent", aid, 10)
        cube(f"ROAD-SIGN-{side}", (side * 4.8, 5, 1.5), (0.12, 1.5, 2.8), "accent", aid, "sign_post")
    label_block("VILLAGE-SIGN-BACKPLATE", (0, 8.5, 2.5), 3.0, 1.1, "light", aid)


def build_house():
    aid = "LOC-KIRA-HOUSE"
    common_ground(aid, 22)
    # Exterior massing only. Door/window positions and floor plan remain placeholders.
    cube("HOUSE-GROUND-FLOOR-MASS", (0, 0, 1.5), (10, 8, 3), "wall", aid, "exterior_mass")
    cube("HOUSE-UPPER-FLOOR-MASS", (0, 0, 4.4), (8.5, 7.2, 2.7), "light", aid, "exterior_mass")
    cube("HOUSE-ROOF-MASS", (0, 0, 6.0), (9.4, 8.0, 0.35), "dark", aid, "roof_placeholder")
    for x in (-3.4, 3.4):
        cube(f"HOUSE-FRONT-WINDOW-{x}", (x, -4.06, 2.0), (1.3, 0.08, 1.3), "glass", aid, "window_placeholder")
    cube("HOUSE-FRONT-DOOR", (0, -4.08, 1.05), (1.1, 0.08, 2.1), "dark", aid, "door_placeholder")
    cylinder("KAMBOJA-TREE-TRUNK", (7, 2, 2.0), 0.32, 4.0, "accent", aid, 12)
    for i, (x, y, z) in enumerate(((6.0, 2.0, 4.0), (7.8, 2.3, 4.2), (7.0, 1.2, 4.5))):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.2, location=(x, y, z))
        tag(bpy.context.object, aid, f"kamboja_canopy_proxy_{i}")
        bpy.context.object.data.materials.append(MATS["foliage"])


def build_well():
    aid = "LOC-BACKYARD-WELL"
    common_ground(aid, 18)
    cylinder("WELL-OUTER-RIM", (0, 0, 0.55), 1.5, 1.0, "accent", aid, 24)
    cylinder("WELL-DARK-OPENING", (0, 0, 1.08), 1.12, 0.04, "dark", aid, 24)
    for i in range(12):
        a = math.tau * i / 12
        x, y = 1.55 * math.cos(a), 1.55 * math.sin(a)
        cube(f"WELL-STONE-{i:02d}", (x, y, 0.35), (0.55, 0.55, 0.7), "wall", aid, "moss_stone_proxy")
    for x, y in ((-4, -3), (3.5, 2.5), (-3, 4), (4, -3)):
        cylinder(f"YARD-VEGETATION-{x}-{y}", (x, y, 0.5), 0.5, 1.0, "foliage", aid, 8)


def build_school():
    aid = "LOC-OLD-SCHOOL"
    common_ground(aid, 22)
    cube("SCHOOL-BUILDING-MASS", (0, 1, 2), (12, 8, 4), "wall", aid, "school_exterior_mass")
    cube("SCHOOL-ROOF", (0, 1, 4.1), (12.8, 8.8, 0.35), "dark", aid, "roof_placeholder")
    for x in (-4, -1.3, 1.3, 4):
        cube(f"SCHOOL-WINDOW-{x}", (x, -3.08, 2.5), (1.3, 0.08, 1.3), "glass", aid, "window_placeholder")
    label_block("SCHOOL-SIGN-BACKPLATE", (0, -3.8, 4.7), 4.5, 0.8, "accent", aid)
    # Classroom shell and desk proxies, deliberately kept simple for layout review.
    cube("CLASSROOM-INTERIOR-FLOOR", (0, 0.8, 0.08), (10, 5, 0.12), "light", aid, "classroom_floor")
    cube("CLASSROOM-BLACKBOARD", (0, 3.25, 2.2), (5, 0.12, 1.5), "dark", aid, "blackboard_placeholder")
    for row in range(3):
        for col in range(4):
            x, y = -3.3 + col * 2.2, -1.0 + row * 1.35
            cube(f"DESK-{row}-{col}", (x, y, 0.75), (1.2, 0.75, 0.12), "accent", aid, "desk_proxy")
            cube(f"DESK-LEG-{row}-{col}", (x, y, 0.4), (0.08, 0.08, 0.7), "dark", aid, "desk_leg_proxy")


def build_mirror_corridor():
    aid = "LOC-MIRROR-CORRIDOR"
    common_ground(aid, 24)
    cube("CORRIDOR-FLOOR", (0, 0, 0), (4, 20, 0.15), "accent", aid, "corridor_floor")
    for side in (-1, 1):
        cube(f"CORRIDOR-WALL-{side}", (side * 2.1, 0, 1.8), (0.2, 20, 3.6), "wall", aid, "corridor_wall")
        for i in range(5):
            y = -7.5 + i * 3.5
            cube(f"MIRROR-PANEL-{side}-{i}", (side * 1.98, y, 1.8), (0.06, 1.8, 2.4), "glass", aid, "mirror_placeholder")
            cube(f"DOOR-PANEL-{side}-{i}", (side * 2.02, y + 1.1, 1.25), (0.08, 0.8, 2.5), "dark", aid, "door_placeholder")
    for y in (-7, -2, 3, 8):
        cube(f"YELLOW-LIGHT-PROXY-{y}", (0, y, 3.45), (0.7, 0.3, 0.08), "light", aid, "practical_light_placeholder")
    cube("HANDLELESS-FINAL-DOOR", (0, 9.85, 1.5), (3.5, 0.12, 3), "dark", aid, "no_handle_door")


def build_clara_porch():
    aid = "LOC-CLARA-HOME-PORCH"
    common_ground(aid, 18)
    cube("CLARA-HOME-FACADE-MASS", (0, 2, 2.2), (10, 1, 4.4), "wall", aid, "facade_placeholder")
    cube("CLARA-FRONT-DOOR", (0, 1.42, 1.2), (1.2, 0.12, 2.4), "dark", aid, "door_placeholder")
    cube("CLARA-WINDOW", (-2.7, 1.42, 2.3), (2.0, 0.08, 1.6), "glass", aid, "window_placeholder")
    cube("PORCH-PLATFORM", (0, -1.2, 0.12), (7, 5, 0.24), "accent", aid, "porch")
    cylinder("STREETLIGHT-POLE", (5, -4, 3), 0.09, 6, "dark", aid, 10)
    cylinder("STREETLIGHT-HEAD", (5, -4, 6.0), 0.3, 0.3, "light", aid, 12)


def build_coffee_shop():
    aid = "LOC-CITY-COFFEE-SHOP"
    common_ground(aid, 20)
    cube("CAFE-INTERIOR-FLOOR", (0, 0, 0.05), (12, 9, 0.1), "accent", aid, "floor")
    for x in (-5.8, 5.8):
        cube(f"CAFE-SIDE-WALL-{x}", (x, 0, 2), (0.2, 9, 4), "wall", aid, "wall")
    cube("CAFE-BACK-WALL", (0, 4.4, 2), (12, 0.2, 4), "wall", aid, "wall")
    cube("CAFE-COUNTER", (0, 2.6, 0.65), (5, 1.0, 1.3), "light", aid, "counter_proxy")
    for i, x in enumerate((-3.5, 0, 3.5)):
        cylinder(f"CAFE-TABLE-{i}", (x, -1.0, 0.9), 0.8, 0.12, "wall", aid, 20)
        for j, dx in enumerate((-0.45, 0.45)):
            cube(f"CAFE-CHAIR-{i}-{j}", (x + dx, -2.0, 0.55), (0.55, 0.55, 1.1), "dark", aid, "chair_proxy")


BUILDERS = [
    ("LOC-KARANGWENI-ROAD", build_road, (0, 0, 1.8), (12, -18, 14), 28),
    ("LOC-KIRA-HOUSE", build_house, (0, 0, 2.2), (14, -18, 13), 25),
    ("LOC-BACKYARD-WELL", build_well, (0, 0, 0.5), (9, -12, 10), 18),
    ("LOC-OLD-SCHOOL", build_school, (0, 0, 2), (15, -19, 14), 28),
    ("LOC-MIRROR-CORRIDOR", build_mirror_corridor, (0, 0, 1.5), (11, -16, 12), 25),
    ("LOC-CLARA-HOME-PORCH", build_clara_porch, (0, 0, 2), (11, -15, 11), 23),
    ("LOC-CITY-COFFEE-SHOP", build_coffee_shop, (0, 0, 1.5), (13, -17, 12), 25),
]


def main():
    options = args_after_separator()
    output = Path(options.output).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = options.engine
    if options.engine == "BLENDER_WORKBENCH":
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "MATERIAL"
        scene.display.shading.show_cavity = True
        scene.display.shading.cavity_type = "BOTH"
        scene.display.shading.curvature_ridge_factor = 1.25
        scene.display.shading.curvature_valley_factor = 1.0
        scene.display.shading.background_type = "WORLD"
    scene.render.resolution_x = options.resolution
    scene.render.resolution_y = int(options.resolution * 9 / 16)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.render.image_settings.color_mode = "RGBA"
    manifest = []

    for asset_id, builder, target, camera_pos, ortho in BUILDERS:
        reset_scene()
        builder()
        setup_camera(target, camera_pos, ortho)
        setup_lighting()
        scene.render.filepath = str(output / f"{asset_id}.png")
        bpy.ops.render.render(write_still=True)
        blend_path = output / f"{asset_id}.blend"
        glb_path = output / f"{asset_id}.glb"
        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB", use_selection=True)
        manifest.append({
            "asset_id": asset_id,
            "status": "PROXY_NOT_APPROVED",
            "blend": blend_path.name,
            "glb": glb_path.name,
            "preview": f"{asset_id}.png",
        })
        print(f"[OK] {asset_id}: {blend_path.name}, {glb_path.name}, {asset_id}.png")

    import json
    (output / "blockout-manifest.json").write_text(json.dumps({
        "schema_version": "1.0",
        "generator": "scripts/visual/build_location_blockouts.py",
        "blender_version": bpy.app.version_string,
        "status": "PROXY_NOT_APPROVED",
        "dimension_policy": "All dimensions are provisional graybox units, not measured canon.",
        "assets": manifest,
    }, indent=2), encoding="utf-8")
    print(f"[DONE] Generated {len(manifest)} location proxies in {output}")


if __name__ == "__main__":
    main()
