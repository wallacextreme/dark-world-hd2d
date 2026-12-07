"""Organic Concept-to-3D HD-2D Pixel Art & Bestiary GLB Pipeline (Blender 5.3).

Transforms an original 2D Concept Art (`concept_master.png`) + enemy queue metadata into:
  1. Cleaned RGBA silhouette + smooth 3D relief depth map + emissive core mask
  2. Closed, sculpted 3D mesh (<= 12,000 tris) + smooth-weighted Armature in Blender 5.3
  3. 28-frame (7x4) CONSTANT-keyframed combat animation & 3-pass orthographic bake
     (Albedo + HD2D_Emissive AOV + HD2D_Normal AOV)
  4. Bayer-quantized pixel-art sheets (`*_sheet_v2.png`, `*_emissive_v2.png`, `*_normal_v2.png`),
     clean PBR `.glb` (`assets/models/enemies/<id>/<id>.glb`), editable `.blend`, and `boss_spec.json`

Usage:
  python tools/concept_to_3d_pixel_pipeline.py --enemy-id soldado_imperial
  python tools/concept_to_3d_pixel_pipeline.py --enemy-id soldado_imperial --prep-only
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
QUEUE_PATH = ROOT / "docs" / "ENEMY_REMASTER_45_QUEUE.json"
TEMPLATE_BLEND = ROOT / "assets" / "3d" / "templates" / "hd2d_enemy_studio.blend"
REFS_DIR = ROOT / "references" / "remaster_45_refs"
BACKUPS_DIR = ROOT / "references" / "sprite_backups"
SPRITES_DIR = ROOT / "assets" / "sprites"
BLEND_DIR = ROOT / "assets" / "3d" / "enemies"
GLB_DIR = ROOT / "assets" / "models" / "enemies"
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"

TEXEL_METERS_PER_PX = 0.05
OVERSAMPLE = 4
ALPHA_THRESHOLD = 135

REGION_OUTLINE_BASE = {
    "Castelo Imperial": (26, 20, 42),
    "Valenfort": (24, 22, 42),
    "Estrada": (22, 24, 40),
    "Ruínas": (24, 24, 38),
    "Santuario": (28, 22, 46),
    "Floresta": (18, 28, 24),
    "Abismo": (34, 18, 38),
    "Torre": (30, 26, 48),
    "Fosso": (28, 18, 32),
    "Coliseu": (34, 24, 30),
}

ARCHETYPE_MAP = {
    "lobo_magitek": "quadruped",
    "arena_b4_sandlion": "quadruped",
    "arena_b1_behemoth": "quadruped",
    "arena_b3_drake": "flying",
    "arena_b6_phoenix": "flying",
    "espectro_eter": "floating",
    "sentinela_magitek": "hover_mech",
    "automato_bronze": "heavy_mech",
    "colosso_magitek": "heavy_mech",
}


def load_queue_enemy(enemy_id: str) -> Dict[str, Any]:
    q = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    for e in q["queue"]:
        if e["id"] == enemy_id:
            return e
    raise KeyError(f"Enemy '{enemy_id}' not found in {QUEUE_PATH}")


def parse_godot_color(col_str: str) -> Tuple[float, float, float]:
    if not col_str or "Color(" not in col_str:
        return (0.35, 0.88, 1.0)
    inner = col_str.split("Color(", 1)[1].split(")", 1)[0]
    parts = [float(x.strip()) for x in inner.split(",")]
    return (parts[0], parts[1], parts[2])


def get_region_dark_tint(region: str) -> Tuple[int, int, int]:
    low = (region or "").lower()
    for k, rgb in REGION_OUTLINE_BASE.items():
        if k.lower() in low:
            return rgb
    return (24, 22, 40)


# ============================================================================
# STAGE 1: PYTHON CONCEPT MATTING + SMOOTH 3D DEPTH + EMISSIVE MASK
# ============================================================================
def _flood_bg_mask(rgb: np.ndarray) -> np.ndarray:
    """Detect outer solid backdrop using border median color + BFS flood-fill (protects dark interior)."""
    import numpy as np

    h, w, _ = rgb.shape
    border_px = np.vstack([
        rgb[0:6, :, :].reshape(-1, 3),
        rgb[h - 6 : h, :, :].reshape(-1, 3),
        rgb[:, 0:6, :].reshape(-1, 3),
        rgb[:, w - 6 : w, :].reshape(-1, 3),
    ]).astype(np.float32)
    bg_med = np.median(border_px, axis=0)

    # Check if magenta/green screen chroma key is dominant
    is_magenta_bg = (bg_med[0] > 170 and bg_med[2] > 170 and bg_med[1] < 95)
    diff = np.linalg.norm(rgb.astype(np.float32) - bg_med[None, None, :], axis=2)

    if is_magenta_bg:
        # Magenta chroma distance + JPEG halo score catches border AND enclosed gaps (bowstring/legs)
        mag_score = rgb[:, :, 0].astype(np.float32) + rgb[:, :, 2].astype(np.float32) - 2.0 * rgb[:, :, 1].astype(np.float32)
        cand = (diff < 78.0) | (mag_score > 135.0)
    else:
        cand = diff < 44.0

    # Connected BFS from image perimeter so dark interior shadows never get keyed out
    visited = np.zeros((h, w), dtype=bool)
    dq = collections.deque()
    for x in range(w):
        for y in (0, h - 1):
            if cand[y, x] and not visited[y, x]:
                visited[y, x] = True
                dq.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if cand[y, x] and not visited[y, x]:
                visited[y, x] = True
                dq.append((y, x))

    while dq:
        cy, cx = dq.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and cand[ny, nx]:
                visited[ny, nx] = True
                dq.append((ny, nx))

    if is_magenta_bg:
        # Remove enclosed pure/JPEG magenta holes (inside bowstrings, arms, tails, legs)
        r_f = rgb[:, :, 0].astype(np.float32)
        g_f = rgb[:, :, 1].astype(np.float32)
        b_f = rgb[:, :, 2].astype(np.float32)
        mag_score = r_f + b_f - 2.0 * g_f
        interior_mag = (mag_score > 90.0) & (r_f > 125.0) & (b_f > 125.0) & (g_f < 110.0)
        visited = visited | interior_mag

    fg = ~visited
    # Keep largest connected foreground component (+ large accessories > 0.4% area)
    comp_id = np.zeros((h, w), dtype=np.int32)
    cid = 0
    keep = np.zeros((h, w), dtype=bool)
    total_fg = max(1, int(np.sum(fg)))
    for y in range(h):
        for x in range(w):
            if fg[y, x] and comp_id[y, x] == 0:
                cid += 1
                pts = []
                q = collections.deque([(y, x)])
                comp_id[y, x] = cid
                while q:
                    py, px = q.popleft()
                    pts.append((py, px))
                    for ny, nx in ((py - 1, px), (py + 1, px), (py, px - 1), (py, px + 1)):
                        if 0 <= ny < h and 0 <= nx < w and fg[ny, nx] and comp_id[ny, nx] == 0:
                            comp_id[ny, nx] = cid
                            q.append((ny, nx))
                if len(pts) >= max(45, int(total_fg * 0.005)):
                    for py, px in pts:
                        keep[py, px] = True

    # Defringe outer 1px edge if magenta/bright bg bled into anti-aliasing
    pad = np.pad(keep, 1, mode="constant", constant_values=False)
    eroded = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    fringe = keep & (~eroded)
    if is_magenta_bg:
        # Remove residual magenta fringe pixels completely
        mag_fringe = fringe & ((rgb[:, :, 0].astype(np.float32) + rgb[:, :, 2].astype(np.float32) - 2.0 * rgb[:, :, 1].astype(np.float32)) > 45.0)
        keep = keep & (~mag_fringe)

    return keep


def _defringe_rgb(rgb: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Replace 1-2px exterior magenta/halo fringe with clean interior ink or neutral despilled color."""
    import numpy as np

    pad1 = np.pad(mask, 1, mode="constant", constant_values=False)
    eroded1 = pad1[:-2, 1:-1] & pad1[2:, 1:-1] & pad1[1:-1, :-2] & pad1[1:-1, 2:]
    pad2 = np.pad(eroded1, 1, mode="constant", constant_values=False)
    eroded2 = pad2[:-2, 1:-1] & pad2[2:, 1:-1] & pad2[1:-1, :-2] & pad2[1:-1, 2:]
    border = mask & (~eroded2)

    out = rgb.copy()
    ys, xs = np.where(border)
    h, w = mask.shape
    for y, x in zip(ys, xs):
        r0, g0, b0 = float(out[y, x, 0]), float(out[y, x, 1]), float(out[y, x, 2])
        is_outer1 = not eroded1[y, x]
        is_mag_tint = (r0 > g0 + 22.0) and (b0 > g0 + 22.0)
        if not is_outer1 and not is_mag_tint:
            continue
        found = False
        for r in (1, 2, 3):
            y0, y1 = max(0, y - r), min(h, y + r + 1)
            x0, x1 = max(0, x - r), min(w, x + r + 1)
            sub_m = eroded2[y0:y1, x0:x1]
            if np.any(sub_m):
                out[y, x] = np.median(rgb[y0:y1, x0:x1][sub_m], axis=0).astype(np.uint8)
                found = True
                break
        if not found and is_mag_tint:
            # Despill magenta tint cleanly toward dark outline neutral
            lum = min(g0 + 8.0, 48.0)
            out[y, x] = (int(lum), int(lum * 0.9), int(min(255.0, lum * 1.15)))
        elif not found and is_outer1:
            out[y, x] = np.clip(rgb[y, x].astype(np.float32) * 0.65, 18, 240).astype(np.uint8)
    return out


def _compute_smooth_depth(clean_rgba: Any) -> Any:
    """Build smooth macro+micro sculptural depth map inside silhouette using exact Euclidean distance."""
    import numpy as np
    from PIL import Image, ImageFilter

    w_full, h_full = clean_rgba.size
    small = clean_rgba.resize((128, 128), Image.Resampling.BILINEAR)
    arr = np.array(small, dtype=np.uint8)
    mask = arr[:, :, 3] >= 128

    # Detect silhouette perimeter
    pad = np.pad(mask, 1, mode="constant", constant_values=False)
    interior = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    border = mask & (~interior)
    by, bx = np.where(border)
    my, mx = np.where(mask)

    edt = np.zeros((128, 128), dtype=np.float32)
    if len(by) > 0 and len(my) > 0:
        # Vectorized squared Euclidean distance to boundary
        dy = (my[:, None].astype(np.float32) - by[None, :].astype(np.float32)) ** 2
        dx = (mx[:, None].astype(np.float32) - bx[None, :].astype(np.float32)) ** 2
        dmin = np.sqrt(np.min(dy + dx, axis=1))
        max_d = max(4.0, float(np.percentile(dmin, 96)))
        edt[my, mx] = np.clip(dmin / max_d, 0.0, 1.0)

    # Organic dome volume curve + armor/cloth luminance sculpting
    lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]).astype(np.float32) / 255.0
    vol = np.power(edt, 0.55) * 0.78 + (lum * mask.astype(np.float32)) * 0.22
    vol = np.where(mask, np.clip(vol, 0.08, 1.0), 0.0)

    d_img = Image.fromarray(np.clip(vol * 255.0, 0, 255).astype(np.uint8), mode="L")
    d_img = d_img.filter(ImageFilter.GaussianBlur(radius=2.2))
    d_arr = np.where(mask, np.array(d_img, dtype=np.uint8), 0)
    d_full = Image.fromarray(d_arr, mode="L").resize((w_full, h_full), Image.Resampling.BICUBIC)
    return d_full


def _extract_emissive_mask(clean_rgba: Any, target_rgb_norm: Tuple[float, float, float]) -> Any:
    """Isolate strictly saturated self-luminous accents (visors, eyes, runes, cores), ignoring metal speculars."""
    import numpy as np
    from PIL import Image, ImageFilter

    arr = np.array(clean_rgba, dtype=np.uint8)
    mask = arr[:, :, 3] >= 128
    if not np.any(mask):
        return Image.new("RGBA", clean_rgba.size, (0, 0, 0, 0))

    rgb = arr[:, :, :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    sat = np.max(rgb, axis=2) - np.min(rgb, axis=2)
    tgt = np.array(target_rgb_norm, dtype=np.float32)
    tgt_n = tgt / max(0.01, np.linalg.norm(tgt))
    pix_n = rgb / np.maximum(0.01, np.linalg.norm(rgb, axis=2, keepdims=True))
    hue_sim = np.sum(pix_n * tgt_n[None, None, :], axis=2)

    h_img, w_img = lum.shape
    # Require high color saturation + bright luminance so steel/brass speculars never match
    chroma_ok = (sat >= 0.36) & (hue_sim >= 0.88) & (np.max(rgb, axis=2) >= 0.58)
    is_cyan_target = (tgt[1] > 0.65 and tgt[2] > 0.65 and tgt[0] < 0.55)
    is_fire_target = (tgt[0] > 0.70 and tgt[2] < 0.45)
    if is_cyan_target:
        # True glowing cyan has strong Green+Blue over Red (excludes cobalt armor, patina verdigris & steel rim highlights)
        cyan_pop = (np.minimum(rgb[:, :, 1], rgb[:, :, 2]) - rgb[:, :, 0])
        chroma_ok = chroma_ok & (rgb[:, :, 1] >= 0.65) & (rgb[:, :, 2] >= 0.75) & (cyan_pop >= 0.34)
    elif is_fire_target:
        # True fiery magma/crimson glow has bright Red channel strongly above Blue (excludes warm brown bronze shadows)
        chroma_ok = chroma_ok & (sat >= 0.38) & (rgb[:, :, 0] >= 0.72) & ((rgb[:, :, 0] - rgb[:, :, 2]) >= 0.32)

    score = np.where(mask & chroma_ok, (hue_sim ** 3) * sat * np.max(rgb, axis=2), 0.0)
    fg_area = max(1, int(np.sum(mask)))
    raw_glow = mask & chroma_ok & (score >= 0.06)

    # Filter connected components to drop stray 1-6px metal edge sparkles while keeping real visors/eyes/runes
    comp_map = np.zeros((h_img, w_img), dtype=np.int32)
    clean_glow = np.zeros((h_img, w_img), dtype=bool)
    cid = 0
    for y0, x0 in zip(*np.where(raw_glow)):
        if comp_map[y0, x0] != 0:
            continue
        cid += 1
        pts = []
        q = collections.deque([(int(y0), int(x0))])
        comp_map[y0, x0] = cid
        while q:
            py, px = q.popleft()
            pts.append((py, px))
            for ny, nx in ((py - 1, px), (py + 1, px), (py, px - 1), (py, px + 1)):
                if 0 <= ny < h_img and 0 <= nx < w_img and raw_glow[ny, nx] and comp_map[ny, nx] == 0:
                    comp_map[ny, nx] = cid
                    q.append((ny, nx))
        if len(pts) >= 10:
            for py, px in pts:
                clean_glow[py, px] = True

    if not np.any(clean_glow):
        clean_glow = raw_glow if np.any(raw_glow) else (mask & (score >= float(np.percentile(score[mask], 99.0))))

    # Smooth circular Gaussian halo expansion (zero blocky MaxFilter squares!) until >= 1.3% coverage
    glow_u8 = np.where(clean_glow, 255, 0).astype(np.uint8)
    for blur_r in (3.0, 5.0, 7.0):
        if float(np.sum(glow_u8 > 0)) / float(fg_area) * 100.0 >= 1.35:
            break
        blur_im = np.array(Image.fromarray(glow_u8, mode="L").filter(ImageFilter.GaussianBlur(radius=blur_r)), dtype=np.uint8)
        glow_u8 = np.where(mask & ((glow_u8 > 0) | (blur_im >= 42)), 255, 0).astype(np.uint8)

    glow_final = glow_u8 > 0
    em_arr = np.zeros((h_img, w_img, 4), dtype=np.uint8)
    tint_u8 = np.clip(np.round(tgt * 255.0), 40, 255).astype(np.uint8)
    # Softly attenuate glow brightness slightly toward edges so GLB & bloom never blow out pure white
    core_mask = clean_glow
    em_arr[glow_final, :3] = np.clip(tint_u8 * 0.72, 20, 220).astype(np.uint8)
    em_arr[core_mask, :3] = np.clip(rgb[core_mask] * 255.0 * 0.35 + tint_u8 * 0.65, 40, 240).astype(np.uint8)
    em_arr[glow_final, 3] = 255
    return Image.fromarray(em_arr, mode="RGBA")


def run_prep_stage(enemy_id: str) -> Path:
    import numpy as np
    from PIL import Image

    enemy = load_queue_enemy(enemy_id)
    edir = REFS_DIR / enemy_id
    src_path = edir / "concept_master.png"
    if not src_path.exists():
        raise FileNotFoundError(f"Missing original 2D concept art: {src_path}")

    im = Image.open(src_path).convert("RGBA")
    arr_orig = np.array(im, dtype=np.uint8)
    # Use alpha directly if already transparent, else run border-connected matte
    if np.min(arr_orig[:, :, 3]) < 32 and np.mean(arr_orig[:, :, 3] < 32) > 0.15:
        fg_mask = arr_orig[:, :, 3] >= 128
    else:
        fg_mask = _flood_bg_mask(arr_orig[:, :, :3])

    clean_rgb = _defringe_rgb(arr_orig[:, :, :3], fg_mask)
    ys, xs = np.where(fg_mask)
    if len(ys) == 0:
        raise RuntimeError(f"Empty foreground mask after background matting for {enemy_id}")

    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    bw, bh = x1 - x0 + 1, y1 - y0 + 1

    clean_rgba = np.zeros_like(arr_orig)
    clean_rgba[:, :, :3] = np.where(fg_mask[:, :, None], clean_rgb, 0)
    clean_rgba[:, :, 3] = np.where(fg_mask, 255, 0)
    crop = Image.fromarray(clean_rgba[y0 : y1 + 1, x0 : x1 + 1], mode="RGBA")

    # Normalize into crisp 512x512 studio canvas with bottom foot anchor at ~4px/64px (~6% bottom pad)
    canvas_size = 512
    target_w = int(round(canvas_size * 0.78))
    target_h = int(round(canvas_size * 0.78))
    scale = min(target_w / max(1, bw), target_h / max(1, bh))
    nw, nh = max(1, int(round(bw * scale))), max(1, int(round(bh * scale)))
    crop_scaled = crop.resize((nw, nh), Image.Resampling.LANCZOS)
    # Snap alpha sharply back to binary 0/255 after lanczos resize
    c_arr = np.array(crop_scaled, dtype=np.uint8)
    c_arr[:, :, 3] = np.where(c_arr[:, :, 3] >= 120, 255, 0)
    crop_scaled = Image.fromarray(c_arr, mode="RGBA")

    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    px = (canvas_size - nw) // 2
    bottom_pad = int(round(canvas_size * (4.0 / 64.0)))  # Exact 4px margin at 64x64
    py = max(8, canvas_size - bottom_pad - nh)
    canvas.paste(crop_scaled, (px, py))

    clean_out = edir / "concept_clean.png"
    canvas.save(clean_out, "PNG")

    depth_img = _compute_smooth_depth(canvas)
    depth_out = edir / "depth_map.png"
    depth_img.save(depth_out, "PNG")

    em_col = parse_godot_color(enemy.get("emissive_phase1_color", ""))
    em_img = _extract_emissive_mask(canvas, em_col)
    em_out = edir / "concept_emissive_mask.png"
    em_img.save(em_out, "PNG")

    is_boss = bool(enemy.get("is_boss", False))
    grid_n = 58 if is_boss else 52
    c_full = np.array(canvas, dtype=np.uint8)
    alpha_full = c_full[:, :, 3] >= 96
    fh_full, fw_full = alpha_full.shape
    c_im = canvas.resize((grid_n + 1, grid_n + 1), Image.Resampling.BILINEAR)
    d_im = depth_img.resize((grid_n + 1, grid_n + 1), Image.Resampling.BICUBIC)
    c_arr_g = np.array(c_im, dtype=np.uint8)
    d_arr_g = np.array(d_im, dtype=np.float32) / 255.0
    alpha_mask_g = c_arr_g[:, :, 3] >= 48
    cell_active = np.zeros((grid_n, grid_n), dtype=bool)
    for r in range(grid_n):
        y0g = int(r * fh_full / grid_n)
        y1g = max(y0g + 1, int((r + 1) * fh_full / grid_n))
        for c in range(grid_n):
            x0g = int(c * fw_full / grid_n)
            x1g = max(x0g + 1, int((c + 1) * fw_full / grid_n))
            if np.any(alpha_full[y0g:y1g, x0g:x1g]) or np.any(alpha_mask_g[r : r + 2, c : c + 2]):
                cell_active[r, c] = True
    np.savez_compressed(
        edir / "concept_grid.npz",
        grid_n=np.array([grid_n], dtype=np.int32),
        cell_active=cell_active,
        alpha_mask=alpha_mask_g,
        d_arr=d_arr_g,
    )

    meta = {
        "id": enemy_id,
        "archetype": ARCHETYPE_MAP.get(enemy_id, "biped"),
        "is_boss": is_boss,
        "cell_size": 128 if is_boss else 64,
        "region": enemy.get("habitat_region", "Castelo Imperial"),
        "emissive_phase1": list(em_col),
        "crop_norm_box": [px / canvas_size, py / canvas_size, (px + nw) / canvas_size, (py + nh) / canvas_size],
    }
    meta_out = edir / "concept_meta.json"
    meta_out.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"[PREP] {enemy_id}: clean={clean_out.name}, depth={depth_out.name}, em={em_out.name}")
    return meta_out


# ============================================================================
# STAGE 2: BLENDER 5.3 SCULPTED CLOSED 3D MESH + RIG + 28F ANIM + GLB + BAKE
# ============================================================================
def _make_uv_concept_material(
    enemy_id: str,
    img_clean: Any,
    img_em: Any,
    region_dark_linear: Tuple[float, float, float],
) -> Tuple[Any, Any]:
    """Create EEVEE HD-2D material mapping concept texture + cel shading + Emissive/Normal AOVs."""
    import bpy

    mat = bpy.data.materials.new(f"HD2D_Concept_{enemy_id}")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    n_out = nodes.new("ShaderNodeOutputMaterial")
    n_out.location = (820, 0)

    # Illustrated Albedo Texture
    tex_alb = nodes.new("ShaderNodeTexImage")
    tex_alb.image = img_clean
    tex_alb.interpolation = "Closest"
    tex_alb.extension = "CLIP"
    tex_alb.location = (-740, 260)

    # 4-band Lighting Evaluation from EEVEE scene lights
    diff = nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    diff.inputs["Roughness"].default_value = 0.0
    diff.location = (-900, -40)

    s2rgb = nodes.new("ShaderNodeShaderToRGB")
    s2rgb.location = (-720, -40)
    links.new(diff.outputs["BSDF"], s2rgb.inputs["Shader"])

    bw = nodes.new("ShaderNodeRGBToBW")
    bw.location = (-540, -40)
    links.new(s2rgb.outputs["Color"], bw.inputs["Color"])

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.location = (-360, -40)
    ramp.color_ramp.interpolation = "CONSTANT"
    elems = ramp.color_ramp.elements
    elems[0].position = 0.0
    elems[0].color = (0.72, 0.74, 0.88, 1.0)  # Cool deep shadow tint
    elems[1].position = 0.25
    elems[1].color = (0.90, 0.91, 0.98, 1.0)
    e2 = ramp.color_ramp.elements.new(0.55)
    e2.color = (1.02, 1.01, 1.00, 1.0)
    e3 = ramp.color_ramp.elements.new(0.84)
    e3.color = (1.14, 1.10, 1.02, 1.0)  # Warm key highlight
    links.new(bw.outputs["Val"], ramp.inputs["Fac"])

    # Multiply concept illustration with subtle sculpted cel shading (preserves rich hand-drawn pigments!)
    mul = nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 0.58
    mul.location = (-60, 180)
    links.new(tex_alb.outputs["Color"], mul.inputs[6])
    links.new(ramp.outputs["Color"], mul.inputs[7])

    # Layer Weight Rim Highlight
    lw = nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45
    lw.location = (-360, -260)
    rim_ramp = nodes.new("ShaderNodeValToRGB")
    rim_ramp.color_ramp.interpolation = "CONSTANT"
    rim_ramp.color_ramp.elements[0].position = 0.0
    rim_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rim_ramp.color_ramp.elements[1].position = 0.80
    rim_ramp.color_ramp.elements[1].color = (0.18, 0.20, 0.24, 1.0)
    rim_ramp.location = (-160, -260)
    links.new(lw.outputs["Facing"], rim_ramp.inputs["Fac"])

    rim_add = nodes.new("ShaderNodeMix")
    rim_add.data_type = "RGBA"
    rim_add.blend_type = "ADD"
    rim_add.inputs[0].default_value = 1.0
    rim_add.location = (180, 160)
    links.new(mul.outputs[2], rim_add.inputs[6])
    links.new(rim_ramp.outputs["Color"], rim_add.inputs[7])

    # Emissive Pulse Multiplier (keyframed 1.0 idle -> 1.85 windup/magic -> 0.0 death)
    tex_em = nodes.new("ShaderNodeTexImage")
    tex_em.image = img_em
    tex_em.interpolation = "Closest"
    tex_em.extension = "CLIP"
    tex_em.location = (-360, -480)

    em_gain = nodes.new("ShaderNodeValue")
    em_gain.outputs[0].default_value = 1.0
    em_gain.name = "EmissiveGain"
    em_gain.location = (-180, -640)

    em_scale = nodes.new("ShaderNodeVectorMath")
    em_scale.operation = "SCALE"
    em_scale.location = (40, -480)
    links.new(tex_em.outputs["Color"], em_scale.inputs[0])
    links.new(em_gain.outputs[0], em_scale.inputs["Scale"])

    em_mask_mul = nodes.new("ShaderNodeVectorMath")
    em_mask_mul.operation = "SCALE"
    em_mask_mul.location = (220, -480)
    links.new(em_scale.outputs["Vector"], em_mask_mul.inputs[0])
    links.new(tex_em.outputs["Alpha"], em_mask_mul.inputs["Scale"])

    # Combine Albedo + Emissive boost cleanly for beauty pass
    albedo_em = nodes.new("ShaderNodeMix")
    albedo_em.data_type = "RGBA"
    albedo_em.blend_type = "ADD"
    albedo_em.inputs[0].default_value = 0.65
    albedo_em.location = (380, 120)
    links.new(rim_add.outputs[2], albedo_em.inputs[6])
    links.new(em_mask_mul.outputs["Vector"], albedo_em.inputs[7])

    sh_em = nodes.new("ShaderNodeEmission")
    sh_em.inputs["Strength"].default_value = 1.0
    sh_em.location = (520, 120)
    links.new(albedo_em.outputs[2], sh_em.inputs["Color"])

    # Clip cleanly at 512x512 texture alpha so ultra-thin features (bowstrings, spear tips) remain crisp
    sh_trans = nodes.new("ShaderNodeBsdfTransparent")
    sh_trans.location = (520, 260)
    alpha_clip = nodes.new("ShaderNodeMath")
    alpha_clip.operation = "GREATER_THAN"
    alpha_clip.inputs[1].default_value = 0.45
    alpha_clip.location = (380, 320)
    links.new(tex_alb.outputs["Alpha"], alpha_clip.inputs[0])

    mix_sh = nodes.new("ShaderNodeMixShader")
    mix_sh.location = (700, 140)
    links.new(alpha_clip.outputs["Value"], mix_sh.inputs["Fac"])
    links.new(sh_trans.outputs["BSDF"], mix_sh.inputs[1])
    links.new(sh_em.outputs["Emission"], mix_sh.inputs[2])
    links.new(mix_sh.outputs["Shader"], n_out.inputs["Surface"])

    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "DITHERED"

    # AOV 1: HD2D_Emissive
    aov_em = nodes.new("ShaderNodeOutputAOV")
    aov_em.aov_name = "HD2D_Emissive"
    aov_em.location = (580, -320)
    links.new(em_mask_mul.outputs["Vector"], aov_em.inputs["Color"])

    # AOV 2: HD2D_Normal (exact World -> Camera -> *0.5 + 0.5 with inverted Z matching Observador)
    geom = nodes.new("ShaderNodeNewGeometry")
    geom.location = (-360, -820)
    vtrans = nodes.new("ShaderNodeVectorTransform")
    vtrans.vector_type = "NORMAL"
    vtrans.convert_from = "WORLD"
    vtrans.convert_to = "CAMERA"
    vtrans.location = (-160, -820)
    links.new(geom.outputs["Normal"], vtrans.inputs["Vector"])

    vmul = nodes.new("ShaderNodeVectorMath")
    vmul.operation = "MULTIPLY"
    vmul.inputs[1].default_value = (0.5, 0.5, -0.5)
    vmul.location = (40, -820)
    links.new(vtrans.outputs["Vector"], vmul.inputs[0])

    vadd = nodes.new("ShaderNodeVectorMath")
    vadd.operation = "ADD"
    vadd.inputs[1].default_value = (0.5, 0.5, 0.5)
    vadd.location = (240, -820)
    links.new(vmul.outputs["Vector"], vadd.inputs[0])

    aov_nrm = nodes.new("ShaderNodeOutputAOV")
    aov_nrm.aov_name = "HD2D_Normal"
    aov_nrm.location = (580, -820)
    links.new(vadd.outputs["Vector"], aov_nrm.inputs["Color"])

    return mat, em_gain


def _make_glb_pbr_material(enemy_id: str, img_clean: Any, img_em: Any) -> Any:
    import bpy

    mat = bpy.data.materials.new(f"PBR_{enemy_id}")
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    n_out = nodes.new("ShaderNodeOutputMaterial")
    n_out.location = (420, 0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.72
    bsdf.inputs["Metallic"].default_value = 0.14
    bsdf.inputs["Emission Strength"].default_value = 0.72
    bsdf.location = (120, 0)
    links.new(bsdf.outputs["BSDF"], n_out.inputs["Surface"])

    t_alb = nodes.new("ShaderNodeTexImage")
    t_alb.image = img_clean
    t_alb.location = (-220, 120)
    links.new(t_alb.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(t_alb.outputs["Alpha"], bsdf.inputs["Alpha"])

    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "DITHERED"

    t_em = nodes.new("ShaderNodeTexImage")
    t_em.image = img_em
    t_em.location = (-220, -160)
    links.new(t_em.outputs["Color"], bsdf.inputs["Emission Color"])

    return mat


def _build_sculpted_closed_mesh(
    enemy_id: str,
    clean_path: Path,
    depth_path: Path,
    is_boss: bool,
) -> Tuple[Any, Dict[str, Any]]:
    """Build closed organic 3D displaced mesh strictly from silhouette quads (<= 12,000 tris)."""
    import bpy
    import bmesh
    import numpy as np

    grid_data = np.load(clean_path.parent / "concept_grid.npz")
    grid_n = int(grid_data["grid_n"][0])
    cell_active = grid_data["cell_active"]
    alpha_mask = grid_data["alpha_mask"]
    d_arr = grid_data["d_arr"]

    cell_px = 128 if is_boss else 64
    sin_elev = math.sin(math.radians(72.0))
    span_w = cell_px * TEXEL_METERS_PER_PX
    span_h = (cell_px * TEXEL_METERS_PER_PX) / sin_elev
    front_depth = span_w * 0.145
    back_depth = span_w * 0.105

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    front_verts = {}
    back_verts = {}
    v_coords_uv = {}

    # Compute exact world Z floor offset from bottom-most active vertex so feet sit at Z=0.0
    min_z_raw = 999.0
    for r in range(grid_n + 1):
        for c in range(grid_n + 1):
            needed = False
            for dr in (0, -1):
                for dc in (0, -1):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < grid_n and 0 <= cc < grid_n and cell_active[rr, cc]:
                        needed = True
            if needed:
                v_norm = 1.0 - (r / grid_n)
                z_val = v_norm * span_h
                if z_val < min_z_raw:
                    min_z_raw = z_val

    z_shift = -min_z_raw + 0.02

    for r in range(grid_n + 1):
        for c in range(grid_n + 1):
            needed = False
            for dr in (0, -1):
                for dc in (0, -1):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < grid_n and 0 <= cc < grid_n and cell_active[rr, cc]:
                        needed = True
            if not needed:
                continue
            u = c / grid_n
            v_uv = 1.0 - (r / grid_n)
            x = (u - 0.5) * span_w
            z = v_uv * span_h + z_shift
            d_val = float(d_arr[r, c])
            # Taper boundary vertices cleanly to Y=0 for seamless closed rim
            if not alpha_mask[r, c]:
                d_val *= 0.15
            vf = bm.verts.new((x, -d_val * front_depth, z))
            vb = bm.verts.new((x, +d_val * back_depth, z))
            front_verts[(r, c)] = vf
            back_verts[(r, c)] = vb
            v_coords_uv[vf] = (u, v_uv)
            v_coords_uv[vb] = (u, v_uv)

    for r in range(grid_n):
        for c in range(grid_n):
            if not cell_active[r, c]:
                continue
            # Front face (-Y facing camera)
            f00 = front_verts[(r, c)]
            f01 = front_verts[(r, c + 1)]
            f11 = front_verts[(r + 1, c + 1)]
            f10 = front_verts[(r + 1, c)]
            ff = bm.faces.new((f00, f10, f11, f01))
            for loop in ff.loops:
                loop[uv_layer].uv = v_coords_uv[loop.vert]

            # Back face (+Y)
            b00 = back_verts[(r, c)]
            b01 = back_verts[(r, c + 1)]
            b11 = back_verts[(r + 1, c + 1)]
            b10 = back_verts[(r + 1, c)]
            bf = bm.faces.new((b00, b01, b11, b10))
            for loop in bf.loops:
                loop[uv_layer].uv = v_coords_uv[loop.vert]

            # Bridge silhouette perimeter boundaries between front and back shells
            neighbors = [
                (r - 1, c, f01, f00, b00, b01),
                (r + 1, c, f10, f11, b11, b10),
                (r, c - 1, f00, f10, b10, b00),
                (r, c + 1, f11, f01, b01, b11),
            ]
            for nr, nc, fa, fb, bb, ba in neighbors:
                if nr < 0 or nr >= grid_n or nc < 0 or nc >= grid_n or not cell_active[nr, nc]:
                    sf = bm.faces.new((fa, fb, bb, ba))
                    for loop in sf.loops:
                        loop[uv_layer].uv = v_coords_uv[loop.vert]

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"Mesh_{enemy_id}")
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True

    obj = bpy.data.objects.new(f"Concept3D_{enemy_id}", mesh)
    bpy.context.scene.collection.objects.link(obj)
    tri_count = sum(len(p.vertices) - 2 for p in mesh.polygons)
    return obj, {"span_w": span_w, "span_h": span_h, "tris": tri_count}


def _create_rig_and_weights(obj: Any, enemy_id: str, archetype: str, span_w: float, span_h: float) -> Any:
    """Create skeletal Armature + smooth spatially blended vertex weights for organic deformation."""
    import bpy

    arm_data = bpy.data.armatures.new(f"Arm_{enemy_id}")
    arm_obj = bpy.data.objects.new(f"Rig_{enemy_id}", arm_data)
    bpy.context.scene.collection.objects.link(arm_obj)

    h = span_h * 0.85
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def mk_bone(name: str, parent_name: str | None, head: tuple, tail: tuple):
        b = eb.new(name)
        b.head = head
        b.tail = tail
        b.use_connect = False
        if parent_name:
            b.parent = eb[parent_name]
        return b

    mk_bone("root", None, (0.0, 0.0, 0.0), (0.0, 0.0, 0.22 * h))
    mk_bone("legs", "root", (0.0, 0.0, 0.02 * h), (0.0, 0.0, 0.30 * h))
    mk_bone("pelvis", "root", (0.0, 0.0, 0.28 * h), (0.0, 0.0, 0.48 * h))
    mk_bone("torso", "pelvis", (0.0, 0.0, 0.48 * h), (0.0, 0.0, 0.72 * h))
    mk_bone("head", "torso", (0.02 * span_w, 0.0, 0.72 * h), (0.02 * span_w, 0.0, 0.96 * h))
    mk_bone("weapon_front", "torso", (0.18 * span_w, 0.0, 0.50 * h), (0.18 * span_w, 0.0, 0.72 * h))
    mk_bone("back_detail", "torso", (-0.18 * span_w, 0.0, 0.50 * h), (-0.18 * span_w, 0.0, 0.72 * h))
    bpy.ops.object.mode_set(mode="OBJECT")

    # Assign smooth blended vertex groups based on UV/spatial position inside silhouette
    vg_names = ["legs", "pelvis", "torso", "head", "weapon_front", "back_detail"]
    vgs = {n: obj.vertex_groups.new(name=n) for n in vg_names}

    def gauss(val: float, center: float, sigma: float) -> float:
        return math.exp(-0.5 * ((val - center) / max(1e-4, sigma)) ** 2)

    for v in obj.data.vertices:
        u = (v.co.x / span_w) + 0.5
        vn = max(0.0, min(1.0, v.co.z / h))

        if archetype == "quadruped":
            w_legs = gauss(vn, 0.14, 0.14)
            w_pelv = gauss(vn, 0.36, 0.14) * gauss(u, 0.40, 0.35)
            w_tors = gauss(vn, 0.55, 0.18) * gauss(u, 0.52, 0.24)
            w_head = gauss(vn, 0.68, 0.18) * (1.0 if u > 0.55 else gauss(u, 0.55, 0.14))
            w_weap = gauss(vn, 0.45, 0.22) * max(0.0, (u - 0.62) * 2.5)
            w_back = gauss(vn, 0.55, 0.22) * max(0.0, (0.34 - u) * 2.8)
        else:
            w_legs = gauss(vn, 0.14, 0.13)
            w_pelv = gauss(vn, 0.34, 0.12) * gauss(u, 0.50, 0.28)
            w_tors = gauss(vn, 0.56, 0.14) * gauss(u, 0.50, 0.22)
            w_head = gauss(vn, 0.84, 0.13) * gauss(u, 0.52, 0.22)
            w_weap = gauss(vn, 0.54, 0.26) * max(0.0, (u - 0.60) * 2.6)
            w_back = gauss(vn, 0.52, 0.24) * max(0.0, (0.36 - u) * 2.6)

        weights = {
            "legs": w_legs,
            "pelvis": w_pelv,
            "torso": w_tors,
            "head": w_head,
            "weapon_front": w_weap,
            "back_detail": w_back,
        }
        tot = sum(weights.values())
        if tot < 1e-4:
            weights["torso"] = 1.0
            tot = 1.0
        for bname, wv in weights.items():
            nw = wv / tot
            if nw > 0.01:
                vgs[bname].add([v.index], nw, "REPLACE")

    # Attach object to armature cleanly via Armature modifier
    obj.parent = arm_obj
    mod = obj.modifiers.new(name="ArmatureDeform", type="ARMATURE")
    mod.object = arm_obj
    mod.use_deform_preserve_volume = True
    return arm_obj


def _keyframe_28_combat_poses(arm_obj: Any, em_gain_node: Any, archetype: str) -> None:
    """Keyframe 7 combat states x 4 frames = 28 discrete CONSTANT frames + synchronized emissive pulse."""
    import bpy
    from mathutils import Euler, Vector

    # All bones share identical upright axes: loc[0]=Right(+)/Left(-), loc[1]=Up(+)/Down(-), rot[2]=Tilt Left(+)/Right(-) in screen plane!
    # Row 0 (1-4): idle | Row 1 (5-8): move | Row 2 (9-12): windup | Row 3 (13-16): attack_phys
    # Row 4 (17-20): attack_magic | Row 5 (21-24): hit | Row 6 (25-28): death
    poses: Dict[int, Dict[str, Any]] = {}
    em_levels: Dict[int, float] = {}

    for col in range(4):
        phase = math.sin(col * math.pi * 0.5)
        f = 1 + col  # Row 0: IDLE (rhythmic breathing + subtle weapon poise)
        poses[f] = {
            "pelvis": {"loc": (0.0, 0.04 * phase, 0.0)},
            "torso": {"rot": (0.0, 0.0, -3.5 * phase)},
            "head": {"rot": (0.0, 0.0, 2.5 * phase)},
            "weapon_front": {"rot": (0.0, 0.0, -6.0 * phase), "loc": (0.0, 0.03 * phase, 0.0)},
            "back_detail": {"rot": (0.0, 0.0, 6.0 * phase)},
        }
        em_levels[f] = 1.0 + 0.25 * max(0.0, phase)

        f = 5 + col  # Row 1: MOVE (stride bounce + eager forward lean toward +X)
        bob = abs(math.sin((col + 0.5) * math.pi * 0.5))
        step = math.sin(col * math.pi * 0.5)
        poses[f] = {
            "root": {"loc": (0.07 * step, 0.08 * bob, 0.0), "rot": (0.0, 0.0, -7.0)},
            "torso": {"rot": (0.0, 0.0, -6.0 * step)},
            "legs": {"rot": (0.0, 0.0, -9.0 * step)},
            "weapon_front": {"rot": (0.0, 0.0, 8.0 * step)},
            "back_detail": {"rot": (0.0, 0.0, 12.0 + 6.0 * bob)},
        }
        em_levels[f] = 1.05

        f = 9 + col  # Row 2: WINDUP (crouch back left, raise weapon high & coiled, bright emissive surge)
        charge_t = (col + 1) / 4.0
        poses[f] = {
            "root": {"loc": (-0.11 * charge_t, -0.10 * charge_t, 0.0)},
            "torso": {"rot": (0.0, 0.0, 14.0 * charge_t)},
            "head": {"rot": (0.0, 0.0, -8.0 * charge_t)},
            "weapon_front": {"rot": (0.0, 0.0, 28.0 * charge_t), "loc": (-0.04 * charge_t, 0.12 * charge_t, 0.0)},
            "back_detail": {"rot": (0.0, 0.0, 14.0 * charge_t)},
        }
        em_levels[f] = 1.35 + 0.70 * charge_t

        f = 13 + col  # Row 3: ATTACK_PHYS (explosive lunge right + heavy downward slash)
        strike_curve = [0.4, 1.0, 0.75, 0.2][col]
        lunge = [0.12, 0.24, 0.16, 0.04][col]
        poses[f] = {
            "root": {"loc": (lunge, 0.05 * strike_curve, 0.0)},
            "torso": {"rot": (0.0, 0.0, -18.0 * strike_curve)},
            "head": {"rot": (0.0, 0.0, 6.0 * strike_curve)},
            "weapon_front": {"rot": (0.0, 0.0, -40.0 * strike_curve), "loc": (0.10 * strike_curve, -0.06 * strike_curve, 0.0)},
            "back_detail": {"rot": (0.0, 0.0, 18.0 * strike_curve)},
        }
        em_levels[f] = 1.50 if col in (1, 2) else 1.10

        f = 17 + col  # Row 4: ATTACK_MAGIC (arcane levitate hover + weapon raised + max rune glow)
        hover = 0.14 + 0.06 * math.sin(col * math.pi * 0.5)
        poses[f] = {
            "root": {"loc": (0.0, hover, 0.0)},
            "torso": {"rot": (0.0, 0.0, 10.0)},
            "head": {"rot": (0.0, 0.0, 10.0)},
            "weapon_front": {"rot": (0.0, 0.0, 22.0 + 7.0 * phase), "loc": (0.02, 0.14, 0.0)},
            "back_detail": {"rot": (0.0, 0.0, 18.0 + 6.0 * phase)},
        }
        em_levels[f] = 1.95

        f = 21 + col  # Row 5: HIT (knockback recoil left)
        rec = [0.7, 1.0, 0.55, 0.15][col]
        poses[f] = {
            "root": {"loc": (-0.16 * rec, 0.04 * rec, 0.0)},
            "torso": {"rot": (0.0, 0.0, 20.0 * rec)},
            "head": {"rot": (0.0, 0.0, 16.0 * rec)},
            "weapon_front": {"rot": (0.0, 0.0, 14.0 * rec)},
        }
        em_levels[f] = 0.60

        f = 25 + col  # Row 6: DEATH (staggered kneel -> topple onto back/side in screen plane, zero edge-on spinning!)
        fall_t = [0.22, 0.52, 0.84, 1.0][col]
        poses[f] = {
            "root": {
                "loc": (0.42 * fall_t, 0.22 * fall_t, 0.0),
                "rot": (0.0, 0.0, 76.0 * fall_t),
                "scale": (1.0, 1.0 - 0.12 * fall_t, 1.0),
            },
            "torso": {"rot": (0.0, 0.0, 12.0 * fall_t)},
            "weapon_front": {"rot": (0.0, 0.0, -24.0 * fall_t)},
        }
        em_levels[f] = max(0.0, 0.40 * (1.0 - fall_t))

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    bone_names = [b.name for b in arm_obj.pose.bones]

    for f in range(1, 29):
        bpy.context.scene.frame_set(f)
        fspec = poses.get(f, {})
        for bname in bone_names:
            pb = arm_obj.pose.bones[bname]
            pb.rotation_mode = "XYZ"
            bs = fspec.get(bname, {})
            pb.location = Vector(bs.get("loc", (0.0, 0.0, 0.0)))
            pb.rotation_euler = Euler([math.radians(a) for a in bs.get("rot", (0.0, 0.0, 0.0))], "XYZ")
            pb.scale = Vector(bs.get("scale", (1.0, 1.0, 1.0)))
            pb.keyframe_insert("location", frame=f)
            pb.keyframe_insert("rotation_euler", frame=f)
            pb.keyframe_insert("scale", frame=f)

        em_gain_node.outputs[0].default_value = em_levels.get(f, 1.0)
        em_gain_node.outputs[0].keyframe_insert("default_value", frame=f)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Enforce strict CONSTANT interpolation on armature & material emission curves
    actions = []
    if arm_obj.animation_data and arm_obj.animation_data.action:
        actions.append(arm_obj.animation_data.action)
    for act in actions:
        for fc in getattr(act, "fcurves", []):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def run_blender_stage(enemy_id: str) -> None:
    import bpy
    from mathutils import Euler, Vector

    edir = REFS_DIR / enemy_id
    meta = json.loads((edir / "concept_meta.json").read_text(encoding="utf-8"))
    is_boss = bool(meta["is_boss"])
    cell = int(meta["cell_size"])
    archetype = meta.get("archetype", "biped")

    bpy.ops.wm.open_mainfile(filepath=str(TEMPLATE_BLEND))
    scene = bpy.context.scene

    # Clean template placeholder meshes if any exist, keep lights & HD2D_Camera & Compositor
    for obj in list(scene.objects):
        if obj.type in ("MESH", "ARMATURE"):
            bpy.data.objects.remove(obj, do_unlink=True)

    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 1
    scene.eevee.use_raytracing = False
    scene.render.filter_size = 0.01
    scene.render.film_transparent = True
    scene.render.use_motion_blur = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    scene.render.resolution_x = cell * OVERSAMPLE
    scene.render.resolution_y = cell * OVERSAMPLE
    scene.render.resolution_percentage = 100
    scene.frame_start = 1
    scene.frame_end = 28

    clean_path = edir / "concept_clean.png"
    depth_path = edir / "depth_map.png"
    em_path = edir / "concept_emissive_mask.png"

    img_clean = bpy.data.images.load(str(clean_path), check_existing=True)
    img_clean.pack()
    img_em = bpy.data.images.load(str(em_path), check_existing=True)
    img_em.pack()

    obj, m_info = _build_sculpted_closed_mesh(enemy_id, clean_path, depth_path, is_boss)
    mat_hd2d, em_gain_node = _make_uv_concept_material(enemy_id, img_clean, img_em, (0.04, 0.04, 0.08))
    mat_glb = _make_glb_pbr_material(enemy_id, img_clean, img_em)
    obj.data.materials.append(mat_hd2d)

    arm_obj = _create_rig_and_weights(obj, enemy_id, archetype, m_info["span_w"], m_info["span_h"])
    _keyframe_28_combat_poses(arm_obj, em_gain_node, archetype)

    # First export Bestiary 3D PBR .glb in clean upright rest pose facing Godot +Z (Blender -Y)
    scene.frame_set(1)
    bpy.context.view_layer.update()
    glb_out = GLB_DIR / enemy_id / f"{enemy_id}.glb"
    glb_out.parent.mkdir(parents=True, exist_ok=True)
    obj.data.materials[0] = mat_glb
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(glb_out),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )

    # Restore HD-2D material & orient creature squarely toward HD2D_Camera (facing RIGHT on screen)
    obj.data.materials[0] = mat_hd2d
    cam_obj = scene.camera
    cam_rot_deg = -22.0
    arm_obj.rotation_euler = Euler((0.0, 0.0, math.radians(cam_rot_deg)), "XYZ")

    ortho = cell * TEXEL_METERS_PER_PX
    cam_obj.data.type = "ORTHO"
    cam_obj.data.ortho_scale = ortho
    cam_rot = Euler((math.radians(72.0), 0.0, math.radians(cam_rot_deg)), "XYZ")
    cam_obj.rotation_euler = cam_rot
    rmat = cam_rot.to_matrix()
    look_dir = (rmat @ Vector((0.0, 0.0, -1.0))).normalized()

    sin_elev = math.sin(math.radians(72.0))
    half_world_h = (ortho * 0.5) / sin_elev
    margin_m = (4.0 if not is_boss else 6.0) * (TEXEL_METERS_PER_PX / sin_elev)
    target_z = half_world_h - margin_m
    target = Vector((0.0, 0.0, target_z))
    cam_obj.location = target - look_dir * 14.0

    # Ensure AOVs & Compositor paths exist cleanly
    vl = bpy.context.view_layer
    existing_aovs = {a.name for a in vl.aovs}
    for aname in ("HD2D_Emissive", "HD2D_Normal"):
        if aname not in existing_aovs:
            a = vl.aovs.add()
            a.name = aname
            a.type = "COLOR"

    tmp_dir = ROOT / "tools" / "enemy_art_workbench" / "_tmp_aov" / enemy_id
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    comp = scene.compositing_node_group
    fo = next((n for n in comp.nodes if n.bl_idname == "CompositorNodeOutputFile"), None)
    fo.directory = str(tmp_dir) + os.sep
    fo.file_name = ""
    fo.format.media_type = "IMAGE"
    fo.format.file_format = "PNG"
    fo.format.color_mode = "RGBA"
    fo.format.color_depth = "8"
    fo.format.color_management = "OVERRIDE"
    fo.format.view_settings.view_transform = "Standard"
    fo.format.view_settings.look = "None"
    fo.save_as_render = True

    blend_out = BLEND_DIR / enemy_id / f"{enemy_id}.blend"
    blend_out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_out))

    scene.render.filepath = str(tmp_dir / "_beauty_")
    bpy.ops.render.render(animation=True)
    print(f"[BLENDER] {enemy_id}: tris={m_info['tris']}, blend={blend_out.name}, glb={glb_out.name}")


# ============================================================================
# STAGE 3: BAYER DITHER + PALETTE + SEL-OUT + LINEAR NORMAL + SPRITE BACKUP
# ============================================================================
def _find_aov_frame(tmp_dir: Path, prefix: str, frame_idx: int) -> Path:
    for cand in (
        tmp_dir / f"{prefix}{frame_idx:04d}.png",
        tmp_dir / f"{prefix}_{frame_idx:04d}.png",
        tmp_dir / f"{prefix}{frame_idx}.png",
    ):
        if cand.is_file():
            return cand
    raise FileNotFoundError(f"Missing AOV {prefix} frame {frame_idx} in {tmp_dir}")


def _bayer4_matrix(h: int, w: int):
    import numpy as np

    b4 = (np.array([
        [0, 8, 2, 10],
        [12, 4, 14, 6],
        [3, 11, 1, 9],
        [15, 7, 13, 5],
    ], dtype=np.float32) / 16.0) - 0.5
    return np.tile(b4, (math.ceil(h / 4), math.ceil(w / 4)))[:h, :w]


def backup_existing_sprites(enemy_id: str) -> None:
    bdir = BACKUPS_DIR / enemy_id
    bdir.mkdir(parents=True, exist_ok=True)
    for suf in ("_sheet_v2.png", "_emissive_v2.png", "_normal_v2.png", "_sheet.png"):
        src = SPRITES_DIR / f"{enemy_id}{suf}"
        dst = bdir / f"{enemy_id}{suf}"
        if src.exists() and not dst.exists():
            shutil.copy2(src, dst)


def run_postprocess_stage(enemy_id: str, keep_tmp: bool = False) -> None:
    import numpy as np
    from PIL import Image

    enemy = load_queue_enemy(enemy_id)
    is_boss = bool(enemy.get("is_boss", False))
    cell_w = 128 if is_boss else 64
    cell_h = cell_w
    tmp_dir = ROOT / "tools" / "enemy_art_workbench" / "_tmp_aov" / enemy_id

    biome_dark = np.array(get_region_dark_tint(enemy.get("habitat_region", "")), dtype=np.float32)

    raw_alb_frames: List[np.ndarray] = []
    body_masks: List[np.ndarray] = []
    raw_emi_frames: List[np.ndarray] = []
    raw_nrm_frames: List[np.ndarray] = []

    for f in range(1, 29):
        im_alb = Image.open(_find_aov_frame(tmp_dir, "albedo", f)).convert("RGBA")
        im_emi = Image.open(_find_aov_frame(tmp_dir, "emissive", f)).convert("RGBA")
        im_nrm = Image.open(_find_aov_frame(tmp_dir, "normal", f)).convert("RGBA")

        # Clean integer downscale via premultiplied alpha box downsample -> sharp binary mask
        arr_a_hi = np.array(im_alb, dtype=np.float32)
        arr_a_hi[:, :, :3] *= arr_a_hi[:, :, 3:4] / 255.0
        sh_a = arr_a_hi.reshape(cell_h, OVERSAMPLE, cell_w, OVERSAMPLE, 4).mean(axis=(1, 3))
        alpha_u8 = np.clip(np.round(sh_a[:, :, 3]), 0, 255).astype(np.uint8)
        mask = alpha_u8 >= ALPHA_THRESHOLD
        rgb = np.zeros((cell_h, cell_w, 3), dtype=np.uint8)
        valid_a = np.maximum(sh_a[:, :, 3:4], 1.0)
        unpremul = np.clip(np.round((sh_a[:, :, :3] / valid_a) * 255.0), 0, 255).astype(np.uint8)
        rgb[mask] = unpremul[mask]

        raw_alb_frames.append(rgb)
        body_masks.append(mask)

        arr_e = np.array(im_emi.resize((cell_w, cell_h), Image.Resampling.BILINEAR), dtype=np.uint8)
        arr_n = np.array(im_nrm.resize((cell_w, cell_h), Image.Resampling.NEAREST), dtype=np.uint8)
        raw_emi_frames.append(arr_e)
        raw_nrm_frames.append(arr_n)

    # Sheet-wide palette quantization (24..48 total colors including <=6 outline tones)
    outline_reserve = 6
    max_body_colors = 40 if is_boss else 32
    all_px = np.concatenate([f[m] for f, m in zip(raw_alb_frames, body_masks) if np.any(m)], axis=0)
    sw = min(256, len(all_px))
    sh = int(np.ceil(len(all_px) / sw))
    pad = sw * sh - len(all_px)
    padded = np.vstack([all_px, np.repeat(all_px[:1], pad, axis=0)]) if pad > 0 else all_px
    pal_img = Image.fromarray(padded.reshape((sh, sw, 3)), mode="RGB").quantize(
        colors=max_body_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )

    # Light Bayer 4x4 micro-dither in shadow transitions before snapping cleanly to palette
    bayer = _bayer4_matrix(cell_h, cell_w) * 7.0
    quantized_frames = []
    for f, m in zip(raw_alb_frames, body_masks):
        f_dith = np.clip(f.astype(np.float32) + bayer[:, :, None], 0, 255).astype(np.uint8)
        q_arr = np.array(
            Image.fromarray(f_dith, mode="RGB").quantize(palette=pal_img, dither=Image.Dither.NONE).convert("RGB"),
            dtype=np.uint8,
        )
        q_arr[~m] = 0
        pure_blk = m & (q_arr[:, :, 0] < 8) & (q_arr[:, :, 1] < 8) & (q_arr[:, :, 2] < 8)
        q_arr[pure_blk] = np.clip(biome_dark, 14, 48).astype(np.uint8)
        quantized_frames.append(q_arr)

    # Crisp 1px Sel-Out biome-tinted outer contour (globally quantized <= 6 tones)
    outline_masks = []
    raw_outlines = []
    for body_rgb, alpha in zip(quantized_frames, body_masks):
        pad_a = np.pad(alpha, 1, mode="constant", constant_values=False)
        dil = pad_a[:-2, 1:-1] | pad_a[2:, 1:-1] | pad_a[1:-1, :-2] | pad_a[1:-1, 2:]
        om = dil & (~alpha)
        outline_masks.append(om)
        if np.any(om):
            pad_rgb = np.pad(body_rgb.astype(np.float32), ((1, 1), (1, 1), (0, 0)), mode="constant", constant_values=0.0)
            sum_rgb = (
                pad_rgb[:-2, 1:-1] * pad_a[:-2, 1:-1, None]
                + pad_rgb[2:, 1:-1] * pad_a[2:, 1:-1, None]
                + pad_rgb[1:-1, :-2] * pad_a[1:-1, :-2, None]
                + pad_rgb[1:-1, 2:] * pad_a[1:-1, 2:, None]
            )
            cnt = np.maximum(
                pad_a[:-2, 1:-1].astype(np.float32)
                + pad_a[2:, 1:-1].astype(np.float32)
                + pad_a[1:-1, :-2].astype(np.float32)
                + pad_a[1:-1, 2:].astype(np.float32),
                1.0,
            )[:, :, None]
            neigh = sum_rgb / cnt
            raw_outlines.append(np.clip(neigh * 0.25 + biome_dark * 0.75, 16, 68).astype(np.uint8))
        else:
            raw_outlines.append(np.zeros((cell_h, cell_w, 3), dtype=np.uint8))

    out_samples = [o[m] for o, m in zip(raw_outlines, outline_masks) if np.any(m)]
    out_pal = None
    if out_samples:
        all_out = np.concatenate(out_samples, axis=0)
        osw = min(128, len(all_out))
        osh = int(np.ceil(len(all_out) / osw))
        opl = osw * osh - len(all_out)
        opad = np.vstack([all_out, np.repeat(all_out[:1], opl, axis=0)]) if opl > 0 else all_out
        out_pal = Image.fromarray(opad.reshape((osh, osw, 3)), mode="RGB").quantize(
            colors=outline_reserve, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
        )

    sheet_alb = np.zeros((cell_h * 7, cell_w * 4, 4), dtype=np.uint8)
    sheet_emi = np.zeros((cell_h * 7, cell_w * 4, 4), dtype=np.uint8)
    sheet_nrm = np.zeros((cell_h * 7, cell_w * 4, 4), dtype=np.uint8)
    neutral_norm = np.array([128, 128, 255], dtype=np.uint8)

    for idx, (body_rgb, alpha, om, out_raw, arr_e, arr_n) in enumerate(
        zip(quantized_frames, body_masks, outline_masks, raw_outlines, raw_emi_frames, raw_nrm_frames)
    ):
        row_i, col_i = divmod(idx, 4)
        y0, y1 = row_i * cell_h, (row_i + 1) * cell_h
        x0, x1 = col_i * cell_w, (col_i + 1) * cell_w

        if np.any(om) and out_pal is not None:
            q_out = np.array(
                Image.fromarray(out_raw, mode="RGB").quantize(palette=out_pal, dither=Image.Dither.NONE).convert("RGB"),
                dtype=np.uint8,
            )
            body_rgb = body_rgb.copy()
            body_rgb[om] = np.clip(q_out[om], 16, 72)

        final_alpha = alpha | om

        # Albedo
        fa = np.zeros((cell_h, cell_w, 4), dtype=np.uint8)
        fa[:, :, :3] = np.where(final_alpha[:, :, None], body_rgb, 0)
        fa[:, :, 3] = np.where(final_alpha, 255, 0)

        # Emissive (black outside active pixels, strictly inside opaque body)
        fe = np.zeros((cell_h, cell_w, 4), dtype=np.uint8)
        emi_rgb = arr_e[:, :, :3]
        emi_act = alpha & (np.max(emi_rgb, axis=2) >= 20)
        fe[:, :, :3] = np.where(emi_act[:, :, None], emi_rgb, 0)
        fe[:, :, 3] = np.where(emi_act, 255, 0)

        # Linear Normal Map (exact unit length inside opaque, neutral (128,128,255) outside)
        nrm_srgb = arr_n[:, :, :3].astype(np.float32) / 255.0
        nrm_lin = np.where(nrm_srgb <= 0.04045, nrm_srgb / 12.92, np.power((nrm_srgb + 0.055) / 1.055, 2.4))
        vec = nrm_lin * 2.0 - 1.0
        vec[:, :, 2] = np.maximum(vec[:, :, 2], 0.08)
        vlen = np.linalg.norm(vec, axis=2, keepdims=True)
        valid_len = vlen[:, :, 0] > 1e-4
        vec_unit = np.where(valid_len[:, :, None], vec / np.maximum(vlen, 1e-4), np.array([0.0, 0.0, 1.0], dtype=np.float32))
        nrm_enc = np.clip(np.round((vec_unit * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)

        fn = np.zeros((cell_h, cell_w, 4), dtype=np.uint8)
        fn[:, :, :3] = np.where(alpha[:, :, None], nrm_enc, neutral_norm)
        fn[om, :3] = neutral_norm
        fn[:, :, 3] = np.where(final_alpha, 255, 0)

        sheet_alb[y0:y1, x0:x1] = fa
        sheet_emi[y0:y1, x0:x1] = fe
        sheet_nrm[y0:y1, x0:x1] = fn

    backup_existing_sprites(enemy_id)
    SPRITES_DIR.mkdir(parents=True, exist_ok=True)
    Image.fromarray(sheet_alb, mode="RGBA").save(SPRITES_DIR / f"{enemy_id}_sheet_v2.png", "PNG")
    Image.fromarray(sheet_emi, mode="RGBA").save(SPRITES_DIR / f"{enemy_id}_emissive_v2.png", "PNG")
    Image.fromarray(sheet_nrm, mode="RGBA").save(SPRITES_DIR / f"{enemy_id}_normal_v2.png", "PNG")

    # Write boss_spec.json compatible with tools/enemy_art_workbench/validate_boss_assets.py
    spec = {
        "id": enemy_id,
        "sprite_key": enemy_id,
        "is_boss": is_boss,
        "habitat_region": enemy.get("habitat_region", "Castelo Imperial"),
        "sheet_contract": {
            "columns": 4,
            "rows": 7,
            "cell_w": cell_w,
            "cell_h": cell_h,
            "max_colors": 54 if is_boss else 42,
            "alpha_threshold": ALPHA_THRESHOLD,
        },
        "exports": {
            "blend": f"res://assets/3d/enemies/{enemy_id}/{enemy_id}.blend",
            "glb": f"res://assets/models/enemies/{enemy_id}/{enemy_id}.glb",
            "resource_tres": f"res://resources/enemies/{enemy_id}.tres",
            "albedo_sheet": f"res://assets/sprites/{enemy_id}_sheet_v2.png",
            "emissive_sheet": f"res://assets/sprites/{enemy_id}_emissive_v2.png",
            "normal_sheet": f"res://assets/sprites/{enemy_id}_normal_v2.png",
        },
    }
    spec_dir = BLEND_DIR / enemy_id
    spec_dir.mkdir(parents=True, exist_ok=True)
    (spec_dir / "boss_spec.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")

    if not keep_tmp and tmp_dir.exists():
        shutil.rmtree(tmp_dir)

    print(f"[POST] {enemy_id}: saved 3-pass sheets ({cell_w*4}x{cell_h*7}) & boss_spec.json")


def run_full_enemy(enemy_id: str, keep_tmp: bool = False) -> int:
    run_prep_stage(enemy_id)
    cmd_blender = [
        BLENDER_EXE,
        "-b",
        str(TEMPLATE_BLEND),
        "--gpu-backend",
        "opengl",
        "--python-exit-code",
        "1",
        "--python",
        os.path.abspath(__file__),
        "--",
        "--blender-stage",
        "--enemy-id",
        enemy_id,
    ]
    res = subprocess.run(cmd_blender, check=False)
    if res.returncode != 0:
        print(f"[ERROR] Blender stage failed for {enemy_id} (exit {res.returncode})")
        return res.returncode

    run_postprocess_stage(enemy_id, keep_tmp=keep_tmp)
    val_cmd = [
        sys.executable,
        str(ROOT / "tools" / "enemy_art_workbench" / "validate_boss_assets.py"),
        "--boss-config",
        str(BLEND_DIR / enemy_id / "boss_spec.json"),
    ]
    vres = subprocess.run(val_cmd, check=False)
    return vres.returncode


def main() -> int:
    argv = sys.argv[1:]
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    parser = argparse.ArgumentParser()
    parser.add_argument("--enemy-id", required=True)
    parser.add_argument("--prep-only", action="store_true")
    parser.add_argument("--blender-stage", action="store_true")
    parser.add_argument("--postprocess-only", action="store_true")
    parser.add_argument("--keep-tmp", action="store_true")
    args = parser.parse_args(argv)

    if args.prep_only:
        run_prep_stage(args.enemy_id)
        return 0
    if args.blender_stage:
        run_blender_stage(args.enemy_id)
        return 0
    if args.postprocess_only:
        run_postprocess_stage(args.enemy_id, keep_tmp=args.keep_tmp)
        return 0
    return run_full_enemy(args.enemy_id, keep_tmp=args.keep_tmp)


if __name__ == "__main__":
    raise SystemExit(main())
