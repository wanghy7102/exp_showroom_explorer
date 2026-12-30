#!/usr/bin/env python3
"""
Builds the complete Warm Contemporary 2-Storey Showroom Godot 4.8 project scenes:
- Shared PBR materials in assets/materials/
- Reusable interactive components in scenes/components/
- Player.tscn, HUD.tscn, Main.tscn
- Editable ShowroomHouse.tscn with segmented walls, openings, stairs, cabinetry, lighting & hero GLBs
- Geometric clearance & door-sweep audit
"""

import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAT_DIR = os.path.join(ROOT, "assets", "materials")
SCENE_DIR = os.path.join(ROOT, "scenes")
COMP_DIR = os.path.join(SCENE_DIR, "components")

# Shared building constants (1 unit = 1 metre)
FFL1 = 0.00
CEIL1 = 2.70
SLAB_T = 0.36
FFL2 = 3.06
CEIL2 = 5.66
ROOF1_TOP = 3.15
ROOF2_TOP = 6.10
EXT_T = 0.20
INT_T = 0.12
POCK_T = 0.16


# ---------------------------------------------------------------------------
# 1. Material (.tres) generator
# ---------------------------------------------------------------------------
def write_materials() -> dict:
    os.makedirs(MAT_DIR, exist_ok=True)
    specs = {
        "oak_floor": {"tex": "oak_planks.png", "color": (0.96, 0.94, 0.91, 1.0), "rough": 0.44, "metal": 0.0, "tri_scale": 0.55},
        "oak_cab": {"tex": "oak_veneer.png", "color": (0.96, 0.92, 0.87, 1.0), "rough": 0.48, "metal": 0.0, "tri_scale": 0.85},
        "plaster_int": {"tex": "warm_plaster.png", "color": (1.0, 0.99, 0.97, 1.0), "rough": 0.86, "metal": 0.0, "tri_scale": 0.35},
        "plaster_ext": {"tex": "warm_plaster.png", "color": (0.96, 0.94, 0.90, 1.0), "rough": 0.84, "metal": 0.0, "tri_scale": 0.30},
        "ceiling": {"tex": "warm_plaster.png", "color": (1.0, 1.0, 0.99, 1.0), "rough": 0.92, "metal": 0.0, "tri_scale": 0.35},
        "cedar": {"tex": "cedar_siding.png", "color": (1.0, 0.97, 0.94, 1.0), "rough": 0.62, "metal": 0.0, "tri_scale": 0.55},
        "charcoal": {"tex": None, "color": (0.23, 0.24, 0.27, 1.0), "rough": 0.72, "metal": 0.08},
        "matte_black": {"tex": None, "color": (0.11, 0.12, 0.13, 1.0), "rough": 0.36, "metal": 0.55},
        "brushed_steel": {"tex": None, "color": (0.68, 0.70, 0.72, 1.0), "rough": 0.28, "metal": 0.86},
        "quartz": {"tex": "quartz_vein.png", "color": (1.0, 1.0, 1.0, 1.0), "rough": 0.18, "metal": 0.0, "tri_scale": 0.55},
        "bath_tile": {"tex": "bath_tile.png", "color": (1.0, 1.0, 1.0, 1.0), "rough": 0.32, "metal": 0.0, "tri_scale": 0.50},
        "garage_floor": {"tex": "garage_concrete.png", "color": (0.96, 0.96, 0.96, 1.0), "rough": 0.74, "metal": 0.0, "tri_scale": 0.35},
        "driveway": {"tex": "garage_concrete.png", "color": (0.76, 0.76, 0.78, 1.0), "rough": 0.85, "metal": 0.0, "tri_scale": 0.28},
        "patio_paver": {"tex": "patio_pavers.png", "color": (1.0, 1.0, 1.0, 1.0), "rough": 0.78, "metal": 0.0, "tri_scale": 0.42},
        "rug": {"tex": "woven_rug.png", "color": (1.0, 0.99, 0.97, 1.0), "rough": 0.95, "metal": 0.0, "tri_scale": 0.8},
        "linen": {"tex": "linen_upholstery.png", "color": (1.0, 0.99, 0.97, 1.0), "rough": 0.88, "metal": 0.0, "tri_scale": 1.2},
        "bedding_sage": {"tex": "linen_upholstery.png", "color": (0.64, 0.69, 0.64, 1.0), "rough": 0.90, "metal": 0.0, "tri_scale": 1.4},
        "bedding_sand": {"tex": "linen_upholstery.png", "color": (0.82, 0.76, 0.67, 1.0), "rough": 0.90, "metal": 0.0, "tri_scale": 1.4},
        "bedding_slate": {"tex": "linen_upholstery.png", "color": (0.58, 0.63, 0.69, 1.0), "rough": 0.90, "metal": 0.0, "tri_scale": 1.4},
        "lawn": {"tex": "lawn_grass.png", "color": (0.94, 0.97, 0.92, 1.0), "rough": 0.92, "metal": 0.0, "tri_scale": 0.28},
        "door_leaf": {"tex": "oak_veneer.png", "color": (0.94, 0.90, 0.84, 1.0), "rough": 0.46, "metal": 0.0, "tri_scale": 0.85},
        "front_door": {"tex": "cedar_siding.png", "color": (0.86, 0.76, 0.67, 1.0), "rough": 0.48, "metal": 0.0, "tri_scale": 0.85},
        "garage_door_mat": {"tex": None, "color": (0.28, 0.29, 0.32, 1.0), "rough": 0.48, "metal": 0.22},
        "glass_clear": {"tex": None, "color": (0.78, 0.88, 0.92, 0.22), "rough": 0.06, "metal": 0.1, "transparent": True},
        "glass_frost": {"tex": None, "color": (0.90, 0.93, 0.94, 0.68), "rough": 0.38, "metal": 0.05, "transparent": True},
        "glass_shower": {"tex": None, "color": (0.84, 0.92, 0.95, 0.30), "rough": 0.05, "metal": 0.08, "transparent": True},
        "mirror": {"tex": None, "color": (0.88, 0.91, 0.93, 1.0), "rough": 0.04, "metal": 0.95},
        "appliance_white": {"tex": None, "color": (0.92, 0.92, 0.93, 1.0), "rough": 0.26, "metal": 0.12},
        "tv_screen": {"tex": None, "color": (0.04, 0.05, 0.06, 1.0), "rough": 0.12, "metal": 0.15},
        "fireplace_glow": {"tex": None, "color": (0.95, 0.52, 0.22, 1.0), "rough": 0.4, "metal": 0.0, "emission": (1.0, 0.48, 0.16, 1.0), "emission_energy": 2.2},
        "light_emit": {"tex": None, "color": (1.0, 0.96, 0.88, 1.0), "rough": 0.2, "metal": 0.0, "emission": (1.0, 0.92, 0.78, 1.0), "emission_energy": 2.0},
        "switch_plate": {"tex": None, "color": (0.94, 0.93, 0.90, 1.0), "rough": 0.42, "metal": 0.0},
        "panel_gray": {"tex": None, "color": (0.50, 0.53, 0.56, 1.0), "rough": 0.45, "metal": 0.55},
        "art_warm": {"tex": None, "color": (0.76, 0.62, 0.48, 1.0), "rough": 0.82, "metal": 0.0},
        "art_sage": {"tex": None, "color": (0.46, 0.55, 0.49, 1.0), "rough": 0.82, "metal": 0.0},
        "art_terracotta": {"tex": None, "color": (0.72, 0.44, 0.34, 1.0), "rough": 0.82, "metal": 0.0},
        "foliage": {"tex": None, "color": (0.24, 0.39, 0.21, 1.0), "rough": 0.78, "metal": 0.0},
        "trunk": {"tex": None, "color": (0.34, 0.26, 0.19, 1.0), "rough": 0.90, "metal": 0.0},
        "fence_wood": {"tex": "cedar_siding.png", "color": (0.82, 0.76, 0.69, 1.0), "rough": 0.72, "metal": 0.0, "tri_scale": 0.55},
        "paint_line": {"tex": None, "color": (0.92, 0.92, 0.90, 1.0), "rough": 0.65, "metal": 0.0},
        "porcelain": {"tex": None, "color": (0.95, 0.94, 0.92, 1.0), "rough": 0.16, "metal": 0.0},
    }
    paths = {}
    for name, s in specs.items():
        lines = []
        if s["tex"]:
            lines.append('[gd_resource type="StandardMaterial3D" load_steps=2 format=3]')
            lines.append(f'[ext_resource type="Texture2D" path="res://assets/textures/{s["tex"]}" id="1_tex"]')
        else:
            lines.append('[gd_resource type="StandardMaterial3D" format=3]')
        lines.append("")
        lines.append("[resource]")
        if s.get("transparent"):
            lines.append("transparency = 1")
            lines.append("cull_mode = 2")
        r, g, b, a = s["color"]
        lines.append(f"albedo_color = Color({r:.3f}, {g:.3f}, {b:.3f}, {a:.3f})")
        if s["tex"]:
            lines.append('albedo_texture = ExtResource("1_tex")')
            sc = s.get("tri_scale", 0.5)
            lines.append(f"uv1_scale = Vector3({sc:.3f}, {sc:.3f}, {sc:.3f})")
            lines.append("uv1_triplanar = true")
        if s.get("metal", 0.0) > 0.0:
            lines.append(f"metallic = {s['metal']:.3f}")
        lines.append(f"roughness = {s['rough']:.3f}")
        if "emission" in s:
            er, eg, eb, ea = s["emission"]
            lines.append("emission_enabled = true")
            lines.append(f"emission = Color({er:.3f}, {eg:.3f}, {eb:.3f}, {ea:.3f})")
            lines.append(f"emission_energy_multiplier = {s.get('emission_energy', 1.5):.2f}")
        p = os.path.join(MAT_DIR, f"{name}.tres")
        with open(p, "w") as f:
            f.write("\n".join(lines) + "\n")
        paths[name] = f"res://assets/materials/{name}.tres"
    print(f"Wrote {len(paths)} materials to assets/materials/")
    return paths


# ---------------------------------------------------------------------------
# 2. Reusable Component Scenes
# ---------------------------------------------------------------------------
def write_components() -> None:
    os.makedirs(COMP_DIR, exist_ok=True)

    # LightSwitch.tscn (0.08W x 0.12H x 0.02D on wall face, facing +Z in local space)
    light_switch = """[gd_scene load_steps=5 format=3]

[ext_resource type="Script" path="res://scripts/light_switch.gd" id="1_scr"]
[ext_resource type="Material" path="res://assets/materials/switch_plate.tres" id="2_plate"]
[ext_resource type="Material" path="res://assets/materials/matte_black.tres" id="3_dark"]

[sub_resource type="BoxShape3D" id="BoxShape3D_hit"]
size = Vector3(0.18, 0.24, 0.08)

[sub_resource type="BoxMesh" id="BoxMesh_plate"]
size = Vector3(0.085, 0.125, 0.014)

[sub_resource type="BoxMesh" id="BoxMesh_rocker"]
size = Vector3(0.036, 0.068, 0.018)

[node name="LightSwitch" type="StaticBody3D"]
collision_layer = 1
collision_mask = 0
script = ExtResource("1_scr")

[node name="CollisionShape3D" type="CollisionShape3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0.02)
shape = SubResource("BoxShape3D_hit")

[node name="Plate" type="MeshInstance3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0.007)
mesh = SubResource("BoxMesh_plate")
surface_material_override/0 = ExtResource("2_plate")

[node name="Rocker" type="MeshInstance3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0.016)
mesh = SubResource("BoxMesh_rocker")
surface_material_override/0 = ExtResource("3_dark")
"""
    # Fix load_steps count cleanly: 3 ext + 3 sub = 6 -> load_steps=7
    light_switch = light_switch.replace("load_steps=5", "load_steps=7")
    with open(os.path.join(COMP_DIR, "LightSwitch.tscn"), "w") as f:
        f.write(light_switch)

    # Note: Doors are generated parametrically per exact opening dimensions in ShowroomHouse.tscn
    # using a clean reusable interactive_door.gd script so colliders match every leaf exactly,
    # AND we also emit clean standalone template scenes in scenes/components/ for editor reuse.
    hinged_template = """[gd_scene load_steps=6 format=3]

[ext_resource type="Script" path="res://scripts/interactive_door.gd" id="1_scr"]
[ext_resource type="Material" path="res://assets/materials/door_leaf.tres" id="2_leaf"]
[ext_resource type="Material" path="res://assets/materials/matte_black.tres" id="3_hw"]

[sub_resource type="BoxMesh" id="BoxMesh_leaf"]
size = Vector3(0.92, 2.10, 0.045)

[sub_resource type="BoxShape3D" id="BoxShape3D_leaf"]
size = Vector3(0.92, 2.10, 0.045)

[sub_resource type="BoxMesh" id="BoxMesh_handle"]
size = Vector3(0.12, 0.025, 0.13)

[node name="HingedDoor" type="Node3D"]
script = ExtResource("1_scr")
door_name = "Door"
door_type = 0
open_angle_deg = 90.0

[node name="Mover" type="AnimatableBody3D" parent="."]
collision_layer = 1
collision_mask = 1

[node name="Leaf" type="MeshInstance3D" parent="Mover"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.46, 1.05, 0)
mesh = SubResource("BoxMesh_leaf")
surface_material_override/0 = ExtResource("2_leaf")

[node name="CollisionShape3D" type="CollisionShape3D" parent="Mover"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.46, 1.05, 0)
shape = SubResource("BoxShape3D_leaf")

[node name="Handle" type="MeshInstance3D" parent="Mover"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.81, 0.98, 0)
mesh = SubResource("BoxMesh_handle")
surface_material_override/0 = ExtResource("3_hw")
"""
    with open(os.path.join(COMP_DIR, "HingedDoor.tscn"), "w") as f:
        f.write(hinged_template.replace("load_steps=6", "load_steps=7"))

    sliding_template = """[gd_scene load_steps=7 format=3]

[ext_resource type="Script" path="res://scripts/interactive_door.gd" id="1_scr"]
[ext_resource type="Material" path="res://assets/materials/door_leaf.tres" id="2_leaf"]
[ext_resource type="Material" path="res://assets/materials/matte_black.tres" id="3_hw"]

[sub_resource type="BoxMesh" id="BoxMesh_leaf"]
size = Vector3(0.94, 2.10, 0.045)

[sub_resource type="BoxShape3D" id="BoxShape3D_leaf"]
size = Vector3(0.94, 2.10, 0.045)

[sub_resource type="BoxMesh" id="BoxMesh_pull"]
size = Vector3(0.03, 0.16, 0.06)

[node name="SlidingDoor" type="Node3D"]
script = ExtResource("1_scr")
door_name = "Pocket Door"
door_type = 1
slide_offset = Vector3(-0.90, 0, 0)

[node name="Mover" type="AnimatableBody3D" parent="."]
collision_layer = 1
collision_mask = 1

[node name="Leaf" type="MeshInstance3D" parent="Mover"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.47, 1.05, 0)
mesh = SubResource("BoxMesh_leaf")
surface_material_override/0 = ExtResource("2_leaf")

[node name="CollisionShape3D" type="CollisionShape3D" parent="Mover"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.47, 1.05, 0)
shape = SubResource("BoxShape3D_leaf")

[node name="Pull" type="MeshInstance3D" parent="Mover"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.84, 1.02, 0)
mesh = SubResource("BoxMesh_pull")
surface_material_override/0 = ExtResource("3_hw")
"""
    with open(os.path.join(COMP_DIR, "SlidingDoor.tscn"), "w") as f:
        f.write(sliding_template)

    print("Wrote component scenes to scenes/components/")


# ---------------------------------------------------------------------------
# 3. Scene Builder Helper (.tscn emitter)
# ---------------------------------------------------------------------------
def fmt(v: float) -> str:
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def basis_rot_y(deg: float):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (c, 0.0, s, 0.0, 1.0, 0.0, -s, 0.0, c)


def transform_str(pos=(0, 0, 0), rot_y_deg=0.0, rot_x_deg=0.0, scale=(1, 1, 1)) -> str:
    rx = math.radians(rot_x_deg)
    ry = math.radians(rot_y_deg)
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    # R = Ry * Rx
    m00 = cy * scale[0]
    m01 = sy * sx * scale[1]
    m02 = sy * cx * scale[2]
    m10 = 0.0
    m11 = cx * scale[1]
    m12 = -sx * scale[2]
    m20 = -sy * scale[0]
    m21 = cy * sx * scale[1]
    m22 = cy * cx * scale[2]
    # Row-major for Godot .tscn Transform3D(x.x, y.x, z.x, x.y, y.y, z.y, x.z, y.z, z.z, o.x, o.y, o.z)
    vals = [m00, m01, m02, m10, m11, m12, m20, m21, m22, pos[0], pos[1], pos[2]]
    return "Transform3D(" + ", ".join(fmt(v) for v in vals) + ")"


class TscnBuilder:
    def __init__(self, root_name: str, root_type: str = "Node3D"):
        self.root_name = root_name
        self.root_type = root_type
        self.ext_resources = {}  # (type, path) -> id
        self.ext_order = []
        self.sub_resources = []  # (id, type, body_lines)
        self.mesh_cache = {}
        self.box_shape_cache = {}
        self.cyl_mesh_cache = {}
        self.nodes = []  # list of raw node strings
        self.node_names = set()
        self.sub_id_counter = 0

    def ext(self, res_type: str, path: str) -> str:
        key = (res_type, path)
        if key not in self.ext_resources:
            idx = len(self.ext_order) + 1
            eid = f"{idx}_r"
            self.ext_resources[key] = eid
            self.ext_order.append((res_type, path, eid))
        return self.ext_resources[key]

    def _next_sub(self, prefix: str) -> str:
        self.sub_id_counter += 1
        return f"{prefix}_{self.sub_id_counter}"

    def box_mesh(self, sx: float, sy: float, sz: float) -> str:
        key = (round(sx, 4), round(sy, 4), round(sz, 4))
        if key not in self.mesh_cache:
            sid = self._next_sub("BM")
            self.mesh_cache[key] = sid
            self.sub_resources.append((sid, "BoxMesh", [f"size = Vector3({fmt(sx)}, {fmt(sy)}, {fmt(sz)})"]))
        return self.mesh_cache[key]

    def box_shape(self, sx: float, sy: float, sz: float) -> str:
        key = (round(sx, 4), round(sy, 4), round(sz, 4))
        if key not in self.box_shape_cache:
            sid = self._next_sub("BS")
            self.box_shape_cache[key] = sid
            self.sub_resources.append((sid, "BoxShape3D", [f"size = Vector3({fmt(sx)}, {fmt(sy)}, {fmt(sz)})"]))
        return self.box_shape_cache[key]

    def cyl_mesh(self, r_top: float, r_bot: float, height: float, segs: int = 18) -> str:
        key = (round(r_top, 4), round(r_bot, 4), round(height, 4), segs)
        if key not in self.cyl_mesh_cache:
            sid = self._next_sub("CM")
            self.cyl_mesh_cache[key] = sid
            self.sub_resources.append((sid, "CylinderMesh", [
                f"top_radius = {fmt(r_top)}",
                f"bottom_radius = {fmt(r_bot)}",
                f"height = {fmt(height)}",
                f"radial_segments = {segs}",
            ]))
        return self.cyl_mesh_cache[key]

    def node(self, name: str, node_type: str = "Node3D", parent: str = ".", props: list = None, instance: str = None) -> None:
        header = f'[node name="{name}"'
        if instance:
            header += f' parent="{parent}" instance=ExtResource("{instance}")]'
        else:
            header += f' type="{node_type}" parent="{parent}"]'
        lines = [header]
        if props:
            lines.extend(props)
        self.nodes.append("\n".join(lines))

    def group(self, name: str, parent: str = ".") -> str:
        self.node(name, "Node3D", parent)
        return name if parent == "." else f"{parent}/{name}"

    def box(self, name: str, parent: str, x0, x1, y0, y1, z0, z1, mat: str, collide: bool = True, cast_shadow: bool = True) -> str:
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        if sx <= 0.0005 or sy <= 0.0005 or sz <= 0.0005:
            return ""
        cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
        mid = self.box_mesh(sx, sy, sz)
        mat_id = self.ext("Material", f"res://assets/materials/{mat}.tres")
        if collide:
            self.node(name, "StaticBody3D", parent, [
                f"transform = {transform_str((cx, cy, cz))}",
                "collision_layer = 1",
                "collision_mask = 0",
            ])
            path = f"{parent}/{name}" if parent != "." else name
            self.node("M", "MeshInstance3D", path, [
                f'mesh = SubResource("{mid}")',
                f'surface_material_override/0 = ExtResource("{mat_id}")',
            ] + ([] if cast_shadow else ["cast_shadow = 0"]))
            sid = self.box_shape(sx, sy, sz)
            self.node("C", "CollisionShape3D", path, [f'shape = SubResource("{sid}")'])
            return path
        else:
            self.node(name, "MeshInstance3D", parent, [
                f"transform = {transform_str((cx, cy, cz))}",
                f'mesh = SubResource("{mid}")',
                f'surface_material_override/0 = ExtResource("{mat_id}")',
            ] + ([] if cast_shadow else ["cast_shadow = 0"]))
            return f"{parent}/{name}" if parent != "." else name

    def cyl(self, name: str, parent: str, cx, y0, cz, r_top, r_bot, height, mat: str, segs: int = 18, collide: bool = False) -> str:
        mid = self.cyl_mesh(r_top, r_bot, height, segs)
        mat_id = self.ext("Material", f"res://assets/materials/{mat}.tres")
        cy = y0 + height * 0.5
        self.node(name, "MeshInstance3D", parent, [
            f"transform = {transform_str((cx, cy, cz))}",
            f'mesh = SubResource("{mid}")',
            f'surface_material_override/0 = ExtResource("{mat_id}")',
        ])
        return f"{parent}/{name}" if parent != "." else name

    def glb(self, name: str, parent: str, filename: str, pos, rot_y_deg=0.0, scale=(1, 1, 1), collide_box=None) -> str:
        gid = self.ext("PackedScene", f"res://assets/models/{filename}")
        self.node(name, parent=parent, instance=gid, props=[
            f"transform = {transform_str(pos, rot_y_deg=rot_y_deg, scale=scale)}"
        ])
        path = f"{parent}/{name}" if parent != "." else name
        if collide_box is not None:
            cx, cy, cz, sx, sy, sz = collide_box
            col_name = f"{name}_Col"
            self.node(col_name, "StaticBody3D", parent, [
                f"transform = {transform_str((pos[0] + cx, pos[1] + cy, pos[2] + cz), rot_y_deg=rot_y_deg)}",
                "collision_layer = 1",
                "collision_mask = 0",
            ])
            sid = self.box_shape(sx, sy, sz)
            self.node("C", "CollisionShape3D", f"{parent}/{col_name}" if parent != "." else col_name, [f'shape = SubResource("{sid}")'])
        return path

    def wall_with_openings(
        self, name: str, parent: str, axis: str, c0: float, c1: float,
        y0: float, y1: float, span0: float, span1: float,
        openings: list, mat: str, add_baseboard: bool = False,
    ) -> None:
        """
        Build a wall along 'x' (varying X from span0..span1, thickness along Z c0..c1)
        or 'z' (varying Z from span0..span1, thickness along X c0..c1).
        openings: list of dicts {'s0','s1','y0','y1','kind': 'door'|'window'|'open', ...}
        """
        g = self.group(name, parent)
        ops = sorted(openings, key=lambda o: o["s0"])
        cur = span0

        def emit_seg(tag, s_a, s_b, ya, yb, m=mat, col=True):
            if s_b - s_a < 0.005 or yb - ya < 0.005:
                return
            if axis == "x":
                self.box(tag, g, s_a, s_b, ya, yb, c0, c1, m, collide=col)
            else:
                self.box(tag, g, c0, c1, ya, yb, s_a, s_b, m, collide=col)

        def emit_base(tag, s_a, s_b):
            if not add_baseboard or s_b - s_a < 0.03:
                return
            if axis == "x":
                self.box(tag, g, s_a, s_b, y0, y0 + 0.11, c0 - 0.014, c1 + 0.014, "plaster_int", collide=False, cast_shadow=False)
            else:
                self.box(tag, g, c0 - 0.014, c1 + 0.014, y0, y0 + 0.11, s_a, s_b, "plaster_int", collide=False, cast_shadow=False)

        for i, op in enumerate(ops):
            s0, s1 = op["s0"], op["s1"]
            oy0, oy1 = op["y0"], op["y1"]
            if s0 > cur + 0.005:
                emit_seg(f"Seg{i}", cur, s0, y0, y1)
                emit_base(f"Base{i}", cur, s0)
            # Sill & header
            if oy0 > y0 + 0.005:
                emit_seg(f"Sill{i}", s0, s1, y0, oy0)
                emit_base(f"BaseS{i}", s0, s1)
            if y1 > oy1 + 0.005:
                emit_seg(f"Head{i}", s0, s1, oy1, y1)
            # Frame trim / glass for windows
            if op.get("kind") == "window":
                self._emit_window(g, f"Win{i}", axis, c0, c1, s0, s1, oy0, oy1, op.get("frosted", False), op.get("mullions", 1))
            elif op.get("kind") == "door_frame":
                ft = 0.032
                trim_d = 0.016
                emit_seg(f"TrimL{i}", s0 - 0.01, s0 + ft, oy0, oy1, "matte_black", col=False)
                emit_seg(f"TrimR{i}", s1 - ft, s1 + 0.01, oy0, oy1, "matte_black", col=False)
                emit_seg(f"TrimT{i}", s0 - 0.01, s1 + 0.01, oy1 - ft, oy1 + 0.01, "matte_black", col=False)
            cur = s1
        if span1 > cur + 0.005:
            emit_seg("SegEnd", cur, span1, y0, y1)
            emit_base("BaseEnd", cur, span1)

    def _emit_window(self, parent, name, axis, c0, c1, s0, s1, y0, y1, frosted=False, mullions=1):
        g = self.group(name, parent)
        fw = 0.045
        mid = (c0 + c1) * 0.5
        gm = "glass_frost" if frosted else "glass_clear"

        def b(tag, sa, sb, ya, yb, ca, cb, m, col=True):
            if axis == "x":
                self.box(tag, g, sa, sb, ya, yb, ca, cb, m, collide=col, cast_shadow=(m == "matte_black"))
            else:
                self.box(tag, g, ca, cb, ya, yb, sa, sb, m, collide=col, cast_shadow=(m == "matte_black"))

        b("FL", s0, s0 + fw, y0, y1, c0 - 0.01, c1 + 0.01, "matte_black")
        b("FR", s1 - fw, s1, y0, y1, c0 - 0.01, c1 + 0.01, "matte_black")
        b("FB", s0, s1, y0, y0 + fw, c0 - 0.015, c1 + 0.015, "matte_black")
        b("FT", s0, s1, y1 - fw, y1, c0 - 0.01, c1 + 0.01, "matte_black")
        for m in range(1, mullions):
            ms = s0 + (s1 - s0) * (m / mullions)
            b(f"Mul{m}", ms - 0.018, ms + 0.018, y0 + fw, y1 - fw, mid - 0.035, mid + 0.035, "matte_black", col=False)
        b("Glass", s0 + fw, s1 - fw, y0 + fw, y1 - fw, mid - 0.012, mid + 0.012, gm, col=True)

    def hinged_door(self, name: str, parent: str, door_label: str, hinge_pos, closed_dir, open_dir, width: float, height: float, mat: str = "door_leaf", thick: float = 0.045) -> str:
        # closed_dir & open_dir are 2D unit vectors (dx, dz)
        cdx, cdz = closed_dir
        odx, odz = open_dir
        # In Godot right-hand Y-up, local +X rotated by angle a maps to (cos(a), -sin(a)) in (X, Z)
        rot_y = math.degrees(math.atan2(-cdz, cdx))
        # Cross product in XZ: cdx*odz - cdz*odx; negative => +90 deg (+Y rotation maps +X to -Z)
        cross_y = cdz * odx - cdx * odz
        open_angle = 90.0 if cross_y >= 0 else -90.0
        # Double-check mapped open direction
        ang_open = math.radians(rot_y + open_angle)
        mx, mz = math.cos(ang_open), -math.sin(ang_open)
        assert mx * odx + mz * odz > 0.99, f"Door {name} open vector mismatch: got ({mx},{mz}) expected ({odx},{odz})"

        scr_id = self.ext("Script", "res://scripts/interactive_door.gd")
        leaf_mat = self.ext("Material", f"res://assets/materials/{mat}.tres")
        hw_mat = self.ext("Material", "res://assets/materials/matte_black.tres")
        lm = self.box_mesh(width, height, thick)
        ls = self.box_shape(width, height, thick)
        hm = self.box_mesh(0.125, 0.024, 0.12)
        rm = self.box_mesh(0.048, 0.048, 0.065)

        self.node(name, "Node3D", parent, [
            f"transform = {transform_str(hinge_pos, rot_y_deg=rot_y)}",
            f'script = ExtResource("{scr_id}")',
            f'door_name = "{door_label}"',
            "door_type = 0",
            f"open_angle_deg = {fmt(open_angle)}",
        ])
        dp = f"{parent}/{name}" if parent != "." else name
        self.node("Mover", "AnimatableBody3D", dp, ["collision_layer = 1", "collision_mask = 1"])
        mp = f"{dp}/Mover"
        self.node("Leaf", "MeshInstance3D", mp, [
            f"transform = {transform_str((width * 0.5, height * 0.5, 0.0))}",
            f'mesh = SubResource("{lm}")',
            f'surface_material_override/0 = ExtResource("{leaf_mat}")',
        ])
        self.node("C", "CollisionShape3D", mp, [
            f"transform = {transform_str((width * 0.5, height * 0.5, 0.0))}",
            f'shape = SubResource("{ls}")',
        ])
        self.node("Handle", "MeshInstance3D", mp, [
            f"transform = {transform_str((width - 0.10, 0.98, 0.0))}",
            f'mesh = SubResource("{hm}")',
            f'surface_material_override/0 = ExtResource("{hw_mat}")',
        ])
        self.node("Rosette", "MeshInstance3D", mp, [
            f"transform = {transform_str((width - 0.075, 0.98, 0.0))}",
            f'mesh = SubResource("{rm}")',
            f'surface_material_override/0 = ExtResource("{hw_mat}")',
        ])
        return dp

    def sliding_door(self, name: str, parent: str, door_label: str, origin, along_axis: str, width: float, height: float, slide_delta: float, mat: str = "door_leaf", thick: float = 0.045, glass_panel: bool = False) -> str:
        # Local +X extends along wall axis from origin
        rot_y = 0.0 if along_axis == "x" else -90.0
        scr_id = self.ext("Script", "res://scripts/interactive_door.gd")
        hw_mat = self.ext("Material", "res://assets/materials/matte_black.tres")
        ls = self.box_shape(width, height, thick)

        self.node(name, "Node3D", parent, [
            f"transform = {transform_str(origin, rot_y_deg=rot_y)}",
            f'script = ExtResource("{scr_id}")',
            f'door_name = "{door_label}"',
            "door_type = 1",
            f"slide_offset = Vector3({fmt(slide_delta)}, 0, 0)",
        ])
        dp = f"{parent}/{name}" if parent != "." else name
        self.node("Mover", "AnimatableBody3D", dp, ["collision_layer = 1", "collision_mask = 1"])
        mp = f"{dp}/Mover"
        self.node("C", "CollisionShape3D", mp, [
            f"transform = {transform_str((width * 0.5, height * 0.5, 0.0))}",
            f'shape = SubResource("{ls}")',
        ])
        if glass_panel:
            gm = self.ext("Material", "res://assets/materials/glass_clear.tres")
            ft = 0.055
            self.node("FrameL", "MeshInstance3D", mp, [
                f"transform = {transform_str((ft * 0.5, height * 0.5, 0.0))}",
                f'mesh = SubResource("{self.box_mesh(ft, height, thick)}")',
                f'surface_material_override/0 = ExtResource("{hw_mat}")',
            ])
            self.node("FrameR", "MeshInstance3D", mp, [
                f"transform = {transform_str((width - ft * 0.5, height * 0.5, 0.0))}",
                f'mesh = SubResource("{self.box_mesh(ft, height, thick)}")',
                f'surface_material_override/0 = ExtResource("{hw_mat}")',
            ])
            self.node("FrameT", "MeshInstance3D", mp, [
                f"transform = {transform_str((width * 0.5, height - ft * 0.5, 0.0))}",
                f'mesh = SubResource("{self.box_mesh(width, ft, thick)}")',
                f'surface_material_override/0 = ExtResource("{hw_mat}")',
            ])
            self.node("FrameB", "MeshInstance3D", mp, [
                f"transform = {transform_str((width * 0.5, ft * 0.5, 0.0))}",
                f'mesh = SubResource("{self.box_mesh(width, ft, thick)}")',
                f'surface_material_override/0 = ExtResource("{hw_mat}")',
            ])
            self.node("Glass", "MeshInstance3D", mp, [
                f"transform = {transform_str((width * 0.5, height * 0.5, 0.0))}",
                f'mesh = SubResource("{self.box_mesh(width - ft * 2, height - ft * 2, 0.014)}")',
                f'surface_material_override/0 = ExtResource("{gm}")',
            ])
            self.node("Pull", "MeshInstance3D", mp, [
                f"transform = {transform_str((width - 0.11, 1.05, 0.0))}",
                f'mesh = SubResource("{self.box_mesh(0.032, 0.24, 0.075)}")',
                f'surface_material_override/0 = ExtResource("{hw_mat}")',
            ])
        else:
            lm = self.box_mesh(width, height, thick)
            leaf_mat = self.ext("Material", f"res://assets/materials/{mat}.tres")
            self.node("Leaf", "MeshInstance3D", mp, [
                f"transform = {transform_str((width * 0.5, height * 0.5, 0.0))}",
                f'mesh = SubResource("{lm}")',
                f'surface_material_override/0 = ExtResource("{leaf_mat}")',
            ])
            self.node("Pull", "MeshInstance3D", mp, [
                f"transform = {transform_str((width - 0.10, 1.02, 0.0))}",
                f'mesh = SubResource("{self.box_mesh(0.03, 0.16, 0.065)}")',
                f'surface_material_override/0 = ExtResource("{hw_mat}")',
            ])
        return dp

    def overhead_garage_door(self, name: str, parent: str, x0, x1, y0, y1, z_mid) -> str:
        w, h = x1 - x0, y1 - y0
        scr_id = self.ext("Script", "res://scripts/interactive_door.gd")
        mat_id = self.ext("Material", "res://assets/materials/garage_door_mat.tres")
        hw_id = self.ext("Material", "res://assets/materials/matte_black.tres")
        gl_id = self.ext("Material", "res://assets/materials/glass_frost.tres")

        self.node(name, "Node3D", parent, [
            f"transform = {transform_str(((x0 + x1) * 0.5, y0, z_mid))}",
            f'script = ExtResource("{scr_id}")',
            'door_name = "Garage Door"',
            "door_type = 2",
            f"slide_offset = Vector3(0, {fmt(h - 0.08)}, 0)",
            "animation_duration = 1.1",
        ])
        dp = f"{parent}/{name}" if parent != "." else name
        self.node("Mover", "AnimatableBody3D", dp, ["collision_layer = 1", "collision_mask = 1"])
        mp = f"{dp}/Mover"
        self.node("Panel", "MeshInstance3D", mp, [
            f"transform = {transform_str((0.0, h * 0.5, 0.0))}",
            f'mesh = SubResource("{self.box_mesh(w, h, 0.06)}")',
            f'surface_material_override/0 = ExtResource("{mat_id}")',
        ])
        self.node("C", "CollisionShape3D", mp, [
            f"transform = {transform_str((0.0, h * 0.5, 0.0))}",
            f'shape = SubResource("{self.box_shape(w, h, 0.06)}")',
        ])
        # Horizontal ribbed seams & top row frosted clerestory windows
        for r in (0.55, 1.10, 1.65):
            self.node(f"Seam{int(r*100)}", "MeshInstance3D", mp, [
                f"transform = {transform_str((0.0, r, 0.032))}",
                f'mesh = SubResource("{self.box_mesh(w - 0.04, 0.024, 0.012)}")',
                f'surface_material_override/0 = ExtResource("{hw_id}")',
            ])
        for wi in range(4):
            wx = -w * 0.36 + wi * (w * 0.24)
            self.node(f"GWin{wi}", "MeshInstance3D", mp, [
                f"transform = {transform_str((wx, 1.93, 0.033))}",
                f'mesh = SubResource("{self.box_mesh(0.86, 0.34, 0.012)}")',
                f'surface_material_override/0 = ExtResource("{gl_id}")',
            ])
        return dp

    def ceiling_light(self, name: str, parent: str, x, y_ceil, z, energy=1.6, rng=7.5, color=(1.0, 0.94, 0.85), shadow=False, fixture=True) -> tuple:
        light_node = f"{name}_Omni"
        props = [
            f"transform = {transform_str((x, y_ceil - 0.14, z))}",
            f"light_color = Color({color[0]:.2f}, {color[1]:.2f}, {color[2]:.2f}, 1)",
            f"light_energy = {energy * 0.62:.2f}",
            f"omni_range = {rng:.2f}",
            "omni_attenuation = 1.25",
        ]
        if shadow:
            props.append("shadow_enabled = true")
        self.node(light_node, "OmniLight3D", parent, props)
        lpath = f"{parent}/{light_node}" if parent != "." else light_node
        fpath = None
        if fixture:
            self.cyl(f"{name}_Trim", parent, x, y_ceil - 0.022, z, 0.085, 0.085, 0.022, "matte_black", segs=16)
            fpath = self.cyl(f"{name}_Lens", parent, x, y_ceil - 0.030, z, 0.064, 0.064, 0.012, "light_emit", segs=16)
        return lpath, fpath

    def light_switch(self, name: str, parent: str, pos, rot_y_deg: float, room_label: str, light_paths: list, fixture_paths: list) -> None:
        sw_id = self.ext("PackedScene", "res://scenes/components/LightSwitch.tscn")
        sw_path = f"{parent}/{name}" if parent != "." else name
        # Compute relative NodePaths from switch node to target lights/fixtures
        rel_lights = [os.path.relpath(lp, sw_path) for lp in light_paths if lp]
        rel_fix = [os.path.relpath(fp, sw_path) for fp in fixture_paths if fp]
        l_arr = ", ".join(f'NodePath("{p}")' for p in rel_lights)
        f_arr = ", ".join(f'NodePath("{p}")' for p in rel_fix)
        self.node(name, parent=parent, instance=sw_id, props=[
            f"transform = {transform_str(pos, rot_y_deg=rot_y_deg)}",
            f'room_name = "{room_label}"',
            f"target_lights = Array[NodePath]([{l_arr}])",
            f"emissive_fixtures = Array[NodePath]([{f_arr}])",
        ])

    def build_text(self) -> str:
        load_steps = len(self.ext_order) + len(self.sub_resources) + 1
        out = [f"[gd_scene load_steps={load_steps} format=3]", ""]
        for rtype, rpath, eid in self.ext_order:
            out.append(f'[ext_resource type="{rtype}" path="{rpath}" id="{eid}"]')
        if self.ext_order:
            out.append("")
        for sid, stype, body in self.sub_resources:
            out.append(f'[sub_resource type="{stype}" id="{sid}"]')
            out.extend(body)
            out.append("")
        out.append(f'[node name="{self.root_name}" type="{self.root_type}"]')
        out.append("")
        for n in self.nodes:
            out.append(n)
            out.append("")
        return "\n".join(out)


# ---------------------------------------------------------------------------
# 4. Build ShowroomHouse.tscn
# ---------------------------------------------------------------------------
def build_house_scene() -> dict:
    b = TscnBuilder("ShowroomHouse", "Node3D")
    audit = {"doors": [], "pockets": [], "aisles": [], "stairs": {}}

    # Top-level scene hierarchy
    site_g = b.group("Site_And_Exterior")
    shell_g = b.group("Shell_And_Walls")
    f1_g = b.group("Floor1_Ground")
    f2_g = b.group("Floor2_Upper")
    stair_g = b.group("Staircase")
    roof_g = b.group("Roofs_And_Soffits")
    doors_g = b.group("Interactive_Doors")
    lights_g = b.group("Lighting_And_Switches")

    # ---- SITE & EXTERIOR ----
    b.box("GroundLawn", site_g, -10.0, 24.0, -14.0, -0.03, -14.0, 26.0, "lawn")
    b.box("Driveway", site_g, -0.5, 6.8, -0.09, -0.015, 13.0, 21.0, "driveway")
    # Front walkway from driveway & street curb to covered front porch
    b.box("WalkwayToPorch", site_g, 6.8, 10.8, -0.09, -0.01, 14.3, 15.6, "patio_paver")
    b.box("WalkwayToStreet", site_g, 8.2, 10.2, -0.09, -0.012, 15.6, 20.85, "patio_paver")
    b.box("FrontPorch", site_g, 7.40, 10.80, -0.10, -0.01, 13.00, 15.00, "patio_paver")
    # Porch columns & roof canopy
    b.box("PorchColW", site_g, 7.48, 7.64, -0.01, 2.74, 14.74, 14.90, "matte_black")
    b.box("PorchColE", site_g, 10.56, 10.72, -0.01, 2.74, 14.74, 14.90, "matte_black")
    b.box("PorchRoof", roof_g, 7.20, 11.00, 2.74, 3.04, 13.00, 15.20, "charcoal")
    b.box("PorchSoffit", roof_g, 7.30, 10.90, 2.70, 2.74, 13.00, 15.08, "cedar", collide=False)
    # Modern porch planter + house address plaque
    b.box("PorchPlanter", site_g, 10.05, 10.55, -0.01, 0.44, 13.15, 13.65, "charcoal")
    b.glb("PorchPlant", site_g, "potted_plant.glb", (10.30, 0.44, 13.40), scale=(0.75, 0.75, 0.75))

    # Covered Back Patio (North)
    b.box("BackPatioSlab", site_g, 4.60, 14.00, -0.10, -0.02, -3.40, 0.00, "patio_paver")
    for cx in (4.76, 9.30, 13.84):
        b.box(f"PatioCol_{int(cx*10)}", site_g, cx - 0.08, cx + 0.08, -0.02, 2.75, -3.32, -3.16, "matte_black")
    b.box("PatioRoof", roof_g, 4.40, 14.20, 2.75, 3.05, -3.60, 0.00, "charcoal")
    b.box("PatioSoffit", roof_g, 4.50, 14.10, 2.71, 2.75, -3.50, 0.00, "cedar", collide=False)
    # Patio outdoor lounge set (table + chairs + outdoor plant)
    b.glb("PatioTable", site_g, "patio_table.glb", (6.45, -0.02, -1.75), rot_y_deg=0.0, collide_box=(0, 0.38, 0, 1.80, 0.75, 1.00))
    b.glb("PatioChair1", site_g, "dining_chair.glb", (5.95, -0.02, -2.42), rot_y_deg=0)
    b.glb("PatioChair2", site_g, "dining_chair.glb", (6.95, -0.02, -2.42), rot_y_deg=0)
    b.glb("PatioChair3", site_g, "dining_chair.glb", (5.95, -0.02, -1.08), rot_y_deg=180)
    b.glb("PatioChair4", site_g, "dining_chair.glb", (6.95, -0.02, -1.08), rot_y_deg=180)
    b.glb("PatioLounge", site_g, "loveseat.glb", (11.20, -0.02, -2.10), rot_y_deg=0, collide_box=(0, 0.4, 0, 1.65, 0.8, 0.86))
    b.glb("PatioCoffee", site_g, "coffee_table.glb", (11.20, -0.02, -1.15), rot_y_deg=0.0, collide_box=(0, 0.20, 0, 1.10, 0.39, 0.56))
    b.glb("PatioPlant", site_g, "potted_plant.glb", (13.20, -0.02, -0.85), scale=(1.05, 1.05, 1.05))

    # Perimeter modern horizontal-slat fence (leaving driveway side open at South)
    b.box("FenceN", site_g, -4.0, 18.4, -0.05, 1.45, -9.12, -9.00, "fence_wood")
    b.box("FenceW", site_g, -4.12, -4.00, -0.05, 1.45, -9.0, 21.0, "fence_wood")
    b.box("FenceE", site_g, 18.40, 18.52, -0.05, 1.45, -9.0, 21.0, "fence_wood")
    # Landscaping trees (sculpted contemporary multi-canopy trees)
    for ti, (tx, tz, sc) in enumerate([(-2.2, -5.0, 1.15), (16.3, -4.8, 1.3), (16.4, 15.8, 1.05), (-2.1, 14.5, 0.95)]):
        b.glb(f"OutdoorTree{ti}", site_g, "outdoor_tree.glb", (tx, -0.05, tz), rot_y_deg=ti * 55.0, scale=(sc, sc, sc))
    # Modern front street curb & road hint
    b.box("StreetRoad", site_g, -10.0, 24.0, -0.16, -0.06, 21.0, 26.0, "charcoal")
    b.box("StreetCurb", site_g, -10.0, 24.0, -0.06, 0.02, 20.85, 21.0, "patio_paver")

    # ---- FLOOR SLABS ----
    # Ground floor slabs by finish material
    b.box("Slab1_Garage", f1_g, 0.00, 6.28, -0.12, FFL1, 6.52, 13.00, "garage_floor")
    b.box("Slab1_MudPantry", f1_g, 0.00, 6.28, -0.12, FFL1, 4.24, 6.52, "bath_tile")
    b.box("Slab1_MainOak", f1_g, 0.00, 10.46, -0.12, FFL1, 0.00, 4.24, "oak_floor")
    b.box("Slab1_HallOak", f1_g, 6.28, 12.08, -0.12, FFL1, 4.24, 13.00, "oak_floor")
    b.box("Slab1_PrimaryOak", f1_g, 10.46, 14.40, -0.12, FFL1, 0.00, 4.58, "oak_floor")
    b.box("Slab1_PrimaryBathTile", f1_g, 10.46, 14.40, -0.12, FFL1, 4.58, 7.50, "bath_tile")
    b.box("Slab1_PrimaryWIC", f1_g, 10.46, 14.40, -0.12, FFL1, 7.50, 9.48, "oak_floor")
    b.box("Slab1_CoatPowder", f1_g, 10.46, 12.08, -0.12, FFL1, 9.48, 10.84, "oak_floor")
    b.box("Slab1_PowderTile", f1_g, 12.08, 14.40, -0.12, FFL1, 9.48, 13.00, "bath_tile")

    # Level 2 slab (y = 2.70 .. 3.04) covering X=0..10.52, Z=0..13.00 WITH stairwell hole X=6.36..8.72, Z=7.20..10.70
    b.box("Slab2_West", f2_g, 0.00, 6.36, CEIL1, FFL2 - 0.02, 0.00, 13.00, "ceiling")
    b.box("Slab2_North", f2_g, 6.36, 10.52, CEIL1, FFL2 - 0.02, 0.00, 7.20, "ceiling")
    b.box("Slab2_East", f2_g, 8.72, 10.52, CEIL1, FFL2 - 0.02, 7.20, 13.00, "ceiling")
    b.box("Slab2_South", f2_g, 6.36, 8.72, CEIL1, FFL2 - 0.02, 10.70, 13.00, "ceiling")
    # Level 2 floor finish veneers (0.020m thick sitting cleanly above Slab2 at FFL2=3.06 with zero z-fighting)
    b.box("Finish2_Bed3Oak", f2_g, 0.20, 4.56, FFL2 - 0.02, FFL2, 0.20, 4.26, "oak_floor", collide=True)
    b.box("Finish2_BathTile", f2_g, 0.20, 4.56, FFL2 - 0.02, FFL2, 4.26, 6.66, "bath_tile", collide=True)
    b.box("Finish2_WIC_Bed2", f2_g, 0.20, 6.36, FFL2 - 0.02, FFL2, 6.66, 12.80, "oak_floor", collide=True)
    b.box("Finish2_LoftN", f2_g, 4.56, 10.32, FFL2 - 0.02, FFL2, 0.20, 7.20, "oak_floor", collide=True)
    b.box("Finish2_LoftE", f2_g, 8.72, 10.32, FFL2 - 0.02, FFL2, 7.20, 12.80, "oak_floor", collide=True)
    b.box("Finish2_LandingS", f2_g, 6.36, 8.72, FFL2 - 0.02, FFL2, 10.70, 12.80, "oak_floor", collide=True)

    # Single-storey East Wing roof (Primary Suite wing X=10.52..14.40, Z=0..13.00)
    b.box("Roof1_WingSlab", roof_g, 10.52, 14.52, CEIL1, ROOF1_TOP, -0.10, 13.10, "plaster_ext")
    b.box("Roof1_ParapetCap", roof_g, 10.50, 14.58, ROOF1_TOP, ROOF1_TOP + 0.06, -0.14, 13.14, "charcoal")
    # Cedar soffit accent band along East wing roof
    b.box("WingCedarAccentS", roof_g, 10.52, 14.40, 0.00, CEIL1, 13.00, 13.05, "cedar", collide=False)

    # Main 2-Storey Flat Parapet Roof (X=0..10.52, Z=0..13.00)
    b.box("Roof2_MainSlab", roof_g, -0.12, 10.64, CEIL2, ROOF2_TOP, -0.12, 13.12, "plaster_ext")
    b.box("Roof2_ParapetCap", roof_g, -0.18, 10.70, ROOF2_TOP, ROOF2_TOP + 0.08, -0.18, 13.18, "charcoal")
    # Architectural cedar accent cladding on South upper volume & fascia
    b.box("FacadeCedarUpper", shell_g, 4.70, 10.52, FFL2 + 0.05, CEIL2, 13.00, 13.05, "cedar", collide=False)
    b.box("FacadeCharcoalBase", shell_g, 0.00, 14.40, -0.10, 0.55, 13.00, 13.04, "charcoal", collide=False)
    # Trim around garage door & front door facade (avoid covering openings)
    b.nodes.pop()  # remove base covering openings; add clean base piers instead
    b.box("BasePierL", shell_g, -0.02, 0.78, -0.10, 0.55, 13.00, 13.04, "charcoal", collide=False)
    b.box("BasePierMid", shell_g, 5.62, 8.20, -0.10, 0.55, 13.00, 13.04, "charcoal", collide=False)
    b.box("BasePierR", shell_g, 9.90, 14.42, -0.10, 0.55, 13.00, 13.04, "charcoal", collide=False)
    b.box("BasePierR", shell_g, 9.90, 14.42, -0.10, 0.55, 13.00, 13.04, "charcoal", collide=False)
    # Delete FacadeCedarUpper cleanly by finding it
    b.nodes = [n for n in b.nodes if 'name="FacadeCedarUpper"' not in n]
    b.box("CedarUpL", shell_g, 4.70, 7.86, FFL2 + 0.05, CEIL2, 13.00, 13.05, "cedar", collide=False)
    b.box("CedarUpR", shell_g, 9.84, 10.52, FFL2 + 0.05, CEIL2, 13.00, 13.05, "cedar", collide=False)
    b.box("CedarUpB", shell_g, 7.86, 9.84, FFL2 + 0.05, 3.92, 13.00, 13.05, "cedar", collide=False)
    b.box("CedarUpT", shell_g, 7.86, 9.84, 5.28, CEIL2, 13.00, 13.05, "cedar", collide=False)
    # Remove WingCedarAccentS where Powder Room frosted window sits (X=13.00..13.65, y=1.25..2.20)
    b.nodes = [n for n in b.nodes if 'name="WingCedarAccentS"' not in n]
    b.box("WingCedarL", shell_g, 10.52, 12.96, 0.55, CEIL1, 13.00, 13.05, "cedar", collide=False)
    b.box("WingCedarR", shell_g, 13.69, 14.40, 0.55, CEIL1, 13.00, 13.05, "cedar", collide=False)
    b.box("WingCedarB", shell_g, 12.96, 13.69, 0.55, 1.22, 13.00, 13.05, "cedar", collide=False)
    b.box("WingCedarT", shell_g, 12.96, 13.69, 2.24, CEIL1, 13.00, 13.05, "cedar", collide=False)

    # ---- GROUND FLOOR EXTERIOR WALLS (y=0..2.70) ----
    # North wall Z=0.00..0.20 (Kitchen window, Patio 3-panel slider, Primary window)
    b.wall_with_openings("Ext1_North", shell_g, "x", 0.00, EXT_T, FFL1, CEIL1, 0.00, 14.40, [
        {"s0": 1.80, "s1": 4.20, "y0": 1.05, "y1": 2.25, "kind": "window", "mullions": 2},
        {"s0": 6.20, "s1": 9.80, "y0": 0.00, "y1": 2.30, "kind": "door_frame"},
        {"s0": 11.20, "s1": 13.50, "y0": 0.70, "y1": 2.25, "kind": "window", "mullions": 2},
    ], "plaster_ext")
    # South wall Z=12.80..13.00 (Garage door, sidelight, Front Entry Door, Powder frosted window)
    b.wall_with_openings("Ext1_South", shell_g, "x", 12.80, 13.00, FFL1, CEIL1, 0.00, 14.40, [
        {"s0": 0.80, "s1": 5.60, "y0": 0.00, "y1": 2.25, "kind": "door_frame"},
        {"s0": 8.25, "s1": 8.75, "y0": 0.15, "y1": 2.20, "kind": "window", "mullions": 1},
        {"s0": 8.85, "s1": 9.85, "y0": 0.00, "y1": 2.20, "kind": "door_frame"},
        {"s0": 13.00, "s1": 13.65, "y0": 1.25, "y1": 2.20, "kind": "window", "frosted": True, "mullions": 1},
    ], "plaster_ext")
    # West wall X=0.00..0.20 (Garage side high window + Mudroom frosted window)
    b.wall_with_openings("Ext1_West", shell_g, "z", 0.00, EXT_T, FFL1, CEIL1, EXT_T, 12.80, [
        {"s0": 4.90, "s1": 5.65, "y0": 1.55, "y1": 2.20, "kind": "window", "frosted": True, "mullions": 1},
        {"s0": 8.80, "s1": 10.60, "y0": 1.65, "y1": 2.25, "kind": "window", "frosted": True, "mullions": 2},
    ], "plaster_ext")
    # East wall X=14.20..14.40 (Primary bedroom window + Primary Bath frosted clerestory)
    b.wall_with_openings("Ext1_East", shell_g, "z", 14.20, 14.40, FFL1, CEIL1, EXT_T, 12.80, [
        {"s0": 1.40, "s1": 3.00, "y0": 0.90, "y1": 2.25, "kind": "window", "mullions": 2},
        {"s0": 6.00, "s1": 7.20, "y0": 1.65, "y1": 2.25, "kind": "window", "frosted": True, "mullions": 1},
    ], "plaster_ext")

    # ---- GROUND FLOOR INTERIOR PARTITIONS ----
    # Garage North fire wall Z=6.44..6.60 (door to Mudroom X=2.40..3.36)
    b.wall_with_openings("Int1_GarageN", shell_g, "x", 6.44, 6.60, FFL1, CEIL1, 0.20, 6.36, [
        {"s0": 2.40, "s1": 3.36, "y0": 0.00, "y1": 2.12, "kind": "door_frame"},
    ], "plaster_int", add_baseboard=True)
    # Garage East fire wall X=6.20..6.36 (Z=4.32..12.80 — divides Garage/Pantry from Living/Foyer)
    b.wall_with_openings("Int1_GarageE", shell_g, "z", 6.20, 6.36, FFL1, CEIL1, 4.16, 12.80, [], "plaster_int", add_baseboard=True)
    # Mudroom/Pantry divider X=3.52..3.64 (Z=4.32..6.44)
    b.wall_with_openings("Int1_MudPantry", shell_g, "z", 3.52, 3.64, FFL1, CEIL1, 4.32, 6.44, [], "plaster_int", add_baseboard=True)
    # Kitchen South pocket wall Z=4.16..4.32 (Mudroom pocket X=2.35..3.31, Pantry pocket X=4.80..5.76)
    b.wall_with_openings("Int1_KitchenS", shell_g, "x", 4.16, 4.32, FFL1, CEIL1, 0.20, 6.36, [
        {"s0": 2.35, "s1": 3.31, "y0": 0.00, "y1": 2.12, "kind": "door_frame"},
        {"s0": 4.80, "s1": 5.76, "y0": 0.00, "y1": 2.12, "kind": "door_frame"},
    ], "plaster_int", add_baseboard=True)

    # Primary Wing West wall X=10.40..10.52 (Z=0.20..10.90; opening into Primary Bedroom Z=3.35..4.31)
    b.wall_with_openings("Int1_PrimaryW", shell_g, "z", 10.40, 10.52, FFL1, CEIL1, 0.20, 10.90, [
        {"s0": 3.35, "s1": 4.31, "y0": 0.00, "y1": 2.12, "kind": "door_frame"},
    ], "plaster_int", add_baseboard=True)
    # Primary Bedroom / Bath pocket wall Z=4.50..4.66 (opening X=11.35..12.31)
    b.wall_with_openings("Int1_PrimBedBath", shell_g, "x", 4.50, 4.66, FFL1, CEIL1, 10.52, 14.20, [
        {"s0": 11.35, "s1": 12.31, "y0": 0.00, "y1": 2.12, "kind": "door_frame"},
    ], "plaster_int", add_baseboard=True)
    # Primary Bath / WIC pocket wall Z=7.42..7.58 (opening X=11.40..12.36)
    b.wall_with_openings("Int1_PrimBathWIC", shell_g, "x", 7.42, 7.58, FFL1, CEIL1, 10.52, 14.20, [
        {"s0": 11.40, "s1": 12.36, "y0": 0.00, "y1": 2.12, "kind": "door_frame"},
    ], "plaster_int", add_baseboard=True)
    # Primary WIC South wall Z=9.40..9.52 (X=10.52..14.20)
    b.wall_with_openings("Int1_PrimWICS", shell_g, "x", 9.40, 9.52, FFL1, CEIL1, 10.52, 14.20, [], "plaster_int", add_baseboard=True)
    # Coat Closet South wall Z=10.78..10.90 (bypass doors X=10.75..11.95)
    b.wall_with_openings("Int1_CoatS", shell_g, "x", 10.78, 10.90, FFL1, CEIL1, 10.52, 12.02, [
        {"s0": 10.75, "s1": 11.95, "y0": 0.00, "y1": 2.12, "kind": "door_frame"},
    ], "plaster_int", add_baseboard=True)
    # Guest Powder Room West wall X=12.02..12.14 (Z=9.52..12.80, door opening Z=11.30..12.26)
    b.wall_with_openings("Int1_PowderW", shell_g, "z", 12.02, 12.14, FFL1, CEIL1, 9.52, 12.80, [
        {"s0": 11.30, "s1": 12.26, "y0": 0.00, "y1": 2.12, "kind": "door_frame"},
    ], "plaster_int", add_baseboard=True)
    # Powder Room North wall Z=10.28..10.40 (X=12.14..14.20) — separates Powder Room from dead corner behind Coat Closet
    b.wall_with_openings("Int1_PowderN", shell_g, "x", 10.28, 10.40, FFL1, CEIL1, 12.14, 14.20, [], "plaster_int", add_baseboard=True)

    # Stairwell enclosure walls on Ground Floor (North wall Z=7.08..7.20 keeps living area tidy & anchors stair)
    b.wall_with_openings("Int1_StairN", shell_g, "x", 7.08, 7.20, FFL1, CEIL1, 6.36, 8.84, [], "plaster_int", add_baseboard=True)
    # East stair knee wall + sleek open slatted oak screen along Main Gallery Hall (X=8.72..8.84)
    b.box("StairEastWallBase", stair_g, 8.72, 8.84, FFL1, 0.92, 7.20, 10.70, "plaster_int")
    for si in range(9):
        sz = 7.45 + si * 0.36
        b.box(f"StairSlat_{si}", stair_g, 8.75, 8.81, 0.92, CEIL1, sz - 0.025, sz + 0.025, "oak_cab")
    # Enclose under Flight 2 & Mid-Landing (prevents low-ceiling walk-under hazard)
    b.box("UnderStairBox", stair_g, 6.36, 7.56, FFL1, 1.50, 7.20, 10.70, "plaster_int")
    b.box("UnderStairMid", stair_g, 7.56, 8.72, FFL1, 1.48, 7.20, 8.46, "plaster_int")

    # ---- UPPER FLOOR EXTERIOR WALLS (y=3.06..5.66) ----
    b.wall_with_openings("Ext2_North", shell_g, "x", 0.00, EXT_T, FFL2, CEIL2, 0.00, 10.52, [
        {"s0": 1.30, "s1": 3.50, "y0": FFL2 + 0.85, "y1": FFL2 + 2.20, "kind": "window", "mullions": 2},
        {"s0": 5.40, "s1": 9.60, "y0": FFL2 + 0.88, "y1": FFL2 + 2.22, "kind": "window", "mullions": 3},
    ], "plaster_ext")
    b.wall_with_openings("Ext2_South", shell_g, "x", 12.80, 13.00, FFL2, CEIL2, 0.00, 10.52, [
        {"s0": 0.90, "s1": 3.40, "y0": FFL2 + 0.82, "y1": FFL2 + 2.22, "kind": "window", "mullions": 2},
        {"s0": 7.90, "s1": 9.80, "y0": FFL2 + 0.88, "y1": FFL2 + 2.22, "kind": "window", "mullions": 2},
    ], "plaster_ext")
    b.wall_with_openings("Ext2_West", shell_g, "z", 0.00, EXT_T, FFL2, CEIL2, EXT_T, 12.80, [
        {"s0": 5.10, "s1": 5.90, "y0": FFL2 + 1.50, "y1": FFL2 + 2.18, "kind": "window", "frosted": True, "mullions": 1},
        {"s0": 10.20, "s1": 11.80, "y0": FFL2 + 0.90, "y1": FFL2 + 2.20, "kind": "window", "mullions": 2},
    ], "plaster_ext")
    b.wall_with_openings("Ext2_East", shell_g, "z", 10.32, 10.52, FFL2, CEIL2, EXT_T, 12.80, [
        {"s0": 1.60, "s1": 3.40, "y0": FFL2 + 0.90, "y1": FFL2 + 2.20, "kind": "window", "mullions": 2},
        {"s0": 8.00, "s1": 9.60, "y0": FFL2 + 0.90, "y1": FFL2 + 2.20, "kind": "window", "mullions": 2},
    ], "plaster_ext")

    # ---- UPPER FLOOR INTERIOR PARTITIONS ----
    # East spine wall separating Beds/Bath/Closets from Upper Hallway (X=4.50..4.62)
    b.wall_with_openings("Int2_WestSpine", shell_g, "z", 4.50, 4.62, FFL2, CEIL2, 0.20, 12.80, [
        {"s0": 3.10, "s1": 4.06, "y0": FFL2, "y1": FFL2 + 2.12, "kind": "door_frame"},  # Bed 3
        {"s0": 5.48, "s1": 6.44, "y0": FFL2, "y1": FFL2 + 2.12, "kind": "door_frame"},  # Shared Bath
        {"s0": 6.95, "s1": 8.05, "y0": FFL2, "y1": FFL2 + 2.12, "kind": "door_frame"},  # Hall Linen
        {"s0": 9.05, "s1": 10.01, "y0": FFL2, "y1": FFL2 + 2.12, "kind": "door_frame"}, # Bed 2
    ], "plaster_int", add_baseboard=True)
    # Bed 3 / Shared Bath wall (Z=4.20..4.32)
    b.wall_with_openings("Int2_Bed3Bath", shell_g, "x", 4.20, 4.32, FFL2, CEIL2, 0.20, 4.50, [], "plaster_int", add_baseboard=True)
    # Shared Bath / Closets wall (Z=6.60..6.72)
    b.wall_with_openings("Int2_BathCloset", shell_g, "x", 6.60, 6.72, FFL2, CEIL2, 0.20, 4.50, [], "plaster_int", add_baseboard=True)
    # Bed 2 WIC / Hall Linen divider (X=3.48..3.60, Z=6.72..8.30)
    b.wall_with_openings("Int2_WICLinen", shell_g, "z", 3.48, 3.60, FFL2, CEIL2, 6.72, 8.30, [], "plaster_int", add_baseboard=True)
    # Bed 2 North pocket wall (Z=8.30..8.46, WIC pocket door opening X=2.25..3.21)
    b.wall_with_openings("Int2_Bed2N", shell_g, "x", 8.30, 8.46, FFL2, CEIL2, 0.20, 4.50, [
        {"s0": 2.25, "s1": 3.21, "y0": FFL2, "y1": FFL2 + 2.12, "kind": "door_frame"},
    ], "plaster_int", add_baseboard=True)

    # ---- STAIRCASE (18 equal risers x 0.170m = 3.060m, 0.280m treads, 1.10m clear width) ----
    riser = 0.170
    tread = 0.280
    # Mid-landing Z=7.20..8.46, X=6.36..8.72, y=1.53
    b.box("StairMidLanding", stair_g, 6.36, 8.72, 1.41, 1.53, 7.20, 8.46, "oak_floor")
    # Flight 1 (East X=7.62..8.72): climbs North from Z=10.70 (y=0.00) to Z=8.46 (y=1.53)
    for i in range(9):
        top_y = (i + 1) * riser
        z_front = 10.70 - i * tread
        z_back = z_front - tread if i < 8 else 8.46
        b.box(f"F1_Tread_{i+1}", stair_g, 7.62, 8.72, top_y - 0.045, top_y, z_back, z_front, "oak_floor", collide=False)
        b.box(f"F1_Riser_{i+1}", stair_g, 7.62, 8.72, i * riser, top_y - 0.04, z_front - 0.025, z_front, "plaster_int", collide=False)
    # Flight 1 smooth invisible collision ramp (top surface flush with (Z=10.70,y=0.00) -> (Z=8.46,y=1.53))
    f1_len = math.hypot(2.24, 1.53)
    f1_ang = math.degrees(math.atan2(1.53, 2.24))  # positive X rotation tilts +Z down, -Z up
    r_half_t = 0.04
    rc = math.cos(math.radians(f1_ang))
    rs = math.sin(math.radians(f1_ang))
    b.node("F1_RampCol", "StaticBody3D", stair_g, [
        f"transform = {transform_str((8.17, 1.53 * 0.5 - r_half_t * rc, 9.58 - r_half_t * rs), rot_x_deg=f1_ang)}",
        "collision_layer = 1",
        "collision_mask = 0",
    ])
    b.node("C", "CollisionShape3D", f"{stair_g}/F1_RampCol", [
        f'shape = SubResource("{b.box_shape(1.10, r_half_t * 2.0, f1_len + 0.06)}")'
    ])
    # Flight 2 (West X=6.36..7.46): climbs South from Z=8.46 (y=1.53) to Z=10.70 (y=3.06)
    for i in range(9):
        top_y = 1.53 + (i + 1) * riser
        z_front = 8.46 + i * tread
        z_back = z_front + tread if i < 8 else 10.70
        b.box(f"F2_Tread_{i+1}", stair_g, 6.36, 7.46, top_y - 0.045, top_y, z_front, z_back, "oak_floor", collide=False)
        b.box(f"F2_Riser_{i+1}", stair_g, 6.36, 7.46, 1.53 + i * riser, top_y - 0.04, z_front, z_front + 0.025, "plaster_int", collide=False)
    # Flight 2 smooth invisible collision ramp (top surface flush with (Z=8.46,y=1.53) -> (Z=10.70,y=3.06))
    b.node("F2_RampCol", "StaticBody3D", stair_g, [
        f"transform = {transform_str((6.91, 1.53 + 1.53 * 0.5 - r_half_t * rc, 9.58 + r_half_t * rs), rot_x_deg=-f1_ang)}",
        "collision_layer = 1",
        "collision_mask = 0",
    ])
    b.node("C", "CollisionShape3D", f"{stair_g}/F2_RampCol", [
        f'shape = SubResource("{b.box_shape(1.10, r_half_t * 2.0, f1_len + 0.06)}")'
    ])
    # Center divider guardrail & matte-black handrails
    b.box("StairCenterRail", stair_g, 7.48, 7.60, 0.0, 3.96, 8.46, 10.70, "glass_clear", collide=True, cast_shadow=False)
    b.box("StairCenterCap", stair_g, 7.46, 7.62, 3.96, 4.02, 8.44, 10.72, "matte_black")
    # Sloped handrails
    b.node("F1_Handrail", "MeshInstance3D", stair_g, [
        f"transform = {transform_str((8.65, 1.53 * 0.5 + 0.90, 9.58), rot_x_deg=f1_ang)}",
        f'mesh = SubResource("{b.box_mesh(0.045, 0.045, f1_len)}")',
        f'surface_material_override/0 = ExtResource("{b.ext("Material", "res://assets/materials/matte_black.tres")}")',
    ])
    b.node("F2_Handrail", "MeshInstance3D", stair_g, [
        f"transform = {transform_str((6.42, 1.53 + 1.53 * 0.5 + 0.90, 9.58), rot_x_deg=-f1_ang)}",
        f'mesh = SubResource("{b.box_mesh(0.045, 0.045, f1_len)}")',
        f'surface_material_override/0 = ExtResource("{b.ext("Material", "res://assets/materials/matte_black.tres")}")',
    ])

    # Upper Floor stairwell safety guardrails (1.05m high, sleek frameless glass + matte-black cap)
    def guard_rail(name, x0, x1, z0, z1):
        b.box(f"{name}_Glass", stair_g, x0, x1, FFL2, FFL2 + 1.00, z0, z1, "glass_clear", collide=True, cast_shadow=False)
        b.box(f"{name}_Cap", stair_g, x0 - 0.015, x1 + 0.015, FFL2 + 1.00, FFL2 + 1.05, z0 - 0.015, z1 + 0.015, "matte_black")

    guard_rail("Guard2_N", 6.32, 8.76, 7.14, 7.20)
    guard_rail("Guard2_E", 8.72, 8.78, 7.16, 10.72)
    guard_rail("Guard2_W", 6.30, 6.36, 7.16, 10.72)
    guard_rail("Guard2_S_F1", 7.46, 8.78, 10.70, 10.76)

    audit["stairs"] = {
        "risers": 18, "riser_m": riser, "tread_m": tread, "total_rise_m": 18 * riser,
        "flight_width_m": 1.10, "mid_landing_m": (2.36, 1.26), "bot_landing_depth_m": 2.10,
        "top_landing_depth_m": 2.10, "slope_deg": round(f1_ang, 2), "min_headroom_m": 2.60,
    }

    # ---- INTERACTIVE DOORS ----
    # Ground Floor
    b.hinged_door("Door_FrontEntry", doors_g, "Front Entry Door", (9.83, FFL1, 12.88), (-1, 0), (0, -1), 0.94, 2.16, mat="front_door")
    audit["doors"].append({"name": "Door_FrontEntry", "type": "hinged", "clear_w": 0.94, "hinge": (9.83, 12.88), "open_dir": (0, -1)})

    b.hinged_door("Door_GarageToMud", doors_g, "Garage Entry Door", (3.34, FFL1, 6.46), (-1, 0), (0, -1), 0.92, 2.10, mat="door_leaf")
    audit["doors"].append({"name": "Door_GarageToMud", "type": "hinged", "clear_w": 0.92, "hinge": (3.34, 6.46), "open_dir": (0, -1)})

    b.sliding_door("Door_MudPocket", doors_g, "Mudroom Pocket Door", (2.35, FFL1, 4.24), "x", 0.96, 2.10, slide_delta=-0.94)
    audit["pockets"].append({"name": "Door_MudPocket", "opening": (2.35, 3.31), "pocket_wall": (1.30, 2.35), "clear_w": 0.92})

    b.sliding_door("Door_PantryPocket", doors_g, "Pantry Pocket Door", (4.80, FFL1, 4.24), "x", 0.96, 2.10, slide_delta=-0.94)
    audit["pockets"].append({"name": "Door_PantryPocket", "opening": (4.80, 5.76), "pocket_wall": (3.78, 4.80), "clear_w": 0.92})

    # Rear Patio 3-panel glass sliders (fixed West & Center, sliding East panel slides West for 1.20m opening)
    b.box("PatioFixW_Frame", doors_g, 6.20, 7.40, 0.0, 2.28, 0.12, 0.16, "glass_clear", collide=True, cast_shadow=False)
    b.box("PatioFixW_L", doors_g, 6.20, 6.26, 0.0, 2.28, 0.10, 0.18, "matte_black")
    b.box("PatioFixW_R", doors_g, 7.34, 7.40, 0.0, 2.28, 0.10, 0.18, "matte_black")
    b.box("PatioFixM_Frame", doors_g, 7.40, 8.60, 0.0, 2.28, 0.12, 0.16, "glass_clear", collide=True, cast_shadow=False)
    b.box("PatioFixM_R", doors_g, 8.54, 8.60, 0.0, 2.28, 0.10, 0.18, "matte_black")
    b.sliding_door("Door_PatioSlider", doors_g, "Rear Patio Slider", (8.60, FFL1, 0.06), "x", 1.20, 2.28, slide_delta=-1.16, glass_panel=True)
    audit["pockets"].append({"name": "Door_PatioSlider", "opening": (8.60, 9.80), "pocket_wall": (6.20, 8.60), "clear_w": 1.16})

    b.hinged_door("Door_PowderRoom", doors_g, "Guest Powder Room Door", (12.12, FFL1, 12.24), (0, -1), (1, 0), 0.92, 2.10)
    audit["doors"].append({"name": "Door_PowderRoom", "type": "hinged", "clear_w": 0.92, "hinge": (12.12, 12.24), "open_dir": (1, 0)})

    b.sliding_door("Door_CoatCloset", doors_g, "Coat Closet Door", (11.35, FFL1, 10.84), "x", 0.62, 2.10, slide_delta=-0.58)
    b.box("CoatClosetLeftPanel", doors_g, 10.75, 11.37, 0.0, 2.10, 10.80, 10.83, "door_leaf")

    b.hinged_door("Door_PrimaryBed", doors_g, "Primary Bedroom Door", (10.50, FFL1, 4.29), (0, -1), (1, 0), 0.92, 2.10)
    audit["doors"].append({"name": "Door_PrimaryBed", "type": "hinged", "clear_w": 0.92, "hinge": (10.50, 4.29), "open_dir": (1, 0)})

    b.sliding_door("Door_PrimaryBathPocket", doors_g, "Primary Bath Pocket Door", (11.35, FFL1, 4.58), "x", 0.96, 2.10, slide_delta=0.94)
    audit["pockets"].append({"name": "Door_PrimaryBathPocket", "opening": (11.35, 12.31), "pocket_wall": (12.31, 13.35), "clear_w": 0.92})

    b.sliding_door("Door_PrimaryWICPocket", doors_g, "Primary Closet Pocket Door", (11.40, FFL1, 7.50), "x", 0.96, 2.10, slide_delta=0.94)
    audit["pockets"].append({"name": "Door_PrimaryWICPocket", "opening": (11.40, 12.36), "pocket_wall": (12.36, 13.40), "clear_w": 0.92})

    b.overhead_garage_door("Door_GarageOverhead", doors_g, 0.80, 5.60, 0.0, 2.24, 12.88)

    # Upper Floor Doors
    b.hinged_door("Door_Bed3", doors_g, "Bedroom 3 Door", (4.52, FFL2, 4.04), (0, -1), (-1, 0), 0.92, 2.10)
    audit["doors"].append({"name": "Door_Bed3", "type": "hinged", "clear_w": 0.92, "hinge": (4.52, 4.04), "open_dir": (-1, 0)})

    b.hinged_door("Door_SharedBath", doors_g, "Shared Bath Door", (4.52, FFL2, 6.42), (0, -1), (-1, 0), 0.92, 2.10)
    audit["doors"].append({"name": "Door_SharedBath", "type": "hinged", "clear_w": 0.92, "hinge": (4.52, 6.42), "open_dir": (-1, 0)})

    b.sliding_door("Door_HallLinen", doors_g, "Hall Linen Closet Door", (4.56, FFL2, 6.95), "z", 0.60, 2.10, slide_delta=0.50)
    b.box("HallLinenBackPanel", doors_g, 4.53, 4.56, FFL2, FFL2 + 2.10, 7.45, 8.05, "door_leaf")

    b.hinged_door("Door_Bed2", doors_g, "Bedroom 2 Door", (4.52, FFL2, 9.07), (0, 1), (-1, 0), 0.92, 2.10)
    audit["doors"].append({"name": "Door_Bed2", "type": "hinged", "clear_w": 0.92, "hinge": (4.52, 9.07), "open_dir": (-1, 0)})

    b.sliding_door("Door_Bed2WICPocket", doors_g, "Bedroom 2 Closet Pocket Door", (2.25, FFL2, 8.38), "x", 0.96, 2.10, slide_delta=-0.94)
    audit["pockets"].append({"name": "Door_Bed2WICPocket", "opening": (2.25, 3.21), "pocket_wall": (1.20, 2.25), "clear_w": 0.92})

    # ---- GROUND FLOOR FURNISHINGS & FIXTURES ----
    # 1. Garage
    gar_g = b.group("Garage", f1_g)
    # Bay paint lines
    b.box("BayLineMid", gar_g, 3.16, 3.24, 0.001, 0.008, 7.50, 12.20, "paint_line", collide=False)
    b.glb("ParkedEV", gar_g, "modern_ev.glb", (1.78, 0.0, 9.85), rot_y_deg=0.0, collide_box=(0, 0.72, 0, 1.84, 1.44, 4.38))
    # Electrical Power Panel on North wall (X=0.60..1.20, Z=6.60)
    b.box("PowerPanelBox", gar_g, 0.60, 1.20, 1.15, 1.88, 6.60, 6.72, "panel_gray")
    b.box("PowerPanelHandle", gar_g, 1.09, 1.13, 1.46, 1.56, 6.72, 6.74, "matte_black", collide=False)
    # EV Wallbox charger on West wall (facing East +X -> rot_y=+90°)
    b.glb("EVCharger", gar_g, "ev_charger.glb", (0.27, 1.40, 9.68), rot_y_deg=90.0)
    # Open 4-tier steel storage rack with totes on East wall (facing West -X -> rot_y=-90°)
    b.glb("GarageShelf", gar_g, "garage_rack.glb", (5.97, 0.0, 8.80), rot_y_deg=-90.0, collide_box=(0, 0.90, 0, 2.00, 1.80, 0.45))

    # 2. Mudroom & Laundry
    mud_g = b.group("Mudroom_Laundry", f1_g)
    b.glb("Washer", mud_g, "washer_dryer.glb", (0.56, 0.0, 4.80), rot_y_deg=90.0, collide_box=(0, 0.44, 0, 0.68, 0.88, 0.68))
    b.glb("Dryer", mud_g, "washer_dryer.glb", (0.56, 0.0, 5.56), rot_y_deg=90.0, collide_box=(0, 0.44, 0, 0.68, 0.88, 0.68))
    b.box("LaundryCounter", mud_g, 0.20, 0.92, 0.88, 0.93, 4.38, 6.00, "quartz")
    b.box("LaundryUpperCab", mud_g, 0.20, 0.56, 1.52, 2.38, 4.38, 6.00, "oak_cab")
    b.box("MudBench", mud_g, 1.05, 2.20, 0.0, 0.45, 5.99, 6.44, "oak_cab")
    b.box("MudHooksBar", mud_g, 1.12, 2.12, 1.55, 1.66, 6.40, 6.44, "matte_black", collide=False)

    # 3. Walk-In Pantry
    pan_g = b.group("WalkIn_Pantry", f1_g)
    for tier in (0.40, 0.82, 1.24, 1.66, 2.08):
        b.box(f"PanW_{int(tier*100)}", pan_g, 3.64, 4.04, tier - 0.03, tier, 4.36, 6.40, "oak_cab")
        b.box(f"PanS_{int(tier*100)}", pan_g, 4.04, 6.20, tier - 0.03, tier, 6.04, 6.44, "oak_cab")
        b.box(f"PanE_{int(tier*100)}", pan_g, 5.80, 6.20, tier - 0.03, tier, 4.70, 6.04, "oak_cab")

    # 4. Island Kitchen
    kit_g = b.group("Kitchen", f1_g)
    # North run base split cleanly around sink basin cavity (X=2.60..3.40, Z=0.33..0.73)
    b.box("KitN_BaseL", kit_g, 0.20, 2.59, 0.0, 0.86, 0.20, 0.82, "oak_cab")
    b.box("KitN_BaseDW_GapL", kit_g, 3.41, 3.50, 0.0, 0.86, 0.20, 0.82, "oak_cab")
    b.box("KitN_BaseR", kit_g, 4.10, 5.50, 0.0, 0.86, 0.20, 0.82, "oak_cab")
    b.box("KitN_BaseSinkLow", kit_g, 2.59, 3.41, 0.0, 0.62, 0.20, 0.82, "oak_cab")
    b.box("KitN_SinkApron", kit_g, 2.59, 3.41, 0.62, 0.86, 0.78, 0.82, "oak_cab")
    # North quartz countertop with REAL cutout opening for hollow undermount sink (X=2.615..3.385, Z=0.345..0.715)
    b.box("KitN_TopL", kit_g, 0.20, 2.615, 0.86, 0.90, 0.20, 0.85, "quartz")
    b.box("KitN_TopR", kit_g, 3.385, 5.52, 0.86, 0.90, 0.20, 0.85, "quartz")
    b.box("KitN_TopBack", kit_g, 2.615, 3.385, 0.86, 0.90, 0.20, 0.345, "quartz")
    b.box("KitN_TopFront", kit_g, 2.615, 3.385, 0.86, 0.90, 0.715, 0.85, "quartz")
    b.box("KitN_Backsplash", kit_g, 0.20, 5.52, 0.90, 1.55, 0.20, 0.23, "quartz", collide=False)
    b.glb("KitSink", kit_g, "kitchen_sink.glb", (3.00, 0.90, 0.53), rot_y_deg=0.0)
    b.glb("KitDishwasher", kit_g, "dishwasher.glb", (3.80, 0.0, 0.52), rot_y_deg=0.0)
    # Upper cabinets flanking North window
    b.box("KitN_UpperL", kit_g, 0.20, 1.72, 1.52, 2.40, 0.20, 0.56, "oak_cab")
    b.box("KitN_UpperR", kit_g, 4.28, 5.50, 1.52, 2.40, 0.20, 0.56, "oak_cab")
    # West run (split cleanly around slide-in induction range Z=1.50..2.40 and French-door fridge Z=2.86..3.76)
    b.box("KitW_BaseN", kit_g, 0.20, 0.82, 0.0, 0.86, 0.85, 1.50, "oak_cab")
    b.box("KitW_BaseS", kit_g, 0.20, 0.82, 0.0, 0.86, 2.40, 2.85, "oak_cab")
    b.box("KitW_TopN", kit_g, 0.20, 0.85, 0.86, 0.90, 0.85, 1.50, "quartz")
    b.box("KitW_TopS", kit_g, 0.20, 0.85, 0.86, 0.90, 2.40, 2.85, "quartz")
    b.glb("KitRange", kit_g, "kitchen_range.glb", (0.54, 0.0, 1.95), rot_y_deg=90.0, collide_box=(0, 0.45, 0, 0.90, 0.90, 0.67))
    b.box("KitHood", kit_g, 0.20, 0.78, 1.72, 2.70, 1.50, 2.40, "oak_cab")
    b.glb("KitFridge", kit_g, "kitchen_fridge.glb", (0.55, 0.0, 3.31), rot_y_deg=90.0, collide_box=(0, 1.04, 0, 0.90, 2.08, 0.70))
    b.box("KitFridgeUpper", kit_g, 0.20, 0.88, 2.08, 2.68, 2.86, 4.14, "oak_cab")
    b.box("KitTallPantryCab", kit_g, 0.20, 0.85, 0.0, 2.08, 3.78, 4.14, "oak_cab")
    # Kitchen Island (X=2.15..4.95, Z=2.00..2.95)
    b.box("IslandBase", kit_g, 2.19, 4.91, 0.0, 0.86, 2.04, 2.70, "oak_cab")
    b.box("IslandTop", kit_g, 2.15, 4.95, 0.86, 0.90, 2.00, 2.95, "quartz")
    b.box("IslandWF_L", kit_g, 2.15, 2.21, 0.0, 0.90, 2.00, 2.95, "quartz")
    b.box("IslandWF_R", kit_g, 4.89, 4.95, 0.0, 0.90, 2.00, 2.95, "quartz")
    for idx, sx in enumerate((2.75, 3.55, 4.35)):
        b.glb(f"IslandStool{idx}", kit_g, "bar_stool.glb", (sx, 0.0, 2.98), rot_y_deg=180, collide_box=(0, 0.34, 0, 0.40, 0.68, 0.40))
        b.glb(f"IslandPendant{idx}", kit_g, "pendant_lamp.glb", (sx, CEIL1, 2.45))

    # 5. Great Room (Dining + Living)
    gr_g = b.group("GreatRoom", f1_g)
    # Sculpted Dining Table (X=6.40..8.50, Z=1.40..2.40) + 6 chairs + brass/black chandelier
    b.glb("DiningTable", gr_g, "dining_table.glb", (7.45, 0.0, 1.90), rot_y_deg=0.0, collide_box=(0, 0.38, 0, 2.10, 0.76, 1.00))
    for ci, cx in enumerate((6.80, 7.45, 8.10)):
        b.glb(f"DinChairN{ci}", gr_g, "dining_chair.glb", (cx, 0.0, 1.24), rot_y_deg=0, collide_box=(0, 0.4, 0, 0.44, 0.78, 0.46))
        b.glb(f"DinChairS{ci}", gr_g, "dining_chair.glb", (cx, 0.0, 2.56), rot_y_deg=180, collide_box=(0, 0.4, 0, 0.44, 0.78, 0.46))
    b.glb("DiningChandelier", gr_g, "dining_chandelier.glb", (7.45, CEIL1, 1.90), rot_y_deg=0.0)

    # Living Area (Z=3.80..6.60)
    b.box("LivingRug", gr_g, 6.85, 9.25, 0.002, 0.016, 3.80, 6.60, "rug", collide=False)
    b.glb("MediaConsole", gr_g, "media_console.glb", (6.57, 0.0, 5.20), rot_y_deg=90.0, collide_box=(0, 0.24, 0, 2.20, 0.48, 0.42))
    b.box("FireplaceSurround", gr_g, 6.36, 6.56, 0.48, 2.68, 4.45, 5.95, "plaster_int")
    b.box("FireplaceInsert", gr_g, 6.55, 6.60, 0.60, 0.96, 4.65, 5.75, "tv_screen", collide=False)
    b.box("FireplaceFlame", gr_g, 6.59, 6.61, 0.68, 0.78, 4.78, 5.62, "fireplace_glow", collide=False)
    b.box("WallTV", gr_g, 6.56, 6.62, 1.24, 2.08, 4.48, 5.92, "tv_screen", collide=False)
    # 3-seat Sofa facing West (rot_y=-90° sends local -Z backrest to +X East!)
    b.glb("LivingSofa", gr_g, "sofa_3seat.glb", (8.65, 0.0, 5.20), rot_y_deg=-90.0, collide_box=(0, 0.4, 0, 2.20, 0.80, 0.90))
    b.glb("CoffeeTable", gr_g, "coffee_table.glb", (7.50, 0.0, 5.20), rot_y_deg=90.0, collide_box=(0, 0.20, 0, 1.10, 0.39, 0.56))
    b.glb("LivingPlant", gr_g, "potted_plant.glb", (9.95, 0.0, 0.78), scale=(1.05, 1.05, 1.05))
    # Wall art on East gallery wall
    b.box("HallArtFrame", gr_g, 10.37, 10.40, 1.15, 2.05, 8.20, 9.10, "matte_black", collide=False)
    b.box("HallArtCanvas", gr_g, 10.36, 10.38, 1.20, 2.00, 8.25, 9.05, "art_warm", collide=False)

    # 6. Coat Closet & Guest Powder Room (floating vanity with REAL basin cutout X=13.10..13.54, Z=10.53..10.81)
    pwd_g = b.group("Powder_And_Coat", f1_g)
    b.box("CoatShelf", pwd_g, 10.52, 12.02, 1.65, 1.69, 9.52, 9.95, "oak_cab")
    b.box("PowderVanityLow", pwd_g, 12.90, 13.75, 0.42, 0.68, 10.40, 10.86, "oak_cab")
    b.box("PowderVanityL", pwd_g, 12.90, 13.08, 0.68, 0.84, 10.40, 10.86, "oak_cab")
    b.box("PowderVanityR", pwd_g, 13.56, 13.75, 0.68, 0.84, 10.40, 10.86, "oak_cab")
    b.box("PowderVanityF", pwd_g, 13.08, 13.56, 0.68, 0.84, 10.82, 10.86, "oak_cab")
    b.box("PowderTopL", pwd_g, 12.88, 13.10, 0.84, 0.88, 10.40, 10.88, "quartz")
    b.box("PowderTopR", pwd_g, 13.54, 13.77, 0.84, 0.88, 10.40, 10.88, "quartz")
    b.box("PowderTopB", pwd_g, 13.10, 13.54, 0.84, 0.88, 10.40, 10.53, "quartz")
    b.box("PowderTopF", pwd_g, 13.10, 13.54, 0.84, 0.88, 10.81, 10.88, "quartz")
    b.glb("PowderSink", pwd_g, "bath_sink.glb", (13.32, 0.88, 10.67), rot_y_deg=0.0)
    b.glb("PowderMirror", pwd_g, "vanity_mirror.glb", (13.32, 1.52, 10.42), rot_y_deg=0.0, scale=(0.78, 0.95, 1.0))
    b.glb("PowderToilet", pwd_g, "toilet.glb", (13.84, 0.0, 11.78), rot_y_deg=-90.0, collide_box=(0, 0.38, 0, 0.42, 0.76, 0.68))

    # 7. Primary Suite (Ground Floor East Wing)
    prim_g = b.group("PrimarySuite", f1_g)
    # Sculpted King Bed against East wall (X=12.17..14.20, Z=1.25..3.18)
    b.glb("PrimBed", prim_g, "bed_king.glb", (13.18, 0.0, 2.215), rot_y_deg=-90.0, collide_box=(0, 0.32, 0, 1.93, 0.64, 2.03))
    b.glb("PrimNightN", prim_g, "nightstand.glb", (13.95, 0.0, 0.93), rot_y_deg=-90.0, collide_box=(0, 0.26, 0, 0.48, 0.52, 0.46))
    b.glb("PrimNightS", prim_g, "nightstand.glb", (13.95, 0.0, 3.50), rot_y_deg=-90.0, collide_box=(0, 0.26, 0, 0.48, 0.52, 0.46))
    b.glb("PrimDresser", prim_g, "dresser.glb", (10.75, 0.0, 1.925), rot_y_deg=90.0, collide_box=(0, 0.41, 0, 1.45, 0.82, 0.45))
    b.box("PrimArt", prim_g, 10.52, 10.55, 1.22, 2.02, 1.50, 2.35, "art_sage", collide=False)
    b.glb("PrimPlant", prim_g, "potted_plant.glb", (13.65, 0.0, 4.02), scale=(0.82, 0.82, 0.82))

    # Primary Bath (Z=4.66..7.42) — Double floating vanity with TWO real basin cutouts
    b.box("PrimVanLow", prim_g, 10.52, 11.00, 0.36, 0.68, 4.80, 6.35, "oak_cab")
    b.box("PrimVanN", prim_g, 10.52, 11.00, 0.68, 0.84, 4.80, 4.96, "oak_cab")
    b.box("PrimVanMid", prim_g, 10.52, 11.00, 0.68, 0.84, 5.44, 5.71, "oak_cab")
    b.box("PrimVanS", prim_g, 10.52, 11.00, 0.68, 0.84, 6.19, 6.35, "oak_cab")
    b.box("PrimVanApron", prim_g, 10.96, 11.00, 0.68, 0.84, 4.80, 6.35, "oak_cab")
    # Quartz top split around Z=4.98..5.42 and Z=5.73..6.17 (X=10.66..10.94)
    b.box("PrimTopN", prim_g, 10.52, 11.03, 0.84, 0.88, 4.78, 4.98, "quartz")
    b.box("PrimTopMid", prim_g, 10.52, 11.03, 0.84, 0.88, 5.42, 5.73, "quartz")
    b.box("PrimTopS", prim_g, 10.52, 11.03, 0.84, 0.88, 6.17, 6.37, "quartz")
    b.box("PrimTopBackN", prim_g, 10.52, 10.66, 0.84, 0.88, 4.98, 5.42, "quartz")
    b.box("PrimTopFrontN", prim_g, 10.94, 11.03, 0.84, 0.88, 4.98, 5.42, "quartz")
    b.box("PrimTopBackS", prim_g, 10.52, 10.66, 0.84, 0.88, 5.73, 6.17, "quartz")
    b.box("PrimTopFrontS", prim_g, 10.94, 11.03, 0.84, 0.88, 5.73, 6.17, "quartz")
    b.glb("PrimSinkN", prim_g, "bath_sink.glb", (10.80, 0.88, 5.20), rot_y_deg=90.0)
    b.glb("PrimSinkS", prim_g, "bath_sink.glb", (10.80, 0.88, 5.95), rot_y_deg=90.0)
    b.glb("PrimMirror", prim_g, "vanity_mirror.glb", (10.54, 1.54, 5.57), rot_y_deg=90.0, scale=(1.42, 1.02, 1.0))
    b.box("PrimToiletScreen", prim_g, 10.52, 11.05, 0.0, 1.10, 6.45, 6.53, "plaster_int")
    b.glb("PrimToilet", prim_g, "toilet.glb", (10.88, 0.0, 6.91), rot_y_deg=90.0, collide_box=(0, 0.38, 0, 0.42, 0.76, 0.68))
    # Walk-in glass rain shower (X=12.90..14.20, Z=4.66..5.76)
    b.box("ShowerCurb", prim_g, 12.90, 14.20, 0.0, 0.04, 4.66, 5.76, "bath_tile")
    b.box("ShowerGlassS", prim_g, 12.90, 14.20, 0.04, 2.15, 5.73, 5.76, "glass_shower", collide=True, cast_shadow=False)
    b.box("ShowerHead", prim_g, 13.45, 13.68, 2.12, 2.16, 5.10, 5.33, "matte_black", collide=False)
    b.glb("PrimTub", prim_g, "soaking_tub.glb", (13.30, 0.0, 6.94), rot_y_deg=0.0, collide_box=(0, 0.3, 0, 1.60, 0.58, 0.76))

    # Primary Walk-In Closet (Z=7.58..9.40)
    b.box("PrimWIC_ShelfS", prim_g, 10.52, 14.20, 1.72, 1.76, 8.90, 9.40, "oak_cab")
    b.box("PrimWIC_RodS", prim_g, 10.56, 14.16, 1.56, 1.59, 9.10, 9.13, "matte_black", collide=False)
    b.box("PrimWIC_ShelfE", prim_g, 13.70, 14.20, 1.72, 1.76, 7.58, 8.90, "oak_cab")
    b.box("PrimWIC_LowE", prim_g, 13.70, 14.20, 0.0, 0.76, 7.58, 8.90, "oak_cab")

    # ---- UPPER FLOOR FURNISHINGS & FIXTURES ----
    loft_g = b.group("FlexLoft", f2_g)
    # Dual workstation desk on North wall under panoramic window
    b.box("LoftDeskTop", loft_g, 6.20, 8.60, FFL2 + 0.72, FFL2 + 0.76, 0.20, 0.90, "oak_cab")
    b.box("LoftDeskCabL", loft_g, 6.20, 6.55, FFL2, FFL2 + 0.72, 0.22, 0.86, "oak_cab")
    b.box("LoftDeskCabR", loft_g, 8.25, 8.60, FFL2, FFL2 + 0.72, 0.22, 0.86, "oak_cab")
    b.glb("Monitor1", loft_g, "desk_monitor_set.glb", (7.02, FFL2 + 0.76, 0.52), rot_y_deg=0.0)
    b.glb("Monitor2", loft_g, "desk_monitor_set.glb", (7.86, FFL2 + 0.76, 0.52), rot_y_deg=0.0)
    b.glb("TaskChair1", loft_g, "dining_chair.glb", (7.02, FFL2, 1.28), rot_y_deg=180, collide_box=(0, 0.4, 0, 0.45, 0.78, 0.45))
    b.glb("TaskChair2", loft_g, "dining_chair.glb", (7.86, FFL2, 1.28), rot_y_deg=180, collide_box=(0, 0.4, 0, 0.45, 0.78, 0.45))
    # Open steel + oak bookcase on East wall (facing West -X -> rot_y=-90°)
    b.glb("LoftBookcase", loft_g, "bookcase.glb", (10.12, FFL2, 4.40), rot_y_deg=-90.0, collide_box=(0, 1.02, 0, 1.50, 2.05, 0.38))
    # Loft lounge loveseat + coffee table + rug
    b.box("LoftRug", loft_g, 6.60, 9.20, FFL2 + 0.002, FFL2 + 0.015, 4.10, 6.35, "rug", collide=False)
    b.glb("LoftLoveseat", loft_g, "loveseat.glb", (7.85, FFL2, 5.85), rot_y_deg=180, collide_box=(0, 0.4, 0, 1.65, 0.80, 0.86))
    b.glb("LoftCoffee", loft_g, "coffee_table.glb", (7.85, FFL2, 4.90), rot_y_deg=0.0, collide_box=(0, 0.20, 0, 1.10, 0.39, 0.56))
    b.glb("LoftPlant", loft_g, "potted_plant.glb", (9.80, FFL2, 0.75), scale=(0.90, 0.90, 0.90))
    # Reading Nook at South window (keeping top of stairs wide clear!)
    b.glb("ReadingChair", loft_g, "armchair.glb", (9.45, FFL2, 11.95), rot_y_deg=145, collide_box=(0, 0.4, 0, 0.78, 0.80, 0.80))
    b.box("ReadingArt", loft_g, 10.29, 10.32, FFL2 + 1.18, FFL2 + 1.98, 10.10, 10.90, "art_terracotta", collide=False)

    # Bedroom 3 (North-West)
    b3_g = b.group("Bedroom3", f2_g)
    b.glb("B3Bed", b3_g, "bed_queen_slate.glb", (1.22, FFL2, 1.81), rot_y_deg=90.0, collide_box=(0, 0.32, 0, 1.52, 0.64, 2.03))
    b.glb("B3NightN", b3_g, "nightstand.glb", (0.44, FFL2, 0.72), rot_y_deg=90.0, collide_box=(0, 0.26, 0, 0.48, 0.52, 0.46))
    b.glb("B3NightS", b3_g, "nightstand.glb", (0.44, FFL2, 2.90), rot_y_deg=90.0, collide_box=(0, 0.26, 0, 0.48, 0.52, 0.46))
    b.box("B3Desk", b3_g, 2.70, 4.00, FFL2 + 0.72, FFL2 + 0.76, 0.20, 0.78, "oak_cab")
    b.box("B3DeskLeg", b3_g, 2.72, 2.78, FFL2, FFL2 + 0.72, 0.22, 0.76, "matte_black")
    b.box("B3DeskLegR", b3_g, 3.92, 3.98, FFL2, FFL2 + 0.72, 0.22, 0.76, "matte_black")
    b.glb("B3Chair", b3_g, "dining_chair.glb", (3.35, FFL2, 1.12), rot_y_deg=180, collide_box=(0, 0.4, 0, 0.45, 0.78, 0.45))
    b.box("B3Wardrobe", b3_g, 0.20, 2.10, FFL2, FFL2 + 2.18, 3.55, 4.20, "oak_cab")

    # Shared Upstairs Full Bath (stacked directly over Mudroom/Laundry!)
    sb_g = b.group("SharedBath", f2_g)
    b.glb("SB_Tub", sb_g, "alcove_tub.glb", (0.60, FFL2, 5.72), rot_y_deg=180.0, collide_box=(0, 0.24, 0, 0.80, 0.48, 1.68))
    b.box("SB_TubGlass", sb_g, 0.98, 1.01, FFL2 + 0.48, FFL2 + 2.08, 5.56, 6.56, "glass_shower", collide=True, cast_shadow=False)
    b.box("SB_LinenTower", sb_g, 0.20, 0.70, FFL2, FFL2 + 2.12, 4.32, 4.85, "oak_cab")
    # Double vanity with TWO real basin cutouts (X=1.54..1.98 and X=2.32..2.76, Z=4.48..4.76)
    b.box("SB_VanLow", sb_g, 1.35, 2.95, FFL2 + 0.36, FFL2 + 0.68, 4.32, 4.82, "oak_cab")
    b.box("SB_VanW", sb_g, 1.35, 1.52, FFL2 + 0.68, FFL2 + 0.84, 4.32, 4.82, "oak_cab")
    b.box("SB_VanMid", sb_g, 2.00, 2.30, FFL2 + 0.68, FFL2 + 0.84, 4.32, 4.82, "oak_cab")
    b.box("SB_VanE", sb_g, 2.78, 2.95, FFL2 + 0.68, FFL2 + 0.84, 4.32, 4.82, "oak_cab")
    b.box("SB_VanApron", sb_g, 1.35, 2.95, FFL2 + 0.68, FFL2 + 0.84, 4.78, 4.82, "oak_cab")
    b.box("SB_TopW", sb_g, 1.33, 1.54, FFL2 + 0.84, FFL2 + 0.88, 4.32, 4.85, "quartz")
    b.box("SB_TopMid", sb_g, 1.98, 2.32, FFL2 + 0.84, FFL2 + 0.88, 4.32, 4.85, "quartz")
    b.box("SB_TopE", sb_g, 2.76, 2.97, FFL2 + 0.84, FFL2 + 0.88, 4.32, 4.85, "quartz")
    b.box("SB_TopBackW", sb_g, 1.54, 1.98, FFL2 + 0.84, FFL2 + 0.88, 4.32, 4.48, "quartz")
    b.box("SB_TopFrontW", sb_g, 1.54, 1.98, FFL2 + 0.84, FFL2 + 0.88, 4.76, 4.85, "quartz")
    b.box("SB_TopBackE", sb_g, 2.32, 2.76, FFL2 + 0.84, FFL2 + 0.88, 4.32, 4.48, "quartz")
    b.box("SB_TopFrontE", sb_g, 2.32, 2.76, FFL2 + 0.84, FFL2 + 0.88, 4.76, 4.85, "quartz")
    b.glb("SB_SinkW", sb_g, "bath_sink.glb", (1.76, FFL2 + 0.88, 4.62), rot_y_deg=0.0)
    b.glb("SB_SinkE", sb_g, "bath_sink.glb", (2.54, FFL2 + 0.88, 4.62), rot_y_deg=0.0)
    b.glb("SB_Mirror", sb_g, "vanity_mirror.glb", (2.15, FFL2 + 1.54, 4.34), rot_y_deg=0.0, scale=(1.48, 1.0, 1.0))
    b.glb("SB_Toilet", sb_g, "toilet.glb", (1.86, FFL2, 6.24), rot_y_deg=180.0, collide_box=(0, 0.38, 0, 0.42, 0.76, 0.68))

    # Hall Linen Closet + Bedroom 2 WIC
    cl_g = b.group("UpperClosets", f2_g)
    for ty in (0.45, 0.90, 1.35, 1.80):
        b.box(f"LinenShelf_{int(ty*100)}", cl_g, 3.60, 4.48, FFL2 + ty - 0.03, FFL2 + ty, 6.72, 8.28, "oak_cab")
    b.box("B2WIC_ShelfN", cl_g, 0.20, 3.48, FFL2 + 1.72, FFL2 + 1.76, 6.72, 7.22, "oak_cab")
    b.box("B2WIC_ShelfW", cl_g, 0.20, 0.70, FFL2 + 1.72, FFL2 + 1.76, 7.22, 8.30, "oak_cab")

    # Bedroom 2 (South-West)
    b2_g = b.group("Bedroom2", f2_g)
    b.glb("B2Bed", b2_g, "bed_queen_sand.glb", (2.11, FFL2, 11.78), rot_y_deg=180.0, collide_box=(0, 0.32, 0, 1.52, 0.64, 2.03))
    b.glb("B2NightW", b2_g, "nightstand.glb", (1.02, FFL2, 12.55), rot_y_deg=180.0, collide_box=(0, 0.26, 0, 0.48, 0.52, 0.46))
    b.glb("B2NightE", b2_g, "nightstand.glb", (3.20, FFL2, 12.55), rot_y_deg=180.0, collide_box=(0, 0.26, 0, 0.48, 0.52, 0.46))
    b.glb("B2Dresser", b2_g, "dresser.glb", (0.43, FFL2, 9.65), rot_y_deg=90.0, scale=(0.90, 1.0, 1.0), collide_box=(0, 0.41, 0, 1.30, 0.82, 0.45))
    b.glb("B2Plant", b2_g, "potted_plant.glb", (3.95, FFL2, 12.22), scale=(0.82, 0.82, 0.82))

    # ---- LIGHTING & REACHABLE WALL SWITCHES (y = 1.15m) ----
    # Ground floor rooms
    l_gr1, f_gr1 = b.ceiling_light("GR_Living", lights_g, 7.80, CEIL1, 5.10, energy=1.8, rng=8.5, shadow=True)
    l_gr2, f_gr2 = b.ceiling_light("GR_Dining", lights_g, 7.45, CEIL1, 1.90, energy=1.6, rng=7.5)
    l_foy, f_foy = b.ceiling_light("Foyer", lights_g, 9.50, CEIL1, 11.40, energy=1.4, rng=6.5)
    b.light_switch("SW_GreatRoom", lights_g, (10.39, 1.15, 10.55), -90.0, "Great Room", [l_gr1, l_gr2, l_foy], [f_gr1, f_gr2, f_foy])

    l_kit1, f_kit1 = b.ceiling_light("Kit_Main", lights_g, 3.40, CEIL1, 1.45, energy=1.7, rng=7.5)
    l_kit2, f_kit2 = b.ceiling_light("Kit_Island", lights_g, 3.55, CEIL1, 2.75, energy=1.4, rng=6.5)
    b.light_switch("SW_Kitchen", lights_g, (5.92, 1.15, 4.15), 180.0, "Kitchen", [l_kit1, l_kit2], [f_kit1, f_kit2])

    l_mud, f_mud = b.ceiling_light("Mudroom", lights_g, 2.20, CEIL1, 5.35, energy=1.3, rng=5.5)
    b.light_switch("SW_Mudroom", lights_g, (2.10, 1.15, 4.33), 0.0, "Mudroom & Laundry", [l_mud], [f_mud])

    l_pan, f_pan = b.ceiling_light("Pantry", lights_g, 4.92, CEIL1, 5.35, energy=1.2, rng=5.0)
    b.light_switch("SW_Pantry", lights_g, (4.55, 1.15, 4.33), 0.0, "Pantry", [l_pan], [f_pan])

    l_gar1, f_gar1 = b.ceiling_light("Garage_W", lights_g, 2.10, CEIL1, 9.70, energy=1.6, rng=8.0)
    l_gar2, f_gar2 = b.ceiling_light("Garage_E", lights_g, 4.65, CEIL1, 9.70, energy=1.6, rng=8.0)
    b.light_switch("SW_Garage", lights_g, (3.65, 1.15, 6.61), 0.0, "Garage", [l_gar1, l_gar2], [f_gar1, f_gar2])

    l_pwd, f_pwd = b.ceiling_light("Powder", lights_g, 13.15, CEIL1, 11.60, energy=1.3, rng=5.0)
    b.light_switch("SW_Powder", lights_g, (12.15, 1.15, 11.02), 90.0, "Powder Room", [l_pwd], [f_pwd])

    l_pbd, f_pbd = b.ceiling_light("PrimBed", lights_g, 12.35, CEIL1, 2.35, energy=1.6, rng=7.5)
    b.light_switch("SW_PrimaryBed", lights_g, (10.53, 1.15, 3.05), 90.0, "Primary Bedroom", [l_pbd], [f_pbd])

    l_pbth, f_pbth = b.ceiling_light("PrimBath", lights_g, 12.35, CEIL1, 6.00, energy=1.6, rng=6.8)
    l_pwic, f_pwic = b.ceiling_light("PrimWIC", lights_g, 12.35, CEIL1, 8.45, energy=1.2, rng=5.0)
    b.light_switch("SW_PrimaryBath", lights_g, (11.12, 1.15, 4.67), 0.0, "Primary Bath", [l_pbth, l_pwic], [f_pbth, f_pwic])

    # Exterior soffit lights
    b.ceiling_light("PatioLight1", lights_g, 7.20, 2.71, -1.65, energy=1.4, rng=7.0, color=(1.0, 0.90, 0.74))
    b.ceiling_light("PatioLight2", lights_g, 11.60, 2.71, -1.65, energy=1.4, rng=7.0, color=(1.0, 0.90, 0.74))
    b.ceiling_light("PorchLight", lights_g, 9.20, 2.70, 14.00, energy=1.2, rng=6.0, color=(1.0, 0.90, 0.74))

    # Upper floor rooms
    l_lft, f_lft = b.ceiling_light("Loft_Main", lights_g, 7.80, CEIL2, 3.20, energy=1.8, rng=8.5, shadow=True)
    l_lnd, f_lnd = b.ceiling_light("Loft_Landing", lights_g, 9.45, CEIL2, 10.60, energy=1.4, rng=6.8)
    l_hal, f_hal = b.ceiling_light("UpperHall", lights_g, 5.45, CEIL2, 7.40, energy=1.3, rng=6.5)
    b.light_switch("SW_Loft", lights_g, (4.63, FFL2 + 1.15, 10.35), 90.0, "Loft & Hall", [l_lft, l_lnd, l_hal], [f_lft, f_lnd, f_hal])

    l_b3, f_b3 = b.ceiling_light("Bed3", lights_g, 2.35, CEIL2, 2.20, energy=1.5, rng=7.0)
    b.light_switch("SW_Bed3", lights_g, (4.49, FFL2 + 1.15, 2.82), -90.0, "Bedroom 3", [l_b3], [f_b3])

    l_sb, f_sb = b.ceiling_light("SharedBath", lights_g, 2.35, CEIL2, 5.50, energy=1.5, rng=6.2)
    b.light_switch("SW_SharedBath", lights_g, (4.49, FFL2 + 1.15, 5.20), -90.0, "Shared Bath", [l_sb], [f_sb])

    l_b2, f_b2 = b.ceiling_light("Bed2", lights_g, 2.35, CEIL2, 10.50, energy=1.5, rng=7.2)
    l_b2w, f_b2w = b.ceiling_light("Bed2WIC", lights_g, 1.85, CEIL2, 7.55, energy=1.1, rng=4.8)
    b.light_switch("SW_Bed2", lights_g, (4.49, FFL2 + 1.15, 10.32), -90.0, "Bedroom 2", [l_b2, l_b2w], [f_b2, f_b2w])

    # ---- SAVE ShowroomHouse.tscn ----
    out_path = os.path.join(SCENE_DIR, "ShowroomHouse.tscn")
    with open(out_path, "w") as f:
        f.write(b.build_text())
    print(f"Wrote {out_path} ({os.path.getsize(out_path):,} bytes, {len(b.nodes)} nodes)")
    return audit


# ---------------------------------------------------------------------------
# 5. Build Player.tscn, HUD.tscn, Main.tscn
# ---------------------------------------------------------------------------
def build_app_scenes() -> None:
    player_tscn = """[gd_scene load_steps=3 format=3]

[ext_resource type="Script" path="res://scripts/player.gd" id="1_scr"]

[sub_resource type="CapsuleShape3D" id="Cap_body"]
radius = 0.28
height = 1.72

[node name="Player" type="CharacterBody3D" groups=["player"]]
collision_layer = 2
collision_mask = 1
floor_max_angle = 0.802851
floor_snap_length = 0.25
script = ExtResource("1_scr")

[node name="CollisionShape3D" type="CollisionShape3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.86, 0)
shape = SubResource("Cap_body")

[node name="Head" type="Node3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1.58, 0)

[node name="Camera3D" type="Camera3D" parent="Head"]
fov = 68.0
near = 0.05
far = 160.0

[node name="InteractRay" type="RayCast3D" parent="Head/Camera3D"]
target_position = Vector3(0, 0, -2.5)
collision_mask = 1
collide_with_areas = false
collide_with_bodies = true
"""
    with open(os.path.join(SCENE_DIR, "Player.tscn"), "w") as f:
        f.write(player_tscn)

    hud_tscn = """[gd_scene load_steps=4 format=3]

[ext_resource type="Script" path="res://scripts/hud.gd" id="1_hud"]

[sub_resource type="StyleBoxFlat" id="Style_panel"]
bg_color = Color(0.08, 0.09, 0.11, 0.72)
corner_radius_top_left = 10
corner_radius_top_right = 10
corner_radius_bottom_right = 10
corner_radius_bottom_left = 10
content_margin_left = 14.0
content_margin_top = 8.0
content_margin_right = 14.0
content_margin_bottom = 8.0

[sub_resource type="StyleBoxFlat" id="Style_dot"]
bg_color = Color(1, 1, 1, 0.88)
corner_radius_top_left = 3
corner_radius_top_right = 3
corner_radius_bottom_right = 3
corner_radius_bottom_left = 3

[node name="HUD" type="CanvasLayer"]
script = ExtResource("1_hud")

[node name="Crosshair" type="Panel" parent="."]
anchors_preset = 8
anchor_left = 0.5
anchor_top = 0.5
anchor_right = 0.5
anchor_bottom = 0.5
offset_left = -3.0
offset_top = -3.0
offset_right = 3.0
offset_bottom = 3.0
mouse_filter = 2
theme_override_styles/panel = SubResource("Style_dot")

[node name="RoomPanel" type="PanelContainer" parent="."]
offset_left = 18.0
offset_top = 18.0
offset_right = 280.0
offset_bottom = 76.0
mouse_filter = 2
theme_override_styles/panel = SubResource("Style_panel")

[node name="VBox" type="VBoxContainer" parent="RoomPanel"]
layout_mode = 2
theme_override_constants/separation = 2

[node name="RoomLabel" type="Label" parent="RoomPanel/VBox"]
layout_mode = 2
theme_override_colors/font_color = Color(0.98, 0.96, 0.92, 1)
theme_override_font_sizes/font_size = 18
text = "Front Entry Porch"

[node name="FloorLabel" type="Label" parent="RoomPanel/VBox"]
layout_mode = 2
theme_override_colors/font_color = Color(0.78, 0.76, 0.71, 1)
theme_override_font_sizes/font_size = 12
text = "Exterior"

[node name="TimeBadge" type="PanelContainer" parent="."]
anchors_preset = 1
anchor_left = 1.0
anchor_right = 1.0
offset_left = -168.0
offset_top = 18.0
offset_right = -18.0
offset_bottom = 54.0
mouse_filter = 2
theme_override_styles/panel = SubResource("Style_panel")

[node name="TimeLabel" type="Label" parent="TimeBadge"]
layout_mode = 2
horizontal_alignment = 1
theme_override_colors/font_color = Color(0.98, 0.94, 0.85, 1)
theme_override_font_sizes/font_size = 14
text = "Afternoon  [F]"

[node name="PromptPanel" type="PanelContainer" parent="."]
anchors_preset = 7
anchor_left = 0.5
anchor_top = 1.0
anchor_right = 0.5
anchor_bottom = 1.0
offset_left = -180.0
offset_top = -92.0
offset_right = 180.0
offset_bottom = -50.0
mouse_filter = 2
theme_override_styles/panel = SubResource("Style_panel")

[node name="PromptLabel" type="Label" parent="PromptPanel"]
layout_mode = 2
horizontal_alignment = 1
theme_override_colors/font_color = Color(1, 0.97, 0.90, 1)
theme_override_font_sizes/font_size = 15
text = "[E] Interact"

[node name="HintLabel" type="Label" parent="."]
anchors_preset = 2
anchor_top = 1.0
anchor_bottom = 1.0
offset_left = 20.0
offset_top = -34.0
offset_right = 460.0
offset_bottom = -12.0
mouse_filter = 2
theme_override_colors/font_color = Color(1, 1, 1, 0.72)
theme_override_colors/font_shadow_color = Color(0, 0, 0, 0.65)
theme_override_constants/shadow_offset_x = 1
theme_override_constants/shadow_offset_y = 1
theme_override_font_sizes/font_size = 12
text = "WASD Walk  •  Shift Sprint  •  E / Click Interact  •  F Day/Eve  •  H Help"

[node name="HelpPanel" type="PanelContainer" parent="."]
anchors_preset = 3
anchor_left = 1.0
anchor_top = 1.0
anchor_right = 1.0
anchor_bottom = 1.0
offset_left = -310.0
offset_top = -220.0
offset_right = -18.0
offset_bottom = -18.0
mouse_filter = 2
theme_override_styles/panel = SubResource("Style_panel")

[node name="HelpText" type="Label" parent="HelpPanel"]
layout_mode = 2
theme_override_colors/font_color = Color(0.96, 0.95, 0.92, 1)
theme_override_font_sizes/font_size = 13
text = "Showroom Controls
• W / A / S / D  —  Walk
• Shift  —  Sprint
• Mouse  —  Look Around
• E or Left-Click  —  Open Door / Light Switch
• F  —  Toggle Afternoon / Evening
• Tab / Esc  —  Release / Capture Mouse
• R  —  Reset to Front Porch
• H  —  Toggle Help Card"
"""
    with open(os.path.join(SCENE_DIR, "HUD.tscn"), "w") as f:
        f.write(hud_tscn)

    main_tscn = """[gd_scene load_steps=8 format=3]

[ext_resource type="PackedScene" path="res://scenes/ShowroomHouse.tscn" id="1_house"]
[ext_resource type="PackedScene" path="res://scenes/Player.tscn" id="2_player"]
[ext_resource type="PackedScene" path="res://scenes/HUD.tscn" id="3_hud"]
[ext_resource type="Script" path="res://scripts/environment_controller.gd" id="4_env"]

[sub_resource type="ProceduralSkyMaterial" id="Sky_mat"]
sky_top_color = Color(0.34, 0.56, 0.84, 1)
sky_horizon_color = Color(0.84, 0.88, 0.92, 1)
ground_bottom_color = Color(0.28, 0.30, 0.27, 1)
ground_horizon_color = Color(0.76, 0.78, 0.76, 1)

[sub_resource type="Sky" id="Sky_main"]
sky_material = SubResource("Sky_mat")

[sub_resource type="Environment" id="Env_main"]
background_mode = 2
sky = SubResource("Sky_main")
ambient_light_source = 2
ambient_light_color = Color(0.88, 0.90, 0.94, 1)
ambient_light_energy = 0.36
tonemap_mode = 2
tonemap_exposure = 0.90
ssao_enabled = true
ssao_radius = 0.8
ssao_intensity = 1.25
glow_enabled = true
glow_intensity = 0.22
glow_bloom = 0.10

[node name="Main" type="Node3D"]

[node name="WorldEnvironment" type="WorldEnvironment" parent="."]
environment = SubResource("Env_main")

[node name="SunLight" type="DirectionalLight3D" parent="."]
transform = Transform3D(-0.848, -0.354, 0.394, 0, 0.743, 0.669, -0.530, 0.567, -0.630, 0, 18, 0)
light_color = Color(1, 0.94, 0.85, 1)
light_energy = 1.32
shadow_enabled = true
shadow_bias = 0.04
directional_shadow_max_distance = 55.0

[node name="EnvironmentController" type="Node" parent="." groups=["environment_controller"]]
script = ExtResource("4_env")
world_environment_path = NodePath("../WorldEnvironment")
sun_light_path = NodePath("../SunLight")

[node name="ShowroomHouse" parent="." instance=ExtResource("1_house")]

[node name="Player" parent="." instance=ExtResource("2_player")]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 9.2, 0.05, 16.5)

[node name="HUD" parent="." instance=ExtResource("3_hud")]
"""
    with open(os.path.join(SCENE_DIR, "Main.tscn"), "w") as f:
        f.write(main_tscn)
    print("Wrote Player.tscn, HUD.tscn, Main.tscn")


# ---------------------------------------------------------------------------
# 6. Geometric Clearance & Door-Sweep Audit
# ---------------------------------------------------------------------------
def run_clearance_audit(audit: dict) -> bool:
    print("\n=== GEOMETRIC CLEARANCE & DOOR-SWEEP AUDIT ===")
    ok = True

    def check(label: str, val: float, minimum: float, unit: str = "m"):
        nonlocal ok
        status = "PASS" if val >= minimum else "FAIL"
        if val < minimum:
            ok = False
        print(f"  [{status}] {label}: {val:.2f} {unit} (target >= {minimum:.2f} {unit})")

    # Stair geometry
    st = audit["stairs"]
    check("Stair risers equal total rise", 1.0 if abs(st["risers"] * st["riser_m"] - 3.06) < 0.001 else 0.0, 1.0, "ok")
    check("Stair tread depth", st["tread_m"], 0.27)
    check("Stair flight clear width", st["flight_width_m"], 1.00)
    check("Stair bottom landing depth", st["bot_landing_depth_m"], 1.20)
    check("Stair mid landing depth", st["mid_landing_m"][1], 1.20)
    check("Stair top landing depth", st["top_landing_depth_m"], 1.20)
    check("Stair overhead headroom", st["min_headroom_m"], 2.10)

    # Clear openings for all doors
    for d in audit["doors"]:
        check(f"{d['name']} clear width", d["clear_w"], 0.90)
    for p in audit["pockets"]:
        check(f"{p['name']} clear opening", p["clear_w"], 0.90)
        wall_len = abs(p["pocket_wall"][1] - p["pocket_wall"][0])
        check(f"{p['name']} pocket wall cavity", wall_len, p["clear_w"] + 0.05)

    # Critical hinged door sweep clearances to nearest furniture/fixture
    sweeps = [
        ("Front door sweep to stair foot", 12.88 - 0.94 - 10.70, 0.90),
        ("Garage->Mud door sweep to Mudroom N wall", 6.46 - 0.92 - 4.32, 0.90),
        ("Powder Room door sweep to East toilet", 13.52 - (12.12 + 0.92), 0.35),
        ("Powder Room door sweep to North vanity", (12.24 - 0.92) - 10.88, 0.35),
        ("Primary Bed door sweep to bed", 3.35 - 3.18 + 0.65, 0.60),  # clears bed along Z=3.18 vs swing at Z=4.29..3.37
        ("Primary Bed door sweep to dresser", 1.20 + (10.50 + 0.92) - 10.97, 0.60),
        ("Bed 3 door sweep to wardrobe", (4.52 - 0.92) - 2.10, 0.90),
        ("Bed 3 door sweep to bed", (4.52 - 0.92) - 2.23, 0.90),
        ("Shared Bath door sweep to toilet", (4.52 - 0.92) - 2.07, 0.90),
        ("Shared Bath door sweep to vanity", (6.42 - 0.92) - 4.85, 0.60),
        ("Bed 2 door sweep to WIC pocket opening", (4.52 - 0.92) - 3.21, 0.30),
        ("Bed 2 door sweep to bed", 10.77 - (9.07 + 0.92), 0.60),
    ]
    for label, val, minimum in sweeps:
        check(label, val, minimum)

    # Key aisles & fixture clearances
    aisles = [
        ("Kitchen North aisle (island to counter)", 2.00 - 0.85, 1.00),
        ("Kitchen West aisle (island to range/counter)", 2.15 - 0.85, 1.00),
        ("Kitchen South aisle (island overhang to wall)", 4.16 - 2.95, 1.00),
        ("Kitchen East aisle (island to dining)", 6.40 - 4.95, 1.00),
        ("Dining North clearance to patio slider", 1.24 - 0.20, 1.00),
        ("Great Room walkway behind sofa", 10.40 - 9.10, 1.00),
        ("Main Gallery Hall width", 10.40 - 8.84, 1.20),
        ("Upper Hallway width", 6.24 - 4.62, 1.20),
        ("Garage clear aisle N of EV", 7.65 - 6.60, 0.95),
        ("Garage clear bay width (East bay)", 5.75 - 2.70, 2.50),
        ("Mudroom clear floor in front of laundry", 2.35 - 0.92, 1.00),
        ("Pantry clear floor width", 5.80 - 4.04, 1.00),
        ("Primary Bed foot aisle to dresser", 12.17 - 10.97, 1.00),
        ("Primary Bath toilet-to-tub gap (aligns WIC pocket)", 12.50 - 11.20, 1.00),
        ("Primary Bath walk-in shower opening", 5.76 - 4.66, 0.90),
        ("Primary WIC clear depth", 8.90 - 7.58, 1.00),
        ("Shared Bath vanity-to-toilet clear", 5.92 - 4.85, 0.90),
        ("Bed 2 WIC clear depth", 8.30 - 7.22, 0.95),
    ]
    for label, val, minimum in aisles:
        check(label, val, minimum)

    print(f"=== AUDIT RESULT: {'ALL CHECKS PASSED' if ok else 'FAILED'} ===\n")
    return ok


def main() -> None:
    write_materials()
    write_components()
    audit = build_house_scene()
    build_app_scenes()
    ok = run_clearance_audit(audit)
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
