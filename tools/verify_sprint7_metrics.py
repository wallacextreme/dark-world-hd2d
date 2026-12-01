"""Automated Sprint 7 Visual Quality Metrics Auditor."""
from __future__ import annotations

from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
QA_DIR = ROOT / "tools" / "qa_screenshots"
SPRITES_DIR = ROOT / "assets" / "sprites"


def main() -> int:
    screenshots = [
        "sprint7_village_aaa.png",
        "sprint7_library_aaa.png",
        "sprint7_inn_aaa.png",
        "sprint7_blacksmith_aaa.png",
        "sprint7_ruins_aaa.png",
        "sprint7_colosseum_lobby_aaa.png",
        "sprint7_colosseum_battle_behemoth_aaa.png",
        "sprint7_colosseum_battle_phoenix_aaa.png",
    ]
    failed = False
    print("=== Screenshot White-Blowout Audit (R>250 & G>250 & B>250 must be < 2.0%) ===")
    for name in screenshots:
        p = QA_DIR / name
        if not p.exists():
            print(f"  [MISSING] {name}")
            failed = True
            continue
        arr = np.array(Image.open(p).convert("RGB"))
        blown = (arr[:, :, 0] > 250) & (arr[:, :, 1] > 250) & (arr[:, :, 2] > 250)
        pct = float(blown.mean() * 100.0)
        mean_lum = float(arr.mean())
        status = "OK" if pct < 2.0 else "FAIL"
        if status == "FAIL":
            failed = True
        print(f"  [{status}] {name}: white_blowout={pct:.2f}% | mean_rgb={mean_lum:.1f}")

    print("\n=== Boss Pixel-Art Curated Palette Audit (14..48 opaque colors) ===")
    for key in [
        "arena_behemoth",
        "arena_flora",
        "arena_spore",
        "arena_drake",
        "arena_sandlion",
        "arena_leviathan",
        "arena_phoenix",
    ]:
        sp = SPRITES_DIR / f"{key}_sheet.png"
        arr = np.array(Image.open(sp).convert("RGBA"))
        opaque = arr[arr[:, :, 3] > 20][:, :3]
        colors = len(np.unique(opaque.reshape(-1, 3), axis=0))
        lo = 14 if key == "arena_spore" else 18
        ok = lo <= colors <= 48
        if not ok:
            failed = True
        print(f"  [{'OK' if ok else 'FAIL'}] {key}: opaque_colors={colors}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
