#!/usr/bin/env python3
"""Pure-stdlib glTF 2.0 (.glb) hero furniture & fixture generator for Warm Contemporary Showroom."""

import json
import math
import os
import struct

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "models")


def vec_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def vec_cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def vec_norm(a):
    l = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    if l < 1e-9:
        return (0.0, 1.0, 0.0)
    return (a[0] / l, a[1] / l, a[2] / l)


class MeshBuilder:
    def __init__(self, material_name: str):
        self.material_name = material_name
        self.positions = []
        self.normals = []
        self.uvs = []
        self.indices = []

    def add_vert(self, p, n, uv=(0.0, 0.0)) -> int:
        idx = len(self.positions)
        self.positions.append((float(p[0]), float(p[1]), float(p[2])))
        nn = vec_norm(n)
        self.normals.append((float(nn[0]), float(nn[1]), float(nn[2])))
        self.uvs.append((float(uv[0]), float(uv[1])))
        return idx

    def add_tri(self, i0: int, i1: int, i2: int) -> None:
        self.indices.extend((i0, i1, i2))

    def add_quad(self, p0, p1, p2, p3, n=None, uv_scale=1.0) -> None:
        if n is None:
            n = vec_cross(vec_sub(p1, p0), vec_sub(p2, p0))
        i0 = self.add_vert(p0, n, (0.0, 0.0))
        i1 = self.add_vert(p1, n, (uv_scale, 0.0))
        i2 = self.add_vert(p2, n, (uv_scale, uv_scale))
        i3 = self.add_vert(p3, n, (0.0, uv_scale))
        self.add_tri(i0, i1, i2)
        self.add_tri(i0, i2, i3)

    def add_box(self, cx, cy, cz, sx, sy, sz, bevel=0.0) -> None:
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        if bevel > 0.0 and bevel < min(hx, hy, hz) * 0.8:
            # Slightly chamfered box approximated via inset cap faces for soft highlights
            self._add_rounded_box(cx, cy, cz, sx, sy, sz, bevel)
            return
        x0, x1 = cx - hx, cx + hx
        y0, y1 = cy - hy, cy + hy
        z0, z1 = cz - hz, cz + hz
        # +Z, -Z, +X, -X, +Y, -Y (CCW outward)
        self.add_quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, 1))
        self.add_quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (0, 0, -1))
        self.add_quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (1, 0, 0))
        self.add_quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (-1, 0, 0))
        self.add_quad((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), (0, 1, 0))
        self.add_quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (0, -1, 0))

    def _add_rounded_box(self, cx, cy, cz, sx, sy, sz, r) -> None:
        # Smooth superellipsoid-like rounded cushion box (compact & great highlights)
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        ix, iy, iz = max(hx - r, 0.001), max(hy - r, 0.001), max(hz - r, 0.001)
        u_steps = 16
        v_steps = 10
        base = len(self.positions)
        for iv in range(v_steps + 1):
            phi = -math.pi * 0.5 + math.pi * (iv / v_steps)
            cp, sp = math.cos(phi), math.sin(phi)
            for iu in range(u_steps + 1):
                theta = math.tau * (iu / u_steps)
                ct, st = math.cos(theta), math.sin(theta)
                nx, ny, nz = cp * ct, sp, cp * st
                px = cx + math.copysign(ix, nx) * (abs(nx) ** 0.35) + nx * r * 0.85
                py = cy + math.copysign(iy, ny) * (abs(ny) ** 0.35) + ny * r * 0.85
                pz = cz + math.copysign(iz, nz) * (abs(nz) ** 0.35) + nz * r * 0.85
                # Blend toward box extent tightly while keeping smooth rounded normals
                px = max(cx - hx, min(cx + hx, px))
                py = max(cy - hy, min(cy + hy, py))
                pz = max(cz - hz, min(cz + hz, pz))
                # Soften normal based on direction from inner core
                ex = px - max(cx - ix, min(cx + ix, px))
                ey = py - max(cy - iy, min(cy + iy, py))
                ez = pz - max(cz - iz, min(cz + iz, pz))
                norm = (ex, ey, ez) if (ex * ex + ey * ey + ez * ez) > 1e-8 else (nx, ny, nz)
                self.add_vert((px, py, pz), norm, (iu / u_steps, iv / v_steps))
        stride = u_steps + 1
        for iv in range(v_steps):
            for iu in range(u_steps):
                a = base + iv * stride + iu
                b = a + 1
                c = a + stride + 1
                d = a + stride
                self.add_tri(a, c, b)
                self.add_tri(a, d, c)

    def add_cylinder(self, cx, y0, cz, r_bot, r_top, height, segs=20, caps=True) -> None:
        base = len(self.positions)
        slope = (r_bot - r_top) / max(height, 1e-5)
        for ring, (y, rad) in enumerate(((y0, r_bot), (y0 + height, r_top))):
            for i in range(segs + 1):
                a = math.tau * (i / segs)
                ca, sa = math.cos(a), math.sin(a)
                self.add_vert((cx + ca * rad, y, cz + sa * rad), (ca, slope, sa), (i / segs, float(ring)))
        stride = segs + 1
        for i in range(segs):
            a = base + i
            b = a + 1
            c = a + stride + 1
            d = a + stride
            self.add_tri(a, c, b)
            self.add_tri(a, d, c)
        if caps:
            if r_top > 1e-4:
                tc = self.add_vert((cx, y0 + height, cz), (0, 1, 0), (0.5, 0.5))
                ring_base = len(self.positions)
                for i in range(segs + 1):
                    a = math.tau * (i / segs)
                    ca, sa = math.cos(a), math.sin(a)
                    self.add_vert((cx + ca * r_top, y0 + height, cz + sa * r_top), (0, 1, 0), (0.5 + 0.5 * ca, 0.5 + 0.5 * sa))
                for i in range(segs):
                    self.add_tri(tc, ring_base + i + 1, ring_base + i)
            if r_bot > 1e-4:
                bc = self.add_vert((cx, y0, cz), (0, -1, 0), (0.5, 0.5))
                ring_base = len(self.positions)
                for i in range(segs + 1):
                    a = math.tau * (i / segs)
                    ca, sa = math.cos(a), math.sin(a)
                    self.add_vert((cx + ca * r_bot, y0, cz + sa * r_bot), (0, -1, 0), (0.5 + 0.5 * ca, 0.5 + 0.5 * sa))
                for i in range(segs):
                    self.add_tri(bc, ring_base + i, ring_base + i + 1)

    def add_sphere(self, cx, cy, cz, rx, ry=None, rz=None, u_segs=18, v_segs=12) -> None:
        if ry is None:
            ry = rx
        if rz is None:
            rz = rx
        base = len(self.positions)
        for iv in range(v_segs + 1):
            phi = -math.pi * 0.5 + math.pi * (iv / v_segs)
            cp, sp = math.cos(phi), math.sin(phi)
            for iu in range(u_segs + 1):
                theta = math.tau * (iu / u_segs)
                ct, st = math.cos(theta), math.sin(theta)
                nx, ny, nz = cp * ct, sp, cp * st
                self.add_vert((cx + nx * rx, cy + ny * ry, cz + nz * rz), (nx / rx, ny / ry, nz / rz), (iu / u_segs, iv / v_segs))
        stride = u_segs + 1
        for iv in range(v_segs):
            for iu in range(u_segs):
                a = base + iv * stride + iu
                b = a + 1
                c = a + stride + 1
                d = a + stride
                self.add_tri(a, c, b)
                self.add_tri(a, d, c)

    def add_tube(self, points, radius, segs=12, closed_caps=True) -> None:
        rings = []
        n_pts = len(points)
        prev_up = (0.0, 0.0, 1.0)
        for idx, p in enumerate(points):
            if idx == 0:
                t = vec_norm(vec_sub(points[1], points[0]))
            elif idx == n_pts - 1:
                t = vec_norm(vec_sub(points[-1], points[-2]))
            else:
                t = vec_norm(vec_sub(points[idx + 1], points[idx - 1]))
            side = vec_cross(t, prev_up)
            if side[0] ** 2 + side[1] ** 2 + side[2] ** 2 < 1e-6:
                alt = (1.0, 0.0, 0.0) if abs(t[0]) < 0.8 else (0.0, 1.0, 0.0)
                side = vec_cross(t, alt)
            side = vec_norm(side)
            up = vec_norm(vec_cross(side, t))
            prev_up = up
            base = len(self.positions)
            for s in range(segs + 1):
                a = math.tau * (s / segs)
                ca, sa = math.cos(a), math.sin(a)
                n = (side[0] * ca + up[0] * sa, side[1] * ca + up[1] * sa, side[2] * ca + up[2] * sa)
                vp = (p[0] + n[0] * radius, p[1] + n[1] * radius, p[2] + n[2] * radius)
                self.add_vert(vp, n, (s / segs, idx / max(1, n_pts - 1)))
            rings.append(base)
        for idx in range(n_pts - 1):
            r0, r1 = rings[idx], rings[idx + 1]
            for s in range(segs):
                a, b = r0 + s, r0 + s + 1
                c, d = r1 + s + 1, r1 + s
                self.add_tri(a, b, c)
                self.add_tri(a, c, d)
        if closed_caps and n_pts >= 2:
            # Cap start and end
            p0 = points[0]
            t0 = vec_norm(vec_sub(points[0], points[1]))
            c0 = self.add_vert(p0, t0, (0.5, 0.5))
            r0 = rings[0]
            for s in range(segs):
                self.add_tri(c0, r0 + s + 1, r0 + s)
            p1 = points[-1]
            t1 = vec_norm(vec_sub(points[-1], points[-2]))
            c1 = self.add_vert(p1, t1, (0.5, 0.5))
            r1 = rings[-1]
            for s in range(segs):
                self.add_tri(c1, r1 + s, r1 + s + 1)

    def add_lathe_oval(self, rx_fn, rz_fn, y_vals, segs=32, inner=False) -> None:
        # Superellipse wall profile swept around Y
        rings = []
        for yi, y in enumerate(y_vals):
            rx = rx_fn(yi)
            rz = rz_fn(yi)
            base = len(self.positions)
            for s in range(segs + 1):
                a = math.tau * (s / segs)
                ca, sa = math.cos(a), math.sin(a)
                px = math.copysign(abs(ca) ** 0.85, ca) * rx
                pz = math.copysign(abs(sa) ** 0.85, sa) * rz
                nx = ca / max(rx, 0.01)
                nz = sa / max(rz, 0.01)
                if inner:
                    nx, nz = -nx, -nz
                self.add_vert((px, y, pz), (nx, 0.0, nz), (s / segs, yi / max(1, len(y_vals) - 1)))
            rings.append(base)
        for yi in range(len(rings) - 1):
            r0, r1 = rings[yi], rings[yi + 1]
            for s in range(segs):
                a, b = r0 + s, r0 + s + 1
                c, d = r1 + s + 1, r1 + s
                if inner:
                    self.add_tri(a, b, c)
                    self.add_tri(a, c, d)
                else:
                    self.add_tri(a, c, b)
                    self.add_tri(a, d, c)


def write_glb(path: str, builders: list, materials: dict) -> None:
    buf = bytearray()
    buffer_views = []
    accessors = []
    mat_names = list(materials.keys())
    mat_index = {name: i for i, name in enumerate(mat_names)}

    def pad4():
        while len(buf) % 4 != 0:
            buf.append(0)

    def push_accessor(data_bytes: bytes, comp_type: int, acc_type: str, count: int, target: int, mins=None, maxs=None) -> int:
        pad4()
        offset = len(buf)
        buf.extend(data_bytes)
        bv_idx = len(buffer_views)
        buffer_views.append({
            "buffer": 0,
            "byteOffset": offset,
            "byteLength": len(data_bytes),
            "target": target,
        })
        acc = {
            "bufferView": bv_idx,
            "componentType": comp_type,
            "count": count,
            "type": acc_type,
        }
        if mins is not None:
            acc["min"] = mins
        if maxs is not None:
            acc["max"] = maxs
        idx = len(accessors)
        accessors.append(acc)
        return idx

    primitives = []
    for mb in builders:
        if not mb.indices:
            continue
        pos_b = struct.pack(f"<{len(mb.positions) * 3}f", *[c for p in mb.positions for c in p])
        norm_b = struct.pack(f"<{len(mb.normals) * 3}f", *[c for n in mb.normals for c in n])
        uv_b = struct.pack(f"<{len(mb.uvs) * 2}f", *[c for t in mb.uvs for c in t])
        idx_b = struct.pack(f"<{len(mb.indices)}H", *mb.indices)
        mins = [min(p[i] for p in mb.positions) for i in range(3)]
        maxs = [max(p[i] for p in mb.positions) for i in range(3)]

        pos_acc = push_accessor(pos_b, 5126, "VEC3", len(mb.positions), 34962, mins, maxs)
        norm_acc = push_accessor(norm_b, 5126, "VEC3", len(mb.normals), 34962)
        uv_acc = push_accessor(uv_b, 5126, "VEC2", len(mb.uvs), 34962)
        idx_acc = push_accessor(idx_b, 5123, "SCALAR", len(mb.indices), 34963)
        primitives.append({
            "attributes": {"POSITION": pos_acc, "NORMAL": norm_acc, "TEXCOORD_0": uv_acc},
            "indices": idx_acc,
            "material": mat_index[mb.material_name],
        })

    pad4()
    gltf_mats = []
    for name in mat_names:
        m = materials[name]
        gm = {
            "name": name,
            "pbrMetallicRoughness": {
                "baseColorFactor": m["color"],
                "metallicFactor": m.get("metallic", 0.0),
                "roughnessFactor": m.get("roughness", 0.5),
            },
        }
        if "emissive" in m:
            gm["emissiveFactor"] = m["emissive"]
        if m.get("doubleSided"):
            gm["doubleSided"] = True
        gltf_mats.append(gm)

    gltf = {
        "asset": {"version": "2.0", "generator": "exp_showroom_explorer python glb generator"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": os.path.splitext(os.path.basename(path))[0]}],
        "meshes": [{"name": "Mesh", "primitives": primitives}],
        "materials": gltf_mats,
        "buffers": [{"byteLength": len(buf)}],
        "bufferViews": buffer_views,
        "accessors": accessors,
    }
    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(buf)
    header = struct.pack("<III", 0x46546C67, 2, total_len)
    c0 = struct.pack("<II", len(json_bytes), 0x4E4F534A) + json_bytes
    c1 = struct.pack("<II", len(buf), 0x004E4942) + bytes(buf)
    with open(path, "wb") as f:
        f.write(header + c0 + c1)
    print(f"Generated {os.path.basename(path)} ({total_len:,} bytes)")


MATS = {
    "porcelain": {"color": [0.95, 0.94, 0.92, 1.0], "metallic": 0.0, "roughness": 0.14, "doubleSided": True},
    "matte_black": {"color": [0.10, 0.11, 0.12, 1.0], "metallic": 0.55, "roughness": 0.36},
    "chrome": {"color": [0.85, 0.86, 0.88, 1.0], "metallic": 0.92, "roughness": 0.15},
    "oak": {"color": [0.76, 0.62, 0.45, 1.0], "metallic": 0.0, "roughness": 0.48},
    "boucle": {"color": [0.88, 0.85, 0.80, 1.0], "metallic": 0.0, "roughness": 0.86},
    "cushion_warm": {"color": [0.78, 0.72, 0.63, 1.0], "metallic": 0.0, "roughness": 0.88},
    "terracotta": {"color": [0.72, 0.49, 0.37, 1.0], "metallic": 0.0, "roughness": 0.78},
    "ceramic": {"color": [0.87, 0.84, 0.79, 1.0], "metallic": 0.0, "roughness": 0.55},
    "soil": {"color": [0.22, 0.16, 0.11, 1.0], "metallic": 0.0, "roughness": 0.95},
    "leaf": {"color": [0.24, 0.39, 0.22, 1.0], "metallic": 0.0, "roughness": 0.58, "doubleSided": True},
    "stem": {"color": [0.34, 0.25, 0.16, 1.0], "metallic": 0.0, "roughness": 0.82},
    "warm_glass": {"color": [1.0, 0.95, 0.84, 1.0], "metallic": 0.0, "roughness": 0.18, "emissive": [0.95, 0.82, 0.58]},
    "ev_paint": {"color": [0.24, 0.27, 0.31, 1.0], "metallic": 0.62, "roughness": 0.22},
    "ev_glass": {"color": [0.08, 0.11, 0.14, 1.0], "metallic": 0.15, "roughness": 0.08},
    "tire": {"color": [0.11, 0.11, 0.12, 1.0], "metallic": 0.0, "roughness": 0.82},
    "alloy": {"color": [0.74, 0.76, 0.79, 1.0], "metallic": 0.88, "roughness": 0.22},
    "headlight": {"color": [0.96, 0.98, 1.0, 1.0], "metallic": 0.0, "roughness": 0.1, "emissive": [0.85, 0.9, 1.0]},
    "taillight": {"color": [0.85, 0.12, 0.12, 1.0], "metallic": 0.0, "roughness": 0.15, "emissive": [0.85, 0.1, 0.1]},
}


def build_soaking_tub():
    # 1.62m along X, 0.76m along Z, 0.58m tall
    tub = MeshBuilder("porcelain")
    metal = MeshBuilder("matte_black")
    ys = [0.0, 0.08, 0.26, 0.46, 0.57]
    outer_rx = [0.64, 0.70, 0.76, 0.80, 0.81]
    outer_rz = [0.28, 0.32, 0.35, 0.37, 0.38]
    inner_rx = [0.58, 0.63, 0.69, 0.73, 0.74]
    inner_rz = [0.22, 0.26, 0.29, 0.31, 0.32]
    tub.add_lathe_oval(lambda i: outer_rx[i], lambda i: outer_rz[i], ys, segs=36, inner=False)
    tub.add_lathe_oval(lambda i: inner_rx[i], lambda i: inner_rz[i], [0.09, 0.16, 0.30, 0.46, 0.57], segs=36, inner=True)
    # Top rim ring
    segs = 36
    for s in range(segs):
        a0 = math.tau * (s / segs)
        a1 = math.tau * ((s + 1) / segs)
        def pt(a, rx, rz, y):
            ca, sa = math.cos(a), math.sin(a)
            return (math.copysign(abs(ca) ** 0.85, ca) * rx, y, math.copysign(abs(sa) ** 0.85, sa) * rz)
        p0 = pt(a0, 0.81, 0.38, 0.57)
        p1 = pt(a1, 0.81, 0.38, 0.57)
        p2 = pt(a1, 0.74, 0.32, 0.57)
        p3 = pt(a0, 0.74, 0.32, 0.57)
        tub.add_quad(p0, p1, p2, p3, (0, 1, 0))
    # Oval floor inside tub (stays cleanly inside the superellipse shell!)
    segs_f = 36
    fc = tub.add_vert((0.0, 0.09, 0.0), (0, 1, 0), (0.5, 0.5))
    fb = len(tub.positions)
    for s in range(segs_f + 1):
        a = math.tau * (s / segs_f)
        ca, sa = math.cos(a), math.sin(a)
        px = math.copysign(abs(ca) ** 0.85, ca) * 0.57
        pz = math.copysign(abs(sa) ** 0.85, sa) * 0.21
        tub.add_vert((px, 0.09, pz), (0, 1, 0), (0.5 + 0.5 * ca, 0.5 + 0.5 * sa))
    for s in range(segs_f):
        tub.add_tri(fc, fb + s + 1, fb + s)
    # Drain & freestanding floor filler
    metal.add_cylinder(0.0, 0.092, 0.0, 0.035, 0.035, 0.015, segs=16)
    metal.add_cylinder(0.0, 0.0, -0.46, 0.055, 0.045, 0.03, segs=16)
    metal.add_cylinder(0.0, 0.03, -0.46, 0.018, 0.018, 0.82, segs=14)
    metal.add_tube([(0.0, 0.84, -0.46), (0.0, 0.86, -0.35), (0.0, 0.82, -0.24), (0.0, 0.76, -0.22)], 0.014, segs=12)
    write_glb(os.path.join(OUT_DIR, "soaking_tub.glb"), [tub, metal], MATS)


def build_toilet():
    # Modern skirted toilet: back tank at -Z, bowl toward +Z, total ~0.42W x 0.68D x 0.78H
    porc = MeshBuilder("porcelain")
    metal = MeshBuilder("matte_black")
    # Skirted base
    porc.add_box(0.0, 0.20, 0.02, 0.36, 0.40, 0.56, bevel=0.06)
    # Front bowl curve
    porc.add_cylinder(0.0, 0.02, 0.14, 0.18, 0.205, 0.39, segs=24)
    # Seat & closed lid
    porc.add_cylinder(0.0, 0.41, 0.12, 0.20, 0.195, 0.035, segs=24)
    # Tank at -Z
    porc.add_box(0.0, 0.59, -0.22, 0.39, 0.38, 0.21, bevel=0.035)
    # Top flush button
    metal.add_cylinder(0.0, 0.778, -0.22, 0.028, 0.028, 0.012, segs=14)
    write_glb(os.path.join(OUT_DIR, "toilet.glb"), [porc, metal], MATS)


def build_sink_faucet():
    metal = MeshBuilder("matte_black")
    metal.add_cylinder(0.0, 0.0, 0.0, 0.028, 0.024, 0.02, segs=16)
    metal.add_tube([
        (0.0, 0.02, 0.0),
        (0.0, 0.22, 0.0),
        (0.0, 0.30, 0.035),
        (0.0, 0.31, 0.11),
        (0.0, 0.25, 0.16),
        (0.0, 0.20, 0.17),
    ], 0.012, segs=14)
    metal.add_cylinder(0.038, 0.055, 0.0, 0.010, 0.010, 0.02, segs=10)
    metal.add_box(0.058, 0.075, 0.022, 0.014, 0.012, 0.055, bevel=0.004)
    write_glb(os.path.join(OUT_DIR, "sink_faucet.glb"), [metal], MATS)


def build_sofa(filename: str, width: float, depth: float, seats: int):
    oak = MeshBuilder("oak")
    fab = MeshBuilder("boucle")
    acc = MeshBuilder("cushion_warm")
    # Oak plinth & recessed legs
    oak.add_box(0.0, 0.13, 0.0, width - 0.06, 0.05, depth - 0.06, bevel=0.01)
    for sx in (-1, 1):
        for sz in (-1, 1):
            oak.add_cylinder(sx * (width * 0.5 - 0.14), 0.0, sz * (depth * 0.5 - 0.14), 0.028, 0.022, 0.11, segs=12)
    # Base rail
    fab.add_box(0.0, 0.23, 0.0, width, 0.16, depth, bevel=0.03)
    # Backrest (at -Z)
    fab.add_box(0.0, 0.54, -depth * 0.5 + 0.12, width, 0.50, 0.24, bevel=0.05)
    # Armrests
    arm_w = 0.17
    for sx in (-1, 1):
        fab.add_box(sx * (width * 0.5 - arm_w * 0.5), 0.45, 0.02, arm_w, 0.34, depth - 0.04, bevel=0.05)
    # Seat & back cushions
    inner_w = width - arm_w * 2.0 - 0.02
    cw = inner_w / seats
    for i in range(seats):
        cx = -inner_w * 0.5 + cw * (i + 0.5)
        fab.add_box(cx, 0.37, 0.08, cw - 0.02, 0.15, depth - 0.26, bevel=0.045)
        fab.add_box(cx, 0.60, -depth * 0.5 + 0.26, cw - 0.03, 0.36, 0.18, bevel=0.05)
    # Two warm accent throw pillows
    for sx in (-1, 1):
        acc.add_box(sx * (inner_w * 0.5 - 0.18), 0.56, -0.05, 0.30, 0.30, 0.11, bevel=0.04)
    write_glb(os.path.join(OUT_DIR, filename), [oak, fab, acc], MATS)


def build_armchair():
    oak = MeshBuilder("oak")
    fab = MeshBuilder("boucle")
    acc = MeshBuilder("cushion_warm")
    for sx in (-1, 1):
        for sz in (-1, 1):
            oak.add_cylinder(sx * 0.28, 0.0, sz * 0.28, 0.022, 0.028, 0.22, segs=12)
    oak.add_box(0.0, 0.22, 0.0, 0.68, 0.045, 0.68, bevel=0.01)
    fab.add_box(0.0, 0.34, 0.04, 0.72, 0.18, 0.64, bevel=0.05)
    fab.add_box(0.0, 0.58, -0.26, 0.72, 0.44, 0.18, bevel=0.055)
    for sx in (-1, 1):
        fab.add_box(sx * 0.32, 0.48, -0.02, 0.13, 0.28, 0.64, bevel=0.04)
    acc.add_box(0.0, 0.54, -0.10, 0.34, 0.26, 0.11, bevel=0.04)
    write_glb(os.path.join(OUT_DIR, "armchair.glb"), [oak, fab, acc], MATS)


def build_dining_chair():
    oak = MeshBuilder("oak")
    fab = MeshBuilder("boucle")
    for sx in (-1, 1):
        oak.add_cylinder(sx * 0.19, 0.0, 0.19, 0.016, 0.022, 0.43, segs=10)
        oak.add_cylinder(sx * 0.19, 0.0, -0.19, 0.016, 0.022, 0.77, segs=10)
    oak.add_box(0.0, 0.42, 0.0, 0.42, 0.035, 0.42, bevel=0.008)
    fab.add_box(0.0, 0.455, 0.01, 0.41, 0.05, 0.40, bevel=0.018)
    # Curved backrest rail
    pts = [(-0.21, 0.72, -0.12), (-0.17, 0.74, -0.19), (0.0, 0.76, -0.22), (0.17, 0.74, -0.19), (0.21, 0.72, -0.12)]
    oak.add_tube(pts, 0.032, segs=10)
    write_glb(os.path.join(OUT_DIR, "dining_chair.glb"), [oak, fab], MATS)


def build_bar_stool():
    metal = MeshBuilder("matte_black")
    oak = MeshBuilder("oak")
    for sx in (-1, 1):
        for sz in (-1, 1):
            metal.add_cylinder(sx * 0.16, 0.0, sz * 0.16, 0.011, 0.013, 0.62, segs=10)
    # Footrest ring
    metal.add_tube([(-0.16, 0.22, -0.16), (0.16, 0.22, -0.16), (0.16, 0.22, 0.16), (-0.16, 0.22, 0.16), (-0.16, 0.22, -0.16)], 0.009, segs=8, closed_caps=False)
    # Sculpted oak seat
    oak.add_cylinder(0.0, 0.62, 0.0, 0.185, 0.195, 0.042, segs=24)
    # Low backrest bar
    oak.add_box(0.0, 0.76, -0.17, 0.34, 0.075, 0.035, bevel=0.012)
    for sx in (-1, 1):
        metal.add_cylinder(sx * 0.12, 0.64, -0.16, 0.009, 0.009, 0.12, segs=8)
    write_glb(os.path.join(OUT_DIR, "bar_stool.glb"), [metal, oak], MATS)


def build_pendant_lamp():
    metal = MeshBuilder("matte_black")
    glass = MeshBuilder("warm_glass")
    # Canopy at y=0 (hangs down to -0.78)
    metal.add_cylinder(0.0, -0.025, 0.0, 0.055, 0.055, 0.025, segs=18)
    metal.add_cylinder(0.0, -0.56, 0.0, 0.004, 0.004, 0.54, segs=8)
    metal.add_cylinder(0.0, -0.60, 0.0, 0.032, 0.022, 0.05, segs=16)
    glass.add_sphere(0.0, -0.70, 0.0, 0.115, 0.115, 0.115, u_segs=20, v_segs=14)
    write_glb(os.path.join(OUT_DIR, "pendant_lamp.glb"), [metal, glass], MATS)


def build_potted_plant():
    pot = MeshBuilder("ceramic")
    soil = MeshBuilder("soil")
    stem = MeshBuilder("stem")
    leaf = MeshBuilder("leaf")
    pot.add_cylinder(0.0, 0.0, 0.0, 0.15, 0.21, 0.42, segs=22)
    soil.add_cylinder(0.0, 0.39, 0.0, 0.18, 0.18, 0.02, segs=18)
    # Multi-stem indoor olive / ficus tree
    branches = [
        [(0.0, 0.39, 0.0), (0.03, 0.65, 0.02), (0.08, 0.96, 0.05), (0.14, 1.24, 0.09)],
        [(0.02, 0.58, 0.01), (-0.08, 0.85, -0.04), (-0.17, 1.12, -0.10)],
        [(0.04, 0.72, 0.03), (-0.04, 0.98, 0.12), (-0.08, 1.20, 0.19)],
        [(0.06, 0.86, 0.04), (0.16, 1.08, -0.08)],
    ]
    for br in branches:
        stem.add_tube(br, 0.013, segs=8)
    # Leaf clusters as soft diamond ellipses around branch tips
    leaf_tips = [
        (0.14, 1.26, 0.09, 0.16), (0.09, 1.16, 0.16, 0.14), (0.21, 1.10, -0.04, 0.13),
        (-0.17, 1.14, -0.10, 0.16), (-0.09, 1.02, -0.12, 0.13), (-0.22, 1.02, 0.0, 0.12),
        (-0.08, 1.22, 0.19, 0.15), (0.02, 1.10, 0.20, 0.13), (0.02, 1.32, 0.02, 0.14),
        (0.16, 1.10, -0.08, 0.15), (-0.02, 1.04, 0.02, 0.14), (0.08, 0.92, -0.05, 0.12),
    ]
    for lx, ly, lz, sc in leaf_tips:
        for k in range(5):
            ang = k * (math.tau / 5.0) + lx * 7.0
            ca, sa = math.cos(ang), math.sin(ang)
            cx = lx + ca * sc * 0.55
            cz = lz + sa * sc * 0.55
            cy = ly + math.sin(k * 1.9) * 0.07
            leaf.add_sphere(cx, cy, cz, sc * 0.42, 0.018, sc * 0.22, u_segs=8, v_segs=5)
    write_glb(os.path.join(OUT_DIR, "potted_plant.glb"), [pot, soil, stem, leaf], MATS)


def build_modern_ev():
    # Sleek contemporary electric SUV: ~1.84W (X) x 4.38L (Z) x 1.54H (Y), front toward +Z
    paint = MeshBuilder("ev_paint")
    glass = MeshBuilder("ev_glass")
    tire = MeshBuilder("tire")
    alloy = MeshBuilder("alloy")
    head = MeshBuilder("headlight")
    tail = MeshBuilder("taillight")
    trim = MeshBuilder("matte_black")

    # Lower rocker cladding
    trim.add_box(0.0, 0.30, 0.0, 1.82, 0.16, 4.22, bevel=0.04)
    # Main body beltline
    paint.add_box(0.0, 0.66, 0.0, 1.84, 0.60, 4.32, bevel=0.14)
    # Cabin greenhouse
    glass.add_box(0.0, 1.15, -0.24, 1.56, 0.50, 2.52, bevel=0.16)
    # Floating body-colored roof cap
    paint.add_box(0.0, 1.43, -0.26, 1.50, 0.12, 2.38, bevel=0.06)
    # Side mirrors
    for sx in (-1, 1):
        paint.add_box(sx * 0.96, 1.00, 0.58, 0.18, 0.11, 0.14, bevel=0.03)
    # Front LED lightbar (+Z) & rear taillight bar (-Z)
    head.add_box(0.0, 0.78, 2.13, 1.46, 0.055, 0.06, bevel=0.015)
    tail.add_box(0.0, 0.84, -2.14, 1.54, 0.065, 0.06, bevel=0.015)
    # 4 Wheels
    for sx in (-1, 1):
        for sz in (-1.38, 1.38):
            wx = sx * 0.84
            # Tire cylinder along X axis -> build using tube
            tire.add_tube([(wx - 0.12, 0.36, sz), (wx + 0.12, 0.36, sz)], 0.36, segs=22)
            alloy.add_tube([(wx - 0.135, 0.36, sz), (wx + 0.135, 0.36, sz)], 0.23, segs=18)
    write_glb(os.path.join(OUT_DIR, "modern_ev.glb"), [paint, glass, tire, alloy, head, tail, trim], MATS)


def build_outdoor_tree():
    trunk = MeshBuilder("stem")
    leaf = MeshBuilder("leaf")
    trunk.add_cylinder(0.0, 0.0, 0.0, 0.17, 0.11, 1.9, segs=12)
    trunk.add_tube([(0.0, 1.5, 0.0), (0.45, 2.35, 0.25)], 0.06, segs=8)
    trunk.add_tube([(0.0, 1.6, 0.0), (-0.42, 2.45, -0.20)], 0.055, segs=8)
    trunk.add_tube([(0.0, 1.7, 0.0), (0.10, 2.75, -0.38)], 0.05, segs=8)
    # Sculpted airy contemporary canopy clusters
    puffs = [
        (0.0, 2.85, 0.0, 1.05, 0.85, 1.00),
        (0.62, 2.48, 0.35, 0.72, 0.58, 0.68),
        (-0.58, 2.55, -0.26, 0.76, 0.60, 0.70),
        (0.22, 2.95, -0.52, 0.68, 0.56, 0.65),
        (-0.20, 2.45, 0.58, 0.62, 0.52, 0.60),
        (0.08, 3.38, 0.08, 0.72, 0.58, 0.68),
    ]
    for px, py, pz, rx, ry, rz in puffs:
        leaf.add_sphere(px, py, pz, rx, ry, rz, u_segs=14, v_segs=10)
    write_glb(os.path.join(OUT_DIR, "outdoor_tree.glb"), [trunk, leaf], MATS)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    build_soaking_tub()
    build_toilet()
    build_sink_faucet()
    build_sofa("sofa_3seat.glb", 2.20, 0.90, 3)
    build_sofa("loveseat.glb", 1.65, 0.86, 2)
    build_armchair()
    build_dining_chair()
    build_bar_stool()
    build_pendant_lamp()
    build_potted_plant()
    build_modern_ev()
    build_outdoor_tree()


if __name__ == "__main__":
    main()
