"""
Sprint 2 Task 1 — Fetch real hand-pixeled CC0 / CC-BY / OGA-BY spritesheets:
- Universal LPC Spritesheet Generator (via Playwright + official PNG export download, zero checkerboard)
- OpenGameArt lpc-wolf-animation (wolfsheet5.png, 640x384, CC-BY / OGA-BY)

Outputs:
- res://assets/sprites/vael_sheet.png (256x320, 4x5 of 64x64)
- res://assets/sprites/lyra_sheet.png (256x320, 4x5 of 64x64)
- res://assets/sprites/npc_villager_sheet.png (256x128, 4x2 of 64x64)
- res://assets/sprites/npc_guard_sheet.png (256x128, 4x2 of 64x64)
- res://assets/sprites/soldado_imperial_sheet.png (256x320, 4x5 of 64x64)
- res://assets/sprites/lobo_magitek_sheet.png (256x320, 4x5 of 64x64)
- res://assets/sprites/lobo_magitek_emissive.png (256x320, 4x5 of 64x64)
- res://assets/asset_manifest.json (updated exact dimensions)
- res://ASSETS_CREDITS.md (full attributions)
- tools/qa_screenshots/sprint2_sprites_sheet.png (visual inspection contact sheet)
"""
import json
import urllib.request
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DOWNLOADS = ROOT / "tools" / "downloads"
SPRITES_DIR = ROOT / "assets" / "sprites"
QA_DIR = ROOT / "tools" / "qa_screenshots"
for d in (DOWNLOADS, SPRITES_DIR, QA_DIR):
    d.mkdir(parents=True, exist_ok=True)

LPC_BASE = "https://liberatedpixelcup.github.io/Universal-LPC-Spritesheet-Character-Generator/"
WOLF_URL = "https://opengameart.org/sites/default/files/wolfsheet5.png"

CHARACTERS = [
    {
        "key": "vael",
        "filename": "vael_sheet.png",
        "rows_needed": 5,
        "hash": (
            "sex=male&body=Body_Color_light&head=Human_Male_light&expression=Neutral_light"
            "&hair=Parted_blonde&armour=Plate_steel&shoulders=Pauldrons_steel"
            "&gloves=Gloves_steel&legs=Armour_steel&shoes=Armour_steel"
            "&cape=Solid_maroon&weapon=Longsword_longsword"
        ),
    },
    {
        "key": "lyra",
        "filename": "lyra_sheet.png",
        "rows_needed": 5,
        "hash": (
            "sex=female&body=Body_Color_light&head=Human_Female_light&expression=Neutral_light"
            "&hair=Long_straight_white&dress=Sash_dress_teal&clothes=Robe_teal"
            "&cape=Solid_blue&shoes=Basic_Boots_brown&weapon=Simple_staff_simple"
        ),
    },
    {
        "key": "kael",
        "filename": "kael_sheet.png",
        "rows_needed": 5,
        "hash": (
            "sex=male&body=Body_Color_light&head=Human_Male_light&expression=Neutral_light"
            "&hair=Parted_black&hat=Hood_black&clothes=Longsleeve_black&vest=Vest_charcoal"
            "&legs=Pants_charcoal&shoes=Basic_Boots_black&cape=Solid_black"
            "&weapon=Dagger_dagger"
        ),
    },
    {
        "key": "sera",
        "filename": "sera_sheet.png",
        "rows_needed": 5,
        "hash": (
            "sex=female&body=Body_Color_light&head=Human_Female_light&expression=Neutral_light"
            "&hair=Long_straight_blonde&armour=Plate_brass&shoulders=Pauldrons_brass"
            "&gloves=Gloves_brass&legs=Armour_brass&shoes=Armour_brass"
            "&cape=Solid_maroon&weapon=Simple_staff_simple"
        ),
    },
    {
        "key": "npc_villager",
        "filename": "npc_villager_sheet.png",
        "rows_needed": 2,
        "hash": (
            "sex=male&body=Body_Color_light&head=Human_Male_light&expression=Neutral_light"
            "&hair=Parted_dark_brown&clothes=Longsleeve_brown&vest=Vest_tan"
            "&legs=Pants_charcoal&shoes=Basic_Boots_brown"
        ),
    },
    {
        "key": "npc_guard",
        "filename": "npc_guard_sheet.png",
        "rows_needed": 2,
        "hash": (
            "sex=female&body=Body_Color_light&head=Human_Female_light&expression=Neutral_light"
            "&hair=Long_straight_black&chainmail=Chainmail_steel&jacket=Tabard_blue"
            "&shoulders=Pauldrons_steel&legs=Armour_steel&shoes=Armour_steel"
            "&weapon=Spear_spear"
        ),
    },
    {
        "key": "soldado_imperial",
        "filename": "soldado_imperial_sheet.png",
        "rows_needed": 5,
        "hash": (
            "sex=male&body=Body_Color_light&head=Human_Male_light&expression=Neutral_light"
            "&hat=Legion_iron&armour=Legion_iron&shoulders=Legion_iron"
            "&gloves=Gloves_iron&legs=Legion_skirt_red&shoes=Armour_iron"
            "&cape=Solid_red&weapon=Halberd_halberd"
        ),
    },
    {
        "key": "arqueiro_imperial",
        "filename": "arqueiro_imperial_sheet.png",
        "rows_needed": 5,
        "hash": (
            "sex=male&body=Body_Color_light&head=Human_Male_light&expression=Neutral_light"
            "&hat=Hood_forest&clothes=Longsleeve_forest&vest=Vest_brown"
            "&legs=Pants_charcoal&shoes=Basic_Boots_brown&cape=Solid_green"
            "&weapon=Normal_medium"
        ),
    },
    {
        "key": "mago_sombrio",
        "filename": "mago_sombrio_sheet.png",
        "rows_needed": 5,
        "hash": (
            "sex=male&body=Body_Color_light&head=Human_Male_light&expression=Neutral_light"
            "&hat=Hood_purple&clothes=Longsleeve_purple&jacket=Frock_coat_black"
            "&legs=Pants_black&cape=Solid_black&shoes=Basic_Boots_black"
            "&weapon=Simple_staff_simple"
        ),
    },
    {
        "key": "automato_bronze",
        "filename": "automato_bronze_sheet.png",
        "rows_needed": 5,
        "hash": (
            "sex=male&body=Body_Color_light&head=Human_Male_light&expression=Neutral_light"
            "&hat=Legion_bronze&armour=Plate_brass&shoulders=Pauldrons_brass"
            "&gloves=Gloves_brass&legs=Armour_brass&shoes=Armour_brass"
            "&weapon=Longsword_longsword"
        ),
    },
    {
        "key": "espectro_eter",
        "filename": "espectro_eter_sheet.png",
        "rows_needed": 5,
        "hash": (
            "sex=female&body=Body_Color_light&head=Human_Female_light&expression=Neutral_light"
            "&hat=Hood_blue&dress=Sash_dress_teal&clothes=Longsleeve_blue"
            "&cape=Solid_blue&shoes=Basic_Boots_black"
        ),
    },
]


def crop_cell(im: Image.Image, row: int, col: int, cell_w: int = 64, cell_h: int = 64) -> Image.Image:
    x0, y0 = col * cell_w, row * cell_h
    return im.crop((x0, y0, x0 + cell_w, y0 + cell_h))


def is_empty_cell(cell: Image.Image) -> bool:
    arr = np.array(cell)
    return int(np.sum(arr[:, :, 3] > 20)) < 18


def extract_lpc_compact(full_img: Image.Image, rows_needed: int, key: str) -> Image.Image:
    """
    Universal LPC standard 64x64 grid (top 21 rows, 0..20):
      row 3:  Spellcast East (cols 0..6)
      row 7:  Thrust East (cols 0..7)
      row 11: Walk East (cols 0..8, col 0 = standing pose)
      row 15: Slash East (cols 0..5)
      row 20: Hurt (cols 0..5)
    """
    out = Image.new("RGBA", (256, 64 * rows_needed), (0, 0, 0, 0))

    # Row 0: Idle (clean standing pose col 0; subtle 1px breath via col 0)
    walk_row = 11
    idle_cols = [0, 0, 0, 0]
    for ci, src_c in enumerate(idle_cols):
        cell = crop_cell(full_img, walk_row, src_c)
        if is_empty_cell(cell):
            # Fallback to Walk South (row 10) if row 11 missing
            cell = crop_cell(full_img, 10, src_c)
        out.paste(cell, (ci * 64, 0))

    # Row 1: Walk (4 frames from row 11: [1, 3, 5, 7])
    for ci, src_c in enumerate([1, 3, 5, 7]):
        cell = crop_cell(full_img, walk_row, src_c)
        if is_empty_cell(cell):
            cell = crop_cell(full_img, walk_row, 0)
        out.paste(cell, (ci * 64, 64))

    if rows_needed >= 5:
        # Row 2: Attack — prefer Shoot East (row 19) for archer, else Slash East (row 15) / Thrust East (row 7)
        atk_row = 19 if key == "arqueiro_imperial" else 15
        if is_empty_cell(crop_cell(full_img, atk_row, 2)):
            atk_row = 15
        if is_empty_cell(crop_cell(full_img, atk_row, 2)):
            atk_row = 7
        for ci, src_c in enumerate([0, 2, 4, 5]):
            cell = crop_cell(full_img, atk_row, src_c)
            if is_empty_cell(cell):
                cell = crop_cell(full_img, walk_row, 0)
            out.paste(cell, (ci * 64, 128))

        # Row 3: Cast — Spellcast East (row 3)
        cast_row = 3
        if is_empty_cell(crop_cell(full_img, cast_row, 2)):
            cast_row = walk_row
        for ci, src_c in enumerate([0, 2, 4, 6]):
            cell = crop_cell(full_img, cast_row, src_c)
            if is_empty_cell(cell):
                cell = crop_cell(full_img, walk_row, 0)
            out.paste(cell, (ci * 64, 192))

        # Row 4: Hit — Hurt (row 20)
        hit_row = 20
        for ci, src_c in enumerate([0, 2, 3, 1]):
            cell = crop_cell(full_img, hit_row, src_c)
            if is_empty_cell(cell):
                cell = crop_cell(full_img, walk_row, 0)
            out.paste(cell, (ci * 64, 256))

    # Validate transparency & pixel-art color richness
    arr = np.array(out)
    opaque_pixels = int(np.sum(arr[:, :, 3] > 20))
    transparent_pixels = int(np.sum(arr[:, :, 3] == 0))
    colors = len(out.getcolors(maxcolors=8192) or [])
    print(f"  [{key}] compact={out.size} opaque={opaque_pixels} transparent={transparent_pixels} colors={colors}")
    assert transparent_pixels > 1000, f"{key} missing transparent background!"
    assert colors >= 16, f"{key} has too few colors ({colors})!"
    return out


def fetch_lpc_characters() -> dict[str, str]:
    credits_map: dict[str, str] = {}
    need_fetch = [c for c in CHARACTERS if not (DOWNLOADS / f"lpc_{c['key']}_raw.png").exists()]
    if need_fetch:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(accept_downloads=True)
            page = context.new_page()
            page.set_default_timeout(15000)

            for cfg in need_fetch:
                key = cfg["key"]
                url = f"{LPC_BASE}#{cfg['hash']}"
                print(f"[LPC] Loading {key}: {url}")
                page.goto(url, timeout=15000, wait_until="networkidle")
                page.wait_for_timeout(1200)

                raw_path = DOWNLOADS / f"lpc_{key}_raw.png"
                with page.expect_download(timeout=15000) as dl_info:
                    page.get_by_role("button", name="Spritesheet (PNG)").click()
                dl_info.value.save_as(str(raw_path))

                try:
                    with page.expect_download(timeout=6000) as cr_info:
                        page.get_by_role("button", name="Credits (TXT)").click()
                    cr_path = DOWNLOADS / f"lpc_{key}_credits.txt"
                    cr_info.value.save_as(str(cr_path))
                except Exception:
                    pass

            context.close()
            browser.close()

    for cfg in CHARACTERS:
        key = cfg["key"]
        raw_path = DOWNLOADS / f"lpc_{key}_raw.png"
        cr_path = DOWNLOADS / f"lpc_{key}_credits.txt"
        credits_map[key] = (
            cr_path.read_text(encoding="utf-8", errors="ignore")
            if cr_path.exists()
            else "Universal LPC Spritesheet Generator (CC-BY-SA 3.0 / GPL 3.0 / OGA-BY)"
        )
        full_img = Image.open(raw_path).convert("RGBA")
        compact = extract_lpc_compact(full_img, cfg["rows_needed"], key)
        if key == "espectro_eter":
            compact, em_img = postprocess_espectro_sheet(compact)
            em_img.save(SPRITES_DIR / "espectro_eter_emissive.png")
        elif key == "automato_bronze":
            compact = postprocess_automato_sheet(compact)
        compact.save(SPRITES_DIR / cfg["filename"])
    return credits_map


def postprocess_automato_sheet(sheet: Image.Image) -> Image.Image:
    """Shift automaton armor/visor toward rich metallic bronze-gold."""
    arr = np.array(sheet, dtype=np.float32)
    mask = arr[:, :, 3] > 25
    arr[mask, 0] = np.clip(arr[mask, 0] * 1.12 + 12.0, 0.0, 255.0)
    arr[mask, 1] = np.clip(arr[mask, 1] * 0.94 + 4.0, 0.0, 255.0)
    arr[mask, 2] = np.clip(arr[mask, 2] * 0.68, 0.0, 255.0)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def postprocess_espectro_sheet(sheet: Image.Image) -> tuple[Image.Image, Image.Image]:
    """Give espectro_eter an ethereal spectral cyan-violet sheen and aligned emissive eye/robe mask."""
    arr = np.array(sheet, dtype=np.float32)
    mask = arr[:, :, 3] > 25
    arr[mask, 0] = np.clip(arr[mask, 0] * 0.62 + 35.0, 0.0, 255.0)
    arr[mask, 1] = np.clip(arr[mask, 1] * 0.85 + 55.0, 0.0, 255.0)
    arr[mask, 2] = np.clip(arr[mask, 2] * 1.15 + 75.0, 0.0, 255.0)
    out_sheet = Image.fromarray(arr.astype(np.uint8), "RGBA")

    em = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
    ed = ImageDraw.Draw(em)
    for r in range(5):
        for c in range(4):
            sub = arr[r * 64:(r + 1) * 64, c * 64:(c + 1) * 64]
            ys, xs = np.where(sub[:, :, 3] > 25)
            if len(xs) > 0:
                x0, x1 = int(xs.min()), int(xs.max())
                y0, y1 = int(ys.min()), int(ys.max())
                ex = c * 64 + int((x0 + x1) * 0.55)
                ey = r * 64 + y0 + max(8, (y1 - y0) // 5)
                ed.rectangle([ex, ey, ex + 2, ey + 1], fill=(120, 235, 255, 255))
                cx = c * 64 + int((x0 + x1) * 0.50)
                cy = r * 64 + y0 + int((y1 - y0) * 0.48)
                ed.rectangle([cx - 2, cy, cx + 2, cy + 4], fill=(140, 120, 255, 190))
    return out_sheet, em


def process_wolf_sheet() -> None:
    """
    Download real hand-pixeled wolfsheet5.png from OpenGameArt (640x384, 32 colors).
    Right-side blocks (x >= 320) contain East-facing wolf animations in 64x32 cells!
    Let's inspect each 64x32 cell in x=320..640, pick walk/run/bite/hurt rows,
    place cleanly centered at bottom of 64x64 cells, apply subtle Magitek steel-blue sheen,
    and build aligned lobo_magitek_emissive.png (glowing red eyes & cyan chest vent).
    """
    raw_wolf = DOWNLOADS / "wolfsheet5.png"
    req = urllib.request.Request(WOLF_URL, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=15).read()
    raw_wolf.write_bytes(data)

    wim = Image.open(raw_wolf).convert("RGBA")
    arr = np.array(wim)
    # Inspect rows of 64x32 on right half (cols 5..9 -> x=320..640)
    non_empty_rows = []
    for r in range(wim.height // 32):
        cells = []
        for c in range(5, 10):
            cell = arr[r * 32:(r + 1) * 32, c * 64:(c + 1) * 64]
            if np.sum(cell[:, :, 3] > 20) > 25:
                cells.append((r, c))
        if cells:
            non_empty_rows.append((r, [c for _, c in cells]))
    print("[WOLF] Right-half non-empty 64x32 rows:", non_empty_rows)

    # wolfsheet5.png layout (64x32 cells on right half x=320..640):
    # Check each row's frames; typically:
    # row 0..1: walk/idle East; row 2..5: run/attack East; row 6..9: bite/howl/hurt
    def grab_64x32(r: int, c: int) -> Image.Image:
        sub = wim.crop((c * 64, r * 32, (c + 1) * 64, (r + 1) * 32))
        s_arr = np.array(sub)
        ys, xs = np.where(s_arr[:, :, 3] > 20)
        frame = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        if len(xs) == 0:
            return frame
        # Align feet to y=60 in 64x64 cell
        bbox_h = int(ys.max()) - int(ys.min()) + 1
        cropped = sub.crop((0, int(ys.min()), 64, int(ys.max()) + 1))
        # Slightly scale 1.25x nearest? Keep 1:1 native pixel crispness (64px wide wolf)!
        paste_y = 60 - bbox_h
        frame.paste(cropped, (0, max(0, paste_y)))
        return frame

    # Pick rows dynamically from non_empty_rows with >= 4 frames
    full_rows = [r for r, cols in non_empty_rows if len(cols) >= 4]
    r_idle = full_rows[0] if len(full_rows) > 0 else 0
    r_walk = full_rows[1] if len(full_rows) > 1 else r_idle
    r_atk = full_rows[2] if len(full_rows) > 2 else r_walk
    r_cast = full_rows[3] if len(full_rows) > 3 else r_atk
    r_hit = full_rows[-1] if len(full_rows) > 4 else r_atk

    rows_dict = dict(non_empty_rows)
    cols_idle = rows_dict[r_idle]
    cols_walk = rows_dict[r_walk]
    cols_atk = rows_dict[r_atk]
    cols_cast = rows_dict[r_cast]
    cols_hit = rows_dict[r_hit]

    row_specs = [
        (r_idle, [cols_idle[0], cols_idle[0], cols_idle[min(1, len(cols_idle)-1)], cols_idle[0]]),
        (r_walk, [cols_walk[i % len(cols_walk)] for i in range(4)]),
        (r_atk, [cols_atk[i % len(cols_atk)] for i in range(4)]),
        (r_cast, [cols_cast[i % len(cols_cast)] for i in range(4)]),
        (r_hit, [cols_hit[i % len(cols_hit)] for i in range(4)]),
    ]

    sheet = Image.new("RGBA", (256, 320), (0, 0, 0, 0))
    emissive = Image.new("RGBA", (256, 320), (0, 0, 0, 0))

    for out_r, (src_r, src_cols) in enumerate(row_specs):
        for out_c, src_c in enumerate(src_cols):
            fr = grab_64x32(src_r, src_c)
            # Subtle cool Magitek steel-blue shading tint on wolf fur
            f_arr = np.array(fr, dtype=np.float32)
            mask = f_arr[:, :, 3] > 20
            f_arr[mask, 0] *= 0.86
            f_arr[mask, 1] *= 0.92
            f_arr[mask, 2] = np.minimum(255.0, f_arr[mask, 2] * 1.12)
            fr_tinted = Image.fromarray(f_arr.clip(0, 255).astype(np.uint8), "RGBA")

            # Compute head/eye & chest-core emissive pixels from sprite silhouette
            em_fr = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            ys, xs = np.where(mask)
            if len(xs) > 0:
                x_min, x_max = int(xs.min()), int(xs.max())
                y_min, y_max = int(ys.min()), int(ys.max())
                # Wolf faces right -> crisp 2x1 eye on upper-right snout & 2x1 cyan chest vent
                eye_x = x_max - max(6, (x_max - x_min) // 5)
                eye_y = y_min + max(5, (y_max - y_min) // 3)
                core_x = x_min + int((x_max - x_min) * 0.62)
                core_y = y_min + int((y_max - y_min) * 0.46)
                ed = ImageDraw.Draw(em_fr)
                ed.rectangle([eye_x, eye_y, eye_x + 1, eye_y], fill=(255, 75, 35, 255))
                ed.rectangle([core_x, core_y, core_x + 1, core_y], fill=(70, 230, 255, 255))
                fd = ImageDraw.Draw(fr_tinted)
                fd.rectangle([eye_x, eye_y, eye_x + 1, eye_y], fill=(255, 85, 40, 255))
                fd.rectangle([core_x, core_y, core_x + 1, core_y], fill=(75, 230, 255, 255))

            sheet.paste(fr_tinted, (out_c * 64, out_r * 64))
            emissive.paste(em_fr, (out_c * 64, out_r * 64))

    sheet.save(SPRITES_DIR / "lobo_magitek_sheet.png")
    emissive.save(SPRITES_DIR / "lobo_magitek_emissive.png")
    colors = len(sheet.getcolors(maxcolors=8192) or [])
    print(f"  [lobo_magitek] size={sheet.size} colors={colors}")
    assert colors >= 16


def update_manifest() -> None:
    manifest_path = ROOT / "assets" / "asset_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    for key, fname, vf in [
        ("vael", "vael_sheet.png", 5),
        ("lyra", "lyra_sheet.png", 5),
        ("kael", "kael_sheet.png", 5),
        ("sera", "sera_sheet.png", 5),
        ("npc_villager", "npc_villager_sheet.png", 2),
        ("npc_guard", "npc_guard_sheet.png", 2),
        ("soldado_imperial", "soldado_imperial_sheet.png", 5),
        ("arqueiro_imperial", "arqueiro_imperial_sheet.png", 5),
        ("mago_sombrio", "mago_sombrio_sheet.png", 5),
        ("automato_bronze", "automato_bronze_sheet.png", 5),
        ("espectro_eter", "espectro_eter_sheet.png", 5),
    ]:
        rows = {"idle": 0, "walk": 1}
        if vf == 5:
            rows.update({"attack": 2, "cast": 3, "hit": 4})
        entry = {
            "path": f"res://assets/sprites/{fname}",
            "width": 256,
            "height": 64 * vf,
            "frame_w": 64,
            "frame_h": 64,
            "hframes": 4,
            "vframes": vf,
            "rows": rows,
        }
        if key == "espectro_eter":
            entry["emissive_path"] = "res://assets/sprites/espectro_eter_emissive.png"
        manifest[key] = entry

    manifest["lobo_magitek"] = {
        "path": "res://assets/sprites/lobo_magitek_sheet.png",
        "emissive_path": "res://assets/sprites/lobo_magitek_emissive.png",
        "width": 256,
        "height": 320,
        "frame_w": 64,
        "frame_h": 64,
        "hframes": 4,
        "vframes": 5,
        "rows": {"idle": 0, "walk": 1, "attack": 2, "cast": 3, "hit": 4},
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("[OK] Updated res://assets/asset_manifest.json (preserved existing entries)")


def build_sprint5_preview() -> None:
    keys = ["arqueiro_imperial", "mago_sombrio", "automato_bronze", "espectro_eter"]
    cell_scale = 2
    row_h = 64 * cell_scale + 26
    w = 256 * cell_scale + 220
    h = row_h * len(keys) + 20
    prev = Image.new("RGBA", (w, h), (20, 24, 34, 255))
    d = ImageDraw.Draw(prev)
    for idx, key in enumerate(keys):
        y = 12 + idx * row_h
        im = Image.open(SPRITES_DIR / f"{key}_sheet.png").convert("RGBA")
        # 2 idle + 2 attack frames
        idle_part = im.crop((0, 0, 128, 64))
        atk_part = im.crop((64, 128, 192, 192))
        strip = Image.new("RGBA", (256, 64), (0, 0, 0, 0))
        strip.paste(idle_part, (0, 0))
        strip.paste(atk_part, (128, 0))
        zoomed = strip.resize((256 * cell_scale, 64 * cell_scale), Image.Resampling.NEAREST)
        prev.paste(zoomed, (200, y), zoomed)
        d.text((16, y + 48), f"{key}\n(idle + attack)", fill=(230, 200, 120, 255))
        d.line([(12, y + row_h - 6), (w - 12, y + row_h - 6)], fill=(60, 64, 82, 255))
    out_path = QA_DIR / "sprint5_new_enemies_preview.png"
    prev.save(out_path)
    print(f"[OK] Saved Sprint 5 enemy preview {out_path}")


def build_sprites_preview() -> None:
    # 2x-zoom visual preview showing 4 frames of each sprite + wolf emissive
    keys = ["vael", "lyra", "npc_villager", "npc_guard", "soldado_imperial", "lobo_magitek"]
    cell_scale = 2
    row_h = 64 * cell_scale + 26
    w = 256 * cell_scale + 220
    h = row_h * len(keys) + 20
    prev = Image.new("RGBA", (w, h), (22, 24, 34, 255))
    d = ImageDraw.Draw(prev)

    for idx, key in enumerate(keys):
        y = 12 + idx * row_h
        fname = f"{key}_sheet.png"
        im = Image.open(SPRITES_DIR / fname).convert("RGBA")
        # Take row 0 (idle) & row 2 (attack) if available -> side-by-side 4 frames
        row_strip = im.crop((0, 0, 256, 64))
        zoomed = row_strip.resize((256 * cell_scale, 64 * cell_scale), Image.Resampling.NEAREST)
        prev.paste(zoomed, (200, y), zoomed)
        d.text((16, y + 48), f"{key}\n(idle 4f)", fill=(230, 200, 120, 255))
        if im.height >= 192:
            atk_fr = im.crop((128, 128, 192, 192)).resize((64 * cell_scale, 64 * cell_scale), Image.Resampling.NEAREST)
            # Draw attack sample overlapping right? Better widen canvas slightly -> paste at x=200 + 512? Let's keep clean
        d.line([(12, y + row_h - 6), (w - 12, y + row_h - 6)], fill=(60, 64, 82, 255))

    out_path = QA_DIR / "sprint2_sprites_sheet.png"
    prev.save(out_path)
    print(f"[OK] Saved visual preview {out_path}")


def build_sprint8_preview() -> None:
    keys = ["vael", "lyra", "kael", "sera"]
    cell_scale = 2
    row_h = 64 * cell_scale + 22
    w = 256 * cell_scale + 200
    h = row_h * len(keys) + 20
    prev = Image.new("RGBA", (w, h), (18, 22, 32, 255))
    d = ImageDraw.Draw(prev)
    for idx, key in enumerate(keys):
        y = 12 + idx * row_h
        im = Image.open(SPRITES_DIR / f"{key}_sheet.png").convert("RGBA")
        idle_fr = im.crop((0, 0, 64, 64))
        walk_fr = im.crop((64, 64, 128, 128))
        atk_fr = im.crop((64, 128, 128, 192))
        cast_fr = im.crop((128, 192, 192, 256))
        strip = Image.new("RGBA", (256, 64), (0, 0, 0, 0))
        strip.paste(idle_fr, (0, 0))
        strip.paste(walk_fr, (64, 0))
        strip.paste(atk_fr, (128, 0))
        strip.paste(cast_fr, (192, 0))
        zoomed = strip.resize((256 * cell_scale, 64 * cell_scale), Image.Resampling.NEAREST)
        prev.paste(zoomed, (184, y), zoomed)
        d.text((16, y + 48), f"{key}\n(idle/walk/atk/cast)", fill=(230, 200, 120, 255))
        d.line([(12, y + row_h - 6), (w - 12, y + row_h - 6)], fill=(60, 64, 82, 255))
    out_path = QA_DIR / "sprint8_heroes_preview.png"
    prev.save(out_path)
    print(f"[OK] Saved Sprint 8 heroes preview {out_path}")


def write_credits(lpc_credits: dict[str, str]) -> None:
    lines = [
        "# ASSETS CREDITS (Open-Source / CC0 / CC-BY / OGA-BY)",
        "",
        "## Spritesheets Pixel Art Reais",
        "- **Vael, Lyra, Kael, Sera, Mercador Alden, Guarda Mirelle, Soldado Imperial, Arqueiro Imperial, Mago Sombrio, Autômato de Bronze, Espectro do Éter:** Gerados via [Universal LPC Spritesheet Character Generator](https://liberatedpixelcup.github.io/Universal-LPC-Spritesheet-Character-Generator/) — Autores diversos do projeto Liberated Pixel Cup (licenças `CC-BY-SA 3.0` / `GPL 3.0` / `OGA-BY` / `CC0`). Detalhes completos por camada salvos em `tools/downloads/lpc_*_credits.txt`.",
        "- **Lobo Mecânico Magitek (`wolfsheet5.png`):** [OpenGameArt — LPC Wolf Animation](https://opengameart.org/content/lpc-wolf-animation) — Autores: `William.Thompsonj` & `Stephen \"Redshrike\" Challener` | Licença: `CC-BY 3.0` / `OGA-BY 3.0`.",
        "- **Colosso Magitek MK-IV & 7 Chefes/Inimigos do Coliseu (`CC0 1.0`):** Spritesheets e retratos pixel art originais gerados via `tools/generate_boss_sprite.py` e `tools/generate_arena_bosses.py`.",
        "- **Retratos de Personagens (`res://assets/ui/portraits/`, `CC0 1.0`):** 10 retratos 96x96 em pixel art gerados via `tools/generate_portraits.py`.",
        "",
        "## Modelos 3D Diorama, Texturas PBR, Ícones, Música & SFX (`CC0 1.0`)",
        "- **Modelos 3D Arquitetônicos (`res://assets/models/*.glb`, `interiors/*.glb`, `ruins/*.glb`, `colosseum/*.glb`):** Modelados no Blender 5.3 via `tools/generate_world_models.py`, `tools/generate_interior_models.py`, `tools/generate_ruins_models.py`, `tools/generate_save_crystal.py` e `tools/generate_colosseum_models.py`.",
        "- **Texturas Pixel Art + Mapas PBR Sobel & Decals (`res://assets/textures/`):** Gerados via `tools/process_assets.py` e `tools/upgrade_hd2d_textures.py`.",
        "- **Ícones `16x16` (`res://assets/icons/`) & Áudios 16-bit WAV (`res://assets/audio/`):** Gerados via `tools/process_assets.py` e `tools/generate_music.py`.",
    ]
    (ROOT / "ASSETS_CREDITS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("[OK] Updated res://ASSETS_CREDITS.md")


if __name__ == "__main__":
    lpc_cr = fetch_lpc_characters()
    process_wolf_sheet()
    update_manifest()
    build_sprites_preview()
    build_sprint5_preview()
    build_sprint8_preview()
    write_credits(lpc_cr)
