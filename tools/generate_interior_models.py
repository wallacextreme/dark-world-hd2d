"""
Sprint 3 Etapa 3.2 — Blender 5.3 Architectural Interior & Landmark Models (.glb)
Exports 13 models into res://assets/models/interiors/:
1. treasure_chest.glb (Chest_Base-col + separate pivoted Chest_Lid + iron bands)
2. tavern_counter.glb (Counter_Wood-col + bottles/bar)
3. wooden_table_chairs.glb (TableChairs_Wood-col)
4. inn_bed.glb (Bed_Wood-col + Bed_Fabric)
5. stone_fireplace.glb (Fireplace_Stone-col + Fireplace_Ember)
6. blacksmith_forge.glb (Forge_Stone-col + Forge_Ember)
7. anvil.glb (Anvil_Iron-col + Anvil_Wood)
8. weapon_rack.glb (WeaponRack_Wood-col + WeaponRack_Iron)
9. bookshelf.glb (Bookshelf_Wood-col + Bookshelf_Books)
10. study_desk.glb (Desk_Wood-col + Desk_CandleGlow)
11. carpet_rug.glb (Rug_Fabric — decorative floor overlay, no -col)
12. village_gate.glb (Gate_Stone-col + Gate_Timber)
13. stone_fountain.glb (Fountain_Stone-col + Fountain_Water)
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler

ROOT = Path(__file__).resolve().parent.parent
INTERIOR_MODELS_DIR = ROOT / "assets" / "models" / "interiors"
INTERIOR_MODELS_DIR.mkdir(parents=True, exist_ok=True)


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
            bsdf.inputs["Specular IOR Level"].default_value = 0.25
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


def finalize_obj(bm: bmesh.types.BMesh, name: str, mat, tex_scale: float = 0.6, origin: tuple = (0.0, 0.0, 0.0), preserve_uv: bool = False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if not preserve_uv:
        box_project_uvs(bm, tex_scale=tex_scale)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = origin
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def add_quad_uv(bm: bmesh.types.BMesh, pts: list[tuple[float, float, float]], uvs: list[tuple[float, float]] | None = None) -> None:
    uv_layer = bm.loops.layers.uv.verify()
    if uvs is None:
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    verts = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(verts)
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv


def add_foliage_card(bm: bmesh.types.BMesh, center: tuple, width: float, height: float, rot_x: float = 0.0, rot_y: float = 0.0, rot_z: float = 0.0) -> None:
    uv_layer = bm.loops.layers.uv.verify()
    hw, hh = width * 0.5, height * 0.5
    pts = [(-hw, 0.0, -hh), (hw, 0.0, -hh), (hw, 0.0, hh), (-hw, 0.0, hh)]
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    rot_m = Euler((rot_x, rot_y, rot_z), "XYZ").to_matrix().to_4x4()
    cx, cy, cz = center
    verts = []
    for px, py, pz in pts:
        v = bm.verts.new((px, py, pz))
        v.co = rot_m @ v.co
        v.co.x += cx
        v.co.y += cy
        v.co.z += cz
        verts.append(v)
    f = bm.faces.new(verts)
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv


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


def add_cyl(bm: bmesh.types.BMesh, center: tuple, r1: float, r2: float, depth: float, segs: int = 10, rot_x: float = 0.0, rot_y: float = 0.0) -> None:
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    rot_m = Euler((rot_x, rot_y, 0.0), "XYZ").to_matrix().to_4x4()
    cx, cy, cz = center
    for v in ret["verts"]:
        if rot_x != 0.0 or rot_y != 0.0:
            v.co = rot_m @ v.co
        v.co.x += cx
        v.co.y += cy
        v.co.z += cz


def export_glb(filename: str) -> None:
    out_path = INTERIOR_MODELS_DIR / filename
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"[EXPORT] interiors/{out_path.name}")


# 1. Treasure Chest (pivoted lid for open animation!)
def build_treasure_chest() -> None:
    clear_scene()
    mat_wood = make_material("Chest_Wood", (0.42, 0.27, 0.16), roughness=0.75)
    mat_iron = make_material("Chest_Iron", (0.78, 0.65, 0.25), roughness=0.35, metallic=0.8)

    bm_base = bmesh.new()
    add_box(bm_base, (0.0, 0.0, 0.21), (0.96, 0.56, 0.42))
    finalize_obj(bm_base, "Chest_Base-col", mat_wood)

    bm_trim = bmesh.new()
    for bx in (-0.42, 0.0, 0.42):
        add_box(bm_trim, (bx, 0.0, 0.21), (0.07, 0.60, 0.43))
    add_box(bm_trim, (0.0, -0.29, 0.36), (0.14, 0.05, 0.14))  # lock clasp
    finalize_obj(bm_trim, "Chest_Iron", mat_iron)

    # Lid built relative to back hinge pivot at Blender (0, +0.28, 0.42) -> Godot (0, 0.42, +0.28)?
    # Wait: in Blender Y-forward-or-back -> Godot Z = -Blender Y.
    # Let's place hinge at Blender (0.0, 0.26, 0.42) and offset lid forward (-Y) by -0.26 so rotating X opens upward!
    bm_lid = bmesh.new()
    add_box(bm_lid, (0.0, -0.26, 0.10), (0.98, 0.58, 0.20))
    add_box(bm_lid, (0.0, -0.26, 0.22), (0.94, 0.44, 0.09))
    finalize_obj(bm_lid, "Chest_Lid", mat_wood, origin=(0.0, 0.26, 0.42))

    export_glb("treasure_chest.glb")


# 2. Tavern Counter
def build_tavern_counter() -> None:
    clear_scene()
    mat_wood = make_material("Counter_Wood", (0.36, 0.24, 0.16), roughness=0.78)
    mat_trim = make_material("Counter_Brass", (0.72, 0.56, 0.26), roughness=0.4, metallic=0.7)

    bm = bmesh.new()
    add_box(bm, (0.0, 0.0, 0.50), (3.4, 0.78, 1.0))       # main front bar
    add_box(bm, (0.0, 0.0, 1.03), (3.55, 0.92, 0.10))     # counter top
    add_box(bm, (1.35, 0.72, 0.50), (0.76, 1.5, 1.0))     # L return
    add_box(bm, (1.35, 0.72, 1.03), (0.88, 1.62, 0.10))
    finalize_obj(bm, "Counter_Wood-col", mat_wood)

    bm_b = bmesh.new()
    for px in (-1.2, -0.4, 0.4, 1.1):
        add_cyl(bm_b, (px, -0.15, 1.22), 0.07, 0.05, 0.28, segs=8)
    finalize_obj(bm_b, "Counter_Props", mat_trim)
    export_glb("tavern_counter.glb")


# 3. Wooden Table & Chairs (with tankards & glowing candle)
def build_table_chairs() -> None:
    clear_scene()
    mat_wood = make_material("Table_Wood", (0.40, 0.28, 0.18), roughness=0.8)
    mat_brass = make_material("Table_Brass", (0.78, 0.60, 0.26), roughness=0.35, metallic=0.8)
    mat_wax = make_material("Table_Wax", (0.94, 0.89, 0.77), roughness=0.6)
    mat_flame = make_material("Table_FlameGlow", (1.0, 0.86, 0.42), roughness=0.2, emission=(1.0, 0.72, 0.22), emission_strength=3.2)

    bm = bmesh.new()
    # Table
    add_box(bm, (0.0, 0.0, 0.76), (1.55, 0.96, 0.09))
    for lx in (-0.64, 0.64):
        for ly in (-0.36, 0.36):
            add_box(bm, (lx, ly, 0.38), (0.10, 0.10, 0.74))
    # Two chairs flanking left & right
    for cx, back_x in [(-1.05, -1.24), (1.05, 1.24)]:
        add_box(bm, (cx, 0.0, 0.44), (0.46, 0.46, 0.07))
        add_box(bm, (back_x, 0.0, 0.74), (0.07, 0.46, 0.58))
        for dx in (-0.18, 0.18):
            for dy in (-0.18, 0.18):
                add_box(bm, (cx + dx, dy, 0.22), (0.06, 0.06, 0.44))
    finalize_obj(bm, "TableChairs_Wood-col", mat_wood)

    bm_br = bmesh.new()
    # Two tankards + candle saucer
    for tx, ty in [(-0.42, -0.14), (0.38, 0.16)]:
        add_cyl(bm_br, (tx, ty, 0.88), 0.065, 0.055, 0.15, segs=8)
        add_box(bm_br, (tx + 0.07, ty, 0.88), (0.04, 0.03, 0.09))
    add_cyl(bm_br, (0.02, -0.02, 0.815), 0.075, 0.06, 0.025, segs=8)
    finalize_obj(bm_br, "Table_Brass", mat_brass)

    bm_wx = bmesh.new()
    add_cyl(bm_wx, (0.02, -0.02, 0.89), 0.028, 0.025, 0.13, segs=8)
    finalize_obj(bm_wx, "Table_Wax", mat_wax)

    bm_fl = bmesh.new()
    add_cyl(bm_fl, (0.02, -0.02, 0.985), 0.022, 0.004, 0.065, segs=6)
    finalize_obj(bm_fl, "Table_FlameGlow", mat_flame)

    export_glb("wooden_table_chairs.glb")


# 4. Inn Bed
def build_inn_bed() -> None:
    clear_scene()
    mat_wood = make_material("Bed_Wood", (0.34, 0.22, 0.14), roughness=0.8)
    mat_fabric = make_material("Bed_Fabric", (0.64, 0.26, 0.26), roughness=0.9)

    bm_w = bmesh.new()
    add_box(bm_w, (0.0, 0.0, 0.24), (1.18, 2.05, 0.26))
    add_box(bm_w, (0.0, 0.98, 0.56), (1.22, 0.10, 0.88))  # headboard
    add_box(bm_w, (0.0, -0.98, 0.38), (1.22, 0.10, 0.52)) # footboard
    finalize_obj(bm_w, "Bed_Wood-col", mat_wood)

    bm_f = bmesh.new()
    add_box(bm_f, (0.0, -0.10, 0.44), (1.06, 1.65, 0.20))
    add_box(bm_f, (0.0, 0.68, 0.52), (0.76, 0.34, 0.14))  # pillow
    finalize_obj(bm_f, "Bed_Fabric", mat_fabric)
    export_glb("inn_bed.glb")


# 5. Stone Fireplace (with glowing embers)
def build_fireplace() -> None:
    clear_scene()
    mat_stone = make_material("Fireplace_Stone", (0.38, 0.37, 0.40), roughness=0.86)
    mat_ember = make_material("Fireplace_Ember", (1.0, 0.45, 0.12), roughness=0.3, emission=(1.0, 0.42, 0.10), emission_strength=3.5)

    bm_s = bmesh.new()
    add_box(bm_s, (0.0, 0.12, 0.10), (2.3, 1.15, 0.20))   # hearth slab
    add_box(bm_s, (-0.82, 0.15, 0.85), (0.52, 0.85, 1.5)) # left pier
    add_box(bm_s, (0.82, 0.15, 0.85), (0.52, 0.85, 1.5))  # right pier
    add_box(bm_s, (0.0, 0.45, 0.85), (1.3, 0.25, 1.5))    # back wall
    add_box(bm_s, (0.0, 0.12, 1.62), (2.36, 0.96, 0.24))  # mantle
    add_box(bm_s, (0.0, 0.22, 2.55), (1.45, 0.72, 1.7))   # chimney flue
    finalize_obj(bm_s, "Fireplace_Stone-col", mat_stone)

    bm_e = bmesh.new()
    add_box(bm_e, (0.0, 0.08, 0.32), (0.95, 0.46, 0.24))
    finalize_obj(bm_e, "Fireplace_Ember", mat_ember)
    export_glb("stone_fireplace.glb")


# 6. Blacksmith Forge
def build_forge() -> None:
    clear_scene()
    mat_stone = make_material("Forge_Stone", (0.30, 0.29, 0.32), roughness=0.88)
    mat_ember = make_material("Forge_Ember", (1.0, 0.38, 0.08), roughness=0.25, emission=(1.0, 0.36, 0.06), emission_strength=4.2)

    bm_s = bmesh.new()
    add_box(bm_s, (0.0, 0.0, 0.45), (2.2, 1.4, 0.90))     # base hearth
    add_box(bm_s, (-0.85, 0.15, 1.25), (0.45, 1.0, 0.85))
    add_box(bm_s, (0.85, 0.15, 1.25), (0.45, 1.0, 0.85))
    add_box(bm_s, (0.0, 0.45, 1.35), (1.5, 0.35, 1.0))
    add_box(bm_s, (0.0, 0.05, 2.25), (1.75, 1.1, 1.2))    # tapered chimney hood
    finalize_obj(bm_s, "Forge_Stone-col", mat_stone)

    bm_e = bmesh.new()
    add_box(bm_e, (0.0, -0.05, 0.96), (1.15, 0.78, 0.20))
    finalize_obj(bm_e, "Forge_Ember", mat_ember)
    export_glb("blacksmith_forge.glb")


# 7. Anvil
def build_anvil() -> None:
    clear_scene()
    mat_iron = make_material("Anvil_Iron", (0.18, 0.19, 0.22), roughness=0.4, metallic=0.82)
    mat_wood = make_material("Anvil_Wood", (0.36, 0.24, 0.16), roughness=0.85)

    bm_w = bmesh.new()
    add_cyl(bm_w, (0.0, 0.0, 0.28), 0.34, 0.32, 0.56, segs=10)
    finalize_obj(bm_w, "Anvil_Wood", mat_wood)

    bm_i = bmesh.new()
    add_box(bm_i, (0.0, 0.0, 0.62), (0.58, 0.34, 0.14))
    add_box(bm_i, (0.0, 0.0, 0.78), (0.40, 0.22, 0.20))
    add_box(bm_i, (0.08, 0.0, 0.92), (0.78, 0.28, 0.14))
    add_cyl(bm_i, (-0.42, 0.0, 0.92), 0.12, 0.03, 0.34, segs=8, rot_y=-1.57)
    finalize_obj(bm_i, "Anvil_Iron-col", mat_iron)
    export_glb("anvil.glb")


# 8. Weapon Rack
def build_weapon_rack() -> None:
    clear_scene()
    mat_wood = make_material("Rack_Wood", (0.38, 0.26, 0.17), roughness=0.8)
    mat_iron = make_material("Rack_Iron", (0.65, 0.70, 0.78), roughness=0.35, metallic=0.85)

    bm_w = bmesh.new()
    add_box(bm_w, (-0.75, 0.0, 0.90), (0.12, 0.42, 1.8))
    add_box(bm_w, (0.75, 0.0, 0.90), (0.12, 0.42, 1.8))
    add_box(bm_w, (0.0, 0.0, 0.30), (1.62, 0.24, 0.10))
    add_box(bm_w, (0.0, 0.0, 1.45), (1.62, 0.18, 0.10))
    finalize_obj(bm_w, "WeaponRack_Wood-col", mat_wood)

    bm_i = bmesh.new()
    for sx in (-0.45, -0.15, 0.15, 0.45):
        add_box(bm_i, (sx, 0.0, 0.95), (0.06, 0.04, 1.35))
        add_box(bm_i, (sx, 0.0, 1.45), (0.20, 0.06, 0.06))
    finalize_obj(bm_i, "WeaponRack_Iron", mat_iron)
    export_glb("weapon_rack.glb")


# 9. Bookshelf (multi-color book spines)
def build_bookshelf() -> None:
    clear_scene()
    mat_wood = make_material("Bookshelf_Wood", (0.36, 0.24, 0.15), roughness=0.8)
    mat_red = make_material("Bookshelf_BookRed", (0.55, 0.16, 0.16), roughness=0.72)
    mat_blue = make_material("Bookshelf_BookBlue", (0.16, 0.27, 0.44), roughness=0.72)
    mat_brown = make_material("Bookshelf_BookBrown", (0.38, 0.24, 0.15), roughness=0.75)

    bm_w = bmesh.new()
    add_box(bm_w, (0.0, 0.18, 1.25), (1.6, 0.10, 2.5))
    add_box(bm_w, (-0.75, 0.0, 1.25), (0.10, 0.44, 2.5))
    add_box(bm_w, (0.75, 0.0, 1.25), (0.10, 0.44, 2.5))
    for sz in (0.15, 0.72, 1.30, 1.88, 2.44):
        add_box(bm_w, (0.0, 0.0, sz), (1.58, 0.44, 0.08))
    finalize_obj(bm_w, "Bookshelf_Wood-col", mat_wood)

    bm_red = bmesh.new()
    bm_blue = bmesh.new()
    bm_brown = bmesh.new()
    shelf_z = (0.37, 0.94, 1.52, 2.10)
    slots_x = (-0.61, -0.46, -0.31, -0.16, -0.01, 0.14, 0.29, 0.44, 0.59)
    for row_i, sz in enumerate(shelf_z):
        for col_i, bx in enumerate(slots_x):
            if (row_i + col_i) % 7 == 6:
                continue  # breathing gap with horizontal stack feel
            h_var = 0.30 + ((row_i * 2 + col_i) % 4) * 0.045
            w_var = 0.10 + ((col_i + row_i) % 3) * 0.02
            d_var = 0.24 + ((row_i + col_i) % 2) * 0.06
            tilt = 0.14 if (row_i + col_i) % 6 == 5 else 0.0
            target_bm = [bm_red, bm_blue, bm_brown][(row_i * 2 + col_i) % 3]
            add_box(target_bm, (bx, -0.02, sz), (w_var, d_var, h_var), rot_y=tilt)
    finalize_obj(bm_red, "Bookshelf_BookRed", mat_red)
    finalize_obj(bm_blue, "Bookshelf_BookBlue", mat_blue)
    finalize_obj(bm_brown, "Bookshelf_BookBrown", mat_brown)
    export_glb("bookshelf.glb")


# 10. Study Desk
def build_study_desk() -> None:
    clear_scene()
    mat_wood = make_material("Desk_Wood", (0.38, 0.26, 0.17), roughness=0.8)
    mat_glow = make_material("Desk_CandleGlow", (1.0, 0.82, 0.45), roughness=0.2, emission=(1.0, 0.72, 0.30), emission_strength=3.5)

    bm_w = bmesh.new()
    add_box(bm_w, (0.0, 0.0, 0.78), (1.65, 0.88, 0.10))
    add_box(bm_w, (-0.64, 0.0, 0.39), (0.28, 0.76, 0.78))
    add_box(bm_w, (0.64, 0.0, 0.39), (0.28, 0.76, 0.78))
    finalize_obj(bm_w, "Desk_Wood-col", mat_wood)

    bm_g = bmesh.new()
    add_cyl(bm_g, (0.52, -0.15, 0.94), 0.04, 0.035, 0.22, segs=8)
    finalize_obj(bm_g, "Desk_CandleGlow", mat_glow)
    export_glb("study_desk.glb")


# 11. Carpet Rug (no collider, explicit 1:1 UV on top tapestry face)
def build_carpet_rug() -> None:
    clear_scene()
    mat_rug = make_material("Rug_Fabric", (0.55, 0.18, 0.20), roughness=0.9)
    bm = bmesh.new()
    hw, hd, th = 1.9, 1.3, 0.028
    # Explicit box with 0..1 UV mapping on top face so ornate rug tapestry aligns perfectly!
    add_quad_uv(bm, [(-hw, -hd, th), (hw, -hd, th), (hw, hd, th), (-hw, hd, th)], [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
    # Thin dark perimeter sides
    add_quad_uv(bm, [(-hw, -hd, 0.0), (hw, -hd, 0.0), (hw, -hd, th), (-hw, -hd, th)], [(0.0, 0.0), (1.0, 0.0), (1.0, 0.05), (0.0, 0.05)])
    add_quad_uv(bm, [(hw, hd, 0.0), (-hw, hd, 0.0), (-hw, hd, th), (hw, hd, th)], [(0.0, 0.0), (1.0, 0.0), (1.0, 0.05), (0.0, 0.05)])
    add_quad_uv(bm, [(-hw, hd, 0.0), (-hw, -hd, 0.0), (-hw, -hd, th), (-hw, hd, th)], [(0.0, 0.0), (0.05, 0.0), (0.05, 1.0), (0.0, 1.0)])
    add_quad_uv(bm, [(hw, -hd, 0.0), (hw, hd, 0.0), (hw, hd, th), (hw, -hd, th)], [(0.95, 0.0), (1.0, 0.0), (1.0, 1.0), (0.95, 1.0)])
    finalize_obj(bm, "Rug_Fabric", mat_rug, tex_scale=1.0, preserve_uv=True)
    export_glb("carpet_rug.glb")


# 12. Village South Gate
def build_village_gate() -> None:
    clear_scene()
    mat_stone = make_material("Gate_Stone", (0.40, 0.39, 0.42), roughness=0.85)
    mat_timber = make_material("Gate_Timber", (0.30, 0.21, 0.15), roughness=0.82)

    bm_s = bmesh.new()
    # Twin stone guard towers/pillars + arched stone lintel
    for sx in (-2.2, 2.2):
        add_box(bm_s, (sx, 0.0, 1.8), (1.35, 1.35, 3.6))
        add_box(bm_s, (sx, 0.0, 3.72), (1.52, 1.52, 0.24))
    add_box(bm_s, (0.0, 0.0, 3.45), (3.3, 1.1, 0.85))
    # Battlements
    for cx in (-2.5, -1.4, -0.4, 0.4, 1.4, 2.5):
        add_box(bm_s, (cx, -0.42, 4.02), (0.48, 0.30, 0.40))
    finalize_obj(bm_s, "Gate_Stone-col", mat_stone, tex_scale=0.55)

    bm_t = bmesh.new()
    add_box(bm_t, (0.0, 0.0, 2.95), (3.1, 0.28, 0.26))
    finalize_obj(bm_t, "Gate_Timber", mat_timber, tex_scale=0.6)
    export_glb("village_gate.glb")


# 13. Central Plaza Stone Fountain
def build_stone_fountain() -> None:
    clear_scene()
    mat_stone = make_material("Fountain_Stone", (0.44, 0.45, 0.48), roughness=0.8)
    mat_water = make_material("Fountain_Water", (0.14, 0.34, 0.48), roughness=0.08)

    bm_s = bmesh.new()
    add_cyl(bm_s, (0.0, 0.0, 0.28), 1.85, 1.75, 0.56, segs=8)
    add_cyl(bm_s, (0.0, 0.0, 0.85), 0.42, 0.32, 1.15, segs=8)
    add_cyl(bm_s, (0.0, 0.0, 1.38), 0.78, 0.65, 0.22, segs=8)
    add_cyl(bm_s, (0.0, 0.0, 1.72), 0.24, 0.14, 0.55, segs=8)
    finalize_obj(bm_s, "Fountain_Stone-col", mat_stone, tex_scale=0.6)

    bm_w = bmesh.new()
    add_cyl(bm_w, (0.0, 0.0, 0.52), 1.55, 1.55, 0.06, segs=8)
    finalize_obj(bm_w, "Fountain_Water", mat_water, tex_scale=0.8)
    export_glb("stone_fountain.glb")


# 14. 3D Exit Doorway (mandatory visible exit portal for all interiors, NO -col on threshold/opening)
def build_exit_doorway() -> None:
    clear_scene()
    mat_stone = make_material("ExitDoor_StoneArch", (0.42, 0.41, 0.45), roughness=0.86)
    mat_door = make_material("ExitDoor_TimberDoor", (0.34, 0.22, 0.14), roughness=0.78)
    mat_iron = make_material("ExitDoor_IronHinges", (0.15, 0.16, 0.19), roughness=0.40, metallic=0.82)
    mat_brass = make_material("ExitDoor_BrassHandle", (0.80, 0.62, 0.26), roughness=0.32, metallic=0.84)
    mat_light = make_material("ExitDoor_LightSlit", (0.64, 0.82, 1.0), roughness=0.2, emission=(0.55, 0.78, 1.0), emission_strength=3.2)
    mat_rug = make_material("ExitDoor_Doormat", (0.58, 0.22, 0.22), roughness=0.92)

    bm_s = bmesh.new()
    # Left & right sculpted jamb piers + bases + capitals (back at y=+0.22, projecting to -Y)
    for sx in (-0.84, 0.84):
        add_box(bm_s, (sx, -0.02, 1.24), (0.32, 0.44, 2.48))
        add_box(bm_s, (sx, -0.04, 0.12), (0.38, 0.50, 0.24))
        add_box(bm_s, (sx, -0.04, 2.42), (0.38, 0.50, 0.20))
    # Stepped arched stone lintel & keystone
    add_box(bm_s, (0.0, -0.04, 2.62), (2.06, 0.50, 0.34))
    add_box(bm_s, (0.0, -0.06, 2.84), (1.42, 0.48, 0.18))
    add_box(bm_s, (0.0, -0.08, 2.74), (0.32, 0.52, 0.42))
    # Two stone threshold steps (low walkable geometry, no -col)
    add_box(bm_s, (0.0, -0.26, 0.08), (1.76, 0.42, 0.16))
    add_box(bm_s, (0.0, -0.58, 0.03), (1.92, 0.34, 0.06))
    finalize_obj(bm_s, "ExitDoor_StoneArch", mat_stone, tex_scale=0.65)

    # Recessed moonlight / exterior slit inside frame
    bm_l = bmesh.new()
    add_box(bm_l, (0.0, 0.14, 1.24), (1.34, 0.06, 2.28))
    finalize_obj(bm_l, "ExitDoor_LightSlit", mat_light, tex_scale=0.5)

    # Thick timber door leaf hinged at left jamb (x=-0.66, y=-0.02), swung 24 deg inward (-Y)
    hinge_x, hinge_y = -0.66, -0.02
    door_ang = -0.42  # radians toward -Y (room interior)
    cos_a, sin_a = math.cos(door_ang), math.sin(door_ang)

    def door_pt(lx: float, ly: float, lz: float) -> tuple:
        return (hinge_x + lx * cos_a - ly * sin_a, hinge_y + lx * sin_a + ly * cos_a, lz)

    bm_d = bmesh.new()
    add_box(bm_d, door_pt(0.66, 0.0, 1.22), (1.32, 0.11, 2.26), rot_z=door_ang)
    for px in (0.22, 0.66, 1.10):
        add_box(bm_d, door_pt(px, -0.06, 1.22), (0.06, 0.03, 2.18), rot_z=door_ang)
    add_box(bm_d, door_pt(0.66, -0.07, 0.55), (1.26, 0.04, 0.12), rot_z=door_ang)
    add_box(bm_d, door_pt(0.66, -0.07, 1.88), (1.26, 0.04, 0.12), rot_z=door_ang)
    finalize_obj(bm_d, "ExitDoor_TimberDoor", mat_door, tex_scale=0.7)

    # Iron strap hinges & lock escutcheon on door leaf
    bm_i = bmesh.new()
    for hz in (0.45, 1.22, 1.98):
        add_box(bm_i, door_pt(0.32, -0.08, hz), (0.62, 0.03, 0.08), rot_z=door_ang)
    add_box(bm_i, door_pt(1.16, -0.08, 1.08), (0.14, 0.04, 0.24), rot_z=door_ang)
    finalize_obj(bm_i, "ExitDoor_IronHinges", mat_iron)

    # Brass ring handle
    bm_b = bmesh.new()
    add_cyl(bm_b, door_pt(1.16, -0.12, 1.04), 0.065, 0.065, 0.03, segs=8, rot_x=1.57)
    add_box(bm_b, door_pt(1.16, -0.10, 1.10), (0.05, 0.05, 0.05), rot_z=door_ang)
    finalize_obj(bm_b, "ExitDoor_BrassHandle", mat_brass)

    # Woven doormat at base of steps
    bm_m = bmesh.new()
    add_box(bm_m, (0.0, -0.96, 0.015), (1.45, 0.72, 0.025))
    finalize_obj(bm_m, "ExitDoor_Doormat", mat_rug, tex_scale=0.5)

    export_glb("exit_doorway.glb")


# 15. Wall Pillar
def build_wall_pillar() -> None:
    clear_scene()
    mat_stone = make_material("Pillar_Stone", (0.40, 0.39, 0.43), roughness=0.84)
    mat_wood = make_material("Pillar_Wood", (0.34, 0.22, 0.14), roughness=0.8)

    bm_s = bmesh.new()
    add_box(bm_s, (0.0, 0.0, 0.24), (0.44, 0.44, 0.48))
    add_box(bm_s, (0.0, 0.0, 0.52), (0.38, 0.38, 0.12))
    add_box(bm_s, (0.0, 0.0, 3.62), (0.44, 0.44, 0.22))
    finalize_obj(bm_s, "Pillar_Stone", mat_stone)

    bm_w = bmesh.new()
    add_box(bm_w, (0.0, 0.0, 2.04), (0.32, 0.32, 2.94))
    add_box(bm_w, (0.0, -0.18, 3.38), (0.24, 0.14, 0.30))  # corbel bracket
    finalize_obj(bm_w, "Pillar_Wood", mat_wood)
    export_glb("wall_pillar.glb")


# 16. Wall Shelf with Colored Potions, Jars & Books
def build_wall_shelf_bottles() -> None:
    clear_scene()
    mat_wood = make_material("Shelf_Wood", (0.36, 0.24, 0.15), roughness=0.8)
    mat_em = make_material("Shelf_PotionEmerald", (0.16, 0.85, 0.45), roughness=0.2, emission=(0.15, 0.9, 0.45), emission_strength=1.2)
    mat_co = make_material("Shelf_PotionCobalt", (0.20, 0.52, 0.96), roughness=0.2, emission=(0.20, 0.55, 1.0), emission_strength=1.3)
    mat_ru = make_material("Shelf_PotionRuby", (0.92, 0.22, 0.28), roughness=0.2, emission=(0.95, 0.20, 0.25), emission_strength=1.2)
    mat_cer = make_material("Shelf_Ceramic", (0.68, 0.40, 0.26), roughness=0.6)
    mat_red = make_material("Shelf_BookRed", (0.58, 0.18, 0.18), roughness=0.75)
    mat_blue = make_material("Shelf_BookBlue", (0.18, 0.30, 0.50), roughness=0.75)

    bm_w = bmesh.new()
    add_box(bm_w, (0.0, 0.0, 0.0), (1.68, 0.34, 0.07))
    add_box(bm_w, (0.0, 0.0, 0.52), (1.68, 0.32, 0.07))
    for bx in (-0.66, 0.66):
        add_box(bm_w, (bx, 0.06, -0.15), (0.08, 0.22, 0.24))
        add_box(bm_w, (bx, 0.06, 0.37), (0.08, 0.20, 0.24))
    finalize_obj(bm_w, "Shelf_Wood", mat_wood)

    bm_em = bmesh.new()
    add_cyl(bm_em, (-0.58, -0.02, 0.16), 0.07, 0.04, 0.24, segs=8)
    add_cyl(bm_em, (0.48, -0.02, 0.68), 0.06, 0.035, 0.22, segs=8)
    finalize_obj(bm_em, "Shelf_PotionEmerald", mat_em)

    bm_co = bmesh.new()
    add_cyl(bm_co, (-0.36, -0.02, 0.18), 0.065, 0.03, 0.28, segs=8)
    add_cyl(bm_co, (0.26, -0.02, 0.67), 0.055, 0.03, 0.20, segs=8)
    finalize_obj(bm_co, "Shelf_PotionCobalt", mat_co)

    bm_ru = bmesh.new()
    add_cyl(bm_ru, (-0.16, -0.02, 0.15), 0.06, 0.035, 0.22, segs=8)
    finalize_obj(bm_ru, "Shelf_PotionRuby", mat_ru)

    bm_ce = bmesh.new()
    add_cyl(bm_ce, (0.58, -0.02, 0.17), 0.10, 0.07, 0.26, segs=8)
    add_cyl(bm_ce, (-0.54, -0.02, 0.68), 0.09, 0.07, 0.24, segs=8)
    finalize_obj(bm_ce, "Shelf_Ceramic", mat_cer)

    bm_r = bmesh.new()
    add_box(bm_r, (0.14, -0.02, 0.19), (0.10, 0.22, 0.30))
    add_box(bm_r, (-0.14, -0.02, 0.70), (0.09, 0.22, 0.28), rot_y=0.18)
    finalize_obj(bm_r, "Shelf_BookRed", mat_red)

    bm_b = bmesh.new()
    add_box(bm_b, (0.28, -0.02, 0.18), (0.11, 0.22, 0.28), rot_y=-0.12)
    add_box(bm_b, (-0.26, -0.02, 0.70), (0.09, 0.22, 0.29))
    finalize_obj(bm_b, "Shelf_BookBlue", mat_blue)

    export_glb("wall_shelf_bottles.glb")


# 17. Wall Notice Board & Framed Posters (UV-mapped 1:1 to parchment_board.png)
def build_wall_frames_board() -> None:
    clear_scene()
    mat_wood = make_material("Board_Wood", (0.36, 0.24, 0.15), roughness=0.8)
    mat_parch = make_material("Board_Parchment", (0.86, 0.80, 0.66), roughness=0.88)
    mat_iron = make_material("Board_Iron", (0.18, 0.19, 0.22), roughness=0.45, metallic=0.8)

    bm_w = bmesh.new()
    # Thick oak frame around unified poster study board (1.52m x 0.98m)
    add_box(bm_w, (0.0, 0.03, 0.0), (1.52, 0.06, 0.98))
    add_box(bm_w, (0.0, -0.02, 0.49), (1.60, 0.09, 0.08))
    add_box(bm_w, (0.0, -0.02, -0.49), (1.60, 0.09, 0.08))
    add_box(bm_w, (-0.76, -0.02, 0.0), (0.08, 0.09, 1.04))
    add_box(bm_w, (0.76, -0.02, 0.0), (0.08, 0.09, 1.04))
    finalize_obj(bm_w, "Board_Wood", mat_wood)

    bm_p = bmesh.new()
    # Front -Y face mapped 1:1 to parchment_board.png!
    add_quad_uv(bm_p, [(-0.72, -0.012, -0.45), (0.72, -0.012, -0.45), (0.72, -0.012, 0.45), (-0.72, -0.012, 0.45)], [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
    finalize_obj(bm_p, "Board_Parchment", mat_parch, tex_scale=1.0, preserve_uv=True)

    bm_i = bmesh.new()
    for bx in (-0.48, 0.48):
        add_box(bm_i, (bx, 0.0, 0.54), (0.06, 0.05, 0.08))
    finalize_obj(bm_i, "Board_Iron", mat_iron)

    export_glb("wall_frames_board.glb")


# 18. Wall Sconce
def build_wall_sconce() -> None:
    clear_scene()
    mat_iron = make_material("Sconce_Iron", (0.16, 0.17, 0.20), roughness=0.4, metallic=0.82)
    mat_wax = make_material("Sconce_Wax", (0.94, 0.89, 0.77), roughness=0.6)
    mat_flame = make_material("Sconce_FlameGlow", (1.0, 0.86, 0.42), roughness=0.2, emission=(1.0, 0.72, 0.22), emission_strength=3.5)

    bm_i = bmesh.new()
    add_box(bm_i, (0.0, 0.04, 0.0), (0.14, 0.05, 0.38))
    add_box(bm_i, (0.0, -0.10, -0.04), (0.06, 0.26, 0.05))
    add_cyl(bm_i, (0.0, -0.22, -0.01), 0.10, 0.08, 0.04, segs=8)
    finalize_obj(bm_i, "Sconce_Iron", mat_iron)

    bm_w = bmesh.new()
    add_cyl(bm_w, (0.0, -0.22, 0.10), 0.036, 0.032, 0.20, segs=8)
    finalize_obj(bm_w, "Sconce_Wax", mat_wax)

    bm_f = bmesh.new()
    add_cyl(bm_f, (0.0, -0.22, 0.24), 0.026, 0.005, 0.08, segs=6)
    finalize_obj(bm_f, "Sconce_FlameGlow", mat_flame)
    export_glb("wall_sconce.glb")


# 19. Suspended Chandelier
def build_chandelier() -> None:
    clear_scene()
    mat_iron = make_material("Chandelier_Iron", (0.16, 0.17, 0.20), roughness=0.4, metallic=0.82)
    mat_brass = make_material("Chandelier_Brass", (0.80, 0.62, 0.26), roughness=0.35, metallic=0.82)
    mat_wax = make_material("Chandelier_Wax", (0.94, 0.89, 0.77), roughness=0.6)
    mat_flame = make_material("Chandelier_FlameGlow", (1.0, 0.86, 0.42), roughness=0.2, emission=(1.0, 0.72, 0.22), emission_strength=3.5)

    bm_i = bmesh.new()
    add_cyl(bm_i, (0.0, 0.0, 0.62), 0.03, 0.03, 1.12, segs=6)
    rad = 0.82
    for i in range(6):
        ang = i * math.pi / 3.0
        nx = (i + 1) * math.pi / 3.0
        cx = math.cos((ang + nx) * 0.5) * rad * 0.86
        cy = math.sin((ang + nx) * 0.5) * rad * 0.86
        add_box(bm_i, (cx, cy, 0.0), (0.86, 0.07, 0.08), rot_z=(ang + nx) * 0.5 + math.pi * 0.5)
        add_box(bm_i, (math.cos(ang) * rad * 0.48, math.sin(ang) * rad * 0.48, 0.28), (0.92, 0.04, 0.04), rot_z=ang, rot_y=0.52)
    finalize_obj(bm_i, "Chandelier_Iron", mat_iron)

    bm_b = bmesh.new()
    bm_w = bmesh.new()
    bm_f = bmesh.new()
    for i in range(6):
        ang = i * math.pi / 3.0
        px = math.cos(ang) * rad * 0.88
        py = math.sin(ang) * rad * 0.88
        add_cyl(bm_b, (px, py, 0.06), 0.08, 0.06, 0.04, segs=8)
        add_cyl(bm_w, (px, py, 0.16), 0.032, 0.028, 0.16, segs=8)
        add_cyl(bm_f, (px, py, 0.27), 0.024, 0.004, 0.07, segs=6)
    finalize_obj(bm_b, "Chandelier_Brass", mat_brass)
    finalize_obj(bm_w, "Chandelier_Wax", mat_wax)
    finalize_obj(bm_f, "Chandelier_FlameGlow", mat_flame)
    export_glb("chandelier.glb")


# 20. Irregular Book Stacks (floor / corner clutter, no -col)
def build_book_stacks() -> None:
    clear_scene()
    mat_red = make_material("BookStack_BookRed", (0.58, 0.17, 0.17), roughness=0.75)
    mat_blue = make_material("BookStack_BookBlue", (0.17, 0.29, 0.48), roughness=0.75)
    mat_brown = make_material("BookStack_BookBrown", (0.38, 0.24, 0.15), roughness=0.78)
    mat_parch = make_material("BookStack_Parchment", (0.86, 0.80, 0.66), roughness=0.88)

    bm_r, bm_bl, bm_br, bm_p = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

    def add_tome(bm_cover, cx: float, cy: float, cz: float, sx: float, sy: float, sz: float, rz: float = 0.0) -> None:
        add_box(bm_cover, (cx, cy, cz), (sx, sy, sz), rot_z=rz)
        add_box(bm_p, (cx, cy, cz), (sx * 0.88, sy * 0.88, sz * 0.68), rot_z=rz)

    # Tall pile A
    add_tome(bm_br, -0.22, 0.04, 0.045, 0.36, 0.28, 0.09, 0.05)
    add_tome(bm_r, -0.21, 0.05, 0.135, 0.34, 0.26, 0.08, -0.12)
    add_tome(bm_bl, -0.23, 0.03, 0.215, 0.30, 0.24, 0.08, 0.18)
    add_tome(bm_r, -0.22, 0.04, 0.290, 0.26, 0.21, 0.07, -0.06)
    # Medium pile B
    add_tome(bm_bl, 0.22, -0.06, 0.045, 0.34, 0.26, 0.09, -0.15)
    add_tome(bm_br, 0.23, -0.05, 0.130, 0.30, 0.24, 0.08, 0.10)
    # Leaning tome C
    add_tome(bm_r, 0.04, 0.22, 0.04, 0.32, 0.24, 0.07, 0.42)

    finalize_obj(bm_r, "BookStack_BookRed", mat_red)
    finalize_obj(bm_bl, "BookStack_BookBlue", mat_blue)
    finalize_obj(bm_br, "BookStack_BookBrown", mat_brown)
    finalize_obj(bm_p, "BookStack_Parchment", mat_parch)
    export_glb("book_stacks.glb")


# 21. Woven Scroll Basket
def build_scroll_basket() -> None:
    clear_scene()
    mat_wood = make_material("Basket_Wood", (0.48, 0.34, 0.20), roughness=0.84)
    mat_parch = make_material("Scrolls_Parchment", (0.88, 0.82, 0.68), roughness=0.86)
    mat_red = make_material("Scrolls_BookRed", (0.62, 0.18, 0.18), roughness=0.7)

    bm_w = bmesh.new()
    add_cyl(bm_w, (0.0, 0.0, 0.28), 0.26, 0.34, 0.56, segs=10)
    add_cyl(bm_w, (0.0, 0.0, 0.54), 0.36, 0.36, 0.06, segs=10)
    add_cyl(bm_w, (0.0, 0.0, 0.14), 0.29, 0.29, 0.05, segs=10)
    finalize_obj(bm_w, "Basket_Wood", mat_wood)

    bm_p = bmesh.new()
    bm_r = bmesh.new()
    scroll_cfg = [
        (-0.10, -0.06, 0.54, 0.14, -0.10),
        (0.11, -0.08, 0.58, -0.16, 0.12),
        (0.0, 0.10, 0.60, 0.10, 0.16),
        (-0.14, 0.08, 0.52, -0.18, -0.14),
        (0.14, 0.09, 0.55, 0.20, -0.08),
        (0.01, -0.12, 0.56, -0.08, 0.22),
    ]
    for sx, sy, sz, rx, ry in scroll_cfg:
        add_cyl(bm_p, (sx, sy, sz), 0.048, 0.048, 0.62, segs=8, rot_x=rx, rot_y=ry)
        add_cyl(bm_r, (sx, sy, sz + 0.05), 0.054, 0.054, 0.04, segs=8, rot_x=rx, rot_y=ry)
    finalize_obj(bm_p, "Scrolls_Parchment", mat_parch)
    finalize_obj(bm_r, "Scrolls_BookRed", mat_red)
    export_glb("scroll_basket.glb")


# 22. Desk Clutter (open grimoire, feather quill & inkwell, 3-candle candelabra)
def build_desk_clutter() -> None:
    clear_scene()
    mat_red = make_material("Clutter_BookRed", (0.58, 0.18, 0.18), roughness=0.75)
    mat_parch = make_material("Clutter_Parchment", (0.90, 0.85, 0.72), roughness=0.85)
    mat_brass = make_material("Clutter_Brass", (0.80, 0.62, 0.26), roughness=0.35, metallic=0.82)
    mat_quill = make_material("Clutter_QuillWhite", (0.96, 0.95, 0.92), roughness=0.6)
    mat_wax = make_material("Clutter_Wax", (0.94, 0.89, 0.77), roughness=0.6)
    mat_flame = make_material("Clutter_FlameGlow", (1.0, 0.86, 0.42), roughness=0.2, emission=(1.0, 0.72, 0.22), emission_strength=3.4)

    # Open grimoire on center-left (origin z=0 sits flush on tabletop)
    bm_r = bmesh.new()
    add_box(bm_r, (-0.18, 0.04, 0.018), (0.50, 0.36, 0.03), rot_z=0.10)
    finalize_obj(bm_r, "Clutter_BookRed", mat_red)

    bm_p = bmesh.new()
    add_box(bm_p, (-0.28, 0.04, 0.042), (0.21, 0.32, 0.032), rot_y=-0.12, rot_z=0.10)
    add_box(bm_p, (-0.08, 0.04, 0.042), (0.21, 0.32, 0.032), rot_y=0.12, rot_z=0.10)
    # Rolled map to the front-left
    add_cyl(bm_p, (-0.54, -0.14, 0.04), 0.038, 0.038, 0.34, segs=8, rot_x=1.57, rot_y=0.4)
    finalize_obj(bm_p, "Clutter_Parchment", mat_parch)

    # Inkwell + 3-candle candelabra base
    bm_b = bmesh.new()
    add_cyl(bm_b, (0.18, -0.12, 0.035), 0.045, 0.035, 0.07, segs=8)  # inkwell
    add_cyl(bm_b, (0.48, 0.08, 0.025), 0.11, 0.08, 0.05, segs=8)     # candelabra base
    add_cyl(bm_b, (0.48, 0.08, 0.16), 0.03, 0.025, 0.24, segs=8)     # stem
    add_box(bm_b, (0.48, 0.08, 0.24), (0.34, 0.035, 0.035))          # crossbar
    for cx in (0.32, 0.48, 0.64):
        add_cyl(bm_b, (cx, 0.08, 0.27), 0.045, 0.035, 0.03, segs=8)
    finalize_obj(bm_b, "Clutter_Brass", mat_brass)

    # Tall white feather quill stuck in inkwell
    bm_q = bmesh.new()
    add_box(bm_q, (0.22, -0.12, 0.16), (0.045, 0.018, 0.26), rot_y=0.35)
    finalize_obj(bm_q, "Clutter_QuillWhite", mat_quill)

    bm_w = bmesh.new()
    bm_f = bmesh.new()
    for cx, ch in [(0.32, 0.14), (0.48, 0.18), (0.64, 0.13)]:
        add_cyl(bm_w, (cx, 0.08, 0.28 + ch * 0.5), 0.024, 0.022, ch, segs=8)
        add_cyl(bm_f, (cx, 0.08, 0.28 + ch + 0.035), 0.020, 0.004, 0.06, segs=6)
    finalize_obj(bm_w, "Clutter_Wax", mat_wax)
    finalize_obj(bm_f, "Clutter_FlameGlow", mat_flame)

    export_glb("desk_clutter.glb")


# 23. Library Wooden Ladder
def build_wooden_ladder() -> None:
    clear_scene()
    mat_wood = make_material("Ladder_Wood", (0.40, 0.27, 0.17), roughness=0.8)
    bm = bmesh.new()
    tilt = -0.24  # leans top (+Z) slightly back (+Y) toward bookshelf
    cos_t, sin_t = math.cos(tilt), math.sin(tilt)
    for lx in (-0.23, 0.23):
        add_box(bm, (lx, -1.32 * sin_t, 1.32 * cos_t), (0.06, 0.09, 2.68), rot_x=tilt)
    for i in range(8):
        rz = 0.26 + i * 0.30
        add_box(bm, (0.0, -rz * sin_t, rz * cos_t), (0.44, 0.055, 0.055), rot_x=tilt)
    finalize_obj(bm, "Ladder_Wood", mat_wood)
    export_glb("wooden_ladder.glb")


# 24. Alchemy Table
def build_alchemy_table() -> None:
    clear_scene()
    mat_wood = make_material("Alchemy_Wood", (0.36, 0.24, 0.15), roughness=0.8)
    mat_brass = make_material("Alchemy_Brass", (0.80, 0.62, 0.26), roughness=0.35, metallic=0.82)
    mat_stone = make_material("Alchemy_Stone", (0.42, 0.42, 0.45), roughness=0.82)
    mat_em = make_material("Alchemy_PotionEmerald", (0.16, 0.86, 0.45), roughness=0.2, emission=(0.15, 0.9, 0.45), emission_strength=1.3)
    mat_co = make_material("Alchemy_PotionCobalt", (0.20, 0.52, 0.96), roughness=0.2, emission=(0.20, 0.55, 1.0), emission_strength=1.3)
    mat_ru = make_material("Alchemy_PotionRuby", (0.92, 0.22, 0.28), roughness=0.2, emission=(0.95, 0.20, 0.25), emission_strength=1.3)

    bm_w = bmesh.new()
    add_box(bm_w, (0.0, 0.0, 0.82), (1.80, 0.84, 0.09))
    add_box(bm_w, (0.0, 0.0, 0.28), (1.64, 0.72, 0.06))  # bottom shelf
    for lx in (-0.80, 0.80):
        for ly in (-0.34, 0.34):
            add_box(bm_w, (lx, ly, 0.41), (0.09, 0.09, 0.80))
    finalize_obj(bm_w, "Alchemy_Wood-col", mat_wood)

    bm_b = bmesh.new()
    add_cyl(bm_b, (-0.42, 0.08, 1.04), 0.18, 0.10, 0.34, segs=10)  # alembic body
    add_box(bm_b, (-0.20, 0.08, 1.24), (0.42, 0.05, 0.05), rot_y=-0.32)  # condenser pipe
    add_cyl(bm_b, (0.04, 0.08, 0.96), 0.09, 0.09, 0.16, segs=8)
    finalize_obj(bm_b, "Alchemy_Brass", mat_brass)

    bm_s = bmesh.new()
    add_cyl(bm_s, (0.56, -0.14, 0.94), 0.10, 0.14, 0.15, segs=8)  # stone mortar
    add_cyl(bm_s, (0.60, -0.14, 1.04), 0.03, 0.02, 0.18, segs=6, rot_y=0.45)  # pestle
    finalize_obj(bm_s, "Alchemy_Stone", mat_stone)

    bm_em, bm_co, bm_ru = bmesh.new(), bmesh.new(), bmesh.new()
    add_cyl(bm_em, (0.26, -0.06, 0.98), 0.08, 0.035, 0.24, segs=8)
    add_cyl(bm_em, (-0.54, 0.0, 0.44), 0.09, 0.04, 0.26, segs=8)
    add_cyl(bm_co, (0.42, 0.12, 1.00), 0.075, 0.03, 0.28, segs=8)
    add_cyl(bm_ru, (-0.68, -0.16, 0.97), 0.07, 0.035, 0.22, segs=8)
    add_cyl(bm_ru, (0.45, 0.0, 0.43), 0.08, 0.04, 0.24, segs=8)
    finalize_obj(bm_em, "Alchemy_PotionEmerald", mat_em)
    finalize_obj(bm_co, "Alchemy_PotionCobalt", mat_co)
    finalize_obj(bm_ru, "Alchemy_PotionRuby", mat_ru)
    export_glb("alchemy_table.glb")


# 25. Tavern Bar Clutter (stacked ale barrel rack, bottles, mugs, burlap sacks)
def build_tavern_bar_clutter() -> None:
    clear_scene()
    mat_wood = make_material("BarClutter_Wood", (0.38, 0.26, 0.16), roughness=0.8)
    mat_iron = make_material("BarClutter_Iron", (0.16, 0.17, 0.20), roughness=0.4, metallic=0.8)
    mat_brass = make_material("BarClutter_Brass", (0.80, 0.62, 0.26), roughness=0.35, metallic=0.82)
    mat_em = make_material("BarClutter_PotionEmerald", (0.18, 0.56, 0.28), roughness=0.25, emission=(0.12, 0.45, 0.20), emission_strength=0.45)
    mat_cer = make_material("BarClutter_Ceramic", (0.64, 0.38, 0.24), roughness=0.65)
    mat_parch = make_material("BarClutter_Parchment", (0.76, 0.68, 0.52), roughness=0.92)

    bm_w = bmesh.new()
    bm_i = bmesh.new()
    # Barrel cradle + 3 horizontal barrels
    add_box(bm_w, (-0.30, 0.0, 0.12), (1.35, 0.72, 0.22))
    for bx, bz in [(-0.62, 0.52), (0.04, 0.52), (-0.29, 1.04)]:
        add_cyl(bm_w, (bx, 0.0, bz), 0.28, 0.28, 0.74, segs=10, rot_x=1.57)
        for hy in (-0.26, 0.26):
            add_cyl(bm_i, (bx, hy, bz), 0.295, 0.295, 0.05, segs=10, rot_x=1.57)
    # Side crate
    add_box(bm_w, (0.68, 0.02, 0.28), (0.58, 0.56, 0.56))
    finalize_obj(bm_w, "BarClutter_Wood-col", mat_wood)
    finalize_obj(bm_i, "BarClutter_Iron", mat_iron)

    bm_b = bmesh.new()
    for bx, bz in [(-0.62, 0.52), (0.04, 0.52), (-0.29, 1.04)]:
        add_cyl(bm_b, (bx, -0.40, bz - 0.08), 0.03, 0.025, 0.10, segs=6, rot_x=1.57)  # brass tap
    add_cyl(bm_b, (0.58, -0.10, 0.63), 0.06, 0.055, 0.14, segs=8)  # tankard on crate
    finalize_obj(bm_b, "BarClutter_Brass", mat_brass)

    bm_em = bmesh.new()
    add_cyl(bm_em, (0.76, -0.10, 0.68), 0.055, 0.025, 0.24, segs=8)
    add_cyl(bm_em, (0.86, 0.06, 0.68), 0.05, 0.025, 0.22, segs=8)
    finalize_obj(bm_em, "BarClutter_PotionEmerald", mat_em)

    bm_c = bmesh.new()
    add_cyl(bm_c, (0.62, 0.14, 0.68), 0.09, 0.06, 0.22, segs=8)
    finalize_obj(bm_c, "BarClutter_Ceramic", mat_cer)

    bm_p = bmesh.new()
    add_cyl(bm_p, (-1.12, -0.10, 0.24), 0.24, 0.16, 0.48, segs=8)  # flour/grain sack
    add_cyl(bm_p, (-1.02, 0.18, 0.22), 0.22, 0.15, 0.44, segs=8)
    finalize_obj(bm_p, "BarClutter_Parchment", mat_parch)

    export_glb("tavern_bar_clutter.glb")


# 26. Blacksmith Weapon Display Stand (swords, spears, painted shields & helm)
def build_weapon_display_stand() -> None:
    clear_scene()
    mat_wood = make_material("DisplayStand_Wood", (0.36, 0.24, 0.15), roughness=0.8)
    mat_iron = make_material("DisplayStand_Iron", (0.18, 0.19, 0.22), roughness=0.4, metallic=0.82)
    mat_steel = make_material("DisplayStand_Steel", (0.68, 0.72, 0.78), roughness=0.28, metallic=0.88)
    mat_red = make_material("DisplayStand_BookRed", (0.58, 0.18, 0.18), roughness=0.72)
    mat_blue = make_material("DisplayStand_BookBlue", (0.18, 0.30, 0.50), roughness=0.72)
    mat_brass = make_material("DisplayStand_Brass", (0.80, 0.62, 0.26), roughness=0.35, metallic=0.82)

    bm_w = bmesh.new()
    add_box(bm_w, (0.0, 0.0, 0.08), (1.72, 0.54, 0.14))
    add_box(bm_w, (-0.78, 0.0, 0.96), (0.10, 0.28, 1.84))
    add_box(bm_w, (0.78, 0.0, 0.96), (0.10, 0.28, 1.84))
    add_box(bm_w, (0.0, 0.0, 0.96), (0.10, 0.24, 1.84))
    add_box(bm_w, (0.0, 0.0, 1.78), (1.76, 0.24, 0.12))
    add_box(bm_w, (0.0, 0.0, 1.15), (1.66, 0.16, 0.09))
    finalize_obj(bm_w, "DisplayStand_Wood-col", mat_wood)

    bm_st = bmesh.new()
    for sx in (-0.52, -0.26):
        add_box(bm_st, (sx, -0.06, 0.92), (0.07, 0.03, 1.38))  # broadsword blade
    for sx in (0.26, 0.52):
        add_box(bm_st, (sx, -0.06, 1.72), (0.08, 0.03, 0.32))  # spearhead
    finalize_obj(bm_st, "DisplayStand_Steel", mat_steel)

    bm_ir = bmesh.new()
    for sx in (0.26, 0.52):
        add_cyl(bm_ir, (sx, -0.06, 0.88), 0.025, 0.025, 1.48, segs=6)  # spear shaft
    add_box(bm_ir, (-0.52, -0.06, 1.48), (0.22, 0.05, 0.05))
    add_box(bm_ir, (-0.26, -0.06, 1.48), (0.22, 0.05, 0.05))
    finalize_obj(bm_ir, "DisplayStand_Iron", mat_iron)

    bm_r = bmesh.new()
    add_box(bm_r, (-0.42, -0.14, 0.72), (0.44, 0.05, 0.62))  # left heater shield
    finalize_obj(bm_r, "DisplayStand_BookRed", mat_red)

    bm_b = bmesh.new()
    add_box(bm_b, (0.42, -0.14, 0.72), (0.44, 0.05, 0.62))   # right heater shield
    finalize_obj(bm_b, "DisplayStand_BookBlue", mat_blue)

    bm_br = bmesh.new()
    add_cyl(bm_br, (0.0, 0.0, 2.02), 0.15, 0.11, 0.32, segs=8)   # crested helm
    add_box(bm_br, (0.0, 0.0, 2.20), (0.05, 0.24, 0.10))         # crest
    finalize_obj(bm_br, "DisplayStand_Brass", mat_brass)

    export_glb("weapon_display_stand.glb")


# 27. Blacksmith Quench Trough & Coal Bin
def build_quench_trough_coal() -> None:
    clear_scene()
    mat_wood = make_material("Quench_Wood", (0.36, 0.24, 0.15), roughness=0.8)
    mat_iron = make_material("Quench_Iron", (0.16, 0.17, 0.20), roughness=0.4, metallic=0.82)
    mat_water = make_material("Quench_WaterTrough", (0.16, 0.42, 0.58), roughness=0.08)
    mat_stone = make_material("Quench_Stone", (0.32, 0.31, 0.34), roughness=0.88)
    mat_coal = make_material("Quench_CoalEmber", (1.0, 0.38, 0.08), roughness=0.3, emission=(1.0, 0.36, 0.06), emission_strength=3.0)
    mat_steel = make_material("Quench_Steel", (0.68, 0.72, 0.78), roughness=0.3, metallic=0.88)

    bm_w = bmesh.new()
    add_box(bm_w, (-0.42, 0.0, 0.06), (1.06, 0.68, 0.10))
    for sy in (-0.30, 0.30):
        add_box(bm_w, (-0.42, sy, 0.36), (1.08, 0.08, 0.56))
    for sx in (-0.92, 0.08):
        add_box(bm_w, (sx, 0.0, 0.36), (0.08, 0.68, 0.56))
    finalize_obj(bm_w, "Quench_Wood-col", mat_wood)

    bm_i = bmesh.new()
    add_box(bm_i, (-0.42, 0.0, 0.16), (1.12, 0.72, 0.05))
    add_box(bm_i, (-0.42, 0.0, 0.54), (1.12, 0.72, 0.05))
    finalize_obj(bm_i, "Quench_Iron", mat_iron)

    bm_wt = bmesh.new()
    add_box(bm_wt, (-0.42, 0.0, 0.50), (0.92, 0.52, 0.05))
    finalize_obj(bm_wt, "Quench_WaterTrough", mat_water)

    bm_s = bmesh.new()
    add_box(bm_s, (0.62, 0.04, 0.24), (0.82, 0.68, 0.48))
    finalize_obj(bm_s, "Quench_Stone", mat_stone)

    bm_c = bmesh.new()
    add_box(bm_c, (0.62, 0.04, 0.52), (0.68, 0.54, 0.14))
    add_box(bm_c, (0.58, 0.02, 0.60), (0.42, 0.34, 0.10), rot_z=0.3)
    finalize_obj(bm_c, "Quench_CoalEmber", mat_coal)

    bm_st = bmesh.new()
    # Leaning blacksmith hammer & tongs
    add_box(bm_st, (0.14, -0.34, 0.40), (0.05, 0.04, 0.72), rot_x=0.18)
    add_box(bm_st, (0.14, -0.40, 0.72), (0.20, 0.09, 0.09), rot_x=0.18)
    add_box(bm_st, (0.28, -0.34, 0.38), (0.04, 0.03, 0.68), rot_x=0.20, rot_y=0.08)
    finalize_obj(bm_st, "Quench_Steel", mat_steel)

    export_glb("quench_trough_coal.glb")


# 28. Potted Fern (no -col so movement stays fluid)
def build_potted_fern() -> None:
    clear_scene()
    mat_cer = make_material("Pot_Ceramic", (0.64, 0.36, 0.24), roughness=0.62)
    mat_soil = make_material("Pot_Stone", (0.22, 0.18, 0.16), roughness=0.95)
    mat_fern = make_material("Fern_Leaves", (0.24, 0.50, 0.30), roughness=0.78)

    bm_c = bmesh.new()
    add_cyl(bm_c, (0.0, 0.0, 0.20), 0.18, 0.25, 0.40, segs=10)
    add_cyl(bm_c, (0.0, 0.0, 0.38), 0.27, 0.27, 0.06, segs=10)
    finalize_obj(bm_c, "Pot_Ceramic", mat_cer)

    bm_s = bmesh.new()
    add_cyl(bm_s, (0.0, 0.0, 0.37), 0.23, 0.23, 0.04, segs=10)
    finalize_obj(bm_s, "Pot_Stone", mat_soil)

    bm_f = bmesh.new()
    for i in range(6):
        ang = i * math.pi / 3.0
        add_foliage_card(bm_f, (0.0, 0.0, 0.64), 0.78, 0.56, rot_x=0.22, rot_y=0.0, rot_z=ang)
    finalize_obj(bm_f, "Fern_Leaves", mat_fern, tex_scale=1.0, preserve_uv=True)
    export_glb("potted_fern.glb")


# 29. Organic Rocky/Beam Theater Cutaway Overhang (diorama_overhang.glb — frames top corners without blocking chandelier)
def build_diorama_overhang() -> None:
    clear_scene()
    mat_over = make_material("DioramaFrame_Overhang", (0.08, 0.05, 0.06), roughness=0.95)
    bm = bmesh.new()
    import random
    rng = random.Random(707)
    for i in range(28):
        px = -6.2 + i * (12.4 / 27.0)
        # High slender arch across center (0.24m), deeper organic rocky framing at left & right corners (~1.15m)
        edge_t = max(0.0, (abs(px) - 2.6) / 3.6)
        corner_dip = (edge_t ** 1.4) * 0.95
        tooth = (0.16 if (i % 3 == 0) else 0.06) + rng.uniform(-0.04, 0.06)
        h = 0.22 + corner_dip + tooth
        w = 0.64 + rng.uniform(-0.05, 0.08)
        d = 0.72 + rng.uniform(-0.10, 0.18)
        py = rng.uniform(-0.12, 0.12)
        cz = 0.40 - h * 0.5
        add_box(bm, (px, py, cz), (w, d, h), rot_x=rng.uniform(-0.08, 0.08), rot_y=rng.uniform(-0.10, 0.10), rot_z=rng.uniform(-0.14, 0.14))
    # Top lintel beam sealing top edge cleanly
    add_box(bm, (0.0, 0.0, 0.56), (13.2, 1.2, 0.48))
    finalize_obj(bm, "DioramaFrame_Overhang", mat_over, tex_scale=0.45)
    export_glb("diorama_overhang.glb")


if __name__ == "__main__":
    build_treasure_chest()
    build_tavern_counter()
    build_table_chairs()
    build_inn_bed()
    build_fireplace()
    build_forge()
    build_anvil()
    build_weapon_rack()
    build_bookshelf()
    build_study_desk()
    build_carpet_rug()
    build_village_gate()
    build_stone_fountain()
    build_exit_doorway()
    build_wall_pillar()
    build_wall_shelf_bottles()
    build_wall_frames_board()
    build_wall_sconce()
    build_chandelier()
    build_book_stacks()
    build_scroll_basket()
    build_desk_clutter()
    build_wooden_ladder()
    build_alchemy_table()
    build_tavern_bar_clutter()
    build_weapon_display_stand()
    build_quench_trough_coal()
    build_potted_fern()
    build_diorama_overhang()
    print("[OK] All 29 interior & landmark GLB models generated cleanly.")
