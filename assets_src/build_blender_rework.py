"""
Blender 5.3.1 rework & additional furniture/utility asset builders:
- Realistic multi-station lofted modern EV fastback sedan (zero boxy car!)
- True botanical individual-leaf potted plant & courtyard tree (zero spheres/balls!)
- All remaining boxy showroom furniture & fixtures rebuilt in Blender

Run standalone or via build_blender_assets.py:
  /Applications/Blender.app/Contents/MacOS/Blender -b --python assets_src/build_blender_rework.py
"""

import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_blender_assets as base


def make_double_sided_mat(name, color, metallic=0.0, roughness=0.48, emission=None, emission_strength=0.0):
    mat = base.make_mat(name, color, metallic=metallic, roughness=roughness, emission=emission, emission_strength=emission_strength)
    mat.use_backface_culling = False
    return mat


def get_extra_palette():
    P = base.get_palette()
    P.update({
        "leaf_dark": make_double_sided_mat("Botanical_Dark", (0.12, 0.25, 0.11), roughness=0.52),
        "leaf_mid": make_double_sided_mat("Botanical_Mid", (0.19, 0.36, 0.15), roughness=0.50),
        "leaf_bright": make_double_sided_mat("Botanical_Bright", (0.28, 0.46, 0.20), roughness=0.48),
        "bark": base.make_mat("Tree_Bark", (0.27, 0.20, 0.15), roughness=0.92),
        "pebble": base.make_mat("River_Pebble", (0.56, 0.53, 0.49), roughness=0.72),
        "cedar": base.make_mat("Warm_Cedar", (0.56, 0.35, 0.20), roughness=0.58),
        "walnut": base.make_mat("Warm_Walnut", (0.34, 0.23, 0.16), roughness=0.46),
        "charcoal": base.make_mat("Charcoal_Steel", (0.18, 0.19, 0.21), metallic=0.45, roughness=0.46),
        "mirror_satin": base.make_mat("Mirror_Satin_Glass", (0.76, 0.80, 0.82), metallic=0.38, roughness=0.14),
        "mirror_halo": base.make_mat("Mirror_LED_Halo", (1.0, 0.94, 0.84), roughness=0.2, emission=(1.0, 0.92, 0.78), emission_strength=1.8),
        "caliper_red": base.make_mat("Brake_Caliper_Red", (0.68, 0.10, 0.08), metallic=0.35, roughness=0.28),
        "rotor_steel": base.make_mat("Brake_Rotor", (0.52, 0.54, 0.56), metallic=0.92, roughness=0.32),
        "car_paint": base.make_mat("EV_Satin_SlateBlue", (0.20, 0.26, 0.32), metallic=0.78, roughness=0.18),
        "car_trim": base.make_mat("EV_Gloss_Black", (0.04, 0.045, 0.05), metallic=0.35, roughness=0.14),
        "car_glass": base.make_mat("EV_Tinted_Glass", (0.04, 0.06, 0.09), metallic=0.18, roughness=0.05),
        "car_well": base.make_mat("EV_Wheel_Well", (0.03, 0.03, 0.035), roughness=0.92),
        "book_cream": base.make_mat("Book_Cream", (0.86, 0.82, 0.74), roughness=0.80),
        "book_sage": base.make_mat("Book_Sage", (0.38, 0.48, 0.40), roughness=0.78),
        "book_slate": base.make_mat("Book_Slate", (0.26, 0.32, 0.38), roughness=0.78),
        "book_clay": base.make_mat("Book_Clay", (0.64, 0.37, 0.27), roughness=0.80),
        "tote_gray": base.make_mat("Storage_Tote_Gray", (0.32, 0.34, 0.37), roughness=0.58),
        "tote_lid": base.make_mat("Storage_Tote_Lid", (0.14, 0.15, 0.17), roughness=0.50),
        "desk_mat": base.make_mat("Desk_Felt_Mat", (0.28, 0.27, 0.26), roughness=0.92),
        "lamp_shade": base.make_mat("Linen_Lamp_Shade", (0.94, 0.90, 0.82), roughness=0.82, emission=(1.0, 0.88, 0.68), emission_strength=0.45),
    })
    return P


# ---------------------------------------------------------------------------
# A. Realistic Modern Electric Fastback Sedan (modern_ev.glb)
# ---------------------------------------------------------------------------
def _arch_lift(y, axle_y, arch_r=0.395, base_z=0.18):
    dy = abs(y - axle_y)
    if dy < arch_r:
        return max(base_z, 0.34 + math.sqrt(max(0.0, arch_r * arch_r - dy * dy)))
    return base_z


def _make_tire_mesh(name, cx, cy, cz, r_outer, r_inner, half_w, mat):
    """True hollow profile tire with rounded shoulders & sidewall curve."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    segs = 32
    prof = [
        (-half_w * 0.88, r_inner),
        (-half_w, r_inner + 0.035),
        (-half_w, r_outer - 0.032),
        (-half_w * 0.84, r_outer),
        (half_w * 0.84, r_outer),
        (half_w, r_outer - 0.032),
        (half_w, r_inner + 0.035),
        (half_w * 0.88, r_inner),
    ]
    rings = []
    for px, pr in prof:
        ring = []
        for s in range(segs):
            a = math.tau * (s / segs)
            ring.append(bm.verts.new((cx + px, cy + math.cos(a) * pr, cz + math.sin(a) * pr)))
        rings.append(ring)
    nr = len(rings)
    for k in range(nr):
        r0, r1 = rings[k], rings[(k + 1) % nr]
        for s in range(segs):
            t = (s + 1) % segs
            bm.faces.new((r0[s], r0[t], r1[t], r1[s]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    base.link_obj(obj)
    return base.finalize_mesh(obj, mat, smooth=True)


def _make_wheel_assembly(side_sign, axle_y, P):
    """Builds hollow treaded tire, 5-spoke concave alloy rim, brake rotor, red caliper & inner wheel well."""
    wx = side_sign * 0.815
    wz = 0.34
    tag = f"{'R' if side_sign > 0 else 'L'}_{'F' if axle_y < 0 else 'R'}"
    _make_tire_mesh(f"Tire_{tag}", wx, axle_y, wz, r_outer=0.34, r_inner=0.23, half_w=0.118, mat=P["tire"])
    # Dark outer rim barrel ring
    base.make_cylinder(f"RimBarrel_{tag}", (wx - side_sign * 0.015, axle_y, wz), 0.234, 0.17, P["charcoal"], verts=32, rot=(0, math.pi * 0.5, 0))
    # Metallic brake rotor visible behind spokes
    base.make_cylinder(f"Rotor_{tag}", (wx + side_sign * 0.03, axle_y, wz), 0.175, 0.022, P["rotor_steel"], verts=26, rot=(0, math.pi * 0.5, 0))
    # Red brake caliper (facing toward center of wheelbase)
    cal_y = axle_y + (0.115 if axle_y < 0 else -0.115)
    base.make_box(f"Caliper_{tag}", (wx + side_sign * 0.038, cal_y, wz + 0.035), (0.048, 0.075, 0.11), P["caliper_red"], bevel=0.012)
    # 5 sculpted wide tapered alloy spokes + center hub cap
    hub_x = wx + side_sign * 0.098
    base.make_cylinder(f"Hub_{tag}", (hub_x, axle_y, wz), 0.058, 0.034, P["alloy"], verts=24, rot=(0, math.pi * 0.5, 0))
    base.make_cylinder(f"HubCap_{tag}", (hub_x + side_sign * 0.015, axle_y, wz), 0.028, 0.016, P["car_trim"], verts=18, rot=(0, math.pi * 0.5, 0))
    for k in range(5):
        a = k * (math.tau / 5.0) + 0.2
        dy, dz = math.cos(a), math.sin(a)
        sp_y = axle_y + dy * 0.130
        sp_z = wz + dz * 0.130
        base.make_box(
            f"Spoke_{tag}_{k}",
            (hub_x - side_sign * 0.008, sp_y, sp_z),
            (0.026, 0.044, 0.195),
            P["alloy"], bevel=0.007,
            rot=(a - math.pi * 0.5, 0, 0),
        )
    # Dark inner wheel-well liner tucked cleanly inside fender
    base.make_cylinder(f"Well_{tag}", (side_sign * 0.70, axle_y, wz + 0.02), 0.36, 0.28, P["car_well"], verts=24, rot=(0, math.pi * 0.5, 0))


def _make_lofted_shell(name, stations, mat, subsurf=1):
    """Builds a closed watertight symmetric lofted automotive body mesh from Y cross-sections."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for y, z_bot, z_outer_bot, z_mid, z_belt, z_center, w_bot, w_mid, w_belt in stations:
        pts = [
            (0.0, y, z_bot),
            (w_bot, y, z_outer_bot),
            (w_mid, y, z_mid),
            (w_belt, y, z_belt),
            (w_belt * 0.58, y, (z_belt + z_center) * 0.5 + 0.015),
            (0.0, y, z_center),
            (-w_belt * 0.58, y, (z_belt + z_center) * 0.5 + 0.015),
            (-w_belt, y, z_belt),
            (-w_mid, y, z_mid),
            (-w_bot, y, z_outer_bot),
        ]
        rings.append([bm.verts.new(p) for p in pts])
    n = len(rings[0])
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    v_front = bm.verts.new((0.0, stations[0][0] - 0.015, (stations[0][1] + stations[0][5]) * 0.5))
    v_rear = bm.verts.new((0.0, stations[-1][0] + 0.015, (stations[-1][1] + stations[-1][5]) * 0.5))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rings[0][j], rings[0][i], v_front))
        bm.faces.new((rings[-1][i], rings[-1][j], v_rear))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    base.link_obj(obj)
    return base.finalize_mesh(obj, mat, smooth=True, subsurf=subsurf)


def build_modern_ev(P):
    # Sleek modern electric fastback sedan (front = Blender -Y / Godot +Z)
    # Wheel axles at Y = -1.36 (front) and Y = +1.40 (rear), bottom tires rest flush on Z = 0.00
    raw = [
        (-2.08, 0.22, 0.24, 0.38, 0.50, 0.52, 0.62, 0.68, 0.64),
        (-1.98, 0.20, 0.22, 0.48, 0.64, 0.66, 0.78, 0.85, 0.80),
        (-1.74, 0.19, 0.22, 0.54, 0.75, 0.73, 0.84, 0.91, 0.86),
        (-1.56, 0.19, 0.52, 0.66, 0.79, 0.77, 0.84, 0.93, 0.88),
        (-1.36, 0.19, 0.73, 0.77, 0.82, 0.80, 0.84, 0.94, 0.89),
        (-1.16, 0.19, 0.52, 0.66, 0.83, 0.82, 0.84, 0.93, 0.88),
        (-0.88, 0.19, 0.21, 0.54, 0.85, 0.85, 0.84, 0.91, 0.86),
        (-0.30, 0.19, 0.21, 0.54, 0.86, 0.86, 0.84, 0.90, 0.86),
        (0.45,  0.19, 0.21, 0.56, 0.88, 0.87, 0.84, 0.91, 0.86),
        (1.06,  0.19, 0.22, 0.58, 0.90, 0.89, 0.84, 0.93, 0.87),
        (1.20,  0.20, 0.52, 0.68, 0.91, 0.90, 0.84, 0.94, 0.88),
        (1.40,  0.20, 0.73, 0.78, 0.92, 0.91, 0.84, 0.95, 0.89),
        (1.60,  0.21, 0.52, 0.68, 0.92, 0.92, 0.84, 0.93, 0.88),
        (1.86,  0.23, 0.26, 0.62, 0.90, 0.92, 0.80, 0.87, 0.82),
        (2.04,  0.26, 0.29, 0.58, 0.84, 0.86, 0.72, 0.79, 0.74),
        (2.12,  0.29, 0.32, 0.54, 0.75, 0.76, 0.62, 0.68, 0.64),
    ]
    _make_lofted_shell("EV_BodyShell", raw, P["car_paint"], subsurf=1)

    # Flush lower aero trim (tucked snugly under body)
    base.make_box("EV_Splitter", (0.0, -1.86, 0.215), (1.30, 0.14, 0.036), P["car_trim"], bevel=0.010)
    for sx in (-1, 1):
        base.make_box(f"EV_SideSkirt_{sx}", (sx * 0.79, 0.02, 0.215), (0.09, 1.80, 0.048), P["car_trim"], bevel=0.010)
    base.make_box("EV_Diffuser", (0.0, 1.90, 0.27), (1.20, 0.14, 0.09), P["car_trim"], bevel=0.014)
    # Recessed dark front lower intake opening (clearly proud of nose curve)
    base.make_box("EV_FrontIntake", (0.0, -2.075, 0.34), (0.94, 0.08, 0.11), P["car_well"], bevel=0.016)
    base.make_box("EV_FrontGrilleBar", (0.0, -2.115, 0.34), (0.86, 0.02, 0.018), P["car_trim"], bevel=0.004)

    # Sleek panoramic tinted fastback glass greenhouse (no floating saucer cap or protruding pillar tabs!)
    glass_stations = [
        (-0.88, 0.81, 0.82, 0.85, 0.86, 0.86, 0.71, 0.73, 0.70),
        (-0.56, 0.83, 0.84, 0.98, 1.12, 1.15, 0.73, 0.71, 0.65),
        (-0.20, 0.84, 0.85, 1.10, 1.32, 1.36, 0.73, 0.70, 0.59),
        (0.28,  0.85, 0.86, 1.12, 1.36, 1.40, 0.73, 0.69, 0.58),
        (0.84,  0.87, 0.88, 1.09, 1.28, 1.32, 0.72, 0.68, 0.57),
        (1.36,  0.88, 0.89, 1.00, 1.10, 1.14, 0.71, 0.67, 0.58),
        (1.76,  0.89, 0.90, 0.92, 0.95, 0.96, 0.65, 0.64, 0.58),
    ]
    _make_lofted_shell("EV_Greenhouse", glass_stations, P["car_glass"], subsurf=1)

    for sx in (-1, 1):
        # Side mirrors on angled stalks
        base.make_box(f"EV_MirrorStalk_{sx}", (sx * 0.82, -0.60, 0.89), (0.14, 0.042, 0.028), P["car_trim"], bevel=0.008, rot=(0, -sx * 0.22, 0))
        base.make_box(f"EV_MirrorCap_{sx}", (sx * 0.91, -0.58, 0.92), (0.15, 0.11, 0.075), P["car_paint"], bevel=0.024, subsurf=1)
        # Flush matte-black door handles
        for hy in (-0.06, 0.76):
            base.make_box(f"EV_Handle_{sx}_{hy:.2f}", (sx * 0.885, hy, 0.77), (0.018, 0.155, 0.024), P["car_trim"], bevel=0.006)
        # Visible dark headlight bezel + bright swept LED DRL blade hugging nose surface
        base.make_box(f"EV_HeadBezel_{sx}", (sx * 0.56, -2.01, 0.56), (0.34, 0.13, 0.068), P["car_well"], bevel=0.018, rot=(0.20, -sx * 0.14, sx * 0.34))
        base.make_box(f"EV_HeadBlade_{sx}", (sx * 0.56, -2.045, 0.565), (0.30, 0.09, 0.036), P["headlight"], bevel=0.010, rot=(0.20, -sx * 0.14, sx * 0.34))

    # Visible full-width recessed red LED taillight bar across tail contour
    base.make_box("EV_TailBezel", (0.0, 2.08, 0.71), (1.28, 0.08, 0.078), P["car_well"], bevel=0.020)
    base.make_box("EV_TailBar", (0.0, 2.115, 0.71), (1.20, 0.04, 0.034), P["taillight"], bevel=0.008)
    # Rear license plate recess
    base.make_box("EV_PlateRear", (0.0, 2.11, 0.50), (0.44, 0.04, 0.11), P["car_trim"], bevel=0.006)

    # 4 detailed 5-spoke concave alloy wheels with rotors & red calipers
    for sx in (-1, 1):
        for ay in (-1.36, 1.40):
            _make_wheel_assembly(sx, ay, P)

    base.save_and_export("modern_ev")


# ---------------------------------------------------------------------------
# B. Real Individual-Leaf Botanical Plants & Trees (ZERO spheres/balls!)
# ---------------------------------------------------------------------------
def _append_leaf_blade(bm, origin, rot_euler, length, width, arch=0.05, fold=0.02, fiddle=False):
    """Appends a realistic curved, folded 3D botanical leaf blade directly to a shared bmesh."""
    rot_m = Euler(rot_euler, 'XYZ').to_matrix().to_4x4()
    trans_m = Matrix.Translation(Vector(origin)) @ rot_m

    # Normalized lengthwise stations (t, width_factor)
    if fiddle:
        # Fiddle-leaf fig iconic waisted broad leaf silhouette
        prof = [
            (0.00, 0.06),
            (0.14, 0.42),
            (0.32, 0.56),
            (0.50, 0.48),
            (0.72, 0.88),
            (0.88, 0.62),
            (1.00, 0.02),
        ]
    else:
        # Crisp ovate-lanceolate tree leaf silhouette
        prof = [
            (0.00, 0.04),
            (0.22, 0.68),
            (0.50, 0.96),
            (0.78, 0.56),
            (1.00, 0.02),
        ]
    rows = []
    for t, wf in prof:
        y = t * length
        hw = wf * width * 0.5
        # Natural upward lift then gentle downward droop
        z_spine = math.sin(t * math.pi) * arch * 0.55 - (t * t) * arch * 0.85
        z_edge = z_spine + wf * fold
        v_l = bm.verts.new(trans_m @ Vector((-hw, y, z_edge)))
        v_c = bm.verts.new(trans_m @ Vector((0.0, y, z_spine)))
        v_r = bm.verts.new(trans_m @ Vector((hw, y, z_edge)))
        rows.append((v_l, v_c, v_r))
    for k in range(len(rows) - 1):
        a0, a1, a2 = rows[k]
        b0, b1, b2 = rows[k + 1]
        bm.faces.new((a0, a1, b1, b0))
        bm.faces.new((a1, a2, b2, b1))


def build_potted_plant(P):
    rng = random.Random(42)
    # Fluted architectural ceramic planter
    pot_mesh = bpy.data.meshes.new("FlutedPot")
    bm = bmesh.new()
    segs = 48
    rings = []
    for rz, rr in [(0.0, 0.155), (0.04, 0.165), (0.38, 0.218), (0.415, 0.222), (0.425, 0.210), (0.385, 0.195)]:
        ring = []
        for s in range(segs):
            a = math.tau * (s / segs)
            flute = 0.007 * math.sin(a * 24.0) if (0.03 < rz < 0.40 and rr > 0.20) else 0.0
            r = rr + flute
            ring.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, rz)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for s in range(segs):
            t = (s + 1) % segs
            bm.faces.new((rings[k][s], rings[k][t], rings[k + 1][t], rings[k + 1][s]))
    vb = bm.verts.new((0.0, 0.0, 0.0))
    for s in range(segs):
        t = (s + 1) % segs
        bm.faces.new((rings[0][t], rings[0][s], vb))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(pot_mesh)
    bm.free()
    pot_obj = bpy.data.objects.new("FlutedPot", pot_mesh)
    base.link_obj(pot_obj)
    base.finalize_mesh(pot_obj, P["ceramic"], smooth=True)

    # Soil mound + decorative river pebbles
    base.make_cylinder("Soil", (0.0, 0.0, 0.385), 0.196, 0.028, P["soil"], verts=24)
    for pi in range(10):
        pa = pi * (math.tau / 10.0) + rng.uniform(-0.2, 0.2)
        pr = rng.uniform(0.06, 0.16)
        base.make_sphere(
            f"Pebble_{pi}",
            (math.cos(pa) * pr, math.sin(pa) * pr, 0.402),
            (rng.uniform(0.020, 0.032), rng.uniform(0.016, 0.026), rng.uniform(0.008, 0.013)),
            P["pebble"], segs=8, rings=5,
        )

    # 3 organic curved branching stems
    stems = [
        [(0.0, 0.0, 0.38), (0.03, -0.02, 0.65), (0.08, -0.06, 0.96), (0.14, -0.10, 1.24), (0.17, -0.12, 1.40)],
        [(-0.02, 0.02, 0.38), (-0.07, 0.05, 0.64), (-0.14, 0.09, 0.92), (-0.19, 0.12, 1.18)],
        [(0.02, 0.03, 0.38), (0.04, 0.08, 0.62), (-0.03, 0.15, 0.88), (-0.08, 0.19, 1.12)],
    ]
    petioles = []
    leaf_bms = [bmesh.new(), bmesh.new(), bmesh.new()]
    for si, pts in enumerate(stems):
        base.make_curve_tube(f"Stem_{si}", pts, 0.012 - si * 0.001, P["stem"], res=12, bevel_res=8)
        # Sprout alternating petioles & sculpted fiddle leaves along the upper 70% of each stem
        for pi in range(1, len(pts)):
            p0 = Vector(pts[pi - 1])
            p1 = Vector(pts[pi])
            count = 5 if si == 0 else 4
            for li in range(count):
                frac = (li + 0.3) / count
                attach = p0.lerp(p1, frac)
                if attach.z < 0.56:
                    continue
                yaw = (si * 2.1 + pi * 1.7 + li * 2.39996) + rng.uniform(-0.25, 0.25)
                pet_len = rng.uniform(0.055, 0.095)
                pitch_up = rng.uniform(0.32, 0.72)
                tip = attach + Vector((math.sin(yaw) * pet_len, -math.cos(yaw) * pet_len, math.sin(pitch_up) * pet_len))
                petioles.append((attach, tip))
                # Leaf blade extending outward from petiole tip
                leaf_len = rng.uniform(0.19, 0.28)
                leaf_wid = leaf_len * rng.uniform(0.56, 0.70)
                # In _append_leaf_blade, blade runs along local +Y
                l_yaw = yaw + math.pi + rng.uniform(-0.2, 0.2)
                l_pitch = rng.uniform(0.05, 0.52) - (0.35 if attach.z < 0.88 else 0.0)
                l_roll = rng.uniform(-0.24, 0.24)
                lbm = leaf_bms[rng.randrange(3)]
                _append_leaf_blade(lbm, tip, (l_pitch, l_roll, l_yaw), leaf_len, leaf_wid, arch=leaf_len * 0.26, fold=leaf_wid * 0.14, fiddle=True)

    # Crown top rosette leaves
    for si, pts in enumerate(stems):
        apex = Vector(pts[-1])
        for k in range(4):
            yaw = k * (math.tau / 4.0) + si * 0.8
            l_pitch = rng.uniform(0.35, 0.75)
            l_len = rng.uniform(0.16, 0.23)
            _append_leaf_blade(leaf_bms[k % 3], apex, (l_pitch, rng.uniform(-0.18, 0.18), yaw), l_len, l_len * 0.62, arch=l_len * 0.22, fold=0.018, fiddle=True)

    # Build petiole mesh cleanly in one object
    pet_mesh = bpy.data.meshes.new("Petioles")
    pbm = bmesh.new()
    for a, b_pt in petioles:
        d = (b_pt - a).normalized()
        side = d.cross(Vector((0, 0, 1)))
        if side.length < 0.01:
            side = Vector((1, 0, 0))
        side.normalize()
        up = side.cross(d).normalized()
        r = 0.0032
        r0 = [pbm.verts.new(a + (side * math.cos(q) + up * math.sin(q)) * r) for q in (0, 2.094, 4.188)]
        r1 = [pbm.verts.new(b_pt + (side * math.cos(q) + up * math.sin(q)) * (r * 0.75)) for q in (0, 2.094, 4.188)]
        for i in range(3):
            j = (i + 1) % 3
            pbm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bmesh.ops.recalc_face_normals(pbm, faces=pbm.faces)
    pbm.to_mesh(pet_mesh)
    pbm.free()
    pet_obj = bpy.data.objects.new("Petioles", pet_mesh)
    base.link_obj(pet_obj)
    base.finalize_mesh(pet_obj, P["stem"], smooth=True)

    mats = [P["leaf_dark"], P["leaf_mid"], P["leaf_bright"]]
    for idx, lbm in enumerate(leaf_bms):
        bmesh.ops.recalc_face_normals(lbm, faces=lbm.faces)
        lm = bpy.data.meshes.new(f"FiddleLeaves_{idx}")
        lbm.to_mesh(lm)
        lbm.free()
        lo = bpy.data.objects.new(f"FiddleLeaves_{idx}", lm)
        base.link_obj(lo)
        base.finalize_mesh(lo, mats[idx], smooth=True)

    base.save_and_export("potted_plant")


def build_outdoor_tree(P):
    rng = random.Random(108)
    # Flared organic trunk
    trunk_pts = [(0.0, 0.0, 0.0), (0.04, -0.02, 0.75), (-0.03, 0.04, 1.48), (0.02, 0.01, 2.05)]
    base.make_curve_tube("Trunk", trunk_pts, 0.145, P["bark"], res=12, bevel_res=10)
    # Flared root collar
    base.make_cylinder("RootFlare", (0.0, 0.0, 0.24), 0.24, 0.52, P["bark"], verts=16, r_top=0.148)

    tips = []
    # 4 primary limbs -> 3 secondary branches each = 12 leafy sprays
    limb_specs = [
        (Vector((0.02, 0.01, 1.85)), Vector((0.85, -0.45, 2.75))),
        (Vector((-0.02, 0.03, 1.78)), Vector((-0.82, 0.42, 2.82))),
        (Vector((0.00, 0.02, 1.92)), Vector((0.35, 0.88, 3.05))),
        (Vector((0.02, -0.01, 1.98)), Vector((-0.38, -0.82, 3.12))),
    ]
    for li, (p0, p1) in enumerate(limb_specs):
        mid = p0.lerp(p1, 0.52) + Vector((rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), 0.14))
        base.make_curve_tube(f"Limb_{li}", [p0, mid, p1], 0.068, P["bark"], res=8, bevel_res=8)
        for si in range(3):
            a = li * 1.55 + si * 1.05 + rng.uniform(-0.25, 0.25)
            reach = rng.uniform(0.55, 0.85)
            dz = rng.uniform(0.32, 0.82)
            sp = p1 + Vector((math.cos(a) * reach, math.sin(a) * reach, dz))
            base.make_curve_tube(f"SubBranch_{li}_{si}", [p1, sp], 0.030, P["bark"], res=6, bevel_res=6)
            tips.append(sp)
            # Fine fork twig
            twig = sp + Vector((math.cos(a + 0.65) * 0.42, math.sin(a + 0.65) * 0.42, rng.uniform(0.18, 0.48)))
            base.make_curve_tube(f"Twig_{li}_{si}", [sp, twig], 0.016, P["bark"], res=4, bevel_res=6)
            tips.append(twig)

    # Central leader limb for balanced crown silhouette
    leader_top = Vector((0.06, 0.05, 3.85))
    base.make_curve_tube("Leader", [(0.02, 0.01, 1.98), (-0.08, 0.06, 2.95), leader_top], 0.052, P["bark"], res=8, bevel_res=8)
    for k in range(4):
        a = k * (math.tau / 4.0) + 0.4
        tp = leader_top + Vector((math.cos(a) * 0.55, math.sin(a) * 0.55, rng.uniform(0.05, 0.45)))
        tips.append(tp)

    # 550+ individually sculpted, angled 3D botanical leaves clustered densely around branch tips (zero spheres!)
    leaf_bms = [bmesh.new(), bmesh.new(), bmesh.new()]
    for tip in tips:
        for _ in range(24):
            off = Vector((rng.gauss(0.0, 0.26), rng.gauss(0.0, 0.26), rng.gauss(0.05, 0.18)))
            pos = tip + off
            yaw = rng.uniform(0.0, math.tau)
            pitch = rng.uniform(-0.42, 0.70)
            roll = rng.uniform(-0.48, 0.48)
            l_len = rng.uniform(0.24, 0.36)
            l_wid = l_len * rng.uniform(0.50, 0.64)
            _append_leaf_blade(leaf_bms[rng.randrange(3)], pos, (pitch, roll, yaw), l_len, l_wid, arch=l_len * 0.24, fold=0.022, fiddle=False)

    mats = [P["leaf_dark"], P["leaf_mid"], P["leaf_bright"]]
    for idx, lbm in enumerate(leaf_bms):
        bmesh.ops.recalc_face_normals(lbm, faces=lbm.faces)
        lm = bpy.data.meshes.new(f"TreeLeaves_{idx}")
        lbm.to_mesh(lm)
        lbm.free()
        lo = bpy.data.objects.new(f"TreeLeaves_{idx}", lm)
        base.link_obj(lo)
        base.finalize_mesh(lo, mats[idx], smooth=True)

    base.save_and_export("outdoor_tree")


# ---------------------------------------------------------------------------
# C. All Remaining Boxy Showroom Furniture & Utility Props
# ---------------------------------------------------------------------------
def build_dining_table(name, width, depth, height, top_mat, P):
    # Beveled planked tabletop + sculptural angled matte-black trapezoid A-frame legs
    base.make_box("TableTop", (0.0, 0.0, height - 0.024), (width, depth, 0.048), top_mat, bevel=0.010, bevel_segs=2)
    base.make_box("Apron", (0.0, 0.0, height - 0.068), (width - 0.32, depth - 0.30, 0.042), P["matte_black"], bevel=0.006)
    for sx in (-1, 1):
        lx = sx * (width * 0.5 - 0.28)
        for sy in (-1, 1):
            base.make_box(f"Leg_{sx}_{sy}", (lx, sy * (depth * 0.26), (height - 0.05) * 0.5), (0.062, 0.058, height - 0.05), P["matte_black"], bevel=0.008, rot=(sy * 0.14, 0, 0))
        base.make_box(f"FootBar_{sx}", (lx, 0.0, 0.022), (0.064, depth * 0.72, 0.044), P["matte_black"], bevel=0.008)
    base.make_box("Stretcher", (0.0, 0.0, 0.20), (width - 0.58, 0.045, 0.045), P["matte_black"], bevel=0.006)
    base.save_and_export(name)


def build_coffee_table(P):
    # Pill/stadium beveled oak top on two fluted cylindrical pedestals (1.10 x 0.56 x 0.39)
    mesh = bpy.data.meshes.new("PillTop")
    bm = bmesh.new()
    pts = base.rounded_rect_ring(0.55, 0.28, 0.24, segs_corner=10)
    v_bot = [bm.verts.new((x, y, 0.34)) for x, y in pts]
    v_top = [bm.verts.new((x, y, 0.39)) for x, y in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_bot[i], v_bot[j], v_top[j], v_top[i]))
    vc_t = bm.verts.new((0, 0, 0.39))
    vc_b = bm.verts.new((0, 0, 0.34))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_top[i], v_top[j], vc_t))
        bm.faces.new((v_bot[j], v_bot[i], vc_b))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    top = bpy.data.objects.new("PillTop", mesh)
    base.link_obj(top)
    base.finalize_mesh(top, P["oak"], smooth=True, bevel_width=0.008, bevel_segs=2)
    for sx in (-0.30, 0.30):
        base.make_cylinder(f"Pedestal_{sx:.2f}", (sx, 0.0, 0.172), 0.115, 0.344, P["charcoal"], verts=24, bevel=0.006)
    base.save_and_export("coffee_table")


def build_nightstand(P):
    # 0.48W x 0.46D x 0.52H oak nightstand + 2 recessed drawers + warm ceramic bedside lamp
    for sx in (-1, 1):
        for sy in (-1, 1):
            base.make_cylinder(f"Leg_{sx}_{sy}", (sx * 0.19, sy * 0.17, 0.075), 0.014, 0.15, P["oak"], verts=12, r_top=0.020)
    base.make_box("Carcass", (0.0, 0.01, 0.33), (0.48, 0.44, 0.38), P["oak"], bevel=0.008)
    for dz, tag in [(0.24, "Bot"), (0.415, "Top")]:
        base.make_box(f"Drawer_{tag}", (0.0, -0.218, dz), (0.435, 0.024, 0.152), P["oak"], bevel=0.006)
        base.make_box(f"Pull_{tag}", (0.0, -0.240, dz), (0.14, 0.018, 0.014), P["matte_black"], bevel=0.003)
    # Minimalist ceramic table lamp on top (centered back slightly)
    base.make_cylinder("LampBase", (0.0, 0.04, 0.61), 0.068, 0.18, P["ceramic"], verts=22, r_top=0.038)
    base.make_cylinder("LampStem", (0.0, 0.04, 0.72), 0.008, 0.08, P["brass"], verts=12)
    base.make_cylinder("LampShade", (0.0, 0.04, 0.785), 0.125, 0.16, P["lamp_shade"], verts=26, r_top=0.095)
    base.save_and_export("nightstand")


def build_dresser(P):
    # 1.45W x 0.45D x 0.82H 6-drawer wide oak dresser
    for sx in (-1, 1):
        for sy in (-1, 1):
            base.make_cylinder(f"Leg_{sx}_{sy}", (sx * 0.65, sy * 0.17, 0.065), 0.018, 0.13, P["matte_black"], verts=12, r_top=0.024)
    base.make_box("Carcass", (0.0, 0.01, 0.47), (1.45, 0.43, 0.70), P["oak"], bevel=0.010)
    for col, cx in enumerate((-0.355, 0.355)):
        for row, cz in enumerate((0.245, 0.465, 0.685)):
            base.make_box(f"Drw_{col}_{row}", (cx, -0.215, cz), (0.685, 0.026, 0.198), P["oak"], bevel=0.006)
            base.make_box(f"Pull_{col}_{row}", (cx, -0.238, cz + 0.035), (0.18, 0.020, 0.015), P["matte_black"], bevel=0.004)
    base.save_and_export("dresser")


def build_media_console(P):
    # 2.20W x 0.42D x 0.48H low fluted oak credenza (front = Blender -Y = Godot +Z)
    for lx in (-0.98, -0.32, 0.32, 0.98):
        for sy in (-1, 1):
            base.make_cylinder(f"Leg_{lx:.2f}_{sy}", (lx, sy * 0.15, 0.06), 0.014, 0.12, P["matte_black"], verts=12)
    base.make_box("Frame", (0.0, 0.01, 0.30), (2.20, 0.40, 0.36), P["oak"], bevel=0.010)
    # Slatted vertical fluted oak door fronts
    for i in range(28):
        sx = -1.03 + i * (2.06 / 27.0)
        base.make_box(f"Slat_{i}", (sx, -0.20, 0.30), (0.052, 0.024, 0.31), P["oak"], bevel=0.005)
    base.save_and_export("media_console")


def build_bookcase(P):
    # 1.50W x 0.38D x 2.05H open matte-black steel frame + 5 oak shelves + books & vases
    for sx in (-0.73, 0.0, 0.73):
        for sy in (-0.17, 0.17):
            base.make_box(f"Post_{sx:.2f}_{sy:.2f}", (sx, sy, 1.025), (0.026, 0.026, 2.05), P["matte_black"], bevel=0.004)
    shelf_zs = (0.12, 0.56, 1.00, 1.44, 1.88)
    for idx, sz in enumerate(shelf_zs):
        base.make_box(f"Shelf_{idx}", (0.0, 0.0, sz), (1.48, 0.36, 0.032), P["oak"], bevel=0.006)
    # Decor: hardcover book stacks + ceramic vases
    book_mats = [P["book_cream"], P["book_sage"], P["book_slate"], P["book_clay"]]
    groups = [
        (-0.56, 0.576, 5), (-0.18, 1.016, 4), (0.28, 1.456, 6), (-0.42, 1.896, 4), (0.48, 0.136, 5),
    ]
    rng = random.Random(77)
    for gi, (gx, gz, count) in enumerate(groups):
        for bi in range(count):
            bh = rng.uniform(0.22, 0.29)
            bt = rng.uniform(0.028, 0.044)
            base.make_box(f"Book_{gi}_{bi}", (gx + bi * 0.046, rng.uniform(-0.04, 0.02), gz + bh * 0.5), (bt, 0.21, bh), book_mats[(gi + bi) % 4], bevel=0.003)
    base.make_cylinder("Vase1", (0.46, 0.0, 1.11), 0.068, 0.19, P["ceramic"], verts=20, r_top=0.040)
    base.make_cylinder("Vase2", (-0.44, 0.0, 1.54), 0.055, 0.17, P["throw_warm"], verts=20, r_top=0.032)
    base.make_sphere("SculptBall", (0.38, 0.0, 0.65), (0.075, 0.075, 0.075), P["brass"], segs=18, rings=12)
    base.save_and_export("bookcase")


def build_desk_monitor_set(P):
    # Desk surface = Z=0. Thin-bezel 27" monitor + L-stand + felt desk mat + keyboard + mouse
    base.make_box("DeskMat", (0.0, -0.05, 0.003), (0.72, 0.34, 0.006), P["desk_mat"], bevel=0.002)
    # L-stand
    base.make_box("StandFoot", (0.0, 0.11, 0.008), (0.20, 0.15, 0.012), P["stainless"], bevel=0.004)
    base.make_box("StandNeck", (0.0, 0.145, 0.14), (0.058, 0.018, 0.27), P["stainless"], bevel=0.004, rot=(-0.12, 0, 0))
    # Monitor bezel + crisp screen
    base.make_box("MonitorBody", (0.0, 0.115, 0.295), (0.61, 0.018, 0.365), P["matte_black"], bevel=0.006)
    base.make_box("MonitorScreen", (0.0, 0.104, 0.298), (0.59, 0.006, 0.342), P["appliance_glass"], bevel=0.002)
    # Slim keyboard & mouse
    base.make_box("Keyboard", (-0.06, -0.09, 0.012), (0.34, 0.115, 0.012), P["stainless"], bevel=0.004)
    base.make_sphere("Mouse", (0.22, -0.09, 0.014), (0.030, 0.052, 0.018), P["matte_black"], segs=16, rings=10)
    base.save_and_export("desk_monitor_set")


def build_dishwasher(P):
    # 0.60W x 0.62D x 0.85H built-in stainless panel dishwasher (front = Blender -Y = Godot +Z)
    base.make_box("DW_Body", (0.0, 0.02, 0.425), (0.595, 0.58, 0.85), P["stainless_dark"], bevel=0.006)
    base.make_box("DW_ToeKick", (0.0, -0.04, 0.045), (0.58, 0.50, 0.09), P["matte_black"], bevel=0.004)
    base.make_box("DW_Door", (0.0, -0.28, 0.47), (0.59, 0.035, 0.74), P["stainless"], bevel=0.008)
    # Top contoured pocket bar handle
    base.make_cylinder("DW_Handle", (0.0, -0.325, 0.74), 0.012, 0.46, P["chrome"], verts=14, rot=(0, math.pi * 0.5, 0))
    for sx in (-0.19, 0.19):
        base.make_cylinder(f"DW_HMount_{sx:.2f}", (sx, -0.305, 0.74), 0.008, 0.042, P["chrome"], verts=10, rot=(math.pi * 0.5, 0, 0))
    base.make_box("DW_LED", (0.22, -0.299, 0.81), (0.035, 0.006, 0.010), P["led_cool"], bevel=0.002)
    base.save_and_export("dishwasher")


def build_vanity_mirror(P):
    # 1.00W x 0.04D x 0.84H rounded-corner matte-black framed mirror + warm halo + soft satin face
    mesh = bpy.data.meshes.new("MirrorFace")
    bm = bmesh.new()
    pts = base.rounded_rect_ring(0.475, 0.395, 0.055, segs_corner=7)
    v_b = [bm.verts.new((x, 0.012, z)) for x, z in pts]
    v_f = [bm.verts.new((x, -0.018, z)) for x, z in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_b[i], v_b[j], v_f[j], v_f[i]))
    vc = bm.verts.new((0, -0.018, 0))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_f[i], v_f[j], vc))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    m_obj = bpy.data.objects.new("MirrorFace", mesh)
    base.link_obj(m_obj)
    base.finalize_mesh(m_obj, P["mirror_satin"], smooth=True)

    # Frame ring
    f_mesh = bpy.data.meshes.new("MirrorFrame")
    fbm = bmesh.new()
    out_p = base.rounded_rect_ring(0.495, 0.415, 0.068, segs_corner=7)
    in_p = base.rounded_rect_ring(0.472, 0.392, 0.052, segs_corner=7)
    ob = [fbm.verts.new((x, 0.015, z)) for x, z in out_p]
    of = [fbm.verts.new((x, -0.025, z)) for x, z in out_p]
    ib = [fbm.verts.new((x, 0.015, z)) for x, z in in_p]
    iff = [fbm.verts.new((x, -0.025, z)) for x, z in in_p]
    for i in range(len(out_p)):
        j = (i + 1) % len(out_p)
        fbm.faces.new((ob[i], ob[j], of[j], of[i]))
        fbm.faces.new((of[i], of[j], iff[j], iff[i]))
        fbm.faces.new((iff[i], iff[j], ib[j], ib[i]))
    bmesh.ops.recalc_face_normals(fbm, faces=fbm.faces)
    fbm.to_mesh(f_mesh)
    fbm.free()
    f_obj = bpy.data.objects.new("MirrorFrame", f_mesh)
    base.link_obj(f_obj)
    base.finalize_mesh(f_obj, P["matte_black"], smooth=True)

    # Backlit warm LED halo plate subtly behind frame
    base.make_box("MirrorHalo", (0.0, 0.018, 0.0), (0.94, 0.008, 0.78), P["mirror_halo"], bevel=0.04)
    base.save_and_export("vanity_mirror")


def build_ev_charger(P):
    # Modern wallbox EV charger (back at Blender +Y = Godot -Z, front faces -Y = Godot +Z)
    base.make_box("WallboxBody", (0.0, 0.0, 0.0), (0.28, 0.12, 0.44), P["appliance_white"], bevel=0.028, bevel_segs=3)
    base.make_box("WallboxFace", (0.0, -0.062, 0.01), (0.23, 0.012, 0.36), P["appliance_glass"], bevel=0.016)
    base.make_box("StatusLED", (0.0, -0.070, 0.11), (0.14, 0.008, 0.014), P["led_cool"], bevel=0.004)
    # Holstered connector plug + looped charging cable on side
    base.make_box("Holster", (0.16, 0.0, -0.02), (0.06, 0.08, 0.09), P["matte_black"], bevel=0.012)
    base.make_curve_tube(
        "ChargeCable",
        [
            (0.0, 0.0, -0.22),
            (0.05, -0.04, -0.44),
            (0.16, -0.05, -0.46),
            (0.19, -0.02, -0.24),
            (0.16, 0.0, -0.04),
        ],
        0.012, P["matte_black"], res=16, bevel_res=8,
    )
    base.save_and_export("ev_charger")


def build_garage_rack(P):
    # 2.00W x 0.45D x 1.80H open charcoal steel garage shelving + storage totes
    for px in (-0.97, 0.0, 0.97):
        for py in (-0.20, 0.20):
            base.make_box(f"Post_{px:.2f}_{py:.2f}", (px, py, 0.90), (0.036, 0.036, 1.80), P["charcoal"], bevel=0.004)
    for sz in (0.16, 0.66, 1.16, 1.66):
        base.make_box(f"Shelf_{sz:.2f}", (0.0, 0.0, sz), (1.98, 0.44, 0.028), P["charcoal"], bevel=0.004)
    # Storage totes neatly seated on shelves
    for tx, tz in [(-0.56, 0.31), (0.48, 0.31), (-0.42, 0.81), (0.44, 0.81), (0.50, 1.31)]:
        base.make_box(f"Tote_{tx:.2f}_{tz:.2f}", (tx, 0.0, tz), (0.54, 0.36, 0.28), P["tote_gray"], bevel=0.016)
        base.make_box(f"ToteLid_{tx:.2f}_{tz:.2f}", (tx, 0.0, tz + 0.148), (0.57, 0.39, 0.030), P["tote_lid"], bevel=0.008)
    base.save_and_export("garage_rack")


def build_dining_chandelier(P):
    # Origin at ceiling canopy (Z=0), hangs down to Z=-0.64
    base.make_box("Canopy", (0.0, 0.0, -0.015), (0.58, 0.08, 0.03), P["matte_black"], bevel=0.006)
    for rx in (-0.44, 0.44):
        base.make_cylinder(f"Rod_{rx:.2f}", (rx, 0.0, -0.30), 0.007, 0.58, P["matte_black"], verts=12)
        base.make_cylinder(f"BrassCollar_{rx:.2f}", (rx, 0.0, -0.57), 0.018, 0.036, P["brass"], verts=16)
    base.make_box("BarMain", (0.0, 0.0, -0.60), (1.32, 0.068, 0.044), P["matte_black"], bevel=0.010)
    base.make_box("Diffuser", (0.0, 0.0, -0.626), (1.24, 0.046, 0.018), P["warm_glass"], bevel=0.006)
    base.save_and_export("dining_chandelier")


def main():
    builders = [
        lambda: build_modern_ev(get_extra_palette()),
        lambda: build_potted_plant(get_extra_palette()),
        lambda: build_outdoor_tree(get_extra_palette()),
        lambda: build_dining_table("dining_table", 2.10, 1.00, 0.76, get_extra_palette()["oak"], get_extra_palette()),
        lambda: build_dining_table("patio_table", 1.80, 1.00, 0.75, get_extra_palette()["cedar"], get_extra_palette()),
        lambda: build_coffee_table(get_extra_palette()),
        lambda: build_nightstand(get_extra_palette()),
        lambda: build_dresser(get_extra_palette()),
        lambda: build_media_console(get_extra_palette()),
        lambda: build_bookcase(get_extra_palette()),
        lambda: build_desk_monitor_set(get_extra_palette()),
        lambda: build_dishwasher(get_extra_palette()),
        lambda: build_vanity_mirror(get_extra_palette()),
        lambda: build_ev_charger(get_extra_palette()),
        lambda: build_garage_rack(get_extra_palette()),
        lambda: build_dining_chandelier(get_extra_palette()),
    ]
    for fn in builders:
        base.reset_scene()
        fn()
    print(f"=== Blender rework complete: {len(builders)} assets ===")


if __name__ == "__main__":
    main()
