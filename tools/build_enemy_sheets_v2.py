"""Build Complete 7x4 Spritesheets v2 & Synchronized Emissive Masks for All 19 Enemy/Boss Keys.

Standardizes the Contract v2 (7 rows x 4 columns, NEAREST pixel art):
  Row 0: idle
  Row 1: move
  Row 2: windup
  Row 3: attack_phys
  Row 4: attack_magic
  Row 5: hit
  Row 6: death

Writes *_sheet_v2.png + *_emissive_v2.png in assets/sprites/, updates
assets/asset_manifest.json (preserving heroes/NPCs + backward-compatible row aliases),
and renders tools/qa_screenshots/bestiary_v2_sheets_preview.png.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SPRITES_DIR = ROOT / "assets" / "sprites"
MANIFEST_PATH = ROOT / "assets" / "asset_manifest.json"
BLUEPRINTS_PATH = ROOT / "references" / "hd2d_visual_vault" / "enemy_blueprints.json"
PREVIEW_PATH = ROOT / "tools" / "qa_screenshots" / "bestiary_v2_sheets_preview.png"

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
)

ENEMY_SPRITE_KEYS = [
    "lobo_magitek",
    "soldado_imperial",
    "sentinela_magitek",
    "arqueiro_imperial",
    "mago_sombrio",
    "automato_bronze",
    "espectro_eter",
    "arena_spore",
    "colosso_magitek",
    "arena_behemoth",
    "arena_flora",
    "arena_drake",
    "arena_sandlion",
    "arena_leviathan",
    "arena_phoenix",
    "terro_boss_fosso_r01",
    "terro_boss_torre_r01",
    "terro_boss_fosso_r15",
    "terro_boss_torre_r15",
]


def hex_to_rgba(hx: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def load_frame_grid(path: Path, fw: int, fh: int, vf: int, hf: int) -> list[list[Image.Image]]:
    im = Image.open(path).convert("RGBA")
    grid: list[list[Image.Image]] = []
    for r in range(vf):
        row_imgs: list[Image.Image] = []
        for c in range(hf):
            box = (c * fw, r * fh, (c + 1) * fw, (r + 1) * fh)
            if box[2] <= im.width and box[3] <= im.height:
                row_imgs.append(im.crop(box))
            else:
                row_imgs.append(Image.new("RGBA", (fw, fh), (0, 0, 0, 0)))
        grid.append(row_imgs)
    return grid


def shift_resize_nn(im: Image.Image, dx: int = 0, dy: int = 0, sx: float = 1.0, sy: float = 1.0, anchor_bottom: bool = True) -> Image.Image:
    w, h = im.size
    nw = max(4, int(round(w * sx)))
    nh = max(4, int(round(h * sy)))
    scaled = im.resize((nw, nh), Image.NEAREST)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = (w - nw) // 2 + dx
    py = (h - nh + dy) if anchor_bottom else ((h - nh) // 2 + dy)
    canvas.alpha_composite(scaled, (px, py))
    return canvas


def shear_x_nn(im: Image.Image, top_shift: float) -> Image.Image:
    arr = np.array(im)
    h, w, _ = arr.shape
    out = np.zeros_like(arr)
    for y in range(h):
        # Stronger shear near top, anchored at feet (y = h - 1)
        t = float(h - 1 - y) / float(max(h - 1, 1))
        dx = int(round(top_shift * t))
        if dx == 0:
            out[y] = arr[y]
        elif dx > 0 and dx < w:
            out[y, dx:] = arr[y, : w - dx]
        elif dx < 0 and (-dx) < w:
            out[y, : w + dx] = arr[y, -dx:]
    return Image.fromarray(out, "RGBA")


def recolor_sentinela(im: Image.Image) -> Image.Image:
    """Distinguish sentinela_magitek cleanly from soldado_imperial: crimson/gold/cobalt armor."""
    arr = np.array(im).copy()
    alpha = arr[:, :, 3] > 20
    r = arr[:, :, 0].astype(np.int32)
    g = arr[:, :, 1].astype(np.int32)
    b = arr[:, :, 2].astype(np.int32)
    # Shift silver/blue armor tones toward deep crimson/cobalt heavy sentinel plate
    metallic = alpha & (np.abs(r - g) < 28) & (b >= r - 12) & (r > 55) & (r < 220)
    arr[metallic, 0] = np.clip(r[metallic] + 38, 0, 255)
    arr[metallic, 1] = np.clip((g[metallic] * 0.65).astype(np.int32), 0, 255)
    arr[metallic, 2] = np.clip((b[metallic] * 0.72).astype(np.int32), 0, 255)
    return Image.fromarray(arr, "RGBA")


def extract_fallback_emissive(im: Image.Image, col_rgba: tuple[int, int, int, int]) -> Image.Image:
    """Create crisp pixel-art emissive highlights on bright visors/weapon glints/eyes when none exist."""
    arr = np.array(im)
    h, w, _ = arr.shape
    alpha = arr[:, :, 3] > 30
    lum = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    em = np.zeros_like(arr)
    # Upper-body bright highlights (visor/eyes/staff jewel) + bright highlights >= 195
    y_grid = np.arange(h)[:, None]
    hot = alpha & (((lum > 188) & (y_grid < int(h * 0.65))) | (lum > 225))
    em[hot] = col_rgba
    return Image.fromarray(em, "RGBA")


def add_pixel_ring_halo(col_im: Image.Image, em_im: Image.Image, frame_idx: int, col_rgba: tuple[int, int, int, int], scale: float) -> tuple[Image.Image, Image.Image]:
    c = col_im.copy()
    e = em_im.copy()
    w, h = c.size
    dc = ImageDraw.Draw(c)
    de = ImageDraw.Draw(e)
    cx = w // 2
    cy = int(h * 0.56)
    rx = max(6, int((w * 0.22 + frame_idx * (3 if w > 64 else 1.5)) * scale))
    ry = max(3, int(rx * 0.36))
    for k in range(10 + frame_idx * 2):
        ang = (2.0 * math.pi * k) / (10 + frame_idx * 2) + frame_idx * 0.45
        px = int(round(cx + math.cos(ang) * rx))
        py = int(round(cy + math.sin(ang) * ry))
        rad = 2 if w > 64 else 1
        dc.rectangle([px - rad, py - rad, px + rad, py + rad], fill=col_rgba)
        de.rectangle([px - rad, py - rad, px + rad, py + rad], fill=col_rgba)
    # Bright core glint near head/chest
    cy_core = int(h * 0.42)
    cr = (2 + frame_idx) if w > 64 else (1 + (frame_idx // 2))
    dc.ellipse([cx - cr, cy_core - cr, cx + cr, cy_core + cr], fill=(255, 252, 230, 255))
    de.ellipse([cx - cr, cy_core - cr, cx + cr, cy_core + cr], fill=col_rgba)
    return c, e


def add_attack_arc(col_im: Image.Image, em_im: Image.Image, frame_idx: int, is_magic: bool, col_rgba: tuple[int, int, int, int]) -> tuple[Image.Image, Image.Image]:
    c = col_im.copy()
    e = em_im.copy()
    w, h = c.size
    dc = ImageDraw.Draw(c)
    de = ImageDraw.Draw(e)
    thick = max(1, w // 32)
    if is_magic:
        cx = int(w * (0.64 + frame_idx * 0.05))
        cy = int(h * 0.44)
        rad = max(3, int((w * 0.08) * (0.7 + frame_idx * 0.35)))
        for ang_deg in range(0, 360, 30):
            ang = math.radians(ang_deg + frame_idx * 28)
            ox = int(round(cx + math.cos(ang) * rad))
            oy = int(round(cy + math.sin(ang) * rad))
            dc.rectangle([ox - 1, oy - 1, ox + 1, oy + 1], fill=col_rgba)
            de.rectangle([ox - 1, oy - 1, ox + 1, oy + 1], fill=col_rgba)
        if frame_idx in (1, 2, 3):
            ir = max(2, rad // 2)
            dc.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=(255, 250, 224, 255))
            de.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=col_rgba)
    else:
        if frame_idx in (1, 2):
            sx = int(w * 0.62)
            sy0 = int(h * (0.20 if frame_idx == 1 else 0.28))
            sy1 = int(h * (0.76 if frame_idx == 1 else 0.84))
            ex = int(w * (0.94 if frame_idx == 1 else 0.96))
            dc.line([(sx, sy0), (ex, (sy0 + sy1) // 2), (sx + 4, sy1)], fill=(255, 252, 240, 255), width=thick)
            dc.line([(sx - 2, sy0 + 2), (ex - 2, (sy0 + sy1) // 2), (sx + 2, sy1)], fill=col_rgba, width=max(1, thick - 1))
            de.line([(sx, sy0), (ex, (sy0 + sy1) // 2), (sx + 4, sy1)], fill=col_rgba, width=thick)
    return c, e


def add_hit_sparks(col_im: Image.Image, em_im: Image.Image, frame_idx: int) -> tuple[Image.Image, Image.Image]:
    c = col_im.copy()
    e = em_im.copy()
    w, h = c.size
    dc = ImageDraw.Draw(c)
    de = ImageDraw.Draw(e)
    cx = int(w * 0.56)
    cy = int(h * 0.45)
    sp = max(4, int(w * (0.12 + frame_idx * 0.04)))
    spark_col = (255, 226, 128, 255)
    for dx, dy in ((-sp, -sp), (sp, -sp), (-sp, sp), (sp, sp)):
        dc.line([(cx, cy), (cx + dx, cy + dy)], fill=spark_col, width=max(1, w // 64))
        de.line([(cx, cy), (cx + dx, cy + dy)], fill=spark_col, width=max(1, w // 64))
    return c, e


def build_death_frame(col_im: Image.Image, em_im: Image.Image, frame_idx: int, col_rgba: tuple[int, int, int, int]) -> tuple[Image.Image, Image.Image]:
    """Genuine 4-frame collapse + Bayer 4x4 pixel dissolution."""
    sy_vals = [0.88, 0.66, 0.44, 0.24]
    sx_vals = [1.04, 1.12, 1.18, 1.24]
    dy_vals = [2, 4, 6, 8]
    keep_thresh = [0.95, 0.72, 0.46, 0.20][frame_idx]

    c = shift_resize_nn(col_im, dx=frame_idx * 2, dy=dy_vals[frame_idx], sx=sx_vals[frame_idx], sy=sy_vals[frame_idx], anchor_bottom=True)
    e = shift_resize_nn(em_im, dx=frame_idx * 2, dy=dy_vals[frame_idx], sx=sx_vals[frame_idx], sy=sy_vals[frame_idx], anchor_bottom=True)

    arr_c = np.array(c).copy()
    arr_e = np.array(e).copy()
    h, w, _ = arr_c.shape
    bayer = np.tile(BAYER_4X4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    dissolve = bayer > keep_thresh
    arr_c[dissolve, 3] = 0
    arr_e[dissolve, 3] = 0

    out_c = Image.fromarray(arr_c, "RGBA")
    out_e = Image.fromarray(arr_e, "RGBA")
    # Rising dissipating ember pixels
    dc = ImageDraw.Draw(out_c)
    de = ImageDraw.Draw(out_e)
    for k in range(4 + frame_idx * 2):
        px = int(w * (0.28 + ((k * 19 + frame_idx * 7) % 44) / 100.0))
        py = int(h * (0.68 - frame_idx * 0.12 - (k % 3) * 0.06))
        dc.rectangle([px, py, px + 1, py + 1], fill=col_rgba)
        de.rectangle([px, py, px + 1, py + 1], fill=col_rgba)
    return out_c, out_e


def build_key_v2(key: str, entry: dict[str, Any], em_p1_hex: str) -> tuple[Path, Path, dict[str, Any]]:
    src_key = "soldado_imperial" if key == "sentinela_magitek" and not (SPRITES_DIR / "sentinela_magitek_sheet.png").exists() else key
    # Resolve base sheet path cleanly (prefer original non-v2 source when present)
    orig_sheet = SPRITES_DIR / f"{src_key}_sheet.png"
    src_path = orig_sheet if orig_sheet.exists() else (ROOT / str(entry.get("path", "")).replace("res://", ""))
    orig_em = SPRITES_DIR / f"{src_key}_emissive.png"
    em_path_str = str(entry.get("emissive_path", "")).replace("res://", "")
    src_em = orig_em if orig_em.exists() else ((ROOT / em_path_str) if em_path_str and (ROOT / em_path_str).exists() else None)

    fw = int(entry.get("frame_w", 64))
    fh = int(entry.get("frame_h", 64))
    hf = int(entry.get("hframes", 4))
    vf = int(entry.get("vframes", 4))
    rows_map = entry.get("rows", {"idle": 0})

    c_grid = load_frame_grid(src_path, fw, fh, vf, hf)
    if key == "sentinela_magitek" and src_key == "soldado_imperial":
        c_grid = [[recolor_sentinela(im) for im in row] for row in c_grid]

    em_rgba = hex_to_rgba(em_p1_hex)
    if src_em is not None and src_em.exists():
        e_grid = load_frame_grid(src_em, fw, fh, vf, hf)
    else:
        e_grid = [[extract_fallback_emissive(im, em_rgba) for im in row] for row in c_grid]

    def get_row(name: str, fallback: int = 0) -> tuple[list[Image.Image], list[Image.Image]]:
        r_idx = int(rows_map.get(name, fallback))
        if r_idx < len(c_grid):
            return c_grid[r_idx], e_grid[r_idx]
        return c_grid[0], e_grid[0]

    idle_c, idle_e = get_row("idle", 0)
    walk_c, walk_e = get_row("walk", int(rows_map.get("idle", 0)))
    charge_c, charge_e = get_row("charge", int(rows_map.get("cast", 0)))
    atk_c, atk_e = get_row("attack", 0)
    cast_c, cast_e = get_row("cast", int(rows_map.get("attack", 0)))
    hit_c, hit_e = get_row("hit", 0)

    out_w = fw * 4
    out_h = fh * 7
    sheet_out = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    em_out = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))

    stride_unit = max(2, fw // 24)
    has_walk = ("walk" in rows_map) and (int(rows_map["walk"]) != int(rows_map.get("idle", 0)))

    for fr in range(4):
        # Row 0: idle
        sheet_out.paste(idle_c[fr], (fr * fw, 0 * fh))
        em_out.paste(idle_e[fr], (fr * fw, 0 * fh))

        # Row 1: move (real walk cycle or synthesized stride/bob + dust)
        if has_walk:
            mc = shift_resize_nn(walk_c[fr], dx=[0, stride_unit, 0, -stride_unit // 2][fr], dy=[0, -1, 0, -1][fr])
            me = shift_resize_nn(walk_e[fr], dx=[0, stride_unit, 0, -stride_unit // 2][fr], dy=[0, -1, 0, -1][fr])
        else:
            mc = shift_resize_nn(idle_c[fr], dx=[-stride_unit, 0, stride_unit, 0][fr], dy=[0, -stride_unit, 0, -stride_unit][fr])
            me = shift_resize_nn(idle_e[fr], dx=[-stride_unit, 0, stride_unit, 0][fr], dy=[0, -stride_unit, 0, -stride_unit][fr])
        sheet_out.paste(mc, (fr * fw, 1 * fh))
        em_out.paste(me, (fr * fw, 1 * fh))

        # Row 2: windup (crouch + lean back + pulsing rune charge halo)
        wc = shift_resize_nn(charge_c[fr], dx=-stride_unit, dy=stride_unit // 2, sx=1.04, sy=0.93)
        we = shift_resize_nn(charge_e[fr], dx=-stride_unit, dy=stride_unit // 2, sx=1.04, sy=0.93)
        wc, we = add_pixel_ring_halo(wc, we, fr, em_rgba, 1.0)
        sheet_out.paste(wc, (fr * fw, 2 * fh))
        em_out.paste(we, (fr * fw, 2 * fh))

        # Row 3: attack_phys (forward lunge + pixel slash arc)
        dx_p = [0, stride_unit * 2, stride_unit * 3, stride_unit][fr]
        ac = shift_resize_nn(atk_c[fr], dx=dx_p, dy=0, sx=(1.05 if fr in (1, 2) else 1.0), sy=(0.97 if fr in (1, 2) else 1.0))
        ae = shift_resize_nn(atk_e[fr], dx=dx_p, dy=0, sx=(1.05 if fr in (1, 2) else 1.0), sy=(0.97 if fr in (1, 2) else 1.0))
        ac, ae = add_attack_arc(ac, ae, fr, False, em_rgba)
        sheet_out.paste(ac, (fr * fw, 3 * fh))
        em_out.paste(ae, (fr * fw, 3 * fh))

        # Row 4: attack_magic (cast stance + elemental orb burst)
        cc = shift_resize_nn(cast_c[fr], dx=0, dy=[-1, -2, -2, 0][fr], sx=1.0, sy=(1.04 if fr in (1, 2) else 1.0))
        ce = shift_resize_nn(cast_e[fr], dx=0, dy=[-1, -2, -2, 0][fr], sx=1.0, sy=(1.04 if fr in (1, 2) else 1.0))
        cc, ce = add_attack_arc(cc, ce, fr, True, em_rgba)
        sheet_out.paste(cc, (fr * fw, 4 * fh))
        em_out.paste(ce, (fr * fw, 4 * fh))

        # Row 5: hit (recoil backward shear + impact sparks)
        sh = [-stride_unit, -stride_unit * 2, -stride_unit * 2, -stride_unit][fr]
        hc = shear_x_nn(hit_c[fr], sh)
        he = shear_x_nn(hit_e[fr], sh)
        hc, he = add_hit_sparks(hc, he, fr)
        sheet_out.paste(hc, (fr * fw, 5 * fh))
        em_out.paste(he, (fr * fw, 5 * fh))

        # Row 6: death (4-frame collapse + Bayer dissolution)
        dc_f, de_f = build_death_frame(hit_c[min(fr, len(hit_c) - 1)], hit_e[min(fr, len(hit_e) - 1)], fr, em_rgba)
        sheet_out.paste(dc_f, (fr * fw, 6 * fh))
        em_out.paste(de_f, (fr * fw, 6 * fh))

    out_sheet_path = SPRITES_DIR / f"{key}_sheet_v2.png"
    out_em_path = SPRITES_DIR / f"{key}_emissive_v2.png"
    sheet_out.save(out_sheet_path, format="PNG")
    em_out.save(out_em_path, format="PNG")

    new_entry = {
        "path": f"res://assets/sprites/{key}_sheet_v2.png",
        "emissive_path": f"res://assets/sprites/{key}_emissive_v2.png",
        "width": out_w,
        "height": out_h,
        "frame_w": fw,
        "frame_h": fh,
        "hframes": 4,
        "vframes": 7,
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
    return out_sheet_path, out_em_path, new_entry


def build_preview_sheet(samples: list[tuple[str, Path, Path]]) -> None:
    cell_w, cell_h = 360, 260
    cols = 2
    rows = max(1, (len(samples) + cols - 1) // cols)
    pad = 14
    hdr = 42
    canvas = Image.new("RGB", (pad + cols * (cell_w + pad), hdr + pad + rows * (cell_h + pad)), (14, 16, 24))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    draw.text((pad, 12), "Bestiary 7x4 Animation Sheets v2 + Synchronized Emissive Preview", fill=(245, 208, 97), font=font)

    for idx, (label, sp_p, em_p) in enumerate(samples):
        r, c = idx // cols, idx % cols
        x0 = pad + c * (cell_w + pad)
        y0 = hdr + pad + r * (cell_h + pad)
        draw.rectangle([x0, y0, x0 + cell_w, y0 + cell_h], fill=(22, 24, 34), outline=(145, 138, 122))
        with Image.open(sp_p) as sim, Image.open(em_p) as eim:
            avail_h = cell_h - 30
            avail_w = (cell_w - 18) // 2
            scale = min(avail_w / sim.width, avail_h / sim.height)
            nw, nh = max(1, int(sim.width * scale)), max(1, int(sim.height * scale))
            s_res = sim.convert("RGBA").resize((nw, nh), Image.NEAREST)
            e_res = eim.convert("RGBA").resize((nw, nh), Image.NEAREST)
            bg_s = Image.new("RGBA", (nw, nh), (18, 22, 32, 255))
            bg_s.alpha_composite(s_res)
            bg_e = Image.new("RGBA", (nw, nh), (8, 8, 14, 255))
            bg_e.alpha_composite(e_res)
            canvas.paste(bg_s.convert("RGB"), (x0 + 6, y0 + 6))
            canvas.paste(bg_e.convert("RGB"), (x0 + 12 + avail_w, y0 + 6))
        draw.text((x0 + 8, y0 + cell_h - 18), label, fill=(242, 238, 224), font=font)

    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(PREVIEW_PATH, format="PNG")
    print(f"[OK] Saved 7x4 contact preview: {PREVIEW_PATH}")


def main() -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    bp_data = json.loads(BLUEPRINTS_PATH.read_text(encoding="utf-8"))
    em_by_sprite: dict[str, str] = {}
    for bp in bp_data.get("blueprints", []):
        eid = bp["enemy_id"]
        em_by_sprite[eid] = bp["emissive_hex_phase1"]

    preview_samples: list[tuple[str, Path, Path]] = []
    for key in ENEMY_SPRITE_KEYS:
        base_entry = manifest.get(key) or manifest.get("soldado_imperial", {})
        em_hex = em_by_sprite.get(key, em_by_sprite.get(f"arena_b1_behemoth", "#4be0ff"))
        if key == "arena_behemoth":
            em_hex = em_by_sprite.get("arena_b1_behemoth", "#ff7828")
        elif key == "arena_flora":
            em_hex = em_by_sprite.get("arena_b2_flora", "#86ff66")
        elif key == "arena_drake":
            em_hex = em_by_sprite.get("arena_b3_drake", "#ff7828")
        elif key == "arena_sandlion":
            em_hex = em_by_sprite.get("arena_b4_sandlion", "#ff7828")
        elif key == "arena_leviathan":
            em_hex = em_by_sprite.get("arena_b5_leviathan", "#40f0c8")
        elif key == "arena_phoenix":
            em_hex = em_by_sprite.get("arena_b6_phoenix", "#6eeeff")

        sp_p, em_p, new_entry = build_key_v2(key, base_entry, em_hex)
        manifest[key] = new_entry
        if key in ("lobo_magitek", "sentinela_magitek", "colosso_magitek", "arena_phoenix", "terro_boss_fosso_r15", "terro_boss_torre_r15"):
            preview_samples.append((f"{key} ({new_entry['frame_w']}px, 7x4)", sp_p, em_p))
        print(f"[7x4] {key} -> {sp_p.name} ({new_entry['width']}x{new_entry['height']}) + {em_p.name}")

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    build_preview_sheet(preview_samples)
    print(f"[OK] Updated {len(ENEMY_SPRITE_KEYS)} enemy/boss entries in asset_manifest.json.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
