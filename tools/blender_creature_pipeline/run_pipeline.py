"""Main runner invoked by Blender 5.3 (--background --gpu-backend opengl) to build, export, and render creatures."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

ROOT_DIR = PIPELINE_DIR.parent.parent

from blender_core import MaterialFactory, export_and_render_creature, reset_scene  # noqa: E402
from pilot_builders import PILOT_REGISTRY  # noqa: E402

ALL_BUILDERS = dict(PILOT_REGISTRY)
for mod_name, reg_attr in [
    ("common_builders", "COMMON_REGISTRY"),
    ("colosseum_builders", "COLOSSEUM_REGISTRY"),
    ("fosso_builders", "FOSSO_REGISTRY"),
    ("torre_builders", "TORRE_REGISTRY"),
]:
    try:
        mod = __import__(mod_name)
        ALL_BUILDERS.update(getattr(mod, reg_attr, {}))
    except ImportError:
        pass


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Dark World HD-2D Creature Production Pipeline")
    parser.add_argument("--ids", type=str, required=True, help="Comma-separated creature IDs to process")
    parser.add_argument("--no-bake", action="store_true", help="Only render in Blender; skip invoking system python baker")
    return parser.parse_args(argv)


def main() -> int:
    args = parse_args()
    ids = [s.strip() for s in args.ids.split(",") if s.strip()]
    bake_jobs = []

    for cid in ids:
        if cid not in ALL_BUILDERS:
            print(f"[PIPELINE ERROR] Unknown creature id: {cid}")
            return 1
        spec = ALL_BUILDERS[cid]
        cell_size = int(spec["cell"])
        render_size = 256
        is_floating = bool(spec.get("floating", False))
        palette_colors = int(spec.get("palette", 24))

        print(f"\n=== [BLENDER PIPELINE] Building {cid} ({cell_size}px -> render {render_size}px) ===")
        scene = reset_scene()
        mats = MaterialFactory()
        rig, actions_meta, accent_hex = spec["fn"](mats)

        out_models_dir = ROOT_DIR / "assets" / "models" / "enemies" / cid
        out_blend_dir = ROOT_DIR / "assets" / "models" / "enemies_blend" / cid
        gdign_blend = ROOT_DIR / "assets" / "models" / "enemies_blend" / ".gdignore"
        if not gdign_blend.exists():
            gdign_blend.parent.mkdir(parents=True, exist_ok=True)
            gdign_blend.write_text("# Ignore raw .blend sources from Godot importer (.glb is imported instead)\n", encoding="utf-8")
        temp_render_dir = PIPELINE_DIR / "_temp_renders" / cid

        export_and_render_creature(
            scene=scene,
            rig=rig,
            mat_factory=mats,
            actions_meta=actions_meta,
            out_dir_models=out_models_dir,
            temp_render_dir=temp_render_dir,
            render_size=render_size,
            accent_hex=accent_hex,
            out_dir_blend=out_blend_dir,
        )

        bake_jobs.append({
            "id": cid,
            "cell": cell_size,
            "floating": is_floating,
            "palette": palette_colors,
            "temp_render_dir": str(temp_render_dir),
        })

    queue_path = PIPELINE_DIR / "_bake_queue.json"
    queue_path.write_text(json.dumps(bake_jobs, indent=2), encoding="utf-8")
    print(f"\n=== BLENDER RENDERS READY ({len(bake_jobs)} creatures) -> {queue_path} ===")

    if not args.no_bake:
        res = subprocess.run(
            ["python", str(PIPELINE_DIR / "pixel_art_baker.py"), "--manifest", str(queue_path)],
            check=False,
        )
        return int(res.returncode)
    return 0


if __name__ == "__main__":
    sys.exit(main())
