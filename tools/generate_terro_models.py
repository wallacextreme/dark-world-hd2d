"""Terro Expansion — Blender 5.3 Sculpted HD-2D Models (.glb).

Exports 10 UV-mapped low-poly sculpted models into res://assets/models/terro/:
Hub:
  1. terro_portal_fosso.glb
  2. terro_portal_torre.glb
  3. terro_sanctuary_obelisk.glb
  4. terro_floor_dais.glb
Modular Kits (Fosso & Torre):
  5. fosso_cavern_arch.glb
  6. fosso_rock_pillar.glb
  7. fosso_crystal_cluster.glb
  8. torre_celestial_arch.glb
  9. torre_marble_pillar.glb
 10. torre_brass_brazier.glb
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "models" / "terro"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(
    name: str,
    base_color: tuple,
    roughness: float = 0.78,
    metallic: float = 0.0,
    emission: tuple | None = None,
    emission_strength: float = 0.0,
):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission is not None and emission_strength > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def box_project_uvs(bm: bmesh.types.BMesh, tex_scale: float = 0.45) -> None:
    uv_layer = bm.loops.layers.uv.verify()
    for face in bm.faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * tex_scale, co.y * tex_scale
            elif ax >= ay and ax >= az:
                u, v = co.y * tex_scale, co.z * tex_scale
            else:
                u, v = co.x * tex_scale, co.z * tex_scale
            loop[uv_layer].uv = (u, v)


def finalize_obj(bm: bmesh.types.BMesh, name: str, mat, origin: tuple = (0.0, 0.0, 0.0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    box_project_uvs(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = origin
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def add_box(bm: bmesh.types.BMesh, center: tuple, size: tuple, rot_x: float = 0.0, rot_y: float = 0.0, rot_z: float = 0.0) -> None:
    ret = bmesh.ops.create_cube(bm, size=1.0)
    rot_m = Euler((rot_x, rot_y, rot_z), "XYZ").to_matrix().to_4x4()
    cx, cy, cz = center
    sx, sy, sz = size
    for v in ret["verts"]:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
        if rot_x != 0.0 or rot_y != 0.0 or rot_z != 0.0:
            v.co = rot_m @ v.co
        v.co.x += cx
        v.co.y += cy
        v.co.z += cz


def add_cyl(
    bm: bmesh.types.BMesh,
    center: tuple,
    r1: float,
    r2: float,
    depth: float,
    segs: int = 8,
    rot_x: float = 0.0,
    rot_y: float = 0.0,
    rot_z: float = 0.0,
) -> None:
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    rot_m = Euler((rot_x, rot_y, rot_z), "XYZ").to_matrix().to_4x4()
    cx, cy, cz = center
    for v in ret["verts"]:
        if rot_x != 0.0 or rot_y != 0.0 or rot_z != 0.0:
            v.co = rot_m @ v.co
        v.co.x += cx
        v.co.y += cy
        v.co.z += cz


def export_glb(filename: str) -> None:
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / filename),
        export_format="GLB",
        use_selection=False,
        export_apply=True,
    )


def build_portal_fosso() -> None:
    clear_scene()
    m_obs = make_material("FossoObsidian", (0.14, 0.13, 0.17), roughness=0.72, metallic=0.15)
    m_dark = make_material("FossoBasalt", (0.24, 0.22, 0.27), roughness=0.86)
    m_rune = make_material("FossoCrimsonRune", (0.92, 0.20, 0.24), roughness=0.28, emission=(1.0, 0.18, 0.22), emission_strength=2.6)

    bm_b = bmesh.new()
    # Base jagged stone sill + twin rocky jamb piers + angled crown
    add_box(bm_b, (0.0, 0.0, 0.08), (3.8, 1.35, 0.16))
    add_box(bm_b, (0.0, -0.30, 0.03), (2.7, 0.65, 0.08))
    for sx in (-1.32, 1.32):
        add_box(bm_b, (sx, 0.0, 1.50), (0.76, 0.96, 2.85))
        add_box(bm_b, (sx * 1.15, 0.12, 0.72), (0.48, 0.72, 1.44), rot_z=0.08 * (-1 if sx > 0 else 1))
    add_box(bm_b, (0.0, 0.0, 3.08), (3.45, 1.05, 0.56))
    add_box(bm_b, (0.0, 0.0, 3.55), (2.40, 0.86, 0.44))
    finalize_obj(bm_b, "FossoPortal_Basalt", m_dark)

    bm_o = bmesh.new()
    for i, ang in enumerate((-0.42, -0.18, 0.18, 0.42)):
        px = math.sin(ang) * 1.55
        pz = 3.25 + (0.42 if abs(ang) < 0.25 else 0.15)
        add_cyl(bm_o, (px, -0.05, pz), 0.24, 0.03, 0.95, segs=6, rot_y=-ang * 0.6)
    add_box(bm_o, (0.0, 0.0, 2.75), (2.20, 0.68, 0.30))
    finalize_obj(bm_o, "FossoPortal_ObsidianSpikes", m_obs)

    bm_r = bmesh.new()
    for sx in (-1.32, 1.32):
        for rz in (0.75, 1.45, 2.15):
            add_box(bm_r, (sx, -0.49, rz), (0.34, 0.06, 0.22))
    add_box(bm_r, (0.0, -0.54, 3.12), (0.46, 0.08, 0.46), rot_y=math.pi * 0.25)
    finalize_obj(bm_r, "FossoPortal_Runes", m_rune)
    export_glb("terro_portal_fosso.glb")


def build_portal_torre() -> None:
    clear_scene()
    m_marble = make_material("TorreMarble", (0.82, 0.80, 0.76), roughness=0.45)
    m_gold = make_material("TorreBrass", (0.86, 0.68, 0.30), roughness=0.28, metallic=0.82)
    m_cyan = make_material("TorreCelestialRune", (0.42, 0.88, 1.0), roughness=0.22, emission=(0.35, 0.85, 1.0), emission_strength=2.5)

    bm_m = bmesh.new()
    # Stepped marble plinth + fluted columns + triumphal lintel
    add_box(bm_m, (0.0, 0.0, 0.10), (3.9, 1.45, 0.20))
    add_box(bm_m, (0.0, -0.35, 0.05), (2.9, 0.80, 0.10))
    for sx in (-1.30, 1.30):
        add_box(bm_m, (sx, 0.0, 0.32), (0.88, 0.98, 0.34))
        add_cyl(bm_m, (sx, 0.0, 1.72), 0.34, 0.31, 2.50, segs=12)
        add_box(bm_m, (sx, 0.0, 3.04), (0.90, 0.98, 0.26))
    add_box(bm_m, (0.0, 0.0, 3.34), (3.60, 1.06, 0.42))
    add_box(bm_m, (0.0, 0.0, 3.74), (2.70, 0.88, 0.36))
    finalize_obj(bm_m, "TorrePortal_Marble", m_marble)

    bm_g = bmesh.new()
    for sx in (-1.30, 1.30):
        add_box(bm_g, (sx, -0.46, 1.72), (0.16, 0.08, 2.25))
    add_box(bm_g, (0.0, -0.48, 3.35), (2.40, 0.12, 0.16))
    # Solar halo arcs
    for k in range(7):
        ang = -1.05 + k * (2.10 / 6.0)
        hx = math.sin(ang) * 1.02
        hz = 3.92 + math.cos(ang) * 0.52
        add_box(bm_g, (hx, 0.0, hz), (0.34, 0.18, 0.22), rot_y=-ang)
    finalize_obj(bm_g, "TorrePortal_GoldTrim", m_gold)

    bm_c = bmesh.new()
    add_box(bm_c, (0.0, -0.54, 3.74), (0.42, 0.10, 0.42), rot_y=math.pi * 0.25)
    for sx in (-1.30, 1.30):
        add_box(bm_c, (sx, -0.50, 2.50), (0.28, 0.06, 0.24))
    finalize_obj(bm_c, "TorrePortal_CelestialSigil", m_cyan)
    export_glb("terro_portal_torre.glb")


def build_sanctuary_obelisk() -> None:
    clear_scene()
    m_stone = make_material("ObeliskStone", (0.38, 0.40, 0.46), roughness=0.72)
    m_brass = make_material("ObeliskBrass", (0.85, 0.67, 0.30), roughness=0.32, metallic=0.80)
    m_crystal = make_material("ObeliskCrystal", (0.50, 0.92, 1.0), roughness=0.14, emission=(0.40, 0.86, 1.0), emission_strength=3.0)

    bm_s = bmesh.new()
    add_cyl(bm_s, (0.0, 0.0, 0.14), 0.78, 0.68, 0.28, segs=8)
    add_cyl(bm_s, (0.0, 0.0, 0.42), 0.56, 0.48, 0.30, segs=8)
    add_cyl(bm_s, (0.0, 0.0, 1.45), 0.42, 0.26, 1.85, segs=8)
    finalize_obj(bm_s, "Obelisk_Stone", m_stone)

    bm_b = bmesh.new()
    add_cyl(bm_b, (0.0, 0.0, 0.58), 0.50, 0.50, 0.09, segs=8)
    add_cyl(bm_b, (0.0, 0.0, 2.38), 0.30, 0.34, 0.10, segs=8)
    finalize_obj(bm_b, "Obelisk_Brass", m_brass)

    bm_c = bmesh.new()
    add_cyl(bm_c, (0.0, 0.0, 2.86), 0.02, 0.26, 0.42, segs=6)
    add_cyl(bm_c, (0.0, 0.0, 3.24), 0.26, 0.02, 0.36, segs=6)
    finalize_obj(bm_c, "Obelisk_CrystalCrown", m_crystal)
    export_glb("terro_sanctuary_obelisk.glb")


def build_floor_dais() -> None:
    clear_scene()
    m_slate = make_material("SanctuarySlate", (0.28, 0.30, 0.36), roughness=0.78)
    m_trim = make_material("SanctuaryBrassInlay", (0.80, 0.62, 0.26), roughness=0.36, metallic=0.76)

    bm_s = bmesh.new()
    # Top sits at exact y=0 in Godot (z=0 in Blender)
    add_cyl(bm_s, (0.0, 0.0, -0.20), 10.6, 10.2, 0.40, segs=16)
    finalize_obj(bm_s, "SanctuaryDais_Stone", m_slate)

    bm_t = bmesh.new()
    # Perimeter octagonal ring + thin compass cross inlays (never a solid disk!)
    ring_r = 6.2
    seg_n = 16
    for i in range(seg_n):
        a0 = (2.0 * math.pi * i) / seg_n
        a1 = (2.0 * math.pi * (i + 1)) / seg_n
        mx = math.cos((a0 + a1) * 0.5) * ring_r
        my = math.sin((a0 + a1) * 0.5) * ring_r
        seg_len = 2.0 * ring_r * math.sin(math.pi / seg_n) + 0.06
        add_box(bm_t, (mx, my, 0.006), (0.14, seg_len, 0.015), rot_z=(a0 + a1) * 0.5)
    add_box(bm_t, (0.0, 0.0, 0.008), (12.2, 0.14, 0.016))
    add_box(bm_t, (0.0, 0.0, 0.008), (0.14, 12.2, 0.016))
    finalize_obj(bm_t, "SanctuaryDais_Brass", m_trim)
    export_glb("terro_floor_dais.glb")


def build_fosso_cavern_arch() -> None:
    clear_scene()
    m_rock = make_material("FossoCavernRock", (0.24, 0.25, 0.31), roughness=0.88)
    m_crys = make_material("FossoArchCrystal", (0.36, 0.85, 1.0), roughness=0.22, emission=(0.24, 0.78, 1.0), emission_strength=2.2)

    bm = bmesh.new()
    for sx in (-1.52, 1.52):
        add_box(bm, (sx, 0.0, 1.65), (0.58, 0.85, 3.30))
        add_box(bm, (sx, 0.0, 0.20), (0.74, 0.96, 0.40))
    add_box(bm, (0.0, 0.0, 3.30), (3.70, 0.92, 0.62))
    for tx in (-0.85, -0.25, 0.35, 0.88):
        add_cyl(bm, (tx, 0.0, 2.86), 0.18, 0.04, 0.48, segs=6)
    finalize_obj(bm, "FossoArch_Rock", m_rock)

    bm_c = bmesh.new()
    add_cyl(bm_c, (-1.45, -0.44, 1.95), 0.11, 0.02, 0.46, segs=5, rot_x=0.35)
    add_cyl(bm_c, (1.45, -0.44, 1.95), 0.11, 0.02, 0.46, segs=5, rot_x=0.35)
    finalize_obj(bm_c, "FossoArch_Crystal", m_crys)
    export_glb("fosso_cavern_arch.glb")


def build_fosso_rock_pillar() -> None:
    clear_scene()
    m_rock = make_material("FossoPillarRock", (0.25, 0.27, 0.33), roughness=0.88)
    bm = bmesh.new()
    add_cyl(bm, (0.0, 0.0, 0.22), 0.62, 0.50, 0.44, segs=7)
    add_cyl(bm, (0.0, 0.0, 1.85), 0.44, 0.38, 3.00, segs=7)
    add_cyl(bm, (0.0, 0.0, 3.45), 0.48, 0.58, 0.32, segs=7)
    finalize_obj(bm, "FossoPillar", m_rock)
    export_glb("fosso_rock_pillar.glb")


def build_fosso_crystal_cluster() -> None:
    clear_scene()
    m_rock = make_material("CrystalBaseRock", (0.19, 0.20, 0.24), roughness=0.90)
    m_crys = make_material("FossoCrystal", (0.34, 0.88, 1.0), roughness=0.16, emission=(0.24, 0.78, 1.0), emission_strength=2.6)

    bm_r = bmesh.new()
    add_cyl(bm_r, (0.0, 0.0, 0.14), 0.64, 0.44, 0.28, segs=7)
    finalize_obj(bm_r, "CrystalCluster_Base", m_rock)

    bm_c = bmesh.new()
    spires = [
        ((0.0, 0.0, 0.90), 0.22, 1.45, 0.0, 0.0),
        ((-0.28, 0.12, 0.64), 0.16, 0.95, 0.16, -0.25),
        ((0.26, -0.10, 0.68), 0.17, 1.05, -0.14, 0.24),
        ((0.12, 0.26, 0.55), 0.14, 0.78, 0.28, 0.12),
    ]
    for pos, rad, h, rx, ry in spires:
        add_cyl(bm_c, pos, rad, 0.02, h, segs=6, rot_x=rx, rot_y=ry)
    finalize_obj(bm_c, "CrystalCluster_Spires", m_crys)
    export_glb("fosso_crystal_cluster.glb")


def build_torre_celestial_arch() -> None:
    clear_scene()
    m_marble = make_material("TorreArchMarble", (0.80, 0.78, 0.74), roughness=0.48)
    m_gold = make_material("TorreArchGold", (0.85, 0.67, 0.30), roughness=0.30, metallic=0.80)

    bm_m = bmesh.new()
    for sx in (-1.52, 1.52):
        add_box(bm_m, (sx, 0.0, 0.20), (0.72, 0.92, 0.40))
        add_cyl(bm_m, (sx, 0.0, 1.85), 0.30, 0.28, 3.00, segs=12)
        add_box(bm_m, (sx, 0.0, 3.42), (0.72, 0.92, 0.24))
    add_box(bm_m, (0.0, 0.0, 3.68), (3.80, 0.98, 0.38))
    finalize_obj(bm_m, "TorreArch_Marble", m_marble)

    bm_g = bmesh.new()
    add_box(bm_g, (0.0, -0.46, 3.68), (0.42, 0.10, 0.42), rot_y=math.pi * 0.25)
    add_box(bm_g, (0.0, 0.0, 3.46), (2.75, 0.88, 0.10))
    finalize_obj(bm_g, "TorreArch_Gold", m_gold)
    export_glb("torre_celestial_arch.glb")


def build_torre_marble_pillar() -> None:
    clear_scene()
    m_marble = make_material("TorrePillarMarble", (0.82, 0.80, 0.76), roughness=0.45)
    m_gold = make_material("TorrePillarBrass", (0.85, 0.67, 0.30), roughness=0.30, metallic=0.80)

    bm_m = bmesh.new()
    add_box(bm_m, (0.0, 0.0, 0.18), (0.86, 0.86, 0.36))
    add_cyl(bm_m, (0.0, 0.0, 1.98), 0.32, 0.28, 3.30, segs=12)
    add_box(bm_m, (0.0, 0.0, 3.74), (0.88, 0.88, 0.30))
    finalize_obj(bm_m, "TorrePillar_Marble", m_marble)

    bm_g = bmesh.new()
    add_cyl(bm_g, (0.0, 0.0, 0.40), 0.38, 0.34, 0.10, segs=12)
    add_cyl(bm_g, (0.0, 0.0, 3.56), 0.34, 0.40, 0.10, segs=12)
    finalize_obj(bm_g, "TorrePillar_Brass", m_gold)
    export_glb("torre_marble_pillar.glb")


def build_torre_brass_brazier() -> None:
    clear_scene()
    m_brass = make_material("BrazierBrass", (0.82, 0.64, 0.28), roughness=0.34, metallic=0.78)
    m_flame = make_material("BrazierFlame", (1.0, 0.78, 0.36), roughness=0.2, emission=(1.0, 0.68, 0.24), emission_strength=3.0)

    bm_b = bmesh.new()
    add_cyl(bm_b, (0.0, 0.0, 0.14), 0.42, 0.30, 0.28, segs=8)
    add_cyl(bm_b, (0.0, 0.0, 0.72), 0.16, 0.22, 0.90, segs=8)
    add_cyl(bm_b, (0.0, 0.0, 1.24), 0.26, 0.48, 0.28, segs=10)
    finalize_obj(bm_b, "TorreBrazier_Brass", m_brass)

    bm_f = bmesh.new()
    add_cyl(bm_f, (0.0, 0.0, 1.48), 0.24, 0.02, 0.42, segs=6)
    finalize_obj(bm_f, "TorreBrazier_Flame", m_flame)
    export_glb("torre_brass_brazier.glb")


if __name__ == "__main__":
    build_portal_fosso()
    build_portal_torre()
    build_sanctuary_obelisk()
    build_floor_dais()
    build_fosso_cavern_arch()
    build_fosso_rock_pillar()
    build_fosso_crystal_cluster()
    build_torre_celestial_arch()
    build_torre_marble_pillar()
    build_torre_brass_brazier()
    print("[OK] Exported 10 Terro .glb models into res://assets/models/terro/")
