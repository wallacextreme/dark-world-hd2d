"""
Dark World — Battle Visual Remaster Comparison & Quantitative Delta Generator
Builds:
  - tools/qa_screenshots/remaster_comparison_main.png (ANTES vs DEPOIS Ultra)
  - tools/qa_screenshots/remaster_comparison_boss.png (ANTES vs DEPOIS Boss Colosso)
  - tools/qa_screenshots/remaster_showcase_grid.png   (2x3 grid: Ultra, Leve, Physical, Magic, Break, Limit Break)
Prints quantitative delta table from metrics.json files.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
QA_DIR = ROOT / "tools" / "qa_screenshots"
BASE_DIR = QA_DIR / "remaster_baseline"
AFTER_DIR = QA_DIR / "remaster_after"
PERF_BEFORE_DIR = QA_DIR / "perf_before"
PERF_AFTER_DIR = QA_DIR / "perf_after"
PERF_REPORT_DIR = QA_DIR / "perf_report"
DOCS_PERF_DIR = ROOT / "docs" / "performance_1_1"


def _load_font(size: int = 20) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in (
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\consola.ttf",
    ):
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def _label_banner(img: Image.Image, text: str, bg_color: tuple[int, int, int, int]) -> Image.Image:
    out = img.convert("RGBA").copy()
    draw = ImageDraw.Draw(out, "RGBA")
    font = _load_font(22)
    draw.rectangle([0, 0, out.width, 38], fill=bg_color)
    draw.text((16, 7), text, fill=(248, 240, 214, 255), font=font)
    return out.convert("RGB")


def _make_side_by_side(before_p: Path, after_p: Path, out_p: Path, title_l: str, title_r: str) -> None:
    if not before_p.exists() or not after_p.exists():
        print(f"[SKIP] Missing pair: {before_p.name} / {after_p.name}")
        return
    im_l = Image.open(before_p).convert("RGB")
    im_r = Image.open(after_p).convert("RGB")
    w, h = 960, 540
    im_l = _label_banner(im_l.resize((w, h), Image.Resampling.LANCZOS), title_l, (46, 20, 24, 215))
    im_r = _label_banner(im_r.resize((w, h), Image.Resampling.LANCZOS), title_r, (20, 40, 30, 215))
    canvas = Image.new("RGB", (w * 2 + 8, h), (18, 18, 24))
    canvas.paste(im_l, (0, 0))
    canvas.paste(im_r, (w + 8, 0))
    canvas.save(out_p)
    print(f"[OK] Saved {out_p.name} ({canvas.width}x{canvas.height})")


def _make_showcase_grid() -> None:
    limit_path = QA_DIR / "qa_wallace_limit_cutin.png"
    if not limit_path.exists():
        limit_path = AFTER_DIR / "after_limit_break.png"
    items = [
        (AFTER_DIR / "after_main_ultra.png", "ULTRA (D3D12) — Terraço Valenfort"),
        (AFTER_DIR / "after_main_leve.png", "LEVE (F1) — Sem God-Rays / Sombras Din."),
        (AFTER_DIR / "after_physical_attack.png", "Ataque Físico — Windup + Slash + Faíscas"),
        (AFTER_DIR / "after_magic_spell.png", "Magia Elemental Boost Lv.2"),
        (AFTER_DIR / "after_break_shatter.png", "BREAK! — Estilhaço Cristalino"),
        (limit_path, "LIMIT BREAK — Cut-In & Clima Dramático"),
    ]
    cw, ch = 640, 360
    pad = 8
    grid = Image.new("RGB", (cw * 2 + pad * 3, ch * 3 + pad * 4), (12, 13, 18))
    for idx, (p, caption) in enumerate(items):
        if not p.exists():
            continue
        im = Image.open(p).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        im = _label_banner(im, caption, (14, 18, 28, 210))
        col = idx % 2
        row = idx // 2
        grid.paste(im, (pad + col * (cw + pad), pad + row * (ch + pad)))
    out_p = QA_DIR / "remaster_showcase_grid.png"
    grid.save(out_p)
    print(f"[OK] Saved {out_p.name} ({grid.width}x{grid.height})")


def _print_contrast(img_path: Path, tag: str) -> None:
    if not img_path.exists():
        return
    arr = np.array(Image.open(img_path).convert("RGB"), dtype=np.float32)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    p10 = float(np.percentile(lum, 10))
    p95 = float(np.percentile(lum, 95))
    mean = float(lum.mean())
    print(f"  {tag:24s} lum_mean={mean:5.1f} | P10={p10:4.1f} | P95={p95:5.1f} | ratio={p95/max(1.0, p10):5.2f}x")


def _build_perf_report() -> int:
    mb_path = PERF_BEFORE_DIR / "metrics_before.json"
    ma_path = PERF_AFTER_DIR / "metrics_after.json"
    if not mb_path.exists() or not ma_path.exists():
        print("[ERROR] Missing metrics_before.json or metrics_after.json")
        return 1

    PERF_REPORT_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_PERF_DIR.mkdir(parents=True, exist_ok=True)

    mb = json.loads(mb_path.read_text(encoding="utf-8"))
    ma = json.loads(ma_path.read_text(encoding="utf-8"))
    b_sc = mb.get("scenarios", {})
    a_sc = ma.get("scenarios", {})

    order = [
        ("main_ultra", "MainWorld Ultra"),
        ("main_leve", "MainWorld Leve (F1)"),
        ("boss_colosso", "Boss Colosso"),
        ("physical_attack", "Ataque Físico"),
        ("magic_spell", "Magia (Boost Lv.2)"),
        ("break_shatter", "BREAK! Shatter"),
        ("limit_break", "Limit Break"),
    ]

    comparison: dict = {
        "meta_before": mb.get("meta", {}),
        "meta_after": ma.get("meta", {}),
        "scenarios": {},
    }
    print("\n=== PERFORMANCE 1.1 BEFORE vs AFTER (D3D12 1280x720) ===")
    for key, label in order:
        b = b_sc.get(key)
        a = a_sc.get(key)
        if not b or not a:
            continue
        fps_gain_pct = ((a["median_fps"] - b["median_fps"]) / max(0.001, b["median_fps"])) * 100.0
        p95_delta_pct = ((a["p95_frame_ms"] - b["p95_frame_ms"]) / max(0.001, b["p95_frame_ms"])) * 100.0
        dc_delta = int(a["draw_calls"]) - int(b["draw_calls"])
        vram_delta = float(a["video_mem_mb"]) - float(b["video_mem_mb"])
        comparison["scenarios"][key] = {
            "label": label,
            "fps_before": b["median_fps"],
            "fps_after": a["median_fps"],
            "fps_gain_pct": round(fps_gain_pct, 1),
            "p95_before_ms": b["p95_frame_ms"],
            "p95_after_ms": a["p95_frame_ms"],
            "p95_delta_pct": round(p95_delta_pct, 1),
            "low_1pct_before_fps": b["fps_1pct_low"],
            "low_1pct_after_fps": a["fps_1pct_low"],
            "gpu_before_ms": b["avg_gpu_render_ms"],
            "gpu_after_ms": a["avg_gpu_render_ms"],
            "cpu_before_ms": b["avg_cpu_render_ms"],
            "cpu_after_ms": a["avg_cpu_render_ms"],
            "dc_before": b["draw_calls"],
            "dc_after": a["draw_calls"],
            "dc_delta": dc_delta,
            "vram_before_mb": b["video_mem_mb"],
            "vram_after_mb": a["video_mem_mb"],
            "vram_delta_mb": round(vram_delta, 1),
            "blowout_before_pct": b.get("visual", {}).get("white_blowout_pct", 0.0),
            "blowout_after_pct": a.get("visual", {}).get("white_blowout_pct", 0.0),
            "blue_ratio_before": b.get("visual", {}).get("blue_ratio", 0.0),
            "blue_ratio_after": a.get("visual", {}).get("blue_ratio", 0.0),
        }
        print(
            f"[{key:15s}] FPS {b['median_fps']:5.2f} -> {a['median_fps']:5.2f} ({fps_gain_pct:+5.1f}%) | "
            f"P95 {b['p95_frame_ms']:6.2f} -> {a['p95_frame_ms']:6.2f}ms | "
            f"1%low {b['fps_1pct_low']:5.2f} -> {a['fps_1pct_low']:5.2f} | "
            f"DC {b['draw_calls']} -> {a['draw_calls']} ({dc_delta:+d}) | "
            f"VRAM {b['video_mem_mb']:.1f} -> {a['video_mem_mb']:.1f}MB"
        )

    # Build side-by-side comparison pairs & 2x3 visual preservation showcase grid
    pairs = [
        ("before_main_ultra.png", "after_main_ultra.png", "perf_cmp_ultra.png", "ANTES — Valenfort Ultra", "DEPOIS — Valenfort Ultra (+Perf 1.1)"),
        ("before_main_leve.png", "after_main_leve.png", "perf_cmp_leve.png", "ANTES — Valenfort Leve", "DEPOIS — Valenfort Leve (+Perf 1.1)"),
        ("before_boss_colosso.png", "after_boss_colosso.png", "perf_cmp_boss.png", "ANTES — Boss Colosso Ultra", "DEPOIS — Boss Colosso Ultra (+Perf 1.1)"),
    ]
    for bf, af, of, tl, tr in pairs:
        _make_side_by_side(PERF_BEFORE_DIR / bf, PERF_AFTER_DIR / af, PERF_REPORT_DIR / of, tl, tr)
        out_src = PERF_REPORT_DIR / of
        if out_src.exists():
            shutil.copy2(out_src, DOCS_PERF_DIR / of)

    # 2x3 grid: top 3 rows show Before vs After pairs stacked vertically? Even cleaner: 2 cols x 3 rows of (Ultra After, Leve After, Boss After, Physical After, Magic After, Break After)
    # Better yet: 2 cols x 4 rows? Let's make a crisp 1928x1100 2x2+bottom grid: Ultra(B/A), Leve(B/A), Boss(B/A), plus Action 4-strip!
    cw, ch, pad = 640, 360, 8
    grid_items = [
        (PERF_BEFORE_DIR / "before_main_ultra.png", f"ANTES Ultra — {b_sc['main_ultra']['median_fps']:.2f} FPS | {b_sc['main_ultra']['draw_calls']} DC"),
        (PERF_AFTER_DIR / "after_main_ultra.png", f"DEPOIS Ultra — {a_sc['main_ultra']['median_fps']:.2f} FPS | {a_sc['main_ultra']['draw_calls']} DC"),
        (PERF_BEFORE_DIR / "before_main_leve.png", f"ANTES Leve — {b_sc['main_leve']['median_fps']:.2f} FPS | {b_sc['main_leve']['draw_calls']} DC"),
        (PERF_AFTER_DIR / "after_main_leve.png", f"DEPOIS Leve — {a_sc['main_leve']['median_fps']:.2f} FPS | {a_sc['main_leve']['draw_calls']} DC"),
        (PERF_BEFORE_DIR / "before_boss_colosso.png", f"ANTES Boss — {b_sc['boss_colosso']['median_fps']:.2f} FPS | {b_sc['boss_colosso']['draw_calls']} DC"),
        (PERF_AFTER_DIR / "after_boss_colosso.png", f"DEPOIS Boss — {a_sc['boss_colosso']['median_fps']:.2f} FPS | {a_sc['boss_colosso']['draw_calls']} DC"),
    ]
    grid = Image.new("RGB", (cw * 2 + pad * 3, ch * 3 + pad * 4), (12, 13, 18))
    for idx, (p, caption) in enumerate(grid_items):
        if not p.exists():
            continue
        bg = (48, 22, 26, 220) if idx % 2 == 0 else (18, 44, 30, 220)
        im = _label_banner(Image.open(p).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS), caption, bg)
        col = idx % 2
        row = idx // 2
        grid.paste(im, (pad + col * (cw + pad), pad + row * (ch + pad)))
    grid_out = PERF_REPORT_DIR / "performance_showcase_grid.png"
    grid.save(grid_out)
    shutil.copy2(grid_out, DOCS_PERF_DIR / "performance_showcase_grid.png")
    print(f"[OK] Saved {grid_out.name} ({grid.width}x{grid.height})")

    # Actions 2x2 preservation grid
    ac_items = [
        (PERF_AFTER_DIR / "after_physical_attack.png", f"Físico — {a_sc['physical_attack']['median_fps']:.2f} FPS | P95 {a_sc['physical_attack']['p95_frame_ms']:.1f}ms"),
        (PERF_AFTER_DIR / "after_magic_spell.png", f"Magia — {a_sc['magic_spell']['median_fps']:.2f} FPS | P95 {a_sc['magic_spell']['p95_frame_ms']:.1f}ms"),
        (PERF_AFTER_DIR / "after_break_shatter.png", f"BREAK! — {a_sc['break_shatter']['median_fps']:.2f} FPS | P95 {a_sc['break_shatter']['p95_frame_ms']:.1f}ms"),
        (PERF_AFTER_DIR / "after_limit_break.png", f"Limit Break — {a_sc['limit_break']['median_fps']:.2f} FPS | P95 {a_sc['limit_break']['p95_frame_ms']:.1f}ms"),
    ]
    ac_grid = Image.new("RGB", (cw * 2 + pad * 3, ch * 2 + pad * 3), (12, 13, 18))
    for idx, (p, caption) in enumerate(ac_items):
        if not p.exists():
            continue
        im = _label_banner(Image.open(p).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS), caption, (16, 22, 36, 220))
        ac_grid.paste(im, (pad + (idx % 2) * (cw + pad), pad + (idx // 2) * (ch + pad)))
    ac_out = PERF_REPORT_DIR / "performance_actions_grid.png"
    ac_grid.save(ac_out)
    shutil.copy2(ac_out, DOCS_PERF_DIR / "performance_actions_grid.png")
    print(f"[OK] Saved {ac_out.name} ({ac_grid.width}x{ac_grid.height})")

    comp_json = json.dumps(comparison, indent=2, ensure_ascii=False) + "\n"
    for target_dir in (PERF_REPORT_DIR, DOCS_PERF_DIR):
        shutil.copy2(mb_path, target_dir / "metrics_before.json")
        shutil.copy2(ma_path, target_dir / "metrics_after.json")
        (target_dir / "performance_comparison.json").write_text(comp_json, encoding="utf-8")
    print(f"[OK] Saved JSON metrics to {DOCS_PERF_DIR}")
    return 0


def main() -> int:
    if "--perf" in sys.argv:
        return _build_perf_report()
    _make_side_by_side(
        BASE_DIR / "baseline_main_ultra.png",
        AFTER_DIR / "after_main_ultra.png",
        QA_DIR / "remaster_comparison_main.png",
        "ANTES — Valenfort Ultra (Baseline)",
        "DEPOIS — Valenfort Ultra (Remaster AAA)",
    )
    _make_side_by_side(
        BASE_DIR / "baseline_boss_colosso.png",
        AFTER_DIR / "after_boss_colosso.png",
        QA_DIR / "remaster_comparison_boss.png",
        "ANTES — Colosso Magitek (Baseline)",
        "DEPOIS — Colosso Magitek (Remaster AAA)",
    )
    _make_showcase_grid()

    bm_path = BASE_DIR / "metrics.json"
    am_path = AFTER_DIR / "metrics.json"
    if bm_path.exists() and am_path.exists():
        bm = json.loads(bm_path.read_text(encoding="utf-8"))
        am = json.loads(am_path.read_text(encoding="utf-8"))
        print("\n=== PERFORMANCE & COLOR DELTA (BASELINE vs REMASTER) ===")
        for key in ("main_ultra", "main_leve", "boss_colosso"):
            b = bm["captures"].get(key)
            a = am["captures"].get(key)
            if not b or not a:
                continue
            dt_pct = ((a["avg_frame_ms"] - b["avg_frame_ms"]) / max(0.001, b["avg_frame_ms"])) * 100.0
            print(
                f"[{key}] FPS: {b['avg_fps']:.2f} -> {a['avg_fps']:.2f} | "
                f"ms: {b['avg_frame_ms']:.2f} -> {a['avg_frame_ms']:.2f} ({dt_pct:+.1f}%) | "
                f"DC: {b['draw_calls']} -> {a['draw_calls']} | "
                f"VRAM: {b['vram_mb']:.1f} -> {a['vram_mb']:.1f} MB | "
                f"Blowout: {b['white_blowout_pct']:.3f}% -> {a['white_blowout_pct']:.3f}% | "
                f"BlueRatio: {b['blue_ratio']:.3f} -> {a['blue_ratio']:.3f}"
            )
    print("\n=== LUMINANCE & CONTRAST ===")
    for p, t in [
        (BASE_DIR / "baseline_main_ultra.png", "Base Main Ultra"),
        (AFTER_DIR / "after_main_ultra.png", "After Main Ultra"),
        (BASE_DIR / "baseline_boss_colosso.png", "Base Boss Colosso"),
        (AFTER_DIR / "after_boss_colosso.png", "After Boss Colosso"),
    ]:
        _print_contrast(p, t)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
