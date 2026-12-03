"""Boss Factory Asset Validator (v5.1 §5 & §8).

Validates any creature defined by a Boss Factory spec JSON (`boss_spec.json`):
- Blender editable .blend existence & non-trivial size
- Runtime Bestiary .glb existence & size
- Separate validation of Albedo, Emissive, and Camera-Space Normal Map sheets
- AssetManifest entry & all 3 texture keys
- EnemyData .tres existence

Usage:
  python tools/enemy_art_workbench/validate_boss_assets.py --boss-config assets/3d/enemies/observador/boss_spec.json
"""

import argparse
import json
import os
import sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MANIFEST_PATH = os.path.join(ROOT, "assets", "asset_manifest.json")


def res_to_fs(res_path: str) -> str:
    if res_path.startswith("res://"):
        return os.path.join(ROOT, res_path[6:].replace("/", os.sep))
    return res_path if os.path.isabs(res_path) else os.path.join(ROOT, res_path)


def validate(cfg_path: str) -> int:
    with open(res_to_fs(cfg_path), "r", encoding="utf-8-sig") as f:
        cfg = json.load(f)

    eid = cfg["id"]
    sprite_key = cfg.get("sprite_key", eid)
    sc = cfg["sheet_contract"]
    cols, rows = int(sc["columns"]), int(sc["rows"])
    cw, ch = int(sc["cell_w"]), int(sc["cell_h"])
    exp_w, exp_h = cols * cw, rows * ch
    max_colors = int(sc.get("max_colors", 64))
    exports = cfg["exports"]

    failures = []
    report = {"id": eid, "sprite_key": sprite_key}

    # 1. Check source .blend & runtime .glb
    blend_p = res_to_fs(exports["blend"])
    glb_p = res_to_fs(exports["glb"])
    if not os.path.isfile(blend_p) or os.path.getsize(blend_p) < 50000:
        failures.append(f"Missing or undersized .blend: {blend_p}")
    if not os.path.isfile(glb_p) or os.path.getsize(glb_p) < 10000:
        failures.append(f"Missing or undersized .glb: {glb_p}")
    report["blend_bytes"] = os.path.getsize(blend_p) if os.path.isfile(blend_p) else 0
    report["glb_bytes"] = os.path.getsize(glb_p) if os.path.isfile(glb_p) else 0

    # 2. Check .tres
    tres_p = res_to_fs(exports["resource_tres"])
    if not os.path.isfile(tres_p):
        failures.append(f"Missing EnemyData .tres: {tres_p}")

    # 3. Check 3 sheets independently (v5.1 §5)
    alb_p = res_to_fs(exports["albedo_sheet"])
    emi_p = res_to_fs(exports["emissive_sheet"])
    nrm_p = res_to_fs(exports["normal_sheet"])
    for label, p in (("albedo", alb_p), ("emissive", emi_p), ("normal", nrm_p)):
        if not os.path.isfile(p):
            failures.append(f"Missing {label} sheet: {p}")
    if failures:
        print(json.dumps({"status": "FAIL", "failures": failures}, indent=2))
        return 1

    arr_alb = np.array(Image.open(alb_p).convert("RGBA"), dtype=np.uint8)
    arr_emi = np.array(Image.open(emi_p).convert("RGBA"), dtype=np.uint8)
    arr_nrm = np.array(Image.open(nrm_p).convert("RGBA"), dtype=np.uint8)

    for label, arr in (("albedo", arr_alb), ("emissive", arr_emi), ("normal", arr_nrm)):
        if arr.shape != (exp_h, exp_w, 4):
            failures.append(f"{label} sheet shape {arr.shape[:2]} != {(exp_h, exp_w)}")

    # Albedo validation
    opaque = arr_alb[:, :, 3] > 0
    translucent = int(np.sum((arr_alb[:, :, 3] > 0) & (arr_alb[:, :, 3] < 255)))
    unique_cols = len(np.unique(arr_alb[opaque][:, :3].reshape(-1, 3), axis=0)) if np.any(opaque) else 0
    pure_black = int(np.sum(opaque & (arr_alb[:, :, 0] == 0) & (arr_alb[:, :, 1] == 0) & (arr_alb[:, :, 2] == 0)))
    if translucent != 0:
        failures.append(f"Albedo has {translucent} translucent pixels (expected 0)")
    if unique_cols > max_colors:
        failures.append(f"Albedo unique colors {unique_cols} > max {max_colors}")
    if pure_black != 0:
        failures.append(f"Albedo has {pure_black} pure #000000 pixels (expected 0)")
    report["albedo"] = {"unique_colors": unique_cols, "translucent": translucent, "pure_black": pure_black}

    # Emissive validation (black non-emissive pixels allowed per v5.1 §5)
    emi_active = arr_emi[:, :, 3] > 0
    emi_cov = float(np.sum(emi_active)) / float(max(1, np.sum(opaque))) * 100.0
    emi_aligned = bool(np.all(opaque[emi_active])) if np.any(emi_active) else True
    if not emi_aligned:
        failures.append("Emissive sheet has active pixels outside Albedo silhouette")
    if emi_cov < 0.5 or emi_cov > 40.0:
        failures.append(f"Emissive coverage {emi_cov:.2f}% out of healthy range [0.5%, 40%]")
    report["emissive"] = {"coverage_pct": round(emi_cov, 2), "silhouette_aligned": emi_aligned}

    # Normal validation (vector normalization + neutral background (128,128,255))
    nrm_vec = (arr_nrm[opaque][:, :3].astype(np.float32) / 255.0) * 2.0 - 1.0
    nrm_lens = np.linalg.norm(nrm_vec, axis=1)
    unit_valid_pct = float(np.mean(np.abs(nrm_lens - 1.0) <= 0.08) * 100.0) if len(nrm_lens) > 0 else 0.0
    neutral_norm = np.array([128, 128, 255], dtype=np.uint8)
    bg_neutral_ok = bool(np.all(arr_nrm[~opaque][:, :3] == neutral_norm)) if np.any(~opaque) else True
    nrm_alpha_aligned = bool(np.array_equal(arr_nrm[:, :, 3] > 0, opaque))
    if unit_valid_pct < 99.0:
        failures.append(f"Normal unit vector validity {unit_valid_pct:.2f}% < 99%")
    if not bg_neutral_ok:
        failures.append("Normal transparent background is not neutral (128, 128, 255)")
    if not nrm_alpha_aligned:
        failures.append("Normal alpha mask does not match Albedo silhouette")
    report["normal"] = {
        "unit_valid_pct": round(unit_valid_pct, 2),
        "bg_neutral_ok": bg_neutral_ok,
        "alpha_aligned": nrm_alpha_aligned,
        "nz_min_opaque": round(float(nrm_vec[:, 2].min()), 3),
    }

    # 4. AssetManifest entry validation
    with open(MANIFEST_PATH, "r", encoding="utf-8-sig") as f:
        manifest = json.load(f)
    if sprite_key not in manifest:
        failures.append(f"Missing '{sprite_key}' in asset_manifest.json")
    else:
        me = manifest[sprite_key]
        for rk in ("path", "emissive_path", "normal_path"):
            rp = me.get(rk, "")
            if not rp or not os.path.isfile(res_to_fs(rp)):
                failures.append(f"Manifest '{sprite_key}.{rk}' file missing: {rp}")
        if me.get("hframes") != cols or me.get("vframes") != rows or me.get("frame_w") != cw or me.get("frame_h") != ch:
            failures.append(f"Manifest '{sprite_key}' geometry mismatch")
        if list(me.get("rows", {}).keys())[:0] is not None:
            for st in ("idle", "move", "windup", "attack_phys", "attack_magic", "hit", "death"):
                if st not in me.get("rows", {}):
                    failures.append(f"Manifest '{sprite_key}.rows' missing state '{st}'")

    report["status"] = "PASS" if not failures else "FAIL"
    report["failures"] = failures
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if not failures else 1


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Validate Dark World Boss Factory asset bundle")
    p.add_argument("--boss-config", required=True)
    args = p.parse_args()
    sys.exit(validate(args.boss_config))
