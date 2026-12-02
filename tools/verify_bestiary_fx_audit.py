"""Numerical, asset, VFX, manifest, and licensing audit for Bestiary FX Initiative (Gate 4)."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "assets" / "asset_manifest.json"
ENEMIES_DIR = ROOT / "resources" / "enemies"
VFX_DIR = ROOT / "assets" / "vfx"
VFX_LIB_PATH = ROOT / "scenes" / "battle" / "EnemyVFXLibrary.gd"
CREDITS_PATH = ROOT / "ASSETS_CREDITS.md"
BESTIARY_MENU_PATH = ROOT / "ui" / "BestiaryMenu.gd"
SCENE_TRANSITION_PATH = ROOT / "autoload" / "SceneTransition.gd"


def non_zero_alpha_count(img: Image.Image) -> int:
    rgba = img.convert("RGBA")
    alpha = rgba.getchannel("A")
    return sum(1 for a in alpha.tobytes() if a > 0)


def main() -> int:
    failures: list[str] = []

    def fail(msg: str) -> None:
        failures.append(msg)
        print(f"[AUDIT FAIL] {msg}")

    # 1. Isolation (.gdignore) and credits
    for gdign in [ROOT / "references" / ".gdignore", ROOT / "docs" / ".gdignore"]:
        if not gdign.exists():
            fail(f"Missing required isolation file: {gdign}")

    for banned_dir_name in ["hd2d_visual_vault", "octopath_ref", "study"]:
        for found in (ROOT / "assets").rglob(banned_dir_name):
            fail(f"Study/reference directory leaked into assets/: {found}")

    credits_text = CREDITS_PATH.read_text(encoding="utf-8") if CREDITS_PATH.exists() else ""
    for required_credit in ["_sheet_v2.png", "_emissive_v2.png", "res://assets/vfx/"]:
        if required_credit not in credits_text:
            fail(f"ASSETS_CREDITS.md missing credit reference: {required_credit}")

    # 2. Asset manifest & 7x4 spritesheets + emissive parity
    if not MANIFEST_PATH.exists():
        fail("Missing assets/asset_manifest.json")
        return 1
    manifest: dict = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    v2_keys = [k for k, v in manifest.items() if isinstance(v, dict) and "_sheet_v2.png" in str(v.get("path", ""))]
    if len(v2_keys) < 19:
        fail(f"Expected >= 19 v2 enemy sprite entries in manifest, got {len(v2_keys)}")

    for k in v2_keys:
        entry = manifest[k]
        rel_sheet = str(entry.get("path", "")).replace("res://", "")
        rel_em = str(entry.get("emissive_path", "")).replace("res://", "")
        sheet_p = ROOT / rel_sheet
        em_p = ROOT / rel_em
        if not sheet_p.exists():
            fail(f"{k}: missing sheet file {sheet_p}")
            continue
        if not em_p.exists():
            fail(f"{k}: missing emissive file {em_p}")
            continue

        hframes = int(entry.get("hframes", 0))
        vframes = int(entry.get("vframes", 0))
        fw = int(entry.get("frame_w", 0))
        fh = int(entry.get("frame_h", 0))
        if (hframes, vframes) != (4, 7):
            fail(f"{k}: expected hframes=4, vframes=7, got ({hframes}, {vframes})")
            continue

        with Image.open(sheet_p) as simg, Image.open(em_p) as eimg:
            if simg.size != (fw * 4, fh * 7):
                fail(f"{k}: sheet size {simg.size} != expected {(fw * 4, fh * 7)}")
            if eimg.size != simg.size:
                fail(f"{k}: emissive size {eimg.size} != sheet size {simg.size}")
            rows = entry.get("rows", {})
            for req_row in ["idle", "move", "windup", "attack_phys", "attack_magic", "hit", "death"]:
                if req_row not in rows:
                    fail(f"{k}: manifest rows missing '{req_row}'")
            for r_idx in range(7):
                strip = simg.crop((0, r_idx * fh, fw * 4, (r_idx + 1) * fh))
                if non_zero_alpha_count(strip) == 0:
                    fail(f"{k}: animation row {r_idx} has zero opaque pixels")

    # 3. 14 VFX presets parity (EnemyVFXLibrary.gd <-> assets/vfx/*.png)
    vfx_src = VFX_LIB_PATH.read_text(encoding="utf-8")
    preset_ids = re.findall(r'"(fx_[a-z0-9_]+)"\s*:\s*\{', vfx_src)
    if len(preset_ids) != 14:
        fail(f"Expected 14 presets in EnemyVFXLibrary.gd, found {len(preset_ids)}: {preset_ids}")

    ring_path = VFX_DIR / "telegraph_ring.png"
    if not ring_path.exists():
        fail("Missing assets/vfx/telegraph_ring.png")
    else:
        with Image.open(ring_path) as rimg:
            if rimg.size != (64, 64) or non_zero_alpha_count(rimg) == 0:
                fail(f"telegraph_ring.png invalid size/alpha: {rimg.size}")

    for pid in preset_ids:
        fpath = VFX_DIR / f"{pid}.png"
        if not fpath.exists():
            fail(f"Missing VFX flipbook: {fpath}")
            continue
        with Image.open(fpath) as fimg:
            if fimg.size != (576, 96):
                fail(f"{pid}.png size {fimg.size} != (576, 96)")
            for frame_i in range(6):
                cell = fimg.crop((frame_i * 96, 0, (frame_i + 1) * 96, 96))
                if non_zero_alpha_count(cell) == 0:
                    fail(f"{pid}.png frame {frame_i} is empty")

    # 4. All 45 EnemyData .tres files
    tres_files = sorted(ENEMIES_DIR.glob("*.tres"))
    if len(tres_files) != 45:
        fail(f"Expected 45 .tres enemy resources, found {len(tres_files)}")

    for tf in tres_files:
        txt = tf.read_text(encoding="utf-8")
        is_boss = "is_boss = true" in txt
        sk_match = re.search(r'^sprite_key\s*=\s*"([^"]+)"', txt, re.MULTILINE)
        if not sk_match:
            fail(f"{tf.name}: missing sprite_key")
        else:
            sk = sk_match.group(1)
            if sk not in v2_keys:
                fail(f"{tf.name}: sprite_key '{sk}' not mapped to 7x4 v2 manifest entry")
        if not re.search(r'^lore_entry\s*=\s*".+"', txt, re.MULTILINE | re.DOTALL):
            fail(f"{tf.name}: missing lore_entry")
        if not re.search(r'^habitat_region\s*=\s*".+"', txt, re.MULTILINE):
            fail(f"{tf.name}: missing habitat_region")
        atk_sub_count = len(re.findall(r'^\[sub_resource type="Resource"', txt, re.MULTILINE))
        min_atks = 4 if is_boss else 2
        if atk_sub_count < min_atks:
            fail(f"{tf.name}: has {atk_sub_count} EnemyAttackData subresources (expected >= {min_atks})")
        for vfx_ref in re.findall(r'^vfx_id\s*=\s*"([^"]+)"', txt, re.MULTILINE):
            if vfx_ref not in preset_ids:
                fail(f"{tf.name}: references unknown vfx_id '{vfx_ref}'")

    # 5. Bestiary UI layer & GPU UpdateMode safety
    bm_src = BESTIARY_MENU_PATH.read_text(encoding="utf-8")
    st_src = SCENE_TRANSITION_PATH.read_text(encoding="utf-8")
    if "SubViewport.UPDATE_DISABLED" not in bm_src or "SubViewport.UPDATE_ALWAYS" not in bm_src:
        fail("BestiaryMenu.gd missing UPDATE_DISABLED/UPDATE_ALWAYS SubViewport toggle")
    if '"res://ui/BestiaryMenu.tscn"' not in st_src or "_global_menus.layer = 90" not in st_src:
        fail("SceneTransition.gd missing BestiaryMenu on GlobalMenus layer=90")

    if failures:
        print(f"BESTIARY FX AUDIT FAILED WITH {len(failures)} ERRORS.")
        return 1

    print(
        f"BESTIARY FX AUDIT PASSED WITH 0 ERRORS. "
        f"(45 EnemyData, {len(v2_keys)} 7x4 sheets + emissives, 14 VFX flipbooks + ring, licenses & UI layers verified)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
