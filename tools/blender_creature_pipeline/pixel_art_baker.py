"""HD-2D Pixel Art Baker & GATE 3 Validator for Blender dual-pass creature renders."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageEnhance

BAYER_4X4 = (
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
    - 0.5
)


def _downsample_crisp(rgba_hi: Image.Image, target_size: int) -> Tuple[np.ndarray, np.ndarray]:
    """Premultiplied crisp downsample returning uint8 RGBA and boolean opaque mask."""
    arr = np.array(rgba_hi.convert("RGBA"), dtype=np.float32)
    alpha = arr[:, :, 3:4] / 255.0
    premul = arr[:, :, :3] * alpha
    rgb_img = Image.fromarray(np.clip(premul, 0, 255).astype(np.uint8), mode="RGB")
    a_img = Image.fromarray(arr[:, :, 3].astype(np.uint8), mode="L")

    rgb_lo = np.array(rgb_img.resize((target_size, target_size), Image.Resampling.BOX), dtype=np.float32)
    a_lo = np.array(a_img.resize((target_size, target_size), Image.Resampling.BILINEAR), dtype=np.float32)

    mask = a_lo >= 96.0
    # Un-premultiply safely where opaque
    safe_a = np.maximum(a_lo[:, :, None] / 255.0, 0.25)
    unpre = np.where(mask[:, :, None], rgb_lo / safe_a, 0.0)
    unpre = np.clip(unpre, 0, 255).astype(np.uint8)
    return unpre, mask


def _add_pixel_outline(rgb: np.ndarray, mask: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Add a 1px hue-shifted dark pixel-art outline around opaque silhouette borders."""
    h, w = mask.shape
    padded_m = np.pad(mask, 1, mode="constant", constant_values=False)
    padded_rgb = np.pad(rgb.astype(np.float32), ((1, 1), (1, 1), (0, 0)), mode="constant", constant_values=0.0)

    n_up = padded_m[0:h, 1 : w + 1]
    n_dn = padded_m[2 : h + 2, 1 : w + 1]
    n_lt = padded_m[1 : h + 1, 0:w]
    n_rt = padded_m[1 : h + 1, 2 : w + 2]

    outline_mask = (~mask) & (n_up | n_dn | n_lt | n_rt)

    # Compute average neighbor RGB for hue-shifted outline (#090b12 base + 24% neighbor tint)
    accum_rgb = np.zeros((h, w, 3), dtype=np.float32)
    counts = np.zeros((h, w, 1), dtype=np.float32)
    for m_sh, rgb_sh in [
        (n_up, padded_rgb[0:h, 1 : w + 1]),
        (n_dn, padded_rgb[2 : h + 2, 1 : w + 1]),
        (n_lt, padded_rgb[1 : h + 1, 0:w]),
        (n_rt, padded_rgb[1 : h + 1, 2 : w + 2]),
    ]:
        accum_rgb += np.where(m_sh[:, :, None], rgb_sh, 0.0)
        counts += m_sh[:, :, None].astype(np.float32)

    avg_neighbor = np.where(counts > 0, accum_rgb / np.maximum(counts, 1.0), 0.0)
    dark_base = np.array([10.0, 12.0, 20.0], dtype=np.float32)
    outline_raw = dark_base * 0.72 + avg_neighbor * 0.28
    # Snap outline colors onto 4 clean stepped levels so total palette stays <= 32 colors
    outline_col = np.clip(np.round(outline_raw / 14.0) * 14.0, 8, 36).astype(np.uint8)

    out_rgb = rgb.copy()
    out_rgb[outline_mask] = outline_col[outline_mask]
    full_mask = mask | outline_mask
    return out_rgb, full_mask, outline_mask


def _quantize_cell_batch(
    interior_pixels_list: List[Tuple[np.ndarray, np.ndarray]],
    max_palette_colors: int = 24,
) -> List[np.ndarray]:
    """Quantize all interior pixels of a single creature into ONE shared curated pixel-art palette."""
    all_pts = []
    for rgb, mask in interior_pixels_list:
        pts = rgb[mask]
        if len(pts) > 0:
            all_pts.append(pts)
    if not all_pts:
        return [rgb for rgb, _ in interior_pixels_list]

    stacked = np.vstack(all_pts)
    # Build synthetic rectangular swatch so Pillow computes a single globally consistent palette across all 28 frames
    n = len(stacked)
    side = int(np.ceil(np.sqrt(n)))
    padded = np.zeros((side * side, 3), dtype=np.uint8)
    padded[:n] = stacked
    swatch = Image.fromarray(padded.reshape((side, side, 3)), mode="RGB")
    q_swatch = swatch.quantize(colors=max_palette_colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    palette_rgb = np.array(q_swatch.getpalette()[: max_palette_colors * 3], dtype=np.float32).reshape((-1, 3))

    out_cells: List[np.ndarray] = []
    for rgb, mask in interior_pixels_list:
        h, w, _ = rgb.shape
        # Apply subtle 4x4 Bayer ordered dithering ONLY on flat interior pixels before nearest palette lookup
        bayer = np.tile(BAYER_4X4, (h // 4 + 1, w // 4 + 1))[:h, :w, None]
        dithered = np.clip(rgb.astype(np.float32) + bayer * 10.0, 0, 255)
        flat = dithered.reshape((-1, 3))
        # Nearest palette color (Euclidean squared distance in RGB)
        dists = ((flat[:, None, :] - palette_rgb[None, :, :]) ** 2).sum(axis=2)
        nearest_idx = np.argmin(dists, axis=1)
        quant = palette_rgb[nearest_idx].reshape((h, w, 3)).astype(np.uint8)
        res = np.where(mask[:, :, None], quant, 0).astype(np.uint8)
        out_cells.append(res)
    return out_cells


def _bake_emissive_cell(
    em_hi: Image.Image,
    target_size: int,
    interior_mask: np.ndarray,
) -> np.ndarray:
    """Downsample emission pass strictly locked inside creature body interior."""
    arr = np.array(em_hi.convert("RGBA"), dtype=np.uint8)
    rgb_img = Image.fromarray(arr[:, :, :3], mode="RGB")
    lo = np.array(rgb_img.resize((target_size, target_size), Image.Resampling.BOX), dtype=np.float32)

    lum = np.max(lo, axis=2)
    em_active = interior_mask & (lum >= 24.0)
    # Boost core clarity cleanly
    boosted = np.clip(lo * 1.25, 0, 255).astype(np.uint8)
    out = np.zeros((target_size, target_size, 4), dtype=np.uint8)
    out[:, :, :3] = np.where(em_active[:, :, None], boosted, 0)
    out[:, :, 3] = np.where(em_active, np.clip(lum * 2.2, 160, 255).astype(np.uint8), 0)
    return out


def bake_creature_sheet(
    creature_id: str,
    temp_render_dir: Path,
    out_sheet_path: Path,
    out_emissive_path: Path,
    cell_size: int,
    is_floating: bool = False,
    palette_colors: int = 24,
) -> Dict[str, object]:
    """Assemble 7x4 spritesheet + aligned emissive map from 28 Blender dual-pass PNGs and run GATE 3."""
    cells_beauty_raw: List[Tuple[np.ndarray, np.ndarray]] = []
    cells_em_hi: List[Image.Image] = []

    for r in range(7):
        for c in range(4):
            b_path = temp_render_dir / f"beauty_r{r}_c{c}.png"
            e_path = temp_render_dir / f"emissive_r{r}_c{c}.png"
            b_img = Image.open(b_path).convert("RGBA")
            # Mild pixel-art vibrance + contrast punch before quantization
            rgb_only = ImageEnhance.Color(b_img.convert("RGB")).enhance(1.16)
            rgb_only = ImageEnhance.Contrast(rgb_only).enhance(1.10)
            b_enhanced = Image.merge("RGBA", (*rgb_only.split(), b_img.getchannel("A")))

            rgb_lo, mask_lo = _downsample_crisp(b_enhanced, cell_size)
            cells_beauty_raw.append((rgb_lo, mask_lo))
            cells_em_hi.append(Image.open(e_path).convert("RGBA"))

    # Shift grounded creatures down uniformly so idle frame bottom touches cell_size - 3
    shift_y = 0
    if not is_floating:
        idle0_mask = cells_beauty_raw[0][1]
        ys = np.where(idle0_mask)[0]
        if len(ys) > 0:
            max_y = int(ys.max())
            target_bottom = cell_size - 3
            # Clamp shift so taller windup/wings don't clip bottom edge
            all_live_max_y = max(
                int(np.where(m)[0].max()) if np.any(m) else 0
                for m in [cells_beauty_raw[i][1] for i in range(24)]
            )
            shift_y = min(target_bottom - max_y, (cell_size - 2) - all_live_max_y)
            if shift_y != 0:
                shifted_raw = []
                shifted_em = []
                for idx, (rgb, m) in enumerate(cells_beauty_raw):
                    new_rgb = np.zeros_like(rgb)
                    new_m = np.zeros_like(m)
                    em_arr = np.array(cells_em_hi[idx], dtype=np.uint8)
                    hi_shift = shift_y * (em_arr.shape[0] // cell_size)
                    new_em = np.zeros_like(em_arr)
                    if shift_y > 0:
                        new_rgb[shift_y:] = rgb[:-shift_y]
                        new_m[shift_y:] = m[:-shift_y]
                        new_em[hi_shift:] = em_arr[:-hi_shift]
                    else:
                        s = -shift_y
                        hs = -hi_shift
                        new_rgb[:-s] = rgb[s:]
                        new_m[:-s] = m[s:]
                        new_em[:-hs] = em_arr[hs:]
                    shifted_raw.append((new_rgb, new_m))
                    shifted_em.append(Image.fromarray(new_em, mode="RGBA"))
                cells_beauty_raw = shifted_raw
                cells_em_hi = shifted_em

    # Global curated palette quantization across all 28 frames (up to 24 interior colors + outlines)
    quant_interiors = _quantize_cell_batch(cells_beauty_raw, max_palette_colors=palette_colors)

    sheet_w, sheet_h = cell_size * 4, cell_size * 7
    sheet_arr = np.zeros((sheet_h, sheet_w, 4), dtype=np.uint8)
    em_arr_full = np.zeros((sheet_h, sheet_w, 4), dtype=np.uint8)

    for idx in range(28):
        r, c = divmod(idx, 4)
        q_rgb = quant_interiors[idx]
        interior_m = cells_beauty_raw[idx][1].copy()

        # Subtle ordered ash-dissolve on final 2 death frames (Row 6, Col 2 & 3) keeping silhouette readable
        if r == 6 and c >= 2 and np.any(interior_m):
            bayer = np.tile(BAYER_4X4 + 0.5, (cell_size // 4 + 1, cell_size // 4 + 1))[:cell_size, :cell_size]
            thresh = 0.28 if c == 2 else 0.58
            interior_m = interior_m & (bayer >= thresh)

        out_rgb, full_mask, _outline_m = _add_pixel_outline(q_rgb, interior_m)
        cell_rgba = np.zeros((cell_size, cell_size, 4), dtype=np.uint8)
        cell_rgba[:, :, :3] = np.where(full_mask[:, :, None], out_rgb, 0)
        cell_rgba[:, :, 3] = np.where(full_mask, 255, 0)

        # Emissive strictly inside interior (not outline, dimmer in final death frame)
        em_cell = _bake_emissive_cell(cells_em_hi[idx], cell_size, interior_m)
        if r == 6 and c == 3:
            em_cell[:, :, 3] = (em_cell[:, :, 3].astype(np.float32) * 0.25).astype(np.uint8)

        y0, x0 = r * cell_size, c * cell_size
        sheet_arr[y0 : y0 + cell_size, x0 : x0 + cell_size] = cell_rgba
        em_arr_full[y0 : y0 + cell_size, x0 : x0 + cell_size] = em_cell

    out_sheet_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(sheet_arr, mode="RGBA").save(out_sheet_path, format="PNG")
    Image.fromarray(em_arr_full, mode="RGBA").save(out_emissive_path, format="PNG")

    return validate_gate3(creature_id, sheet_arr, em_arr_full, cell_size)


def validate_gate3(
    creature_id: str,
    sheet_arr: np.ndarray,
    em_arr: np.ndarray,
    cell_size: int,
) -> Dict[str, object]:
    """Strict GATE 3 pixel-art quality & Godot contract validator."""
    issues: List[str] = []
    exp_h, exp_w = cell_size * 7, cell_size * 4
    if sheet_arr.shape != (exp_h, exp_w, 4):
        issues.append(f"sheet shape {sheet_arr.shape} != {(exp_h, exp_w, 4)}")
    if em_arr.shape != (exp_h, exp_w, 4):
        issues.append(f"emissive shape {em_arr.shape} != {(exp_h, exp_w, 4)}")

    empty_frames = 0
    row_diffs = []
    for r in range(7):
        prev_cell = None
        max_diff_row = 0
        for c in range(4):
            cell = sheet_arr[r * cell_size : (r + 1) * cell_size, c * cell_size : (c + 1) * cell_size]
            opaque = int(np.sum(cell[:, :, 3] > 0))
            if opaque < 16:
                empty_frames += 1
                issues.append(f"frame ({r},{c}) too empty ({opaque} px)")
            if prev_cell is not None:
                diff = int(np.sum(np.any(cell != prev_cell, axis=2)))
                max_diff_row = max(max_diff_row, diff)
            prev_cell = cell
        row_diffs.append(max_diff_row)
        if max_diff_row == 0:
            issues.append(f"row {r} has identical frames (zero motion)")

    # Emissive pixels must never appear outside opaque silhouette
    leak = int(np.sum((em_arr[:, :, 3] > 0) & (sheet_arr[:, :, 3] == 0)))
    if leak > 0:
        issues.append(f"emissive leaks outside silhouette ({leak} px)")

    opaque_cols = sheet_arr[sheet_arr[:, :, 3] > 0][:, :3]
    unique_colors = int(len(np.unique(opaque_cols.reshape((-1, 3)), axis=0))) if len(opaque_cols) else 0

    return {
        "id": creature_id,
        "ok": len(issues) == 0,
        "issues": issues,
        "cell_size": cell_size,
        "unique_colors": unique_colors,
        "row_max_diffs": row_diffs,
        "emissive_leak_px": leak,
    }


def main() -> int:
    import argparse
    import json
    import sys

    parser = argparse.ArgumentParser(description="Bake 28 Blender dual-pass frames into HD-2D 7x4 sheet + emissive")
    parser.add_argument("--manifest", type=str, required=True, help="Path to JSON bake queue")
    args = parser.parse_args()

    pipeline_dir = Path(__file__).resolve().parent
    root_dir = pipeline_dir.parent.parent
    jobs = json.loads(Path(args.manifest).read_text(encoding="utf-8-sig"))
    results = []
    for job in jobs:
        cid = job["id"]
        temp_dir = Path(job["temp_render_dir"])
        out_sheet = root_dir / "assets" / "sprites" / f"{cid}_sheet_v2.png"
        out_em = root_dir / "assets" / "sprites" / f"{cid}_emissive_v2.png"
        res = bake_creature_sheet(
            creature_id=cid,
            temp_render_dir=temp_dir,
            out_sheet_path=out_sheet,
            out_emissive_path=out_em,
            cell_size=int(job["cell"]),
            is_floating=bool(job.get("floating", False)),
            palette_colors=int(job.get("palette", 24)),
        )
        results.append(res)
        print(f"[GATE 3] {cid}: ok={res['ok']} colors={res['unique_colors']} diffs={res['row_max_diffs']} issues={res['issues']}")
        if not res["ok"]:
            print(json.dumps(res, indent=2))
            return 2

    report_path = pipeline_dir / "_last_run_report.json"
    report_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"=== BAKE COMPLETE: {len(results)}/{len(jobs)} PASSED GATE 3 ===")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())

