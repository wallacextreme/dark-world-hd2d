"""Octopath Traveler II HD-2D AI Sheet Post-Processor (4x7 -> Pixel Art + Normal + Emissive).

Converts any AI-generated 4x7 spritesheet (saved under `references/ai_raw_sheets/`) into
sharp, jitter-free HD-2D combat sheets calibrated for Dark World HD-2D (Godot 4.4.1 Forward+):
  - `<enemy_id>_sheet_v2.png`   (Curated palette + subtle Bayer 4x4 shadow dither + 1px sel-out, binary alpha)
  - `<enemy_id>_emissive_v2.png`(Aligned emissive mask boosted on windup/magic rows, faded on death)
  - `<enemy_id>_normal_v2.png`  (Euclidean dome + Scharr micro-relief tangent/camera normal map, lossless linear)
  - `tools/qa_screenshots/postproc_<enemy_id>_audit.png` (Raw vs 2x Nearest + Bottom-Center guides)

Usage:
  python tools/postprocess_ai_sheets_octopath.py --input references/ai_raw_sheets/malakor_raw.png --enemy-id terro_boss_fosso_r15 --frame-size 160 --emissive-hue fire --colors 36
  python tools/postprocess_ai_sheets_octopath.py --input references/ai_raw_sheets/soltravi_raw.png --enemy-id arena_b6_phoenix --frame-size 128 --emissive-hue fire --integrate
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
REFS_DIR = ROOT / "references"
RAW_DIR = REFS_DIR / "ai_raw_sheets"
BACKUPS_DIR = REFS_DIR / "sprite_backups"
SPRITES_DIR = ROOT / "assets" / "sprites"
MANIFEST_PATH = ROOT / "assets" / "asset_manifest.json"
QA_DIR = ROOT / "tools" / "qa_screenshots"
GODOT_EXE = ROOT / "tools" / "godot" / "Godot_v4.4.1-stable_win64_console.exe"

ROWS_CONTRACT = {
    "idle": 0,
    "move": 1,
    "windup": 2,
    "attack_phys": 3,
    "attack_magic": 4,
    "hit": 5,
    "death": 6,
}

HUE_TARGETS = {
    "cyan": np.array([0.25, 0.90, 1.00], dtype=np.float32),
    "fire": np.array([1.00, 0.52, 0.14], dtype=np.float32),
    "magenta": np.array([0.96, 0.22, 0.78], dtype=np.float32),
    "emerald": np.array([0.22, 0.96, 0.45], dtype=np.float32),
    "gold": np.array([1.00, 0.85, 0.34], dtype=np.float32),
    "violet": np.array([0.62, 0.35, 1.00], dtype=np.float32),
}


def ensure_isolation() -> None:
    REFS_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    gd = REFS_DIR / ".gdignore"
    if not gd.exists():
        gd.write_text("# Ignore reference files in Godot\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# 1. Smart 4x7 Grid Slicing (minimizes ink cut on +/- 3% seam bands)
# ---------------------------------------------------------------------------
def _find_seam_cuts(energy_1d: np.ndarray, count: int) -> List[int]:
    length = len(energy_1d)
    cuts = [0]
    band = max(3, int(round(length * 0.03)))
    for i in range(1, count):
        nom = int(round(i * length / count))
        lo = max(cuts[-1] + 8, nom - band)
        hi = min(length - (count - i) * 8, nom + band + 1)
        if lo < hi:
            best = lo + int(np.argmin(energy_1d[lo:hi]))
        else:
            best = nom
        cuts.append(best)
    cuts.append(length)
    return cuts


def slice_grid_cells(im_rgba: Image.Image, cols: int, rows: int) -> List[Image.Image]:
    arr = np.array(im_rgba, dtype=np.uint8)
    rgb = arr[:, :, :3].astype(np.float32)
    h, w, _ = rgb.shape
    # Detect border background tone from image corners
    corners = np.vstack([
        rgb[0:8, 0:8].reshape(-1, 3),
        rgb[0:8, w - 8 : w].reshape(-1, 3),
        rgb[h - 8 : h, 0:8].reshape(-1, 3),
        rgb[h - 8 : h, w - 8 : w].reshape(-1, 3),
    ])
    bg = np.median(corners, axis=0)
    fg_energy = np.linalg.norm(rgb - bg[None, None, :], axis=2)

    col_cuts = _find_seam_cuts(fg_energy.mean(axis=0), cols)
    row_cuts = _find_seam_cuts(fg_energy.mean(axis=1), rows)

    cells: List[Image.Image] = []
    for r in range(rows):
        for c in range(cols):
            crop = im_rgba.crop((col_cuts[c], row_cuts[r], col_cuts[c + 1], row_cuts[r + 1]))
            cells.append(crop)
    return cells


# ---------------------------------------------------------------------------
# 2. Surgical Per-Cell Chroma/Flood Background Removal & Glow Isolation
# ---------------------------------------------------------------------------
def _cell_bg_palette(rgb: np.ndarray) -> Tuple[np.ndarray, bool, bool]:
    """Identify up to 2 dominant backdrop colors (handles solid & dark/light checkerboards)."""
    h, w, _ = rgb.shape
    ring = np.vstack([
        rgb[0:4, :, :].reshape(-1, 3),
        rgb[h - 4 : h, :, :].reshape(-1, 3),
        rgb[:, 0:4, :].reshape(-1, 3),
        rgb[:, w - 4 : w, :].reshape(-1, 3),
    ]).astype(np.float32)

    med = np.median(ring, axis=0)
    spread = float(np.percentile(np.linalg.norm(ring - med, axis=1), 90))
    # Split bright vs dark clusters if checkerboard detected
    lums = 0.299 * ring[:, 0] + 0.587 * ring[:, 1] + 0.114 * ring[:, 2]
    if spread > 18.0:
        hi = ring[lums >= np.median(lums)]
        lo = ring[lums < np.median(lums)]
        bgs = np.vstack([np.median(lo, axis=0), np.median(hi, axis=0)])
    else:
        bgs = med[None, :]

    avg_lum = float(np.mean(lums))
    is_dark_bg = avg_lum < 58.0
    is_magenta_bg = (med[0] > 165 and med[2] > 165 and med[1] < 95)
    return bgs, is_dark_bg, is_magenta_bg


def _detect_auto_hue(fg_rgb_list: List[np.ndarray]) -> np.ndarray:
    samples = [px for px in fg_rgb_list if len(px) > 0]
    if not samples:
        return HUE_TARGETS["cyan"]
    merged = np.vstack(samples).astype(np.float32) / 255.0
    sat = np.max(merged, axis=1) - np.min(merged, axis=1)
    bright = merged[(sat > 0.35) & (np.max(merged, axis=1) > 0.55)]
    if len(bright) < 12:
        return HUE_TARGETS["cyan"]
    med = np.median(bright, axis=0)
    return med / max(0.05, float(np.max(med)))


def _extract_cell_layers(
    cell_rgba: Image.Image,
    hue_target: np.ndarray,
    row_idx: int,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return (rgb_clean, solid_mask, glow_rgb, glow_mask) at native cell resolution."""
    arr = np.array(cell_rgba, dtype=np.uint8)
    rgb = arr[:, :, :3]
    h, w, _ = rgb.shape

    # Respect alpha directly if already transparent >= 20%
    if np.mean(arr[:, :, 3] < 40) > 0.20:
        solid_mask = arr[:, :, 3] >= 128
        bgs, is_dark_bg, is_magenta_bg = _cell_bg_palette(rgb)
    else:
        bgs, is_dark_bg, is_magenta_bg = _cell_bg_palette(rgb)
        rgb_f = rgb.astype(np.float32)
        dists = [np.linalg.norm(rgb_f - b[None, None, :], axis=2) for b in bgs]
        min_dist = np.min(np.stack(dists, axis=0), axis=0)

        thresh = 34.0 if len(bgs) == 1 else 42.0
        if is_magenta_bg:
            mag = rgb_f[:, :, 0] + rgb_f[:, :, 2] - 2.0 * rgb_f[:, :, 1]
            cand = (min_dist < 76.0) | (mag > 120.0)
        else:
            cand = min_dist < thresh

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
            mag_in = (rgb_f[:, :, 0] + rgb_f[:, :, 2] - 2.0 * rgb_f[:, :, 1] > 95.0) & (rgb_f[:, :, 1] < 105.0)
            visited = visited | mag_in

        solid_mask = ~visited

    # Keep main body connected components (>= 1.2% of foreground to drop loose specks during alignment)
    main_mask = solid_mask.copy()
    tot_fg = max(1, int(np.sum(solid_mask)))
    cid_map = np.zeros((h, w), dtype=np.int32)
    keep_main = np.zeros((h, w), dtype=bool)
    cid = 0
    for y0, x0 in zip(*np.where(solid_mask)):
        if cid_map[y0, x0] != 0:
            continue
        cid += 1
        pts = []
        q = collections.deque([(int(y0), int(x0))])
        cid_map[y0, x0] = cid
        while q:
            py, px = q.popleft()
            pts.append((py, px))
            for ny, nx in ((py - 1, px), (py + 1, px), (py, px - 1), (py, px + 1)):
                if 0 <= ny < h and 0 <= nx < w and solid_mask[ny, nx] and cid_map[ny, nx] == 0:
                    cid_map[ny, nx] = cid
                    q.append((ny, nx))
        if len(pts) >= max(24, int(tot_fg * 0.015)):
            for py, px in pts:
                keep_main[py, px] = True
    if np.any(keep_main):
        main_mask = keep_main

    # Defringe outer 1px anti-aliased boundary against clean eroded interior
    pad = np.pad(main_mask, 1, mode="constant", constant_values=False)
    eroded = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    border = main_mask & (~eroded)
    clean_rgb = rgb.copy()
    for by, bx in zip(*np.where(border)):
        y0, y1 = max(0, by - 2), min(h, by + 3)
        x0, x1 = max(0, bx - 2), min(w, bx + 3)
        sub = eroded[y0:y1, x0:x1]
        if np.any(sub):
            clean_rgb[by, bx] = np.median(rgb[y0:y1, x0:x1][sub], axis=0).astype(np.uint8)

    # Extract saturated glowing accents + luminous bleed over black background
    rgb_f = rgb.astype(np.float32) / 255.0
    maxc = np.max(rgb_f, axis=2)
    sat = maxc - np.min(rgb_f, axis=2)
    pix_n = rgb_f / np.maximum(0.01, np.linalg.norm(rgb_f, axis=2, keepdims=True))
    tgt_n = hue_target / max(0.01, np.linalg.norm(hue_target))
    hue_sim = np.sum(pix_n * tgt_n[None, None, :], axis=2)

    glow_core = main_mask & (sat >= 0.30) & (maxc >= 0.56) & (hue_sim >= 0.85)
    # On dark backdrops, also preserve vivid energy beams/flares just outside solid mask
    if is_dark_bg:
        bleed = (~main_mask) & (sat >= 0.34) & (maxc >= 0.32) & (hue_sim >= 0.86)
        glow_mask = glow_core | bleed
    else:
        glow_mask = glow_core

    # Modulate emissive intensity by combat row contract (windup=1.45, magic=1.65, death fades out)
    row_gain = [1.0, 1.05, 1.45, 1.25, 1.65, 0.85, 0.35][min(row_idx, 6)]
    if row_idx == 6:
        # Death row fades down sharply across frames
        row_gain = 0.25
    glow_rgb = np.clip(rgb.astype(np.float32) * row_gain, 0, 255).astype(np.uint8)
    glow_rgb[~glow_mask] = 0

    return clean_rgb, main_mask, glow_rgb, glow_mask


# ---------------------------------------------------------------------------
# 3 & 4. Mathematical Bottom-Center Alignment + Bayer 4x4 + Sel-Out + Normal
# ---------------------------------------------------------------------------
def _bayer4_matrix(h: int, w: int) -> np.ndarray:
    b4 = (
        np.array(
            [
                [0, 8, 2, 10],
                [12, 4, 14, 6],
                [3, 11, 1, 9],
                [15, 7, 13, 5],
            ],
            dtype=np.float32,
        )
        / 16.0
    ) - 0.5
    return np.tile(b4, (math.ceil(h / 4), math.ceil(w / 4)))[:h, :w]


def _compute_normal_frame(body_rgb: np.ndarray, solid_mask: np.ndarray) -> np.ndarray:
    """Compute normalized unit tangent/camera-space normals via Euclidean silhouette dome + Scharr luminance relief."""
    h, w = solid_mask.shape
    neutral = np.array([128, 128, 255], dtype=np.uint8)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, :3] = neutral
    if not np.any(solid_mask):
        return out

    # Exact Euclidean distance from silhouette edge
    pad = np.pad(solid_mask, 1, mode="constant", constant_values=False)
    interior = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    border = solid_mask & (~interior)
    by, bx = np.where(border)
    my, mx = np.where(solid_mask)
    edt = np.zeros((h, w), dtype=np.float32)
    if len(by) > 0 and len(my) > 0:
        dy = (my[:, None].astype(np.float32) - by[None, :].astype(np.float32)) ** 2
        dx = (mx[:, None].astype(np.float32) - bx[None, :].astype(np.float32)) ** 2
        dmin = np.sqrt(np.min(dy + dx, axis=1))
        max_d = max(3.0, float(np.percentile(dmin, 95)))
        edt[my, mx] = np.clip(dmin / max_d, 0.0, 1.0)

    lum = (0.299 * body_rgb[:, :, 0] + 0.587 * body_rgb[:, :, 1] + 0.114 * body_rgb[:, :, 2]).astype(np.float32) / 255.0
    height_map = np.where(solid_mask, np.power(edt, 0.55) * 0.72 + lum * 0.28, 0.0)
    # Smooth macro dome slightly before taking Scharr gradient
    h_img = Image.fromarray(np.clip(height_map * 255.0, 0, 255).astype(np.uint8), mode="L").filter(
        ImageFilter.GaussianBlur(radius=1.1)
    )
    hf = np.array(h_img, dtype=np.float32) / 255.0

    p = np.pad(hf, 1, mode="edge")
    # Scharr 3x3 gradient (gx, gy)
    gx = (
        3.0 * p[:-2, 2:] + 10.0 * p[1:-1, 2:] + 3.0 * p[2:, 2:]
        - (3.0 * p[:-2, :-2] + 10.0 * p[1:-1, :-2] + 3.0 * p[2:, :-2])
    ) / 16.0
    gy = (
        3.0 * p[2:, :-2] + 10.0 * p[2:, 1:-1] + 3.0 * p[2:, 2:]
        - (3.0 * p[:-2, :-2] + 10.0 * p[:-2, 1:-1] + 3.0 * p[:-2, 2:])
    ) / 16.0

    strength = 2.6
    nx = -gx * strength
    ny = gy * strength  # Y-up in camera/shader normal convention
    nz = np.full((h, w), 0.75, dtype=np.float32)
    vec = np.stack([nx, ny, nz], axis=2)
    vec[:, :, 2] = np.maximum(vec[:, :, 2], 0.12)
    vlen = np.linalg.norm(vec, axis=2, keepdims=True)
    vec_unit = vec / np.maximum(vlen, 1e-4)
    enc = np.clip(np.round((vec_unit * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)

    out[solid_mask, :3] = enc[solid_mask]
    out[solid_mask, 3] = 255
    return out


def process_sheet(args: argparse.Namespace) -> Tuple[Path, Path, Path, Path, Dict[str, Any]]:
    ensure_isolation()
    in_path = Path(args.input)
    if not in_path.is_absolute():
        in_path = ROOT / in_path
    if not in_path.is_file():
        raise FileNotFoundError(f"Missing input spritesheet: {in_path}")

    im_in = Image.open(in_path).convert("RGBA")
    cols, rows = int(args.cols), int(args.rows)
    fs = int(args.frame_size)
    cells = slice_grid_cells(im_in, cols, rows)

    if args.emissive_hue == "auto":
        # Probe Row 0 and Row 2 cells to auto-detect bright saturated emissive hue
        fg_probe = []
        for c_im in cells[:8]:
            arr = np.array(c_im.convert("RGB"), dtype=np.uint8).reshape(-1, 3)
            fg_probe.append(arr)
        hue_target = _detect_auto_hue(fg_probe)
    else:
        hue_target = HUE_TARGETS[args.emissive_hue]

    extracted = []
    for idx, c_im in enumerate(cells):
        r_idx = idx // cols
        extracted.append(_extract_cell_layers(c_im, hue_target, r_idx))

    # Compute uniform Bottom-Center scale from Row 0 (idle) bounding boxes
    idle_heights = []
    bboxes = []
    for rgb_c, smask, _, _ in extracted:
        ys, xs = np.where(smask)
        if len(ys) > 0:
            x0, x1 = int(xs.min()), int(xs.max())
            y0, y1 = int(ys.min()), int(ys.max())
            cx = float(np.median(xs))
            bboxes.append((x0, y0, x1, y1, cx, True))
            if len(bboxes) <= cols:
                idle_heights.append(y1 - y0 + 1)
        else:
            bboxes.append((0, 0, 0, 0, 0.0, False))

    ref_h = float(np.median(idle_heights)) if idle_heights else float(extracted[0][1].shape[0]) * 0.78
    target_idle_h = fs * 0.80
    uni_scale = target_idle_h / max(1.0, ref_h)

    aligned_alb: List[np.ndarray] = []
    aligned_masks: List[np.ndarray] = []
    aligned_emi: List[np.ndarray] = []
    aligned_em_masks: List[np.ndarray] = []

    for idx, ((rgb_c, smask, glow_rgb, glow_mask), (x0, y0, x1, y1, cx, valid)) in enumerate(
        zip(extracted, bboxes)
    ):
        col_i = idx % cols
        row_i = idx // cols
        if not valid:
            aligned_alb.append(np.zeros((fs, fs, 3), dtype=np.uint8))
            aligned_masks.append(np.zeros((fs, fs), dtype=bool))
            aligned_emi.append(np.zeros((fs, fs, 3), dtype=np.uint8))
            aligned_em_masks.append(np.zeros((fs, fs), dtype=bool))
            continue

        # Combine body mask & luminous bleed for placement box
        comb_mask = smask | glow_mask
        ys_c, xs_c = np.where(comb_mask)
        cy0, cy1 = int(ys_c.min()), int(ys_c.max())
        cx0, cx1 = int(xs_c.min()), int(xs_c.max())

        # Compute body canvas + emissive canvas at native cell size, mild unsharp before downscale
        rgba_body = np.zeros((rgb_c.shape[0], rgb_c.shape[1], 4), dtype=np.uint8)
        rgba_body[:, :, :3] = np.where(smask[:, :, None], rgb_c, 0)
        rgba_body[:, :, 3] = np.where(smask, 255, 0)
        crop_body = Image.fromarray(rgba_body[cy0 : cy1 + 1, cx0 : cx1 + 1], mode="RGBA")
        crop_body = crop_body.filter(ImageFilter.UnsharpMask(radius=1.0, percent=85, threshold=2))

        rgba_em = np.zeros_like(rgba_body)
        rgba_em[:, :, :3] = np.where(glow_mask[:, :, None], glow_rgb, 0)
        rgba_em[:, :, 3] = np.where(glow_mask, 255, 0)
        crop_em = Image.fromarray(rgba_em[cy0 : cy1 + 1, cx0 : cx1 + 1], mode="RGBA")

        bw = cx1 - cx0 + 1
        bh = cy1 - cy0 + 1
        sw = max(1, int(round(bw * uni_scale)))
        sh = max(1, int(round(bh * uni_scale)))
        # Clamp only if an extreme attack burst would overflow cell bounds
        fit_scale = min(1.0, (fs - 2) / sw, (fs - 2) / sh)
        if fit_scale < 1.0:
            sw = max(1, int(round(sw * fit_scale)))
            sh = max(1, int(round(sh * fit_scale)))

        res_body = crop_body.resize((sw, sh), Image.Resampling.LANCZOS)
        res_em = crop_em.resize((sw, sh), Image.Resampling.BILINEAR)

        # Anchor horizontally on solid body centroid; bottom aligned cleanly at fs - bottom_margin
        solid_cx_scaled = (cx - cx0) * uni_scale * fit_scale
        solid_foot_scaled = (y1 - cy0 + 1) * uni_scale * fit_scale
        dx = int(round((fs * 0.5) - solid_cx_scaled))
        dy = int(round((fs - int(args.bottom_margin)) - solid_foot_scaled))
        dx = max(1, min(fs - sw - 1, dx))
        dy = max(1, min(fs - sh - 1, dy))

        cell_body_im = Image.new("RGBA", (fs, fs), (0, 0, 0, 0))
        cell_body_im.paste(res_body, (dx, dy))
        arr_b = np.array(cell_body_im, dtype=np.uint8)
        b_mask = arr_b[:, :, 3] >= 128

        cell_em_im = Image.new("RGBA", (fs, fs), (0, 0, 0, 0))
        cell_em_im.paste(res_em, (dx, dy))
        arr_e = np.array(cell_em_im, dtype=np.uint8)
        e_mask = arr_e[:, :, 3] >= 96
        if row_i == 6 and col_i >= 2:
            # Progressive emissive shutoff across death collapse frames
            e_mask = e_mask & False

        aligned_alb.append(np.where(b_mask[:, :, None], arr_b[:, :, :3], 0))
        aligned_masks.append(b_mask)
        aligned_emi.append(np.where(e_mask[:, :, None], arr_e[:, :, :3], 0))
        aligned_em_masks.append(e_mask)

    # Dual Palette Quantization (separate body palette + vivid emissive accents + <=6 sel-out tones)
    outline_reserve = 6
    em_reserve = 6
    body_budget = max(12, int(args.colors) - outline_reserve - em_reserve)

    body_samples = np.concatenate([f[m] for f, m in zip(aligned_alb, aligned_masks) if np.any(m)], axis=0)
    sw_p = min(256, len(body_samples))
    sh_p = int(np.ceil(len(body_samples) / sw_p))
    pad_p = sw_p * sh_p - len(body_samples)
    padded_b = np.vstack([body_samples, np.repeat(body_samples[:1], pad_p, axis=0)]) if pad_p > 0 else body_samples
    body_pal = Image.fromarray(padded_b.reshape((sh_p, sw_p, 3)), mode="RGB").quantize(
        colors=body_budget, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )

    em_samples_list = [f[m] for f, m in zip(aligned_emi, aligned_em_masks) if np.any(m)]
    em_pal = None
    if em_samples_list:
        all_em = np.concatenate(em_samples_list, axis=0)
        esw = min(128, len(all_em))
        esh = int(np.ceil(len(all_em) / esw))
        ep = esw * esh - len(all_em)
        ep_arr = np.vstack([all_em, np.repeat(all_em[:1], ep, axis=0)]) if ep > 0 else all_em
        em_pal = Image.fromarray(ep_arr.reshape((esh, esw, 3)), mode="RGB").quantize(
            colors=em_reserve, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
        )

    bayer = _bayer4_matrix(fs, fs) * 6.0
    q_frames: List[np.ndarray] = []
    for b_rgb, b_m, e_rgb, e_m in zip(aligned_alb, aligned_masks, aligned_emi, aligned_em_masks):
        f_dith = np.clip(b_rgb.astype(np.float32) + bayer[:, :, None], 0, 255).astype(np.uint8)
        qb = np.array(Image.fromarray(f_dith, mode="RGB").quantize(palette=body_pal, dither=Image.Dither.NONE).convert("RGB"), dtype=np.uint8)
        if em_pal is not None and np.any(e_m & b_m):
            qe = np.array(Image.fromarray(e_rgb, mode="RGB").quantize(palette=em_pal, dither=Image.Dither.NONE).convert("RGB"), dtype=np.uint8)
            qb = np.where((e_m & b_m)[:, :, None], qe, qb)
        qb[~b_m] = 0
        # Eliminate pure #000000 inside solid body
        pure_blk = b_m & (qb[:, :, 0] < 8) & (qb[:, :, 1] < 8) & (qb[:, :, 2] < 8)
        qb[pure_blk] = np.array([20, 18, 30], dtype=np.uint8)
        q_frames.append(qb)

    # 1px crisp dark Sel-Out contour (quantized <= 6 dark shades)
    dark_tint = np.array([22, 18, 32], dtype=np.float32)
    outline_masks: List[np.ndarray] = []
    raw_outlines: List[np.ndarray] = []
    for b_rgb, b_m in zip(q_frames, aligned_masks):
        pad_a = np.pad(b_m, 1, mode="constant", constant_values=False)
        dil = pad_a[:-2, 1:-1] | pad_a[2:, 1:-1] | pad_a[1:-1, :-2] | pad_a[1:-1, 2:]
        om = dil & (~b_m)
        outline_masks.append(om)
        if np.any(om):
            pr = np.pad(b_rgb.astype(np.float32), ((1, 1), (1, 1), (0, 0)), mode="constant", constant_values=0.0)
            s_rgb = (
                pr[:-2, 1:-1] * pad_a[:-2, 1:-1, None]
                + pr[2:, 1:-1] * pad_a[2:, 1:-1, None]
                + pr[1:-1, :-2] * pad_a[1:-1, :-2, None]
                + pr[1:-1, 2:] * pad_a[1:-1, 2:, None]
            )
            cnt = np.maximum(
                pad_a[:-2, 1:-1].astype(np.float32)
                + pad_a[2:, 1:-1].astype(np.float32)
                + pad_a[1:-1, :-2].astype(np.float32)
                + pad_a[1:-1, 2:].astype(np.float32),
                1.0,
            )[:, :, None]
            raw_outlines.append(np.clip((s_rgb / cnt) * 0.28 + dark_tint * 0.72, 16, 62).astype(np.uint8))
        else:
            raw_outlines.append(np.zeros((fs, fs, 3), dtype=np.uint8))

    out_samples = [o[m] for o, m in zip(raw_outlines, outline_masks) if np.any(m)]
    out_pal = None
    if out_samples:
        all_o = np.concatenate(out_samples, axis=0)
        osw = min(128, len(all_o))
        osh = int(np.ceil(len(all_o) / osw))
        opl = osw * osh - len(all_o)
        op = np.vstack([all_o, np.repeat(all_o[:1], opl, axis=0)]) if opl > 0 else all_o
        out_pal = Image.fromarray(op.reshape((osh, osw, 3)), mode="RGB").quantize(
            colors=outline_reserve, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
        )

    sheet_alb = np.zeros((rows * fs, cols * fs, 4), dtype=np.uint8)
    sheet_emi = np.zeros((rows * fs, cols * fs, 4), dtype=np.uint8)
    sheet_nrm = np.zeros((rows * fs, cols * fs, 4), dtype=np.uint8)

    for idx, (b_rgb, b_m, om, out_r, e_rgb, e_m) in enumerate(
        zip(q_frames, aligned_masks, outline_masks, raw_outlines, aligned_emi, aligned_em_masks)
    ):
        r_i, c_i = divmod(idx, cols)
        y0, y1 = r_i * fs, (r_i + 1) * fs
        x0, x1 = c_i * fs, (c_i + 1) * fs

        final_rgb = b_rgb.copy()
        if np.any(om) and out_pal is not None:
            qo = np.array(Image.fromarray(out_r, mode="RGB").quantize(palette=out_pal, dither=Image.Dither.NONE).convert("RGB"), dtype=np.uint8)
            final_rgb[om] = np.clip(qo[om], 16, 66)

        final_a = b_m | om
        fa = np.zeros((fs, fs, 4), dtype=np.uint8)
        fa[:, :, :3] = np.where(final_a[:, :, None], final_rgb, 0)
        fa[:, :, 3] = np.where(final_a, 255, 0)

        # Emissive kept strictly aligned inside opaque silhouette
        em_act = final_a & e_m & (np.max(e_rgb, axis=2) >= 20)
        fe = np.zeros((fs, fs, 4), dtype=np.uint8)
        fe[:, :, :3] = np.where(em_act[:, :, None], e_rgb, 0)
        fe[:, :, 3] = np.where(em_act, 255, 0)

        fn = _compute_normal_frame(final_rgb, final_a)
        sheet_alb[y0:y1, x0:x1] = fa
        sheet_emi[y0:y1, x0:x1] = fe
        sheet_nrm[y0:y1, x0:x1] = fn

    # Save sheets
    out_dir = Path(args.out_dir) if args.out_dir else (SPRITES_DIR if args.integrate else (RAW_DIR / "_preview" / args.enemy_id))
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.integrate:
        bdir = BACKUPS_DIR / args.enemy_id
        bdir.mkdir(parents=True, exist_ok=True)
        for suf in ("_sheet_v2.png", "_emissive_v2.png", "_normal_v2.png"):
            src = SPRITES_DIR / f"{args.enemy_id}{suf}"
            dst = bdir / f"{args.enemy_id}{suf}"
            if src.exists() and not dst.exists():
                shutil.copy2(src, dst)

    alb_p = out_dir / f"{args.enemy_id}_sheet_v2.png"
    emi_p = out_dir / f"{args.enemy_id}_emissive_v2.png"
    nrm_p = out_dir / f"{args.enemy_id}_normal_v2.png"
    Image.fromarray(sheet_alb, mode="RGBA").save(alb_p, "PNG")
    Image.fromarray(sheet_emi, mode="RGBA").save(emi_p, "PNG")
    Image.fromarray(sheet_nrm, mode="RGBA").save(nrm_p, "PNG")

    # Audit comparison image (Raw vs 2x Nearest + green Bottom-Center floor guides vs Emissive 2x vs Normal 2x)
    QA_DIR.mkdir(parents=True, exist_ok=True)
    zw, zh = cols * fs * 2, rows * fs * 2
    hdr_h = 44
    audit = Image.new("RGB", (zw * 4 + 40, zh + hdr_h + 16), (18, 22, 32))
    dr = ImageDraw.Draw(audit)
    dr.text((14, 12), f"OCTOPATH POSTPROC AUDIT: {args.enemy_id} | Cell={fs}x{fs} | BottomMargin={args.bottom_margin}px", fill=(245, 224, 150))

    raw_fit = im_in.convert("RGB").resize((zw, zh), Image.Resampling.BILINEAR)
    audit.paste(raw_fit, (8, hdr_h))
    dr.text((8, hdr_h - 16), "1. ORIGINAL IA RAW", fill=(255, 190, 140))

    for pi, (label, arr_s, bgc) in enumerate([
        ("2. ALBEDO 2x NEAREST (+chao verde)", sheet_alb, (34, 40, 56)),
        ("3. EMISSIVO 2x NEAREST", sheet_emi, (10, 12, 18)),
        ("4. NORMAL MAP 2x NEAREST", sheet_nrm, (128, 128, 255)),
    ], 1):
        px = 8 + pi * (zw + 8)
        dr.text((px, hdr_h - 16), label, fill=(180, 225, 255))
        im_s = Image.fromarray(arr_s, mode="RGBA").resize((zw, zh), Image.Resampling.NEAREST)
        panel = Image.new("RGB", (zw, zh), bgc)
        panel.paste(im_s, (0, 0), im_s)
        audit.paste(panel, (px, hdr_h))
        if pi == 1:
            for r in range(rows):
                fy = hdr_h + (r + 1) * fs * 2 - int(args.bottom_margin) * 2
                dr.line([(px, fy), (px + zw, fy)], fill=(80, 255, 130), width=1)

    audit_p = QA_DIR / f"postproc_{args.enemy_id}_audit.png"
    audit.save(audit_p, "PNG")

    # Metrics JSON
    op = sheet_alb[:, :, 3] > 0
    translucent = int(np.sum((sheet_alb[:, :, 3] > 0) & (sheet_alb[:, :, 3] < 255)))
    pure_blk = int(np.sum(op & (sheet_alb[:, :, 0] == 0) & (sheet_alb[:, :, 1] == 0) & (sheet_alb[:, :, 2] == 0)))
    ucols = int(len(np.unique(sheet_alb[op][:, :3].reshape(-1, 3), axis=0))) if np.any(op) else 0
    emi_cov = float(np.sum(sheet_emi[:, :, 3] > 0)) / float(max(1, np.sum(op))) * 100.0
    nvec = (sheet_nrm[op][:, :3].astype(np.float32) / 255.0) * 2.0 - 1.0
    nlens = np.linalg.norm(nvec, axis=1)
    unit_ok = float(np.mean(np.abs(nlens - 1.0) <= 0.08) * 100.0) if len(nlens) > 0 else 0.0
    neutral = np.array([128, 128, 255], dtype=np.uint8)
    bg_ok = bool(np.all(sheet_nrm[~op][:, :3] == neutral)) if np.any(~op) else True

    report = {
        "enemy_id": args.enemy_id,
        "sheet_size": [cols * fs, rows * fs],
        "frame_size": [fs, fs],
        "unique_colors": ucols,
        "translucent_pixels": translucent,
        "pure_black_pixels": pure_blk,
        "emissive_coverage_pct": round(emi_cov, 2),
        "normal_unit_valid_pct": round(unit_ok, 2),
        "normal_bg_neutral_ok": bg_ok,
        "audit_image": str(audit_p.relative_to(ROOT)).replace("\\", "/"),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return alb_p, emi_p, nrm_p, audit_p, report


def integrate_into_godot(enemy_id: str, fs: int, cols: int, rows: int) -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8-sig"))
    manifest[enemy_id] = {
        "path": f"res://assets/sprites/{enemy_id}_sheet_v2.png",
        "emissive_path": f"res://assets/sprites/{enemy_id}_emissive_v2.png",
        "normal_path": f"res://assets/sprites/{enemy_id}_normal_v2.png",
        "width": fs * cols,
        "height": fs * rows,
        "frame_w": fs,
        "frame_h": fs,
        "hframes": cols,
        "vframes": rows,
        "rows": {
            "idle": 0,
            "move": 1,
            "walk": 1,
            "windup": 2,
            "charge": 2,
            "attack_phys": 3,
            "attack": 3,
            "attack_magic": 4,
            "cast": 4,
            "hit": 5,
            "death": 6,
        },
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    subprocess.run([str(GODOT_EXE), "--headless", "--path", str(ROOT), "--import"], check=True)
    imp = SPRITES_DIR / f"{enemy_id}_normal_v2.png.import"
    if imp.is_file():
        txt = imp.read_text(encoding="utf-8")
        ntxt = txt
        for k, v in [("compress/mode", "0"), ("mipmaps/generate", "false"), ("process/hdr_as_srgb", "false"), ("detect_3d/compress_to", "0")]:
            ntxt = re.sub(rf"^{re.escape(k)}=.*$", f"{k}={v}", ntxt, flags=re.M)
        if ntxt != txt:
            imp.write_text(ntxt, encoding="utf-8")
            subprocess.run([str(GODOT_EXE), "--headless", "--path", str(ROOT), "--import"], check=True)

    qa_scene = ROOT / "tools" / "qa_single_enemy_bestiary.tscn"
    if qa_scene.is_file():
        subprocess.run(
            [str(GODOT_EXE), "--rendering-driver", "d3d12", "--path", str(ROOT), "res://tools/qa_single_enemy_bestiary.tscn", "--", f"--enemy-id={enemy_id}"],
            check=True,
        )


def main() -> int:
    p = argparse.ArgumentParser(description="Convert raw 4x7 AI spritesheets to Octopath HD-2D maps")
    p.add_argument("--input", required=True)
    p.add_argument("--enemy-id", required=True)
    p.add_argument("--frame-size", type=int, default=128)
    p.add_argument("--emissive-hue", choices=list(HUE_TARGETS.keys()) + ["auto"], default="auto")
    p.add_argument("--colors", type=int, default=36)
    p.add_argument("--rows", type=int, default=7)
    p.add_argument("--cols", type=int, default=4)
    p.add_argument("--bottom-margin", type=int, default=4)
    p.add_argument("--out-dir", default="")
    p.add_argument("--integrate", action="store_true")
    args = p.parse_args()

    process_sheet(args)
    if args.integrate:
        integrate_into_godot(args.enemy_id, args.frame_size, args.cols, args.rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
