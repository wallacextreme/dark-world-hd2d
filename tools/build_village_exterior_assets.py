"""Etapa 2 — Blender 5.3 Architectural Exterior Props & Crisp Pixel Art Generator (Valenfort HD-2D).

Generates:
1. 8 Modular Blender 5.3 .glb architectural & prop models under `res://assets/models/village_ext/`
   with beveled multi-part silhouettes, clean UVs, and material-tagged child meshes matching
   `scripts/world/DioramaMaterials.gd`.
2. Crisp zero-anti-alias pixel-art sprites (`NEAREST`) + synchronized emissive masks under
   `res://assets/sprites/village_ext/` + `tools/qa_screenshots/village_ext_sprites_preview.png`.
3. Updates `res://assets/asset_manifest.json` (`village_ext_*` entries) and `res://ASSETS_CREDITS.md`.

Run:
  python tools/build_village_exterior_assets.py
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
MODELS_EXT_DIR = ROOT / "assets" / "models" / "village_ext"
SPRITES_EXT_DIR = ROOT / "assets" / "sprites" / "village_ext"
QA_DIR = ROOT / "tools" / "qa_screenshots"
MANIFEST_PATH = ROOT / "assets" / "asset_manifest.json"
CREDITS_PATH = ROOT / "ASSETS_CREDITS.md"
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"


# ============================================================================
# STAGE A: BLENDER 5.3 PROCEDURAL ARCHITECTURE & PROPS (.glb)
# ============================================================================
def _blender_build_all() -> None:
    import bpy
    import bmesh
    from mathutils import Euler, Matrix

    MODELS_EXT_DIR.mkdir(parents=True, exist_ok=True)

    def clear_scene() -> None:
        bpy.ops.wm.read_factory_settings(use_empty=True)

    def make_mat(name: str, rgb: Tuple[float, float, float], rough: float = 0.78, met: float = 0.0, em: Tuple[float, float, float] | None = None, em_str: float = 0.0):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
            bsdf.inputs["Roughness"].default_value = rough
            bsdf.inputs["Metallic"].default_value = met
            if em is not None and em_str > 0.0:
                bsdf.inputs["Emission Color"].default_value = (*em, 1.0)
                bsdf.inputs["Emission Strength"].default_value = em_str
        return mat

    def box_uv(bm: bmesh.types.BMesh, scale: float = 0.5) -> None:
        uv_layer = bm.loops.layers.uv.verify()
        for f in bm.faces:
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for l in f.loops:
                co = l.vert.co
                if az >= ax and az >= ay:
                    u, v = co.x * scale, co.y * scale
                elif ax >= ay and ax >= az:
                    u, v = co.y * scale, co.z * scale
                else:
                    u, v = co.x * scale, co.z * scale
                l[uv_layer].uv = (u, v)

    def add_bevel_box(bm: bmesh.types.BMesh, center: Tuple[float, float, float], size: Tuple[float, float, float], bevel: float = 0.03, rot_deg: Tuple[float, float, float] = (0.0, 0.0, 0.0)) -> None:
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        for v in tmp.verts:
            v.co.x *= size[0]
            v.co.y *= size[1]
            v.co.z *= size[2]
        if bevel > 0.002:
            bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=min(bevel, min(size) * 0.35), segments=2, affect="EDGES", clamp_overlap=True)
        rot_m = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
        bmesh.ops.transform(tmp, matrix=Matrix.Translation(center) @ rot_m, verts=tmp.verts)
        m_data = bpy.data.meshes.new("_tmp_copy")
        tmp.to_mesh(m_data)
        tmp.free()
        bm.from_mesh(m_data)
        bpy.data.meshes.remove(m_data)

    def add_cyl(bm: bmesh.types.BMesh, center: Tuple[float, float, float], r1: float, r2: float, h: float, segs: int = 10, rot_deg: Tuple[float, float, float] = (0.0, 0.0, 0.0)) -> None:
        tmp = bmesh.new()
        bmesh.ops.create_cone(tmp, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
        rot_m = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
        bmesh.ops.transform(tmp, matrix=Matrix.Translation(center) @ rot_m, verts=tmp.verts)
        m_data = bpy.data.meshes.new("_tmp_cyl")
        tmp.to_mesh(m_data)
        tmp.free()
        bm.from_mesh(m_data)
        bpy.data.meshes.remove(m_data)

    def add_foliage_card(bm: bmesh.types.BMesh, center: Tuple[float, float, float], w: float, h: float, rot_deg: Tuple[float, float, float]) -> None:
        uv_layer = bm.loops.layers.uv.verify()
        hw, hh = w * 0.5, h * 0.5
        pts = [(-hw, 0.0, -hh), (hw, 0.0, -hh), (hw, 0.0, hh), (-hw, 0.0, hh)]
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        rm = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
        verts = []
        for p in pts:
            co = Matrix.Translation(center) @ rm @ Matrix.Translation(p).to_translation()
            verts.append(bm.verts.new(co))
        f = bm.faces.new(verts)
        for loop, uv in zip(f.loops, uvs):
            loop[uv_layer].uv = uv

    def finish_obj(name: str, bm: bmesh.types.BMesh, mat, preserve_uv: bool = False, uv_scale: float = 0.5) -> None:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if not preserve_uv:
            box_uv(bm, uv_scale)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(mat)

    def export_glb(filename: str) -> None:
        out_p = MODELS_EXT_DIR / filename
        bpy.ops.export_scene.gltf(filepath=str(out_p), export_format="GLB", use_selection=False, export_yup=True)
        print(f"[GLB] Exported {out_p.name} ({out_p.stat().st_size} B)")

    # 1. inn_facade_grand.glb (2.5-story half-timbered tavern/guild facade with balcony, dormer, chimney, glowing windows)
    clear_scene()
    m_stone = make_mat("stone", (0.28, 0.30, 0.36), 0.85)
    m_plaster = make_mat("plaster", (0.72, 0.66, 0.58), 0.72)
    m_timber = make_mat("timber", (0.24, 0.15, 0.10), 0.68)
    m_roof = make_mat("roof", (0.16, 0.20, 0.28), 0.72)
    m_iron = make_mat("iron", (0.14, 0.15, 0.18), 0.45, 0.7)
    m_win = make_mat("windows", (1.0, 0.72, 0.32), 0.3, 0.0, (1.0, 0.68, 0.26), 1.6)
    m_slit = make_mat("lightslit", (1.0, 0.76, 0.36), 0.3, 0.0, (1.0, 0.76, 0.36), 1.4)
    m_door = make_mat("door", (0.22, 0.13, 0.08), 0.65)

    bm_st = bmesh.new()
    add_bevel_box(bm_st, (0.0, 0.0, 1.10), (7.6, 4.6, 2.2), 0.06)
    add_bevel_box(bm_st, (0.0, 0.0, 0.22), (8.0, 4.9, 0.44), 0.05)  # Plinth
    for sx in (-3.65, -1.5, 1.5, 3.65):
        add_bevel_box(bm_st, (sx, 2.28, 1.1), (0.34, 0.22, 2.2), 0.03)  # Quoins/pilasters
    add_bevel_box(bm_st, (2.6, -1.2, 4.8), (0.95, 0.95, 3.8), 0.04)  # Tall Chimney
    add_bevel_box(bm_st, (2.6, -1.2, 6.75), (1.15, 1.15, 0.24), 0.03)
    finish_obj("grand_stone_base", bm_st, m_stone)

    bm_pl = bmesh.new()
    add_bevel_box(bm_pl, (0.0, 0.18, 3.15), (7.9, 4.9, 1.95), 0.05)  # Cantilevered 2nd floor
    finish_obj("grand_plaster_upper", bm_pl, m_plaster)

    bm_tm = bmesh.new()
    for bx in (-3.85, -1.9, 0.0, 1.9, 3.85):
        add_bevel_box(bm_tm, (bx, 2.66, 3.15), (0.18, 0.14, 1.98), 0.015)
    add_bevel_box(bm_tm, (0.0, 2.66, 2.24), (8.05, 0.18, 0.20), 0.02)
    add_bevel_box(bm_tm, (0.0, 2.66, 4.08), (8.05, 0.18, 0.20), 0.02)
    # 2nd-story projecting balcony floor + front beam
    add_bevel_box(bm_tm, (0.0, 3.05, 2.15), (3.4, 0.95, 0.16), 0.02)
    finish_obj("grand_timber_beams", bm_tm, m_timber)

    bm_ir = bmesh.new()
    add_bevel_box(bm_ir, (0.0, 3.48, 2.75), (3.35, 0.08, 0.08), 0.01)
    for rx in (-1.6, -0.8, 0.0, 0.8, 1.6):
        add_bevel_box(bm_ir, (rx, 3.48, 2.48), (0.06, 0.06, 0.56), 0.01)
    finish_obj("grand_iron_rails", bm_ir, m_iron)

    bm_rf = bmesh.new()
    # Steep gable slopes
    add_bevel_box(bm_rf, (0.0, 1.38, 5.15), (8.55, 3.45, 0.22), 0.03, (-34.0, 0.0, 0.0))
    add_bevel_box(bm_rf, (0.0, -1.38, 5.15), (8.55, 3.45, 0.22), 0.03, (34.0, 0.0, 0.0))
    add_bevel_box(bm_rf, (0.0, 0.0, 6.08), (8.65, 0.26, 0.26), 0.03)  # Ridge cap
    # Center Dormer gable
    add_bevel_box(bm_rf, (0.0, 2.15, 5.25), (1.85, 1.25, 1.15), 0.04)
    finish_obj("grand_roof_slate", bm_rf, m_roof)

    bm_wn = bmesh.new()
    for wx in (-2.75, -0.95, 0.95, 2.75):
        add_bevel_box(bm_wn, (wx, 2.68, 3.22), (0.90, 0.10, 0.96), 0.01)
    for wx in (-2.55, 2.55):
        add_bevel_box(bm_wn, (wx, 2.34, 1.25), (0.85, 0.10, 0.88), 0.01)
    add_bevel_box(bm_wn, (0.0, 2.78, 5.20), (0.95, 0.10, 0.65), 0.01)
    finish_obj("grand_windows_panes", bm_wn, m_win)

    bm_dr = bmesh.new()
    add_bevel_box(bm_dr, (0.0, 2.34, 1.05), (1.40, 0.14, 1.90), 0.02)
    finish_obj("grand_door_wood", bm_dr, m_door)

    bm_sl = bmesh.new()
    add_bevel_box(bm_sl, (0.0, 2.46, 0.10), (1.30, 0.16, 0.06), 0.01)
    finish_obj("grand_lightslit_thresh", bm_sl, m_slit)
    export_glb("inn_facade_grand.glb")

    # 2. market_stall_awning.glb (Timber counter, striped red canopy, crates, ceramic amphorae, hanging lantern)
    clear_scene()
    m_wood = make_mat("wood", (0.34, 0.21, 0.12), 0.72)
    m_canopy = make_mat("bannercloth_red", (0.58, 0.14, 0.16), 0.80)
    m_fab = make_mat("fabric", (0.78, 0.70, 0.56), 0.85)
    m_cer = make_mat("ceramic", (0.48, 0.28, 0.18), 0.55)
    m_lamp = make_mat("lamp_glass", (1.0, 0.76, 0.34), 0.2, 0.0, (1.0, 0.72, 0.28), 1.8)

    bm_wd = bmesh.new()
    add_bevel_box(bm_wd, (0.0, 0.0, 0.88), (2.7, 1.15, 0.14), 0.02)  # Counter top
    add_bevel_box(bm_wd, (0.0, 0.0, 0.42), (2.5, 0.96, 0.78), 0.02)  # Base body
    for px, py in ((-1.22, -0.45), (1.22, -0.45), (-1.22, 0.45), (1.22, 0.45)):
        add_bevel_box(bm_wd, (px, py, 1.32), (0.12, 0.12, 2.45), 0.015)
    add_bevel_box(bm_wd, (0.0, 0.55, 2.15), (2.7, 0.10, 0.10), 0.015)  # Eave beam
    # Goods crates on counter
    add_bevel_box(bm_wd, (-0.75, 0.08, 1.10), (0.46, 0.42, 0.30), 0.015, (0, 0, 12))
    finish_obj("market_timber_frame", bm_wd, m_wood)

    bm_cn = bmesh.new()
    add_bevel_box(bm_cn, (0.0, 0.08, 2.38), (2.95, 1.65, 0.08), 0.02, (-18.0, 0.0, 0.0))
    add_bevel_box(bm_cn, (0.0, 0.86, 2.02), (2.95, 0.06, 0.30), 0.015)  # Scallop trim
    finish_obj("market_bannercloth_red", bm_cn, m_canopy)

    bm_fb = bmesh.new()
    for sx in (-0.95, 0.0, 0.95):
        add_bevel_box(bm_fb, (sx, 0.10, 2.41), (0.46, 1.66, 0.09), 0.01, (-18.0, 0.0, 0.0))
    finish_obj("market_fabric_stripes", bm_fb, m_fab)

    bm_cr = bmesh.new()
    add_cyl(bm_cr, (0.65, 0.10, 1.12), 0.16, 0.11, 0.36, 10)
    add_cyl(bm_cr, (0.98, -0.05, 1.08), 0.13, 0.09, 0.28, 10)
    finish_obj("market_ceramic_pots", bm_cr, m_cer)

    bm_lp = bmesh.new()
    add_cyl(bm_lp, (1.15, 0.65, 1.88), 0.09, 0.07, 0.22, 6)
    finish_obj("market_lamp_glass", bm_lp, m_lamp)
    export_glb("market_stall_awning.glb")

    # 3. stone_terrace_stairs.glb (Wide 5-step flagstone stair block + stepped cheek walls & iron finials)
    clear_scene()
    m_st = make_mat("bridge", (0.34, 0.36, 0.42), 0.84)
    m_ir = make_mat("iron", (0.14, 0.15, 0.18), 0.45, 0.7)
    bm_sr = bmesh.new()
    for step in range(5):
        h_val = 0.14 * (step + 1)
        z_c = 0.9 - step * 0.42
        add_bevel_box(bm_sr, (0.0, z_c, h_val * 0.5), (3.4, 0.46, h_val), 0.025)
    for sx in (-1.85, 1.85):
        add_bevel_box(bm_sr, (sx, 0.0, 0.50), (0.36, 2.2, 1.00), 0.03)
        add_bevel_box(bm_sr, (sx, 1.02, 0.65), (0.44, 0.44, 1.30), 0.03)
    finish_obj("stairs_bridge_stone", bm_sr, m_st)
    bm_si = bmesh.new()
    for sx in (-1.85, 1.85):
        add_cyl(bm_si, (sx, 1.02, 1.44), 0.08, 0.02, 0.28, 6)
    finish_obj("stairs_iron_finials", bm_si, m_ir)
    export_glb("stone_terrace_stairs.glb")

    # 4. lantern_garland_span.glb (Two tall poles + catenary cable + 5 hanging glowing amber festival lanterns)
    clear_scene()
    m_tm = make_mat("timber", (0.22, 0.14, 0.09), 0.70)
    m_ir = make_mat("iron", (0.12, 0.14, 0.18), 0.42, 0.7)
    m_lp = make_mat("lamp_glass", (1.0, 0.74, 0.30), 0.15, 0.0, (1.0, 0.70, 0.24), 2.1)

    bm_gp = bmesh.new()
    for sx in (-4.1, 4.1):
        add_cyl(bm_gp, (sx, 0.0, 1.95), 0.13, 0.09, 3.9, 8)
        add_bevel_box(bm_gp, (sx, 0.0, 0.25), (0.36, 0.36, 0.50), 0.03)
    finish_obj("garland_timber_poles", bm_gp, m_tm)

    bm_gi = bmesh.new()
    segs = 12
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        x0 = -4.1 + 8.2 * t0
        x1 = -4.1 + 8.2 * t1
        z0 = 3.72 - 0.52 * (1.0 - (2.0 * t0 - 1.0) ** 2)
        z1 = 3.72 - 0.52 * (1.0 - (2.0 * t1 - 1.0) ** 2)
        mx, mz = (x0 + x1) * 0.5, (z0 + z1) * 0.5
        ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
        seg_len = math.hypot(x1 - x0, z1 - z0) + 0.04
        add_bevel_box(bm_gi, (mx, 0.0, mz), (seg_len, 0.05, 0.05), 0.005, (0.0, -ang, 0.0))
    for lt in (0.16, 0.33, 0.50, 0.67, 0.84):
        lx = -4.1 + 8.2 * lt
        lz = 3.72 - 0.52 * (1.0 - (2.0 * lt - 1.0) ** 2)
        add_bevel_box(bm_gi, (lx, 0.0, lz - 0.12), (0.20, 0.20, 0.06), 0.01)  # Cap
        add_bevel_box(bm_gi, (lx, 0.0, lz - 0.38), (0.18, 0.18, 0.05), 0.01)  # Bottom cap
    finish_obj("garland_iron_cable", bm_gi, m_ir)

    bm_gl = bmesh.new()
    for lt in (0.16, 0.33, 0.50, 0.67, 0.84):
        lx = -4.1 + 8.2 * lt
        lz = 3.72 - 0.52 * (1.0 - (2.0 * lt - 1.0) ** 2)
        add_cyl(bm_gl, (lx, 0.0, lz - 0.25), 0.10, 0.13, 0.22, 6)
    finish_obj("garland_lamp_glass", bm_gl, m_lp)
    export_glb("lantern_garland_span.glb")

    # 5. stone_balustrade_wall.glb (Modular 4.0m carved stone canal parapet + iron railing)
    clear_scene()
    m_st = make_mat("stone", (0.30, 0.32, 0.38), 0.86)
    m_ir = make_mat("iron", (0.14, 0.15, 0.19), 0.45, 0.7)
    bm_bw = bmesh.new()
    add_bevel_box(bm_bw, (0.0, 0.0, 0.18), (4.0, 0.42, 0.36), 0.03)
    add_bevel_box(bm_bw, (0.0, 0.0, 0.88), (4.06, 0.44, 0.14), 0.03)
    for px in (-1.90, 0.0, 1.90):
        add_bevel_box(bm_bw, (px, 0.0, 0.52), (0.46, 0.50, 1.04), 0.03)
    finish_obj("balustrade_stone", bm_bw, m_st)
    bm_bi = bmesh.new()
    for bx in (-1.35, -0.95, -0.55, 0.55, 0.95, 1.35):
        add_cyl(bm_bi, (bx, 0.0, 0.56), 0.035, 0.035, 0.48, 6)
    finish_obj("balustrade_iron_bars", bm_bi, m_ir)
    export_glb("stone_balustrade_wall.glb")

    # 6. village_bench_planter.glb (Carved oak/iron plaza bench + stone planter + wind fern cards)
    clear_scene()
    m_wd = make_mat("wood", (0.34, 0.21, 0.12), 0.72)
    m_ir = make_mat("iron", (0.14, 0.15, 0.19), 0.45, 0.7)
    m_st = make_mat("stone", (0.32, 0.34, 0.40), 0.85)
    m_fn = make_mat("fern", (0.18, 0.38, 0.20), 0.80)
    bm_bn = bmesh.new()
    add_bevel_box(bm_bn, (-0.55, 0.0, 0.44), (1.55, 0.52, 0.08), 0.015)  # Seat
    add_bevel_box(bm_bn, (-0.55, -0.22, 0.76), (1.55, 0.08, 0.36), 0.015, (10.0, 0.0, 0.0))  # Backrest
    finish_obj("bench_wood", bm_bn, m_wd)
    bm_bni = bmesh.new()
    for lx in (-1.22, 0.12):
        add_bevel_box(bm_bni, (lx, 0.0, 0.22), (0.08, 0.48, 0.44), 0.01)
    finish_obj("bench_iron_legs", bm_bni, m_ir)
    bm_pl = bmesh.new()
    add_bevel_box(bm_pl, (0.95, 0.0, 0.28), (0.95, 0.75, 0.56), 0.03)
    add_bevel_box(bm_pl, (0.95, 0.0, 0.56), (1.05, 0.85, 0.10), 0.02)
    finish_obj("planter_stone", bm_pl, m_st)
    bm_fn = bmesh.new()
    add_foliage_card(bm_fn, (0.95, 0.0, 0.92), 0.85, 0.75, (8.0, 0.0, 20.0))
    add_foliage_card(bm_fn, (0.95, 0.0, 0.92), 0.85, 0.75, (-8.0, 0.0, 110.0))
    finish_obj("planter_fern", bm_fn, m_fn, preserve_uv=True)
    export_glb("village_bench_planter.glb")

    # 7. stone_archway_alley.glb (Weathered gothic portal arch + timber buttresses + hanging lantern)
    clear_scene()
    m_st = make_mat("stone", (0.28, 0.30, 0.36), 0.86)
    m_tm = make_mat("timber", (0.24, 0.15, 0.10), 0.72)
    m_lp = make_mat("lamp_glass", (1.0, 0.75, 0.32), 0.2, 0.0, (1.0, 0.72, 0.26), 1.9)
    bm_as = bmesh.new()
    for sx in (-1.65, 1.65):
        add_bevel_box(bm_as, (sx, 0.0, 1.75), (0.68, 0.95, 3.50), 0.04)
        add_bevel_box(bm_as, (sx, 0.0, 0.24), (0.86, 1.10, 0.48), 0.04)
    add_bevel_box(bm_as, (0.0, 0.0, 3.72), (4.20, 1.05, 0.78), 0.05)  # Top lintel
    add_bevel_box(bm_as, (0.0, 0.0, 4.24), (4.45, 1.18, 0.30), 0.04)  # Cornice
    add_bevel_box(bm_as, (0.0, 0.0, 3.30), (0.62, 1.10, 0.42), 0.03)  # Keystone
    finish_obj("alley_stone_arch", bm_as, m_st)
    bm_at = bmesh.new()
    add_bevel_box(bm_at, (0.0, 0.0, 3.32), (2.75, 0.65, 0.18), 0.02)
    finish_obj("alley_timber_lintel", bm_at, m_tm)
    bm_al = bmesh.new()
    add_cyl(bm_al, (0.0, 0.0, 2.95), 0.11, 0.09, 0.26, 6)
    finish_obj("alley_lamp_glass", bm_al, m_lp)
    export_glb("stone_archway_alley.glb")

    # 8. clocktower_silhouette.glb (11m Far-DOF Gothic Town Clocktower with illuminated dial)
    clear_scene()
    m_st = make_mat("stone", (0.22, 0.24, 0.30), 0.88)
    m_tm = make_mat("timber", (0.18, 0.12, 0.09), 0.75)
    m_rf = make_mat("roof", (0.13, 0.17, 0.24), 0.72)
    m_wn = make_mat("windows", (1.0, 0.78, 0.38), 0.25, 0.0, (1.0, 0.74, 0.32), 1.8)
    m_br = make_mat("brass", (0.68, 0.52, 0.22), 0.35, 0.8)

    bm_cs = bmesh.new()
    add_bevel_box(bm_cs, (0.0, 0.0, 3.2), (3.1, 3.1, 6.4), 0.08)
    add_bevel_box(bm_cs, (0.0, 0.0, 0.4), (3.5, 3.5, 0.8), 0.06)
    finish_obj("clocktower_stone_shaft", bm_cs, m_st)

    bm_ct = bmesh.new()
    add_bevel_box(bm_ct, (0.0, 0.0, 7.3), (3.35, 3.35, 1.9), 0.05)  # Belfry stage
    finish_obj("clocktower_timber_belfry", bm_ct, m_tm)

    bm_cr = bmesh.new()
    add_cyl(bm_cr, (0.0, 0.0, 9.75), 2.45, 0.06, 3.2, 4, (0.0, 0.0, 45.0))
    finish_obj("clocktower_roof_spire", bm_cr, m_rf)

    bm_cw = bmesh.new()
    add_cyl(bm_cw, (0.0, 1.72, 7.35), 0.68, 0.68, 0.12, 16, (90.0, 0.0, 0.0))  # Clock face
    add_bevel_box(bm_cw, (0.0, 1.58, 4.6), (0.65, 0.10, 1.35), 0.01)  # Tall lancet window
    finish_obj("clocktower_windows_dial", bm_cw, m_wn)

    bm_cb = bmesh.new()
    add_cyl(bm_cb, (0.0, 1.78, 7.35), 0.78, 0.78, 0.08, 16, (90.0, 0.0, 0.0))
    finish_obj("clocktower_brass_rim", bm_cb, m_br)
    export_glb("clocktower_silhouette.glb")


# ============================================================================
# STAGE B: CRISP CURATED PIXEL-ART SPRITES (NEAREST, ZERO ANTI-ALIASING)
# ============================================================================
def _build_pixel_sprites() -> None:
    import numpy as np
    from PIL import Image, ImageDraw

    SPRITES_EXT_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. village_ext_bush_cluster.png (64x48 layered nocturnal dark-fantasy shrub cluster, binary alpha)
    bw, bh = 64, 48
    bush = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    px = bush.load()
    rng = np.random.default_rng(2026)
    foliage_ramp = [
        (16, 26, 28, 255),   # Deep shadow indigo-teal
        (24, 46, 38, 255),   # Mid shadow forest
        (36, 72, 52, 255),   # Base foliage green
        (56, 102, 68, 255),  # Upper lit leaf
        (88, 134, 88, 255),  # Moonlight crest highlight
    ]
    lobes = [(18, 30, 13, 11), (33, 24, 15, 13), (47, 30, 12, 11), (26, 34, 14, 10), (40, 35, 12, 9)]
    solid = np.zeros((bh, bw), dtype=bool)
    light_val = np.zeros((bh, bw), dtype=np.float32)
    for y in range(bh - 2):
        for x in range(2, bw - 2):
            best_d = 9.0
            best_l = 0.0
            for lx, ly, rx, ry in lobes:
                d = ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2
                if d <= 1.0:
                    solid[y, x] = True
                    # Light from top-left (-x, -y) + cluster volume
                    lv = 0.65 * (1.0 - (y - (ly - ry)) / (2.0 * ry)) + 0.35 * (1.0 - (x - (lx - rx)) / (2.0 * rx))
                    if d < best_d:
                        best_d = d
                        best_l = lv
            if solid[y, x]:
                noise = (int(rng.integers(-1, 2)) * 0.12) + (0.08 if (x + y) % 2 == 0 else -0.04)
                light_val[y, x] = max(0.0, min(1.0, best_l + noise))

    # Draw 1px sel-out dark ink border
    pad = np.pad(solid, 1, mode="constant", constant_values=False)
    outline = (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]) & (~solid)
    for y in range(bh):
        for x in range(bw):
            if outline[y, x]:
                px[x, y] = (14, 18, 24, 255)
            elif solid[y, x]:
                idx = min(len(foliage_ramp) - 1, int(light_val[y, x] * len(foliage_ramp)))
                px[x, y] = foliage_ramp[idx]
    # Add 5 tiny warm lantern-lit berry clusters
    for bx, by in ((24, 21), (36, 19), (44, 28), (19, 28), (31, 27)):
        if solid[by, bx]:
            px[bx, by] = (212, 108, 62, 255)
    bush.save(SPRITES_EXT_DIR / "village_ext_bush_cluster.png", "PNG")

    # 2. village_ext_window_glow_sheet.png + _emissive.png (128x64: 2 paned tavern/guild windows)
    win = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
    wem = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
    dw, de = ImageDraw.Draw(win), ImageDraw.Draw(wem)
    for wx in (0, 64):
        dw.rectangle([wx + 8, 6, wx + 56, 58], fill=(38, 26, 22, 255), outline=(18, 14, 20, 255))
        dw.rectangle([wx + 12, 10, wx + 52, 54], fill=(245, 168, 68, 255))
        dw.rectangle([wx + 16, 14, wx + 48, 36], fill=(255, 214, 128, 255))
        de.rectangle([wx + 12, 10, wx + 52, 54], fill=(255, 178, 72, 255))
        # Dark leaded muntin lattice (both albedo and blocking emissive!)
        for mx in (wx + 25, wx + 39):
            dw.rectangle([mx, 10, mx + 1, 54], fill=(26, 18, 20, 255))
            de.rectangle([mx, 10, mx + 1, 54], fill=(0, 0, 0, 0))
        for my in (24, 39):
            dw.rectangle([wx + 12, my, wx + 52, my + 1], fill=(26, 18, 20, 255))
            de.rectangle([wx + 12, my, wx + 52, my + 1], fill=(0, 0, 0, 0))
    win.save(SPRITES_EXT_DIR / "village_ext_window_glow_sheet.png", "PNG")
    wem.save(SPRITES_EXT_DIR / "village_ext_window_glow_sheet_emissive.png", "PNG")

    # 3. village_ext_hanging_lantern.png + _emissive.png (32x48)
    lan = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    lem = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    dl, dle = ImageDraw.Draw(lan), ImageDraw.Draw(lem)
    dl.rectangle([15, 2, 16, 12], fill=(28, 30, 38, 255))  # Chain
    dl.polygon([(8, 18), (16, 11), (24, 18)], fill=(36, 38, 48, 255), outline=(16, 16, 24, 255))  # Hood
    dl.rectangle([10, 18, 22, 34], fill=(255, 174, 62, 255), outline=(28, 24, 30, 255))  # Amber glass
    dl.rectangle([13, 21, 19, 30], fill=(255, 232, 152, 255))  # Inner flame
    dl.rectangle([15, 18, 16, 34], fill=(28, 26, 34, 255))  # Cage bar
    dl.rectangle([10, 34, 22, 37], fill=(32, 34, 42, 255))  # Base
    dle.rectangle([11, 19, 21, 33], fill=(255, 184, 72, 255))
    dle.rectangle([15, 19, 16, 33], fill=(0, 0, 0, 0))
    lan.save(SPRITES_EXT_DIR / "village_ext_hanging_lantern.png", "PNG")
    lem.save(SPRITES_EXT_DIR / "village_ext_hanging_lantern_emissive.png", "PNG")

    # 4. village_ext_banner_crest.png (32x64 crimson-gold Valenfort banner)
    ban = Image.new("RGBA", (32, 64), (0, 0, 0, 0))
    db = ImageDraw.Draw(ban)
    db.rectangle([4, 4, 27, 6], fill=(168, 128, 56, 255), outline=(24, 18, 24, 255))  # Crossbar
    db.polygon([(7, 7), (24, 7), (24, 48), (15, 58), (7, 48)], fill=(122, 26, 34, 255), outline=(22, 16, 24, 255))
    db.polygon([(9, 9), (22, 9), (22, 46), (15, 54), (9, 46)], outline=(214, 168, 72, 255))
    db.polygon([(15, 16), (20, 26), (15, 36), (11, 26)], fill=(238, 194, 92, 255))
    ban.save(SPRITES_EXT_DIR / "village_ext_banner_crest.png", "PNG")

    # Build clean 2x preview plate for visual inspection
    prev = Image.new("RGB", (680, 180), (22, 26, 38))
    dp = ImageDraw.Draw(prev)
    dp.text((12, 10), "VILLAGE EXTERIOR PIXEL ART SPRITES (NEAREST 2x)", fill=(245, 224, 150))
    items = [
        ("Bush Cluster", SPRITES_EXT_DIR / "village_ext_bush_cluster.png", 12),
        ("Windows", SPRITES_EXT_DIR / "village_ext_window_glow_sheet.png", 164),
        ("Window Em", SPRITES_EXT_DIR / "village_ext_window_glow_sheet_emissive.png", 320),
        ("Lantern", SPRITES_EXT_DIR / "village_ext_hanging_lantern.png", 476),
        ("Banner", SPRITES_EXT_DIR / "village_ext_banner_crest.png", 568),
    ]
    for label, p, x0 in items:
        im = Image.open(p).convert("RGBA")
        im2 = im.resize((im.width * 2, im.height * 2), Image.Resampling.NEAREST)
        prev.paste(im2, (x0, 38), im2)
        dp.text((x0, 158), label, fill=(180, 220, 255))
    prev.save(QA_DIR / "village_ext_sprites_preview.png", "PNG")

    # Register sprite entries in assets/asset_manifest.json (preserving existing entries)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8-sig"))
    manifest["village_ext_bush"] = {"path": "res://assets/sprites/village_ext/village_ext_bush_cluster.png", "width": 64, "height": 48, "frame_w": 64, "frame_h": 48, "hframes": 1, "vframes": 1}
    manifest["village_ext_window"] = {"path": "res://assets/sprites/village_ext/village_ext_window_glow_sheet.png", "emissive_path": "res://assets/sprites/village_ext/village_ext_window_glow_sheet_emissive.png", "width": 128, "height": 64, "frame_w": 64, "frame_h": 64, "hframes": 2, "vframes": 1}
    manifest["village_ext_lantern"] = {"path": "res://assets/sprites/village_ext/village_ext_hanging_lantern.png", "emissive_path": "res://assets/sprites/village_ext/village_ext_hanging_lantern_emissive.png", "width": 32, "height": 48, "frame_w": 32, "frame_h": 48, "hframes": 1, "vframes": 1}
    manifest["village_ext_banner"] = {"path": "res://assets/sprites/village_ext/village_ext_banner_crest.png", "width": 32, "height": 64, "frame_w": 32, "frame_h": 64, "hframes": 1, "vframes": 1}
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    cred_line = "- **Vila Exterior HD-2D Valenfort (`res://assets/models/village_ext/*.glb` & `res://assets/sprites/village_ext/*.png`, `CC0 1.0`):** Arquitetura modular (fachada enxaimel 2,5 andares, barracas de mercado, escadarias, muretas com grade de ferro, arcos, bancos com jardineira, cordas de lanternas e torre do relógio) gerada proceduralmente no Blender 5.3 + pixel art `NEAREST` em `tools/build_village_exterior_assets.py` (inspirada por composições em `references/village_exterior_refs/`, sem importação de assets de terceiros)."
    ctxt = CREDITS_PATH.read_text(encoding="utf-8")
    if "Vila Exterior HD-2D Valenfort" not in ctxt:
        CREDITS_PATH.write_text(ctxt.rstrip() + "\n" + cred_line + "\n", encoding="utf-8")

    print("[PIXELS] Generated village_ext sprites, preview, manifest, and credits.")


def main() -> int:
    if "--blender-stage" in sys.argv:
        _blender_build_all()
        return 0

    _build_pixel_sprites()
    cmd = [BLENDER_EXE, "-b", "--gpu-backend", "opengl", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", "--blender-stage"]
    res = subprocess.run(cmd, check=False)
    return res.returncode


if __name__ == "__main__":
    raise SystemExit(main())
