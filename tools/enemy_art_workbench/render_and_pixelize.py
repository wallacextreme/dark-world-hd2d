"""Deterministic Blender 5.3 -> HD-2D Pixel Art Multi-Pass Packager.

Usage (Catalog mode - all 45 base enemies):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b \
      "assets/3d/enemies/{id}/{id}.blend" --gpu-backend opengl --python-exit-code 1 \
      --python "tools/enemy_art_workbench/render_and_pixelize.py" -- --enemy-id {id}

Usage (Boss Factory config mode - Observador & future bosses):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b \
      "assets/3d/enemies/{id}/{id}.blend" --gpu-backend opengl --python-exit-code 1 \
      --python "tools/enemy_art_workbench/render_and_pixelize.py" -- \
      --enemy-id {id} --boss-config "assets/3d/enemies/{id}/boss_spec.json"

Also supports standalone Python 3 post-processing mode:
  python tools/enemy_art_workbench/render_and_pixelize.py --postprocess-only --enemy-id {id} [--boss-config ...] --tmp-dir ...
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CATALOG_PATH = os.path.join(ROOT, "docs", "enemies", "enemy_master_catalog.json")

TEXEL_METERS_PER_PX = 0.05  # 64px -> 3.2m ortho_scale, 128px -> 6.4m ortho_scale
OVERSAMPLE = 4              # 64->256, 128->512 clean integer downscale
ALPHA_THRESHOLD = 140       # Binary threshold (<140 -> 0, >=140 -> 255)

REGION_OUTLINE_BASE = {
    "Castelo Imperial": (26, 20, 42),
    "Santuario": (28, 22, 46),
    "Floresta": (18, 28, 24),
    "Abismo": (34, 18, 38),
    "Caverna": (22, 26, 40),
    "Torre": (30, 26, 48),
    "Fosso": (28, 18, 32),
    "Coliseu": (34, 24, 30),
    "Ruinas Magitek": (24, 24, 38),
}


def load_enemy_config(enemy_id: str, boss_config_path: str = "") -> dict:
    """Load creature render/packaging config from --boss-config or fallback to master catalog."""
    if boss_config_path:
        cfg_abs = boss_config_path if os.path.isabs(boss_config_path) else os.path.join(ROOT, boss_config_path)
        with open(cfg_abs, "r", encoding="utf-8-sig") as f:
            cfg = json.load(f)
        sc = cfg.get("sheet_contract", {})
        cell_w = int(sc.get("cell_w", 128 if cfg.get("is_boss", True) else 64))
        cell_h = int(sc.get("cell_h", 128 if cfg.get("is_boss", True) else 64))
        return {
            "id": cfg.get("id", enemy_id),
            "sprite_key_alvo": cfg.get("sprite_key", cfg.get("id", enemy_id)),
            "is_boss": bool(cfg.get("is_boss", True)),
            "resolucao_alvo": f"{cell_w}x{cell_h}",
            "regiao_habitat": cfg.get("habitat_region", "Abismo"),
            "texel_meters_per_px": float(cfg.get("texel_meters_per_px", TEXEL_METERS_PER_PX)),
            "oversample": int(cfg.get("oversample", OVERSAMPLE)),
            "max_colors": int(sc.get("max_colors", 64 if cfg.get("is_boss", True) else 40)),
            "alpha_threshold": int(sc.get("alpha_threshold", ALPHA_THRESHOLD)),
            "cols": int(sc.get("columns", 4)),
            "rows": int(sc.get("rows", 7)),
        }

    with open(CATALOG_PATH, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    for e in data.get("enemies", []):
        if e.get("id") == enemy_id:
            return e
    raise KeyError(f"Enemy '{enemy_id}' not found in {CATALOG_PATH} (pass --boss-config for standalone Boss Factory specs)")


def parse_resolution(res_str: str, is_boss: bool) -> tuple[int, int]:
    if res_str and "x" in res_str.lower():
        parts = res_str.lower().split("x")
        return int(parts[0].strip()), int(parts[1].strip())
    return (128, 128) if is_boss else (64, 64)


def run_blender_stage(args) -> None:
    import bpy

    entry = load_enemy_config(args.enemy_id, args.boss_config)
    is_boss = bool(entry.get("is_boss", False))
    cell_w, cell_h = parse_resolution(entry.get("resolucao_alvo", ""), is_boss)
    oversample = int(entry.get("oversample", OVERSAMPLE))
    texel_mpp = float(entry.get("texel_meters_per_px", TEXEL_METERS_PER_PX))

    scene = bpy.context.scene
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

    scene.render.resolution_x = cell_w * oversample
    scene.render.resolution_y = cell_h * oversample
    scene.render.resolution_percentage = 100

    cam = scene.camera
    if cam and cam.data and cam.data.type == "ORTHO":
        cam.data.ortho_scale = max(cell_w, cell_h) * texel_mpp

    vl = bpy.context.view_layer
    existing = {a.name for a in vl.aovs}
    for aov_name in ("HD2D_Emissive", "HD2D_Normal"):
        if aov_name not in existing:
            a = vl.aovs.add()
            a.name = aov_name
            a.type = "COLOR"

    tmp_dir = args.tmp_dir or os.path.join(ROOT, "tools", "enemy_art_workbench", "_tmp_aov", args.enemy_id)
    if os.path.exists(tmp_dir):
        shutil.rmtree(tmp_dir)
    os.makedirs(tmp_dir, exist_ok=True)

    comp = scene.compositing_node_group
    if comp is None:
        raise RuntimeError("Scene missing compositing_node_group. Re-create from hd2d_enemy_studio.blend!")
    fo = next((n for n in comp.nodes if n.bl_idname == "CompositorNodeOutputFile"), None)
    if fo is None:
        raise RuntimeError("Compositor missing CompositorNodeOutputFile!")

    fo.directory = tmp_dir + os.sep
    fo.file_name = ""
    fo.format.media_type = "IMAGE"
    fo.format.file_format = "PNG"
    fo.format.color_mode = "RGBA"
    fo.format.color_depth = "8"
    fo.format.compression = 15
    fo.format.color_management = "OVERRIDE"
    fo.format.view_settings.view_transform = "Standard"
    fo.format.view_settings.look = "None"
    fo.save_as_render = True

    scene.render.filepath = os.path.abspath(os.path.join(tmp_dir, "_beauty_frame_"))
    scene.frame_start = 1
    scene.frame_end = args.frames
    bpy.ops.render.render(animation=True)

    py_exe = os.environ.get("DARKWORLD_PYTHON", "python")
    cmd = [
        py_exe,
        os.path.abspath(__file__),
        "--postprocess-only",
        "--enemy-id",
        args.enemy_id,
        "--tmp-dir",
        tmp_dir,
        "--frames",
        str(args.frames),
    ]
    if args.boss_config:
        cmd.extend(["--boss-config", args.boss_config])
    if args.keep_tmp:
        cmd.append("--keep-tmp")
    res = subprocess.run(cmd, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Postprocess stage failed with exit code {res.returncode}")


def find_frame_file(tmp_dir: str, prefix: str, frame_idx: int) -> str:
    """Locate Blender 5.3 File Output PNG for a pass (`albedo`, `emissive`, `normal`) and 1-based frame."""
    candidates = [
        os.path.join(tmp_dir, f"{prefix}{frame_idx:04d}.png"),
        os.path.join(tmp_dir, f"{prefix}_{frame_idx:04d}.png"),
        os.path.join(tmp_dir, f"{prefix}{frame_idx}.png"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    pat = re.compile(rf"^{re.escape(prefix)}[_-]?0*{frame_idx}\.png$", re.IGNORECASE)
    for fn in os.listdir(tmp_dir):
        if pat.match(fn):
            return os.path.join(tmp_dir, fn)
    raise FileNotFoundError(f"Missing frame {frame_idx} for pass '{prefix}' in {tmp_dir}")


def get_region_dark_tint(region: str) -> tuple[int, int, int]:
    for k, rgb in REGION_OUTLINE_BASE.items():
        if k.lower() in (region or "").lower():
            return rgb
    return (24, 20, 36)


def pixelize_and_pack(args) -> None:
    import numpy as np
    from PIL import Image

    entry = load_enemy_config(args.enemy_id, args.boss_config)
    is_boss = bool(entry.get("is_boss", False))
    target_key = entry.get("sprite_key_alvo") or args.enemy_id
    cell_w, cell_h = parse_resolution(entry.get("resolucao_alvo", ""), is_boss)
    region = entry.get("regiao_habitat", "")
    biome_dark = np.array(get_region_dark_tint(region), dtype=np.float32)
    alpha_thresh = int(entry.get("alpha_threshold", ALPHA_THRESHOLD))
    max_total_colors = int(entry.get("max_colors", 64 if is_boss else 40))

    cols = int(entry.get("cols", 4))
    rows = int(entry.get("rows", 7))
    total_frames = args.frames
    if total_frames != cols * rows:
        raise ValueError(f"Expected {cols * rows} frames ({rows}x{cols}), got {total_frames}")

    raw_albedo_frames = []
    emissive_frames = []
    normal_frames = []
    body_masks = []

    for idx in range(1, total_frames + 1):
        p_alb = find_frame_file(args.tmp_dir, "albedo", idx)
        p_emi = find_frame_file(args.tmp_dir, "emissive", idx)
        p_nrm = find_frame_file(args.tmp_dir, "normal", idx)

        im_alb = Image.open(p_alb).convert("RGBA").resize((cell_w, cell_h), Image.Resampling.NEAREST)
        im_emi = Image.open(p_emi).convert("RGBA").resize((cell_w, cell_h), Image.Resampling.NEAREST)
        im_nrm = Image.open(p_nrm).convert("RGBA").resize((cell_w, cell_h), Image.Resampling.NEAREST)

        arr_alb = np.array(im_alb, dtype=np.uint8)
        arr_emi = np.array(im_emi, dtype=np.uint8)
        arr_nrm = np.array(im_nrm, dtype=np.uint8)

        # 1. Binary alpha thresholding (< 140 -> 0, >= 140 -> 255)
        alpha = arr_alb[:, :, 3] >= alpha_thresh

        # 2. Remove isolated 1px orphan pixels (4-connectivity == 0)
        padded = np.pad(alpha, 1, mode="constant", constant_values=False)
        neighbors_4 = (
            padded[:-2, 1:-1].astype(np.uint8)
            + padded[2:, 1:-1].astype(np.uint8)
            + padded[1:-1, :-2].astype(np.uint8)
            + padded[1:-1, 2:].astype(np.uint8)
        )
        alpha = alpha & (neighbors_4 > 0)

        body_rgb = arr_alb[:, :, :3].copy()
        body_rgb[~alpha] = 0
        raw_albedo_frames.append(body_rgb)
        body_masks.append(alpha)
        emissive_frames.append(arr_emi)
        normal_frames.append(arr_nrm)

    # 3. Unified sheet-wide controlled palette quantization (zero dithering -> zero boiling pixels)
    outline_reserve = 8 if is_boss else 6
    max_body_colors = min(48 if is_boss else 28, max(8, max_total_colors - outline_reserve))
    all_opaque_pixels = np.concatenate([f[m] for f, m in zip(raw_albedo_frames, body_masks) if np.any(m)], axis=0)
    if len(all_opaque_pixels) > 0:
        sample_w = min(256, len(all_opaque_pixels))
        sample_h = int(np.ceil(len(all_opaque_pixels) / sample_w))
        pad_len = sample_w * sample_h - len(all_opaque_pixels)
        if pad_len > 0:
            padded_px = np.vstack([all_opaque_pixels, np.repeat(all_opaque_pixels[:1], pad_len, axis=0)])
        else:
            padded_px = all_opaque_pixels
        pal_src = Image.fromarray(padded_px.reshape((sample_h, sample_w, 3)), mode="RGB")
        pal_img = pal_src.quantize(colors=max_body_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        quantized_frames = []
        for f, m in zip(raw_albedo_frames, body_masks):
            q_arr = np.array(
                Image.fromarray(f, mode="RGB").quantize(palette=pal_img, dither=Image.Dither.NONE).convert("RGB"),
                dtype=np.uint8,
            )
            q_arr[~m] = 0
            pure_blk = m & (q_arr[:, :, 0] < 6) & (q_arr[:, :, 1] < 6) & (q_arr[:, :, 2] < 6)
            q_arr[pure_blk] = np.clip(biome_dark, 14, 48).astype(np.uint8)
            quantized_frames.append(q_arr)
    else:
        quantized_frames = raw_albedo_frames

    # Build crisp hue-shifted 1px outer outline (globally quantized to <= 8 dark tones)
    outline_masks = []
    raw_outlines = []
    for body_rgb, alpha in zip(quantized_frames, body_masks):
        pad_a = np.pad(alpha, 1, mode="constant", constant_values=False)
        dilated = pad_a[:-2, 1:-1] | pad_a[2:, 1:-1] | pad_a[1:-1, :-2] | pad_a[1:-1, 2:]
        om = dilated & (~alpha)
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
            neigh_rgb = sum_rgb / cnt
            out_raw = np.clip(neigh_rgb * 0.25 + biome_dark * 0.75, 16, 68).astype(np.uint8)
            raw_outlines.append(out_raw)
        else:
            raw_outlines.append(np.zeros((cell_h, cell_w, 3), dtype=np.uint8))

    out_pal_img = None
    out_samples = [o[m] for o, m in zip(raw_outlines, outline_masks) if np.any(m)]
    if out_samples:
        all_out = np.concatenate(out_samples, axis=0)
        sw = min(128, len(all_out))
        sh = int(np.ceil(len(all_out) / sw))
        pl = sw * sh - len(all_out)
        opad = np.vstack([all_out, np.repeat(all_out[:1], pl, axis=0)]) if pl > 0 else all_out
        out_pal_img = Image.fromarray(opad.reshape((sh, sw, 3)), mode="RGB").quantize(
            colors=outline_reserve, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
        )

    albedo_out_frames = []
    emissive_out_frames = []
    normal_out_frames = []

    neutral_norm = np.array([128, 128, 255], dtype=np.uint8)

    for body_rgb, alpha, outline_mask, out_raw, arr_emi, arr_nrm in zip(
        quantized_frames, body_masks, outline_masks, raw_outlines, emissive_frames, normal_frames
    ):
        if np.any(outline_mask) and out_pal_img is not None:
            q_out = np.array(
                Image.fromarray(out_raw, mode="RGB").quantize(palette=out_pal_img, dither=Image.Dither.NONE).convert("RGB"),
                dtype=np.uint8,
            )
            body_rgb = body_rgb.copy()
            body_rgb[outline_mask] = np.clip(q_out[outline_mask], 16, 72)

        final_alpha = alpha | outline_mask

        # Pass 1: Albedo
        out_alb = np.zeros((cell_h, cell_w, 4), dtype=np.uint8)
        out_alb[:, :, :3] = np.where(final_alpha[:, :, None], body_rgb, 0)
        out_alb[:, :, 3] = np.where(final_alpha, 255, 0)

        # Pass 2: Emissive (black non-emissive regions valid per v5.1 §5)
        out_emi = np.zeros((cell_h, cell_w, 4), dtype=np.uint8)
        emi_rgb = arr_emi[:, :, :3]
        emi_active = alpha & (np.max(emi_rgb, axis=2) >= 24)
        out_emi[:, :, :3] = np.where(emi_active[:, :, None], emi_rgb, 0)
        out_emi[:, :, 3] = np.where(emi_active, 255, 0)

        # Pass 3: Linear Camera-Space Normal Map (normalized unit vectors + neutral background (128,128,255))
        nrm_srgb = arr_nrm[:, :, :3].astype(np.float32) / 255.0
        nrm_lin = np.where(nrm_srgb <= 0.04045, nrm_srgb / 12.92, np.power((nrm_srgb + 0.055) / 1.055, 2.4))
        vec = nrm_lin * 2.0 - 1.0
        # Ensure front-facing normal stability on interior body pixels and exact unit length
        vec[:, :, 2] = np.maximum(vec[:, :, 2], 0.05)
        vlen = np.linalg.norm(vec, axis=2, keepdims=True)
        valid_len = vlen[:, :, 0] > 1e-4
        vec_unit = np.where(valid_len[:, :, None], vec / np.maximum(vlen, 1e-4), np.array([0.0, 0.0, 1.0], dtype=np.float32))
        nrm_encoded = np.clip(np.round((vec_unit * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)

        out_nrm = np.empty((cell_h, cell_w, 4), dtype=np.uint8)
        out_nrm[:, :, :3] = np.where(alpha[:, :, None], nrm_encoded, neutral_norm[None, None, :])
        out_nrm[:, :, 3] = np.where(final_alpha, 255, 0)

        albedo_out_frames.append(out_alb)
        emissive_out_frames.append(out_emi)
        normal_out_frames.append(out_nrm)

    sheet_w, sheet_h = cell_w * cols, cell_h * rows
    sheet_alb = np.zeros((sheet_h, sheet_w, 4), dtype=np.uint8)
    sheet_emi = np.zeros((sheet_h, sheet_w, 4), dtype=np.uint8)
    sheet_nrm = np.zeros((sheet_h, sheet_w, 4), dtype=np.uint8)
    sheet_nrm[:, :, :3] = neutral_norm[None, None, :]

    for idx in range(total_frames):
        r = idx // cols
        c = idx % cols
        y0, y1 = r * cell_h, (r + 1) * cell_h
        x0, x1 = c * cell_w, (c + 1) * cell_w
        sheet_alb[y0:y1, x0:x1] = albedo_out_frames[idx]
        sheet_emi[y0:y1, x0:x1] = emissive_out_frames[idx]
        sheet_nrm[y0:y1, x0:x1] = normal_out_frames[idx]

    sprites_dir = os.path.join(ROOT, "assets", "sprites")
    os.makedirs(sprites_dir, exist_ok=True)
    out_alb_path = os.path.join(sprites_dir, f"{target_key}_sheet_v2.png")
    out_emi_path = os.path.join(sprites_dir, f"{target_key}_emissive_v2.png")
    out_nrm_path = os.path.join(sprites_dir, f"{target_key}_normal_v2.png")

    Image.fromarray(sheet_alb, mode="RGBA").save(out_alb_path, optimize=True)
    Image.fromarray(sheet_emi, mode="RGBA").save(out_emi_path, optimize=True)
    Image.fromarray(sheet_nrm, mode="RGBA").save(out_nrm_path, optimize=True)

    # Separate QA metrics per pass (v5.1 §5) + backwards-compatible top-level summary
    opaque_mask = sheet_alb[:, :, 3] > 0
    translucent = int(np.sum((sheet_alb[:, :, 3] > 0) & (sheet_alb[:, :, 3] < 255)))
    unique_cols = len(np.unique(sheet_alb[opaque_mask][:, :3].reshape(-1, 3), axis=0)) if np.any(opaque_mask) else 0
    pure_black = int(
        np.sum(opaque_mask & (sheet_alb[:, :, 0] == 0) & (sheet_alb[:, :, 1] == 0) & (sheet_alb[:, :, 2] == 0))
    )
    emi_active_mask = sheet_emi[:, :, 3] > 0
    emi_cov = float(np.sum(emi_active_mask)) / float(max(1, np.sum(opaque_mask))) * 100.0
    emi_aligned = bool(np.all(opaque_mask[emi_active_mask])) if np.any(emi_active_mask) else True

    nrm_mean = sheet_nrm[opaque_mask][:, :3].mean(axis=0).round(1).tolist() if np.any(opaque_mask) else [128, 128, 255]
    nrm_vec = (sheet_nrm[opaque_mask][:, :3].astype(np.float32) / 255.0) * 2.0 - 1.0
    nrm_lens = np.linalg.norm(nrm_vec, axis=1)
    unit_valid_pct = float(np.mean(np.abs(nrm_lens - 1.0) <= 0.08) * 100.0) if len(nrm_lens) > 0 else 100.0
    bg_mask = ~opaque_mask
    bg_neutral_ok = bool(np.all(sheet_nrm[bg_mask][:, :3] == neutral_norm)) if np.any(bg_mask) else True
    nrm_alpha_aligned = bool(np.array_equal(sheet_nrm[:, :, 3] > 0, opaque_mask))

    report = {
        "enemy_id": args.enemy_id,
        "sprite_key_alvo": target_key,
        "sheet_size": f"{sheet_w}x{sheet_h}",
        "cell_size": f"{cell_w}x{cell_h}",
        "unique_colors": unique_cols,
        "translucent_pixels": translucent,
        "pure_black_pixels": pure_black,
        "emissive_coverage_pct": round(emi_cov, 2),
        "normal_rgb_mean": nrm_mean,
        "albedo": {
            "dimensions": f"{sheet_w}x{sheet_h}",
            "unique_colors": unique_cols,
            "max_allowed_colors": max_total_colors,
            "translucent_pixels": translucent,
            "pure_black_pixels": pure_black,
        },
        "emissive": {
            "dimensions": f"{sheet_w}x{sheet_h}",
            "coverage_pct": round(emi_cov, 2),
            "silhouette_aligned": emi_aligned,
        },
        "normal": {
            "dimensions": f"{sheet_w}x{sheet_h}",
            "unit_vector_valid_pct": round(unit_valid_pct, 2),
            "bg_neutral_ok": bg_neutral_ok,
            "alpha_aligned": nrm_alpha_aligned,
            "nx_range": [round(float(nrm_vec[:, 0].min()), 3), round(float(nrm_vec[:, 0].max()), 3)],
            "ny_range": [round(float(nrm_vec[:, 1].min()), 3), round(float(nrm_vec[:, 1].max()), 3)],
            "nz_min_opaque": round(float(nrm_vec[:, 2].min()), 3),
        },
        "outputs": [out_alb_path, out_emi_path, out_nrm_path],
    }
    print(json.dumps(report, ensure_ascii=False))

    if not args.keep_tmp and os.path.isdir(args.tmp_dir):
        shutil.rmtree(args.tmp_dir, ignore_errors=True)


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = argv[1:]
    p = argparse.ArgumentParser(description="Dark World HD-2D Blender->PixelArt pipeline")
    p.add_argument("--enemy-id", required=True)
    p.add_argument("--boss-config", default="")
    p.add_argument("--frames", type=int, default=28)
    p.add_argument("--tmp-dir", default="")
    p.add_argument("--postprocess-only", action="store_true")
    p.add_argument("--keep-tmp", action="store_true")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
    if args.postprocess_only:
        pixelize_and_pack(args)
    else:
        run_blender_stage(args)
