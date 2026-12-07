"""Build HD-2D Production Assets for Playable Hero: Wallace, o Bárbaro (Berserker).

Uses Wallace's raw artwork in `references/party/` (from shared Gemini links) to produce:
  1. `assets/ui/portraits/portrait_wallace.png`        (96x96 dialogue/HUD/cut-in portrait)
  2. `assets/ui/portraits/hud_wallace.png`             (64x64 transparent chibi HUD sprite)
  3. `assets/icons/icon_machado_berserker.png`         (32x32 double battleaxe weapon icon)
  4. `assets/sprites/wallace_sheet.png`                (256x448, 4x7 frames @ 64x64)
     `assets/sprites/wallace_emissive_v2.png`          (256x448 emissive mask)
     `assets/sprites/wallace_normal_v2.png`            (256x448 Euclidean + Scharr unit normal map)
  5. `assets/sprites/wallace_berserker_sheet.png`      (256x448, 4x7 fiery Berserker form)
     `assets/sprites/wallace_berserker_emissive_v2.png`(256x448 emissive glow mask)
     `assets/sprites/wallace_berserker_normal_v2.png`  (256x448 unit normal map)
  6. `tools/qa_screenshots/wallace_assets_audit.png`   (Visual verification contact plate)
  7. Updates `assets/asset_manifest.json` and `ASSETS_CREDITS.md`.

Run:
  python tools/build_wallace_assets.py
"""

from __future__ import annotations

import collections
import json
import math
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
REF_DIR = ROOT / "references" / "party"
RAW_SHEET = REF_DIR / "wallace_ref_sheet_raw.png"
RAW_PORTRAIT = REF_DIR / "wallace_portrait_hud_raw.png"

PORTRAITS_DIR = ROOT / "assets" / "ui" / "portraits"
ICONS_DIR = ROOT / "assets" / "icons"
SPRITES_DIR = ROOT / "assets" / "sprites"
QA_DIR = ROOT / "tools" / "qa_screenshots"
MANIFEST_PATH = ROOT / "assets" / "asset_manifest.json"
CREDITS_PATH = ROOT / "ASSETS_CREDITS.md"

FRAME_W = 64
FRAME_H = 64
COLS = 4
ROWS = 7


def _extract_fg_floodfill(
    im_rgb: Image.Image,
    bg_threshold: float = 34.0,
    min_comp_ratio: float = 0.012,
    extra_bg_fn=None,
) -> Image.Image:
    """Cleanly remove dark slate backdrop around crisp pixel/illustrated art via perimeter BFS."""
    arr = np.array(im_rgb.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape
    border = np.vstack([
        arr[0:4, :, :].reshape(-1, 3),
        arr[h - 4 : h, :, :].reshape(-1, 3),
        arr[:, 0:4, :].reshape(-1, 3),
        arr[:, w - 4 : w, :].reshape(-1, 3),
    ])
    bg_med = np.median(border, axis=0)
    dist = np.linalg.norm(arr - bg_med[None, None, :], axis=2)

    # Low-chroma dark/slate backdrop detection protects dark ink outlines attached to bright/warm pixels
    max_c = np.max(arr, axis=2)
    min_c = np.min(arr, axis=2)
    sat = max_c - min_c
    cand = (dist < bg_threshold) & (sat < 36.0)
    if extra_bg_fn is not None:
        cand = cand | extra_bg_fn(arr, bg_med, dist)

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

    fg = ~visited
    # Keep only significant foreground components (removes stray JPEG specks)
    comp = np.zeros((h, w), dtype=np.int32)
    keep = np.zeros((h, w), dtype=bool)
    cid = 0
    total_fg = max(1, int(np.sum(fg)))
    min_px = max(18, int(total_fg * min_comp_ratio))
    for y in range(h):
        for x in range(w):
            if fg[y, x] and comp[y, x] == 0:
                cid += 1
                pts = []
                q = collections.deque([(y, x)])
                comp[y, x] = cid
                while q:
                    py, px = q.popleft()
                    pts.append((py, px))
                    for ny, nx in ((py - 1, px), (py + 1, px), (py, px - 1), (py, px + 1)):
                        if 0 <= ny < h and 0 <= nx < w and fg[ny, nx] and comp[ny, nx] == 0:
                            comp[ny, nx] = cid
                            q.append((ny, nx))
                if len(pts) >= min_px:
                    for py, px in pts:
                        keep[py, px] = True

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, :3] = arr.astype(np.uint8)
    out[keep, 3] = 255
    return Image.fromarray(out, "RGBA")


def _fit_sprite_cell(
    src_rgba: Image.Image,
    target_h: int = 53,
    anchor_bottom: int = 62,
    center_x: int = 32,
    dx: int = 0,
    dy: int = 0,
    cell_w: int = 64,
    cell_h: int = 64,
    preserve_scale_ref_h: int | None = None,
) -> Image.Image:
    """Crop opaque bbox, resize with NEAREST preserving aspect ratio, lock feet to Bottom-Center."""
    arr = np.array(src_rgba)
    mask = arr[:, :, 3] > 127
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return Image.new("RGBA", (cell_w, cell_h), (0, 0, 0, 0))
    crop = src_rgba.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))

    ref_h = float(preserve_scale_ref_h if preserve_scale_ref_h else crop.height)
    scale = float(target_h) / max(1.0, ref_h)
    nw = max(1, min(cell_w - 4, int(round(crop.width * scale))))
    nh = max(1, min(cell_h - 4, int(round(crop.height * scale))))
    if nw == cell_w - 4 and crop.width * scale > cell_w - 4:
        nh = max(1, int(round(crop.height * (float(nw) / max(1.0, float(crop.width))))))

    resized = crop.resize((nw, nh), Image.Resampling.NEAREST)
    # Enforce strict binary alpha (0 or 255)
    rarr = np.array(resized)
    rarr[:, :, 3] = np.where(rarr[:, :, 3] >= 128, 255, 0).astype(np.uint8)
    resized = Image.fromarray(rarr, "RGBA")

    cell = Image.new("RGBA", (cell_w, cell_h), (0, 0, 0, 0))
    px = max(1, min(cell_w - nw - 1, center_x - nw // 2 + dx))
    py = max(1, min(cell_h - nh - 1, anchor_bottom - nh + dy))
    cell.paste(resized, (px, py), resized)
    return cell


def _add_sel_out_and_quantize(cell: Image.Image, ink_rgb: Tuple[int, int, int] = (20, 14, 24), colors: int = 36) -> Image.Image:
    """Crisp Octopath HD-2D quantization + 1px dark sel-out perimeter border."""
    arr = np.array(cell)
    alpha = arr[:, :, 3] > 127
    if not np.any(alpha):
        return cell
    rgb_im = Image.fromarray(arr[:, :, :3], "RGB").quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    qarr = np.array(rgb_im)

    pad = np.pad(alpha, 1, mode="constant", constant_values=False)
    outline = (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]) & (~alpha)
    out = np.zeros_like(arr)
    out[alpha, :3] = qarr[alpha]
    out[alpha, 3] = 255
    # Subtle exterior 1px ink outline only if cell doesn't already clip edges
    out[outline, 0] = ink_rgb[0]
    out[outline, 1] = ink_rgb[1]
    out[outline, 2] = ink_rgb[2]
    out[outline, 3] = 255
    return Image.fromarray(out, "RGBA")


def _compute_normal_cell(cell: Image.Image) -> Image.Image:
    """Euclidean distance dome + Scharr 3x3 luminance relief -> lossless linear tangent-space normal map."""
    arr = np.array(cell, dtype=np.float32)
    h, w, _ = arr.shape
    mask = arr[:, :, 3] > 127.0
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, 0] = 128
    out[:, :, 1] = 128
    out[:, :, 2] = 255
    out[:, :, 3] = 255
    if not np.any(mask):
        return Image.fromarray(out, "RGBA")

    # Multi-pass BFS distance transform inside silhouette
    dist = np.full((h, w), 0.0, dtype=np.float32)
    dist[mask] = 999.0
    q = collections.deque()
    for y in range(h):
        for x in range(w):
            if not mask[y, x]:
                for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and dist[ny, nx] > 1.0:
                        dist[ny, nx] = 1.0
                        q.append((ny, nx))
    while q:
        cy, cx = q.popleft()
        nd = dist[cy, cx] + 1.0
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and dist[ny, nx] > nd:
                dist[ny, nx] = nd
                q.append((ny, nx))

    max_d = max(1.0, float(np.max(dist[mask])))
    dome = np.clip(dist / max_d, 0.0, 1.0)
    lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]) / 255.0
    height = 0.72 * np.sqrt(dome + 1e-5) + 0.28 * lum

    padded = np.pad(height, 1, mode="edge")
    # Scharr 3x3
    gx = (
        3.0 * padded[:-2, 2:] + 10.0 * padded[1:-1, 2:] + 3.0 * padded[2:, 2:]
        - 3.0 * padded[:-2, :-2] - 10.0 * padded[1:-1, :-2] - 3.0 * padded[2:, :-2]
    ) / 32.0
    gy = (
        3.0 * padded[2:, :-2] + 10.0 * padded[2:, 1:-1] + 3.0 * padded[2:, 2:]
        - 3.0 * padded[:-2, :-2] - 10.0 * padded[:-2, 1:-1] - 3.0 * padded[:-2, 2:]
    ) / 32.0

    nx = -gx * 2.2
    ny = gy * 2.2
    nz = np.full_like(nx, 0.75)
    norm_len = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx /= norm_len
    ny /= norm_len
    nz /= norm_len

    out[mask, 0] = np.clip((nx[mask] * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    out[mask, 1] = np.clip((ny[mask] * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    out[mask, 2] = np.clip((nz[mask] * 0.5 + 0.5) * 255.0, 128, 255).astype(np.uint8)
    out[mask, 3] = 255
    return Image.fromarray(out, "RGBA")


def _extract_emissive_cell(cell: Image.Image, berserker_mode: bool, row: int, col: int) -> Image.Image:
    """Isolate glowing crimson/amber war-paint, eyes, and fiery aura for sprite_flash shader."""
    arr = np.array(cell)
    h, w, _ = arr.shape
    em = np.zeros((h, w, 4), dtype=np.uint8)
    alpha = arr[:, :, 3] > 127
    if not np.any(alpha) or row == 6:
        # Death row fades embers out except faint residual spark on first frame
        if row == 6 and col == 0 and berserker_mode:
            r = arr[:, :, 0].astype(np.int32)
            g = arr[:, :, 1].astype(np.int32)
            b = arr[:, :, 2].astype(np.int32)
            hot = alpha & (r > 195) & (r - b > 90)
            em[hot, :3] = arr[hot, :3]
            em[hot, 3] = 160
        return Image.fromarray(em, "RGBA")

    r = arr[:, :, 0].astype(np.int32)
    g = arr[:, :, 1].astype(np.int32)
    b = arr[:, :, 2].astype(np.int32)
    if berserker_mode:
        # Fiery flame aura, bright gold/orange ember core, glowing crimson eyes & heated armor seams
        flame = alpha & (((r > 175) & (r - b > 60)) | ((r > 205) & (g > 120) & (b < 140)))
        if row in (2, 4):
            flame = flame | (alpha & (r > 145) & (r - g > 50))
        em[flame, 0] = np.minimum(255, r[flame] + 20).astype(np.uint8)
        em[flame, 1] = arr[flame, 1]
        em[flame, 2] = arr[flame, 2]
        em[flame, 3] = 255
    else:
        # Base form: subtle crimson/amber glint on war paint / eyes and windup/cast row sparks
        paint = alpha & (r > 165) & (r - b > 85) & (g < 145)
        if row in (2, 4):
            em[paint, 0] = 255
            em[paint, 1] = 86
            em[paint, 2] = 48
            em[paint, 3] = 230
        elif row == 3:
            # Weapon slash trail gleam
            gleam = alpha & (r > 235) & (g > 235) & (b > 225)
            em[gleam] = [255, 224, 170, 180]
        else:
            em[paint] = [215, 58, 36, 150]
    return Image.fromarray(em, "RGBA")


def _build_portrait_and_icons(raw_sheet: Image.Image, raw_port_hud: Image.Image) -> None:
    PORTRAITS_DIR.mkdir(parents=True, exist_ok=True)
    ICONS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Dialogue / HUD / Cut-in Portrait (96x96 matching portrait_vael.png framing & border)
    # Clean bust crop from left half of wallace_portrait_hud_raw.png: x=24..571, y=124..743
    bust_raw = raw_port_hud.crop((16, 110, 580, 620))
    bust_fg = _extract_fg_floodfill(bust_raw, bg_threshold=26.0, min_comp_ratio=0.04)
    barr = np.array(bust_fg)
    ys, xs = np.where(barr[:, :, 3] > 127)
    # Focus tightly on head + warpaint + fur collar & pauldrons (top ~84% of bust)
    top_y = int(ys.min())
    bot_y = min(int(ys.max()), top_y + int((int(ys.max()) - top_y) * 0.86))
    face_crop = bust_fg.crop((max(0, int(xs.min()) - 6), max(0, top_y - 8), min(bust_fg.width, int(xs.max()) + 6), bot_y))

    bg_card = Image.new("RGBA", (96, 96), (22, 31, 57, 255))
    inner_w, inner_h = 88, 88
    scale = min(float(inner_w) / float(face_crop.width), float(inner_h) / float(face_crop.height))
    nw = max(1, int(round(face_crop.width * scale)))
    nh = max(1, int(round(face_crop.height * scale)))
    face_res = face_crop.resize((nw, nh), Image.Resampling.LANCZOS)
    # Slight crisp pixel contrast boost
    face_res = ImageEnhance.Contrast(face_res).enhance(1.06)
    bg_card.paste(face_res, ((96 - nw) // 2, 92 - nh), face_res)

    # Match portrait_vael.png exact double frame: 2px #e0bc5c outer, 1px #100e16 inner line
    draw = ImageDraw.Draw(bg_card)
    draw.rectangle([2, 2, 93, 93], outline=(16, 14, 22, 255))
    draw.rectangle([0, 0, 95, 95], outline=(224, 188, 92, 255), width=2)
    bg_card.save(PORTRAITS_DIR / "portrait_wallace.png", "PNG")

    # 2. HUD Chibi Full-Body Icon (64x64 transparent binary alpha)
    chibi_raw = raw_port_hud.crop((710, 72, 1295, 756))
    chibi_fg = _extract_fg_floodfill(chibi_raw, bg_threshold=26.0, min_comp_ratio=0.04)
    hud_wallace = _fit_sprite_cell(chibi_fg, target_h=56, anchor_bottom=62, center_x=32)
    hud_wallace.save(PORTRAITS_DIR / "hud_wallace.png", "PNG")

    # 3. Double-Headed Barbarian Axe Icon (32x32 strictly inside STATUS box: x=472..546, y=234..302 — zero border line!)
    axe_raw = raw_sheet.crop((472, 234, 546, 302))
    axe_fg = _extract_fg_floodfill(axe_raw, bg_threshold=38.0, min_comp_ratio=0.05)
    axe_32 = _fit_sprite_cell(axe_fg, target_h=27, anchor_bottom=29, center_x=16, cell_w=32, cell_h=32)
    axe_32.save(ICONS_DIR / "icon_machado_berserker.png", "PNG")
    print("[OK] Saved portrait_wallace.png (96x96), hud_wallace.png (64x64), icon_machado_berserker.png (32x32)")


def _make_berserker_tint_frame(base_cell: Image.Image, col: int, row: int, fiery_seed: int = 0) -> Image.Image:
    """Apply fiery crimson-gold Berserker overheat & flickering flame aura around silhouette."""
    arr = np.array(base_cell, dtype=np.float32)
    h, w, _ = arr.shape
    mask = arr[:, :, 3] > 127.0
    out = np.zeros((h, w, 4), dtype=np.uint8)
    if not np.any(mask):
        return Image.fromarray(out, "RGBA")

    # Superheated crimson-amber tint inside body
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255.0
    nr = np.clip(r * 0.45 + 165.0 * np.power(lum + 0.08, 0.72), 24, 255)
    ng = np.clip(g * 0.35 + 48.0 * np.power(lum, 1.35), 10, 240)
    nb = np.clip(b * 0.25 + 14.0 * lum, 8, 120)

    out[mask, 0] = nr[mask].astype(np.uint8)
    out[mask, 1] = ng[mask].astype(np.uint8)
    out[mask, 2] = nb[mask].astype(np.uint8)
    out[mask, 3] = 255

    # Flickering flame aura around silhouette perimeter (suppressed slightly on death)
    if row != 6 or col == 0:
        pad = np.pad(mask, 1, mode="constant", constant_values=False)
        ring1 = (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]) & (~mask)
        pad2 = np.pad(ring1 | mask, 1, mode="constant", constant_values=False)
        ring2 = (pad2[:-2, 1:-1] | pad2[2:, 1:-1] | pad2[1:-1, :-2] | pad2[1:-1, 2:]) & (~mask) & (~ring1)
        rng = np.random.default_rng(700 + row * 17 + col * 5 + fiery_seed)
        ys1, xs1 = np.where(ring1)
        for y, x in zip(ys1, xs1):
            if rng.random() < (0.85 if y < 52 else 0.45):
                out[y, x] = [255, 118, 36, 255] if (y + col) % 2 == 0 else [255, 198, 72, 255]
        ys2, xs2 = np.where(ring2)
        for y, x in zip(ys2, xs2):
            if y < 48 and rng.random() < (0.48 if row in (2, 4) else 0.28):
                out[y, x] = [215, 42, 24, 255]

    return Image.fromarray(out, "RGBA")


def _extract_wallace_sheets(raw_sheet: Image.Image, raw_port_hud: Image.Image) -> None:
    SPRITES_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    # Extract authentic poses from raw references:
    # 1. Crisp idle facing right from wallace_portrait_hud_raw.png right half
    idle_fg = _extract_fg_floodfill(raw_port_hud.crop((710, 72, 1295, 756)), bg_threshold=26.0, min_comp_ratio=0.04)

    # 2. Walking/ready stance facing right from top_direita panel (y <= 265 strictly above "DIREITA" text!)
    walk_fg = _extract_fg_floodfill(raw_sheet.crop((786, 86, 964, 265)), bg_threshold=38.0, min_comp_ratio=0.04)

    # 3. Heavy axe slash (ATAQUE PESADO) from bottom panel (x=790..986, y=425..662 — zero border or text!)
    def _pesado_bg(arr, bg_med, dist):
        max_c = np.max(arr, axis=2)
        min_c = np.min(arr, axis=2)
        return (dist < 42.0) & ((max_c - min_c) < 28.0)

    slash_fg = _extract_fg_floodfill(raw_sheet.crop((790, 425, 986, 662)), bg_threshold=42.0, min_comp_ratio=0.025, extra_bg_fn=_pesado_bg)

    # 4. War Cry / Roar (BRADO DE GUERRA: x=990..1150, y=425..660)
    roar_fg = _extract_fg_floodfill(raw_sheet.crop((990, 425, 1150, 660)), bg_threshold=42.0, min_comp_ratio=0.02, extra_bg_fn=_pesado_bg)

    # 5. Authentic TRANSFORMAÇÃO BERSERKER panel (strictly x=1152..1342, y=468..665 to avoid header & footer labels!)
    def _berserk_bg(arr, bg_med, dist):
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        is_flame = (r > 125) & (r - b > 26)
        max_c = np.max(arr, axis=2)
        min_c = np.min(arr, axis=2)
        is_slate = ((max_c - min_c) < 24.0) & (r < 95) & (g < 105) & (b < 115)
        return ((dist < 46.0) | is_slate) & (~is_flame)

    berserk_fg = _extract_fg_floodfill(raw_sheet.crop((1152, 468, 1342, 665)), bg_threshold=44.0, min_comp_ratio=0.03, extra_bg_fn=_berserk_bg)

    def build_pose_cell(pose_fg: Image.Image, target_h: int = 53, dx: int = 0, dy: int = 0, squash_y: float = 1.0, ref_h: int | None = None, tint_hurt: bool = False) -> Image.Image:
        th = max(24, int(round(target_h * squash_y)))
        cell = _fit_sprite_cell(pose_fg, target_h=th, anchor_bottom=62, center_x=32, dx=dx, dy=dy, preserve_scale_ref_h=ref_h)
        if tint_hurt:
            arr = np.array(cell, dtype=np.float32)
            m = arr[:, :, 3] > 127
            arr[m, 0] = np.clip(arr[m, 0] * 1.18 + 26, 0, 255)
            arr[m, 1] = np.clip(arr[m, 1] * 0.85, 0, 255)
            arr[m, 2] = np.clip(arr[m, 2] * 0.85, 0, 255)
            cell = Image.fromarray(arr.astype(np.uint8), "RGBA")
        return _add_sel_out_and_quantize(cell, ink_rgb=(18, 14, 22), colors=36)

    # Assemble 4x7 Base Sheet
    base_sheet = Image.new("RGBA", (FRAME_W * COLS, FRAME_H * ROWS), (0, 0, 0, 0))
    base_em = Image.new("RGBA", (FRAME_W * COLS, FRAME_H * ROWS), (0, 0, 0, 0))
    base_norm = Image.new("RGBA", (FRAME_W * COLS, FRAME_H * ROWS), (128, 128, 255, 255))

    # Reference pixel height of idle/walk bodies for consistent scaling
    idle_arr = np.array(idle_fg)
    idle_h = int(np.where(idle_arr[:, :, 3] > 127)[0].max() - np.where(idle_arr[:, :, 3] > 127)[0].min() + 1)

    for row in range(ROWS):
        for col in range(COLS):
            if row == 0:  # Idle: subtle breath
                dy = 0 if col in (0, 3) else -1
                cell = build_pose_cell(idle_fg, target_h=53, dx=0, dy=dy, squash_y=(0.985 if col == 2 else 1.0))
            elif row == 1:  # Walk/Move (cohesive high-res idle_fg + dynamic slash_fg stride & dust step)
                dx_list = [-1, 1, 2, 0]
                dy_list = [0, -2, 0, -1]
                cell = build_pose_cell(idle_fg, target_h=53, dx=dx_list[col], dy=dy_list[col], squash_y=(0.97 if col in (1, 3) else 1.0))
                if col in (1, 2):
                    d = ImageDraw.Draw(cell)
                    d.point([(22, 61), (24, 60), (26, 61)], fill=(148, 134, 118, 255))
            elif row == 2:  # Windup / Charge
                cell = build_pose_cell(roar_fg, target_h=54, dx=col - 1 if col < 2 else 1, dy=(-1 if col >= 2 else 0))
                if col >= 2:
                    d = ImageDraw.Draw(cell)
                    for sx, sy in [(14, 22), (48, 18), (18, 38), (50, 34)] if col == 2 else [(12, 16), (52, 24), (20, 12), (46, 40)]:
                        d.point([(sx, sy), (sx + 1, sy)], fill=(255, 96, 48, 255))
            elif row == 3:  # Attack Phys (idle windup -> sweeping arc -> slam -> recover)
                if col == 0:
                    cell = build_pose_cell(idle_fg, target_h=53, dx=-2, dy=0)
                elif col in (1, 2):
                    cell = build_pose_cell(slash_fg, target_h=55, dx=2 if col == 1 else 3, dy=-1 if col == 1 else 0)
                else:
                    cell = build_pose_cell(slash_fg, target_h=53, dx=1, dy=0)
            elif row == 4:  # Attack Magic / War Cry Skill
                cell = build_pose_cell(roar_fg, target_h=55, dx=0, dy=-2 if col in (1, 2) else 0)
                if col in (1, 2):
                    d = ImageDraw.Draw(cell)
                    rcol = (255, 195, 92, 255) if col == 1 else (255, 92, 48, 255)
                    d.line([(10, 18), (18, 22)], fill=rcol)
                    d.line([(48, 20), (56, 16)], fill=rcol)
                    d.line([(12, 54), (22, 56)], fill=rcol)
                    d.line([(44, 56), (54, 54)], fill=rcol)
            elif row == 5:  # Hit recoil
                dx_h = [-2, -3, -2, -1][col]
                cell = build_pose_cell(idle_fg, target_h=52, dx=dx_h, dy=0, squash_y=0.95, tint_hurt=(col in (0, 1)))
            else:  # Row 6 Death: kneel & fade into smoke
                if col <= 1:
                    cell = build_pose_cell(idle_fg, target_h=50, dx=-1, dy=3 * col, squash_y=(0.82 if col == 0 else 0.68), tint_hurt=(col == 0))
                else:
                    cell = build_pose_cell(idle_fg, target_h=44, dx=-1, dy=8, squash_y=0.52)
                    arr_d = np.array(cell)
                    if col == 3:
                        # Dissolve into faint dust pile silhouette
                        arr_d[:46, :, 3] = 0
                        m2 = arr_d[:, :, 3] > 127
                        arr_d[m2, :3] = (46, 40, 48)
                    cell = Image.fromarray(arr_d, "RGBA")

            bx, by = col * FRAME_W, row * FRAME_H
            base_sheet.paste(cell, (bx, by))
            base_em.paste(_extract_emissive_cell(cell, False, row, col), (bx, by))
            base_norm.paste(_compute_normal_cell(cell), (bx, by))

    base_sheet.save(SPRITES_DIR / "wallace_sheet.png", "PNG")
    base_em.save(SPRITES_DIR / "wallace_emissive_v2.png", "PNG")
    base_norm.save(SPRITES_DIR / "wallace_normal_v2.png", "PNG")

    # Assemble 4x7 Berserker Transformed Sheet (uses authentic fiery sprite for Idle/Windup/Magic + fiery overheated slash/move/hit!)
    berk_sheet = Image.new("RGBA", (FRAME_W * COLS, FRAME_H * ROWS), (0, 0, 0, 0))
    berk_em = Image.new("RGBA", (FRAME_W * COLS, FRAME_H * ROWS), (0, 0, 0, 0))
    berk_norm = Image.new("RGBA", (FRAME_W * COLS, FRAME_H * ROWS), (128, 128, 255, 255))

    for row in range(ROWS):
        for col in range(COLS):
            if row in (0, 2, 4):
                # Authentic flaming Berserker pose from panel with subtle roar pulse
                dy_b = -1 if (row in (2, 4) and col in (1, 2)) else (0 if col % 2 == 0 else -1)
                raw_b = build_pose_cell(berserk_fg, target_h=56 if row in (2, 4) else 54, dx=0, dy=dy_b)
                cell = _make_berserker_tint_frame(raw_b, col, row, fiery_seed=row * 10 + col)
                # Blend half back with authentic glowing Berserker colors so flame detail pops crisply
                if row == 0 or row == 2 or row == 4:
                    auth_cell = _add_sel_out_and_quantize(_fit_sprite_cell(berserk_fg, target_h=55, anchor_bottom=62, center_x=32, dy=dy_b), colors=36)
                    a1 = np.array(auth_cell)
                    a2 = np.array(cell)
                    m_a1 = a1[:, :, 3] > 127
                    m_a2 = a2[:, :, 3] > 127
                    # Keep authentic blazing Berserker pixels + animated flame fringe from a2
                    merged = a2.copy()
                    merged[m_a1] = a1[m_a1]
                    cell = Image.fromarray(merged, "RGBA")
            else:
                # Re-use dynamic motion frame from base sheet, transformed into fiery Berserker palette + flame aura
                bx0, by0 = col * FRAME_W, row * FRAME_H
                base_frame = base_sheet.crop((bx0, by0, bx0 + FRAME_W, by0 + FRAME_H))
                cell = _make_berserker_tint_frame(base_frame, col, row, fiery_seed=row * 13 + col)

            bx, by = col * FRAME_W, row * FRAME_H
            berk_sheet.paste(cell, (bx, by))
            berk_em.paste(_extract_emissive_cell(cell, True, row, col), (bx, by))
            berk_norm.paste(_compute_normal_cell(cell), (bx, by))

    berk_sheet.save(SPRITES_DIR / "wallace_berserker_sheet.png", "PNG")
    berk_em.save(SPRITES_DIR / "wallace_berserker_emissive_v2.png", "PNG")
    berk_norm.save(SPRITES_DIR / "wallace_berserker_normal_v2.png", "PNG")
    print("[OK] Saved wallace_sheet/emissive/normal + wallace_berserker_sheet/emissive/normal (256x448)")

    # Build visual audit contact plate
    plate = Image.new("RGB", (980, 620), (20, 24, 34))
    dp = ImageDraw.Draw(plate)
    dp.text((16, 10), "WALLACE HD-2D ASSETS AUDIT (PORTRAIT / HUD / ICON / BASE 4x7 / BERSERKER 4x7 / EMISSIVE / NORMAL)", fill=(245, 224, 150))

    p_im = Image.open(PORTRAITS_DIR / "portrait_wallace.png").convert("RGBA")
    plate.paste(p_im.resize((128, 128), Image.Resampling.NEAREST), (18, 42))
    dp.text((18, 174), "portrait_wallace (96x96)", fill=(190, 225, 255))

    h_im = Image.open(PORTRAITS_DIR / "hud_wallace.png").convert("RGBA")
    plate.paste(h_im.resize((128, 128), Image.Resampling.NEAREST), (168, 42), h_im.resize((128, 128), Image.Resampling.NEAREST))
    dp.text((168, 174), "hud_wallace (64x64)", fill=(190, 225, 255))

    ax_im = Image.open(ICONS_DIR / "icon_machado_berserker.png").convert("RGBA")
    plate.paste(ax_im.resize((96, 96), Image.Resampling.NEAREST), (320, 58), ax_im.resize((96, 96), Image.Resampling.NEAREST))
    dp.text((314, 174), "icon_machado (32x32)", fill=(190, 225, 255))

    # Pastes sheets scaled 0.85x side by side in lower band or full-res crop
    bs_prev = base_sheet.resize((192, 336), Image.Resampling.NEAREST)
    bk_prev = berk_sheet.resize((192, 336), Image.Resampling.NEAREST)
    be_prev = berk_em.resize((192, 336), Image.Resampling.NEAREST)
    bn_prev = berk_norm.resize((192, 336), Image.Resampling.NEAREST)

    plate.paste(bs_prev, (18, 224), bs_prev)
    dp.text((18, 566), "wallace_sheet 4x7", fill=(190, 225, 255))

    plate.paste(bk_prev, (238, 224), bk_prev)
    dp.text((238, 566), "wallace_berserker 4x7", fill=(255, 160, 120))

    plate.paste(be_prev, (458, 224), be_prev)
    dp.text((458, 566), "berserker_emissive", fill=(255, 190, 90))

    plate.paste(bn_prev, (678, 224), bn_prev)
    dp.text((678, 566), "berserker_normal", fill=(160, 200, 255))

    # Also add 2x zoom of Row 0 + Row 3 base & Row 0 Berserker at top right
    for idx, (lbl, bx_c, by_r, sh) in enumerate([
        ("Idle(2x)", 0, 0, base_sheet),
        ("Slash(2x)", 1, 3, base_sheet),
        ("Roar(2x)", 1, 4, base_sheet),
        ("Rage(2x)", 0, 0, berk_sheet),
    ]):
        f = sh.crop((bx_c * 64, by_r * 64, (bx_c + 1) * 64, (by_r + 1) * 64)).resize((112, 112), Image.Resampling.NEAREST)
        xp = 460 + idx * 124
        plate.paste(f, (xp, 46), f)
        dp.text((xp, 164), lbl, fill=(240, 240, 200))

    plate.save(QA_DIR / "wallace_assets_audit.png", "PNG")
    print(f"[OK] Audit plate saved: {QA_DIR / 'wallace_assets_audit.png'}")


def _update_manifest_and_credits() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8-sig"))
    rows_map = {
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
    }
    manifest["wallace"] = {
        "path": "res://assets/sprites/wallace_sheet.png",
        "emissive_path": "res://assets/sprites/wallace_emissive_v2.png",
        "normal_path": "res://assets/sprites/wallace_normal_v2.png",
        "width": 256,
        "height": 448,
        "frame_w": 64,
        "frame_h": 64,
        "hframes": 4,
        "vframes": 7,
        "rows": rows_map,
    }
    manifest["wallace_berserker"] = {
        "path": "res://assets/sprites/wallace_berserker_sheet.png",
        "emissive_path": "res://assets/sprites/wallace_berserker_emissive_v2.png",
        "normal_path": "res://assets/sprites/wallace_berserker_normal_v2.png",
        "width": 256,
        "height": 448,
        "frame_w": 64,
        "frame_h": 64,
        "hframes": 4,
        "vframes": 7,
        "rows": rows_map,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    cred_line = (
        "- **Wallace, o Bárbaro / Berserker (`res://assets/sprites/wallace*_sheet.png`, `portrait_wallace.png`, "
        "`hud_wallace.png`, `icon_machado_berserker.png`, Original Dark World HD-2D):** Arte conceitual e folhas HD-2D "
        "quantizadas e alinhadas em `Bottom-Center` (normal maps Scharr + máscaras emissivas) via `tools/build_wallace_assets.py` "
        "a partir de `references/party/wallace_ref_sheet_raw.png` e `wallace_portrait_hud_raw.png`."
    )
    ctxt = CREDITS_PATH.read_text(encoding="utf-8")
    if "Wallace, o Bárbaro / Berserker" not in ctxt:
        CREDITS_PATH.write_text(ctxt.rstrip() + "\n" + cred_line + "\n", encoding="utf-8")
    print("[OK] Updated assets/asset_manifest.json and ASSETS_CREDITS.md")


def main() -> int:
    if not RAW_SHEET.exists() or not RAW_PORTRAIT.exists():
        raise FileNotFoundError(f"Missing raw Wallace images in {REF_DIR}")
    raw_sheet = Image.open(RAW_SHEET).convert("RGB")
    raw_port_hud = Image.open(RAW_PORTRAIT).convert("RGB")
    _build_portrait_and_icons(raw_sheet, raw_port_hud)
    _extract_wallace_sheets(raw_sheet, raw_port_hud)
    _update_manifest_and_credits()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
