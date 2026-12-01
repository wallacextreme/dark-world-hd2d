"""Terro Region 1 Guardians — Curated 16-Bit Pixel-Art 128x128 Spritesheets & Icons (CC0).

Generates:
  - assets/sprites/terro_boss_fosso_r01_sheet.png + _emissive.png (Vigia da Fenda)
  - assets/sprites/terro_boss_torre_r01_sheet.png + _emissive.png (Colosso de Bronze)
  - assets/icons/icon_terro_fosso_r01.png + icon_terro_torre_r01.png (16x16)
  - Updates assets/asset_manifest.json safely preserving existing entries.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import generate_arena_bosses as gab  # noqa: E402

SPRITES_DIR = ROOT / "assets" / "sprites"
ICONS_DIR = ROOT / "assets" / "icons"
SPRITES_DIR.mkdir(parents=True, exist_ok=True)
ICONS_DIR.mkdir(parents=True, exist_ok=True)


def add_outline(col: np.ndarray) -> np.ndarray:
    alpha = col[:, :, 3] > 20
    out = col.copy()
    h, w = alpha.shape
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        shifted = np.zeros_like(alpha)
        ys = slice(max(0, dy), h + min(0, dy))
        xs = slice(max(0, dx), w + min(0, dx))
        src_y = slice(max(0, -dy), h - max(0, dy))
        src_x = slice(max(0, -dx), w - max(0, dx))
        shifted[ys, xs] = alpha[src_y, src_x]
        border = shifted & (~alpha) & (out[:, :, 3] < 20)
        out[border] = gab.OUTLINE
    return out


def draw_vigia_da_fenda(row: int, frame: int) -> tuple[np.ndarray, np.ndarray]:
    """Vigia da Fenda (Fosso R1 Floor 10 Guardian) — Obsidian & Cyan Quartz Monolith Sentinel."""
    c = gab.BossCanvas(128, 128)
    rock_dark = [(30, 32, 46), (48, 52, 72), (72, 78, 106), (104, 114, 148)]
    obsidian = [(18, 18, 28), (34, 34, 52), (56, 58, 86), (86, 92, 128)]
    cyan_core = [(28, 110, 152), (48, 176, 224), (108, 232, 255), (218, 252, 255)]
    crimson_em = [(160, 32, 52), (236, 62, 86), (255, 138, 156)]

    bob = [0.0, -2.0, 0.0, 2.0][frame]
    lunge = [0.0, 4.0, 8.0, 2.0][frame] if row == 1 else ([-2.0, 2.0, -2.0, 2.0][frame] if row == 3 else 0.0)
    cx = 64.0 + lunge
    cy = 68.0 + bob

    # Floating crystal halo shards behind monolith
    for idx, ang_off in enumerate((-1.15, -0.55, 0.55, 1.15)):
        ang = ang_off + (frame * 0.14 if row == 2 else math.sin(frame * 1.2) * 0.06)
        sx = cx + math.sin(ang) * 40.0
        sy = cy - 18.0 + math.cos(ang) * 14.0
        pts = [(sx, sy - 16), (sx + 7, sy), (sx, sy + 14), (sx - 7, sy)]
        c.poly_shaded(pts, cyan_core if idx % 2 == 0 else rock_dark, tex_mode="chitin", em_edge=(idx % 2 == 0))

    # Heavy floating lower spire + legs
    c.poly_shaded([(cx - 22, cy + 16), (cx + 22, cy + 16), (cx + 12, cy + 48), (cx, cy + 54), (cx - 12, cy + 48)], obsidian, tex_mode="scales")

    # Massive armored torso & rune shoulders
    c.poly_shaded([(cx - 32, cy - 26), (cx + 32, cy - 26), (cx + 24, cy + 20), (cx - 24, cy + 20)], rock_dark, tex_mode="scales")
    c.poly_shaded([(cx - 46, cy - 28), (cx - 22, cy - 34), (cx - 20, cy + 2), (cx - 42, cy - 4)], obsidian)
    c.poly_shaded([(cx + 22, cy - 34), (cx + 46, cy - 28), (cx + 42, cy - 4), (cx + 20, cy + 2)], obsidian)

    # Crown & single Abyssal Eye slit
    c.poly_shaded([(cx - 18, cy - 48), (cx, cy - 58), (cx + 18, cy - 48), (cx + 16, cy - 24), (cx - 16, cy - 24)], obsidian)
    eye_ramp = crimson_em if row in (1, 2) else cyan_core
    c.ellipse(cx, cy - 35.0, 9.0, 4.5, eye_ramp, em_col=eye_ramp[-1], with_crease_rim=False)

    # Pulsing Rift Core on chest
    core_rx = 11.0 + (2.5 if row == 2 and (frame % 2 == 1) else 0.0)
    c.ellipse(cx, cy - 4.0, core_rx, core_rx, cyan_core, em_col=cyan_core[-1], with_crease_rim=False)

    # Floating gauntleted claws (attack swings right/forward)
    atk_y = cy + (12.0 if row != 1 else [-4.0, -14.0, 8.0, 4.0][frame])
    c.bezier_limb((cx - 38, cy - 10), (cx - 50, cy + 4), (cx - 44, atk_y + 18), 8.0, 5.5, rock_dark, ribbed=True)
    c.bezier_limb((cx + 38, cy - 10), (cx + 52, cy + 4), (cx + 46 + (8.0 if row == 1 else 0.0), atk_y + 16), 8.5, 6.0, rock_dark, ribbed=True)

    return add_outline(c.col), c.em


def draw_colosso_de_bronze(row: int, frame: int) -> tuple[np.ndarray, np.ndarray]:
    """Colosso de Bronze (Torre R1 Floor 10 Guardian) — Celestial Bronze & Marble Gatekeeper."""
    c = gab.BossCanvas(128, 128)
    bronze = [(74, 48, 22), (124, 82, 34), (178, 128, 54), (226, 178, 86)]
    marble = [(118, 120, 132), (168, 172, 184), (214, 218, 226), (242, 244, 248)]
    gold_em = [(196, 146, 36), (244, 204, 78), (255, 246, 178)]
    azure_em = [(44, 142, 204), (96, 212, 255), (208, 248, 255)]

    bob = [0.0, -1.5, 0.0, 1.5][frame]
    step_x = [0.0, 3.0, 7.0, 2.0][frame] if row == 1 else ([-2.0, 2.0, -2.0, 2.0][frame] if row == 3 else 0.0)
    cx = 64.0 + step_x
    cy = 72.0 + bob

    # Golden celestial halo ring behind head/shoulders
    halo_r = 38.0 + (3.0 if row == 2 else 0.0)
    for k in range(16):
        ang = (2.0 * math.pi * k) / 16.0 + frame * 0.12
        hx = cx + math.cos(ang) * halo_r
        hy = cy - 22.0 + math.sin(ang) * (halo_r * 0.65)
        c.ellipse(hx, hy, 4.0, 4.0, gold_em, em_col=gold_em[-1], with_crease_rim=False)

    # Greaves & sturdy legs
    c.poly_shaded([(cx - 20, cy + 14), (cx - 6, cy + 14), (cx - 8, cy + 48), (cx - 24, cy + 48)], bronze, tex_mode="scales")
    c.poly_shaded([(cx + 6, cy + 14), (cx + 20, cy + 14), (cx + 24, cy + 48), (cx + 8, cy + 48)], bronze, tex_mode="scales")

    # Marble cuirass + bronze pauldrons
    c.poly_shaded([(cx - 26, cy - 22), (cx + 26, cy - 22), (cx + 20, cy + 18), (cx - 20, cy + 18)], marble, tex_mode="chitin")
    c.poly_shaded([(cx - 18, cy - 18), (cx + 18, cy - 18), (cx + 12, cy + 12), (cx - 12, cy + 12)], bronze)
    c.ellipse(cx - 32, cy - 16, 13.0, 11.0, bronze, tex_mode="scales")
    c.ellipse(cx + 32, cy - 16, 13.0, 11.0, bronze, tex_mode="scales")

    # Fluted helm + glowing azure visor
    c.poly_shaded([(cx - 14, cy - 48), (cx, cy - 58), (cx + 14, cy - 48), (cx + 15, cy - 22), (cx - 15, cy - 22)], bronze)
    c.poly_shaded([(cx - 10, cy - 35), (cx + 10, cy - 35), (cx + 8, cy - 29), (cx - 8, cy - 29)], azure_em, em_edge=True)

    # Chest solar emblem
    c.ellipse(cx, cy - 2.0, 8.0, 8.0, gold_em if row != 2 else azure_em, em_col=(gold_em[-1] if row != 2 else azure_em[-1]), with_crease_rim=False)

    # Halberd held in right hand (foreground/left-facing swing)
    swing_rot = [0.0, -0.35, 0.55, 0.15][frame] if row == 1 else (0.25 if row == 2 else 0.0)
    hx0, hy0 = cx + 34, cy - 28 + math.sin(swing_rot) * 14
    hx1, hy1 = cx + 44 + math.sin(swing_rot) * 18, cy + 42
    c.bezier_limb((hx0, hy0), ((hx0 + hx1) * 0.5, (hy0 + hy1) * 0.5), (hx1, hy1), 3.0, 3.0, bronze)
    # Halberd golden blade
    c.poly_shaded([(hx0 - 14, hy0 - 18), (hx0 + 4, hy0 - 24), (hx0 + 10, hy0 + 4), (hx0 - 10, hy0 + 6)], gold_em, em_edge=True)

    # Left shield arm
    c.bezier_limb((cx - 34, cy - 14), (cx - 44, cy + 4), (cx - 38, cy + 20), 6.5, 5.5, bronze, ribbed=True)
    c.poly_shaded([(cx - 48, cy - 2), (cx - 30, cy - 6), (cx - 32, cy + 26), (cx - 46, cy + 20)], marble)

    return add_outline(c.col), c.em


def draw_malakor_abismo(row: int, frame: int) -> tuple[np.ndarray, np.ndarray]:
    """Malakor, Soberano do Abismo (Fosso R15 Floor 150 Supreme Boss) — Void-Crowned Abyssal Sovereign."""
    c = gab.BossCanvas(128, 128)
    void_armor = [(20, 14, 30), (38, 26, 56), (64, 42, 92), (96, 66, 134)]
    bone_plate = [(76, 68, 88), (118, 108, 132), (164, 152, 178), (206, 198, 220)]
    abyss_flame = [(146, 22, 72), (222, 44, 122), (255, 118, 206), (255, 220, 248)]
    crimson_em = [(178, 26, 46), (242, 52, 78), (255, 154, 172)]

    bob = [0.0, -2.5, 0.0, 2.5][frame]
    lunge = [0.0, 4.0, 9.0, 2.0][frame] if row == 1 else ([-2.0, 2.0, -2.0, 2.0][frame] if row == 3 else 0.0)
    cx = 64.0 + lunge
    cy = 68.0 + bob

    # Sweeping obsidian dread-wings behind torso
    flap = math.sin(frame * 1.45) * (8.0 if row == 2 else 4.0)
    c.poly_shaded([(cx - 14, cy - 18), (cx - 56, cy - 42 + flap), (cx - 50, cy + 10 + flap), (cx - 20, cy + 8)], void_armor, tex_mode="chitin")
    c.poly_shaded([(cx + 14, cy - 18), (cx + 56, cy - 42 + flap), (cx + 50, cy + 10 + flap), (cx + 20, cy + 8)], void_armor, tex_mode="chitin")

    # Orbiting abyssal sigils
    for k in range(4):
        ang = (math.pi * 0.5 * k) + frame * (0.45 if row == 2 else 0.18)
        ox = cx + math.cos(ang) * 44.0
        oy = cy - 12.0 + math.sin(ang) * 18.0
        c.ellipse(ox, oy, 5.0, 5.0, abyss_flame, em_col=abyss_flame[-1], with_crease_rim=False)

    # Lower void cloak / greaves
    c.poly_shaded([(cx - 22, cy + 14), (cx + 22, cy + 14), (cx + 28, cy + 52), (cx, cy + 56), (cx - 28, cy + 52)], void_armor, tex_mode="scales")

    # Ribbed chestplate & horned bone pauldrons
    c.poly_shaded([(cx - 28, cy - 22), (cx + 28, cy - 22), (cx + 20, cy + 20), (cx - 20, cy + 20)], void_armor, tex_mode="scales")
    c.poly_shaded([(cx - 46, cy - 30), (cx - 18, cy - 34), (cx - 16, cy - 4), (cx - 40, cy - 6)], bone_plate)
    c.poly_shaded([(cx + 18, cy - 34), (cx + 46, cy - 30), (cx + 40, cy - 6), (cx + 16, cy - 4)], bone_plate)

    # Abyssal Crowned Skull + Twin Curved Horns
    c.poly_shaded([(cx - 16, cy - 46), (cx, cy - 54), (cx + 16, cy - 46), (cx + 14, cy - 22), (cx - 14, cy - 22)], bone_plate)
    c.poly_shaded([(cx - 14, cy - 44), (cx - 32, cy - 60), (cx - 24, cy - 34)], void_armor)
    c.poly_shaded([(cx + 14, cy - 44), (cx + 32, cy - 60), (cx + 24, cy - 34)], void_armor)
    eye_col = crimson_em if row in (1, 2) else abyss_flame
    c.ellipse(cx - 5.5, cy - 34.0, 3.5, 2.5, eye_col, em_col=eye_col[-1], with_crease_rim=False)
    c.ellipse(cx + 5.5, cy - 34.0, 3.5, 2.5, eye_col, em_col=eye_col[-1], with_crease_rim=False)

    # Abyssal Heart Core
    c.ellipse(cx, cy - 3.0, 10.0 + (2.0 if row == 2 else 0.0), 10.0 + (2.0 if row == 2 else 0.0), abyss_flame, em_col=abyss_flame[-1], with_crease_rim=False)

    # Twin Void Scythes / Claws
    swing = [-4.0, -14.0, 10.0, 2.0][frame] if row == 1 else 0.0
    c.bezier_limb((cx - 34, cy - 8), (cx - 48, cy + 8), (cx - 40, cy + 28), 7.0, 4.5, void_armor, ribbed=True)
    c.bezier_limb((cx + 34, cy - 8), (cx + 50, cy + 6 + swing), (cx + 46, cy + 28 + swing), 7.5, 5.0, void_armor, ribbed=True)
    c.poly_shaded([(cx + 42, cy - 28 + swing), (cx + 58, cy - 12 + swing), (cx + 54, cy + 16 + swing), (cx + 40, cy + 4 + swing)], crimson_em, em_edge=True)

    return add_outline(c.col), c.em


def draw_aurelion_apice(row: int, frame: int) -> tuple[np.ndarray, np.ndarray]:
    """Aurelion, Guardiao do Apice (Torre R15 Floor 150 Supreme Boss) — Solar Archon Sovereign."""
    c = gab.BossCanvas(128, 128)
    gold_plate = [(96, 68, 18), (156, 114, 34), (218, 174, 62), (255, 224, 128)]
    ivory = [(154, 152, 166), (202, 200, 214), (236, 236, 244), (252, 252, 255)]
    azure_em = [(38, 146, 220), (88, 216, 255), (212, 248, 255)]
    solar_em = [(214, 142, 26), (252, 208, 68), (255, 250, 184)]

    bob = [0.0, -2.0, 0.0, 2.0][frame]
    step_x = [0.0, 3.0, 7.0, 2.0][frame] if row == 1 else ([-2.0, 2.0, -2.0, 2.0][frame] if row == 3 else 0.0)
    cx = 64.0 + step_x
    cy = 70.0 + bob

    # Celestial Astrolabe Ring + Four Luminous Seraph Wings
    wing_span = 48.0 + (4.0 if row == 2 else 0.0)
    c.poly_shaded([(cx - 10, cy - 18), (cx - wing_span, cy - 52), (cx - wing_span + 8, cy - 8), (cx - 16, cy + 2)], gold_plate, em_edge=True)
    c.poly_shaded([(cx + 10, cy - 18), (cx + wing_span, cy - 52), (cx + wing_span - 8, cy - 8), (cx + 16, cy + 2)], gold_plate, em_edge=True)
    c.poly_shaded([(cx - 12, cy - 2), (cx - 46, cy + 2), (cx - 38, cy + 32), (cx - 14, cy + 16)], azure_em, em_edge=True)
    c.poly_shaded([(cx + 12, cy - 2), (cx + 46, cy + 2), (cx + 38, cy + 32), (cx + 14, cy + 16)], azure_em, em_edge=True)

    for k in range(12):
        ang = (2.0 * math.pi * k) / 12.0 + frame * 0.16
        rx = cx + math.cos(ang) * 34.0
        ry = cy - 26.0 + math.sin(ang) * 24.0
        c.ellipse(rx, ry, 3.5, 3.5, solar_em, em_col=solar_em[-1], with_crease_rim=False)

    # Ivory robes & gilded greaves
    c.poly_shaded([(cx - 22, cy + 14), (cx + 22, cy + 14), (cx + 26, cy + 52), (cx - 26, cy + 52)], ivory, tex_mode="chitin")
    c.poly_shaded([(cx - 10, cy + 16), (cx + 10, cy + 16), (cx + 6, cy + 52), (cx - 6, cy + 52)], gold_plate)

    # Sovereign Archon Torso & Winged Pauldrons
    c.poly_shaded([(cx - 26, cy - 22), (cx + 26, cy - 22), (cx + 18, cy + 18), (cx - 18, cy + 18)], ivory, tex_mode="chitin")
    c.poly_shaded([(cx - 38, cy - 28), (cx - 18, cy - 30), (cx - 16, cy - 4), (cx - 36, cy - 8)], gold_plate, tex_mode="scales")
    c.poly_shaded([(cx + 18, cy - 30), (cx + 38, cy - 28), (cx + 36, cy - 8), (cx + 16, cy - 4)], gold_plate, tex_mode="scales")

    # Star-crowned helm
    c.poly_shaded([(cx - 13, cy - 48), (cx, cy - 60), (cx + 13, cy - 48), (cx + 14, cy - 22), (cx - 14, cy - 22)], gold_plate)
    c.poly_shaded([(cx - 9, cy - 35), (cx + 9, cy - 35), (cx + 7, cy - 29), (cx - 7, cy - 29)], azure_em, em_edge=True)

    # Radiant Prism Chest Core
    c.poly_shaded([(cx, cy - 13), (cx + 10, cy - 3), (cx, cy + 7), (cx - 10, cy - 3)], azure_em if row != 2 else solar_em, em_edge=True)

    # Greatsword of Starlight in right hand
    swing = [0.0, -0.35, 0.55, 0.15][frame] if row == 1 else (0.25 if row == 2 else 0.0)
    sx0, sy0 = cx + 34, cy - 26 + math.sin(swing) * 14
    c.bezier_limb((cx + 32, cy - 12), (cx + 40, cy + 6), (sx0, sy0 + 28), 6.0, 5.0, gold_plate, ribbed=True)
    c.poly_shaded([(sx0 - 5, sy0 - 30), (sx0 + 6, sy0 - 34), (sx0 + 8, sy0 + 18), (sx0 - 4, sy0 + 18)], azure_em, em_edge=True)

    return add_outline(c.col), c.em


def export_boss_sheets() -> None:
    specs = [
        ("terro_boss_fosso_r01", draw_vigia_da_fenda),
        ("terro_boss_torre_r01", draw_colosso_de_bronze),
        ("terro_boss_fosso_r15", draw_malakor_abismo),
        ("terro_boss_torre_r15", draw_aurelion_apice),
    ]
    for key, fn in specs:
        sheet = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        em_sheet = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        for row in range(4):
            for fr in range(4):
                col_arr, em_arr = fn(row, fr)
                sheet.paste(Image.fromarray(col_arr, "RGBA"), (fr * 128, row * 128))
                em_sheet.paste(Image.fromarray(em_arr, "RGBA"), (fr * 128, row * 128))
        arr_rgb = np.array(sheet)
        opaque = arr_rgb[arr_rgb[:, :, 3] > 20][:, :3]
        n_colors = len(np.unique(opaque.reshape(-1, 3), axis=0))
        sheet.save(SPRITES_DIR / f"{key}_sheet.png")
        em_sheet.save(SPRITES_DIR / f"{key}_emissive.png")
        print(f"[OK] Generated {key}_sheet.png + _emissive.png (512x512, {n_colors} colors)")


def export_icons() -> None:
    specs = [
        ("icon_terro_fosso_r01.png", [(3, 3, 12, 12, (46, 52, 74)), (5, 5, 10, 10, (66, 208, 246)), (7, 6, 8, 9, (255, 92, 112))]),
        ("icon_terro_torre_r01.png", [(3, 3, 12, 12, (176, 128, 52)), (5, 5, 10, 10, (242, 204, 82)), (6, 6, 9, 9, (96, 224, 255))]),
        ("icon_terro_fosso_r15.png", [(2, 2, 13, 13, (44, 26, 68)), (4, 4, 11, 11, (222, 44, 122)), (6, 6, 9, 9, (255, 220, 248))]),
        ("icon_terro_torre_r15.png", [(2, 2, 13, 13, (218, 174, 62)), (4, 4, 11, 11, (88, 216, 255)), (6, 6, 9, 9, (255, 252, 210))]),
        ("icon_terro_fosso_weapon.png", [(2, 10, 6, 14, (78, 56, 92)), (5, 5, 13, 9, (196, 72, 136)), (10, 2, 14, 6, (255, 168, 218))]),
        ("icon_terro_fosso_armor.png", [(3, 3, 12, 13, (48, 52, 74)), (5, 5, 10, 10, (124, 92, 174)), (6, 6, 9, 8, (98, 224, 248))]),
        ("icon_terro_torre_weapon.png", [(2, 10, 6, 14, (156, 114, 34)), (5, 5, 13, 9, (244, 206, 86)), (10, 2, 14, 6, (164, 244, 255))]),
        ("icon_terro_torre_armor.png", [(3, 3, 12, 13, (178, 142, 62)), (5, 5, 10, 10, (236, 236, 244)), (6, 6, 9, 8, (88, 216, 255))]),
    ]
    for name, boxes in specs:
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for x0, y0, x1, y1, col in boxes:
            d.rectangle([x0, y0, x1, y1], fill=(*col, 255), outline=(18, 14, 24, 255))
        im.save(ICONS_DIR / name)
    print(f"[OK] Generated {len(specs)} 16x16 Terro relic & equipment icons.")


def update_manifest() -> None:
    mpath = ROOT / "assets" / "asset_manifest.json"
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    for key in ("terro_boss_fosso_r01", "terro_boss_torre_r01", "terro_boss_fosso_r15", "terro_boss_torre_r15"):
        manifest[key] = {
            "path": f"res://assets/sprites/{key}_sheet.png",
            "emissive_path": f"res://assets/sprites/{key}_emissive.png",
            "width": 512,
            "height": 512,
            "frame_w": 128,
            "frame_h": 128,
            "hframes": 4,
            "vframes": 4,
            "rows": {"idle": 0, "walk": 0, "attack": 1, "cast": 2, "charge": 2, "hit": 3},
        }
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("[OK] Updated assets/asset_manifest.json with all 4 bespoke Terro boss keys.")


if __name__ == "__main__":
    export_boss_sheets()
    export_icons()
    update_manifest()
