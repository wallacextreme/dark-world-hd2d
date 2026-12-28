"""Technical Auditor, Bestiary/VFX Mapper, and Contact Sheet Generator.

Reads:
  - references/cc0_asset_hunt/hunt_cache.json
  - docs/enemies/enemy_master_catalog.json
  - resources/enemies/*.tres (count cross-check)
  - scenes/vfx/VFXController.gd & scenes/battle/EnemyVFXLibrary.gd

Writes strictly inside references/cc0_asset_hunt/:
  - CATALOGO_CC0.md
  - cc0_manifest.json
  - rejected_log.json
  - sheets/sheet_top_monsters_bosses.png
  - sheets/sheet_top_vfx_spells.png
  - sheets/sheet_downloaded_sprites_sample.png
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
HUNT_DIR = ROOT / "references" / "cc0_asset_hunt"
CACHE_PATH = HUNT_DIR / "hunt_cache.json"
SHEETS_DIR = HUNT_DIR / "sheets"
CATALOG_MD_PATH = HUNT_DIR / "CATALOGO_CC0.md"
MANIFEST_PATH = HUNT_DIR / "cc0_manifest.json"
REJECTED_PATH = HUNT_DIR / "rejected_log.json"

ENEMY_CATALOG_PATH = ROOT / "docs" / "enemies" / "enemy_master_catalog.json"
ENEMIES_TRES_DIR = ROOT / "resources" / "enemies"
VFX_CTRL_PATH = ROOT / "scenes" / "vfx" / "VFXController.gd"
ENEMY_VFX_PATH = ROOT / "scenes" / "battle" / "EnemyVFXLibrary.gd"

COMMON_FRAME_SIZES = [256, 192, 160, 128, 96, 80, 64, 48, 32, 24, 16]

APPROVED_LICENSES = {"CC0", "OGA-BY 4.0", "OGA-BY 3.0", "CC-BY 4.0", "CC-BY 3.0"}

FONT_CANDIDATES = [
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/consola.ttf",
]
MONO_FONT_CANDIDATES = [
    "C:/Windows/Fonts/consola.ttf",
    "C:/Windows/Fonts/lucon.ttf",
]


def load_font(size: int, mono: bool = False) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    candidates = MONO_FONT_CANDIDATES if mono else FONT_CANDIDATES
    for fp in candidates:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def truncate_text(draw: ImageDraw.ImageDraw, text: str, font: Any, max_width: int) -> str:
    if not text:
        return ""
    if draw.textlength(text, font=font) <= max_width:
        return text
    s = text
    while len(s) > 3 and draw.textlength(s + "...", font=font) > max_width:
        s = s[:-1]
    return (s + "...") if len(s) < len(text) else text


def draw_checkerboard(img: Image.Image, box: tuple[int, int, int, int], tile: int = 8) -> None:
    x0, y0, x1, y1 = box
    w = max(1, x1 - x0)
    h = max(1, y1 - y0)
    c1 = np.array([28, 32, 44, 255], dtype=np.uint8)
    c2 = np.array([38, 44, 59, 255], dtype=np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    mask = ((xx // tile) + (yy // tile)) % 2 == 0
    arr = np.where(mask[..., None], c1, c2)
    tile_img = Image.fromarray(arr, mode="RGBA")
    img.paste(tile_img, (x0, y0))


def load_game_data() -> tuple[list[dict[str, Any]], int, dict[str, str]]:
    enemies: list[dict[str, Any]] = []
    if ENEMY_CATALOG_PATH.exists():
        data = json.loads(ENEMY_CATALOG_PATH.read_text(encoding="utf-8"))
        enemies = data.get("enemies", [])
    tres_count = len(list(ENEMIES_TRES_DIR.glob("*.tres"))) if ENEMIES_TRES_DIR.exists() else 0

    vfx_presets: dict[str, str] = {}
    if ENEMY_VFX_PATH.exists():
        txt = ENEMY_VFX_PATH.read_text(encoding="utf-8")
        for m in re.finditer(r'"(fx_[a-z0-9_]+)"\s*:\s*\{[^}]*"title"\s*:\s*"([^"]+)"', txt, re.S):
            vfx_presets[m.group(1)] = m.group(2)
    if VFX_CTRL_PATH.exists():
        txt = VFX_CTRL_PATH.read_text(encoding="utf-8")
        for m in re.finditer(r'"((?:fx|spell|latent|break)_[a-z0-9_]+)"\s*:\s*\{', txt):
            vfx_presets.setdefault(m.group(1), m.group(1))
    return enemies, tres_count, vfx_presets


def _find_contiguous_runs(occupied: np.ndarray, min_gap: int = 1) -> list[tuple[int, int]]:
    runs: list[tuple[int, int]] = []
    in_run = False
    start = 0
    empty_streak = 0
    for i, val in enumerate(occupied):
        if val:
            if not in_run:
                in_run = True
                start = i
            empty_streak = 0
        else:
            if in_run:
                empty_streak += 1
                if empty_streak >= min_gap:
                    runs.append((start, i - empty_streak + 1))
                    in_run = False
    if in_run:
        runs.append((start, len(occupied)))
    return runs


def inspect_image(path: Path) -> dict[str, Any] | None:
    """Analyze resolution, alpha channel, estimated frame size/count, and pixel-art crispness."""
    try:
        with Image.open(path) as im:
            orig_format = (im.format or path.suffix.lstrip(".")).upper()
            orig_mode = im.mode
            rgba = im.convert("RGBA")
            w, h = rgba.size
            arr = np.asarray(rgba)
    except Exception:
        return None

    alpha = arr[..., 3]
    transparent_ratio = float((alpha < 16).mean())
    semi_alpha_ratio = float(((alpha >= 16) & (alpha <= 240)).mean())
    has_real_alpha = orig_mode in ("RGBA", "LA", "PA", "P") and (0.01 < transparent_ratio < 0.995)
    # Sometimes P mode has no transparency -> check transparent_ratio
    if transparent_ratio <= 0.01:
        has_real_alpha = False

    opaque_mask = alpha > 128
    unique_colors = 0
    if opaque_mask.any():
        rgb_opaque = arr[..., :3][opaque_mask]
        if len(rgb_opaque) > 250000:
            step = max(1, len(rgb_opaque) // 250000)
            rgb_opaque = rgb_opaque[::step]
        packed = (
            (rgb_opaque[:, 0].astype(np.uint32) << 16)
            | (rgb_opaque[:, 1].astype(np.uint32) << 8)
            | rgb_opaque[:, 2].astype(np.uint32)
        )
        unique_colors = int(np.unique(packed).size)

    # Estimate frame size & count
    est_fw, est_fh, est_frames = w, h, 1

    # 1. Check clean uniform grid divisors
    div_w = [d for d in COMMON_FRAME_SIZES if w >= d and w % d == 0]
    div_h = [d for d in COMMON_FRAME_SIZES if h >= d and h % d == 0]

    # 2. If alpha exists, inspect non-empty alpha runs for true cell separation
    alpha_runs_w = 0
    alpha_runs_h = 0
    if has_real_alpha and max(w, h) <= 4096:
        occ_x = (alpha > 16).any(axis=0)
        occ_y = (alpha > 16).any(axis=1)
        x_runs = _find_contiguous_runs(occ_x, min_gap=2)
        y_runs = _find_contiguous_runs(occ_y, min_gap=2)
        if x_runs and y_runs:
            alpha_runs_w = int(np.median([b - a for a, b in x_runs]))
            alpha_runs_h = int(np.median([b - a for a, b in y_runs]))

    if (w > 128 or h > 128) and div_w and div_h:
        # Pick divisor closest to alpha_runs or standard RPG size (64/96/128)
        target_w = alpha_runs_w if alpha_runs_w >= 16 else 64
        target_h = alpha_runs_h if alpha_runs_h >= 16 else 64
        est_fw = min(div_w, key=lambda d: abs(d - target_w))
        est_fh = min(div_h, key=lambda d: abs(d - target_h))
        cols = max(1, w // est_fw)
        rows = max(1, h // est_fh)
        if has_real_alpha:
            non_empty = 0
            for r in range(rows):
                for c in range(cols):
                    cell = alpha[r * est_fh:(r + 1) * est_fh, c * est_fw:(c + 1) * est_fw]
                    if (cell > 16).any():
                        non_empty += 1
            est_frames = max(1, non_empty)
        else:
            est_frames = cols * rows
    elif has_real_alpha and alpha_runs_w >= 16 and alpha_runs_h >= 16 and (w > alpha_runs_w * 1.6 or h > alpha_runs_h * 1.6):
        # Irregular sheet with clear alpha gaps
        occ_x = (alpha > 16).any(axis=0)
        occ_y = (alpha > 16).any(axis=1)
        x_runs = _find_contiguous_runs(occ_x, min_gap=2)
        y_runs = _find_contiguous_runs(occ_y, min_gap=2)
        est_fw = max(b - a for a, b in x_runs)
        est_fh = max(b - a for a, b in y_runs)
        est_frames = max(1, len(x_runs) * len(y_runs))

    is_jpeg_risk = orig_format in ("JPEG", "JPG") or path.suffix.lower() in (".jpg", ".jpeg")
    if unique_colors <= 160 and semi_alpha_ratio < 0.12 and not is_jpeg_risk:
        style_type = "crisp_pixel"
    elif has_real_alpha and semi_alpha_ratio >= 0.12:
        style_type = "soft_alpha_fx"
    else:
        style_type = "high_color_or_opaque"

    return {
        "path": str(path.relative_to(ROOT)).replace("\\", "/"),
        "filename": path.name,
        "width": w,
        "height": h,
        "format": orig_format,
        "mode": orig_mode,
        "has_real_alpha": has_real_alpha,
        "transparent_ratio": round(transparent_ratio, 3),
        "semi_alpha_ratio": round(semi_alpha_ratio, 3),
        "unique_colors": unique_colors,
        "est_frame_w": est_fw,
        "est_frame_h": est_fh,
        "est_frames": est_frames,
        "is_jpeg_risk": is_jpeg_risk,
        "style_type": style_type,
    }


def has_kw(blob: str, keys: tuple[str, ...] | list[str]) -> bool:
    """Match keywords with word boundaries so short tokens like 'ice' never match 'license'."""
    for k in keys:
        if " " in k:
            if k in blob:
                return True
        else:
            if re.search(rf"\b{re.escape(k)}\b", blob):
                return True
    return False


def count_kw(blob: str, keys: tuple[str, ...] | list[str]) -> int:
    hits = 0
    for k in keys:
        if " " in k:
            if k in blob:
                hits += 1
        elif re.search(rf"\b{re.escape(k)}\b", blob):
            hits += 1
    return hits


def detect_anim_states_and_tags(pack: dict[str, Any], image_infos: list[dict[str, Any]]) -> tuple[list[str], list[str]]:
    blob = " ".join(
        [
            pack.get("title", ""),
            pack.get("description", ""),
            " ".join(pack.get("tags", [])),
            " ".join(inf["filename"] for inf in image_infos),
            " ".join(f.get("name", "") for f in pack.get("files", [])),
        ]
    ).lower()

    states = []
    state_map = {
        "idle": ("idle", "stand", "breath"),
        "walk": ("walk", "run", "move", "fly", "glide"),
        "attack": ("attack", "slash", "strike", "cast", "shoot", "bite", "claw", "swing"),
        "hit": ("hit", "hurt", "damage", "pain"),
        "death": ("death", "die", "dead", "ko", "collapse"),
        "charge": ("charge", "windup", "ready", "power"),
    }
    for st, keys in state_map.items():
        if any(re.search(rf"\b{k}", blob) for k in keys):
            states.append(st)

    vfx_kinds = []
    vfx_map = {
        "fire": ("fire", "flame", "magma", "inferno", "burn", "fireball", "flames"),
        "ice": ("ice", "frost", "glacial", "snow", "freeze"),
        "lightning": ("lightning", "thunder", "volt", "shock", "electric", "electricity", "spark", "plasma"),
        "slash": ("slash", "claw", "sword", "cut", "cleave", "hit"),
        "explosion": ("explosion", "explosions", "blast", "nova", "boom", "burst", "impact"),
        "shadow": ("shadow", "dark", "curse", "void", "abyss", "corrupt", "rift"),
        "holy": ("holy", "celestial", "solar", "light", "radiant", "heal", "cure"),
        "arcane": ("arcane", "magic", "spell", "spells", "rune", "aether", "beam", "orb", "portal", "cosmic"),
        "poison": ("poison", "venom", "toxic", "spore", "acid", "splat"),
        "smoke": ("smoke", "dust", "cloud", "puff", "particle", "particles", "vortex", "wind"),
    }
    for vk, keys in vfx_map.items():
        if has_kw(blob, keys):
            vfx_kinds.append(vk)

    return states, vfx_kinds


def aggregate_pack_tech(pack: dict[str, Any]) -> dict[str, Any]:
    """Inspect all downloaded sprite PNGs (or preview fallback) for a pack."""
    all_candidates: list[Path] = []
    for rel in pack.get("extracted_files", []) + pack.get("downloaded_files", []):
        p = ROOT / rel
        if p.exists() and p.suffix.lower() in (".png", ".gif", ".webp", ".jpg", ".jpeg"):
            all_candidates.append(p)

    has_transparent_dir = any("png (transparent)" in str(p).lower() for p in all_candidates)
    has_png = any(p.suffix.lower() == ".png" for p in all_candidates)
    has_individual_sprites = any(
        not any(tag in p.name.lower() for tag in ("sample", "preview", "tilemap", "tilesheet"))
        and p.suffix.lower() == ".png"
        for p in all_candidates
    )

    img_paths: list[Path] = []
    for p in all_candidates:
        nl = p.name.lower()
        pl = str(p).lower()
        if has_transparent_dir and "black background" in pl:
            continue
        if has_png and p.suffix.lower() == ".gif":
            continue
        if len(all_candidates) > 1 and (nl.startswith("sample") or nl.startswith("preview") or "preview" in nl):
            continue
        if has_individual_sprites and ("tilemap" in nl or "tilesheet" in nl):
            continue
        img_paths.append(p)

    if not img_paths:
        img_paths = all_candidates

    # Cap inspection at 40 images per pack for speed
    img_paths = img_paths[:40]
    inspected: list[dict[str, Any]] = []
    for p in img_paths:
        inf = inspect_image(p)
        if inf:
            inspected.append(inf)

    has_local_sprites = len(inspected) > 0
    preview_info = None
    if pack.get("preview_local"):
        pp = ROOT / pack["preview_local"]
        if pp.exists():
            preview_info = inspect_image(pp)

    states, vfx_kinds = detect_anim_states_and_tags(pack, inspected)

    if inspected:
        # Check if pack consists of multiple individual frame PNGs (single frame each) vs spritesheets
        single_frame_files = [inf for inf in inspected if inf["est_frames"] == 1 and 16 <= inf["width"] <= 256 and 16 <= inf["height"] <= 256]
        sheets = [inf for inf in inspected if inf["est_frames"] >= 2]

        if sheets:
            rep = max(sheets, key=lambda x: (x["has_real_alpha"], x["est_frames"], x["est_frame_w"]))
            frame_w, frame_h = rep["est_frame_w"], rep["est_frame_h"]
            total_frames = sum(x["est_frames"] for x in inspected)
        else:
            # Individual frames (like Kenney particle pack or frame-by-frame exports)
            rep = max(single_frame_files or inspected, key=lambda x: (x["has_real_alpha"], 48 <= x["width"] <= 256, -abs(x["width"] - 96)))
            frame_w, frame_h = rep["est_frame_w"], rep["est_frame_h"]
            total_frames = len(inspected)

        alpha_ok_count = sum(1 for x in inspected if x["has_real_alpha"])
        alpha_ratio_of_files = round(alpha_ok_count / max(1, len(inspected)), 3)
        has_real_alpha = alpha_ok_count > 0
        has_mixed_or_chroma_bg = has_local_sprites and (alpha_ratio_of_files < 0.5)
        any_jpeg_only = all(x["is_jpeg_risk"] for x in inspected)
        avg_colors = int(np.median([x["unique_colors"] for x in inspected]))
        crisp_count = sum(1 for x in inspected if x["style_type"] == "crisp_pixel")
        style_type = "crisp_pixel" if crisp_count >= max(1, len(inspected) // 2) else rep["style_type"]
        best_sample = rep
        # Prioritize alpha-clean samples first for inspection sheet
        sorted_samples = sorted(inspected, key=lambda x: (not x["has_real_alpha"], x["is_jpeg_risk"]))
    elif preview_info:
        frame_w = preview_info["est_frame_w"]
        frame_h = preview_info["est_frame_h"]
        total_frames = preview_info["est_frames"]
        has_real_alpha = preview_info["has_real_alpha"]
        alpha_ratio_of_files = 1.0 if has_real_alpha else 0.0
        has_mixed_or_chroma_bg = False
        any_jpeg_only = preview_info["is_jpeg_risk"]
        avg_colors = preview_info["unique_colors"]
        style_type = preview_info["style_type"]
        best_sample = preview_info
        sorted_samples = []
    else:
        frame_w, frame_h, total_frames = 0, 0, 0
        has_real_alpha = False
        alpha_ratio_of_files = 0.0
        has_mixed_or_chroma_bg = False
        any_jpeg_only = False
        avg_colors = 0
        style_type = "unknown"
        best_sample = None
        sorted_samples = []

    return {
        "has_local_sprites": has_local_sprites,
        "local_image_count": len(inspected),
        "frame_w": frame_w,
        "frame_h": frame_h,
        "est_total_frames": total_frames,
        "has_real_alpha": has_real_alpha,
        "alpha_ratio_of_files": alpha_ratio_of_files,
        "has_mixed_or_chroma_bg": has_mixed_or_chroma_bg,
        "any_jpeg_only": any_jpeg_only,
        "median_unique_colors": avg_colors,
        "style_type": style_type,
        "anim_states": states,
        "vfx_kinds": vfx_kinds,
        "best_sample": best_sample,
        "inspected_samples": sorted_samples[:6],
    }


def score_and_filter_pack(pack: dict[str, Any], tech: dict[str, Any]) -> dict[str, Any]:
    """Compute Dark World HD-2D adherence score (0-10) and apply hard rejection filters."""
    lic = pack.get("license", "")
    title = pack.get("title", "")
    tl = title.lower()
    desc = pack.get("description", "")
    tags = " ".join(pack.get("tags", []))
    blob = f"{title} {desc} {tags}".lower()
    cat = pack.get("category", "monsters_bosses")

    # 1. Hard license check
    if lic not in APPROVED_LICENSES:
        return {"approved": False, "reason": f"unapproved_license ({lic})", "score": 0.0, "tier": "REJECTED"}

    # 2. Hard off-topic noise filter
    if cat == "monsters_bosses":
        if any(w in tl for w in (
            "parallax", "background", "wallpaper", "font", "ui pack", "button",
            "healthbar", "cursor", "inventory", "space ship", "spaceship", "shmup",
            "hud", "template", "icon pack", "1-bit", "tiny battle", "tiny dungeon",
            "urban kit", "dragon lances",
        )):
            return {"approved": False, "reason": "offtopic_non_rpg_monster", "score": 0.0, "tier": "REJECTED"}
        if "rpg pack" in tl and (tech["frame_w"] <= 16 or "1-bit" in blob or "tile" in blob):
            return {"approved": False, "reason": "offtopic_tileset_heavy_16x16", "score": 0.0, "tier": "REJECTED"}
        if "tileset" in tl and not has_kw(blob, ("monster", "enemy", "enemies", "boss", "dragon", "demon", "slime", "skeleton", "knight", "battler")):
            return {"approved": False, "reason": "tileset_only_no_monsters", "score": 0.0, "tier": "REJECTED"}
    else:
        if any(w in tl for w in (
            "parallax", "background", "portrait", "music", "sfx", "tileset only",
            "furniture", "house", "tree pack", "mega dump", "shmup", "gunner",
            "platform", "ui border", "glyph", "tiles", "hero",
        )):
            if not (any(k in tl for k in ("explosion", "slash", "fireball", "magic effect", "spell effect", "smoke particle", "particle pack", "splat pack")) and not any(b in tl for b in ("mega dump", "shmup", "gunner", "ui border", "glyph", "platform"))):
                return {"approved": False, "reason": "offtopic_non_vfx", "score": 0.0, "tier": "REJECTED"}

    # 3. License score (0 - 2.5)
    lic_scores = {"CC0": 2.5, "OGA-BY 4.0": 2.35, "OGA-BY 3.0": 2.35, "CC-BY 4.0": 2.0, "CC-BY 3.0": 1.9}
    s_lic = lic_scores.get(lic, 0.0)

    # 4. Texel density & technical quality (0 - 3.0)
    fw = tech["frame_w"]
    fh = tech["frame_h"]
    fmax = max(fw, fh)
    has_local = tech["has_local_sprites"]
    alpha_ok = tech["has_real_alpha"]

    s_tech = 0.0
    sweet_spot_bonus = 0.0
    if has_local:
        if cat == "monsters_bosses":
            if 96 <= fmax <= 256:
                s_tech += 2.0
                sweet_spot_bonus = 0.45
            elif 48 <= fmax <= 80:
                s_tech += 1.85
                sweet_spot_bonus = 0.45
            elif 32 <= fmax < 48:
                s_tech += 1.05
            elif 16 < fmax < 32:
                s_tech += 0.45
            elif 0 < fmax <= 16:
                s_tech += 0.1
            else:
                s_tech += 0.6
        else:
            if 64 <= fmax <= 256:
                s_tech += 2.0
                sweet_spot_bonus = 0.45
            elif 32 <= fmax < 64:
                s_tech += 1.25
            elif fmax > 256:
                s_tech += 1.4
            elif 0 < fmax <= 16:
                s_tech += 0.2
            else:
                s_tech += 0.7

        if alpha_ok and not tech.get("has_mixed_or_chroma_bg", False):
            s_tech += 0.7
        elif alpha_ok:
            s_tech -= 0.8  # mixed/chroma-key background penalty
            sweet_spot_bonus = 0.0
        else:
            s_tech -= 1.2
            sweet_spot_bonus = 0.0

        if tech["style_type"] == "crisp_pixel":
            s_tech += 0.3
        elif tech["style_type"] == "soft_alpha_fx" and cat == "vfx_spells":
            s_tech += 0.25
        else:
            sweet_spot_bonus = min(sweet_spot_bonus, 0.2)
    else:
        if re.search(r"\b(64x64|96x96|128x128|48x48|boss|battler)\b", blob):
            s_tech += 1.75
        elif re.search(r"\b32x32\b", blob):
            s_tech += 1.25
        elif re.search(r"\b(16x16|8x8|1-bit)\b", blob):
            s_tech += 0.35
        else:
            s_tech += 1.25
        if alpha_ok:
            s_tech += 0.4

    s_tech = max(0.0, min(3.0, s_tech))

    # 5. Animations & completeness (0 - 2.5)
    frames = tech["est_total_frames"]
    states = tech["anim_states"]
    s_anim = 0.0
    if frames >= 16:
        s_anim += 1.2
    elif frames >= 8:
        s_anim += 0.9
    elif frames >= 4:
        s_anim += 0.6
    elif has_local:
        s_anim += 0.15
    else:
        s_anim += 0.55

    s_anim += min(0.9, len(states) * 0.25)
    if has_local:
        s_anim += 0.4
    s_anim = min(2.5, s_anim)

    # 6. Dark World HD-2D style fit (0 - 2.0)
    s_fit = 0.65
    if cat == "monsters_bosses":
        pos_kw = (
            "boss", "monster", "dragon", "demon", "golem", "slime", "undead",
            "skeleton", "lich", "knight", "rpg", "jrpg", "fantasy", "dark",
            "dungeon", "battler", "beast", "creature", "gothic", "shadow",
            "wraith", "basilisk", "fossil", "lpc", "ff6", "harlequin",
        )
        neg_kw = ("flappy", "car", "spaceship", "scifi", "space shooter", "modern city", "1-bit", "stickman")
        tone_penalty_kw = ("cartoon", "silly", "rooster", "flappy", "cute", "pup", "alien", "mechanic")
    else:
        pos_kw = (
            "fx", "vfx", "spell", "magic", "fire", "ice", "lightning", "thunder",
            "slash", "explosion", "aura", "rune", "particle", "smoke", "flame",
            "beam", "shadow", "rpg", "fantasy", "hit", "impact", "spark", "arcane",
        )
        neg_kw = ("flappy", "car", "racing", "soccer", "ui border", "cursor")
        tone_penalty_kw = ("cartoon", "silly")

    pos_hits = count_kw(blob, pos_kw)
    neg_hits = count_kw(blob, neg_kw)
    tone_hits = count_kw(tl, tone_penalty_kw)
    s_fit += min(1.35, pos_hits * 0.26)
    s_fit -= min(1.2, neg_hits * 0.45)
    s_fit -= min(1.8, tone_hits * 0.9)
    if has_local and fmax <= 16:
        s_fit -= 0.7
    s_fit = max(0.0, min(2.0, s_fit))

    total_score = round(min(10.0, max(0.0, s_lic + s_tech + s_anim + s_fit + sweet_spot_bonus)), 2)

    # Hard technical rejections
    if has_local and tech["any_jpeg_only"]:
        return {"approved": False, "reason": "jpeg_artifacts_no_alpha", "score": total_score, "tier": "REJECTED"}
    if has_local and not alpha_ok and cat == "monsters_bosses":
        return {"approved": False, "reason": "opaque_background_no_real_alpha", "score": total_score, "tier": "REJECTED"}
    if has_local and fmax <= 16 and cat == "monsters_bosses":
        return {"approved": False, "reason": "low_resolution_16x16_for_64x64_baseline", "score": total_score, "tier": "REJECTED"}
    if total_score < 4.5:
        return {"approved": False, "reason": f"below_quality_threshold ({total_score}/10)", "score": total_score, "tier": "REJECTED"}

    tier = "S" if total_score >= 7.5 else ("A" if total_score >= 6.0 else "B")
    return {
        "approved": True,
        "reason": "passed_all_gates",
        "score": total_score,
        "tier": tier,
        "breakdown": {
            "license": round(s_lic, 2),
            "texel_tech": round(s_tech, 2),
            "animations": round(s_anim, 2),
            "hd2d_fit": round(s_fit, 2),
            "sweet_spot": round(sweet_spot_bonus, 2),
        },
    }


def suggest_dark_world_target(pack: dict[str, Any], tech: dict[str, Any], enemies: list[dict[str, Any]], vfx_presets: dict[str, str]) -> str:
    """Map an approved pack to a concrete Dark World enemy/boss or VFXController preset."""
    tl = pack.get("title", "").lower()
    blob = f"{pack.get('title', '')} {pack.get('description', '')} {' '.join(pack.get('tags', []))}".lower()
    cat = pack.get("category", "monsters_bosses")

    if cat == "vfx_spells":
        if "particle pack" in tl or "smoke particles" in tl:
            return "VFXController.burst_particles / residual_smoke"
        if "splat pack" in tl:
            return "fx_venom_spores / impact_decals"
        if "arcane magic" in tl or "cosmic time" in tl:
            return "fx_aether_beam / spell_arcane_storm"
        if "water magic" in tl:
            return "fx_abyss_tidal"
        if "light - magic" in tl or "heal spell" in tl:
            return "fx_celestial_judgment / spell_cure"

        rules = [
            (("slash", "claw", "sword", "cut", "cleave"), "fx_claw_rend / spell_slash / latent_vael"),
            (("fire", "flame", "fireball", "magma", "inferno", "burn"), "fx_magma_breath / spell_fire"),
            (("lightning", "thunder", "volt", "electric", "electricity", "spark", "plasma"), "fx_volt_chain / spell_thunder"),
            (("explosion", "explosions", "blast", "boom", "impact", "shatter"), "spell_meteor / fx_heavy_slam / break_shatter"),
            (("ice", "frost", "glacial", "snow", "freeze"), "fx_glacial_spikes / spell_ice"),
            (("shadow", "dark", "void", "curse", "corrupt", "rift"), "fx_shadow_curse / fx_corrupted_rift"),
            (("holy", "solar", "light", "celestial", "radiant", "heal", "cure"), "fx_solar_nova / fx_celestial_judgment"),
            (("beam", "laser", "aether", "ray", "arcane", "magic", "spell"), "fx_aether_beam / spell_arcane_storm"),
            (("poison", "venom", "toxic", "spore", "acid", "splat"), "fx_venom_spores"),
            (("water", "tidal", "wave", "splash", "abyss"), "fx_abyss_tidal"),
            (("smoke", "dust", "wind", "vortex", "tornado", "particle"), "burst_particles / residual_smoke / fx_sand_vortex"),
        ]
        matched = []
        for keys, target in rules:
            if has_kw(tl, keys) or has_kw(blob, keys):
                matched.append(target)
        if matched:
            return " | ".join(matched[:2])
        return "VFXController PixelFlipbook (geral)"

    monster_rules = [
        (("harlequin", "epicycle", "jester", "magician", "battler"), "terro_boss_torre_r10 (Doppelgänger Rúnico) / terro_boss_torre_r03"),
        (("demon", "devil", "fiend", "imp", "abyss", "hell", "flare"), "terro_boss_fosso_r15 (Malakor) / terro_boss_fosso_r10 (Arauto)"),
        (("dragon", "wyvern", "drake", "wyrm", "basilisk"), "arena_b3_drake (Tiranodraco) / terro_boss_fosso_r07 (Ignisaur)"),
        (("golem", "mech", "robot", "automaton", "colossus", "bronze", "stone"), "colosso_magitek / automato_bronze / terro_boss_torre_r01"),
        (("ghost", "wraith", "specter", "phantom", "spirit", "shadow"), "espectro_eter / terro_boss_fosso_r09 (Rei Vorath)"),
        (("skeleton", "skull", "undead", "lich", "zombie", "necromancer", "fossil"), "terro_boss_fosso_r12 (Goliath Ossificado) / terro_boss_fosso_r09"),
        (("slime", "ooze", "mushroom", "fungus", "plant", "flora", "spore", "pumpkin"), "arena_spore / arena_b2_flora / terro_boss_fosso_r02 (Micélio)"),
        (("wolf", "hound", "beast", "bear", "boar", "lion", "behemoth"), "lobo_magitek / arena_b1_behemoth / terro_boss_fosso_r03"),
        (("bat", "harpy", "phoenix", "bird", "griffin", "angel", "seraph"), "terro_boss_fosso_r10 (Arauto) / terro_boss_torre_r08 (Grifo)"),
        (("spider", "insect", "bug", "beetle", "ant", "scorpion", "lobster"), "arena_b4_sandlion / terro_boss_fosso_r10"),
        (("shark", "kraken", "hydra", "fish", "leviathan", "serpent", "tentacle"), "arena_b5_leviathan / terro_boss_fosso_r04 (Hidra)"),
        (("mage", "wizard", "witch", "warlock", "sorcerer", "cultist"), "mago_sombrio / terro_boss_torre_r11 (Arquimago)"),
        (("archer", "ranger", "bow", "hunter"), "arqueiro_imperial"),
        (("knight", "soldier", "guard", "warrior", "paladin", "orc", "goblin", "hero", "character", "cohort"), "soldado_imperial / sentinela_magitek / terro_boss_torre_r05"),
    ]
    for keys, target in monster_rules:
        if has_kw(tl, keys) or has_kw(blob, keys):
            return target
    if enemies:
        return "terro_boss_fosso_r13 (Núcleo Quimérico) / Bestiário Geral"
    return "Bestiário Geral"


def build_top_sheet(
    items: list[dict[str, Any]],
    out_path: Path,
    sheet_title: str,
    subtitle: str,
) -> None:
    """Render 4x5 contact sheet of Top 20 packs with dark checkerboard, badges, and clean labels."""
    cols = 4
    rows = max(1, math.ceil(min(20, len(items)) / cols))
    card_w, card_h = 460, 320
    pad = 18
    header_h = 84
    canvas_w = cols * card_w + (cols + 1) * pad
    canvas_h = header_h + rows * card_h + (rows + 1) * pad

    canvas = Image.new("RGBA", (canvas_w, canvas_h), (14, 17, 24, 255))
    draw = ImageDraw.Draw(canvas)

    f_h1 = load_font(26)
    f_sub = load_font(14)
    f_title = load_font(15)
    f_meta = load_font(12, mono=True)
    f_badge = load_font(12, mono=True)

    draw.rectangle([0, 0, canvas_w, header_h], fill=(22, 27, 38, 255))
    draw.line([0, header_h - 1, canvas_w, header_h - 1], fill=(70, 95, 130, 255), width=2)
    draw.text((pad, 14), sheet_title, fill=(242, 232, 200, 255), font=f_h1)
    draw.text((pad, 50), subtitle, fill=(165, 185, 212, 255), font=f_sub)

    lic_colors = {
        "CC0": (42, 138, 86, 255),
        "OGA-BY 4.0": (46, 120, 170, 255),
        "OGA-BY 3.0": (46, 120, 170, 255),
        "CC-BY 4.0": (175, 122, 40, 255),
        "CC-BY 3.0": (175, 122, 40, 255),
    }

    for idx, item in enumerate(items[:20]):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * (card_w + pad)
        y0 = header_h + pad + r * (card_h + pad)
        x1 = x0 + card_w
        y1 = y0 + card_h

        tier = item["curation"]["tier"]
        border_col = (240, 198, 92, 255) if tier == "S" else (98, 132, 182, 255)
        draw.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=(24, 29, 41, 255), outline=border_col, width=2)

        # Preview area
        px0, py0, px1, py1 = x0 + 10, y0 + 10, x1 - 10, y0 + 188
        draw_checkerboard(canvas, (px0, py0, px1, py1), tile=10)
        draw.rectangle([px0, py0, px1, py1], outline=(55, 65, 86, 255), width=1)

        img_rel = ""
        if item["tech"].get("best_sample") and item["tech"]["has_local_sprites"]:
            img_rel = item["tech"]["best_sample"]["path"]
        elif item.get("preview_local"):
            img_rel = item["preview_local"]

        if img_rel and (ROOT / img_rel).exists():
            try:
                with Image.open(ROOT / img_rel) as pim:
                    p_rgba = pim.convert("RGBA")
                    pw, ph = p_rgba.size
                    avail_w = px1 - px0 - 8
                    avail_h = py1 - py0 - 8
                    scale = min(avail_w / max(1, pw), avail_h / max(1, ph))
                    if max(pw, ph) <= 256 and scale >= 1.0:
                        int_scale = max(1, int(scale))
                        nw, nh = pw * int_scale, ph * int_scale
                        resample = Image.Resampling.NEAREST
                    else:
                        nw = max(1, int(pw * scale))
                        nh = max(1, int(ph * scale))
                        resample = Image.Resampling.NEAREST if max(pw, ph) <= 384 else Image.Resampling.LANCZOS
                    resized = p_rgba.resize((nw, nh), resample)
                    ox = px0 + (px1 - px0 - nw) // 2
                    oy = py0 + (py1 - py0 - nh) // 2
                    canvas.paste(resized, (ox, oy), resized)
            except Exception:
                draw.text((px0 + 12, py0 + 76), "[Preview error]", fill=(200, 100, 100, 255), font=f_meta)
        else:
            draw.text((px0 + 12, py0 + 76), "[No local preview]", fill=(150, 160, 180, 255), font=f_meta)

        # Rank & Score overlay pill
        rank_txt = f"#{idx + 1} | {item['curation']['score']:.1f}/10 [{tier}]"
        rw = int(draw.textlength(rank_txt, font=f_badge)) + 14
        draw.rectangle([px0 + 6, py0 + 6, px0 + 6 + rw, py0 + 26], fill=(12, 15, 22, 225), outline=border_col, width=1)
        draw.text((px0 + 13, py0 + 9), rank_txt, fill=(248, 226, 150, 255), font=f_badge)

        # License badge (top right of preview)
        lic = item.get("license", "?")
        lw = int(draw.textlength(lic, font=f_badge)) + 14
        lcol = lic_colors.get(lic, (90, 90, 100, 255))
        draw.rectangle([px1 - lw - 6, py0 + 6, px1 - 6, py0 + 26], fill=lcol)
        draw.text((px1 - lw + 1, py0 + 9), lic, fill=(255, 255, 255, 255), font=f_badge)

        # Text metadata below preview
        ty = py1 + 8
        t_str = truncate_text(draw, item.get("title", "Untitled"), f_title, card_w - 22)
        draw.text((x0 + 11, ty), t_str, fill=(240, 244, 252, 255), font=f_title)

        src_mode = "DISCO" if item["tech"]["has_local_sprites"] else "MANUAL"
        author = item.get("author", "Unknown")
        line2 = truncate_text(draw, f"{item.get('source', '')} | by {author} [{src_mode}]", f_meta, card_w - 22)
        draw.text((x0 + 11, ty + 23), line2, fill=(155, 178, 210, 255), font=f_meta)

        fw, fh = item["tech"]["frame_w"], item["tech"]["frame_h"]
        fr = item["tech"]["est_total_frames"]
        alpha_lbl = "ALPHA" if item["tech"]["has_real_alpha"] else "OPAQUE/MAN"
        res_txt = f"Frame ~{fw}x{fh}px | Frames:{fr} | {alpha_lbl}" if fw > 0 else f"Manual link | {alpha_lbl}"
        draw.text((x0 + 11, ty + 42), truncate_text(draw, res_txt, f_meta, card_w - 22), fill=(138, 224, 180, 255), font=f_meta)

        states_s = ",".join(item["tech"]["anim_states"][:5]) or ",".join(item["tech"]["vfx_kinds"][:4]) or "general"
        draw.text((x0 + 11, ty + 60), truncate_text(draw, f"Tags/Anims: {states_s}", f_meta, card_w - 22), fill=(185, 195, 215, 255), font=f_meta)

        tgt = truncate_text(draw, f"Uso: {item['suggested_target']}", f_meta, card_w - 22)
        draw.text((x0 + 11, ty + 80), tgt, fill=(248, 205, 128, 255), font=f_meta)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG")


def build_downloaded_sample_sheet(monsters: list[dict[str, Any]], vfx: list[dict[str, Any]], out_path: Path) -> None:
    """Render 2x Nearest zoom samples of actual downloaded OGA/Kenney sprites (12 Monsters + 12 VFX) over dark checkerboard."""
    def pick_samples(pool: list[dict[str, Any]], max_total: int) -> list[tuple[dict[str, Any], dict[str, Any]]]:
        picked: list[tuple[dict[str, Any], dict[str, Any]]] = []
        for item in pool:
            if not item["tech"]["has_local_sprites"]:
                continue
            alpha_samples = [inf for inf in item["tech"].get("inspected_samples", []) if inf["has_real_alpha"]]
            chosen_list = alpha_samples[:1] if alpha_samples else item["tech"].get("inspected_samples", [])[:1]
            for inf in chosen_list:
                picked.append((item, inf))
                if len(picked) >= max_total:
                    return picked
        return picked

    m_samples = pick_samples(monsters, 12)
    v_samples = pick_samples(vfx, 12)
    samples: list[tuple[dict[str, Any], dict[str, Any]]] = []
    # Interleave 1 row monsters / 1 row VFX or place 12 monsters then 12 VFX cleanly
    samples.extend(m_samples)
    samples.extend(v_samples)

    cols = 4
    rows = max(1, math.ceil(max(1, len(samples)) / cols))
    tile_w, tile_h = 440, 310
    pad = 16
    header_h = 76
    canvas_w = cols * tile_w + (cols + 1) * pad
    canvas_h = header_h + rows * tile_h + (rows + 1) * pad

    canvas = Image.new("RGBA", (canvas_w, canvas_h), (14, 17, 24, 255))
    draw = ImageDraw.Draw(canvas)
    f_h1 = load_font(24)
    f_sub = load_font(13)
    f_title = load_font(14)
    f_meta = load_font(12, mono=True)

    draw.rectangle([0, 0, canvas_w, header_h], fill=(22, 27, 38, 255))
    draw.text((pad, 12), "DOWNLOADED SPRITES INSPECTION (2x NEAREST OVER DARK CHECKERBOARD)", fill=(242, 232, 200, 255), font=f_h1)
    draw.text((pad, 44), f"Showing {len(samples)} real downloaded OpenGameArt/Kenney sprite files — verifying crisp pixel edges & true alpha", fill=(165, 185, 212, 255), font=f_sub)

    if not samples:
        draw.text((pad, header_h + 40), "No local sprites downloaded yet.", fill=(220, 120, 120, 255), font=f_title)
        canvas.save(out_path, format="PNG")
        return

    for idx, (item, inf) in enumerate(samples):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * (tile_w + pad)
        y0 = header_h + pad + r * (tile_h + pad)
        x1 = x0 + tile_w
        y1 = y0 + tile_h

        draw.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=(24, 29, 41, 255), outline=(72, 92, 122, 255), width=2)
        px0, py0, px1, py1 = x0 + 10, y0 + 10, x1 - 10, y0 + 210
        draw_checkerboard(canvas, (px0, py0, px1, py1), tile=8)
        draw.rectangle([px0, py0, px1, py1], outline=(55, 65, 86, 255), width=1)

        sp_path = ROOT / inf["path"]
        try:
            with Image.open(sp_path) as sim:
                s_rgba = sim.convert("RGBA")
                # Crop up to 200x95 region from top-left non-empty area or center so 2x Nearest fits neatly
                avail_w = px1 - px0 - 8
                avail_h = py1 - py0 - 8
                max_src_w = avail_w // 2
                max_src_h = avail_h // 2
                sw, sh = s_rgba.size
                if sw > max_src_w or sh > max_src_h:
                    # Find first non-empty alpha pixel to anchor crop
                    alpha_np = np.asarray(s_rgba)[..., 3]
                    ys, xs = np.where(alpha_np > 16)
                    cx = int(xs.min()) if len(xs) else 0
                    cy = int(ys.min()) if len(ys) else 0
                    cx = min(max(0, cx), max(0, sw - max_src_w))
                    cy = min(max(0, cy), max(0, sh - max_src_h))
                    crop = s_rgba.crop((cx, cy, min(sw, cx + max_src_w), min(sh, cy + max_src_h)))
                else:
                    crop = s_rgba
                cw, ch = crop.size
                zoomed = crop.resize((cw * 2, ch * 2), Image.Resampling.NEAREST)
                ox = px0 + (px1 - px0 - zoomed.width) // 2
                oy = py0 + (py1 - py0 - zoomed.height) // 2
                canvas.paste(zoomed, (ox, oy), zoomed)
        except Exception:
            draw.text((px0 + 10, py0 + 85), "[Error rendering sprite]", fill=(220, 100, 100, 255), font=f_meta)

        ty = py1 + 8
        draw.text((x0 + 10, ty), truncate_text(draw, f"{item['title']} — {inf['filename']}", f_title, tile_w - 20), fill=(240, 244, 252, 255), font=f_title)
        alpha_tag = "ALPHA OK" if inf["has_real_alpha"] else "OPAQUE!"
        alpha_col = (120, 235, 165, 255) if inf["has_real_alpha"] else (245, 110, 110, 255)
        draw.text(
            (x0 + 10, ty + 24),
            truncate_text(draw, f"Sheet: {inf['width']}x{inf['height']} | Frame ~{inf['est_frame_w']}x{inf['est_frame_h']} ({inf['est_frames']}f)", f_meta, tile_w - 20),
            fill=(165, 195, 230, 255),
            font=f_meta,
        )
        draw.text(
            (x0 + 10, ty + 44),
            truncate_text(draw, f"{alpha_tag} | Colors: {inf['unique_colors']} | {inf['style_type']} | {item['license']}", f_meta, tile_w - 20),
            fill=alpha_col,
            font=f_meta,
        )
        draw.text(
            (x0 + 10, ty + 64),
            truncate_text(draw, f"Target: {item['suggested_target']}", f_meta, tile_w - 20),
            fill=(248, 205, 128, 255),
            font=f_meta,
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG")


def write_catalog_markdown(
    monsters: list[dict[str, Any]],
    vfx: list[dict[str, Any]],
    rejected: list[dict[str, Any]],
    blocked: list[dict[str, Any]],
    tres_count: int,
) -> None:
    now_s = datetime.now().strftime("%Y-%m-%d %H:%M")
    all_approved = monsters + vfx
    downloaded_packs = [p for p in all_approved if p["tech"]["has_local_sprites"]]
    manual_packs = [p for p in all_approved if not p["tech"]["has_local_sprites"]]
    lic_counts = Counter(p["license"] for p in all_approved)

    lines: list[str] = [
        "# CATÁLOGO CURADO DE PACKS PIXEL ART — CC0 / OGA-BY / CC-BY",
        "",
        f"**Projeto:** Dark World HD-2D (Godot 4.4.1) | **Atualizado em:** {now_s} | **Inimigos no Bestiário:** `{tres_count}` `.tres`",
        "**Isolamento Godot:** `references/.gdignore` e `references/cc0_asset_hunt/.gdignore` ativos (zero arquivos empacotados no `.exe` ou alterados em produção).",
        "",
        "## Resumo Executivo",
        "",
        "| Métrica | Valor |",
        "| :--- | :---: |",
        f"| **Packs Aprovados (Total)** | **{len(all_approved)}** (`{len(monsters)}` Monstros/Chefes + `{len(vfx)}` VFX/Magias) |",
        f"| **Prontos em Disco (`downloads/`)** | **{len(downloaded_packs)}** packs baixados e extraídos com verificação Alpha/PNG |",
        f"| **Links Manuais (itch.io / externos)** | **{len(manual_packs)}** packs com preview local e link direto |",
        f"| **Licenças Verificadas** | " + ", ".join(f"`{k}`: {v}" for k, v in sorted(lic_counts.items())) + " |",
        f"| **Descartados (`rejected_log.json`)** | **{len(rejected)}** packs (licença restritiva/copyleft-only, 16x16 sem alpha ou fora de escopo) |",
        f"| **URLs Bloqueadas por Anti-Bot** | **{len(blocked)}** URLs (Cloudflare Turnstile no `itch.io` direto; abortadas sem bypass) |",
        "",
        "> [!NOTE]",
        "> O acesso direto automatizado às listagens de tags do `itch.io` retornou desafio Cloudflare Turnstile (`403 Just a moment...`), sendo interrompido imediatamente conforme as regras de compliance. Os packs CC0 do `itch.io` listados abaixo foram indexados via **AssetHoard** com links diretos em 1 clique para download manual.",
        "",
        "## Contact Sheets Visuais",
        "",
        "- [Top 20 Monstros & Chefes](sheets/sheet_top_monsters_bosses.png)",
        "- [Top 20 VFX, Magias & Partículas](sheets/sheet_top_vfx_spells.png)",
        "- [Amostra 2x Nearest de Sprites Baixados](sheets/sheet_downloaded_sprites_sample.png)",
        "",
    ]

    def append_table(title: str, items: list[dict[str, Any]], target_col_name: str) -> None:
        lines.extend(
            [
                f"## {title}",
                "",
                f"| # | Preview | Nome | Autor | Licença | Resolução / Frames | Nota | {target_col_name} | Origem / Link |",
                "| :---: | :---: | :--- | :--- | :---: | :--- | :---: | :--- | :--- |",
            ]
        )
        for idx, it in enumerate(items[:25], 1):
            prev_rel = it.get("preview_local", "")
            if prev_rel.startswith("references/cc0_asset_hunt/"):
                prev_md_path = prev_rel.replace("references/cc0_asset_hunt/", "")
            else:
                prev_md_path = prev_rel
            prev_cell = f'<img src="{prev_md_path}" width="96" />' if prev_md_path else "—"
            fw, fh = it["tech"]["frame_w"], it["tech"]["frame_h"]
            fr = it["tech"]["est_total_frames"]
            alpha_s = "Alpha" if it["tech"]["has_real_alpha"] else "Manual/Opaque"
            res_s = f"`{fw}x{fh}` ({fr}f, {alpha_s})" if fw > 0 else f"Manual ({alpha_s})"
            mode_tag = "Disco" if it["tech"]["has_local_sprites"] else "Manual 1-clique"
            sc = f"**{it['curation']['score']:.1f}** (`Tier {it['curation']['tier']}`)"
            t_clean = it["title"].replace("|", "/")
            a_clean = it["author"].replace("|", "/")
            tgt_clean = it["suggested_target"].replace("|", "/")
            lines.append(
                f"| {idx} | {prev_cell} | **{t_clean}** | {a_clean} | `{it['license']}` | {res_s} | {sc} | {tgt_clean} | [{it['source']} ({mode_tag})]({it['url']}) |"
            )
        lines.append("")

    append_table("Top Picks — Chefes & Monstros (CC0 / OGA-BY / CC-BY)", monsters, "Inimigo / Chefe Sugerido")
    append_table("Top Picks — VFX, Magias & Partículas (CC0 / OGA-BY / CC-BY)", vfx, "Preset `VFXController` Sugerido")

    lines.extend(["## Prontos em Disco (`downloads/`) vs. Download Manual", "", "### Prontos em Disco (OpenGameArt & Kenney)", ""])
    for it in downloaded_packs:
        dl_dir = f"downloads/{it['category']}/{it['id']}/"
        lines.append(f"- **{it['title']}** (`{it['license']}`, Nota `{it['curation']['score']:.1f}`) -> `{dl_dir}` ({it['tech']['local_image_count']} imagens inspecionadas)")

    lines.extend(["", "### Link para Download Manual (itch.io / Externos via AssetHoard)", ""])
    for it in manual_packs:
        lines.append(f"- **{it['title']}** por *{it['author']}* (`{it['license']}`, Nota `{it['curation']['score']:.1f}`) -> [{it['url']}]({it['url']})")

    lines.extend(
        [
            "",
            "## Bloco Pronto de Atribuição (`ASSETS_CREDITS.md`)",
            "",
            "```markdown",
            "## Packs Externos Curados (CC0 / OGA-BY / CC-BY — Catálogo references/cc0_asset_hunt/)",
        ]
    )
    for it in monsters[:10] + vfx[:10]:
        lines.append(f"- **{it['title']}:** [{it['source']}]({it['url']}) — Autor: `{it['author']}` | Licença: `{it['license']}`.")
    lines.extend(["```", ""])

    CATALOG_MD_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    if not CACHE_PATH.exists():
        print(f"[ERROR] Cache not found at {CACHE_PATH}. Run tools/hunt_cc0_packs.py first.")
        return 1

    cache = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    enemies, tres_count, vfx_presets = load_game_data()
    raw_packs = list(cache.get("packs", {}).values())

    approved_monsters: list[dict[str, Any]] = []
    approved_vfx: list[dict[str, Any]] = []
    rejected_packs: list[dict[str, Any]] = list(cache.get("rejected_early", []))

    for pack in raw_packs:
        tech = aggregate_pack_tech(pack)
        curation = score_and_filter_pack(pack, tech)
        if not curation["approved"]:
            rejected_packs.append(
                {
                    "title": pack.get("title", ""),
                    "url": pack.get("url", ""),
                    "source": pack.get("source", ""),
                    "category": pack.get("category", ""),
                    "raw_licenses": pack.get("raw_licenses", []),
                    "reason": curation["reason"],
                    "score": curation["score"],
                }
            )
            continue

        suggested = suggest_dark_world_target(pack, tech, enemies, vfx_presets)
        enriched = {
            **pack,
            "tech": tech,
            "curation": curation,
            "suggested_target": suggested,
        }
        if pack.get("category") == "vfx_spells":
            approved_vfx.append(enriched)
        else:
            approved_monsters.append(enriched)

    approved_monsters.sort(key=lambda x: (x["curation"]["score"], x["tech"]["has_local_sprites"]), reverse=True)
    approved_vfx.sort(key=lambda x: (x["curation"]["score"], x["tech"]["has_local_sprites"]), reverse=True)

    # Save structured manifest & rejected log
    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "project": "Dark World HD-2D",
        "hero_baseline_px": "64x64",
        "stats": {
            "total_evaluated": len(raw_packs) + len(cache.get("rejected_early", [])),
            "approved_total": len(approved_monsters) + len(approved_vfx),
            "approved_monsters_bosses": len(approved_monsters),
            "approved_vfx_spells": len(approved_vfx),
            "downloaded_locally": sum(1 for p in (approved_monsters + approved_vfx) if p["tech"]["has_local_sprites"]),
            "rejected_total": len(rejected_packs),
            "blocked_sources_total": len(cache.get("blocked_sources", [])),
        },
        "monsters_bosses": approved_monsters,
        "vfx_spells": approved_vfx,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    rejected_log = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "rejected_packs": rejected_packs,
        "blocked_sources": cache.get("blocked_sources", []),
    }
    REJECTED_PATH.write_text(json.dumps(rejected_log, indent=2, ensure_ascii=False), encoding="utf-8")

    # Generate the 3 visual contact sheets
    build_top_sheet(
        approved_monsters,
        SHEETS_DIR / "sheet_top_monsters_bosses.png",
        "DARK WORLD HD-2D — TOP 20 MONSTERS & BOSSES (CC0 / OGA-BY / CC-BY)",
        f"Evaluated: {manifest['stats']['total_evaluated']} | Approved Monsters: {len(approved_monsters)} | Baseline: 64x64 heroes",
    )
    build_top_sheet(
        approved_vfx,
        SHEETS_DIR / "sheet_top_vfx_spells.png",
        "DARK WORLD HD-2D — TOP 20 VFX, SPELLS & PARTICLES (CC0 / OGA-BY / CC-BY)",
        f"Approved VFX: {len(approved_vfx)} | Target: VFXController 4-layer Flipbooks & Particles",
    )
    build_downloaded_sample_sheet(
        approved_monsters,
        approved_vfx,
        SHEETS_DIR / "sheet_downloaded_sprites_sample.png",
    )

    write_catalog_markdown(
        approved_monsters,
        approved_vfx,
        rejected_packs,
        cache.get("blocked_sources", []),
        tres_count,
    )

    print("\n=== CURATION COMPLETE ===")
    print(f"Approved Monsters/Bosses: {len(approved_monsters)}")
    print(f"Approved VFX/Spells:      {len(approved_vfx)}")
    print(f"Downloaded locally:       {manifest['stats']['downloaded_locally']}")
    print(f"Rejected packs:           {len(rejected_packs)}")
    print(f"Catalog:                  {CATALOG_MD_PATH}")
    print(f"Manifest:                 {MANIFEST_PATH}")
    print(f"Rejected Log:             {REJECTED_PATH}")
    print(f"Sheets dir:               {SHEETS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
