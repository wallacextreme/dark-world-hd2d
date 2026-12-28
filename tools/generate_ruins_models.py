"""
Sprint 4 Etapa 4.2 — Blender 5.3 Magitek Ruins Dungeon Models (.glb)
Exports 11 models into res://assets/models/ruins/:
1. magitek_pillar.glb
2. magitek_gear_wall.glb
3. magitek_lever.glb
4. energy_conduit_pipe.glb
5. magitek_seal_door.glb
6. legendary_chest.glb
7. healing_crystal.glb
8. boss_reactor_dais.glb
9. stone_tablet.glb
10. broken_archway.glb
11. steam_vent.glb
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler

ROOT = Path(__file__).resolve().parent.parent
RUINS_MODELS_DIR = ROOT / "assets" / "models" / "ruins"
RUINS_MODELS_DIR.mkdir(parents=True, exist_ok=True)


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
            bsdf.inputs["Specular IOR Level"].default_value = 0.28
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


def add_box(bm: bmesh.types.BMesh, center: tuple, size: tuple, rot_x: float = 0.0, rot_y: float = 0.0, rot_z: float = 0.0) -> None:
    cx, cy, cz = center
    sx, sy, sz = size
    ret = bmesh.ops.create_cube(bm, size=1.0)
    rot_m = Euler((rot_x, rot_y, rot_z), "XYZ").to_matrix().to_4x4()
    for v in ret["verts"]:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
        if rot_x != 0.0 or rot_y != 0.0 or rot_z != 0.0:
            v.co = rot_m @ v.co
        v.co.x += cx
        v.co.y += cy
        v.co.z += cz


def add_cyl(bm: bmesh.types.BMesh, center: tuple, r1: float, r2: float, depth: float, segs: int = 10, rot_x: float = 0.0, rot_y: float = 0.0, rot_z: float = 0.0) -> None:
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
    out_path = RUINS_MODELS_DIR / filename
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"[EXPORT] ruins/{out_path.name}")


# 1. Magitek Pillar
def build_magitek_pillar() -> None:
    clear_scene()
    mat_stone = make_material("RuinsPillar_Stone", (0.28, 0.33, 0.42), roughness=0.84)
    mat_bronze = make_material("RuinsPillar_Bronze", (0.55, 0.40, 0.25), roughness=0.45, metallic=0.65)
    mat_cyan = make_material("RuinsPillar_Cyan", (0.25, 0.88, 1.0), roughness=0.2, emission=(0.22, 0.86, 1.0), emission_strength=2.8)

    bm_s = bmesh.new()
    add_box(bm_s, (0.0, 0.0, 0.28), (0.86, 0.86, 0.56))
    add_box(bm_s, (0.0, 0.0, 2.05), (0.64, 0.64, 3.0))
    add_box(bm_s, (0.0, 0.0, 3.72), (0.88, 0.88, 0.36))
    finalize_obj(bm_s, "RuinsPillar_RuinsStone-col", mat_stone)

    bm_b = bmesh.new()
    for bz in (0.62, 1.65, 2.75, 3.48):
        add_box(bm_b, (0.0, 0.0, bz), (0.74, 0.74, 0.12))
    finalize_obj(bm_b, "RuinsPillar_Bronze", mat_bronze)

    bm_c = bmesh.new()
    add_box(bm_c, (0.0, -0.34, 2.05), (0.12, 0.04, 2.5))
    add_box(bm_c, (0.0, 0.34, 2.05), (0.12, 0.04, 2.5))
    finalize_obj(bm_c, "RuinsPillar_ConduitCyan", mat_cyan)
    export_glb("magitek_pillar.glb")


# 2. Giant Spinning Wall Gear (vertical in XZ plane facing -Y -> Godot +Z)
def build_magitek_gear_wall() -> None:
    clear_scene()
    mat_bronze = make_material("Gear_Bronze", (0.56, 0.41, 0.25), roughness=0.42, metallic=0.68)
    mat_iron = make_material("Gear_Iron", (0.22, 0.25, 0.30), roughness=0.45, metallic=0.78)

    bm_b = bmesh.new()
    rad = 2.05
    # Rim segments (12 segments) + 12 teeth
    for i in range(12):
        a = i * math.pi * 2.0 / 12.0
        na = (i + 1) * math.pi * 2.0 / 12.0
        ma = (a + na) * 0.5
        rx = math.cos(ma) * rad * 0.96
        rz = math.sin(ma) * rad * 0.96
        add_box(bm_b, (rx, 0.0, rz), (1.15, 0.32, 0.28), rot_y=-(ma + math.pi * 0.5))
        tx = math.cos(a) * (rad + 0.24)
        tz = math.sin(a) * (rad + 0.24)
        add_box(bm_b, (tx, 0.0, tz), (0.34, 0.28, 0.36), rot_y=-(a + math.pi * 0.5))
    # 6 spokes
    for i in range(6):
        a = i * math.pi / 3.0
        sx = math.cos(a) * rad * 0.48
        sz = math.sin(a) * rad * 0.48
        add_box(bm_b, (sx, 0.0, sz), (rad * 0.92, 0.18, 0.22), rot_y=-a)
    finalize_obj(bm_b, "GearWall_Bronze", mat_bronze)

    bm_i = bmesh.new()
    add_cyl(bm_i, (0.0, 0.0, 0.0), 0.52, 0.52, 0.42, segs=12, rot_x=math.pi * 0.5)
    add_cyl(bm_i, (0.0, -0.14, 0.0), 0.26, 0.20, 0.30, segs=10, rot_x=math.pi * 0.5)
    finalize_obj(bm_i, "GearWall_Iron", mat_iron)
    export_glb("magitek_gear_wall.glb")


# 3. Magitek Lever (pivoted handle + glowing indicator crystal)
def build_magitek_lever() -> None:
    clear_scene()
    mat_stone = make_material("Lever_Stone", (0.28, 0.33, 0.42), roughness=0.84)
    mat_bronze = make_material("Lever_Bronze", (0.56, 0.41, 0.25), roughness=0.42, metallic=0.68)
    mat_crystal = make_material("Lever_CrystalOff", (0.55, 0.12, 0.14), roughness=0.25, emission=(0.45, 0.08, 0.10), emission_strength=0.6)

    bm_s = bmesh.new()
    add_box(bm_s, (0.0, 0.0, 0.32), (0.82, 0.72, 0.64))
    add_box(bm_s, (0.0, 0.0, 0.08), (0.96, 0.86, 0.16))
    finalize_obj(bm_s, "LeverBase_RuinsStone-col", mat_stone)

    bm_b = bmesh.new()
    add_box(bm_b, (0.0, 0.0, 0.68), (0.64, 0.52, 0.10))
    add_box(bm_b, (-0.18, 0.0, 0.78), (0.08, 0.28, 0.18))
    add_box(bm_b, (0.18, 0.0, 0.78), (0.08, 0.28, 0.18))
    finalize_obj(bm_b, "LeverBase_Bronze", mat_bronze)

    # Pivoted LeverHandle at (0, 0, 0.70)
    bm_h = bmesh.new()
    add_box(bm_h, (0.0, 0.0, 0.34), (0.08, 0.08, 0.68))
    add_box(bm_h, (0.0, 0.0, 0.68), (0.42, 0.11, 0.11))
    finalize_obj(bm_h, "LeverHandle", mat_bronze, origin=(0.0, 0.0, 0.70))

    # Separate LeverCrystal indicator sphere on front pedestal face
    bm_c = bmesh.new()
    bmesh.ops.create_icosphere(bm_c, subdivisions=2, radius=0.14)
    finalize_obj(bm_c, "LeverCrystal", mat_crystal, origin=(0.0, -0.36, 0.45))

    export_glb("magitek_lever.glb")


# 4. Energy Conduit Pipe (2.0m along Y -> Godot Z, no -col)
def build_energy_conduit_pipe() -> None:
    clear_scene()
    mat_bronze = make_material("Conduit_Bronze", (0.48, 0.35, 0.22), roughness=0.48, metallic=0.65)
    mat_glow = make_material("Conduit_GlowOff", (0.14, 0.24, 0.30), roughness=0.35, emission=(0.08, 0.20, 0.26), emission_strength=0.4)

    bm_b = bmesh.new()
    add_box(bm_b, (-0.14, 0.0, 0.045), (0.08, 2.0, 0.09))
    add_box(bm_b, (0.14, 0.0, 0.045), (0.08, 2.0, 0.09))
    for cy in (-0.85, 0.0, 0.85):
        add_box(bm_b, (0.0, cy, 0.06), (0.40, 0.14, 0.12))
    finalize_obj(bm_b, "Conduit_Bronze", mat_bronze)

    bm_g = bmesh.new()
    add_box(bm_g, (0.0, 0.0, 0.048), (0.18, 1.98, 0.06))
    finalize_obj(bm_g, "Conduit_Glow", mat_glow)
    export_glb("energy_conduit_pipe.glb")


# 5. Monumental Magitek Seal Door (clear center opening, 2 sliding leaves, 3 SealGems)
def build_magitek_seal_door() -> None:
    clear_scene()
    mat_stone = make_material("Seal_Stone", (0.28, 0.33, 0.42), roughness=0.84)
    mat_bronze = make_material("Seal_Bronze", (0.55, 0.40, 0.25), roughness=0.42, metallic=0.68)
    mat_gem = make_material("Seal_GemOff", (0.52, 0.12, 0.16), roughness=0.25, emission=(0.45, 0.08, 0.12), emission_strength=0.7)

    # Outer piers + lintel ONLY (center [-1.6, +1.6] x z [0, 3.0] stays clear!)
    bm_s = bmesh.new()
    for sx in (-2.05, 2.05):
        add_box(bm_s, (sx, 0.0, 1.85), (0.90, 1.10, 3.70))
        add_box(bm_s, (sx, 0.0, 0.15), (1.06, 1.24, 0.30))
    add_box(bm_s, (0.0, 0.0, 3.55), (5.20, 1.20, 0.90))
    add_box(bm_s, (0.0, 0.0, 4.15), (3.60, 1.05, 0.38))
    finalize_obj(bm_s, "SealFrame_RuinsStone-col", mat_stone)

    bm_b = bmesh.new()
    for sx in (-1.58, 1.58):
        add_box(bm_b, (sx, 0.0, 1.55), (0.12, 0.95, 3.10))
    add_box(bm_b, (0.0, -0.52, 3.45), (3.40, 0.14, 0.24))
    finalize_obj(bm_b, "SealFrame_Bronze", mat_bronze)

    # Sliding left/right heavy bronze door leaves (no -col; blocker handled in scene)
    for leaf_name, cx in [("DoorLeafLeft", -0.80), ("DoorLeafRight", 0.80)]:
        bm_l = bmesh.new()
        add_box(bm_l, (0.0, 0.0, 1.52), (1.58, 0.32, 3.04))
        add_box(bm_l, (0.0, -0.18, 1.52), (1.36, 0.06, 2.75))
        add_box(bm_l, (0.0, -0.22, 0.80), (1.42, 0.06, 0.14))
        add_box(bm_l, (0.0, -0.22, 2.25), (1.42, 0.06, 0.14))
        finalize_obj(bm_l, leaf_name, mat_bronze, origin=(cx, 0.0, 0.0))

    # 3 Seal Gems along top lintel
    for idx, gx in enumerate([-0.95, 0.0, 0.95], start=1):
        bm_g = bmesh.new()
        add_box(bm_g, (0.0, 0.0, 0.0), (0.28, 0.20, 0.28), rot_y=math.pi * 0.25)
        finalize_obj(bm_g, f"SealGem{idx}", mat_gem, origin=(gx, -0.60, 3.55))

    export_glb("magitek_seal_door.glb")


# 6. Legendary Chest (obsidian + gold/brass + rune + Chest_Lid for TreasureChest.gd!)
def build_legendary_chest() -> None:
    clear_scene()
    mat_obs = make_material("Chest_Obsidian", (0.11, 0.12, 0.17), roughness=0.35, metallic=0.45)
    mat_brass = make_material("Chest_Brass", (0.86, 0.68, 0.26), roughness=0.30, metallic=0.85)
    mat_rune = make_material("Chest_RuneCyan", (0.30, 0.92, 1.0), roughness=0.2, emission=(0.25, 0.88, 1.0), emission_strength=3.0)

    bm_base = bmesh.new()
    add_box(bm_base, (0.0, 0.0, 0.24), (1.12, 0.66, 0.48))
    finalize_obj(bm_base, "Chest_Obsidian-col", mat_obs)

    bm_br = bmesh.new()
    for bx in (-0.50, 0.0, 0.50):
        add_box(bm_br, (bx, 0.0, 0.24), (0.09, 0.70, 0.50))
    add_box(bm_br, (0.0, 0.0, 0.05), (1.18, 0.72, 0.10))
    add_box(bm_br, (0.0, -0.34, 0.40), (0.18, 0.06, 0.18))
    finalize_obj(bm_br, "Chest_Brass", mat_brass)

    bm_rn = bmesh.new()
    add_box(bm_rn, (0.0, -0.35, 0.24), (0.30, 0.04, 0.14))
    finalize_obj(bm_rn, "Chest_RuneCyan", mat_rune)

    # Hinged lid named Chest_Lid_Obsidian so TreasureChest.gd finds "Chest_Lid" & DioramaMaterials assigns Obsidian!
    bm_lid = bmesh.new()
    add_box(bm_lid, (0.0, -0.30, 0.12), (1.14, 0.68, 0.22))
    add_box(bm_lid, (0.0, -0.30, 0.25), (1.06, 0.50, 0.10))
    finalize_obj(bm_lid, "Chest_Lid_Obsidian", mat_obs, origin=(0.0, 0.30, 0.48))

    export_glb("legendary_chest.glb")


# 7. Healing Crystal Pedestal
def build_healing_crystal() -> None:
    clear_scene()
    mat_stone = make_material("CrystalPed_Stone", (0.28, 0.33, 0.42), roughness=0.84)
    mat_bronze = make_material("CrystalPed_Bronze", (0.56, 0.42, 0.26), roughness=0.42, metallic=0.68)
    mat_core = make_material("Crystal_Core", (0.28, 0.88, 1.0), roughness=0.15, emission=(0.24, 0.84, 1.0), emission_strength=3.2)

    bm_s = bmesh.new()
    add_cyl(bm_s, (0.0, 0.0, 0.16), 0.72, 0.64, 0.32, segs=8)
    add_cyl(bm_s, (0.0, 0.0, 0.56), 0.46, 0.38, 0.48, segs=8)
    finalize_obj(bm_s, "CrystalPedestal_RuinsStone-col", mat_stone)

    bm_b = bmesh.new()
    add_cyl(bm_b, (0.0, 0.0, 0.82), 0.48, 0.48, 0.08, segs=8)
    for i in range(4):
        a = i * math.pi * 0.5 + math.pi * 0.25
        add_box(bm_b, (math.cos(a) * 0.36, math.sin(a) * 0.36, 1.06), (0.08, 0.08, 0.46), rot_z=a, rot_y=0.22)
    finalize_obj(bm_b, "CrystalPedestal_Bronze", mat_bronze)

    bm_c = bmesh.new()
    add_cyl(bm_c, (0.0, 0.0, 0.26), 0.30, 0.02, 0.52, segs=6)
    add_cyl(bm_c, (0.0, 0.0, -0.26), 0.02, 0.30, 0.52, segs=6)
    finalize_obj(bm_c, "CrystalCore", mat_core, origin=(0.0, 0.0, 1.48))

    export_glb("healing_crystal.glb")


# 8. Boss Reactor Dais (octagonal elevated platform, dark obsidian core + thin recessed ring, no white blowout!)
def build_boss_reactor_dais() -> None:
    clear_scene()
    mat_stone = make_material("Dais_Stone", (0.28, 0.27, 0.29), roughness=0.86)
    mat_obsidian = make_material("Dais_Obsidian", (0.10, 0.11, 0.15), roughness=0.42, metallic=0.38)
    mat_bronze = make_material("Dais_Bronze", (0.56, 0.40, 0.24), roughness=0.38, metallic=0.72)
    mat_cyan = make_material("Dais_Cyan", (0.22, 0.78, 0.96), roughness=0.22, emission=(0.18, 0.74, 0.94), emission_strength=1.10)

    bm_s = bmesh.new()
    add_cyl(bm_s, (0.0, 0.0, 0.08), 4.8, 4.5, 0.16, segs=8)
    add_cyl(bm_s, (0.0, 0.0, 0.18), 3.6, 3.4, 0.08, segs=8)
    finalize_obj(bm_s, "Dais_RuinsStone", mat_stone)

    # Dark carved obsidian central medallion (prevents solid cyan blowout!)
    bm_o = bmesh.new()
    add_cyl(bm_o, (0.0, 0.0, 0.225), 2.18, 2.14, 0.05, segs=8)
    add_cyl(bm_o, (0.0, 0.0, 0.252), 1.32, 1.28, 0.025, segs=8)
    finalize_obj(bm_o, "Dais_Obsidian", mat_obsidian)

    # Ornate bronze outer & inner ring segments
    bm_b = bmesh.new()
    for r_ring, w_ring, z_ring in [(2.42, 0.22, 0.24), (1.44, 0.14, 0.26)]:
        for i in range(8):
            a = (i + 0.5) * math.pi * 0.25
            seg_len = 2.0 * r_ring * math.tan(math.pi / 8.0) * 0.96
            add_box(bm_b, (math.cos(a) * r_ring, math.sin(a) * r_ring, z_ring), (w_ring, seg_len, 0.04), rot_z=a)
    for i in range(4):
        a = i * math.pi * 0.5
        add_box(bm_b, (math.cos(a) * 3.05, math.sin(a) * 3.05, 0.228), (1.35, 0.22, 0.03), rot_z=a)
    finalize_obj(bm_b, "Dais_Bronze", mat_bronze)

    # Thin recessed arcane cyan ring & 4 slender radial conduits
    bm_c = bmesh.new()
    for i in range(8):
        a = (i + 0.5) * math.pi * 0.25
        seg_len = 2.0 * 1.92 * math.tan(math.pi / 8.0) * 0.92
        add_box(bm_c, (math.cos(a) * 1.92, math.sin(a) * 1.92, 0.252), (0.10, seg_len, 0.018), rot_z=a)
    for i in range(4):
        a = i * math.pi * 0.5
        add_box(bm_c, (math.cos(a) * 3.08, math.sin(a) * 3.08, 0.244), (1.18, 0.075, 0.018), rot_z=a)
    finalize_obj(bm_c, "Dais_ConduitCyan", mat_cyan)
    export_glb("boss_reactor_dais.glb")


# 9. Stone Tablet (puzzle clue stele)
def build_stone_tablet() -> None:
    clear_scene()
    mat_stone = make_material("Tablet_Stone", (0.30, 0.35, 0.44), roughness=0.84)
    mat_cyan = make_material("Tablet_Cyan", (0.30, 0.90, 1.0), roughness=0.2, emission=(0.24, 0.86, 1.0), emission_strength=2.6)

    bm_s = bmesh.new()
    add_box(bm_s, (0.0, 0.0, 0.14), (1.28, 0.72, 0.28))
    add_box(bm_s, (0.0, 0.0, 0.96), (0.98, 0.34, 1.38))
    add_box(bm_s, (0.0, 0.0, 1.72), (0.76, 0.32, 0.24))
    finalize_obj(bm_s, "Tablet_RuinsStone-col", mat_stone)

    bm_c = bmesh.new()
    for rz in (0.72, 0.96, 1.20):
        add_box(bm_c, (0.0, -0.18, rz), (0.64, 0.03, 0.06))
    finalize_obj(bm_c, "Tablet_ConduitCyan", mat_cyan)
    export_glb("stone_tablet.glb")


# 10. Broken Archway (open center!)
def build_broken_archway() -> None:
    clear_scene()
    mat_stone = make_material("Arch_Stone", (0.28, 0.33, 0.42), roughness=0.86)
    mat_bronze = make_material("Arch_Bronze", (0.50, 0.37, 0.24), roughness=0.45, metallic=0.65)

    bm_s = bmesh.new()
    for sx in (-2.2, 2.2):
        add_box(bm_s, (sx, 0.0, 1.65), (0.85, 0.95, 3.30))
    add_box(bm_s, (-1.15, 0.0, 3.35), (2.20, 0.90, 0.56), rot_y=0.06)
    add_box(bm_s, (1.35, 0.0, 3.22), (1.75, 0.90, 0.48), rot_y=-0.08)
    finalize_obj(bm_s, "Arch_RuinsStone-col", mat_stone)

    bm_b = bmesh.new()
    add_box(bm_b, (-2.2, -0.49, 1.55), (0.22, 0.06, 2.40))
    add_box(bm_b, (2.2, -0.49, 1.55), (0.22, 0.06, 2.40))
    finalize_obj(bm_b, "Arch_Bronze", mat_bronze)
    export_glb("broken_archway.glb")


# 11. Steam Vent
def build_steam_vent() -> None:
    clear_scene()
    mat_bronze = make_material("Vent_Bronze", (0.52, 0.38, 0.24), roughness=0.45, metallic=0.68)
    mat_iron = make_material("Vent_Iron", (0.20, 0.22, 0.27), roughness=0.45, metallic=0.80)

    bm_b = bmesh.new()
    add_cyl(bm_b, (0.0, 0.0, 0.14), 0.36, 0.28, 0.28, segs=8)
    add_cyl(bm_b, (0.0, 0.0, 0.46), 0.22, 0.22, 0.42, segs=8)
    add_cyl(bm_b, (0.0, 0.0, 0.68), 0.28, 0.24, 0.10, segs=8)
    finalize_obj(bm_b, "Vent_Bronze", mat_bronze)

    bm_i = bmesh.new()
    add_cyl(bm_i, (0.0, 0.0, 0.72), 0.18, 0.18, 0.05, segs=8)
    finalize_obj(bm_i, "Vent_Iron", mat_iron)
    export_glb("steam_vent.glb")


if __name__ == "__main__":
    build_magitek_pillar()
    build_magitek_gear_wall()
    build_magitek_lever()
    build_energy_conduit_pipe()
    build_magitek_seal_door()
    build_legendary_chest()
    build_healing_crystal()
    build_boss_reactor_dais()
    build_stone_tablet()
    build_broken_archway()
    build_steam_vent()
    print("[OK] All 11 Magitek Ruins GLB models generated cleanly.")
