"""
Sprint 7 Etapa 7.2 — Crisp 16-Bit Pixel-Art PBR Textures 2.0 + Decals
Generates 256x256 (from native 128x128 pixel-art grids upscaled 2x NEAREST) albedo,
Sobel normal, and high-contrast roughness maps in res://assets/textures/, plus
RGBA decals in res://assets/textures/decals/.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
TEX_DIR = ROOT / "assets" / "textures"
DECALS_DIR = TEX_DIR / "decals"

for d in (TEX_DIR, DECALS_DIR):
    d.mkdir(parents=True, exist_ok=True)


def smooth_height(h: np.ndarray, passes: int = 1) -> np.ndarray:
    out = h.copy()
    for _ in range(passes):
        out = (
            out * 0.44
            + (
                np.roll(out, 1, axis=0)
                + np.roll(out, -1, axis=0)
                + np.roll(out, 1, axis=1)
                + np.roll(out, -1, axis=1)
            )
            * 0.14
        )
    return out


def compute_sobel_normal_and_roughness(
    height_map: np.ndarray,
    rough_map: np.ndarray,
    strength: float = 1.05,
) -> tuple[Image.Image, Image.Image]:
    sm = smooth_height(height_map, passes=1)
    gx = (np.roll(sm, -1, axis=1) - np.roll(sm, 1, axis=1)) * 2.0 + (
        np.roll(np.roll(sm, -1, axis=0), -1, axis=1)
        - np.roll(np.roll(sm, -1, axis=0), 1, axis=1)
        + np.roll(np.roll(sm, 1, axis=0), -1, axis=1)
        - np.roll(np.roll(sm, 1, axis=0), 1, axis=1)
    )
    gy = (np.roll(sm, -1, axis=0) - np.roll(sm, 1, axis=0)) * 2.0 + (
        np.roll(np.roll(sm, -1, axis=0), -1, axis=1)
        - np.roll(np.roll(sm, 1, axis=0), -1, axis=1)
        + np.roll(np.roll(sm, -1, axis=0), 1, axis=1)
        - np.roll(np.roll(sm, 1, axis=0), 1, axis=1)
    )

    nx = -gx * strength
    ny = -gy * strength
    nz = np.ones_like(sm)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx /= norm
    ny /= norm
    nz /= norm

    rgb = np.stack(
        [
            ((nx * 0.5 + 0.5) * 255.0).clip(0, 255),
            ((ny * 0.5 + 0.5) * 255.0).clip(0, 255),
            ((nz * 0.5 + 0.5) * 255.0).clip(0, 255),
        ],
        axis=-1,
    ).astype(np.uint8)

    r_u8 = np.clip(rough_map * 255.0, 24, 248).astype(np.uint8)
    rough_rgb = np.stack([r_u8, r_u8, r_u8], axis=-1)
    return Image.fromarray(rgb, "RGB"), Image.fromarray(rough_rgb, "RGB")


def _upscale_nearest_2x(arr: np.ndarray) -> np.ndarray:
    return np.repeat(np.repeat(arr, 2, axis=0), 2, axis=1)


def _save_pbr(
    name: str,
    albedo: np.ndarray,
    h: np.ndarray,
    rough: np.ndarray,
    normal_strength: float = 1.15,
    mode: str = "RGB",
) -> None:
    al_up = _upscale_nearest_2x(albedo.clip(0, 255).astype(np.uint8))
    h_up = _upscale_nearest_2x(h.astype(np.float32))
    r_up = _upscale_nearest_2x(rough.astype(np.float32))
    norm_img, rough_img = compute_sobel_normal_and_roughness(h_up, r_up, strength=normal_strength)
    Image.fromarray(al_up, mode).save(TEX_DIR / f"{name}.png")
    norm_img.save(TEX_DIR / f"{name}_normal.png")
    rough_img.save(TEX_DIR / f"{name}_roughness.png")


def _quant_noise(gs: int, seed: int, scale: int = 2) -> np.ndarray:
    rng = np.random.default_rng(seed)
    small = rng.uniform(-1.0, 1.0, (gs // scale, gs // scale)).astype(np.float32)
    return np.repeat(np.repeat(small, scale, axis=0), scale, axis=1)


def build_brick_wall() -> None:
    """16 rows x 8 cols of weathered terracotta/rust/umber bricks (Osvald's lab density)."""
    gs = 128
    rng = np.random.default_rng(701)
    qn = _quant_noise(gs, 702, 2)
    h = np.full((gs, gs), 0.72, dtype=np.float32)
    r = np.full((gs, gs), 0.86, dtype=np.float32)
    al = np.zeros((gs, gs, 3), dtype=np.float32)

    palette = [
        np.array([128, 56, 44], dtype=np.float32),
        np.array([114, 48, 40], dtype=np.float32),
        np.array([142, 66, 48], dtype=np.float32),
        np.array([98, 44, 42], dtype=np.float32),
        np.array([134, 72, 50], dtype=np.float32),
        np.array([86, 42, 40], dtype=np.float32),
    ]
    mortar = np.array([34, 24, 24], dtype=np.float32)

    ch, cw = 8, 16  # 16 rows, 8 cols
    for y in range(gs):
        row = y // ch
        ly = y % ch
        off = 8 if (row % 2 == 1) else 0
        for x in range(gs):
            col = ((x + off) % gs) // cw
            lx = (x + off) % cw
            jitter_edge = 1 if ((row * 7 + col * 11) % 5 == 0 and ly == 1 and lx in (5, 6)) else 0
            if lx == 0 or ly == 0 or jitter_edge:
                h[y, x] = 0.22
                r[y, x] = 0.94
                al[y, x] = mortar + qn[y, x] * 3.0
            else:
                b_idx = (row * 13 + col * 29 + (row ^ col)) % len(palette)
                base = palette[b_idx]
                bevel = 1.10 if (ly == 1 or lx == 1) else (0.86 if (ly == ch - 1 or lx == cw - 1) else 1.0)
                speck = 1.0 + qn[y, x] * 0.08
                # Subtle soot & weathering bands near top/bottom & corners
                soot = 0.84 if ((row * 3 + col * 5) % 11 == 0) else 1.0
                # Occasional chipped brick face crack
                crack = (row * 17 + col * 7) % 13 == 0 and lx in (6, 7) and 2 <= ly <= 4
                if crack:
                    h[y, x] = 0.42
                    al[y, x] = base * 0.68
                else:
                    h[y, x] = 0.74 + qn[y, x] * 0.06
                    al[y, x] = base * bevel * speck * soot
                r[y, x] = 0.82 + qn[y, x] * 0.06

    # 2 subtle chipped lime-plaster flecks sticking to brick face
    for px, py, pw, ph in [(24, 34, 14, 7), (88, 82, 12, 6)]:
        for yy in range(py, py + ph):
            for xx in range(px, px + pw):
                dist = abs(xx - (px + pw * 0.5)) / (pw * 0.5) + abs(yy - (py + ph * 0.5)) / (ph * 0.5)
                if dist < 1.15 and rng.random() > 0.15:
                    h[yy % gs, xx % gs] = 0.84
                    r[yy % gs, xx % gs] = 0.90
                    al[yy % gs, xx % gs] = np.array([148, 132, 112], dtype=np.float32) + qn[yy % gs, xx % gs] * 6.0

    _save_pbr("brick_wall", al, h, r, normal_strength=1.35)


def build_interior_flagstone() -> None:
    """Warm honey-umber hand-pixeled flagstones matching Osvald's study."""
    gs = 128
    qn = _quant_noise(gs, 710, 2)
    h = np.full((gs, gs), 0.72, dtype=np.float32)
    r = np.full((gs, gs), 0.68, dtype=np.float32)
    al = np.zeros((gs, gs, 3), dtype=np.float32)

    stones = [
        np.array([124, 102, 82], dtype=np.float32),
        np.array([112, 92, 74], dtype=np.float32),
        np.array([134, 112, 88], dtype=np.float32),
        np.array([102, 84, 70], dtype=np.float32),
        np.array([118, 98, 82], dtype=np.float32),
    ]
    grout = np.array([40, 32, 30], dtype=np.float32)

    ch = 16
    for y in range(gs):
        row = y // ch
        ly = y % ch
        # Variable width pattern per row for natural flagstones
        cw = 24 if (row % 2 == 0) else 16
        off = 10 if (row % 2 == 1) else 0
        for x in range(gs):
            col = ((x + off) % gs) // cw
            lx = (x + off) % cw
            # Rounded corners on stone joints
            corner = (lx in (0, cw - 1) and ly in (0, ch - 1)) or (lx == 1 and ly == 1)
            if lx == 0 or ly == 0 or corner:
                h[y, x] = 0.22
                r[y, x] = 0.94
                al[y, x] = grout + qn[y, x] * 3.0
            else:
                idx = (row * 17 + col * 31) % len(stones)
                base = stones[idx]
                bevel = 1.09 if (ly == 1 or lx == 1) else (0.87 if (ly == ch - 1 or lx == cw - 1) else 1.0)
                # Diagonal subtle crack on select slabs
                crack = ((row + col * 3) % 7 == 0) and (abs(lx - ly * 1.1) < 0.8 and 3 <= ly <= 12)
                if crack:
                    h[y, x] = 0.36
                    al[y, x] = base * 0.68
                    r[y, x] = 0.92
                else:
                    h[y, x] = 0.74 + qn[y, x] * 0.05
                    al[y, x] = base * bevel + qn[y, x] * 6.5
                    # Varied sheen per flagstone so lamp glints on stone tiles
                    r[y, x] = 0.42 + ((row * 7 + col * 13) % 5) * 0.08 + qn[y, x] * 0.04

    _save_pbr("interior_flagstone", al, h, r, normal_strength=1.25)


def build_interior_wood() -> None:
    """Rich dark walnut planks with staggered butt joints, wood grain, knots & nail heads."""
    gs = 128
    qn = _quant_noise(gs, 720, 2)
    h = np.full((gs, gs), 0.65, dtype=np.float32)
    r = np.full((gs, gs), 0.56, dtype=np.float32)
    al = np.zeros((gs, gs, 3), dtype=np.float32)

    base_tones = [
        np.array([92, 62, 42], dtype=np.float32),
        np.array([82, 54, 36], dtype=np.float32),
        np.array([100, 68, 46], dtype=np.float32),
        np.array([76, 50, 34], dtype=np.float32),
    ]
    seam = np.array([34, 22, 16], dtype=np.float32)

    pw = 16
    for y in range(gs):
        plank = y // pw
        ly = y % pw
        butt_x = ((plank * 47 + 20) % 96) + 16
        for x in range(gs):
            is_butt = abs(x - butt_x) == 0
            if ly == 0 or is_butt:
                h[y, x] = 0.24
                r[y, x] = 0.92
                al[y, x] = seam
            else:
                seg = plank * 3 + (1 if x > butt_x else 0)
                base = base_tones[seg % len(base_tones)]
                grain = math.sin(x * 0.14 + plank * 2.7 + math.sin(ly * 0.6) * 0.8) * 5.5
                bevel = 1.07 if ly == 1 else (0.90 if ly == pw - 1 else 1.0)
                # Wood knot
                knot_d = math.hypot((x - ((plank * 37 + 44) % 100 + 14)) * 0.5, ly - 8)
                if knot_d < 2.4:
                    al[y, x] = base * 0.66
                    h[y, x] = 0.54
                elif (x in ((butt_x - 3) % gs, (butt_x + 3) % gs)) and ly in (3, pw - 4):
                    # Iron nail head
                    al[y, x] = np.array([46, 44, 52], dtype=np.float32)
                    h[y, x] = 0.78
                    r[y, x] = 0.35
                else:
                    al[y, x] = (base + grain + qn[y, x] * 4.0) * bevel
                    h[y, x] = 0.66 + qn[y, x] * 0.03
                    r[y, x] = 0.48 + (seg % 3) * 0.07 + qn[y, x] * 0.04

    _save_pbr("interior_wood", al, h, r, normal_strength=1.05)


def build_rug_fabric() -> None:
    """Ornate non-tiled crimson & antique-gold woven medieval tapestry rug (like Osvald's room)."""
    gs = 128
    qn = _quant_noise(gs, 730, 1)
    h = np.full((gs, gs), 0.55, dtype=np.float32)
    r = np.full((gs, gs), 0.88, dtype=np.float32)
    al = np.zeros((gs, gs, 3), dtype=np.float32)

    crimson_deep = np.array([104, 28, 36], dtype=np.float32)
    crimson_mid = np.array([136, 38, 46], dtype=np.float32)
    gold_dark = np.array([148, 108, 44], dtype=np.float32)
    gold_hi = np.array([218, 178, 86], dtype=np.float32)
    indigo_trim = np.array([44, 34, 62], dtype=np.float32)
    fringe = np.array([204, 188, 146], dtype=np.float32)

    for y in range(gs):
        for x in range(gs):
            # Side tassels/fringe on X edges
            if x < 4 or x >= gs - 4:
                if y % 3 != 0:
                    al[y, x] = fringe * (0.92 if (x % 2 == 0) else 1.04)
                    h[y, x] = 0.62
                else:
                    al[y, x] = np.array([48, 34, 28], dtype=np.float32)
                    h[y, x] = 0.28
                continue

            dx = min(x - 4, gs - 5 - x)
            dy = min(y, gs - 1 - y)
            d_edge = min(dx, dy)

            # Weave rib
            weave = ((x + y) % 2) * 0.04 - 0.02

            if d_edge <= 1:
                al[y, x] = indigo_trim
                h[y, x] = 0.60
            elif d_edge in (2, 3, 9, 10):
                al[y, x] = gold_hi if (x + y) % 2 == 0 else gold_dark
                h[y, x] = 0.72
            elif 4 <= d_edge <= 8:
                # Ornate geometric diamond/fretwork border band
                pat = ((x % 6 in (2, 3)) ^ (y % 6 in (2, 3)))
                al[y, x] = gold_dark if pat else indigo_trim
                h[y, x] = 0.68 if pat else 0.56
            elif d_edge <= 12:
                al[y, x] = crimson_deep
                h[y, x] = 0.54
            else:
                # Center crimson weave + corner motifs + central diamond medallion
                cx, cy = abs(x - gs * 0.5), abs(y - gs * 0.5)
                md = cx * 0.85 + cy * 1.15
                is_corner = dx < 24 and dy < 22 and ((dx - 16) ** 2 + (dy - 15) ** 2) < 28
                if 19 <= md <= 23 or (10 <= md <= 12):
                    al[y, x] = gold_hi if int(md) % 2 == 0 else gold_dark
                    h[y, x] = 0.70
                elif md < 10:
                    al[y, x] = indigo_trim if (int(cx + cy) % 3 == 0) else crimson_deep
                    h[y, x] = 0.62
                elif is_corner:
                    al[y, x] = gold_dark if (dx + dy) % 3 == 0 else crimson_deep
                    h[y, x] = 0.64
                else:
                    diamond = ((x // 4 + y // 4) % 2 == 0)
                    al[y, x] = (crimson_mid if diamond else crimson_deep) * (1.0 + weave) + qn[y, x] * 4.0
                    h[y, x] = 0.55 + weave * 1.5

    _save_pbr("rug_fabric", al, h, r, normal_strength=0.95)


def build_cobblestone_and_bridge() -> None:
    """8x8 interlocking crisp medieval cobblestone & bridge stone."""
    for name, seed, palette in [
        (
            "cobblestone",
            740,
            [
                np.array([88, 92, 108], dtype=np.float32),
                np.array([76, 80, 96], dtype=np.float32),
                np.array([98, 100, 114], dtype=np.float32),
                np.array([82, 86, 98], dtype=np.float32),
            ],
        ),
        (
            "bridge_stone",
            745,
            [
                np.array([102, 100, 108], dtype=np.float32),
                np.array([90, 90, 98], dtype=np.float32),
                np.array([112, 108, 114], dtype=np.float32),
            ],
        ),
    ]:
        gs = 128
        qn = _quant_noise(gs, seed, 2)
        h = np.full((gs, gs), 0.72, dtype=np.float32)
        r = np.full((gs, gs), 0.72, dtype=np.float32)
        al = np.zeros((gs, gs, 3), dtype=np.float32)
        mortar = np.array([34, 34, 42], dtype=np.float32)
        moss = np.array([46, 68, 48], dtype=np.float32)

        ch, cw = 16, 16
        for y in range(gs):
            row = y // ch
            ly = y % ch
            off = 8 if (row % 2 == 1) else 0
            for x in range(gs):
                col = ((x + off) % gs) // cw
                lx = (x + off) % cw
                # Rounded octagon corners for authentic cobble look
                edge_d = min(lx, cw - 1 - lx) + min(ly, ch - 1 - ly)
                is_mortar = lx == 0 or ly == 0 or edge_d <= 1
                if is_mortar:
                    h[y, x] = 0.20
                    r[y, x] = 0.92
                    has_moss = ((row * 7 + col * 13 + x) % 19 == 0)
                    al[y, x] = moss if has_moss else mortar + qn[y, x] * 3.0
                else:
                    base = palette[(row * 17 + col * 31) % len(palette)]
                    bevel = 1.12 if (ly == 1 or lx == 1) else (0.84 if (ly == ch - 1 or lx == cw - 1) else 1.0)
                    h[y, x] = 0.76 + qn[y, x] * 0.05
                    r[y, x] = 0.56 + ((row + col) % 3) * 0.08 + qn[y, x] * 0.04
                    al[y, x] = base * bevel + qn[y, x] * 5.0

        _save_pbr(name, al, h, r, normal_strength=1.30)


def build_masonry_sets() -> None:
    """stone_wall, colosseum_stone, plaster_wall, roof_slate, wood_planks, bark, dirt_road."""
    gs = 128

    # 1. stone_wall & colosseum_stone
    for name, seed, palette, mortar in [
        (
            "stone_wall",
            750,
            [
                np.array([104, 98, 96], dtype=np.float32),
                np.array([92, 88, 88], dtype=np.float32),
                np.array([116, 108, 104], dtype=np.float32),
            ],
            np.array([44, 40, 42], dtype=np.float32),
        ),
        (
            "colosseum_stone",
            755,
            [
                np.array([162, 140, 110], dtype=np.float32),
                np.array([148, 126, 98], dtype=np.float32),
                np.array([174, 152, 120], dtype=np.float32),
                np.array([138, 116, 90], dtype=np.float32),
            ],
            np.array([78, 62, 48], dtype=np.float32),
        ),
    ]:
        qn = _quant_noise(gs, seed, 2)
        h = np.full((gs, gs), 0.70, dtype=np.float32)
        r = np.full((gs, gs), 0.84, dtype=np.float32)
        al = np.zeros((gs, gs, 3), dtype=np.float32)
        ch, cw = 16, 32
        for y in range(gs):
            row = y // ch
            ly = y % ch
            off = 16 if (row % 2 == 1) else 0
            for x in range(gs):
                col = ((x + off) % gs) // cw
                lx = (x + off) % cw
                crack = ((row * 9 + col * 15) % 5 == 0) and lx in (14, 15) and 3 <= ly <= 10
                if lx == 0 or ly == 0 or crack:
                    h[y, x] = 0.24
                    al[y, x] = mortar + qn[y, x] * 3.0
                    r[y, x] = 0.94
                else:
                    base = palette[(row * 11 + col * 23) % len(palette)]
                    bevel = 1.09 if (ly == 1 or lx == 1) else (0.87 if (ly == ch - 1 or lx == cw - 1) else 1.0)
                    h[y, x] = 0.72 + qn[y, x] * 0.06
                    al[y, x] = base * bevel + qn[y, x] * 5.5
                    r[y, x] = 0.82 + qn[y, x] * 0.05
        _save_pbr(name, al, h, r, normal_strength=1.25)

    # 2. plaster_wall
    qn = _quant_noise(gs, 760, 2)
    al = np.zeros((gs, gs, 3), dtype=np.float32)
    h = np.full((gs, gs), 0.58, dtype=np.float32)
    r = np.full((gs, gs), 0.88, dtype=np.float32)
    pbase = np.array([164, 150, 128], dtype=np.float32)
    for y in range(gs):
        damp = 0.90 + 0.10 * math.sin(y / gs * math.pi)
        for x in range(gs):
            crack = (abs(x - 42 - int(math.sin(y * 0.14) * 5)) == 0 and 18 < y < 74)
            if crack:
                al[y, x] = pbase * 0.65
                h[y, x] = 0.34
            else:
                al[y, x] = pbase * damp + qn[y, x] * 6.0
                h[y, x] = 0.58 + qn[y, x] * 0.05
    _save_pbr("plaster_wall", al, h, r, normal_strength=0.95)

    # 3. roof_slate
    qn = _quant_noise(gs, 765, 2)
    al = np.zeros((gs, gs, 3), dtype=np.float32)
    h = np.full((gs, gs), 0.66, dtype=np.float32)
    r = np.full((gs, gs), 0.74, dtype=np.float32)
    sbase = np.array([54, 66, 94], dtype=np.float32)
    for y in range(gs):
        row = y // 12
        ly = y % 12
        off = 8 if (row % 2 == 1) else 0
        for x in range(gs):
            col = ((x + off) % gs) // 16
            lx = (x + off) % 16
            if ly == 11 or lx == 0:
                al[y, x] = sbase * 0.58
                h[y, x] = 0.25
            else:
                tint = ((row * 7 + col * 13) % 5 - 2) * 4.5
                hi = 1.10 if ly == 0 else 1.0
                al[y, x] = (sbase + tint + qn[y, x] * 4.0) * hi
                h[y, x] = 0.62 + (11 - ly) * 0.025
    _save_pbr("roof_slate", al, h, r, normal_strength=1.25)

    # 4. wood_planks & bark & dirt_road
    for name, seed, col_a, freq_y in [
        ("wood_planks", 770, np.array([88, 60, 40], dtype=np.float32), 16),
        ("bark", 775, np.array([72, 52, 40], dtype=np.float32), 0),
        ("dirt_road", 780, np.array([78, 66, 54], dtype=np.float32), 0),
    ]:
        qn = _quant_noise(gs, seed, 2)
        al = np.zeros((gs, gs, 3), dtype=np.float32)
        h = np.full((gs, gs), 0.60, dtype=np.float32)
        r = np.full((gs, gs), 0.84, dtype=np.float32)
        for y in range(gs):
            for x in range(gs):
                if name == "wood_planks":
                    ly = y % 16
                    if ly == 0:
                        al[y, x] = col_a * 0.56
                        h[y, x] = 0.26
                    else:
                        grain = math.sin(x * 0.22 + (y // 16) * 3.1 + math.sin(ly * 0.5) * 0.5) * 4.5
                        al[y, x] = col_a + grain + qn[y, x] * 3.5
                        h[y, x] = 0.64 + qn[y, x] * 0.04
                elif name == "bark":
                    ridge = math.sin(x * 0.45 + math.sin(y * 0.14) * 1.1)
                    al[y, x] = col_a + ridge * 10.0 + qn[y, x] * 4.5
                    h[y, x] = 0.56 + ridge * 0.18
                else:
                    track = math.sin(y * 0.16 + x * 0.05) * 5.0
                    al[y, x] = col_a + track + qn[y, x] * 6.0
                    h[y, x] = 0.54 + qn[y, x] * 0.07
        _save_pbr(name, al, h, r, normal_strength=1.15)


def build_arena_sand() -> None:
    """Silky seamless golden-ochre packed arena sand (zero grid seams or harsh zigzags)."""
    gs = 128
    qn1 = _quant_noise(gs, 785, 2)
    qn2 = _quant_noise(gs, 787, 4)
    yy, xx = np.mgrid[0:gs, 0:gs].astype(np.float32)
    u = xx * (2.0 * math.pi / gs)
    v = yy * (2.0 * math.pi / gs)
    # Strictly tileable gentle wind ripples + macro dune undulation
    ripples = 0.5 + 0.30 * np.sin(u * 4.0 + np.sin(v * 2.0) * 0.65) + 0.20 * np.cos(u * 2.0 - v * 2.0)
    scuff = 0.5 + 0.35 * np.sin(u + v) + 0.15 * np.cos(u * 2.0)
    h = 0.52 + 0.14 * ripples + 0.08 * qn1 + 0.06 * qn2

    al = np.zeros((gs, gs, 3), dtype=np.float32)
    al[:, :, 0] = 152.0 + ripples * 10.0 + scuff * 6.0 + qn1 * 5.0 + qn2 * 4.0
    al[:, :, 1] = 114.0 + ripples * 8.0 + scuff * 5.0 + qn1 * 4.0 + qn2 * 3.0
    al[:, :, 2] = 68.0 + ripples * 5.0 + scuff * 3.0 + qn1 * 3.0 + qn2 * 2.0

    # Scattered subtle pebbles
    rng = np.random.default_rng(786)
    for _ in range(70):
        px, py = int(rng.integers(2, gs - 2)), int(rng.integers(2, gs - 2))
        al[py : py + 2, px : px + 2] = np.array([112, 86, 56], dtype=np.float32)
        h[py : py + 2, px : px + 2] = 0.72

    r = np.clip(0.86 + (1.0 - ripples) * 0.08 + qn1 * 0.03, 0.76, 0.96)
    _save_pbr("arena_sand", al, h, r, normal_strength=0.45)


def build_magitek_ruins_sets() -> None:
    """Crisp oxidized magitek bronze, inlaid ruins floor tiles, ruins stone & conduit."""
    gs = 128

    # magitek_bronze
    qn = _quant_noise(gs, 790, 2)
    al = np.zeros((gs, gs, 3), dtype=np.float32)
    h = np.full((gs, gs), 0.65, dtype=np.float32)
    r = np.full((gs, gs), 0.42, dtype=np.float32)
    base = np.array([134, 96, 58], dtype=np.float32)
    seam = np.array([48, 36, 28], dtype=np.float32)
    patina = np.array([62, 126, 112], dtype=np.float32)
    for y in range(gs):
        ly = y % 32
        for x in range(gs):
            lx = x % 32
            rivet = lx in (3, 28) and ly in (3, 28)
            if lx == 0 or ly == 0:
                h[y, x] = 0.24
                r[y, x] = 0.78
                al[y, x] = seam
            elif rivet:
                h[y, x] = 0.88
                r[y, x] = 0.28
                al[y, x] = base * 1.28
            elif (lx in (1, 2, 29, 30) or ly in (1, 2, 29, 30)) and ((x * 3 + y * 5) % 7 == 0):
                h[y, x] = 0.60
                r[y, x] = 0.72
                al[y, x] = patina
            else:
                bevel = 1.10 if (lx == 1 or ly == 1) else (0.88 if (lx == 31 or ly == 31) else 1.0)
                scratch = 0.82 if (abs(lx - ly) == 4 and 6 < lx < 22 and ((x // 32 + y // 32) % 2 == 0)) else 1.0
                al[y, x] = (base + qn[y, x] * 5.0) * bevel * scratch
                h[y, x] = 0.66 + qn[y, x] * 0.04
                r[y, x] = 0.38 + qn[y, x] * 0.06
    _save_pbr("magitek_bronze", al, h, r, normal_strength=1.20)

    # ruins_floor_tile
    qn = _quant_noise(gs, 795, 2)
    al = np.zeros((gs, gs, 3), dtype=np.float32)
    h = np.full((gs, gs), 0.64, dtype=np.float32)
    r = np.full((gs, gs), 0.58, dtype=np.float32)
    tbase = np.array([56, 66, 86], dtype=np.float32)
    inlay = np.array([124, 102, 66], dtype=np.float32)
    grout = np.array([24, 28, 38], dtype=np.float32)
    for y in range(gs):
        ly = y % 32
        for x in range(gs):
            lx = x % 32
            if lx == 0 or ly == 0:
                h[y, x] = 0.20
                r[y, x] = 0.90
                al[y, x] = grout
            elif (lx in (3, 28) and 3 <= ly <= 28) or (ly in (3, 28) and 3 <= lx <= 28):
                h[y, x] = 0.72
                r[y, x] = 0.36
                al[y, x] = inlay
            else:
                bevel = 1.08 if (lx == 1 or ly == 1) else (0.90 if (lx == 31 or ly == 31) else 1.0)
                al[y, x] = (tbase + qn[y, x] * 4.5) * bevel
                h[y, x] = 0.64 + qn[y, x] * 0.04
    _save_pbr("ruins_floor_tile", al, h, r, normal_strength=1.15)

    # ruins_stone
    qn = _quant_noise(gs, 798, 2)
    al = np.zeros((gs, gs, 3), dtype=np.float32)
    h = np.full((gs, gs), 0.70, dtype=np.float32)
    r = np.full((gs, gs), 0.82, dtype=np.float32)
    rbase = np.array([66, 78, 98], dtype=np.float32)
    rmort = np.array([30, 36, 48], dtype=np.float32)
    for y in range(gs):
        row = y // 16
        ly = y % 16
        off = 16 if (row % 2 == 1) else 0
        for x in range(gs):
            col = ((x + off) % gs) // 32
            lx = (x + off) % 32
            fiss = (lx == 14 and 3 <= ly <= 11) or (ly == 7 and 14 <= lx <= 21)
            if lx == 0 or ly == 0 or fiss:
                h[y, x] = 0.22
                al[y, x] = rmort
            else:
                tint = ((row * 17 + col * 13) % 7 - 3) * 3.0
                bevel = 1.09 if (ly == 1 or lx == 1) else (0.88 if ly == 15 else 1.0)
                al[y, x] = (rbase + tint + qn[y, x] * 4.0) * bevel
                h[y, x] = 0.72 + qn[y, x] * 0.05
    _save_pbr("ruins_stone", al, h, r, normal_strength=1.25)

    # conduit_glow
    al = np.zeros((gs, gs, 3), dtype=np.float32)
    h = np.full((gs, gs), 0.50, dtype=np.float32)
    r = np.full((gs, gs), 0.45, dtype=np.float32)
    bronze = np.array([76, 58, 44], dtype=np.float32)
    cyan = np.array([68, 224, 248], dtype=np.float32)
    for y in range(gs):
        for x in range(gs):
            dx = abs(x - gs * 0.5)
            if dx < 10:
                h[y, x] = 0.80
                r[y, x] = 0.22
                al[y, x] = cyan * (1.0 - dx * 0.03)
            else:
                h[y, x] = 0.46 + qn[y, x] * 0.04
                al[y, x] = bronze + qn[y, x] * 3.5
    _save_pbr("conduit_glow", al, h, r, normal_strength=1.0)


def build_foliage_leaves_rgba() -> None:
    """Alpha-cutout crisp pixel-art oak leaf cluster sprig card (RGBA 128->256 NEAREST)."""
    gs = 128
    al = np.zeros((gs, gs, 4), dtype=np.uint8)
    h = np.full((gs, gs), 0.40, dtype=np.float32)
    r = np.full((gs, gs), 0.82, dtype=np.float32)

    rng = np.random.default_rng(812)
    # Dark interior backing leaves + crisp mid & sunlit leaf sprigs (stemless for modular 3D card clusters)
    shades = [
        (20, 44, 34),   # deep shadow
        (34, 72, 46),   # dark mid
        (52, 106, 58),  # mid emerald
        (80, 140, 72),  # light leaf
        (114, 168, 86), # sunlit tip
    ]

    # Pointed almond-shaped leaves arranged in organic radiating bough clumps
    leaves = []
    clump_centers = [
        (64.0, 56.0), (42.0, 48.0), (86.0, 50.0), (52.0, 34.0),
        (76.0, 34.0), (34.0, 72.0), (92.0, 72.0), (64.0, 80.0),
    ]
    for ci, (ccx, ccy) in enumerate(clump_centers):
        for li in range(14):
            ang = li * (2.0 * math.pi / 14.0) + ci * 0.4 + rng.uniform(-0.18, 0.18)
            dist = rng.uniform(4.0, 22.0)
            lx = ccx + math.cos(ang) * dist
            ly = ccy + math.sin(ang) * dist * 0.88
            l_len = rng.uniform(7.5, 13.5)
            l_wid = rng.uniform(4.2, 6.8)
            l_rot = ang + rng.uniform(-0.35, 0.35)
            leaves.append((lx, ly, l_len, l_wid, l_rot, (ccy < 52.0)))

    for lx, ly, l_len, l_wid, l_rot, is_top in leaves:
        ca, sa = math.cos(l_rot), math.sin(l_rot)
        rad = max(l_len, l_wid) + 2.0
        x0, x1 = max(2, int(lx - rad)), min(gs - 3, int(lx + rad))
        y0, y1 = max(2, int(ly - rad)), min(gs - 3, int(ly + rad))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px = x - lx
                py = y - ly
                u = (px * ca + py * sa) / l_len
                v = (-px * sa + py * ca) / l_wid
                # Pointed leaf equation: wider near base, pointed tip
                pinch = 1.0 - 0.32 * max(0.0, u)
                d = (u * u) + (v / max(0.25, pinch)) ** 2
                if d <= 1.0:
                    lum = (0.58 if is_top else 0.44) - 0.32 * (y / gs - 0.42) - 0.12 * (x / gs - 0.5) - 0.24 * d
                    bayer = (((x ^ y) & 1) - 0.5) * 0.14
                    idx = int(np.clip((lum + bayer) * len(shades), 0, len(shades) - 1))
                    col = shades[idx]
                    al[y, x] = (col[0], col[1], col[2], 255)
                    h[y, x] = 0.60 + (1.0 - d) * 0.25

    # Clean 1px dark green-charcoal outline around leaf canopy silhouette
    alpha_mask = al[:, :, 3] > 0
    pad = np.pad(alpha_mask, 1, mode="constant", constant_values=False)
    border = (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]) & (~alpha_mask)
    al[border] = (14, 24, 22, 255)

    _save_pbr("foliage_leaves", al, h, r, normal_strength=1.05, mode="RGBA")


def build_special_textures() -> None:
    # 1. Warm leaded-glass window_glow (crisp amber gradient + diamond muntins)
    win = Image.new("RGB", (64, 64), (192, 108, 34))
    d = ImageDraw.Draw(win)
    d.rectangle([4, 4, 59, 59], fill=(228, 146, 52))
    d.rectangle([12, 12, 51, 51], fill=(246, 182, 78))
    d.rectangle([20, 20, 43, 43], fill=(252, 204, 112))
    # Dark oak frame + center cross + diamond muntin bars
    d.rectangle([0, 0, 63, 3], fill=(32, 22, 18))
    d.rectangle([0, 60, 63, 63], fill=(32, 22, 18))
    d.rectangle([0, 0, 3, 63], fill=(32, 22, 18))
    d.rectangle([60, 0, 63, 63], fill=(32, 22, 18))
    d.rectangle([30, 0, 33, 63], fill=(34, 24, 20))
    d.rectangle([0, 30, 63, 33], fill=(34, 24, 20))
    win.resize((128, 128), Image.Resampling.NEAREST).save(TEX_DIR / "window_glow.png")

    # 2. parchment_board.png (study notice board with 4 crisp pixel-art posters & diagrams)
    pb = Image.new("RGB", (128, 96), (48, 44, 42))
    pd = ImageDraw.Draw(pb)
    # Cork/slate pinboard backing with subtle dots
    for yy in range(4, 92, 4):
        for xx in range(4, 124, 4):
            pd.point((xx, yy), fill=(58, 52, 50))
    # Wooden border
    pd.rectangle([0, 0, 127, 95], outline=(62, 40, 24), width=3)

    # Poster 1 (left: wanted/alchemical circle poster)
    pd.rectangle([8, 10, 40, 56], fill=(214, 194, 152), outline=(92, 68, 44))
    pd.ellipse([14, 18, 34, 38], outline=(112, 34, 30), width=2)
    pd.line([(16, 44), (34, 44)], fill=(68, 48, 32))
    pd.line([(16, 49), (30, 49)], fill=(68, 48, 32))
    pd.rectangle([22, 11, 25, 13], fill=(168, 36, 36))

    # Poster 2 (center-top: anatomical/boss diagram)
    pd.rectangle([48, 12, 82, 50], fill=(224, 208, 174), outline=(98, 76, 52))
    pd.ellipse([58, 18, 72, 30], fill=(138, 62, 54))
    pd.rectangle([60, 30, 70, 42], fill=(64, 52, 72))
    pd.rectangle([63, 13, 66, 15], fill=(168, 36, 36))

    # Poster 3 (bottom-left tilted note)
    pd.rectangle([38, 56, 76, 86], fill=(208, 186, 140), outline=(88, 66, 42))
    for ly in (63, 68, 73, 78):
        pd.line([(44, ly), (70, ly)], fill=(54, 40, 28))
    pd.rectangle([55, 57, 58, 59], fill=(184, 146, 48))

    # Poster 4 (right: wax-sealed scroll chart)
    pd.rectangle([88, 14, 120, 74], fill=(218, 200, 162), outline=(94, 72, 46))
    pd.line([(94, 24), (114, 24)], fill=(122, 38, 32), width=2)
    for ly in (32, 38, 44, 50, 56):
        pd.line([(94, ly), (112, ly)], fill=(64, 48, 34))
    pd.ellipse([104, 60, 113, 69], fill=(154, 34, 34))

    pb.resize((256, 192), Image.Resampling.NEAREST).save(TEX_DIR / "parchment_board.png")

    # 3. Water normal maps (ensure present & crisp)
    for idx, freq_x, freq_y, phase in [("a", 3.0, 5.0, 0.0), ("b", 4.0, 3.0, 1.3)]:
        yy, xx = np.mgrid[0:128, 0:128]
        u = xx / 128.0 * 2.0 * math.pi
        v = yy / 128.0 * 2.0 * math.pi
        w = (
            0.5 * np.sin(u * freq_x + v * 2.0 + phase)
            + 0.35 * np.cos(v * freq_y - u * 2.0)
            + 0.15 * np.sin(u * 7.0 + v * 6.0)
        )
        nimg, _ = compute_sobel_normal_and_roughness(w * 0.5 + 0.5, np.full_like(w, 0.1), strength=2.2)
        nimg.save(TEX_DIR / f"water_normal_{idx}.png")


def build_decals() -> None:
    """5 crisp RGBA Decal textures in res://assets/textures/decals/."""
    sz = 128
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    nx = (xx - sz * 0.5) / (sz * 0.5)
    ny = (yy - sz * 0.5) / (sz * 0.5)
    rad = np.sqrt(nx * nx + ny * ny)
    qn = _quant_noise(sz, 840, 2)

    # 1. decal_ao_round.png — soft grounding contact shadow
    ao = np.zeros((sz, sz, 4), dtype=np.uint8)
    ao[:, :, 0] = 14
    ao[:, :, 1] = 10
    ao[:, :, 2] = 22
    falloff = np.clip(1.0 - rad, 0.0, 1.0) ** 1.75
    ao[:, :, 3] = np.clip(falloff * 184.0, 0, 255).astype(np.uint8)
    Image.fromarray(ao, "RGBA").save(DECALS_DIR / "decal_ao_round.png")

    # 2. decal_ao_wall_seam.png — dark baseboard gradient fading smoothly across Y
    seam = np.zeros((sz, sz, 4), dtype=np.uint8)
    seam[:, :, 0] = 12
    seam[:, :, 1] = 8
    seam[:, :, 2] = 18
    # Peak along y=0 edge, fading smoothly to y=sz
    t_y = np.clip(1.0 - (yy / (sz * 0.85)), 0.0, 1.0) ** 1.6
    # Fade softly at X ends so consecutive wall decals overlap seamlessly
    t_x = np.clip(np.maximum(0.0, np.sin(np.clip(xx / (sz - 1), 0.0, 1.0) * math.pi)) ** 0.4, 0.0, 1.0)
    seam[:, :, 3] = np.clip(t_y * t_x * 190.0, 0, 255).astype(np.uint8)
    Image.fromarray(seam, "RGBA").save(DECALS_DIR / "decal_ao_wall_seam.png")

    # 3. decal_plaster_patch.png — irregular jagged aged mortar/plaster patch
    pl = np.zeros((sz, sz, 4), dtype=np.uint8)
    blob = rad + qn * 0.24 + 0.12 * np.sin(xx * 0.14) * np.cos(yy * 0.16)
    mask_p = blob < 0.72
    pl[:, :, 0] = np.clip(146 + qn * 14, 0, 255).astype(np.uint8)
    pl[:, :, 1] = np.clip(132 + qn * 12, 0, 255).astype(np.uint8)
    pl[:, :, 2] = np.clip(108 + qn * 10, 0, 255).astype(np.uint8)
    edge_p = np.clip((0.74 - blob) * 4.5, 0.0, 1.0)
    pl[:, :, 3] = np.where(mask_p, np.clip(edge_p * 205.0, 0, 255), 0).astype(np.uint8)
    Image.fromarray(pl, "RGBA").save(DECALS_DIR / "decal_plaster_patch.png")

    # 4. decal_moss_grime.png — irregular damp mossy grime for fountain/walls/ruins
    ms = np.zeros((sz, sz, 4), dtype=np.uint8)
    blob_m = rad + qn * 0.28 + 0.14 * np.cos(xx * 0.12 - yy * 0.10)
    ms[:, :, 0] = np.clip(38 + qn * 10, 0, 255).astype(np.uint8)
    ms[:, :, 1] = np.clip(58 + qn * 14, 0, 255).astype(np.uint8)
    ms[:, :, 2] = np.clip(36 + qn * 8, 0, 255).astype(np.uint8)
    edge_m = np.clip((0.76 - blob_m) * 3.2, 0.0, 1.0)
    ms[:, :, 3] = np.clip(edge_m * 165.0, 0, 255).astype(np.uint8)
    Image.fromarray(ms, "RGBA").save(DECALS_DIR / "decal_moss_grime.png")

    # 5. decal_arena_scuff.png — scuffed battle ring & scorches for Colosseum sand
    sc = np.zeros((sz, sz, 4), dtype=np.uint8)
    ring = np.exp(-((rad - 0.58) ** 2) / 0.025)
    center_wear = np.clip(1.0 - rad * 1.15, 0.0, 1.0) * 0.65
    streaks = np.clip(0.5 + 0.5 * np.sin(xx * 0.22 + yy * 0.14 + qn * 2.5), 0.0, 1.0)
    alpha_sc = np.clip((ring * 0.72 + center_wear) * (0.55 + 0.45 * streaks) * (rad < 0.96), 0.0, 1.0)
    sc[:, :, 0] = np.clip(74 + qn * 12, 0, 255).astype(np.uint8)
    sc[:, :, 1] = np.clip(52 + qn * 10, 0, 255).astype(np.uint8)
    sc[:, :, 2] = np.clip(34 + qn * 6, 0, 255).astype(np.uint8)
    sc[:, :, 3] = np.clip(alpha_sc * 155.0, 0, 255).astype(np.uint8)
    Image.fromarray(sc, "RGBA").save(DECALS_DIR / "decal_arena_scuff.png")

    print("[OK] Generated 5 RGBA decals in res://assets/textures/decals/")


def main() -> None:
    build_brick_wall()
    build_interior_flagstone()
    build_interior_wood()
    build_rug_fabric()
    build_cobblestone_and_bridge()
    build_masonry_sets()
    build_arena_sand()
    build_magitek_ruins_sets()
    build_foliage_leaves_rgba()
    build_special_textures()
    build_decals()
    print("[OK] Sprint 7 PBR Textures 2.0 + Decals upgrade complete.")


if __name__ == "__main__":
    main()
