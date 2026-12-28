"""
Dark World — Battle Arena Modular Kit (Blender 5.3)
Exports 6 reusable architectural/environmental props into assets/models/battle_kit/:
  1. battle_brazier_magitek.glb  (stone base + wrought iron tripod + bronze bowl + ember + flame)
  2. battle_pillar_ruined.glb    (beveled stone pedestal + fractured fluted shaft + bronze rings + subtle cyan crystal)
  3. battle_low_wall_bevel.glb   (stepped stone parapet/curb with beveled capstones & chipped notch)
  4. battle_crystal_cluster.glb  (dark basalt base + jagged hexagonal arcane crystal shards)
  5. battle_stone_debris.glb     (low-profile scattered beveled stone fragments)
  6. battle_wall_buttress.glb    (architectural pilaster + arch corbel + iron bracket for flat walls)
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler

ROOT = Path(__file__).resolve().parent.parent
KIT_DIR = ROOT / "assets" / "models" / "battle_kit"
KIT_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(
    name: str,
    base_color: tuple,
    roughness: float = 0.8,
    metallic: float = 0.0,
    emission: tuple = None,
    emission_strength: float = 0.0,
):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.30
        if emission is not None and emission_strength > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def box_project_uvs(bm: bmesh.types.BMesh, tex_scale: float = 0.6) -> None:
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


def finalize_obj(bm: bmesh.types.BMesh, name: str, mat, tex_scale: float = 0.6, origin: tuple = (0.0, 0.0, 0.0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    box_project_uvs(bm, tex_scale=tex_scale)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = origin
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def add_bevel_box(
    bm: bmesh.types.BMesh,
    center: tuple,
    size: tuple,
    bevel: float = 0.03,
    rot_x: float = 0.0,
    rot_y: float = 0.0,
    rot_z: float = 0.0,
) -> None:
    cx, cy, cz = center
    sx, sy, sz = size
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    for v in verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    edges = [e for e in bm.edges if e.verts[0] in verts and e.verts[1] in verts]
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
    # Apply rotation & translation to newly created geometry near origin
    # Re-fetch verts belonging to this island via linked faces starting from first vert? Easier: use temp bm!
    bm.faces.ensure_lookup_table()
    # Actually transform in a separate temp bmesh for exact isolation.


def add_box(
    bm: bmesh.types.BMesh,
    center: tuple,
    size: tuple,
    bevel: float = 0.0,
    rot_x: float = 0.0,
    rot_y: float = 0.0,
    rot_z: float = 0.0,
) -> None:
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    sx, sy, sz = size
    for v in tmp.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    if bevel > 0.0:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
    rot_m = Euler((rot_x, rot_y, rot_z), "XYZ").to_matrix().to_4x4()
    cx, cy, cz = center
    for v in tmp.verts:
        if rot_x != 0.0 or rot_y != 0.0 or rot_z != 0.0:
            v.co = rot_m @ v.co
        v.co.x += cx
        v.co.y += cy
        v.co.z += cz
    # Merge tmp into bm
    v_map = {}
    for v in tmp.verts:
        v_map[v.index] = bm.verts.new(v.co)
    for f in tmp.faces:
        try:
            bm.faces.new([v_map[v.index] for v in f.verts])
        except ValueError:
            pass
    tmp.free()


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
    tmp = bmesh.new()
    bmesh.ops.create_cone(tmp, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    rot_m = Euler((rot_x, rot_y, rot_z), "XYZ").to_matrix().to_4x4()
    cx, cy, cz = center
    for v in tmp.verts:
        if rot_x != 0.0 or rot_y != 0.0 or rot_z != 0.0:
            v.co = rot_m @ v.co
        v.co.x += cx
        v.co.y += cy
        v.co.z += cz
    v_map = {}
    for v in tmp.verts:
        v_map[v.index] = bm.verts.new(v.co)
    for f in tmp.faces:
        try:
            bm.faces.new([v_map[v.index] for v in f.verts])
        except ValueError:
            pass
    tmp.free()


def export_glb(filename: str) -> None:
    out_path = KIT_DIR / filename
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"[EXPORT] battle_kit/{out_path.name}")


# 1. Magitek Battle Brazier
def build_brazier() -> None:
    clear_scene()
    mat_stone = make_material("Brazier_Stone", (0.36, 0.34, 0.32), roughness=0.88)
    mat_iron = make_material("Brazier_Iron", (0.14, 0.15, 0.19), roughness=0.45, metallic=0.78)
    mat_bronze = make_material("Brazier_Bronze", (0.60, 0.43, 0.24), roughness=0.40, metallic=0.70)
    mat_ember = make_material("Brazier_Ember", (1.0, 0.38, 0.08), roughness=0.35, emission=(1.0, 0.38, 0.08), emission_strength=2.2)
    mat_flame = make_material("Brazier_Flame", (1.0, 0.78, 0.34), roughness=0.25, emission=(1.0, 0.64, 0.20), emission_strength=2.0)

    bm_s = bmesh.new()
    add_cyl(bm_s, (0.0, 0.0, 0.11), 0.56, 0.48, 0.22, segs=8)
    add_cyl(bm_s, (0.0, 0.0, 0.30), 0.42, 0.36, 0.18, segs=8)
    finalize_obj(bm_s, "BattleBrazier_Stone", mat_stone)

    bm_i = bmesh.new()
    for k in range(3):
        a = k * (2.0 * math.pi / 3.0) + 0.3
        lx = math.cos(a) * 0.26
        ly = math.sin(a) * 0.26
        add_box(bm_i, (lx, ly, 0.74), (0.07, 0.07, 0.80), bevel=0.01, rot_x=math.sin(a) * 0.16, rot_y=-math.cos(a) * 0.16)
    add_cyl(bm_i, (0.0, 0.0, 0.74), 0.28, 0.28, 0.06, segs=8)
    finalize_obj(bm_i, "BattleBrazier_Iron", mat_iron)

    bm_b = bmesh.new()
    add_cyl(bm_b, (0.0, 0.0, 1.12), 0.22, 0.42, 0.22, segs=10)
    add_cyl(bm_b, (0.0, 0.0, 1.24), 0.45, 0.47, 0.07, segs=10)
    # 4 decorative corner brackets
    for k in range(4):
        a = k * math.pi * 0.5
        add_box(bm_b, (math.cos(a) * 0.43, math.sin(a) * 0.43, 1.20), (0.08, 0.08, 0.18), bevel=0.01, rot_z=a)
    finalize_obj(bm_b, "BattleBrazier_Bronze", mat_bronze)

    bm_e = bmesh.new()
    add_cyl(bm_e, (0.0, 0.0, 1.26), 0.36, 0.26, 0.10, segs=8)
    finalize_obj(bm_e, "BattleBrazier_CoalEmber", mat_ember)

    bm_f = bmesh.new()
    add_cyl(bm_f, (0.0, 0.0, 1.48), 0.19, 0.02, 0.42, segs=6)
    add_cyl(bm_f, (-0.10, 0.04, 1.41), 0.10, 0.015, 0.28, segs=5, rot_y=-0.18)
    add_cyl(bm_f, (0.09, -0.05, 1.43), 0.11, 0.015, 0.30, segs=5, rot_y=0.16)
    finalize_obj(bm_f, "BattleBrazier_BrazierFlame", mat_flame)

    export_glb("battle_brazier_magitek.glb")


# 2. Ruined Fluted Battle Pillar
def build_ruined_pillar() -> None:
    clear_scene()
    mat_stone = make_material("Pillar_RuinsStone", (0.40, 0.37, 0.34), roughness=0.86)
    mat_bronze = make_material("Pillar_Bronze", (0.58, 0.42, 0.24), roughness=0.40, metallic=0.68)
    mat_cyan = make_material("Pillar_Cyan", (0.24, 0.78, 0.96), roughness=0.22, emission=(0.20, 0.76, 0.95), emission_strength=1.15)

    bm_s = bmesh.new()
    add_box(bm_s, (0.0, 0.0, 0.18), (0.98, 0.98, 0.36), bevel=0.04)
    add_box(bm_s, (0.0, 0.0, 0.48), (0.80, 0.80, 0.26), bevel=0.03)
    # Fractured fluted shaft
    add_cyl(bm_s, (0.0, 0.0, 1.55), 0.34, 0.31, 1.95, segs=10)
    # Jagged broken crown
    add_box(bm_s, (-0.12, 0.06, 2.66), (0.34, 0.36, 0.42), bevel=0.03, rot_x=0.12, rot_y=-0.18)
    add_box(bm_s, (0.14, -0.05, 2.54), (0.26, 0.30, 0.24), bevel=0.02, rot_y=0.22)
    # Fallen chunk near base
    add_box(bm_s, (0.62, 0.22, 0.14), (0.42, 0.32, 0.28), bevel=0.04, rot_z=0.42, rot_x=0.08)
    finalize_obj(bm_s, "BattlePillar_RuinsStone", mat_stone)

    bm_b = bmesh.new()
    add_cyl(bm_b, (0.0, 0.0, 0.70), 0.38, 0.38, 0.10, segs=10)
    add_cyl(bm_b, (0.0, 0.0, 1.65), 0.36, 0.36, 0.10, segs=10)
    add_cyl(bm_b, (0.0, 0.0, 2.38), 0.35, 0.35, 0.08, segs=10)
    finalize_obj(bm_b, "BattlePillar_Bronze", mat_bronze)

    bm_c = bmesh.new()
    add_box(bm_c, (0.0, -0.32, 1.18), (0.06, 0.04, 0.72), bevel=0.005)
    add_box(bm_c, (0.0, -0.31, 2.02), (0.06, 0.04, 0.52), bevel=0.005)
    finalize_obj(bm_c, "BattlePillar_ConduitCyan", mat_cyan)

    export_glb("battle_pillar_ruined.glb")


# 3. Low Beveled Stone Parapet / Curb Wall
def build_low_wall() -> None:
    clear_scene()
    mat_stone = make_material("LowWall_Stone", (0.38, 0.36, 0.36), roughness=0.86)
    mat_cap = make_material("LowWall_Bridge", (0.44, 0.42, 0.40), roughness=0.82)

    bm_s = bmesh.new()
    # Irregular stepped base blocks
    add_box(bm_s, (-1.15, 0.0, 0.28), (0.85, 0.48, 0.56), bevel=0.03)
    add_box(bm_s, (-0.30, 0.0, 0.26), (0.78, 0.48, 0.52), bevel=0.03)
    add_box(bm_s, (0.50, 0.0, 0.22), (0.72, 0.46, 0.44), bevel=0.03)
    add_box(bm_s, (1.20, 0.0, 0.32), (0.68, 0.50, 0.64), bevel=0.03)
    # Corner stub pillar
    add_box(bm_s, (-1.62, 0.0, 0.48), (0.52, 0.58, 0.96), bevel=0.04)
    finalize_obj(bm_s, "LowWall_Stone", mat_stone)

    bm_c = bmesh.new()
    add_box(bm_c, (-1.62, 0.0, 1.00), (0.62, 0.66, 0.12), bevel=0.025)
    add_box(bm_c, (-0.75, 0.0, 0.58), (1.65, 0.56, 0.10), bevel=0.025)
    add_box(bm_c, (1.20, 0.0, 0.68), (0.74, 0.56, 0.10), bevel=0.025)
    finalize_obj(bm_c, "LowWall_Bridge", mat_cap)

    export_glb("battle_low_wall_bevel.glb")


# 4. Arcane Crystal Cluster
def build_crystal_cluster() -> None:
    clear_scene()
    mat_obs = make_material("Crystal_Obsidian", (0.12, 0.13, 0.18), roughness=0.52, metallic=0.35)
    mat_shard = make_material("Crystal_Shard", (0.20, 0.66, 0.88), roughness=0.18, metallic=0.18, emission=(0.14, 0.58, 0.86), emission_strength=1.05)

    bm_b = bmesh.new()
    add_cyl(bm_b, (0.0, 0.0, 0.14), 0.58, 0.42, 0.28, segs=7)
    add_box(bm_b, (-0.28, 0.16, 0.14), (0.42, 0.36, 0.26), bevel=0.04, rot_z=0.5)
    add_box(bm_b, (0.26, -0.18, 0.12), (0.38, 0.32, 0.22), bevel=0.04, rot_z=-0.4)
    finalize_obj(bm_b, "CrystalBase_Obsidian", mat_obs)

    bm_c = bmesh.new()
    shards = [
        ((0.0, 0.0, 0.68), 0.16, 0.02, 1.05, 0.08, -0.06, 0.1),
        ((-0.24, 0.08, 0.48), 0.12, 0.02, 0.72, 0.24, -0.32, 0.3),
        ((0.22, -0.08, 0.44), 0.11, 0.015, 0.64, -0.18, 0.34, -0.2),
        ((0.06, 0.22, 0.36), 0.09, 0.015, 0.52, 0.38, 0.14, 0.6),
    ]
    for pos, r1, r2, dp, rx, ry, rz in shards:
        add_cyl(bm_c, pos, r1, r2, dp, segs=6, rot_x=rx, rot_y=ry, rot_z=rz)
    finalize_obj(bm_c, "BattleCrystal_CrystalShard", mat_shard)

    export_glb("battle_crystal_cluster.glb")


# 5. Scattered Beveled Stone Debris
def build_stone_debris() -> None:
    clear_scene()
    mat_stone = make_material("Debris_Stone", (0.38, 0.36, 0.35), roughness=0.88)

    bm = bmesh.new()
    chunks = [
        ((0.0, 0.0, 0.10), (0.52, 0.38, 0.20), 0.03, 0.0, 0.04, 0.32),
        ((0.46, 0.22, 0.07), (0.30, 0.26, 0.14), 0.025, 0.06, -0.04, -0.58),
        ((-0.40, 0.18, 0.06), (0.28, 0.22, 0.12), 0.02, -0.05, 0.06, 0.85),
        ((0.18, -0.32, 0.045), (0.22, 0.18, 0.09), 0.02, 0.0, 0.0, 0.18),
        ((-0.26, -0.22, 0.04), (0.18, 0.15, 0.08), 0.015, 0.04, 0.04, -0.25),
    ]
    for pos, sz, bv, rx, ry, rz in chunks:
        add_box(bm, pos, sz, bevel=bv, rot_x=rx, rot_y=ry, rot_z=rz)
    finalize_obj(bm, "BattleDebris_Stone", mat_stone)
    export_glb("battle_stone_debris.glb")


# 6. Architectural Wall Buttress / Pilaster
def build_wall_buttress() -> None:
    clear_scene()
    mat_stone = make_material("Buttress_RuinsStone", (0.42, 0.38, 0.35), roughness=0.86)
    mat_bronze = make_material("Buttress_Bronze", (0.58, 0.42, 0.24), roughness=0.40, metallic=0.68)
    mat_iron = make_material("Buttress_Iron", (0.15, 0.16, 0.20), roughness=0.45, metallic=0.78)

    bm_s = bmesh.new()
    # Heavy stepped base + pilaster shaft + arch corbel top
    add_box(bm_s, (0.0, 0.0, 0.35), (1.18, 0.72, 0.70), bevel=0.04)
    add_box(bm_s, (0.0, -0.06, 2.25), (0.92, 0.56, 3.20), bevel=0.03)
    add_box(bm_s, (0.0, 0.02, 4.08), (1.24, 0.86, 0.46), bevel=0.04)
    # Recessed side ribs for deep shadow catches
    add_box(bm_s, (-0.36, 0.24, 2.25), (0.18, 0.18, 3.10), bevel=0.02)
    add_box(bm_s, (0.36, 0.24, 2.25), (0.18, 0.18, 3.10), bevel=0.02)
    finalize_obj(bm_s, "WallButtress_RuinsStone", mat_stone)

    bm_b = bmesh.new()
    for bz in (0.76, 2.15, 3.72):
        add_box(bm_b, (0.0, 0.14, bz), (1.02, 0.36, 0.12), bevel=0.015)
    finalize_obj(bm_b, "WallButtress_Bronze", mat_bronze)

    bm_i = bmesh.new()
    add_box(bm_i, (0.0, 0.28, 2.85), (0.14, 0.12, 0.65), bevel=0.01)
    add_box(bm_i, (0.0, 0.36, 3.05), (0.34, 0.08, 0.08), bevel=0.01)
    finalize_obj(bm_i, "WallButtress_Iron", mat_iron)

    export_glb("battle_wall_buttress.glb")


if __name__ == "__main__":
    build_brazier()
    build_ruined_pillar()
    build_low_wall()
    build_crystal_cluster()
    build_stone_debris()
    build_wall_buttress()
    print("[OK] All 6 Battle Kit GLB models exported cleanly.")
