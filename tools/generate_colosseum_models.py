"""Sprint Arena Etapa C.2 — Blender 5.3 Modular 3D Colosseum Models (.glb).

Exports 8 UV-mapped low-poly models into res://assets/models/colosseum/:
1. colosseum_wall_segment.glb (with -col)
2. colosseum_bleachers.glb
3. colosseum_arch_gate.glb (with -col)
4. colosseum_banner_red.glb
5. colosseum_banner_blue.glb
6. colosseum_statue.glb
7. colosseum_brazier.glb
8. arena_desk_board.glb (with -col)
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "models" / "colosseum"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name: str, base_color: tuple, roughness: float = 0.78, metallic: float = 0.0, emission: tuple = None, emission_strength: float = 0.0):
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


def add_cyl(bm: bmesh.types.BMesh, center: tuple, r1: float, r2: float, depth: float, segs: int = 8) -> None:
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    cx, cy, cz = center
    for v in ret["verts"]:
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


def build_wall_segment() -> None:
    clear_scene()
    m_stone = make_material("ColosseumStone", (0.72, 0.64, 0.50), roughness=0.84)
    m_gold = make_material("ColosseumBrass", (0.82, 0.64, 0.28), roughness=0.35, metallic=0.75)

    bm = bmesh.new()
    # Low stadium parapet wall (1.65m tall) so stepped bleachers & cheering spectators behind it are clearly visible!
    add_box(bm, (0.0, 0.0, 0.80), (4.2, 0.68, 1.60))
    add_box(bm, (0.0, 0.0, 0.18), (4.3, 0.86, 0.36))     # base plinth
    add_box(bm, (0.0, 0.0, 1.62), (4.3, 0.84, 0.18))     # coping rail at 1.65m
    for px in (-1.4, 0.0, 1.4):
        add_box(bm, (px, -0.35, 0.85), (0.46, 0.22, 1.42))  # front relief pilasters
        add_box(bm, (px, 0.0, 1.80), (0.68, 0.66, 0.22))    # low parapet merlons
    finalize_obj(bm, "ColosseumWall_Stone-col", m_stone)

    bm_t = bmesh.new()
    add_box(bm_t, (0.0, -0.40, 1.48), (4.22, 0.08, 0.12))
    finalize_obj(bm_t, "ColosseumWall_BrassTrim", m_gold)
    export_glb("colosseum_wall_segment.glb")


def build_bleachers() -> None:
    clear_scene()
    m_stone = make_material("BleacherStone", (0.64, 0.56, 0.44), roughness=0.86)
    bm = bmesh.new()
    # 4 elevated stepped stone tiers starting above the 1.65m parapet wall
    step_heights = (1.55, 2.15, 2.75, 3.35)
    for step, z_h in enumerate(step_heights):
        y_off = step * 0.90
        add_box(bm, (0.0, y_off, z_h * 0.5), (4.6, 0.94, z_h))
    # Back stadium colonnade wall + pillars
    add_box(bm, (0.0, 3.45, 2.30), (4.6, 0.40, 4.60))
    for px in (-1.6, 0.0, 1.6):
        add_box(bm, (px, 3.22, 2.35), (0.36, 0.28, 4.70))
    finalize_obj(bm, "ColosseumBleachers_Stone-col", m_stone)
    export_glb("colosseum_bleachers.glb")


def build_arch_gate() -> None:
    clear_scene()
    m_stone = make_material("ArchStone", (0.74, 0.65, 0.52), roughness=0.82)
    m_iron = make_material("ArchIron", (0.18, 0.20, 0.24), roughness=0.40, metallic=0.82)
    m_gold = make_material("ArchBrass", (0.84, 0.66, 0.26), roughness=0.32, metallic=0.78)

    bm_s = bmesh.new()
    add_box(bm_s, (-2.1, 0.0, 2.4), (1.3, 1.15, 4.8))
    add_box(bm_s, (2.1, 0.0, 2.4), (1.3, 1.15, 4.8))
    add_box(bm_s, (0.0, 0.0, 4.55), (5.5, 1.25, 1.1))
    add_box(bm_s, (0.0, 0.0, 5.25), (5.8, 1.4, 0.35))
    add_box(bm_s, (-2.1, -0.58, 2.2), (0.65, 0.22, 4.2))
    add_box(bm_s, (2.1, -0.58, 2.2), (0.65, 0.22, 4.2))
    finalize_obj(bm_s, "ColosseumGate_Stone-col", m_stone)

    # Raised portcullis iron grate at top of arch
    bm_i = bmesh.new()
    add_box(bm_i, (0.0, -0.1, 3.65), (2.9, 0.14, 0.14))
    add_box(bm_i, (0.0, -0.1, 3.15), (2.9, 0.14, 0.14))
    for bx in (-1.1, -0.55, 0.0, 0.55, 1.1):
        add_box(bm_i, (bx, -0.1, 3.45), (0.10, 0.12, 1.15))
    finalize_obj(bm_i, "ColosseumGate_Iron", m_iron)

    bm_g = bmesh.new()
    add_box(bm_g, (0.0, -0.65, 4.6), (1.4, 0.12, 0.55))
    finalize_obj(bm_g, "ColosseumGate_BrassTrim", m_gold)
    export_glb("colosseum_arch_gate.glb")


def build_banner(filename: str, cloth_col: tuple, tag: str) -> None:
    clear_scene()
    m_cloth = make_material(f"Banner_{tag}", cloth_col, roughness=0.88)
    m_gold = make_material("BannerGold", (0.86, 0.68, 0.24), roughness=0.38, metallic=0.65)

    bm_g = bmesh.new()
    # Top crossbar rod + side border finials (never covering the front of BannerCloth!)
    add_box(bm_g, (0.0, 0.0, 2.12), (1.12, 0.12, 0.12))
    add_box(bm_g, (-0.42, 0.0, 1.16), (0.07, 0.08, 1.84))
    add_box(bm_g, (0.42, 0.0, 1.16), (0.07, 0.08, 1.84))
    finalize_obj(bm_g, "Banner_BrassTrim", m_gold)

    bm_c = bmesh.new()
    add_box(bm_c, (0.0, 0.0, 1.18), (0.78, 0.08, 1.80))
    add_box(bm_c, (0.0, 0.0, 0.16), (0.48, 0.08, 0.34))
    finalize_obj(bm_c, f"BannerCloth_{tag}", m_cloth)
    export_glb(filename)


def build_statue() -> None:
    clear_scene()
    m_stone = make_material("StatueStone", (0.68, 0.62, 0.52), roughness=0.78)
    m_steel = make_material("StatueSpear", (0.62, 0.68, 0.78), roughness=0.35, metallic=0.75)

    bm_s = bmesh.new()
    add_box(bm_s, (0.0, 0.0, 0.55), (1.2, 1.2, 1.1))
    add_box(bm_s, (0.0, 0.0, 1.15), (1.32, 1.32, 0.18))
    # Warrior torso, legs, shield & crested helm
    add_box(bm_s, (-0.16, 0.0, 1.65), (0.24, 0.26, 0.85))
    add_box(bm_s, (0.16, 0.0, 1.65), (0.24, 0.26, 0.85))
    add_box(bm_s, (0.0, 0.0, 2.38), (0.66, 0.40, 0.78))
    add_cyl(bm_s, (0.0, 0.0, 2.98), 0.24, 0.20, 0.42, segs=8)
    add_box(bm_s, (0.0, 0.0, 3.26), (0.12, 0.42, 0.24))  # helm crest
    add_cyl(bm_s, (-0.42, -0.18, 2.30), 0.42, 0.42, 0.10, segs=8)  # round shield
    finalize_obj(bm_s, "ColosseumStatue_Stone-col", m_stone)

    bm_w = bmesh.new()
    add_cyl(bm_w, (0.44, -0.12, 2.45), 0.04, 0.04, 2.45, segs=6)
    add_cyl(bm_w, (0.44, -0.12, 3.78), 0.09, 0.01, 0.34, segs=6)
    finalize_obj(bm_w, "ColosseumStatue_Steel", m_steel)
    export_glb("colosseum_statue.glb")


def build_brazier() -> None:
    clear_scene()
    m_iron = make_material("BrazierIron", (0.18, 0.19, 0.22), roughness=0.45, metallic=0.78)
    m_flame = make_material("BrazierFlame", (1.0, 0.72, 0.22), roughness=0.20, emission=(1.0, 0.56, 0.14), emission_strength=3.0)

    bm_i = bmesh.new()
    add_cyl(bm_i, (0.0, 0.0, 0.12), 0.48, 0.40, 0.24, segs=8)
    add_cyl(bm_i, (0.0, 0.0, 0.72), 0.16, 0.14, 1.0, segs=8)
    add_cyl(bm_i, (0.0, 0.0, 1.32), 0.26, 0.54, 0.36, segs=8)
    finalize_obj(bm_i, "ColosseumBrazier_Iron-col", m_iron)

    bm_f = bmesh.new()
    add_cyl(bm_f, (0.0, 0.0, 1.64), 0.32, 0.04, 0.48, segs=6)
    finalize_obj(bm_f, "BrazierFlame", m_flame)
    export_glb("colosseum_brazier.glb")


def build_desk_board() -> None:
    clear_scene()
    m_wood = make_material("DeskWood", (0.42, 0.28, 0.18), roughness=0.74)
    m_stone = make_material("DeskStone", (0.64, 0.56, 0.44), roughness=0.82)
    m_gold = make_material("DeskBrass", (0.84, 0.66, 0.24), roughness=0.34, metallic=0.78)
    m_parch = make_material("DeskParchment", (0.86, 0.78, 0.60), roughness=0.86)

    bm_w = bmesh.new()
    add_box(bm_w, (0.0, 0.0, 0.52), (2.2, 0.78, 1.04))
    add_box(bm_w, (0.0, 0.0, 1.08), (2.38, 0.90, 0.12))
    # Side challenge bulletin board
    add_box(bm_w, (1.55, 0.1, 1.05), (0.14, 0.14, 2.1))
    add_box(bm_w, (2.65, 0.1, 1.05), (0.14, 0.14, 2.1))
    add_box(bm_w, (2.10, 0.1, 1.65), (1.15, 0.10, 1.05))
    finalize_obj(bm_w, "ArenaDesk_Wood-col", m_wood)

    bm_p = bmesh.new()
    add_box(bm_p, (2.10, 0.02, 1.68), (0.88, 0.04, 0.80))
    add_box(bm_p, (-0.35, -0.05, 1.17), (0.46, 0.34, 0.04), rot_z=0.12)
    finalize_obj(bm_p, "ArenaDesk_Parchment", m_parch)

    bm_g = bmesh.new()
    add_box(bm_g, (2.10, 0.0, 2.20), (1.28, 0.16, 0.16))
    # Crossed swords emblem on front of desk
    add_box(bm_g, (0.0, -0.41, 0.58), (0.85, 0.05, 0.10), rot_y=0.55)
    add_box(bm_g, (0.0, -0.41, 0.58), (0.85, 0.05, 0.10), rot_y=-0.55)
    finalize_obj(bm_g, "ArenaDesk_BrassTrim", m_gold)
    export_glb("arena_desk_board.glb")


def build_exit_arch() -> None:
    clear_scene()
    m_stone = make_material("ColosseumExit_Stone", (0.72, 0.63, 0.50), roughness=0.84)
    m_iron = make_material("ColosseumExit_Iron", (0.16, 0.18, 0.22), roughness=0.42, metallic=0.82)
    m_gold = make_material("ColosseumExit_Brass", (0.84, 0.66, 0.26), roughness=0.34, metallic=0.78)
    m_tunnel = make_material("ColosseumExit_Tunnel", (0.10, 0.08, 0.07), roughness=0.92, emission=(0.75, 0.46, 0.22), emission_strength=0.35)

    bm_s = bmesh.new()
    # Twin stone jamb piers + stepped lintel & keystone (2.4m wide x 2.8m tall)
    add_box(bm_s, (-0.98, 0.0, 1.35), (0.44, 0.68, 2.70))
    add_box(bm_s, (0.98, 0.0, 1.35), (0.44, 0.68, 2.70))
    add_box(bm_s, (-0.98, -0.02, 0.14), (0.54, 0.78, 0.28))
    add_box(bm_s, (0.98, -0.02, 0.14), (0.54, 0.78, 0.28))
    add_box(bm_s, (0.0, -0.02, 2.66), (2.48, 0.76, 0.42))
    add_box(bm_s, (0.0, -0.04, 2.94), (1.75, 0.72, 0.20))
    add_box(bm_s, (0.0, -0.10, 2.70), (0.36, 0.78, 0.50))  # keystone
    finalize_obj(bm_s, "ColosseumExit_Stone-col", m_stone)

    bm_t = bmesh.new()
    add_box(bm_t, (0.0, 0.22, 1.25), (1.56, 0.10, 2.40))
    finalize_obj(bm_t, "ColosseumExit_Tunnel", m_tunnel)

    bm_i = bmesh.new()
    add_box(bm_i, (0.0, -0.08, 2.28), (1.56, 0.08, 0.10))
    for sx in (-0.58, -0.29, 0.0, 0.29, 0.58):
        add_box(bm_i, (sx, -0.08, 2.15), (0.07, 0.07, 0.56))  # portcullis spikes at arch top
    finalize_obj(bm_i, "ColosseumExit_Iron", m_iron)

    bm_g = bmesh.new()
    for sx in (-1.02, 1.02):
        add_box(bm_g, (sx, -0.38, 1.65), (0.14, 0.14, 0.26))
    finalize_obj(bm_g, "ColosseumExit_Brass", m_gold)
    export_glb("colosseum_exit_arch.glb")


if __name__ == "__main__":
    build_wall_segment()
    build_bleachers()
    build_arch_gate()
    build_banner("colosseum_banner_red.glb", (0.72, 0.16, 0.18), "Red")
    build_banner("colosseum_banner_blue.glb", (0.18, 0.36, 0.72), "Blue")
    build_statue()
    build_brazier()
    build_desk_board()
    build_exit_arch()
    print("[OK] Exported 9 Colosseum .glb models in res://assets/models/colosseum/")
