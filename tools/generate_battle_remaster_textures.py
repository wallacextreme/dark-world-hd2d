"""
Dark World — Battle Visual Remaster Texture & Particle Generator
Creates:
  1. Soft VFX / atmospheric particle sprites in assets/textures/vfx/
     - soft_mote.png (32x32 RGBA)
     - soft_spark.png (32x32 RGBA)
     - soft_smoke.png (64x64 RGBA)
     - contact_shadow.png (64x64 RGBA)
  2. New battle decals in assets/textures/decals/
     - decal_battle_crack.png (128x128 RGBA)
     - decal_arcane_seal.png (256x256 RGBA)
     - decal_damp_stain.png (128x128 RGBA)
  3. Remastered PBR floor & wall sets in assets/textures/ (256x256 from 128x128 NEAREST):
     - cobblestone (+ _normal, _roughness): irregular multi-width warm-cool ashlar flagstones
     - ruins_floor_tile (+ _normal, _roughness): dark basalt-slate monumental slabs w/ antique bronze inlay
     - ruins_stone (+ _normal, _roughness): warm weathered sandstone-granite ashlar blocks
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
TEX_DIR = ROOT / "assets" / "textures"
VFX_TEX_DIR = TEX_DIR / "vfx"
DECALS_DIR = TEX_DIR / "decals"

for d in (TEX_DIR, VFX_TEX_DIR, DECALS_DIR):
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
    strength: float = 0.95,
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
    rgb = np.stack(
        [
            ((nx / norm * 0.5 + 0.5) * 255.0).clip(0, 255),
            ((ny / norm * 0.5 + 0.5) * 255.0).clip(0, 255),
            ((nz / norm * 0.5 + 0.5) * 255.0).clip(0, 255),
        ],
        axis=-1,
    ).astype(np.uint8)
    r_u8 = np.clip(rough_map * 255.0, 28, 248).astype(np.uint8)
    rough_rgb = np.stack([r_u8, r_u8, r_u8], axis=-1)
    return Image.fromarray(rgb, "RGB"), Image.fromarray(rough_rgb, "RGB")


def _upscale_nearest_2x(arr: np.ndarray) -> np.ndarray:
    return np.repeat(np.repeat(arr, 2, axis=0), 2, axis=1)


def _save_pbr(name: str, albedo: np.ndarray, h: np.ndarray, rough: np.ndarray, normal_strength: float = 0.90) -> None:
    al_up = _upscale_nearest_2x(albedo.clip(0, 255).astype(np.uint8))
    h_up = _upscale_nearest_2x(h.astype(np.float32))
    r_up = _upscale_nearest_2x(rough.astype(np.float32))
    norm_img, rough_img = compute_sobel_normal_and_roughness(h_up, r_up, strength=normal_strength)
    Image.fromarray(al_up, "RGB").save(TEX_DIR / f"{name}.png")
    norm_img.save(TEX_DIR / f"{name}_normal.png")
    rough_img.save(TEX_DIR / f"{name}_roughness.png")


def _quant_noise(gs: int, seed: int, scale: int = 2) -> np.ndarray:
    rng = np.random.default_rng(seed)
    small = rng.uniform(-1.0, 1.0, (gs // scale, gs // scale)).astype(np.float32)
    return np.repeat(np.repeat(small, scale, axis=0), scale, axis=1)


def _tileable_fbm(gs: int, seed: int) -> np.ndarray:
    yy, xx = np.mgrid[0:gs, 0:gs].astype(np.float32)
    u = xx * (2.0 * math.pi / gs)
    v = yy * (2.0 * math.pi / gs)
    rng = np.random.default_rng(seed)
    p1, p2, p3 = rng.uniform(0, 6.28, 3)
    val = (
        0.50 * np.sin(u * 1.0 + p1) * np.cos(v * 1.0 + p2)
        + 0.30 * np.sin(u * 2.0 - v * 1.0 + p2)
        + 0.20 * np.cos(u * 3.0 + v * 2.0 + p3)
    )
    return (val * 0.5 + 0.5).astype(np.float32)


def build_soft_vfx_particles() -> None:
    # 1. soft_mote.png (32x32 RGBA) — smooth radial glowing mote with alpha 0 at border
    sz = 32
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    cx = (sz - 1) * 0.5
    rad = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cx) / cx) ** 2)
    core = np.clip(1.0 - rad / 0.38, 0.0, 1.0) ** 1.6
    halo = np.clip(1.0 - rad / 0.96, 0.0, 1.0) ** 2.4
    alpha = np.clip(core * 0.85 + halo * 0.55, 0.0, 1.0)
    alpha[rad >= 0.96] = 0.0
    mote = np.zeros((sz, sz, 4), dtype=np.uint8)
    mote[:, :, 0] = 255
    mote[:, :, 1] = np.clip(238 + core * 17, 0, 255).astype(np.uint8)
    mote[:, :, 2] = np.clip(208 + core * 47, 0, 255).astype(np.uint8)
    mote[:, :, 3] = (alpha * 255.0).astype(np.uint8)
    Image.fromarray(mote, "RGBA").save(VFX_TEX_DIR / "soft_mote.png")

    # 2. soft_spark.png (32x32 RGBA) — crisp star-diamond spark with soft halo
    dx = np.abs(xx - cx) / cx
    dy = np.abs(yy - cx) / cx
    star_h = np.exp(-(dy * dy) / 0.018) * np.clip(1.0 - dx / 0.95, 0.0, 1.0) ** 1.4
    star_v = np.exp(-(dx * dx) / 0.018) * np.clip(1.0 - dy / 0.95, 0.0, 1.0) ** 1.4
    diamond = np.clip(1.0 - (dx + dy) / 0.85, 0.0, 1.0) ** 1.8
    soft_bg = np.clip(1.0 - rad / 0.94, 0.0, 1.0) ** 2.8 * 0.45
    sa = np.clip(np.maximum(np.maximum(star_h, star_v) * 0.92, diamond) + soft_bg, 0.0, 1.0)
    sa[rad >= 0.96] = 0.0
    spark = np.zeros((sz, sz, 4), dtype=np.uint8)
    spark[:, :, 0] = 255
    spark[:, :, 1] = 255
    spark[:, :, 2] = 255
    spark[:, :, 3] = (sa * 255.0).astype(np.uint8)
    Image.fromarray(spark, "RGBA").save(VFX_TEX_DIR / "soft_spark.png")

    # 3. soft_smoke.png (64x64 RGBA) — soft layered organic smoke puff
    ssz = 64
    yy, xx = np.mgrid[0:ssz, 0:ssz].astype(np.float32)
    sc = (ssz - 1) * 0.5
    srad = np.sqrt(((xx - sc) / sc) ** 2 + ((yy - sc) / sc) ** 2)
    puff = np.zeros((ssz, ssz), dtype=np.float32)
    for ox, oy, r_mul, w_mul in [
        (0.0, 0.0, 0.72, 0.65),
        (-0.22, -0.10, 0.52, 0.45),
        (0.24, -0.06, 0.50, 0.42),
        (-0.12, 0.22, 0.46, 0.40),
        (0.16, 0.18, 0.48, 0.38),
    ]:
        d = np.sqrt(((xx - sc) / sc - ox) ** 2 + ((yy - sc) / sc - oy) ** 2)
        puff = np.maximum(puff, np.clip(1.0 - d / r_mul, 0.0, 1.0) ** 1.7 * w_mul)
    qn = _quant_noise(ssz, 912, 2)
    sm_alpha = np.clip(puff * (0.86 + qn * 0.16) * np.clip(1.0 - srad / 0.97, 0.0, 1.0) ** 0.85, 0.0, 1.0)
    sm_alpha[srad >= 0.97] = 0.0
    smoke = np.zeros((ssz, ssz, 4), dtype=np.uint8)
    shade = np.clip(215 + qn * 22 + puff * 28, 170, 255).astype(np.uint8)
    smoke[:, :, 0] = shade
    smoke[:, :, 1] = shade
    smoke[:, :, 2] = np.clip(shade.astype(np.int32) + 6, 0, 255).astype(np.uint8)
    smoke[:, :, 3] = (sm_alpha * 205.0).astype(np.uint8)
    Image.fromarray(smoke, "RGBA").save(VFX_TEX_DIR / "soft_smoke.png")

    # 4. contact_shadow.png (64x64 RGBA) — elliptical grounding shadow for sprites
    cs_alpha = np.clip(1.0 - srad / 0.96, 0.0, 1.0) ** 1.9
    cs_core = np.clip(1.0 - srad / 0.56, 0.0, 1.0) ** 1.4
    c_final = np.clip(cs_alpha * 0.72 + cs_core * 0.32, 0.0, 1.0)
    c_final[srad >= 0.96] = 0.0
    sh = np.zeros((ssz, ssz, 4), dtype=np.uint8)
    sh[:, :, 0] = 8
    sh[:, :, 1] = 10
    sh[:, :, 2] = 18
    sh[:, :, 3] = (c_final * 220.0).astype(np.uint8)
    Image.fromarray(sh, "RGBA").save(VFX_TEX_DIR / "contact_shadow.png")
    print("[OK] Generated 4 soft VFX/shadow sprites in assets/textures/vfx/")


def build_battle_decals() -> None:
    # 1. decal_battle_crack.png (128x128 RGBA)
    sz = 128
    img = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(1024)
    cx, cy = sz // 2, sz // 2
    for b_i in range(6):
        ang = b_i * (2.0 * math.pi / 6.0) + rng.uniform(-0.35, 0.35)
        px, py = float(cx), float(cy)
        segs = int(rng.integers(5, 8))
        for s_i in range(segs):
            step_len = float(rng.uniform(7.0, 12.0))
            nx = px + math.cos(ang) * step_len
            ny = py + math.sin(ang) * step_len
            width = max(1, 3 - s_i // 2)
            a_val = max(40, 185 - s_i * 22)
            draw.line([(px, py), (nx, ny)], fill=(18, 16, 22, a_val), width=width)
            draw.line([(px + 1, py + 1), (nx + 1, ny + 1)], fill=(135, 125, 110, int(a_val * 0.25)), width=1)
            if s_i in (2, 3) and rng.random() > 0.35:
                bang = ang + rng.choice([-0.65, 0.65])
                bx = nx + math.cos(bang) * 10.0
                by = ny + math.sin(bang) * 10.0
                draw.line([(nx, ny), (bx, by)], fill=(20, 18, 24, int(a_val * 0.72)), width=1)
            px, py = nx, ny
            ang += float(rng.uniform(-0.42, 0.42))
    # Subtle dusty crater center
    cr_arr = np.array(img, dtype=np.float32)
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    rad = np.sqrt(((xx - cx) / 28.0) ** 2 + ((yy - cy) / 28.0) ** 2)
    dust = np.clip(1.0 - rad, 0.0, 1.0) ** 2.2 * 95.0
    cr_arr[:, :, 3] = np.clip(np.maximum(cr_arr[:, :, 3], dust), 0, 255)
    mask_d = (cr_arr[:, :, 0] == 0) & (dust > 1.0)
    cr_arr[mask_d, 0] = 28
    cr_arr[mask_d, 1] = 24
    cr_arr[mask_d, 2] = 26
    Image.fromarray(cr_arr.astype(np.uint8), "RGBA").save(DECALS_DIR / "decal_battle_crack.png")

    # 2. decal_arcane_seal.png (256x256 RGBA) — weathered ancient carved bronze/slate ring (subtle!)
    asz = 256
    seal = Image.new("RGBA", (asz, asz), (0, 0, 0, 0))
    sd = ImageDraw.Draw(seal)
    ac = asz // 2
    # Outer weathered double rings
    sd.ellipse([18, 18, asz - 18, asz - 18], outline=(138, 110, 68, 108), width=4)
    sd.ellipse([28, 28, asz - 28, asz - 28], outline=(92, 118, 134, 82), width=2)
    sd.ellipse([54, 54, asz - 54, asz - 54], outline=(126, 98, 60, 96), width=3)
    sd.ellipse([96, 96, asz - 96, asz - 96], outline=(82, 104, 122, 68), width=2)
    # 8-point ancient compass star lines
    for i in range(8):
        a = i * math.pi * 0.25
        x1, y1 = ac + math.cos(a) * 32, ac + math.sin(a) * 32
        x2, y2 = ac + math.cos(a) * 102, ac + math.sin(a) * 102
        sd.line([(x1, y1), (x2, y2)], fill=(124, 98, 62, 76), width=2)
        # Carved glyph ticks between rings
        ga = a + math.pi * 0.125
        gx1, gy1 = ac + math.cos(ga) * 80, ac + math.sin(ga) * 80
        gx2, gy2 = ac + math.cos(ga) * 94, ac + math.sin(ga) * 94
        sd.line([(gx1, gy1), (gx2, gy2)], fill=(154, 124, 78, 92), width=3)
    # Diamond rotated square connecting outer ring
    for rot_off in (0.0, math.pi * 0.25):
        pts = [
            (ac + math.cos(rot_off + k * math.pi * 0.5) * 74, ac + math.sin(rot_off + k * math.pi * 0.5) * 74)
            for k in range(4)
        ]
        sd.polygon(pts, outline=(128, 102, 66, 78))
    # Subtle wear breakup mask so it looks ancient & etched into stone
    s_arr = np.array(seal, dtype=np.float32)
    wear = _tileable_fbm(asz, 1088)
    s_arr[:, :, 3] *= np.clip(0.55 + wear * 0.55, 0.25, 1.0)
    Image.fromarray(s_arr.clip(0, 255).astype(np.uint8), "RGBA").save(DECALS_DIR / "decal_arcane_seal.png")

    # 3. decal_damp_stain.png (128x128 RGBA) — irregular damp dark patch w/ faint olive moss edge
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    nx = (xx - sz * 0.5) / (sz * 0.5)
    ny = (yy - sz * 0.5) / (sz * 0.5)
    rad = np.sqrt(nx * nx + ny * ny)
    qn = _quant_noise(sz, 1110, 2)
    fbm = _tileable_fbm(sz, 1111)
    blob = rad + (fbm - 0.5) * 0.42 + qn * 0.10
    dm = np.zeros((sz, sz, 4), dtype=np.uint8)
    edge_band = (blob > 0.48) & (blob < 0.72)
    dm[:, :, 0] = np.where(edge_band, 44, 24)
    dm[:, :, 1] = np.where(edge_band, 52, 24)
    dm[:, :, 2] = np.where(edge_band, 38, 30)
    dm[:, :, 3] = np.clip((0.76 - blob) * 2.8, 0.0, 1.0).__mul__(130.0).astype(np.uint8)
    Image.fromarray(dm, "RGBA").save(DECALS_DIR / "decal_damp_stain.png")
    print("[OK] Generated 3 battle decals in assets/textures/decals/")


def build_remastered_cobblestone() -> None:
    """
    Irregular multi-width warm-cool ashlar flagstones (eliminates harsh repetitive grid!).
    Palette blends warm taupe, cool slate, and muted umber with softened mortar seams.
    """
    gs = 128
    qn = _quant_noise(gs, 2001, 2)
    macro = _tileable_fbm(gs, 2002)
    h = np.full((gs, gs), 0.72, dtype=np.float32)
    r = np.full((gs, gs), 0.74, dtype=np.float32)
    al = np.zeros((gs, gs, 3), dtype=np.float32)

    palette = [
        np.array([92, 86, 90], dtype=np.float32),   # warm slate
        np.array([78, 80, 92], dtype=np.float32),   # cool grey-blue
        np.array([98, 90, 82], dtype=np.float32),   # weathered taupe
        np.array([84, 78, 80], dtype=np.float32),   # charcoal umber
        np.array([74, 76, 86], dtype=np.float32),   # muted slate
        np.array([104, 94, 86], dtype=np.float32),  # warm limestone
    ]
    mortar = np.array([48, 46, 52], dtype=np.float32)  # softened (not harsh black!)
    moss = np.array([50, 68, 46], dtype=np.float32)

    # Variable row heights summing exactly to 128 (tileable!)
    row_heights = [16, 12, 20, 14, 18, 16, 12, 20]
    row_widths = [
        [24, 18, 22, 16, 28, 20],
        [16, 20, 14, 22, 16, 20, 20],
        [28, 24, 20, 28, 28],
        [20, 16, 24, 18, 26, 24],
        [22, 26, 20, 22, 18, 20],
        [18, 24, 20, 22, 24, 20],
        [16, 18, 16, 22, 18, 20, 18],
        [26, 22, 28, 24, 28],
    ]
    row_offsets = [0, 10, 5, 14, 3, 12, 7, 17]

    y = 0
    for ri, rh in enumerate(row_heights):
        widths = row_widths[ri]
        off = row_offsets[ri]
        # Build column boundary lookup
        bounds = [0]
        for w_val in widths:
            bounds.append(bounds[-1] + w_val)
        for ly in range(rh):
            gy = y + ly
            for gx in range(gs):
                sx = (gx + off) % gs
                ci = 0
                while ci < len(widths) - 1 and sx >= bounds[ci + 1]:
                    ci += 1
                lx = sx - bounds[ci]
                cw = widths[ci]
                # Soft organic corner rounding & occasional weathered gap
                edge_d = min(lx, cw - 1 - lx) + min(ly, rh - 1 - ly)
                is_mortar = (lx == 0 or ly == 0 or edge_d <= 1)
                if is_mortar:
                    h[gy, gx] = 0.34  # shallower recess -> less harsh shadow lines
                    r[gy, gx] = 0.90
                    has_moss = ((ri * 11 + ci * 17 + gx * 3 + gy) % 23 == 0)
                    al[gy, gx] = (moss if has_moss else mortar) + qn[gy, gx] * 3.5
                else:
                    base = palette[(ri * 13 + ci * 29 + (ri ^ ci)) % len(palette)]
                    bevel = 1.07 if (ly == 1 or lx == 1) else (0.91 if (ly == rh - 1 or lx == cw - 1) else 1.0)
                    # Occasional subtle hairline crack
                    crack = ((ri * 7 + ci * 19) % 6 == 0) and abs(lx - (cw // 2 + int(math.sin(ly * 0.5)))) == 0 and 2 < ly < rh - 3
                    if crack:
                        h[gy, gx] = 0.48
                        al[gy, gx] = base * 0.78
                        r[gy, gx] = 0.88
                    else:
                        h[gy, gx] = 0.72 + qn[gy, gx] * 0.045 + (macro[gy, gx] - 0.5) * 0.08
                        warm_shift = np.array([6.0, 2.0, -4.0], dtype=np.float32) * (macro[gy, gx] - 0.5)
                        al[gy, gx] = base * bevel + qn[gy, gx] * 4.5 + warm_shift
                        r[gy, gx] = np.clip(0.56 + ((ri * 5 + ci * 11) % 4) * 0.08 + qn[gy, gx] * 0.04, 0.44, 0.88)
        y += rh

    _save_pbr("cobblestone", al, h, r, normal_strength=0.72)


def build_remastered_ruins_sets() -> None:
    gs = 128
    # 1. ruins_floor_tile — Dark monumental basalt-slate slabs w/ tarnished antique-bronze corner inlays
    qn = _quant_noise(gs, 2010, 2)
    macro = _tileable_fbm(gs, 2011)
    al = np.zeros((gs, gs, 3), dtype=np.float32)
    h = np.full((gs, gs), 0.68, dtype=np.float32)
    r = np.full((gs, gs), 0.62, dtype=np.float32)

    slabs = [
        np.array([44, 48, 58], dtype=np.float32),
        np.array([38, 42, 52], dtype=np.float32),
        np.array([50, 52, 60], dtype=np.float32),
        np.array([42, 44, 50], dtype=np.float32),
    ]
    bronze_inlay = np.array([112, 86, 54], dtype=np.float32)
    grout = np.array([26, 28, 36], dtype=np.float32)

    for y in range(gs):
        row = y // 32
        ly = y % 32
        off = 16 if (row % 2 == 1) else 0
        for x in range(gs):
            sx = (x + off) % gs
            col = sx // 32
            lx = sx % 32
            edge_d = min(lx, 31 - lx) + min(ly, 31 - ly)
            if lx == 0 or ly == 0 or edge_d <= 1:
                h[y, x] = 0.30
                r[y, x] = 0.90
                al[y, x] = grout + qn[y, x] * 2.5
            elif ((lx in (4, 5) or lx in (26, 27)) and (ly in (4, 5) or ly in (26, 27))):
                # Tarnished antique-bronze corner stud inlay (restrained, non-repetitive)
                h[y, x] = 0.76
                r[y, x] = 0.36
                al[y, x] = bronze_inlay * (0.92 + 0.14 * macro[y, x])
            else:
                base = slabs[(row * 7 + col * 19) % len(slabs)]
                bevel = 1.07 if (ly == 1 or lx == 1) else (0.90 if (ly == 31 or lx == 31) else 1.0)
                crack = ((row * 5 + col * 13) % 4 == 0) and abs(lx - ly) == 0 and 6 < lx < 22
                if crack:
                    h[y, x] = 0.44
                    al[y, x] = base * 0.72
                    r[y, x] = 0.88
                else:
                    h[y, x] = 0.68 + qn[y, x] * 0.04
                    al[y, x] = (base + qn[y, x] * 4.0 + (macro[y, x] - 0.5) * 8.0) * bevel
                    r[y, x] = np.clip(0.50 + ((row + col) % 3) * 0.10 + qn[y, x] * 0.04, 0.38, 0.84)
    _save_pbr("ruins_floor_tile", al, h, r, normal_strength=0.80)

    # 2. ruins_stone — Warm weathered sandstone-granite ashlar blocks (pops clearly against dark floor!)
    qn = _quant_noise(gs, 2020, 2)
    macro = _tileable_fbm(gs, 2021)
    al = np.zeros((gs, gs, 3), dtype=np.float32)
    h = np.full((gs, gs), 0.72, dtype=np.float32)
    r = np.full((gs, gs), 0.84, dtype=np.float32)

    wall_pal = [
        np.array([98, 88, 78], dtype=np.float32),
        np.array([88, 80, 74], dtype=np.float32),
        np.array([110, 98, 86], dtype=np.float32),
        np.array([84, 78, 76], dtype=np.float32),
        np.array([104, 90, 76], dtype=np.float32),
    ]
    wmort = np.array([44, 38, 36], dtype=np.float32)
    moss = np.array([54, 72, 48], dtype=np.float32)

    row_h = [16, 20, 12, 16, 20, 14, 16, 14]
    y = 0
    for ri, rh in enumerate(row_h):
        cw = 32 if (ri % 2 == 0) else 24
        off = 12 if (ri % 2 == 1) else 0
        for ly in range(rh):
            gy = y + ly
            for gx in range(gs):
                sx = (gx + off) % gs
                col = sx // cw
                lx = sx % cw
                if lx == 0 or ly == 0:
                    h[gy, gx] = 0.28
                    r[gy, gx] = 0.94
                    has_moss = (ri in (4, 5, 6, 7)) and ((gx * 7 + gy * 13) % 19 == 0)
                    al[gy, gx] = (moss if has_moss else wmort) + qn[gy, gx] * 3.0
                else:
                    base = wall_pal[(ri * 11 + col * 23) % len(wall_pal)]
                    bevel = 1.09 if (ly == 1 or lx == 1) else (0.87 if (ly == rh - 1 or lx == cw - 1) else 1.0)
                    streak = 0.86 + 0.14 * math.sin(gx * 0.21 + macro[gy, gx] * 2.5)
                    # Subtle weathered crack
                    fiss = ((ri * 7 + col * 11) % 5 == 0) and lx in (cw // 2, cw // 2 + 1) and 2 <= ly <= rh - 4
                    if fiss:
                        h[gy, gx] = 0.42
                        al[gy, gx] = base * 0.68
                    else:
                        h[gy, gx] = 0.72 + qn[gy, gx] * 0.05
                        al[gy, gx] = (base + qn[gy, gx] * 4.5) * bevel * streak
                        r[gy, gx] = np.clip(0.76 + qn[gy, gx] * 0.06, 0.60, 0.94)
        y += rh
    _save_pbr("ruins_stone", al, h, r, normal_strength=1.08)


def build_cobble_noise_lut() -> None:
    """
    256x256 tileable RGB noise LUT for wet_cobblestone.gdshader.
    Replaces 6 value_noise / 24 hash21 ALU calls per fragment with 1 texture lookup:
      R = dual-frequency fbm_macro
      G = 3-octave fbm_puddle
      B = grime/moss hollow mask
    """
    gs = 256
    yy, xx = np.mgrid[0:gs, 0:gs].astype(np.float32)
    u = xx * (2.0 * math.pi / gs)
    v = yy * (2.0 * math.pi / gs)

    # Periodic multi-frequency harmonic fields (smooth, zero tiling seams)
    def _field(freqs: list[tuple[float, float, float, float, float]]) -> np.ndarray:
        acc = np.zeros((gs, gs), dtype=np.float32)
        wsum = 0.0
        for fx, fy, phx, phy, w in freqs:
            acc += w * (np.sin(u * fx + v * fy + phx) * np.cos(u * fy - v * fx + phy) * 0.5 + 0.5)
            wsum += w
        return np.clip(acc / max(1e-6, wsum), 0.0, 1.0)

    macro = _field([
        (1.0, 0.0, 0.4, 1.1, 0.42),
        (1.0, 1.0, 2.3, 0.7, 0.28),
        (2.0, -1.0, 1.5, 2.8, 0.18),
        (3.0, 2.0, 4.1, 0.2, 0.12),
    ])
    puddle = _field([
        (2.0, 1.0, 0.9, 2.1, 0.40),
        (3.0, -2.0, 3.2, 1.4, 0.28),
        (5.0, 3.0, 1.7, 4.6, 0.18),
        (7.0, -4.0, 5.1, 2.9, 0.14),
    ])
    grime = _field([
        (3.0, 1.0, 2.7, 0.5, 0.46),
        (4.0, -3.0, 0.8, 3.4, 0.30),
        (6.0, 5.0, 4.4, 1.2, 0.24),
    ])

    # Subtle contrast expansion so puddle thresholds match procedural fbm range [0.2..0.85]
    def _stretch(arr: np.ndarray, lo: float = 0.05, hi: float = 0.95) -> np.ndarray:
        mn, mx = float(arr.min()), float(arr.max())
        return np.clip(lo + (arr - mn) / max(1e-5, mx - mn) * (hi - lo), 0.0, 1.0)

    lut = np.stack([
        (_stretch(macro, 0.08, 0.92) * 255.0).astype(np.uint8),
        (_stretch(puddle, 0.10, 0.90) * 255.0).astype(np.uint8),
        (_stretch(grime, 0.05, 0.95) * 255.0).astype(np.uint8),
    ], axis=-1)
    out_path = TEX_DIR / "noise_cobble_lut.png"
    Image.fromarray(lut, "RGB").save(out_path)
    print(f"[OK] Generated {out_path.name} (256x256 tileable RGB LUT)")


def main() -> None:
    if "--lut-only" in sys.argv:
        build_cobble_noise_lut()
        return
    build_soft_vfx_particles()
    build_battle_decals()
    build_remastered_cobblestone()
    build_remastered_ruins_sets()
    build_cobble_noise_lut()
    print("[OK] Battle visual remaster textures generated cleanly.")


if __name__ == "__main__":
    main()
