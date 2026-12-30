#!/usr/bin/env python3
"""Build stylized semi-realistic 3D character prototypes in Blender.

Usage:
  blender --background --python scripts/characters/build_character_prototypes.py -- \
    --output-dir production/characters/generated

This creates editable Blender geometry, a .blend project, GLB exports, and
turntable renders. It is a first modeling pass based on documented canonical
silhouettes and costume cues; it is NOT a likeness-approved final character.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

SEED = 42017
CHARACTERS = [
    {
        "id": "CHAR-CLARA", "name": "Clara", "blockout_reference_height_m": 1.70,
        "skin": (0.42, 0.42, 0.42, 1), "hair": (0.018, 0.014, 0.012, 1),
        "top": (0.82, 0.83, 0.79, 1), "bottom": (0.045, 0.052, 0.065, 1),
        "accent": (0.22, 0.12, 0.085, 1), "kind": "clara"
    },
    {
        "id": "CHAR-XANDRIA", "name": "Xandria", "blockout_reference_height_m": 1.70,
        "skin": (0.42, 0.42, 0.42, 1), "hair": (0.014, 0.012, 0.011, 1),
        "top": (0.025, 0.028, 0.034, 1), "bottom": (0.28, 0.29, 0.31, 1),
        "accent": (0.48, 0.46, 0.42, 1), "kind": "xandria"
    },
    {
        "id": "CHAR-NANA", "name": "Nana", "blockout_reference_height_m": 1.70,
        "skin": (0.42, 0.42, 0.42, 1), "hair": (0.025, 0.021, 0.02, 1),
        "top": (0.055, 0.06, 0.07, 1), "bottom": (0.88, 0.87, 0.82, 1),
        "accent": (0.78, 0.77, 0.73, 1), "kind": "nana"
    },
    {
        "id": "CHAR-KIRA", "name": "Kira", "blockout_reference_height_m": 1.70,
        "skin": (0.42, 0.42, 0.42, 1), "hair": (0.014, 0.012, 0.011, 1),
        "top": (0.025, 0.028, 0.034, 1), "bottom": (0.035, 0.04, 0.05, 1),
        "accent": (0.62, 0.075, 0.055, 1), "kind": "kira"
    },
]

def args_parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--output-dir", default="production/characters/generated")
    p.add_argument("--render", action="store_true")
    p.add_argument("--resolution", type=int, default=1200)
    return p.parse_args(argv)

def material(name, color, roughness=0.72, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = color
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = color
    bs.inputs["Roughness"].default_value = roughness
    bs.inputs["Metallic"].default_value = metallic
    return m

def finish(obj, mat, bevel=0.0):
    if mat:
        obj.data.materials.append(mat)
    if bevel and obj.type == "MESH":
        mod = obj.modifiers.new("Soft tailored edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

def ellipsoid(name, loc, scale, mat, coll, rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    if rot:
        o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for f in o.data.polygons:
        f.use_smooth = True
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o)
    return finish(o, mat)

def cube(name, loc, scale, mat, coll, bevel=0.035, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    if rot:
        o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o)
    return finish(o, mat, bevel)

def cylinder(name, loc, radius, depth, mat, coll, rot=None, vertices=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o = bpy.context.object
    o.name = name
    if rot:
        o.rotation_euler = rot
    for f in o.data.polygons:
        f.use_smooth = True
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o)
    return finish(o, mat, 0.012)

def curve_line(name, points, bevel, mat, coll, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(points)-1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
    sp.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, cu)
    coll.objects.link(ob)
    return finish(ob, mat)

def garment_loft(name, rings, mat, coll, x_offset=0.0, segments=32, thickness=0.012):
    """Create a closed, softly shaded tailored garment shell from elliptical Z rings.

    Each ring is (z, center_x, radius_x, radius_y). This produces actual garment
    volume/silhouette rather than relying solely on colored body primitives.
    """
    vertices = []
    faces = []
    for z, center_x, radius_x, radius_y in rings:
        for index in range(segments):
            angle = 2.0 * math.pi * index / segments
            vertices.append((
                x_offset + center_x + math.cos(angle) * radius_x,
                math.sin(angle) * radius_y,
                z,
            ))
    for ring_index in range(len(rings) - 1):
        base = ring_index * segments
        next_base = (ring_index + 1) * segments
        for index in range(segments):
            nxt = (index + 1) % segments
            faces.append((base + index, base + nxt, next_base + nxt, next_base + index))
    faces.append(tuple(reversed(range(segments))))
    last = (len(rings) - 1) * segments
    faces.append(tuple(last + index for index in range(segments)))
    mesh = bpy.data.meshes.new(f"{name} | garment mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    solidify = obj.modifiers.new("Fabric thickness", "SOLIDIFY")
    solidify.thickness = thickness
    solidify.offset = 0.0
    bevel = obj.modifiers.new("Soft fabric edges", "BEVEL")
    bevel.width = 0.006
    bevel.segments = 2
    obj["construction"] = "PROCEDURAL_TAILORED_GARMENT_SHELL"
    return obj


def garment_sleeve(name, start, end, start_radius, end_radius, mat, coll, segments=20):
    """Build a tapered sleeve around an arm segment with a stable local frame."""
    start_v = Vector(start)
    end_v = Vector(end)
    axis = (end_v - start_v).normalized()
    reference = Vector((0.0, 1.0, 0.0))
    side = axis.cross(reference).normalized()
    if side.length < 1e-6:
        side = axis.cross(Vector((1.0, 0.0, 0.0))).normalized()
    depth = axis.cross(side).normalized()
    vertices = []
    faces = []
    for center, radius in ((start_v, start_radius), (start_v.lerp(end_v, 0.33), start_radius * 0.94),
                           (start_v.lerp(end_v, 0.72), end_radius * 1.04), (end_v, end_radius)):
        for index in range(segments):
            angle = 2.0 * math.pi * index / segments
            point = center + side * (math.cos(angle) * radius) + depth * (math.sin(angle) * radius * 0.92)
            vertices.append(tuple(point))
    for ring_index in range(3):
        base, next_base = ring_index * segments, (ring_index + 1) * segments
        for index in range(segments):
            nxt = (index + 1) % segments
            faces.append((base + index, base + nxt, next_base + nxt, next_base + index))
    faces.extend((tuple(reversed(range(segments))),
                  tuple(3 * segments + index for index in range(segments))))
    mesh = bpy.data.meshes.new(f"{name} | sleeve mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    solidify = obj.modifiers.new("Sleeve fabric thickness", "SOLIDIFY")
    solidify.thickness = 0.01
    obj["construction"] = "TAPERED_SLEEVE_SHELL"
    return obj


def add_tailoring_details(name, center_x, top_z, bottom_z, mat, coll, x_offset):
    """Subtle seam/fold guides; these remain review geometry, not final stitching."""
    for side in (-1, 1):
        points = [
            (x_offset + center_x + side * 0.12, -0.118, top_z),
            (x_offset + center_x + side * 0.13, -0.132, (top_z + bottom_z) * 0.5),
            (x_offset + center_x + side * 0.105, -0.12, bottom_z),
        ]
        curve_line(f"{name} | temporary seam guide {side}", points, 0.0025, mat, coll)


def unwrap_character_meshes(collection):
    """Create deterministic UV maps for every mesh object in a character collection."""
    unwrapped = 0
    for obj in list(collection.objects):
        if obj.type != "MESH" or not obj.data.polygons:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(island_margin=0.02)
        bpy.ops.object.mode_set(mode="OBJECT")
        if obj.data.uv_layers.active:
            obj.data.uv_layers.active.name = "UVMap"
        obj["uv_status"] = "SMART_PROJECTED_BLOCKING_UV_REQUIRES_TEXEL_AND_SEAM_REVIEW"
        unwrapped += 1
    bpy.ops.object.select_all(action="DESELECT")
    return unwrapped


def make_character(spec, root, x_offset):
    kind, name = spec["kind"], spec["name"]
    coll = bpy.data.collections.new(f'{spec["id"]} | {name}')
    root.children.link(coll)
    coll["proportions_status"] = "TEMPORARY_BLOCKOUT_SCALE_NOT_REFERENCE_MEASURED"
    coll["canonical_reference_required"] = True
    def at(p): return (p[0]+x_offset, p[1], p[2])
    skin = material(f"{name} | skin", spec["skin"], 0.62)
    skin["palette_status"] = "TEMPORARY_NEUTRAL_BLOCKING_MATERIAL_NOT_REFERENCE_SAMPLED"
    hair = material(f"{name} | hair", spec["hair"], 0.48)
    top = material(f"{name} | upper garment", spec["top"], 0.84)
    bottom = material(f"{name} | lower garment", spec["bottom"], 0.82)
    accent = material(f"{name} | signature accent", spec["accent"], 0.75)
    accent["palette_status"] = "PROVISIONAL_ACCENT_REFERENCE_COLOR_REVIEW_REQUIRED"
    shoe = material(f"{name} | footwear", (0.42,0.42,0.42,1), 0.72)
    shoe["palette_status"] = "TEMPORARY_NEUTRAL_PLACEHOLDER_NOT_REFERENCE_SAMPLED"
    eye = material(f"{name} | eyes", (0.018,0.012,0.01,1), 0.28)
    white = material(f"{name} | eye highlights", (0.92,0.88,0.8,1), 0.3)
    metal = material(f"{name} | hardware", (0.22,0.23,0.24,1), 0.35, 0.65)
    # Height normalized around a 1.7m stylized human.
    s = spec["blockout_reference_height_m"] / 1.7  # neutral scene scale, not canonical stature
    def E(n, p, sc, m, rot=None): return ellipsoid(f"{name} | {n}", at((p[0],p[1],p[2]*s)), (sc[0]*s,sc[1]*s,sc[2]*s),m,coll,rot)
    def C(n, p, sc, m, b=0.03, rot=None): return cube(f"{name} | {n}", at((p[0],p[1],p[2]*s)), (sc[0]*s,sc[1]*s,sc[2]*s),m,coll,b*s,rot)
    def Y(n,p,r,d,m,rot=None): return cylinder(f"{name} | {n}",at((p[0],p[1],p[2]*s)),r*s,d*s,m,coll,rot)
    # Shoes, legs, torso and neck.
    for side, xx in (("L",-0.105),("R",0.105)):
        E(f"{side} shoe",(xx,-0.035,0.09),(0.105,0.19,0.075),shoe)
        E(f"{side} lower leg",(xx,0,0.39),(0.075,0.085,0.29),bottom)
        E(f"{side} upper leg",(xx*0.92,0,0.76),(0.105,0.105,0.28),bottom)
    E("pelvis",(0,0,0.96),(0.205,0.12,0.16),bottom)
    E("torso",(0,0,1.25),(0.235,0.135,0.31),top)
    E("neck",(0,0,1.57),(0.075,0.075,0.095),skin)
    # Arms, slightly relaxed away from body.
    for side, xx, sign in (("L",-0.30,-1),("R",0.30,1)):
        E(f"{side} shoulder",(xx,0,1.48),(0.115,0.12,0.14),top)
        E(f"{side} upper sleeve",(xx+sign*0.035,0,1.32),(0.085,0.09,0.22),top, (0,sign*0.10,sign*0.10))
        E(f"{side} forearm",(xx+sign*0.065,-0.005,1.08),(0.067,0.07,0.22),skin, (0,sign*0.05,sign*0.08))
        E(f"{side} hand",(xx+sign*0.075,-0.012,0.88),(0.065,0.055,0.085),skin)
        hand_x = xx + sign * 0.075
        for finger_index, spread in enumerate((-0.027, -0.009, 0.009, 0.027)):
            E(f"{side} finger {finger_index+1} proximal",
              (hand_x + spread, -0.025, 0.825),
              (0.012, 0.014, 0.038), skin, (0.08, 0.0, -sign * 0.06))
            E(f"{side} finger {finger_index+1} tip",
              (hand_x + spread * 1.08, -0.028, 0.785),
              (0.010, 0.012, 0.025), skin)
        E(f"{side} thumb",
          (hand_x + sign * 0.055, -0.018, 0.855),
          (0.018, 0.018, 0.045), skin, (0.0, sign * 0.25, sign * 0.55))
    # Structured garment shells sit over the neutral anatomy blockout.
    # Their silhouettes are intentionally provisional until the canonical sheets
    # are measured and compared in Blender.
    if kind == "clara":
        garment_loft(
            f"{name} | tailored shirt shell",
            [(1.02, 0.0, 0.185, 0.105), (1.12, 0.0, 0.205, 0.122),
             (1.34, 0.0, 0.225, 0.13), (1.49, 0.0, 0.19, 0.11),
             (1.54, 0.0, 0.105, 0.085)],
            top, coll, x_offset,
        )
    elif kind in ("xandria", "kira"):
        garment_loft(
            f"{name} | hoodie torso shell",
            [(1.00, 0.0, 0.19, 0.12), (1.10, 0.0, 0.22, 0.14),
             (1.34, 0.0, 0.245, 0.15), (1.49, 0.0, 0.205, 0.13),
             (1.56, 0.0, 0.13, 0.105)],
            top, coll, x_offset,
        )
    for side, xx, sign in (("L", -0.30, -1), ("R", 0.30, 1)):
        if kind in ("clara", "xandria", "kira"):
            garment_sleeve(
                f"{name} | {side} tailored sleeve",
                (x_offset + xx, 0.0, 1.48),
                (x_offset + xx + sign * 0.09, -0.005, 1.105),
                0.105 if kind != "clara" else 0.098,
                0.072, top, coll,
            )
    # Separate trouser legs create a more readable garment silhouette than skin-colored limbs.
    if kind in ("clara", "xandria", "kira"):
        leg_radius = 0.105 if kind == "xandria" else 0.086
        for side, xx in (("L", -0.105), ("R", 0.105)):
            garment_sleeve(
                f"{name} | {side} trouser leg",
                (x_offset + xx * 0.92, 0.0, 0.96),
                (x_offset + xx, -0.005, 0.12),
                leg_radius, 0.075 if kind == "xandria" else 0.063,
                bottom, coll, segments=24,
            )
    else:
        garment_loft(
            f"{name} | long dress outer shell",
            [(0.16, 0.0, 0.15, 0.12), (0.34, 0.0, 0.205, 0.14),
             (0.62, 0.0, 0.235, 0.15), (0.88, 0.0, 0.225, 0.14),
             (1.08, 0.0, 0.205, 0.13)],
            bottom, coll, x_offset, segments=40, thickness=0.018,
        )
    if kind in ("xandria", "kira"):
        # Hood volume is retained as a separate adjustable garment component.
        garment_loft(
            f"{name} | hood collar shell",
            [(1.42, 0.0, 0.16, 0.105), (1.50, 0.0, 0.19, 0.12),
             (1.61, 0.0, 0.15, 0.105)],
            accent, coll, x_offset, segments=28,
        )

    # Head and facial planes; deliberately neutral, ready for likeness refinement.
    E("head",(0,-0.012,1.78),(0.145,0.14,0.205),skin)
    E("jaw",(0,-0.025,1.68),(0.112,0.12,0.095),skin)
    E("nose",(0,-0.145,1.77),(0.027,0.035,0.052),skin)
    for side, xx in (("L",-0.055),("R",0.055)):
        E(f"{side} ear",(xx*2.6,-0.005,1.79),(0.027,0.035,0.045),skin)
        E(f"{side} eye white",(xx,-0.137,1.825),(0.032,0.014,0.022),white)
        E(f"{side} iris",(xx,-0.151,1.824),(0.014,0.009,0.015),eye)
        E(f"{side} brow",(xx,-0.145,1.866),(0.037,0.012,0.009),hair, (0,0,(-0.08 if side=="L" else 0.08)))
    curve_line(f"{name} | mouth", [at((-0.035,-0.151,1.716*s)),at((0,-0.16,1.708*s)),at((0.035,-0.151,1.716*s))],0.006,eye,coll)
    # Signature hair / head covering.
    if kind == "nana":
        hijab = material("Nana | white hijab", (0.92,0.92,0.90,1), 0.88)
        hijab["palette_status"] = "TEMPORARY_WHITE_BASE_NOT_REFERENCE_SAMPLED"
        E("hijab crown",(0,0.005,1.89),(0.165,0.155,0.16),hijab)
        E("hijab side L",(-0.115,-0.012,1.76),(0.065,0.115,0.19),hijab)
        E("hijab side R",(0.115,-0.012,1.76),(0.065,0.115,0.19),hijab)
        E("hijab drape",(0,-0.035,1.60),(0.19,0.105,0.18),hijab)
    elif kind == "clara":
        E("bob hair cap",(0,0.015,1.91),(0.16,0.15,0.13),hair)
        for xx in (-0.125,0.125):
            E("bob side lock",(xx,0.005,1.79),(0.055,0.12,0.17),hair)
        E("fringe",(0,-0.12,1.91),(0.13,0.045,0.06),hair)
    elif kind == "xandria":
        E("hair cap",(0,0.025,1.92),(0.16,0.15,0.13),hair)
        # Messy, irregular locks are a confirmed Xandria silhouette cue.
        random.seed(SEED + 1)
        for i in range(9):
            xx=random.uniform(-0.13,0.13)
            yy=random.uniform(-0.07,0.08)
            zz=random.uniform(1.94,2.02)
            E(f"hair lock {i+1}",(xx,yy,zz),(0.045,0.055,0.105),hair,(random.uniform(-0.3,0.3),random.uniform(-0.4,0.4),random.uniform(-0.4,0.4)))
    elif kind == "kira":
        # Black hair is confirmed; exact hairstyle remains a neutral placeholder
        # until the canonical sheet is visually inspected.
        hair_cap = E("neutral hair cap - silhouette pending reference", (0,0.025,1.92), (0.16,0.15,0.13), hair)
        hair_cap["hairstyle_status"] = "NEUTRAL_PLACEHOLDER_REFERENCE_SHAPE_PENDING"
    if kind == "kira":
        # Glasses are a confirmed identity cue; frame profile remains provisional.
        for xx in (-0.052,0.052):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.038*s,minor_radius=0.006*s,major_segments=24,minor_segments=8,location=at((xx,-0.158,1.825*s)))
            rim=bpy.context.object; rim.name=f"{name} | glasses rim"
            for c in list(rim.users_collection): c.objects.unlink(rim)
            coll.objects.link(rim); finish(rim,metal)
            temple_start = (xx + (-0.034 if xx < 0 else 0.034), -0.155, 1.825*s)
            temple_end = (xx + (-0.145 if xx < 0 else 0.145), 0.018, 1.80*s)
            curve_line(f"{name} | glasses temple", [at(temple_start), at(temple_end)], 0.006, metal, coll)
        curve_line(f"{name} | glasses bridge",[at((-0.014,-0.16,1.825*s)),at((0,-0.165,1.827*s)),at((0.014,-0.16,1.825*s))],0.005,metal,coll)
    # Character-specific clothing and accessories.
    if kind == "clara":
        C("shirt collar L",(-0.055,-0.13,1.49),(0.09,0.035,0.07),white if False else top,0.008, (0,0,-0.25))
        C("shirt collar R",(0.055,-0.13,1.49),(0.09,0.035,0.07),top,0.008,(0,0,0.25))
        C("loose tie",(0,-0.151,1.34),(0.045,0.025,0.23),accent,0.008)
        C("tie knot",(0,-0.16,1.475),(0.05,0.035,0.045),accent,0.008)
        backpack = E("backpack body",(0,0.145,1.28),(0.19,0.09,0.25),accent)
        backpack["color_status"] = "UNCONFIRMED_NEUTRAL_ACCENT_PLACEHOLDER"
        for xx in (-0.15,0.15):
            strap_points = [at((xx*0.75,-0.11,1.48*s)),at((xx*0.85,-0.14,1.22*s)),at((xx*0.65,-0.12,1.08*s))]
            curve_line(f"{name} | backpack strap",strap_points,0.018,accent,coll)
            curve_line(f"{name} | backpack strap edge",[(p[0] + (0.008 if xx > 0 else -0.008), p[1] - 0.006, p[2]) for p in strap_points],0.0025,metal,coll)
    elif kind == "xandria":
        # Hood volume and chest graphic, no invented readable logo.
        E("hood behind neck",(0,0.095,1.51),(0.19,0.105,0.17),accent)
        graphic = C("graphic placement placeholder - replace from canonical sheet",(0,-0.141,1.29),(0.15,0.012,0.11),accent,0.012)
        graphic["graphic_status"] = "PLACEHOLDER_NOT_CANONICAL_ARTWORK"
        curve_line(f"{name} | drawstring L",[at((-0.035,-0.153,1.48*s)),at((-0.045,-0.16,1.34*s))],0.004,metal,coll)
        curve_line(f"{name} | drawstring R",[at((0.035,-0.153,1.48*s)),at((0.045,-0.16,1.34*s))],0.004,metal,coll)
    elif kind == "nana":
        # Long dress over the lower body, outer layer, cross-body strap, prayer beads.
        E("long white dress",(0,-0.004,0.78),(0.25,0.145,0.42),bottom)
        E("black outer layer",(0,-0.12,1.30),(0.245,0.035,0.27),top)
        curve_line(f"{name} | bag strap",[at((-0.17,-0.17,1.48*s)),at((-0.12,-0.19,1.18*s)),at((0.10,-0.18,0.94*s))],0.018,accent,coll)
        bag = E("crossbody bag",(0.15,-0.18,0.92),(0.105,0.055,0.12),accent)
        bag["color_status"] = "UNCONFIRMED_NEUTRAL_ACCENT_PLACEHOLDER"
        bead_points = []
        for i in range(13):
            a=math.pi*0.08 + i*(math.pi*0.84/12)
            point = (0.19+0.045*math.cos(a),-0.205,1.02+0.075*math.sin(a))
            bead_points.append(at((point[0], point[1], point[2]*s)))
            E(f"prayer bead {i+1}",point,(0.012,0.012,0.012),metal)
        curve_line(f"{name} | prayer bead connecting strand",bead_points,0.003,accent,coll)
    elif kind == "kira":
        E("hood behind neck",(0,0.095,1.51),(0.19,0.105,0.17),accent)
        # Red abstract motif, deliberately no text or unverified logo.
        graphic = C("red graphic placement placeholder - replace from canonical sheet",(0,-0.15,1.315),(0.14,0.014,0.075),accent,0.004)
        graphic["graphic_status"] = "PLACEHOLDER_NOT_CANONICAL_ARTWORK"
        backpack = E("backpack",(0,0.15,1.28),(0.18,0.085,0.24),bottom)
        backpack["color_status"] = "UNCONFIRMED_NEUTRAL_PLACEHOLDER"
    # Neutral identity metadata on every object in collection.
    for obj in coll.objects:
        obj["character_id"] = spec["id"]
        obj["prototype_status"] = "BLOCKING_PENDING_REFERENCE_LIKENESS_REVIEW"
    return coll

def choose_render_engine(scene):
    """Prefer Eevee Next, but remain compatible with Blender 4.0 Eevee."""
    available = {item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items}
    for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if candidate in available:
            scene.render.engine = candidate
            return candidate
    raise RuntimeError(
        "Blender tidak menyediakan Eevee. Engine tersedia: " + ", ".join(sorted(available))
    )


def setup_stage(scene, target, output, resolution):
    world=bpy.data.worlds.new("Character studio world")
    world.use_nodes=True
    world.node_tree.nodes["Background"].inputs["Color"].default_value=(0.025,0.03,0.045,1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.35
    scene.world=world
    choose_render_engine(scene)
    scene.render.resolution_x=resolution
    scene.render.resolution_y=resolution
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGBA"
    scene.render.film_transparent=False
    scene.view_settings.view_transform="AgX"
    camd=bpy.data.cameras.new("Character portrait camera")
    cam=bpy.data.objects.new("Character portrait camera",camd)
    scene.collection.objects.link(cam)
    cam.location=(target[0],-5.8,1.05)
    direction=Vector(target)-cam.location
    cam.rotation_euler=direction.to_track_quat("-Z","Y").to_euler()
    camd.type="ORTHO"; camd.ortho_scale=6.4
    scene.camera=cam
    for name,loc,power,size,color in [
        ("Key",(target[0]-3,-4,4.5),850,4.0,(1.0,0.78,0.63)),
        ("Fill",(target[0]+3,-2,2.8),500,3.5,(0.58,0.72,1.0)),
        ("Rim",(target[0],2,3.5),1000,2.5,(0.72,0.82,1.0)),
    ]:
        ld=bpy.data.lights.new(name,"AREA"); lo=bpy.data.objects.new(name,ld)
        scene.collection.objects.link(lo); lo.location=loc; ld.energy=power; ld.shape="DISK"; ld.size=size; ld.color=color
        lo.rotation_euler=(Vector(target)-lo.location).to_track_quat("-Z","Y").to_euler()
    scene.render.filepath=str(output)

def main():
    a=args_parse()
    out=Path(a.output_dir).resolve(); out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root=bpy.data.collections.new("LORONG | CHARACTER PROTOTYPES")
    bpy.context.scene.collection.children.link(root)
    manifest={"schema_version":"1.0.0","status":"PROTOTYPES_GENERATED_PENDING_VISUAL_REVIEW","blender_version":bpy.app.version_string,"characters":[]}
    for idx,spec in enumerate(CHARACTERS):
        x=(idx-1.5)*1.15
        coll=make_character(spec,root,x)
        uv_mesh_count = unwrap_character_meshes(coll)
        manifest["characters"].append({
            "character_id":spec["id"],"name":spec["name"],
            "status":"BLOCKING_PENDING_REFERENCE_LIKENESS_REVIEW",
            "proportions_status":"TEMPORARY_BLOCKOUT_SCALE_NOT_REFERENCE_MEASURED",
            "collection":coll.name,
            "uv_unwrapped_mesh_objects":uv_mesh_count,
            "uv_status":"SMART_PROJECTED_BLOCKING_UV_REQUIRES_REVIEW",
            "model_file":f'{spec["id"].lower()}-prototype.glb',
            "render_file":f'{spec["id"].lower()}-front.png' if a.render else None
        })
    scene=bpy.context.scene
    choose_render_engine(scene)
    scene.render.resolution_x=1600; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
    # Overview camera frames all four for a quick lineup.
    target=(0,0,1.0)
    setup_stage(scene,target,out/"character-lineup.png",a.resolution)
    # Save editable master scene.
    blend=out/"four-character-prototypes.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    # Export each collection separately for downstream iteration.
    for idx,entry in enumerate(manifest["characters"]):
        coll=bpy.data.collections.get(entry["collection"])
        bpy.ops.object.select_all(action="DESELECT")
        for ob in coll.objects:
            ob.select_set(True)
        bpy.context.view_layer.objects.active=next(iter(coll.objects),None)
        glb=out/entry["model_file"]
        bpy.ops.export_scene.gltf(filepath=str(glb),export_format="GLB",use_selection=True,export_apply=True)
    if a.render:
        scene.render.filepath=str(out/"character-lineup.png")
        bpy.ops.render.render(write_still=True)

        # Produce a repeatable review set: front, side, back, three-quarter, and face close-up.
        camera = scene.camera
        studio_lights = [obj for obj in scene.objects if obj.type == "LIGHT"]
        review_views = {
            "front": (0.0, -4.2, 1.05, 2.45),
            "side": (4.2, 0.0, 1.05, 2.45),
            "back": (0.0, 4.2, 1.05, 2.45),
            "three-quarter": (3.0, -3.5, 1.05, 2.45),
            "face": (0.0, -3.2, 1.78, 0.82),
            "accessory": (0.0, -3.2, 1.15, 1.35),
        }
        for idx, entry in enumerate(manifest["characters"]):
            center_x = (idx - 1.5) * 1.15
            target = Vector((center_x, 0.0, 1.03))
            entry["render_files"] = {}
            for view_name, (ox, oy, oz, ortho_scale) in review_views.items():
                view_target = Vector((center_x, 0.0, 1.78 if view_name == "face" else (1.15 if view_name == "accessory" else 1.03)))
                camera.location = (center_x + ox, oy, oz)
                camera.rotation_euler = (view_target - camera.location).to_track_quat("-Z", "Y").to_euler()
                camera.data.ortho_scale = ortho_scale
                view_direction = (camera.location - view_target).normalized()
                world_up = Vector((0.0, 0.0, 1.0))
                right = view_direction.cross(world_up).normalized()
                light_targets = (
                    (view_target - right * 1.6 + view_direction * 2.0 + world_up * 2.0, 900, 3.0),
                    (view_target + right * 1.8 + view_direction * 1.4 + world_up * 1.0, 450, 3.5),
                    (view_target - view_direction * 1.8 + world_up * 2.0, 750, 2.5),
                )
                for light, (position, energy, size) in zip(studio_lights, light_targets):
                    light.location = position
                    light.data.energy = energy
                    light.data.size = size
                    light.rotation_euler = (view_target - light.location).to_track_quat("-Z", "Y").to_euler()
                stem = entry["character_id"].lower()
                filename = f"{stem}-{view_name}.png"
                scene.render.filepath = str(out / filename)
                bpy.ops.render.render(write_still=True)
                entry["render_files"][view_name] = filename

    manifest["files"]={
        "blend": blend.name,
        "lineup_render": "character-lineup.png" if a.render else None,
        "individual_renders": [filename for item in manifest["characters"] for filename in item.get("render_files", {}).values()] if a.render else [],
        "review_views_per_character": ["front", "side", "back", "three-quarter", "face", "accessory"] if a.render else [],
    }
    manifest["files"]["review_metadata"] = "review-metadata.json"
    manifest["note"]="Procedural first-pass geometry only. Not a final likeness, facial rig, or animation-ready asset. Compare against canonical sheets before approval."
    review_metadata = {
        "schema_version": "1.0.0",
        "blender_version": bpy.app.version_string,
        "model_version": "blocking-v0.2",
        "render_profile": {
            "engine": scene.render.engine,
            "resolution": [scene.render.resolution_x, scene.render.resolution_y],
            "color_management": scene.view_settings.view_transform,
            "review_views": ["front", "side", "back", "three-quarter", "face", "accessory"],
        },
        "characters": [
            {
                "character_id": item["character_id"],
                "review_status": "PENDING_CANONICAL_REFERENCE_COMPARISON",
                "images": item.get("render_files", {}),
            }
            for item in manifest["characters"]
        ],
    }
    (out/"review-metadata.json").write_text(json.dumps(review_metadata, indent=2), encoding="utf-8")
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print(json.dumps(manifest,indent=2))

if __name__=="__main__":
    main()
