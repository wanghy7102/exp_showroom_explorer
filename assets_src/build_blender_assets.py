"""
Blender 5.3.1 asset generator for Warm Contemporary Showroom.
Creates editable .blend source files under assets_src/blender/ and exports
glTF 2.0 (.glb) assets with real vertex normals, UVs, PBR materials, and
applied transforms into assets/models/.

Coordinate convention (export_yup=True):
  Blender (X, Y, Z) -> Godot (X, Z, -Y)
  Front face = Blender -Y (= Godot +Z)
  Back face  = Blender +Y (= Godot -Z)
  Up         = Blender +Z (= Godot +Y)

Run:
  /Applications/Blender.app/Contents/MacOS/Blender -b --python assets_src/build_blender_assets.py
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLEND_DIR = os.path.join(ROOT, "assets_src", "blender")
GLB_DIR = os.path.join(ROOT, "assets", "models")

os.makedirs(BLEND_DIR, exist_ok=True)
os.makedirs(GLB_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Scene & Material Helpers
# ---------------------------------------------------------------------------
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0


def make_mat(name, color, metallic=0.0, roughness=0.45, emission=None, emission_strength=0.0, alpha=1.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = mat.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if alpha < 1.0 and "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(mat, "blend_method"):
            mat.blend_method = 'BLEND'
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (emission[0], emission[1], emission[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def get_palette():
    return {
        "stainless": make_mat("Stainless_Brushed", (0.72, 0.74, 0.76), metallic=0.90, roughness=0.26),
        "stainless_dark": make_mat("Stainless_Satin", (0.46, 0.48, 0.50), metallic=0.88, roughness=0.34),
        "chrome": make_mat("Chrome_Polished", (0.88, 0.89, 0.91), metallic=0.96, roughness=0.10),
        "matte_black": make_mat("Matte_Black", (0.07, 0.075, 0.085), metallic=0.55, roughness=0.34),
        "brass": make_mat("Brushed_Brass", (0.78, 0.62, 0.34), metallic=0.92, roughness=0.28),
        "porcelain": make_mat("Porcelain_White", (0.94, 0.93, 0.91), metallic=0.0, roughness=0.12),
        "appliance_white": make_mat("Appliance_White", (0.90, 0.90, 0.91), metallic=0.08, roughness=0.22),
        "appliance_glass": make_mat("Appliance_Glass", (0.04, 0.05, 0.06), metallic=0.15, roughness=0.07),
        "cooktop_ring": make_mat("Cooktop_Ring", (0.52, 0.54, 0.56), metallic=0.1, roughness=0.22),
        "led_cool": make_mat("LED_Display", (0.72, 0.88, 1.0), metallic=0.0, roughness=0.1, emission=(0.65, 0.85, 1.0), emission_strength=1.5),
        "oak": make_mat("Light_Oak", (0.64, 0.49, 0.33), metallic=0.0, roughness=0.46),
        "boucle": make_mat("Oatmeal_Boucle", (0.77, 0.72, 0.65), metallic=0.0, roughness=0.88),
        "linen_light": make_mat("Warm_Linen", (0.86, 0.83, 0.78), metallic=0.0, roughness=0.86),
        "linen_head": make_mat("Headboard_Linen", (0.76, 0.72, 0.66), metallic=0.0, roughness=0.90),
        "duvet_sage": make_mat("Duvet_Sage", (0.48, 0.55, 0.49), metallic=0.0, roughness=0.88),
        "duvet_sand": make_mat("Duvet_Sand", (0.72, 0.65, 0.55), metallic=0.0, roughness=0.88),
        "throw_warm": make_mat("Throw_Terracotta", (0.64, 0.39, 0.29), metallic=0.0, roughness=0.90),
        "ceramic": make_mat("Warm_Ceramic", (0.82, 0.78, 0.72), metallic=0.0, roughness=0.52),
        "soil": make_mat("Potting_Soil", (0.16, 0.11, 0.07), metallic=0.0, roughness=0.96),
        "stem": make_mat("Wood_Stem", (0.29, 0.21, 0.14), metallic=0.0, roughness=0.84),
        "leaf": make_mat("Ficus_Leaf", (0.18, 0.33, 0.16), metallic=0.0, roughness=0.56),
        "warm_glass": make_mat("Frosted_Warm_Glass", (0.98, 0.92, 0.80), metallic=0.0, roughness=0.20, emission=(1.0, 0.86, 0.62), emission_strength=1.4),
        "ev_paint": make_mat("EV_Graphite", (0.20, 0.23, 0.27), metallic=0.68, roughness=0.20),
        "ev_glass": make_mat("EV_Glass", (0.05, 0.08, 0.11), metallic=0.18, roughness=0.06),
        "tire": make_mat("Tire_Rubber", (0.09, 0.09, 0.10), metallic=0.0, roughness=0.84),
        "alloy": make_mat("Alloy_Wheel", (0.74, 0.76, 0.79), metallic=0.92, roughness=0.20),
        "headlight": make_mat("EV_Headlight", (0.95, 0.98, 1.0), metallic=0.0, roughness=0.08, emission=(0.9, 0.95, 1.0), emission_strength=2.2),
        "taillight": make_mat("EV_Taillight", (0.82, 0.09, 0.09), metallic=0.0, roughness=0.12, emission=(0.95, 0.1, 0.1), emission_strength=2.0),
    }


def link_obj(obj):
    bpy.context.collection.objects.link(obj)
    return obj


def set_active(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def assign_mat(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def add_uv_box(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv_layer = bm.loops.layers.uv.verify()
    for face in bm.faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            v = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv_layer].uv = (v.x * 2.0, v.y * 2.0)
            elif ax >= ay:
                loop[uv_layer].uv = (v.y * 2.0, v.z * 2.0)
            else:
                loop[uv_layer].uv = (v.x * 2.0, v.z * 2.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()


def finalize_mesh(obj, mat, smooth=True, bevel_width=0.0, bevel_segs=2, subsurf=0):
    assign_mat(obj, mat)
    if bevel_width > 0.0:
        mod = obj.modifiers.new("Bevel", 'BEVEL')
        mod.width = bevel_width
        mod.segments = bevel_segs
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(32.0)
        set_active(obj)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    if subsurf > 0:
        mod = obj.modifiers.new("Subsurf", 'SUBSURF')
        mod.levels = subsurf
        mod.render_levels = subsurf
        set_active(obj)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    set_active(obj)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if smooth:
        bpy.ops.object.shade_smooth()
    else:
        bpy.ops.object.shade_flat()
    add_uv_box(obj)
    return obj


def make_box(name, center, size, mat, bevel=0.008, bevel_segs=2, subsurf=0, smooth=True, rot=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = center
    obj.rotation_euler = rot
    link_obj(obj)
    return finalize_mesh(obj, mat, smooth=smooth, bevel_width=bevel, bevel_segs=bevel_segs, subsurf=subsurf)


def make_cylinder(name, center, radius, depth, mat, verts=28, r_top=None, smooth=True, bevel=0.0, rot=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    r2 = radius if r_top is None else r_top
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=verts,
        radius1=radius,
        radius2=r2,
        depth=depth,
    )
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = center
    obj.rotation_euler = rot
    link_obj(obj)
    return finalize_mesh(obj, mat, smooth=smooth, bevel_width=bevel, bevel_segs=2)


def make_sphere(name, center, radii, mat, segs=20, rings=14, smooth=True):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    bmesh.ops.scale(bm, vec=radii, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = center
    link_obj(obj)
    return finalize_mesh(obj, mat, smooth=smooth)


def make_curve_tube(name, points, radius, mat, res=16, bevel_res=10, fill_caps=True):
    curve_data = bpy.data.curves.new(name + "_Curve", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.resolution_u = res
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = bevel_res
    curve_data.use_fill_caps = fill_caps
    spline = curve_data.splines.new('POLY')
    spline.points.add(len(points) - 1)
    for i, p in enumerate(points):
        spline.points[i].co = (p[0], p[1], p[2], 1.0)
    obj = bpy.data.objects.new(name, curve_data)
    link_obj(obj)
    set_active(obj)
    bpy.ops.object.convert(target='MESH')
    obj = bpy.context.active_object
    return finalize_mesh(obj, mat, smooth=True)


def make_bezier_tube(name, pts_and_handles, radius, mat, res=24, bevel_res=10):
    curve_data = bpy.data.curves.new(name + "_Curve", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.resolution_u = res
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = bevel_res
    curve_data.use_fill_caps = True
    spline = curve_data.splines.new('BEZIER')
    spline.bezier_points.add(len(pts_and_handles) - 1)
    for i, (co, hl, hr) in enumerate(pts_and_handles):
        bp = spline.bezier_points[i]
        bp.co = co
        bp.handle_left_type = 'FREE'
        bp.handle_right_type = 'FREE'
        bp.handle_left = hl
        bp.handle_right = hr
    obj = bpy.data.objects.new(name, curve_data)
    link_obj(obj)
    set_active(obj)
    bpy.ops.object.convert(target='MESH')
    obj = bpy.context.active_object
    return finalize_mesh(obj, mat, smooth=True)


def save_and_export(name):
    blend_path = os.path.join(BLEND_DIR, f"{name}.blend")
    glb_path = os.path.join(GLB_DIR, f"{name}.glb")
    objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    if objs:
        bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials='EXPORT',
    )
    print(f"[Blender] Exported {name}.glb ({os.path.getsize(glb_path):,} bytes) + .blend")


def rounded_rect_ring(hx, hy, r, segs_corner=6):
    pts = []
    corners = [
        (hx - r, hy - r, 0.0, math.pi * 0.5),
        (-hx + r, hy - r, math.pi * 0.5, math.pi),
        (-hx + r, -hy + r, math.pi, math.pi * 1.5),
        (hx - r, -hy + r, math.pi * 1.5, math.tau),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(segs_corner + 1):
            a = a0 + (a1 - a0) * (i / segs_corner)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


def make_hollow_basin(name, inner_hx, inner_hy, lip_hx, lip_hy, depth, corner_r, wall_t, mat, slope_drop=0.012, bowl_curve=False):
    """Builds a watertight, smooth, hollow undermount sink basin with rim top at Z=0."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    segs_c = 7
    outer_ring = rounded_rect_ring(lip_hx, lip_hy, min(corner_r + 0.02, lip_hy * 0.9), segs_c)
    inner_top = rounded_rect_ring(inner_hx, inner_hy, min(corner_r, inner_hy * 0.88), segs_c)
    n = len(inner_top)

    if bowl_curve:
        # Smooth organic undermount bathroom bowl profile
        profiles = [
            (1.00, -0.004),
            (0.99, -0.028),
            (0.94, -0.068),
            (0.84, -0.112),
            (0.68, -depth + 0.014),
            (0.42, -depth + 0.003),
            (0.14, -depth),
        ]
    else:
        # Crisp modern kitchen workstation basin with gentle radius bottom
        profiles = [
            (1.00, -0.003),
            (1.00, -0.04),
            (0.99, -depth + 0.032),
            (0.95, -depth + 0.009),
            (0.88, -depth + 0.002),
            (0.45, -depth - slope_drop * 0.5),
            (0.12, -depth - slope_drop),
        ]

    # Rim outer lower edge -> rim outer top -> inner top edge
    v_out_bot = [bm.verts.new((x, y, -0.010)) for x, y in outer_ring]
    v_out_top = [bm.verts.new((x, y, 0.003)) for x, y in outer_ring]
    v_in_top = [bm.verts.new((x, y, 0.003)) for x, y in inner_top]

    inner_rings = [v_in_top]
    for s, z in profiles:
        r_pts = rounded_rect_ring(inner_hx * s, inner_hy * s, min(corner_r * max(s, 0.3), inner_hy * s * 0.9), segs_c)
        inner_rings.append([bm.verts.new((x, y, z)) for x, y in r_pts])

    # Outer skirt for clean underside
    v_ext_bot = [
        bm.verts.new((x * 0.98 + math.copysign(wall_t, x) * 0.25, y * 0.98 + math.copysign(wall_t, y) * 0.25, -depth - slope_drop - 0.012))
        for x, y in outer_ring
    ]

    def bridge(r0, r1, flip=False):
        for i in range(n):
            j = (i + 1) % n
            if flip:
                bm.faces.new((r0[i], r1[i], r1[j], r0[j]))
            else:
                bm.faces.new((r0[i], r0[j], r1[j], r1[i]))

    bridge(v_out_bot, v_out_top, flip=False)
    bridge(v_out_top, v_in_top, flip=False)
    for k in range(len(inner_rings) - 1):
        bridge(inner_rings[k], inner_rings[k + 1], flip=False)
    # Center bottom cap
    vc = bm.verts.new((0.0, 0.0, -depth - slope_drop - (0.0 if bowl_curve else 0.002)))
    last_r = inner_rings[-1]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((last_r[i], last_r[j], vc))
    # Outer shell down & capped underneath so basin looks solid from any angle below
    bridge(v_ext_bot, v_out_bot, flip=False)
    vbc = bm.verts.new((0.0, 0.0, -depth - slope_drop - 0.014))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_ext_bot[j], v_ext_bot[i], vbc))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    return finalize_mesh(obj, mat, smooth=True)


# ---------------------------------------------------------------------------
# Priority A: Sinks & Plumbing Fixtures
# ---------------------------------------------------------------------------
def build_kitchen_sink(P):
    # Hollow brushed stainless workstation sink: inner 0.77 x 0.37 x 0.22 deep, rim top at Z=0
    make_hollow_basin(
        "KitchenSink_Basin",
        inner_hx=0.385, inner_hy=0.185,
        lip_hx=0.415, lip_hy=0.212,
        depth=0.215, corner_r=0.032, wall_t=0.012,
        mat=P["stainless"], slope_drop=0.010, bowl_curve=False,
    )
    # Recessed basket strainer drain at bottom center (slightly back from front)
    make_cylinder("Drain_OuterRing", (0.0, 0.02, -0.224), 0.056, 0.006, P["chrome"], verts=28)
    make_cylinder("Drain_Recess", (0.0, 0.02, -0.226), 0.042, 0.007, P["matte_black"], verts=24)
    make_cylinder("Drain_StrainerCap", (0.0, 0.02, -0.222), 0.032, 0.006, P["stainless"], verts=20)
    # Protective bottom stainless wire grid bars
    for gx in (-0.28, -0.18, -0.09, 0.09, 0.18, 0.28):
        make_cylinder(f"GridX_{gx:.2f}", (gx, 0.0, -0.205), 0.0026, 0.33, P["chrome"], verts=8, rot=(math.pi * 0.5, 0, 0))
    for gy in (-0.14, -0.07, 0.0, 0.07, 0.14):
        make_cylinder(f"GridY_{gy:.2f}", (0.0, gy, -0.203), 0.0026, 0.72, P["chrome"], verts=8, rot=(0, math.pi * 0.5, 0))

    # High-arc pull-down matte-black gooseneck faucet mounted on rear quartz deck (Blender Y = +0.24)
    fx, fy = 0.0, 0.24
    make_cylinder("Faucet_Escutcheon", (fx, fy, 0.007), 0.028, 0.014, P["matte_black"], verts=24)
    make_cylinder("Faucet_Body", (fx, fy, 0.075), 0.021, 0.14, P["matte_black"], verts=24, r_top=0.019)
    make_bezier_tube(
        "Faucet_Gooseneck",
        [
            ((fx, fy, 0.135), (fx, fy, 0.08), (fx, fy, 0.26)),
            ((fx, fy - 0.105, 0.385), (fx, fy, 0.385), (fx, fy - 0.22, 0.385)),
            ((fx, fy - 0.225, 0.265), (fx, fy - 0.225, 0.34), (fx, fy - 0.225, 0.21)),
        ],
        radius=0.0125, mat=P["matte_black"], res=24, bevel_res=10,
    )
    # Flared pull-down spray nozzle
    make_cylinder("Faucet_SprayHead", (fx, fy - 0.225, 0.225), 0.020, 0.078, P["matte_black"], verts=24, r_top=0.013)
    make_cylinder("Faucet_Aerator", (fx, fy - 0.225, 0.184), 0.016, 0.008, P["chrome"], verts=20)
    # Right-side mixing lever handle
    make_cylinder("Faucet_LeverHub", (fx + 0.032, fy, 0.072), 0.013, 0.032, P["matte_black"], verts=16, rot=(0, math.pi * 0.5, 0))
    make_cylinder("Faucet_LeverArm", (fx + 0.044, fy - 0.012, 0.115), 0.006, 0.095, P["matte_black"], verts=12, rot=(0.24, 0, 0))

    # Matching soap dispenser to the right on rear quartz deck
    sx, sy = 0.25, 0.24
    make_cylinder("Soap_Base", (sx, sy, 0.005), 0.022, 0.010, P["matte_black"], verts=20)
    make_cylinder("Soap_Collar", (sx, sy, 0.034), 0.013, 0.052, P["matte_black"], verts=18)
    make_curve_tube("Soap_Spout", [(sx, sy, 0.056), (sx, sy - 0.015, 0.068), (sx, sy - 0.065, 0.062)], 0.0055, P["matte_black"], res=12, bevel_res=8)

    save_and_export("kitchen_sink")


def build_bath_sink(P):
    # Sculpted porcelain undermount bathroom bowl: inner 0.44 x 0.28 x 0.16 deep, rim top at Z=0
    make_hollow_basin(
        "BathSink_Bowl",
        inner_hx=0.22, inner_hy=0.14,
        lip_hx=0.248, lip_hy=0.168,
        depth=0.155, corner_r=0.075, wall_t=0.010,
        mat=P["porcelain"], slope_drop=0.0, bowl_curve=True,
    )
    # Chrome pop-up drain & overflow ring on rear inner wall
    make_cylinder("Drain_Flange", (0.0, 0.0, -0.152), 0.028, 0.006, P["chrome"], verts=24)
    make_cylinder("Drain_Cap", (0.0, 0.0, -0.147), 0.020, 0.007, P["chrome"], verts=24)
    make_cylinder("Overflow_Ring", (0.0, 0.132, -0.042), 0.012, 0.006, P["chrome"], verts=18, rot=(math.pi * 0.5, 0, 0))

    # Contemporary matte-black single-lever vanity mixer on rear deck (Blender Y = +0.18)
    fx, fy = 0.0, 0.18
    make_cylinder("Mixer_Base", (fx, fy, 0.005), 0.026, 0.010, P["matte_black"], verts=24)
    make_cylinder("Mixer_Body", (fx, fy, 0.068), 0.019, 0.130, P["matte_black"], verts=24, r_top=0.018)
    # Forward-angled slim rectangular spout reaching over bowl
    make_box("Mixer_Spout", (fx, fy - 0.068, 0.112), (0.022, 0.125, 0.016), P["matte_black"], bevel=0.004, rot=(0.14, 0, 0))
    make_cylinder("Mixer_Aerator", (fx, fy - 0.122, 0.098), 0.009, 0.006, P["chrome"], verts=16)
    # Flat paddle lever on top
    make_box("Mixer_LeverCap", (fx, fy, 0.138), (0.036, 0.036, 0.014), P["matte_black"], bevel=0.004)
    make_box("Mixer_LeverHandle", (fx, fy - 0.040, 0.148), (0.014, 0.075, 0.008), P["matte_black"], bevel=0.002, rot=(-0.10, 0, 0))

    save_and_export("bath_sink")


def build_alcove_tub(P):
    # Exact footprint: 0.80 (X) x 1.68 (Y) x 0.48 (Z). Plumbing wall end = Blender +Y (= Godot -Z).
    # Outer tub apron box with hollowed bathing cavity via clean manual mesh
    hx, hy, h = 0.40, 0.84, 0.48
    rim = 0.065
    mesh = bpy.data.meshes.new("AlcoveTub_Body")
    bm = bmesh.new()
    segs_c = 6
    out_pts = rounded_rect_ring(hx, hy, 0.025, segs_c)
    in_top = rounded_rect_ring(hx - rim, hy - rim * 1.35, 0.14, segs_c)
    n = len(out_pts)

    v_ob = [bm.verts.new((x, y, 0.0)) for x, y in out_pts]
    v_ot = [bm.verts.new((x, y, h)) for x, y in out_pts]
    v_it = [bm.verts.new((x, y, h)) for x, y in in_top]
    # Sloped bathing well (slightly taller backrest at -Y end)
    r_mid = [bm.verts.new((x * 0.90, y * 0.88 + (0.04 if y < 0 else 0.0), 0.25)) for x, y in in_top]
    r_bot = [bm.verts.new((x * 0.78, y * 0.76 + (0.09 if y < 0 else 0.0), 0.065)) for x, y in in_top]

    def br(a, b):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))

    br(v_ob, v_ot)
    br(v_ot, v_it)
    br(v_it, r_mid)
    br(r_mid, r_bot)
    vc_in = bm.verts.new((0.0, 0.03, 0.06))
    vc_out = bm.verts.new((0.0, 0.0, 0.0))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((r_bot[i], r_bot[j], vc_in))
        bm.faces.new((v_ob[j], v_ob[i], vc_out))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("AlcoveTub_Body", mesh)
    link_obj(obj)
    finalize_mesh(obj, P["porcelain"], smooth=True, bevel_width=0.008, bevel_segs=2)

    # Drain & overflow plate at plumbing end (+Y)
    make_cylinder("Tub_Drain", (0.0, 0.50, 0.065), 0.032, 0.008, P["chrome"], verts=20)
    make_cylinder("Tub_Overflow", (0.0, 0.71, 0.34), 0.028, 0.008, P["chrome"], verts=20, rot=(math.pi * 0.5, 0, 0))

    # Wall-mounted matte-black tub spout, mixing valve & rain shower head at plumbing wall (Y = +0.83)
    wy = 0.82
    make_cylinder("Valve_Plate", (0.0, wy, 1.15), 0.078, 0.012, P["matte_black"], verts=28, rot=(math.pi * 0.5, 0, 0))
    make_cylinder("Valve_Handle", (0.0, wy - 0.032, 1.15), 0.016, 0.055, P["matte_black"], verts=16, rot=(math.pi * 0.5, 0, 0))
    make_box("Valve_Lever", (0.0, wy - 0.055, 1.115), (0.016, 0.014, 0.085), P["matte_black"], bevel=0.004)
    make_cylinder("Tub_Spout", (0.0, wy - 0.08, 0.66), 0.020, 0.16, P["matte_black"], verts=18, rot=(math.pi * 0.5, 0, 0))
    make_cylinder("Shower_Arm", (0.0, wy - 0.19, 2.02), 0.013, 0.38, P["matte_black"], verts=16, rot=(math.pi * 0.5, 0, 0))
    make_cylinder("Shower_Head", (0.0, wy - 0.38, 1.98), 0.115, 0.016, P["matte_black"], verts=28)

    save_and_export("alcove_tub")


def build_soaking_tub(P):
    # Sculpted double-walled oval freestanding tub: 1.62 (X) x 0.76 (Y) x 0.58 (Z)
    mesh = bpy.data.meshes.new("SoakingTub_Shell")
    bm = bmesh.new()
    segs = 44
    outer_prof = [
        (0.62, 0.27, 0.00),
        (0.68, 0.31, 0.07),
        (0.75, 0.35, 0.24),
        (0.80, 0.375, 0.44),
        (0.81, 0.38, 0.56),
        (0.79, 0.365, 0.58),
    ]
    inner_prof = [
        (0.745, 0.325, 0.58),
        (0.73, 0.31, 0.55),
        (0.71, 0.295, 0.42),
        (0.66, 0.265, 0.24),
        (0.58, 0.215, 0.10),
    ]

    def ring(rx, rz, z):
        out = []
        for i in range(segs):
            a = math.tau * (i / segs)
            ca, sa = math.cos(a), math.sin(a)
            px = math.copysign(abs(ca) ** 0.86, ca) * rx
            py = math.copysign(abs(sa) ** 0.86, sa) * rz
            out.append(bm.verts.new((px, py, z)))
        return out

    rings = [ring(*p) for p in (outer_prof + inner_prof)]
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    # Oval bottom caps (inside & outside)
    v_in = bm.verts.new((0.0, 0.0, 0.092))
    v_out = bm.verts.new((0.0, 0.0, 0.0))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((rings[-1][i], rings[-1][j], v_in))
        bm.faces.new((rings[0][j], rings[0][i], v_out))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("SoakingTub_Shell", mesh)
    link_obj(obj)
    finalize_mesh(obj, P["porcelain"], smooth=True)

    # Center pop-up drain
    make_cylinder("Tub_Drain", (0.0, 0.0, 0.096), 0.032, 0.008, P["chrome"], verts=20)
    # Freestanding floor-mount matte-black tub filler on rear side (Blender +Y = Godot -Z)
    fy = 0.46
    make_cylinder("Filler_Base", (0.0, fy, 0.015), 0.058, 0.030, P["matte_black"], verts=24, r_top=0.048)
    make_cylinder("Filler_Column", (0.0, fy, 0.43), 0.019, 0.82, P["matte_black"], verts=20)
    make_bezier_tube(
        "Filler_Spout",
        [
            ((0.0, fy, 0.83), (0.0, fy, 0.78), (0.0, fy, 0.88)),
            ((0.0, fy - 0.22, 0.82), (0.0, fy - 0.14, 0.89), (0.0, fy - 0.24, 0.75)),
        ],
        radius=0.014, mat=P["matte_black"], res=20, bevel_res=10,
    )
    # Hand-shower wand holster
    make_cylinder("Filler_Wand", (0.055, fy - 0.01, 0.78), 0.012, 0.20, P["matte_black"], verts=16)

    save_and_export("soaking_tub")


def build_toilet(P):
    # Modern skirted one-piece toilet: 0.42W x 0.68D x 0.78H (tank at Blender +Y = Godot -Z)
    make_box("Toilet_Base", (0.0, 0.02, 0.19), (0.34, 0.56, 0.38), P["porcelain"], bevel=0.06, bevel_segs=3, subsurf=1)
    make_cylinder("Toilet_Bowl", (0.0, -0.14, 0.205), 0.175, 0.39, P["porcelain"], verts=32, r_top=0.202)
    make_cylinder("Toilet_Rim", (0.0, -0.14, 0.405), 0.205, 0.028, P["porcelain"], verts=32)
    make_cylinder("Toilet_Lid", (0.0, -0.13, 0.432), 0.198, 0.026, P["porcelain"], verts=32)
    make_box("Toilet_Tank", (0.0, 0.22, 0.585), (0.39, 0.205, 0.39), P["porcelain"], bevel=0.032, bevel_segs=3)
    make_box("Toilet_TankLid", (0.0, 0.22, 0.782), (0.405, 0.218, 0.028), P["porcelain"], bevel=0.010, bevel_segs=2)
    make_cylinder("Flush_Button", (0.0, 0.22, 0.799), 0.028, 0.010, P["chrome"], verts=20)

    save_and_export("toilet")


# ---------------------------------------------------------------------------
# Priority B: Appliances & Sculpted Bedroom/Living Furniture
# ---------------------------------------------------------------------------
def build_washer_dryer(P):
    # 0.68W x 0.68D x 0.88H (front faces Blender -Y = Godot +Z)
    make_box("WD_Body", (0.0, 0.0, 0.44), (0.675, 0.66, 0.88), P["appliance_white"], bevel=0.016, bevel_segs=2)
    # Recessed lower toe kick & top seam
    make_box("WD_ToeKick", (0.0, -0.02, 0.025), (0.64, 0.62, 0.05), P["matte_black"], bevel=0.004)
    # Upper control panel bezel
    make_box("WD_Panel", (0.0, -0.333, 0.78), (0.65, 0.018, 0.155), P["appliance_glass"], bevel=0.008)
    make_cylinder("WD_Dial", (0.0, -0.352, 0.78), 0.032, 0.026, P["chrome"], verts=24, rot=(math.pi * 0.5, 0, 0))
    make_box("WD_LED", (0.18, -0.344, 0.785), (0.14, 0.008, 0.042), P["led_cool"], bevel=0.002)
    make_box("WD_Drawer", (-0.21, -0.338, 0.78), (0.16, 0.016, 0.095), P["appliance_white"], bevel=0.006)
    # Circular smoked-glass front door + brushed ring + dark inner drum
    make_cylinder("WD_DoorOuter", (0.0, -0.342, 0.41), 0.245, 0.036, P["matte_black"], verts=36, rot=(math.pi * 0.5, 0, 0))
    make_cylinder("WD_DoorTrim", (0.0, -0.358, 0.41), 0.232, 0.014, P["chrome"], verts=36, rot=(math.pi * 0.5, 0, 0))
    make_cylinder("WD_DoorGlass", (0.0, -0.362, 0.41), 0.190, 0.018, P["appliance_glass"], verts=36, rot=(math.pi * 0.5, 0, 0))

    save_and_export("washer_dryer")


def build_kitchen_range(P):
    # 0.90W x 0.67D x 0.91H slide-in induction range (front = Blender -Y = Godot +Z)
    make_box("Range_Body", (0.0, 0.01, 0.45), (0.895, 0.65, 0.90), P["stainless"], bevel=0.010, bevel_segs=2)
    # Glass induction cooktop flush at top
    make_box("Range_Cooktop", (0.0, 0.0, 0.905), (0.89, 0.65, 0.014), P["appliance_glass"], bevel=0.003)
    for bx, by, br in [(-0.26, -0.11, 0.105), (-0.26, 0.14, 0.085), (0.0, 0.04, 0.125), (0.26, -0.11, 0.085), (0.26, 0.14, 0.105)]:
        make_cylinder(f"Burner_{bx:.2f}_{by:.2f}", (bx, by, 0.913), br, 0.002, P["cooktop_ring"], verts=28)
    # Front control fascia & 5 metallic knobs
    make_box("Range_Fascia", (0.0, -0.325, 0.815), (0.885, 0.045, 0.11), P["stainless_dark"], bevel=0.008)
    for kx in (-0.34, -0.17, 0.0, 0.17, 0.34):
        make_cylinder(f"Knob_{kx:.2f}", (kx, -0.358, 0.815), 0.022, 0.032, P["chrome"], verts=20, rot=(math.pi * 0.5, 0, 0))
    # Oven door, dark viewing window & tubular handle
    make_box("Range_OvenDoor", (0.0, -0.326, 0.44), (0.88, 0.032, 0.58), P["stainless"], bevel=0.008)
    make_box("Range_Window", (0.0, -0.344, 0.43), (0.64, 0.010, 0.38), P["appliance_glass"], bevel=0.006)
    make_cylinder("Range_Handle", (0.0, -0.382, 0.675), 0.014, 0.72, P["chrome"], verts=16, rot=(0, math.pi * 0.5, 0))
    for sx in (-0.32, 0.32):
        make_cylinder(f"Range_HMount_{sx}", (sx, -0.36, 0.675), 0.010, 0.045, P["chrome"], verts=12, rot=(math.pi * 0.5, 0, 0))
    # Lower storage drawer
    make_box("Range_Drawer", (0.0, -0.322, 0.085), (0.88, 0.024, 0.12), P["stainless"], bevel=0.005)

    save_and_export("kitchen_range")


def build_kitchen_fridge(P):
    # 0.90W x 0.70D x 2.08H counter-depth French door fridge (front = Blender -Y = Godot +Z)
    make_box("Fridge_Cabinet", (0.0, 0.02, 1.04), (0.895, 0.66, 2.08), P["stainless_dark"], bevel=0.010)
    # Upper French doors
    for sx, tag in [(-0.224, "L"), (0.224, "R")]:
        make_box(f"Fridge_Door{tag}", (sx, -0.322, 1.385), (0.438, 0.048, 1.34), P["stainless"], bevel=0.012, bevel_segs=2)
    # Vertical tubular handles
    for hx in (-0.048, 0.048):
        make_cylinder(f"Fridge_VHandle_{hx:.2f}", (hx, -0.392, 1.32), 0.014, 0.72, P["chrome"], verts=16)
        for hz in (1.02, 1.62):
            make_cylinder(f"Fridge_VMount_{hx:.2f}_{hz}", (hx, -0.365, hz), 0.010, 0.055, P["chrome"], verts=12, rot=(math.pi * 0.5, 0, 0))
    # Recessed water/ice dispenser on left door
    make_box("Fridge_Dispenser", (-0.23, -0.348, 1.24), (0.17, 0.016, 0.28), P["appliance_glass"], bevel=0.006)
    # Bottom freezer drawer
    make_box("Fridge_Freezer", (0.0, -0.322, 0.36), (0.885, 0.048, 0.66), P["stainless"], bevel=0.012, bevel_segs=2)
    make_cylinder("Fridge_HHandle", (0.0, -0.392, 0.60), 0.014, 0.66, P["chrome"], verts=16, rot=(0, math.pi * 0.5, 0))
    for sx in (-0.29, 0.29):
        make_cylinder(f"Fridge_HMount_{sx}", (sx, -0.365, 0.60), 0.010, 0.055, P["chrome"], verts=12, rot=(math.pi * 0.5, 0, 0))

    save_and_export("kitchen_fridge")


def build_bed(name, width, length, duvet_mat, P):
    # Origin at floor center; headboard at Blender +Y (= Godot -Z), foot at -Y (= Godot +Z)
    hy = length * 0.5
    # Tapered recessed legs
    for sx in (-1, 1):
        for sy in (-1, 1):
            make_cylinder(f"Leg_{sx}_{sy}", (sx * (width * 0.5 - 0.14), sy * (hy - 0.16), 0.075), 0.024, 0.15, P["oak"], verts=14, r_top=0.032)
    # Oak platform frame
    make_box("Bed_Frame", (0.0, 0.0, 0.22), (width, length - 0.04, 0.15), P["oak"], bevel=0.014, bevel_segs=2)
    # Upholstered channel-tufted headboard
    hb_w = width + 0.12
    make_box("HB_Back", (0.0, hy - 0.04, 0.62), (hb_w, 0.09, 1.18), P["linen_head"], bevel=0.025, bevel_segs=2)
    n_ch = 7
    cw = (hb_w - 0.04) / n_ch
    for i in range(n_ch):
        cx = -(hb_w - 0.04) * 0.5 + cw * (i + 0.5)
        make_box(f"HB_Channel_{i}", (cx, hy - 0.092, 0.66), (cw - 0.012, 0.045, 1.02), P["linen_head"], bevel=0.018, bevel_segs=2)
    # Soft rounded mattress
    make_box("Bed_Mattress", (0.0, -0.02, 0.43), (width - 0.07, length - 0.14, 0.26), P["linen_light"], bevel=0.045, bevel_segs=3, subsurf=1)
    # Draped duvet covering lower 72% with folded top cuff
    duv_len = (length - 0.14) * 0.72
    duv_cy = -hy + 0.06 + duv_len * 0.5
    make_box("Bed_Duvet", (0.0, duv_cy, 0.46), (width + 0.02, duv_len + 0.04, 0.29), duvet_mat, bevel=0.065, bevel_segs=3, subsurf=1)
    make_box("Bed_DuvetCuff", (0.0, duv_cy + duv_len * 0.44, 0.585), (width + 0.03, 0.22, 0.075), P["linen_light"], bevel=0.03, bevel_segs=2, subsurf=1)
    # Textured throw blanket across foot
    make_box("Bed_Throw", (0.0, -hy + 0.34, 0.47), (width + 0.05, 0.52, 0.31), P["throw_warm"], bevel=0.05, bevel_segs=2, subsurf=1)
    # Plump sleeping pillows (2 for queen, 2+2 for king)
    px_off = width * 0.23
    for sx in (-1, 1):
        make_box(f"Pillow_Back_{sx}", (sx * px_off, hy - 0.28, 0.635), (width * 0.38, 0.20, 0.34), P["linen_light"], bevel=0.065, bevel_segs=3, subsurf=1, rot=(-0.45, 0, 0))
        make_box(f"Pillow_Front_{sx}", (sx * px_off * 0.88, hy - 0.43, 0.625), (width * 0.27, 0.14, 0.26), duvet_mat, bevel=0.05, bevel_segs=2, subsurf=1, rot=(-0.38, 0, 0))

    save_and_export(name)


def build_sofa(name, width, depth, seats, P):
    # Backrest at Blender +Y (= Godot -Z), seat faces -Y (= Godot +Z)
    for sx in (-1, 1):
        for sy in (-1, 1):
            make_cylinder(f"Leg_{sx}_{sy}", (sx * (width * 0.5 - 0.15), sy * (depth * 0.5 - 0.15), 0.06), 0.022, 0.12, P["oak"], verts=14, r_top=0.030)
    make_box("Plinth", (0.0, 0.0, 0.14), (width - 0.08, depth - 0.08, 0.055), P["oak"], bevel=0.012)
    make_box("Base", (0.0, 0.0, 0.24), (width, depth, 0.17), P["boucle"], bevel=0.035, bevel_segs=2)
    make_box("Back", (0.0, depth * 0.5 - 0.12, 0.54), (width, 0.24, 0.50), P["boucle"], bevel=0.055, bevel_segs=3)
    arm_w = 0.17
    for sx in (-1, 1):
        make_box(f"Arm_{sx}", (sx * (width * 0.5 - arm_w * 0.5), -0.02, 0.45), (arm_w, depth - 0.04, 0.36), P["boucle"], bevel=0.055, bevel_segs=3)
    inner_w = width - arm_w * 2.0 - 0.02
    cw = inner_w / seats
    for i in range(seats):
        cx = -inner_w * 0.5 + cw * (i + 0.5)
        make_box(f"Seat_{i}", (cx, -0.08, 0.385), (cw - 0.02, depth - 0.25, 0.16), P["boucle"], bevel=0.05, bevel_segs=2, subsurf=1)
        make_box(f"BackCush_{i}", (cx, depth * 0.5 - 0.25, 0.61), (cw - 0.03, 0.18, 0.36), P["boucle"], bevel=0.055, bevel_segs=2, subsurf=1, rot=(-0.12, 0, 0))
    for sx in (-1, 1):
        make_box(f"Throw_{sx}", (sx * (inner_w * 0.5 - 0.19), 0.06, 0.56), (0.31, 0.12, 0.31), P["throw_warm"] if sx < 0 else P["duvet_sage"], bevel=0.045, bevel_segs=2, subsurf=1, rot=(-0.22, sx * 0.12, sx * 0.18))
    save_and_export(name)


def build_armchair(P):
    for sx in (-1, 1):
        for sy in (-1, 1):
            make_cylinder(f"Leg_{sx}_{sy}", (sx * 0.27, sy * 0.27, 0.11), 0.020, 0.22, P["oak"], verts=14, r_top=0.028)
    make_box("Frame", (0.0, 0.0, 0.23), (0.68, 0.68, 0.05), P["oak"], bevel=0.012)
    make_box("Seat", (0.0, -0.04, 0.35), (0.72, 0.64, 0.19), P["boucle"], bevel=0.055, bevel_segs=2, subsurf=1)
    make_box("Back", (0.0, 0.26, 0.58), (0.72, 0.19, 0.46), P["boucle"], bevel=0.06, bevel_segs=3, subsurf=1)
    for sx in (-1, 1):
        make_box(f"Arm_{sx}", (sx * 0.32, 0.02, 0.48), (0.14, 0.64, 0.28), P["boucle"], bevel=0.045, bevel_segs=2)
    make_box("Pillow", (0.0, 0.11, 0.53), (0.34, 0.11, 0.26), P["throw_warm"], bevel=0.04, bevel_segs=2, subsurf=1, rot=(-0.22, 0, 0))
    save_and_export("armchair")


def build_dining_chair(P):
    for sx in (-1, 1):
        make_cylinder(f"LegF_{sx}", (sx * 0.19, -0.18, 0.215), 0.014, 0.43, P["oak"], verts=14, r_top=0.021)
        make_cylinder(f"LegB_{sx}", (sx * 0.19, 0.19, 0.39), 0.014, 0.78, P["oak"], verts=14, r_top=0.020)
    make_box("SeatFrame", (0.0, 0.0, 0.42), (0.43, 0.43, 0.036), P["oak"], bevel=0.008)
    make_box("SeatPad", (0.0, -0.01, 0.455), (0.41, 0.41, 0.052), P["boucle"], bevel=0.022, bevel_segs=2)
    make_bezier_tube(
        "BackRail",
        [
            ((-0.21, 0.11, 0.73), (-0.23, 0.05, 0.73), (-0.19, 0.19, 0.74)),
            ((0.0, 0.225, 0.765), (-0.11, 0.225, 0.765), (0.11, 0.225, 0.765)),
            ((0.21, 0.11, 0.73), (0.19, 0.19, 0.74), (0.23, 0.05, 0.73)),
        ],
        radius=0.030, mat=P["oak"], res=18, bevel_res=10,
    )
    save_and_export("dining_chair")


def build_bar_stool(P):
    for sx in (-1, 1):
        for sy in (-1, 1):
            make_cylinder(f"Leg_{sx}_{sy}", (sx * 0.16, sy * 0.16, 0.31), 0.011, 0.62, P["matte_black"], verts=12, r_top=0.014)
    make_curve_tube(
        "Footrest",
        [(-0.16, -0.16, 0.22), (0.16, -0.16, 0.22), (0.16, 0.16, 0.22), (-0.16, 0.16, 0.22), (-0.16, -0.16, 0.22)],
        radius=0.0085, mat=P["matte_black"], res=6, bevel_res=8, fill_caps=False,
    )
    make_cylinder("Seat", (0.0, 0.0, 0.642), 0.192, 0.044, P["oak"], verts=32, bevel=0.008)
    make_box("LowBack", (0.0, 0.165, 0.76), (0.34, 0.038, 0.085), P["oak"], bevel=0.014, bevel_segs=2)
    for sx in (-1, 1):
        make_cylinder(f"BackPost_{sx}", (sx * 0.12, 0.16, 0.70), 0.009, 0.12, P["matte_black"], verts=10)
    save_and_export("bar_stool")


def build_pendant_lamp(P):
    # Canopy at Z=0 hanging downward to -0.82
    make_cylinder("Canopy", (0.0, 0.0, -0.014), 0.058, 0.028, P["matte_black"], verts=24)
    make_cylinder("Cord", (0.0, 0.0, -0.30), 0.004, 0.56, P["matte_black"], verts=10)
    make_cylinder("BrassCollar", (0.0, 0.0, -0.585), 0.026, 0.052, P["brass"], verts=22, r_top=0.018)
    make_sphere("Globe", (0.0, 0.0, -0.71), (0.118, 0.118, 0.118), P["warm_glass"], segs=28, rings=18)
    save_and_export("pendant_lamp")


def build_potted_plant(P):
    make_cylinder("Pot", (0.0, 0.0, 0.21), 0.155, 0.42, P["ceramic"], verts=28, r_top=0.215, bevel=0.012)
    make_cylinder("Soil", (0.0, 0.0, 0.405), 0.185, 0.022, P["soil"], verts=24)
    branches = [
        [(0.0, 0.0, 0.40), (0.03, -0.02, 0.68), (0.09, -0.05, 0.98), (0.15, -0.09, 1.26)],
        [(0.01, 0.0, 0.58), (-0.08, 0.04, 0.86), (-0.18, 0.10, 1.14)],
        [(0.02, 0.0, 0.72), (-0.04, -0.11, 0.98), (-0.09, -0.18, 1.22)],
        [(0.04, 0.0, 0.86), (0.16, 0.09, 1.10)],
    ]
    for i, br in enumerate(branches):
        make_curve_tube(f"Stem_{i}", br, 0.012, P["stem"], res=10, bevel_res=8)
    tips = [
        (0.15, -0.09, 1.28, 0.16), (0.09, -0.16, 1.18, 0.14), (0.21, 0.04, 1.12, 0.13),
        (-0.18, 0.10, 1.16, 0.16), (-0.09, 0.12, 1.03, 0.13), (-0.22, 0.0, 1.03, 0.12),
        (-0.09, -0.18, 1.24, 0.15), (0.02, -0.20, 1.11, 0.13), (0.02, -0.02, 1.34, 0.14),
        (0.16, 0.09, 1.12, 0.15), (-0.02, -0.02, 1.05, 0.14), (0.08, 0.05, 0.93, 0.12),
    ]
    for idx, (lx, ly, lz, sc) in enumerate(tips):
        for k in range(5):
            a = k * (math.tau / 5.0) + lx * 7.0
            ca, sa = math.cos(a), math.sin(a)
            make_sphere(
                f"Leaf_{idx}_{k}",
                (lx + ca * sc * 0.52, ly + sa * sc * 0.52, lz + math.sin(k * 1.9) * 0.065),
                (sc * 0.44, sc * 0.24, 0.018),
                P["leaf"], segs=10, rings=6,
            )
    save_and_export("potted_plant")


def build_outdoor_tree(P):
    make_cylinder("Trunk", (0.0, 0.0, 0.95), 0.165, 1.90, P["stem"], verts=16, r_top=0.115)
    make_curve_tube("Branch_0", [(0.0, 0.0, 1.5), (0.45, -0.25, 2.35)], 0.06, P["stem"], res=8, bevel_res=8)
    make_curve_tube("Branch_1", [(0.0, 0.0, 1.6), (-0.42, 0.20, 2.45)], 0.055, P["stem"], res=8, bevel_res=8)
    make_curve_tube("Branch_2", [(0.0, 0.0, 1.7), (0.10, 0.38, 2.75)], 0.05, P["stem"], res=8, bevel_res=8)
    puffs = [
        (0.0, 0.0, 2.85, 1.05, 1.00, 0.85),
        (0.62, -0.35, 2.48, 0.72, 0.68, 0.58),
        (-0.58, 0.26, 2.55, 0.76, 0.70, 0.60),
        (0.22, 0.52, 2.95, 0.68, 0.65, 0.56),
        (-0.20, -0.58, 2.45, 0.62, 0.60, 0.52),
        (0.08, -0.08, 3.38, 0.72, 0.68, 0.58),
    ]
    for i, (px, py, pz, rx, ry, rz) in enumerate(puffs):
        make_sphere(f"Canopy_{i}", (px, py, pz), (rx, ry, rz), P["leaf"], segs=18, rings=12)
    save_and_export("outdoor_tree")


def build_modern_ev(P):
    # Front faces Blender -Y (= Godot +Z)
    make_box("EV_Rocker", (0.0, 0.0, 0.30), (1.82, 4.22, 0.16), P["matte_black"], bevel=0.04, bevel_segs=2)
    make_box("EV_Body", (0.0, 0.0, 0.66), (1.84, 4.32, 0.60), P["ev_paint"], bevel=0.14, bevel_segs=3, subsurf=1)
    make_box("EV_Glass", (0.0, 0.24, 1.15), (1.56, 2.52, 0.50), P["ev_glass"], bevel=0.15, bevel_segs=3)
    make_box("EV_Roof", (0.0, 0.26, 1.43), (1.50, 2.38, 0.12), P["ev_paint"], bevel=0.05, bevel_segs=2)
    for sx in (-1, 1):
        make_box(f"EV_Mirror_{sx}", (sx * 0.96, -0.58, 1.00), (0.18, 0.14, 0.11), P["ev_paint"], bevel=0.03)
    make_box("EV_Headlight", (0.0, -2.13, 0.78), (1.46, 0.06, 0.055), P["headlight"], bevel=0.015)
    make_box("EV_Taillight", (0.0, 2.14, 0.84), (1.54, 0.06, 0.065), P["taillight"], bevel=0.015)
    for sx in (-1, 1):
        for sy in (-1.38, 1.38):
            wx = sx * 0.84
            make_cylinder(f"Tire_{sx}_{sy}", (wx, sy, 0.36), 0.36, 0.24, P["tire"], verts=28, rot=(0, math.pi * 0.5, 0))
            make_cylinder(f"Rim_{sx}_{sy}", (wx, sy, 0.36), 0.23, 0.265, P["alloy"], verts=22, rot=(0, math.pi * 0.5, 0))
    save_and_export("modern_ev")


def main():
    builders = [
        ("kitchen_sink", lambda: build_kitchen_sink(get_palette())),
        ("bath_sink", lambda: build_bath_sink(get_palette())),
        ("alcove_tub", lambda: build_alcove_tub(get_palette())),
        ("soaking_tub", lambda: build_soaking_tub(get_palette())),
        ("toilet", lambda: build_toilet(get_palette())),
        ("washer_dryer", lambda: build_washer_dryer(get_palette())),
        ("kitchen_range", lambda: build_kitchen_range(get_palette())),
        ("kitchen_fridge", lambda: build_kitchen_fridge(get_palette())),
        ("bed_king", lambda: _build_bed_fresh("bed_king", 1.93, 2.03, "duvet_sage")),
        ("bed_queen_slate", lambda: _build_bed_fresh("bed_queen_slate", 1.52, 2.03, "ev_paint")),
        ("bed_queen_sand", lambda: _build_bed_fresh("bed_queen_sand", 1.52, 2.03, "duvet_sand")),
        ("sofa_3seat", lambda: _build_sofa_fresh("sofa_3seat", 2.20, 0.90, 3)),
        ("loveseat", lambda: _build_sofa_fresh("loveseat", 1.65, 0.86, 2)),
        ("armchair", lambda: build_armchair(get_palette())),
        ("dining_chair", lambda: build_dining_chair(get_palette())),
        ("bar_stool", lambda: build_bar_stool(get_palette())),
        ("pendant_lamp", lambda: build_pendant_lamp(get_palette())),
        ("potted_plant", lambda: build_potted_plant(get_palette())),
        ("outdoor_tree", lambda: build_outdoor_tree(get_palette())),
        ("modern_ev", lambda: build_modern_ev(get_palette())),
    ]
    for label, fn in builders:
        reset_scene()
        fn()
    print(f"=== Blender 5.3 build complete: {len(builders)} assets ===")


def _build_bed_fresh(name, w, l, mat_key):
    P = get_palette()
    build_bed(name, w, l, P[mat_key], P)


def _build_sofa_fresh(name, w, d, seats):
    P = get_palette()
    build_sofa(name, w, d, seats, P)


if __name__ == "__main__":
    main()
