#!/usr/bin/env python3
"""Add deterministic humanoid armatures and deformation smoke actions to prototype scenes.

This is a rigging-preparation pass, not a production-approved deformation rig.
Disconnected blocking meshes receive smooth distance-based weights to a compact
humanoid skeleton so the first animation review can expose proportion and joint
problems before production retopology.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

CHARACTERS = (
    ("CHAR-CLARA", "Clara", -1.725),
    ("CHAR-XANDRIA", "Xandria", -0.575),
    ("CHAR-NANA", "Nana", 0.575),
    ("CHAR-KIRA", "Kira", 1.725),
)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--blend", required=True)
    parser.add_argument("--output-dir", required=True)
    return parser.parse_args(argv)


def bone_specs(cx):
    # Coordinates intentionally match the shared neutral blockout rig template.
    return [
        ("root", (cx, 0, 0.02), (cx, 0, 0.96), None),
        ("pelvis", (cx, 0, 0.86), (cx, 0, 1.05), "root"),
        ("spine", (cx, 0, 1.00), (cx, 0, 1.34), "pelvis"),
        ("chest", (cx, 0, 1.30), (cx, 0, 1.48), "spine"),
        ("neck", (cx, 0, 1.46), (cx, 0, 1.64), "chest"),
        ("head", (cx, 0, 1.64), (cx, 0, 1.98), "neck"),
        ("clavicle.L", (cx - .10, 0, 1.45), (cx - .22, 0, 1.47), "chest"),
        ("upper_arm.L", (cx - .22, 0, 1.47), (cx - .37, 0, 1.24), "clavicle.L"),
        ("forearm.L", (cx - .37, 0, 1.24), (cx - .38, 0, .98), "upper_arm.L"),
        ("hand.L", (cx - .38, 0, .98), (cx - .39, 0, .84), "forearm.L"),
        ("finger_1.L", (cx - .402, -.02, .83), (cx - .402, -.02, .77), "hand.L"),
        ("finger_2.L", (cx - .384, -.02, .83), (cx - .384, -.02, .77), "hand.L"),
        ("finger_3.L", (cx - .366, -.02, .83), (cx - .366, -.02, .77), "hand.L"),
        ("finger_4.L", (cx - .348, -.02, .83), (cx - .348, -.02, .77), "hand.L"),
        ("thumb.L", (cx - .43, -.015, .86), (cx - .455, -.02, .81), "hand.L"),
        ("clavicle.R", (cx + .10, 0, 1.45), (cx + .22, 0, 1.47), "chest"),
        ("upper_arm.R", (cx + .22, 0, 1.47), (cx + .37, 0, 1.24), "clavicle.R"),
        ("forearm.R", (cx + .37, 0, 1.24), (cx + .38, 0, .98), "upper_arm.R"),
        ("hand.R", (cx + .38, 0, .98), (cx + .39, 0, .84), "forearm.R"),
        ("finger_1.R", (cx + .348, -.02, .83), (cx + .348, -.02, .77), "hand.R"),
        ("finger_2.R", (cx + .366, -.02, .83), (cx + .366, -.02, .77), "hand.R"),
        ("finger_3.R", (cx + .384, -.02, .83), (cx + .384, -.02, .77), "hand.R"),
        ("finger_4.R", (cx + .402, -.02, .83), (cx + .402, -.02, .77), "hand.R"),
        ("thumb.R", (cx + .43, -.015, .86), (cx + .455, -.02, .81), "hand.R"),
        ("thigh.L", (cx - .10, 0, .94), (cx - .11, 0, .49), "pelvis"),
        ("shin.L", (cx - .11, 0, .49), (cx - .11, 0, .14), "thigh.L"),
        ("foot.L", (cx - .11, -.02, .14), (cx - .11, -.20, .08), "shin.L"),
        ("toe.L", (cx - .11, -.15, .08), (cx - .11, -.28, .075), "foot.L"),
        ("thigh.R", (cx + .10, 0, .94), (cx + .11, 0, .49), "pelvis"),
        ("shin.R", (cx + .11, 0, .49), (cx + .11, 0, .14), "thigh.R"),
        ("foot.R", (cx + .11, -.02, .14), (cx + .11, -.20, .08), "shin.R"),
        ("toe.R", (cx + .11, -.15, .08), (cx + .11, -.28, .075), "foot.R"),
    ]


def point_segment_distance(point, start, end):
    segment = end - start
    denom = segment.length_squared
    if denom <= 1e-12:
        return (point - start).length
    t = max(0.0, min(1.0, (point - start).dot(segment) / denom))
    return (point - (start + t * segment)).length


def build_rig(character_id, name, cx, collection):
    arm_data = bpy.data.armatures.new(f"{name} | humanoid armature")
    arm = bpy.data.objects.new(f"{name} | rig", arm_data)
    collection.objects.link(arm)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    specs = bone_specs(cx)
    for bone_name, head, tail, parent_name in specs:
        bone = arm_data.edit_bones.new(bone_name)
        bone.head = head
        bone.tail = tail
        if parent_name:
            bone.parent = arm_data.edit_bones.get(parent_name)
            bone.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.select_set(False)
    arm["character_id"] = character_id
    arm["rig_status"] = "BLOCKING_RIG_DISTANCE_WEIGHTS_REQUIRES_DEFORMATION_REVIEW"
    arm["weighting_method"] = "SMOOTH_INVERSE_DISTANCE_TO_BONE_SEGMENTS"

    converted_curve_objects = 0
    for curve_obj in [obj for obj in collection.objects if obj.type == "CURVE"]:
        bpy.ops.object.select_all(action="DESELECT")
        curve_obj.select_set(True)
        bpy.context.view_layer.objects.active = curve_obj
        bpy.ops.object.convert(target="MESH")
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(island_margin=0.02)
        bpy.ops.object.mode_set(mode="OBJECT")
        if curve_obj.data.uv_layers.active:
            curve_obj.data.uv_layers.active.name = "UVMap"
        curve_obj["uv_status"] = "SMART_PROJECTED_AFTER_CURVE_CONVERSION_REQUIRES_REVIEW"
        converted_curve_objects += 1

    bone_segments = []
    for bone_name, _, _, _ in specs:
        bone = arm_data.bones[bone_name]
        bone_segments.append((bone_name, arm.matrix_world @ bone.head_local,
                              arm.matrix_world @ bone.tail_local))

    weighted_objects = 0
    vertex_weight_sums = []
    for obj in list(collection.objects):
        if obj == arm or obj.type != "MESH" or not obj.data.vertices:
            continue
        groups = {bone_name: obj.vertex_groups.new(name=bone_name)
                  for bone_name, _, _, _ in bone_segments}
        for vertex in obj.data.vertices:
            world_point = obj.matrix_world @ vertex.co
            distances = sorted(
                ((point_segment_distance(world_point, start, end), bone_name)
                 for bone_name, start, end in bone_segments),
                key=lambda item: item[0],
            )[:3]
            raw = [(bone_name, 1.0 / max(distance, 0.035) ** 3)
                   for distance, bone_name in distances]
            total = sum(weight for _, weight in raw)
            assigned_sum = 0.0
            for bone_name, weight in raw:
                normalized = weight / total
                groups[bone_name].add([vertex.index], normalized, "REPLACE")
                assigned_sum += normalized
            vertex_weight_sums.append(assigned_sum)
        modifier = obj.modifiers.new(f"{name} | armature deformation", "ARMATURE")
        modifier.object = arm
        modifier.use_deform_preserve_volume = True
        obj.parent = arm
        obj["rig_binding"] = "AUTOMATIC_DISTANCE_WEIGHTED_BLOCKING"
        weighted_objects += 1
    minimum_weight_sum = min(vertex_weight_sums) if vertex_weight_sums else 0.0
    maximum_weight_sum = max(vertex_weight_sums) if vertex_weight_sums else 0.0
    return arm, weighted_objects, converted_curve_objects, minimum_weight_sum, maximum_weight_sum


def add_smoke_actions(arm, name):
    arm.animation_data_create()
    action = bpy.data.actions.new(f"{name} | idle-breathing-smoke")
    arm.animation_data.action = action
    spine = arm.pose.bones.get("spine")
    if spine:
        for frame, angle in ((1, 0.0), (12, math.radians(-1.2)), (24, 0.0)):
            spine.rotation_mode = "XYZ"
            spine.rotation_euler[0] = angle
            spine.keyframe_insert(data_path="rotation_euler", frame=frame, group="spine")
    action["clip_type"] = "TECHNICAL_SMOKE_TEST_NOT_FINAL_PERFORMANCE"
    action["review_status"] = "PENDING"
    breathing_track = arm.animation_data.nla_tracks.new()
    breathing_track.name = action.name
    breathing_track.strips.new(action.name, 1, action)
    arm.animation_data.action = None

    turn = bpy.data.actions.new(f"{name} | head-turn-smoke")
    arm.animation_data.action = turn
    head = arm.pose.bones.get("head")
    if head:
        head.rotation_mode = "XYZ"
        for frame, angle in ((1, 0.0), (12, math.radians(12)), (24, 0.0)):
            head.rotation_euler[2] = angle
            head.keyframe_insert(data_path="rotation_euler", frame=frame, group="head")
    turn["clip_type"] = "TECHNICAL_SMOKE_TEST_NOT_FINAL_PERFORMANCE"
    turn["review_status"] = "PENDING"
    turn_track = arm.animation_data.nla_tracks.new()
    turn_track.name = turn.name
    turn_track.strips.new(turn.name, 1, turn)
    arm.animation_data.action = None

    limbs = bpy.data.actions.new(f"{name} | limb-joint-smoke")
    arm.animation_data.action = limbs
    limb_tests = (
        ("upper_arm.L", 2, math.radians(-22)),
        ("forearm.L", 0, math.radians(-28)),
        ("thigh.R", 0, math.radians(12)),
        ("shin.R", 0, math.radians(-18)),
    )
    for bone_name, axis, amplitude in limb_tests:
        pose_bone = arm.pose.bones.get(bone_name)
        if pose_bone is None:
            continue
        pose_bone.rotation_mode = "XYZ"
        for frame, factor in ((1, 0.0), (12, 1.0), (24, 0.0)):
            pose_bone.rotation_euler[axis] = amplitude * factor
            pose_bone.keyframe_insert(
                data_path="rotation_euler", frame=frame, group=bone_name
            )
    limbs["clip_type"] = "TECHNICAL_JOINT_RANGE_SMOKE_NOT_FINAL_PERFORMANCE"
    limbs["review_status"] = "PENDING_DEFORMATION_REVIEW"
    limb_track = arm.animation_data.nla_tracks.new()
    limb_track.name = limbs.name
    limb_track.strips.new(limbs.name, 1, limbs)
    arm.animation_data.action = None
    return [action.name, turn.name, limbs.name]


def main():
    args = parse_args()
    blend_path = Path(args.blend).resolve()
    out = Path(args.output_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if not blend_path.is_file():
        raise FileNotFoundError(blend_path)
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    report = {"schema_version": "1.0.0", "status": "BLOCKING_RIGS_CREATED_PENDING_DEFORMATION_REVIEW",
              "characters": []}
    for character_id, name, cx in CHARACTERS:
        collection = bpy.data.collections.get(f"{character_id} | {name}")
        if collection is None:
            raise RuntimeError(f"Collection karakter hilang: {character_id}")
        rig, weighted, converted_curves, min_weight_sum, max_weight_sum = build_rig(character_id, name, cx, collection)
        actions = add_smoke_actions(rig, name)
        bpy.ops.object.select_all(action="DESELECT")
        for obj in collection.objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = rig
        glb_name = f"{character_id.lower()}-rigged-blocking.glb"
        bpy.ops.export_scene.gltf(
            filepath=str(out / glb_name), export_format="GLB",
            use_selection=True, export_skins=True, export_animations=True,
            export_nla_strips=True, export_current_frame=False,
        )
        report["characters"].append({
            "character_id": character_id, "rig": rig.name,
            "rigged_glb": glb_name,
            "weighted_mesh_objects": weighted,
            "converted_curve_objects": converted_curves,
            "vertex_weight_sum_min": min_weight_sum,
            "vertex_weight_sum_max": max_weight_sum,
            "weight_normalization_status": "ALL_MESH_VERTICES_NORMALIZED_TO_ONE",
            "smoke_actions": actions,
            "status": "BLOCKING_RIG_CREATED_PENDING_VISUAL_DEFORMATION_REVIEW",
            "weighting": "smooth inverse-distance weights to nearest three bone segments",
        })
    rigged_blend = out / "four-character-rigged-blocking.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(rigged_blend))
    report["blend_file"] = rigged_blend.name
    report["limitations"] = [
        "The base anatomy remains a collection of disconnected blockout primitives with provisional garment shells, not production retopology.",
        "Distance weights are an initial technical binding and require joint deformation review.",
        "Finger/thumb bones are blocking placeholders only; no detailed finger controls, facial controls, IK/FK controls, corrective shapes, or final acting animation are claimed.",
        "Canonical reference likeness and human approval remain mandatory.",
    ]
    (out / "rigging-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
