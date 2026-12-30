#!/usr/bin/env python3
"""Deterministic pure-stdlib generator for seamless 512x512 Warm Contemporary PBR textures."""

import math
import os
import random
import struct
import zlib

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "textures")
SIZE = 512


def write_png(path: str, width: int, height: int, rgb_bytes: bytes) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw.extend(rgb_bytes[y * stride:(y + 1) * stride])

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def clamp_u8(v: float) -> int:
    if v <= 0.0:
        return 0
    if v >= 255.0:
        return 255
    return int(v + 0.5)


def make_periodic_grid(seed: int, n: int) -> list:
    rng = random.Random(seed)
    return [[rng.random() for _ in range(n)] for _ in range(n)]


def sample_periodic(grid: list, u: float, v: float) -> float:
    n = len(grid)
    x = (u % 1.0) * n
    y = (v % 1.0) * n
    x0 = int(x) % n
    y0 = int(y) % n
    x1 = (x0 + 1) % n
    y1 = (y0 + 1) % n
    tx = x - int(x)
    ty = y - int(y)
    sx = tx * tx * (3.0 - 2.0 * tx)
    sy = ty * ty * (3.0 - 2.0 * ty)
    a = grid[y0][x0] * (1.0 - sx) + grid[y0][x1] * sx
    b = grid[y1][x0] * (1.0 - sx) + grid[y1][x1] * sx
    return a * (1.0 - sy) + b * sy


def make_fbm(seed: int, octaves: list):
    grids = [(make_periodic_grid(seed + i * 17, n), w) for i, (n, w) in enumerate(octaves)]
    total_w = sum(w for _, w in grids)

    def fn(u: float, v: float) -> float:
        s = 0.0
        for g, w in grids:
            s += sample_periodic(g, u, v) * w
        return s / total_w

    return fn


def gen_oak_planks() -> None:
    noise_fine = make_fbm(101, [(8, 0.5), (16, 0.35), (32, 0.25), (64, 0.15)])
    noise_macro = make_fbm(202, [(4, 0.6), (8, 0.4)])
    rng = random.Random(303)
    num_planks = 8
    plank_offsets = [rng.random() for _ in range(num_planks)]
    plank_tones = [(rng.uniform(-10, 10), rng.uniform(-8, 8), rng.uniform(-6, 6)) for _ in range(num_planks)]
    joint_pos = [rng.uniform(0.18, 0.82) for _ in range(num_planks)]

    buf = bytearray(SIZE * SIZE * 3)
    idx = 0
    for y in range(SIZE):
        v = y / SIZE
        p_idx = int(v * num_planks) % num_planks
        pv = (v * num_planks) % 1.0
        seam_y = pv < 0.022 or pv > 0.978
        tone = plank_tones[p_idx]
        off = plank_offsets[p_idx]
        jpos = joint_pos[p_idx]
        for x in range(SIZE):
            u = x / SIZE
            seam_x = abs(u - jpos) < 0.004
            if seam_y or seam_x:
                r, g, b = 122, 96, 68
            else:
                n1 = noise_fine(u * 0.5 + off, v * 3.0 + off * 0.3)
                n2 = noise_macro(u + off, v * 2.0)
                grain = math.sin((pv * 18.0 + n1 * 5.2 + math.sin((u + off) * math.tau * 2.0) * 0.4) * math.pi)
                grain = 0.5 + 0.5 * grain
                base_r = 200.0 + tone[0] + (n2 - 0.5) * 20.0 + (grain - 0.5) * 18.0
                base_g = 169.0 + tone[1] + (n2 - 0.5) * 16.0 + (grain - 0.5) * 15.0
                base_b = 130.0 + tone[2] + (n2 - 0.5) * 12.0 + (grain - 0.5) * 12.0
                r, g, b = base_r, base_g, base_b
            buf[idx] = clamp_u8(r)
            buf[idx + 1] = clamp_u8(g)
            buf[idx + 2] = clamp_u8(b)
            idx += 3
    write_png(os.path.join(OUT_DIR, "oak_planks.png"), SIZE, SIZE, bytes(buf))


def gen_warm_plaster() -> None:
    fbm = make_fbm(401, [(8, 0.45), (16, 0.3), (32, 0.15), (64, 0.1)])
    micro = make_periodic_grid(409, 128)
    buf = bytearray(SIZE * SIZE * 3)
    idx = 0
    for y in range(SIZE):
        v = y / SIZE
        for x in range(SIZE):
            u = x / SIZE
            n = (fbm(u, v) - 0.5) * 14.0 + (sample_periodic(micro, u * 2.0, v * 2.0) - 0.5) * 6.0
            buf[idx] = clamp_u8(239.0 + n)
            buf[idx + 1] = clamp_u8(236.0 + n * 0.96)
            buf[idx + 2] = clamp_u8(230.0 + n * 0.92)
            idx += 3
    write_png(os.path.join(OUT_DIR, "warm_plaster.png"), SIZE, SIZE, bytes(buf))


def gen_cedar_siding() -> None:
    fbm = make_fbm(501, [(6, 0.5), (12, 0.3), (24, 0.2)])
    rng = random.Random(511)
    num_boards = 12
    tones = [rng.uniform(-16.0, 16.0) for _ in range(num_boards)]
    offs = [rng.random() for _ in range(num_boards)]
    buf = bytearray(SIZE * SIZE * 3)
    idx = 0
    for y in range(SIZE):
        v = y / SIZE
        for x in range(SIZE):
            u = x / SIZE
            bi = int(u * num_boards) % num_boards
            bu = (u * num_boards) % 1.0
            if bu < 0.065 or bu > 0.935:
                # Deep tongue-and-groove shadow reveal
                edge = 0.55 if bu < 0.03 or bu > 0.97 else 0.72
                r, g, b = 82 * edge, 54 * edge, 34 * edge
            else:
                n = fbm(u * 2.5 + offs[bi], v * 0.6 + offs[bi])
                grain = 0.5 + 0.5 * math.sin((bu * 14.0 + n * 4.5) * math.pi)
                t = tones[bi]
                r = 158.0 + t + (grain - 0.5) * 20.0 + (n - 0.5) * 18.0
                g = 106.0 + t * 0.72 + (grain - 0.5) * 14.0 + (n - 0.5) * 14.0
                b = 64.0 + t * 0.48 + (grain - 0.5) * 9.0 + (n - 0.5) * 10.0
            buf[idx] = clamp_u8(r)
            buf[idx + 1] = clamp_u8(g)
            buf[idx + 2] = clamp_u8(b)
            idx += 3
    write_png(os.path.join(OUT_DIR, "cedar_siding.png"), SIZE, SIZE, bytes(buf))


def gen_quartz_vein() -> None:
    warp = make_fbm(601, [(4, 0.55), (8, 0.30), (16, 0.15)])
    detail = make_fbm(613, [(16, 0.5), (32, 0.3), (64, 0.2)])
    buf = bytearray(SIZE * SIZE * 3)
    idx = 0
    for y in range(SIZE):
        v = y / SIZE
        for x in range(SIZE):
            u = x / SIZE
            w = warp(u, v)
            s = math.sin((u * 2.0 + v * 1.0 + w * 2.6) * math.tau)
            vein = max(0.0, 1.0 - abs(s) * 9.5) ** 2.2
            s2 = math.sin((u * 1.0 - v * 2.0 + w * 3.1) * math.tau)
            vein2 = max(0.0, 1.0 - abs(s2) * 13.0) ** 2.5 * 0.55
            v_tot = min(1.0, vein + vein2)
            d = (detail(u, v) - 0.5) * 6.0
            r = 244.0 + d - v_tot * 42.0
            g = 242.0 + d - v_tot * 44.0
            b = 238.0 + d - v_tot * 46.0
            buf[idx] = clamp_u8(r)
            buf[idx + 1] = clamp_u8(g)
            buf[idx + 2] = clamp_u8(b)
            idx += 3
    write_png(os.path.join(OUT_DIR, "quartz_vein.png"), SIZE, SIZE, bytes(buf))


def gen_bath_tile() -> None:
    fbm = make_fbm(701, [(8, 0.45), (16, 0.35), (32, 0.20)])
    speck = make_periodic_grid(709, 128)
    tiles = 4
    rng = random.Random(719)
    tile_tone = [[rng.uniform(-4.5, 4.5) for _ in range(tiles)] for _ in range(tiles)]
    buf = bytearray(SIZE * SIZE * 3)
    idx = 0
    for y in range(SIZE):
        v = y / SIZE
        ty = int(v * tiles) % tiles
        tv = (v * tiles) % 1.0
        gy = tv < 0.016 or tv > 0.984
        for x in range(SIZE):
            u = x / SIZE
            tx = int(u * tiles) % tiles
            tu = (u * tiles) % 1.0
            gx = tu < 0.016 or tu > 0.984
            if gx or gy:
                r, g, b = 186, 181, 173
            else:
                n = (fbm(u, v) - 0.5) * 14.0
                sp = sample_periodic(speck, u * 3.0, v * 3.0)
                chip = -16.0 if sp > 0.93 else (7.0 if sp < 0.07 else 0.0)
                t = tile_tone[ty][tx]
                r = 224.0 + t + n + chip
                g = 220.0 + t + n + chip
                b = 213.0 + t + n + chip
            buf[idx] = clamp_u8(r)
            buf[idx + 1] = clamp_u8(g)
            buf[idx + 2] = clamp_u8(b)
            idx += 3
    write_png(os.path.join(OUT_DIR, "bath_tile.png"), SIZE, SIZE, bytes(buf))


def gen_garage_concrete() -> None:
    fbm = make_fbm(801, [(6, 0.45), (12, 0.3), (24, 0.15), (64, 0.1)])
    sp = make_periodic_grid(809, 128)
    buf = bytearray(SIZE * SIZE * 3)
    idx = 0
    for y in range(SIZE):
        v = y / SIZE
        for x in range(SIZE):
            u = x / SIZE
            n = (fbm(u, v) - 0.5) * 28.0 + (sample_periodic(sp, u * 2.0, v * 2.0) - 0.5) * 12.0
            r = 148.0 + n
            g = 149.0 + n
            b = 148.0 + n
            buf[idx] = clamp_u8(r)
            buf[idx + 1] = clamp_u8(g)
            buf[idx + 2] = clamp_u8(b)
            idx += 3
    write_png(os.path.join(OUT_DIR, "garage_concrete.png"), SIZE, SIZE, bytes(buf))


def gen_patio_pavers() -> None:
    fbm = make_fbm(901, [(8, 0.5), (16, 0.3), (32, 0.2)])
    tiles = 4
    rng = random.Random(907)
    tones = [[rng.uniform(-7.0, 7.0) for _ in range(tiles)] for _ in range(tiles)]
    buf = bytearray(SIZE * SIZE * 3)
    idx = 0
    for y in range(SIZE):
        v = y / SIZE
        ty = int(v * tiles) % tiles
        tv = (v * tiles) % 1.0
        for x in range(SIZE):
            u = x / SIZE
            # Half-offset running bond for architectural pavers
            uo = (u + (0.5 / tiles if ty % 2 == 1 else 0.0)) % 1.0
            tx = int(uo * tiles) % tiles
            tu = (uo * tiles) % 1.0
            if tv < 0.022 or tv > 0.978 or tu < 0.022 or tu > 0.978:
                r, g, b = 128, 125, 120
            else:
                n = (fbm(u, v) - 0.5) * 18.0
                t = tones[ty][tx]
                r = 192.0 + t + n
                g = 188.0 + t + n
                b = 180.0 + t + n
            buf[idx] = clamp_u8(r)
            buf[idx + 1] = clamp_u8(g)
            buf[idx + 2] = clamp_u8(b)
            idx += 3
    write_png(os.path.join(OUT_DIR, "patio_pavers.png"), SIZE, SIZE, bytes(buf))


def gen_woven_rug() -> None:
    fbm = make_fbm(1001, [(8, 0.5), (16, 0.3), (32, 0.2)])
    buf = bytearray(SIZE * SIZE * 3)
    idx = 0
    for y in range(SIZE):
        v = y / SIZE
        for x in range(SIZE):
            u = x / SIZE
            warp = math.sin(u * math.tau * 64.0)
            weft = math.sin(v * math.tau * 48.0)
            weave = warp * weft * 10.0
            stripe = 8.0 if (int(v * 16) % 4 == 0) else 0.0
            n = (fbm(u, v) - 0.5) * 16.0
            r = 216.0 + weave - stripe + n
            g = 207.0 + weave - stripe + n
            b = 193.0 + weave - stripe + n
            buf[idx] = clamp_u8(r)
            buf[idx + 1] = clamp_u8(g)
            buf[idx + 2] = clamp_u8(b)
            idx += 3
    write_png(os.path.join(OUT_DIR, "woven_rug.png"), SIZE, SIZE, bytes(buf))


def gen_linen_upholstery() -> None:
    fbm = make_fbm(1101, [(16, 0.5), (32, 0.3), (64, 0.2)])
    buf = bytearray(SIZE * SIZE * 3)
    idx = 0
    for y in range(SIZE):
        v = y / SIZE
        for x in range(SIZE):
            u = x / SIZE
            threads = (math.sin(u * math.tau * 96.0) + math.sin(v * math.tau * 96.0)) * 5.0
            n = (fbm(u, v) - 0.5) * 14.0
            r = 223.0 + threads + n
            g = 217.0 + threads + n
            b = 206.0 + threads + n
            buf[idx] = clamp_u8(r)
            buf[idx + 1] = clamp_u8(g)
            buf[idx + 2] = clamp_u8(b)
            idx += 3
    write_png(os.path.join(OUT_DIR, "linen_upholstery.png"), SIZE, SIZE, bytes(buf))


def gen_lawn_grass() -> None:
    macro = make_fbm(1201, [(4, 0.5), (8, 0.3), (16, 0.2)])
    blades = make_periodic_grid(1217, 128)
    buf = bytearray(SIZE * SIZE * 3)
    idx = 0
    for y in range(SIZE):
        v = y / SIZE
        for x in range(SIZE):
            u = x / SIZE
            m = (macro(u, v) - 0.5) * 24.0
            b = (sample_periodic(blades, u * 3.0, v * 3.0) - 0.5) * 22.0
            r = 98.0 + m * 0.7 + b * 0.65
            g = 132.0 + m + b
            bl = 76.0 + m * 0.55 + b * 0.5
            buf[idx] = clamp_u8(r)
            buf[idx + 1] = clamp_u8(g)
            buf[idx + 2] = clamp_u8(bl)
            idx += 3
    write_png(os.path.join(OUT_DIR, "lawn_grass.png"), SIZE, SIZE, bytes(buf))


def gen_oak_veneer() -> None:
    """Seamless straight-grain light white oak veneer (no plank seams) for cabinetry, doors & furniture."""
    noise_fine = make_fbm(1301, [(8, 0.5), (16, 0.35), (32, 0.25), (64, 0.15)])
    noise_macro = make_fbm(1307, [(4, 0.65), (8, 0.35)])
    buf = bytearray(SIZE * SIZE * 3)
    idx = 0
    for y in range(SIZE):
        v = y / SIZE
        for x in range(SIZE):
            u = x / SIZE
            n1 = noise_fine(u * 0.6, v * 4.0)
            n2 = noise_macro(u, v * 1.5)
            grain = 0.5 + 0.5 * math.sin((v * 26.0 + n1 * 4.2 + math.sin(u * math.tau * 1.0) * 0.25) * math.pi)
            r = 188.0 + (n2 - 0.5) * 18.0 + (grain - 0.5) * 20.0
            g = 152.0 + (n2 - 0.5) * 15.0 + (grain - 0.5) * 16.0
            b = 112.0 + (n2 - 0.5) * 12.0 + (grain - 0.5) * 13.0
            buf[idx] = clamp_u8(r)
            buf[idx + 1] = clamp_u8(g)
            buf[idx + 2] = clamp_u8(b)
            idx += 3
    write_png(os.path.join(OUT_DIR, "oak_veneer.png"), SIZE, SIZE, bytes(buf))


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    generators = [
        ("oak_planks.png", gen_oak_planks),
        ("oak_veneer.png", gen_oak_veneer),
        ("warm_plaster.png", gen_warm_plaster),
        ("cedar_siding.png", gen_cedar_siding),
        ("quartz_vein.png", gen_quartz_vein),
        ("bath_tile.png", gen_bath_tile),
        ("garage_concrete.png", gen_garage_concrete),
        ("patio_pavers.png", gen_patio_pavers),
        ("woven_rug.png", gen_woven_rug),
        ("linen_upholstery.png", gen_linen_upholstery),
        ("lawn_grass.png", gen_lawn_grass),
    ]
    for name, fn in generators:
        fn()
        path = os.path.join(OUT_DIR, name)
        print(f"Generated {name} ({os.path.getsize(path):,} bytes)")


if __name__ == "__main__":
    main()
