"""Build HD-2D Dialogue Portraits (96x96) & Chibi HUD Sprites (64x64) for Vael, Lyra, Kael, and Sera.

Matches Wallace's `portrait_wallace.png` (96x96 gold/indigo framed bust) and `hud_wallace.png`
(64x64 transparent binary-alpha chibi) from `references/party/party_pack_raw/`.

Run:
  python tools/build_party_portraits_hud.py
"""

from __future__ import annotations

import collections
import shutil
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "references" / "party" / "party_pack_raw"
BACKUP_DIR = ROOT / "references" / "sprite_backups" / "portraits_old"
PORTRAITS_DIR = ROOT / "assets" / "ui" / "portraits"
QA_DIR = ROOT / "tools" / "qa_screenshots"
CREDITS_PATH = ROOT / "ASSETS_CREDITS.md"

MAPPING: Dict[str, Tuple[str, str, float]] = {
    # hero_id: (raw_portrait, raw_hud, bust_crop_ratio_from_top)
    "vael": ("raw_p_122.png", "raw_h_126.png", 0.56),
    "lyra": ("raw_p_123.png", "raw_h_127.png", 0.56),
    "kael": ("raw_p_124.png", "raw_h_128.png", 0.58),
    "sera": ("raw_p_125.png", "raw_h_129.png", 0.56),
}


def _extract_fg_smart(im_rgb: Image.Image, dark_mode: bool = False) -> Image.Image:
    """Perimeter BFS supporting solid white, solid charcoal, AND simulated checkerboard backdrops."""
    arr = np.array(im_rgb.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape

    # Collect dominant perimeter neutral colors (quantized by 8 to cluster checkerboard pairs)
    border_px = np.vstack([
        arr[0:10, :, :].reshape(-1, 3),
        arr[h - 10 : h, :, :].reshape(-1, 3),
        arr[:, 0:10, :].reshape(-1, 3),
        arr[:, w - 10 : w, :].reshape(-1, 3),
    ])
    sat_b = np.max(border_px, axis=1) - np.min(border_px, axis=1)
    neutral_b = border_px[sat_b < 24.0]
    if len(neutral_b) == 0:
        neutral_b = border_px

    # Find up to 2 dominant clusters (e.g., white + light gray checkerboard) via median + bright/dark split
    c_med = np.median(neutral_b, axis=0)
    hi = neutral_b[np.mean(neutral_b, axis=1) >= np.mean(c_med)]
    lo = neutral_b[np.mean(neutral_b, axis=1) < np.mean(c_med)]
    bg_refs = [c_med]
    if len(hi) > 10:
        bg_refs.append(np.median(hi, axis=0))
    if len(lo) > 10:
        bg_refs.append(np.median(lo, axis=0))

    min_dist = np.full((h, w), 999.0, dtype=np.float32)
    for ref in bg_refs:
        d = np.linalg.norm(arr - ref[None, None, :], axis=2)
        min_dist = np.minimum(min_dist, d)

    max_c = np.max(arr, axis=2)
    min_c = np.min(arr, axis=2)
    sat = max_c - min_c
    lum = (arr[:, :, 0] + arr[:, :, 1] + arr[:, :, 2]) / 3.0

    if dark_mode:
        cand = (min_dist < 32.0) & (sat < 22.0) & (lum < 78.0)
    else:
        # Light / white / simulated gray checkerboard: protect dark ink outlines (lum < 145) and colored pixels
        cand = (min_dist < 34.0) & (sat < 22.0) & (lum > 165.0)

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

    # Also knock out enclosed neutral checkerboard pockets inside weapon loops / cape / arm gaps
    if not dark_mode:
        enclosed_bg = (min_dist < 22.0) & (sat < 16.0) & (lum > 188.0)
        # Keep only enclosed pockets >= 18 pixels so tiny specular white eye glints stay intact!
        visited_inc = visited.copy()
        cand_in = enclosed_bg & (~visited)
        comp = np.zeros((h, w), dtype=np.int32)
        cid = 0
        for y in range(h):
            for x in range(w):
                if cand_in[y, x] and comp[y, x] == 0:
                    cid += 1
                    pts = []
                    q = collections.deque([(y, x)])
                    comp[y, x] = cid
                    while q:
                        py, px = q.popleft()
                        pts.append((py, px))
                        for ny, nx in ((py - 1, px), (py + 1, px), (py, px - 1), (py, px + 1)):
                            if 0 <= ny < h and 0 <= nx < w and cand_in[ny, nx] and comp[ny, nx] == 0:
                                comp[ny, nx] = cid
                                q.append((ny, nx))
                    # Flood-check touching perimeter? Actually only large neutral pools (>= 28 px at portrait/chibi 1024px)
                    if len(pts) >= 28:
                        for py, px in pts:
                            visited_inc[py, px] = True
        visited = visited_inc

    fg = ~visited
    # Keep largest foreground component(s)
    comp_fg = np.zeros((h, w), dtype=np.int32)
    keep = np.zeros((h, w), dtype=bool)
    cid = 0
    total_fg = max(1, int(np.sum(fg)))
    min_px = max(30, int(total_fg * 0.015))
    for y in range(h):
        for x in range(w):
            if fg[y, x] and comp_fg[y, x] == 0:
                cid += 1
                pts = []
                q = collections.deque([(y, x)])
                comp_fg[y, x] = cid
                while q:
                    py, px = q.popleft()
                    pts.append((py, px))
                    for ny, nx in ((py - 1, px), (py + 1, px), (py, px - 1), (py, px + 1)):
                        if 0 <= ny < h and 0 <= nx < w and fg[ny, nx] and comp_fg[ny, nx] == 0:
                            comp_fg[ny, nx] = cid
                            q.append((ny, nx))
                if len(pts) >= min_px:
                    for py, px in pts:
                        keep[py, px] = True

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, :3] = arr.astype(np.uint8)
    out[keep, 3] = 255
    return Image.fromarray(out, "RGBA")


def _build_portrait_96(raw_path: Path, dst_path: Path, bust_ratio: float) -> None:
    im = Image.open(raw_path).convert("RGB")
    fg = _extract_fg_smart(im, dark_mode=False)
    arr = np.array(fg)
    ys, xs = np.where(arr[:, :, 3] > 127)
    assert len(xs) > 0, f"No foreground in {raw_path}"

    top_y = int(ys.min())
    full_h = int(ys.max()) - top_y
    bot_y = min(int(ys.max()), top_y + int(full_h * bust_ratio))
    # Horizontal tight crop around visible pixels in bust slice so off-center weapons/staves don't shrink the face
    sub_mask = arr[top_y:bot_y, :, 3] > 127
    _, b_xs = np.where(sub_mask)
    left_x = max(0, int(b_xs.min()) - 8)
    right_x = min(fg.width, int(b_xs.max()) + 8)
    bust = fg.crop((left_x, max(0, top_y - 6), right_x, bot_y))

    card = Image.new("RGBA", (96, 96), (22, 31, 57, 255))
    inner_w, inner_h = 88, 88
    scale = min(float(inner_w) / float(bust.width), float(inner_h) / float(bust.height))
    nw = max(1, int(round(bust.width * scale)))
    nh = max(1, int(round(bust.height * scale)))
    res = ImageEnhance.Contrast(bust.resize((nw, nh), Image.Resampling.LANCZOS)).enhance(1.06)
    card.paste(res, ((96 - nw) // 2, 93 - nh), res)

    draw = ImageDraw.Draw(card)
    draw.rectangle([2, 2, 93, 93], outline=(16, 14, 22, 255))
    draw.rectangle([0, 0, 95, 95], outline=(224, 188, 92, 255), width=2)
    card.save(dst_path, "PNG")


def _build_hud_chibi_64(raw_path: Path, dst_path: Path, dark_mode: bool) -> None:
    im = Image.open(raw_path).convert("RGB")
    fg = _extract_fg_smart(im, dark_mode=dark_mode)
    arr = np.array(fg)
    ys, xs = np.where(arr[:, :, 3] > 127)
    assert len(xs) > 0, f"No foreground in {raw_path}"
    crop = fg.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))

    target_h = 58
    scale = float(target_h) / max(1.0, float(crop.height))
    nw = max(1, min(60, int(round(crop.width * scale))))
    nh = max(1, min(60, int(round(crop.height * scale))))
    if crop.width * scale > 60:
        nh = max(1, int(round(crop.height * (60.0 / float(crop.width)))))
    res = crop.resize((nw, nh), Image.Resampling.NEAREST)
    rarr = np.array(res)
    alpha = rarr[:, :, 3] >= 128

    # Crisp 1px dark outline around outer border for readability against any panel
    pad = np.pad(alpha, 1, mode="constant", constant_values=False)
    outline = (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]) & (~alpha)
    clean = np.zeros_like(rarr)
    clean[alpha, :3] = rarr[alpha, :3]
    clean[alpha, 3] = 255
    clean[outline, :3] = (18, 16, 24)
    clean[outline, 3] = 255
    res_clean = Image.fromarray(clean, "RGBA")

    out = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    px = max(1, min(63 - nw, (64 - nw) // 2))
    py = max(1, min(63 - nh, 62 - nh))
    out.paste(res_clean, (px, py), res_clean)
    out.save(dst_path, "PNG")


def main() -> int:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    PORTRAITS_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    for hero_id, (p_raw, h_raw, bust_r) in MAPPING.items():
        dst_p = PORTRAITS_DIR / f"portrait_{hero_id}.png"
        if dst_p.exists():
            bak_p = BACKUP_DIR / dst_p.name
            if not bak_p.exists():
                shutil.copy2(dst_p, bak_p)
        _build_portrait_96(RAW_DIR / p_raw, dst_p, bust_r)

        dst_h = PORTRAITS_DIR / f"hud_{hero_id}.png"
        _build_hud_chibi_64(RAW_DIR / h_raw, dst_h, dark_mode=(hero_id == "kael"))
        print(f"[OK] {hero_id}: portrait_{hero_id}.png (96x96) + hud_{hero_id}.png (64x64)")

    # Visual audit contact plate (all 5 heroes: portrait 2x, hud 2x dark, hud 2x checkerboard)
    plate = Image.new("RGB", (820, 620), (18, 22, 32))
    dp = ImageDraw.Draw(plate)
    dp.text((16, 12), "PARTY PORTRAITS (96x96 -> 2x) & HUD CHIBIS (64x64 -> 2x) AUDIT", fill=(245, 224, 150))

    # Build a small magenta/checker test patch to verify binary transparency!
    chk = Image.new("RGB", (128, 128), (60, 66, 84))
    dc = ImageDraw.Draw(chk)
    for cy in range(0, 128, 16):
        for cx in range(0, 128, 16):
            if ((cx // 16) + (cy // 16)) % 2 == 0:
                dc.rectangle([cx, cy, cx + 15, cy + 15], fill=(92, 98, 122))

    for row, hid in enumerate(["vael", "lyra", "kael", "sera", "wallace"]):
        y0 = 46 + row * 114
        dp.text((16, y0 + 42), hid.upper(), fill=(240, 210, 110))
        p_im = Image.open(PORTRAITS_DIR / f"portrait_{hid}.png").convert("RGBA").resize((104, 104), Image.Resampling.NEAREST)
        plate.paste(p_im, (110, y0), p_im)

        h_raw_im = Image.open(PORTRAITS_DIR / f"hud_{hid}.png").convert("RGBA")
        # Check alpha strictly binary [0, 255]
        u_a = np.unique(np.array(h_raw_im)[:, :, 3]).tolist()
        h_2x = h_raw_im.resize((104, 104), Image.Resampling.NEAREST)
        plate.paste(chk.resize((104, 104)), (240, y0))
        plate.paste(h_2x, (240, y0), h_2x)
        plate.paste(h_2x, (370, y0), h_2x)
        dp.text((500, y0 + 38), f"alpha={u_a}  portrait={p_im.size}  hud={h_raw_im.size}", fill=(180, 220, 255))

    audit_path = QA_DIR / "party_portraits_hud_audit.png"
    plate.save(audit_path, "PNG")
    print(f"[OK] Audit plate saved: {audit_path}")

    cred_line = (
        "- **Retratos de Diálogo & Sprites Chibi HUD da Party (`assets/ui/portraits/portrait_*.png`, "
        "`hud_*.png`, Original Dark World HD-2D):** Ilustrações de busto JRPG aquarela/tinta (`96x96`) e sprites chibi "
        "HD-2D transparentes (`64x64`) de Vael, Lyra, Kael, Sera e Wallace processados via `tools/build_party_portraits_hud.py`."
    )
    ctxt = CREDITS_PATH.read_text(encoding="utf-8")
    if "Retratos de Diálogo & Sprites Chibi HUD da Party" not in ctxt:
        CREDITS_PATH.write_text(ctxt.rstrip() + "\n" + cred_line + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
