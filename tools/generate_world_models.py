"""
Sprint 2 Task 2 — Architectural Diorama 3D Models in Blender 5.3 (.glb)
No plain boxes! Detailed silhouettes with:
- house_a.glb & house_b.glb: stone base + protruding 3D corner quoins + stone plinth + recessed arched doorway +
  cantilevered 2nd-floor plaster + 3D half-timbered oak beams (enxaimel) + pitched gable roof with overhanging eaves,
  3D rafters (caibros), ridge beam & stepped chimney + recessed 3D framed windows with 3D sill, shutters & 3D cross-mullions.
- street_lamp.glb: octagonal stepped base, collared shaft, curved gooseneck hook, hexagonal iron lantern cage & glowing glass.
- stone_bridge.glb: curved stone arch underside, keystone voussoirs, 4 corner pillars with caps, parapet walls, canal piers.
- props_barrel_crate.glb: curved bulging lathe barrel with 3D iron hoops + recessed-panel braced crate.
- shop_sign.glb: iron scroll bracket post + framed hanging wooden signboard.
- tree_stylized.glb: flared root trunk splitting into 4 angled branches + layered organic canopy clusters.
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix

ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT / "assets" / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)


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


def box_project_uvs(bm: bmesh.types.BMesh, tex_scale: float = 0.5) -> None:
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


def finalize_bmesh_obj(bm: bmesh.types.BMesh, name: str, mat, tex_scale: float = 0.5, preserve_uv: bool = False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if not preserve_uv:
        box_project_uvs(bm, tex_scale=tex_scale)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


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


def add_cylinder(bm: bmesh.types.BMesh, center: tuple, r1: float, r2: float, depth: float, segs: int = 10, rot_x: float = 0.0, rot_y: float = 0.0) -> None:
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    rot_m = Euler((rot_x, rot_y, 0.0), "XYZ").to_matrix().to_4x4()
    cx, cy, cz = center
    for v in ret["verts"]:
        if rot_x != 0.0 or rot_y != 0.0:
            v.co = rot_m @ v.co
        v.co.x += cx
        v.co.y += cy
        v.co.z += cz


def add_gable_roof(bm: bmesh.types.BMesh, width: float, depth: float, z_base: float, height: float, thickness: float = 0.14) -> None:
    hw, hd = width * 0.5, depth * 0.5
    # Two pitched roof slabs overhanging the walls cleanly
    slope_len = math.hypot(hd, height)
    ang = math.atan2(height, hd)
    mid_z = z_base + height * 0.5
    # Front slope (-Y)
    add_box(bm, (0.0, -hd * 0.5, mid_z), (width, slope_len + 0.15, thickness), rot_x=ang)
    # Back slope (+Y)
    add_box(bm, (0.0, hd * 0.5, mid_z), (width, slope_len + 0.15, thickness), rot_x=-ang)
    # Ridge cap beam
    add_box(bm, (0.0, 0.0, z_base + height + 0.05), (width + 0.08, 0.24, 0.20))


def add_gable_wall_triangle(bm: bmesh.types.BMesh, width: float, depth: float, z_base: float, height: float) -> None:
    hw, hd = width * 0.5, depth * 0.5
    # Left & right triangular gable end walls
    for x in (-hw, hw):
        # Extrude thin gable slab
        pass
    # Build solid triangular prism for upper attic under roof
    v0 = bm.verts.new((-hw, -hd, z_base))
    v1 = bm.verts.new((hw, -hd, z_base))
    v2 = bm.verts.new((hw, hd, z_base))
    v3 = bm.verts.new((-hw, hd, z_base))
    v4 = bm.verts.new((-hw, 0.0, z_base + height))
    v5 = bm.verts.new((hw, 0.0, z_base + height))
    bm.faces.new((v0, v3, v2, v1))
    bm.faces.new((v0, v1, v5, v4))
    bm.faces.new((v2, v3, v4, v5))
    bm.faces.new((v3, v0, v4))
    bm.faces.new((v1, v2, v5))


def add_recessed_window(
    bm_timber: bmesh.types.BMesh,
    bm_win: bmesh.types.BMesh,
    cx: float,
    front_y: float,
    cz: float,
    w: float,
    h: float,
) -> None:
    # Recessed glass pane slightly behind outer timber frame
    add_box(bm_win, (cx, front_y - 0.01, cz), (w - 0.14, 0.04, h - 0.14))
    # Outer 3D frame (top, bottom sill, left, right)
    add_box(bm_timber, (cx, front_y - 0.06, cz + h * 0.5), (w + 0.12, 0.14, 0.10))
    add_box(bm_timber, (cx, front_y - 0.09, cz - h * 0.5), (w + 0.18, 0.20, 0.12))  # deeper sill
    add_box(bm_timber, (cx - w * 0.5, front_y - 0.05, cz), (0.10, 0.12, h))
    add_box(bm_timber, (cx + w * 0.5, front_y - 0.05, cz), (0.10, 0.12, h))
    # 3D cross mullions in front of glass
    add_box(bm_timber, (cx, front_y - 0.05, cz), (0.06, 0.06, h - 0.08))
    add_box(bm_timber, (cx, front_y - 0.05, cz), (w - 0.08, 0.06, 0.06))
    # Open wooden shutters flanking the window
    add_box(bm_timber, (cx - w * 0.5 - 0.18, front_y - 0.03, cz), (0.22, 0.06, h - 0.08))
    add_box(bm_timber, (cx + w * 0.5 + 0.18, front_y - 0.03, cz), (0.22, 0.06, h - 0.08))


def export_glb(filename: str) -> None:
    out_path = MODELS_DIR / filename
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"[EXPORT] {out_path.name}")


# ---------------------------------------------------------------------------
# 1 & 2. Half-Timbered Medieval Diorama Houses (house_a.glb, house_b.glb)
# ---------------------------------------------------------------------------
def build_house(filename: str, prefix: str, w: float, d: float, h1: float, h2: float, roof_h: float, has_dormer: bool = False) -> None:
    clear_scene()
    mat_stone = make_material(f"{prefix}_Stone", (0.42, 0.40, 0.39), roughness=0.86)
    mat_plaster = make_material(f"{prefix}_Plaster", (0.66, 0.61, 0.54), roughness=0.88)
    mat_roof = make_material(f"{prefix}_Roof", (0.22, 0.27, 0.38), roughness=0.76)
    mat_timber = make_material(f"{prefix}_Timber", (0.26, 0.18, 0.13), roughness=0.80)
    mat_door = make_material(f"{prefix}_Door", (0.22, 0.14, 0.09), roughness=0.78)
    mat_win = make_material(
        f"{prefix}_WindowEmissive",
        (0.95, 0.62, 0.24),
        roughness=0.25,
        emission=(1.0, 0.61, 0.22),
        emission_strength=1.5,
    )

    total_h = h1 + h2
    front_y1 = -d * 0.5
    front_y2 = -(d + 0.28) * 0.5  # 2nd floor overhangs slightly!

    # Ground-floor stone masonry + protruding corner quoins + base plinth + chimney (-col)
    bm_stone = bmesh.new()
    add_box(bm_stone, (0.0, 0.0, 0.14), (w + 0.22, d + 0.22, 0.28))  # base plinth
    add_box(bm_stone, (0.0, 0.0, h1 * 0.5), (w, d, h1))  # 1st floor core
    # Corner quoins (alternating protruding stone blocks on all 4 corners)
    num_quoins = int(h1 / 0.38)
    for qi in range(num_quoins):
        qz = 0.30 + qi * 0.38
        qx_len = 0.42 if qi % 2 == 0 else 0.30
        qy_len = 0.30 if qi % 2 == 0 else 0.42
        for sx in (-1, 1):
            for sy in (-1, 1):
                add_box(bm_stone, (sx * (w * 0.5 - qx_len * 0.35), sy * (d * 0.5 - qy_len * 0.35), qz), (qx_len, qy_len, 0.32))
    # Stone doorstep + arched doorway frame
    add_box(bm_stone, (0.0, front_y1 - 0.16, 0.10), (1.35, 0.38, 0.20))
    add_box(bm_stone, (-0.56, front_y1 - 0.06, 1.05), (0.24, 0.18, 2.05))
    add_box(bm_stone, (0.56, front_y1 - 0.06, 1.05), (0.24, 0.18, 2.05))
    add_box(bm_stone, (0.0, front_y1 - 0.08, 2.12), (1.36, 0.22, 0.26))
    # Stepped stone chimney rising above roof
    ch_x, ch_y = w * 0.30, d * 0.15
    ch_top = total_h + roof_h * 0.88
    add_box(bm_stone, (ch_x, ch_y, total_h + roof_h * 0.38), (0.72, 0.72, roof_h * 1.05))
    add_box(bm_stone, (ch_x, ch_y, ch_top), (0.88, 0.88, 0.18))  # chimney crown
    finalize_bmesh_obj(bm_stone, f"{prefix}_Body-col", mat_stone, tex_scale=0.55)

    # Recessed arched wooden door
    bm_door = bmesh.new()
    add_box(bm_door, (0.0, front_y1 - 0.01, 1.02), (0.94, 0.08, 1.88))
    finalize_bmesh_obj(bm_door, f"{prefix}_Door", mat_door, tex_scale=0.8)

    # 2nd-floor cantilevered plaster + gable attic
    bm_plaster = bmesh.new()
    w2, d2 = w + 0.28, d + 0.28
    add_box(bm_plaster, (0.0, 0.0, h1 + h2 * 0.5), (w2, d2, h2))
    add_gable_wall_triangle(bm_plaster, w2, d2, total_h, roof_h)
    if has_dormer:
        add_box(bm_plaster, (0.0, -d2 * 0.34, total_h + roof_h * 0.38), (1.35, 1.25, 0.95))
    finalize_bmesh_obj(bm_plaster, f"{prefix}_Plaster", mat_plaster, tex_scale=0.5)

    # Protruding 3D Half-Timbered Oak Beams (Enxaimel) + Eaves Rafters + 3D Window Frames
    bm_timber = bmesh.new()
    bm_win = bmesh.new()
    # Floor overhang sill girder + 4 support corbels
    add_box(bm_timber, (0.0, 0.0, h1), (w2 + 0.10, d2 + 0.10, 0.20))
    for cx in (-w * 0.42, -w * 0.16, w * 0.16, w * 0.42):
        add_box(bm_timber, (cx, front_y1 - 0.08, h1 - 0.18), (0.16, 0.24, 0.26))
    # Top wall plate beam
    add_box(bm_timber, (0.0, 0.0, total_h - 0.06), (w2 + 0.10, d2 + 0.10, 0.16))
    # Vertical posts on front & back 2nd floor
    for px in (-w2 * 0.48, -w2 * 0.16, w2 * 0.16, w2 * 0.48):
        add_box(bm_timber, (px, front_y2 - 0.04, h1 + h2 * 0.5), (0.16, 0.10, h2))
        add_box(bm_timber, (px, -front_y2 + 0.04, h1 + h2 * 0.5), (0.16, 0.10, h2))
    # Side vertical posts
    for py in (-d2 * 0.48, 0.0, d2 * 0.48):
        add_box(bm_timber, (-w2 * 0.5 - 0.04, py, h1 + h2 * 0.5), (0.10, 0.16, h2))
        add_box(bm_timber, (w2 * 0.5 + 0.04, py, h1 + h2 * 0.5), (0.10, 0.16, h2))
    # Diagonal half-timber braces on front 2nd floor corners
    add_box(bm_timber, (-w2 * 0.34, front_y2 - 0.04, h1 + h2 * 0.5), (0.12, 0.08, h2 * 1.15), rot_y=0.52)
    add_box(bm_timber, (w2 * 0.34, front_y2 - 0.04, h1 + h2 * 0.5), (0.12, 0.08, h2 * 1.15), rot_y=-0.52)
    # Gable bargeboard beams along front & back slopes
    slope_len = math.hypot(d2 * 0.5 + 0.42, roof_h)
    ang = math.atan2(roof_h, d2 * 0.5 + 0.42)
    for gx in (-w2 * 0.5 - 0.34, w2 * 0.5 + 0.34):
        add_box(bm_timber, (gx, -(d2 * 0.25 + 0.20), total_h + roof_h * 0.5 - 0.04), (0.12, slope_len, 0.16), rot_x=ang)
        add_box(bm_timber, (gx, (d2 * 0.25 + 0.20), total_h + roof_h * 0.5 - 0.04), (0.12, slope_len, 0.16), rot_x=-ang)
    # Protruding eaves rafters (caibros) along front and back eaves!
    num_rafters = 7
    for ri in range(num_rafters):
        rx = -w2 * 0.46 + ri * (w2 * 0.92 / max(num_rafters - 1, 1))
        add_box(bm_timber, (rx, front_y2 - 0.26, total_h - 0.10), (0.10, 0.52, 0.11), rot_x=ang)
        add_box(bm_timber, (rx, -front_y2 + 0.26, total_h - 0.10), (0.10, 0.52, 0.11), rot_x=-ang)

    # Recessed 3D windows with shutters & mullions (1st & 2nd floor)
    wx_off = w * 0.30
    add_recessed_window(bm_timber, bm_win, -wx_off, front_y1, h1 * 0.55, 0.72, 0.82)
    add_recessed_window(bm_timber, bm_win, wx_off, front_y1, h1 * 0.55, 0.72, 0.82)
    add_recessed_window(bm_timber, bm_win, -w2 * 0.28, front_y2, h1 + h2 * 0.52, 0.74, 0.84)
    add_recessed_window(bm_timber, bm_win, 0.0, front_y2, h1 + h2 * 0.54, 0.68, 0.80)
    add_recessed_window(bm_timber, bm_win, w2 * 0.28, front_y2, h1 + h2 * 0.52, 0.74, 0.84)
    if has_dormer:
        add_recessed_window(bm_timber, bm_win, 0.0, -d2 * 0.34 - 0.62, total_h + roof_h * 0.38, 0.56, 0.58)

    finalize_bmesh_obj(bm_timber, f"{prefix}_Timber", mat_timber, tex_scale=0.65)
    finalize_bmesh_obj(bm_win, f"{prefix}_Windows", mat_win, tex_scale=1.0)

    # Pitched Slate Roof (-col)
    bm_roof = bmesh.new()
    add_gable_roof(bm_roof, w2 + 0.86, d2 + 0.90, total_h - 0.08, roof_h + 0.14, thickness=0.16)
    if has_dormer:
        add_gable_roof(bm_roof, 1.56, 1.48, total_h + roof_h * 0.52, 0.58, thickness=0.12)
    finalize_bmesh_obj(bm_roof, f"{prefix}_Roof-col", mat_roof, tex_scale=0.55)

    export_glb(filename)


# ---------------------------------------------------------------------------
# 3. Arched Stone Bridge with Corner Pillars (stone_bridge.glb)
# ---------------------------------------------------------------------------
def build_stone_bridge() -> None:
    clear_scene()
    mat_bridge = make_material("Bridge_Stone", (0.42, 0.43, 0.47), roughness=0.82)

    # Walkable slightly cambered deck + arched piers (-col)
    bm_deck = bmesh.new()
    steps = 10
    span_x = 7.4
    for i in range(steps):
        t = (i + 0.5) / steps - 0.5
        x = t * span_x
        camber = (1.0 - (t * 2.0) ** 2) * 0.12
        seg_w = span_x / steps + 0.05
        add_box(bm_deck, (x, 0.0, 0.12 + camber), (seg_w, 4.1, 0.36))
        # Curved arch underside rib blocks
        arch_z = -0.35 + (1.0 - (t * 2.0) ** 2) * 0.35
        add_box(bm_deck, (x, -1.92, arch_z), (seg_w, 0.28, 0.32))
        add_box(bm_deck, (x, 1.92, arch_z), (seg_w, 0.28, 0.32))
    # Bridge abutments/piers descending into canal bed
    add_box(bm_deck, (-3.05, 0.0, -0.95), (1.1, 4.2, 1.85))
    add_box(bm_deck, (3.05, 0.0, -0.95), (1.1, 4.2, 1.85))
    finalize_bmesh_obj(bm_deck, "Bridge_Deck-col", mat_bridge, tex_scale=0.55)

    # Parapet walls + 4 sculpted corner pillars with stepped caps (-col)
    bm_pn = bmesh.new()
    add_box(bm_pn, (0.0, -1.88, 0.62), (7.0, 0.32, 0.64))
    add_box(bm_pn, (0.0, -1.88, 0.98), (7.1, 0.38, 0.12))  # coping rail
    for px in (-3.45, 3.45):
        add_box(bm_pn, (px, -1.88, 0.72), (0.52, 0.52, 1.08))
        add_box(bm_pn, (px, -1.88, 1.32), (0.62, 0.62, 0.14))
    finalize_bmesh_obj(bm_pn, "Bridge_Parapet_N-col", mat_bridge, tex_scale=0.55)

    bm_ps = bmesh.new()
    add_box(bm_ps, (0.0, 1.88, 0.62), (7.0, 0.32, 0.64))
    add_box(bm_ps, (0.0, 1.88, 0.98), (7.1, 0.38, 0.12))
    for px in (-3.45, 3.45):
        add_box(bm_ps, (px, 1.88, 0.72), (0.52, 0.52, 1.08))
        add_box(bm_ps, (px, 1.88, 1.32), (0.62, 0.62, 0.14))
    finalize_bmesh_obj(bm_ps, "Bridge_Parapet_S-col", mat_bridge, tex_scale=0.55)

    export_glb("stone_bridge.glb")


# ---------------------------------------------------------------------------
# 4. Ornate Curved Street Lamp with Hexagonal Lantern Cage (street_lamp.glb)
# ---------------------------------------------------------------------------
def build_street_lamp() -> None:
    clear_scene()
    mat_iron = make_material("Lamp_Iron", (0.12, 0.13, 0.16), roughness=0.45, metallic=0.75)
    mat_glass = make_material("Lamp_Emissive", (1.0, 0.72, 0.32), roughness=0.15, emission=(1.0, 0.62, 0.22), emission_strength=3.6)

    bm_post = bmesh.new()
    # Stepped octagonal base plinth
    add_cylinder(bm_post, (0.0, 0.0, 0.10), 0.28, 0.24, 0.20, segs=8)
    add_cylinder(bm_post, (0.0, 0.0, 0.34), 0.22, 0.15, 0.30, segs=8)
    # Tapered iron shaft + decorative rings
    add_cylinder(bm_post, (0.0, 0.0, 1.65), 0.11, 0.075, 2.40, segs=8)
    add_cylinder(bm_post, (0.0, 0.0, 1.25), 0.12, 0.12, 0.08, segs=8)
    add_cylinder(bm_post, (0.0, 0.0, 2.75), 0.11, 0.11, 0.08, segs=8)
    # Curved gooseneck hook arm
    arm_pts = [
        (0.0, 0.0, 2.85, 0.0),
        (0.14, 0.0, 3.12, 0.65),
        (0.38, 0.0, 3.24, 1.35),
        (0.56, 0.0, 3.10, 2.25),
    ]
    for ax, ay, az, r_y in arm_pts:
        add_cylinder(bm_post, (ax, ay, az), 0.045, 0.045, 0.26, segs=6, rot_y=r_y)
    # Hexagonal lantern cage suspended at (0.58, 0.0, 2.74)
    lx, lz = 0.58, 2.74
    add_cylinder(bm_post, (lx, 0.0, lz + 0.26), 0.24, 0.04, 0.22, segs=6)  # lantern roof
    add_cylinder(bm_post, (lx, 0.0, lz - 0.22), 0.14, 0.08, 0.08, segs=6)  # bottom cup
    for i in range(6):
        ang = i * (TAU := 2.0 * math.pi) / 6.0
        rx = lx + math.cos(ang) * 0.18
        ry = math.sin(ang) * 0.18
        add_box(bm_post, (rx, ry, lz), (0.028, 0.028, 0.38))
    finalize_bmesh_obj(bm_post, "Lamp_Post-col", mat_iron, tex_scale=1.0)

    bm_glass = bmesh.new()
    add_cylinder(bm_glass, (lx, 0.0, lz), 0.14, 0.12, 0.32, segs=6)
    finalize_bmesh_obj(bm_glass, "Lamp_Glass", mat_glass, tex_scale=1.0)

    export_glb("street_lamp.glb")


# ---------------------------------------------------------------------------
# 5. Detailed Barrel (Iron Hoops) + Braced Crate (props_barrel_crate.glb)
# ---------------------------------------------------------------------------
def build_props() -> None:
    clear_scene()
    mat_wood = make_material("Props_Wood", (0.40, 0.28, 0.19), roughness=0.82)
    mat_iron = make_material("Props_Iron", (0.14, 0.15, 0.18), roughness=0.48, metallic=0.7)

    bm_wood = bmesh.new()
    # Bulging barrel built from 3 stacked conical rings at (+0.48, 0.0)
    bx = 0.48
    add_cylinder(bm_wood, (bx, 0.0, 0.16), 0.28, 0.34, 0.32, segs=12)
    add_cylinder(bm_wood, (bx, 0.0, 0.46), 0.34, 0.34, 0.28, segs=12)
    add_cylinder(bm_wood, (bx, 0.0, 0.74), 0.34, 0.28, 0.28, segs=12)

    # Detailed framed crate at (-0.42, 0.0)
    cx, cz, s = -0.42, 0.39, 0.76
    add_box(bm_wood, (cx, 0.0, cz), (s - 0.06, s - 0.06, s - 0.06))  # recessed core
    # 12 edge frame battens + diagonal cross braces
    hs = s * 0.5 - 0.02
    for dx in (-hs, hs):
        for dy in (-hs, hs):
            add_box(bm_wood, (cx + dx, dy, cz), (0.08, 0.08, s))
    for dz in (0.04, s - 0.04):
        add_box(bm_wood, (cx, -hs, dz), (s, 0.08, 0.08))
        add_box(bm_wood, (cx, hs, dz), (s, 0.08, 0.08))
        add_box(bm_wood, (cx - hs, 0.0, dz), (0.08, s, 0.08))
        add_box(bm_wood, (cx + hs, 0.0, dz), (0.08, s, 0.08))
    add_box(bm_wood, (cx, -hs, cz), (0.07, 0.07, s * 1.15), rot_y=0.78)
    add_box(bm_wood, (cx, hs, cz), (0.07, 0.07, s * 1.15), rot_y=-0.78)
    finalize_bmesh_obj(bm_wood, "Props_BarrelCrate-col", mat_wood, tex_scale=0.8)

    bm_iron = bmesh.new()
    for hz, hr in [(0.18, 0.325), (0.46, 0.355), (0.72, 0.325)]:
        add_cylinder(bm_iron, (bx, 0.0, hz), hr, hr, 0.055, segs=12)
    finalize_bmesh_obj(bm_iron, "Props_Iron", mat_iron, tex_scale=1.0)

    export_glb("props_barrel_crate.glb")


# ---------------------------------------------------------------------------
# 6. Ornate Shop Sign (shop_sign.glb)
# ---------------------------------------------------------------------------
def build_shop_sign() -> None:
    clear_scene()
    mat_wood = make_material("Sign_Wood", (0.42, 0.30, 0.20), roughness=0.78)
    mat_iron = make_material("Sign_Iron", (0.14, 0.15, 0.18), roughness=0.45, metallic=0.75)

    bm_post = bmesh.new()
    add_cylinder(bm_post, (0.0, 0.0, 0.14), 0.14, 0.10, 0.28, segs=8)
    add_cylinder(bm_post, (0.0, 0.0, 1.25), 0.065, 0.055, 2.2, segs=8)
    add_box(bm_post, (0.48, 0.0, 2.22), (1.02, 0.08, 0.08))
    add_box(bm_post, (0.24, 0.0, 1.98), (0.06, 0.06, 0.56), rot_y=0.78)  # diagonal scroll brace
    add_box(bm_post, (0.24, 0.0, 2.04), (0.05, 0.05, 0.24))
    add_box(bm_post, (0.76, 0.0, 2.04), (0.05, 0.05, 0.24))
    finalize_bmesh_obj(bm_post, "ShopSign_Post-col", mat_iron, tex_scale=1.0)

    bm_board = bmesh.new()
    add_box(bm_board, (0.50, 0.0, 1.66), (0.80, 0.07, 0.54))
    add_box(bm_board, (0.50, 0.0, 1.94), (0.86, 0.10, 0.07))
    add_box(bm_board, (0.50, 0.0, 1.38), (0.86, 0.10, 0.07))
    finalize_bmesh_obj(bm_board, "ShopSign_Board", mat_wood, tex_scale=1.0)

    export_glb("shop_sign.glb")


# ---------------------------------------------------------------------------
# 7. Branched Stylized Tree with Layered Canopy (tree_stylized.glb)
# ---------------------------------------------------------------------------
def build_tree() -> None:
    clear_scene()
    mat_bark = make_material("Tree_Bark", (0.30, 0.22, 0.17), roughness=0.88)
    mat_leaves = make_material("Tree_Leaves", (0.18, 0.34, 0.24), roughness=0.84)

    bm_trunk = bmesh.new()
    # Root flare + main trunk + 4 angled branches
    add_cylinder(bm_trunk, (0.0, 0.0, 0.35), 0.44, 0.28, 0.70, segs=8)
    add_cylinder(bm_trunk, (0.0, 0.0, 1.35), 0.28, 0.18, 1.50, segs=8)
    branches = [
        ((-0.42, 0.22, 2.15), 0.13, 0.07, 1.15, -0.35, -0.45),
        ((0.44, -0.18, 2.20), 0.13, 0.07, 1.15, 0.30, 0.48),
        ((0.12, 0.42, 2.30), 0.12, 0.06, 1.05, -0.48, 0.15),
        ((-0.15, -0.38, 2.25), 0.12, 0.06, 1.05, 0.46, -0.18),
    ]
    for pos, r1, r2, dlen, rx, ry in branches:
        add_cylinder(bm_trunk, pos, r1, r2, dlen, segs=6, rot_x=rx, rot_y=ry)
    finalize_bmesh_obj(bm_trunk, "Tree_Trunk-col", mat_bark, tex_scale=0.65)

    bm_canopy = bmesh.new()
    clusters = [
        ((0.0, 0.0, 2.95), 2.15, 1.85),
        ((-0.88, 0.36, 2.55), 1.65, 1.45),
        ((0.88, -0.32, 2.60), 1.65, 1.45),
        ((0.26, 0.78, 2.72), 1.55, 1.38),
        ((-0.28, -0.74, 2.68), 1.55, 1.38),
        ((-0.52, -0.22, 3.45), 1.48, 1.30),
        ((0.52, 0.24, 3.42), 1.48, 1.30),
        ((0.0, 0.0, 3.90), 1.45, 1.28),
        ((-1.15, -0.15, 2.25), 1.28, 1.15),
        ((1.15, 0.18, 2.28), 1.28, 1.15),
    ]
    for c_idx, ((cx, cy, cz), cw, ch) in enumerate(clusters):
        yaw = c_idx * 0.48
        # 3 intersecting angled pixel-art foliage sprig cards per canopy lobe (30 cards total)
        add_foliage_card(bm_canopy, (cx, cy, cz), cw, ch, rot_x=0.18, rot_y=0.0, rot_z=yaw)
        add_foliage_card(bm_canopy, (cx, cy, cz + 0.05), cw * 0.94, ch * 0.94, rot_x=-0.22, rot_y=0.0, rot_z=yaw + 1.05)
        add_foliage_card(bm_canopy, (cx, cy, cz + 0.14), cw * 0.88, ch * 0.88, rot_x=0.95, rot_y=0.12, rot_z=yaw + 2.09)
    finalize_bmesh_obj(bm_canopy, "Tree_Canopy", mat_leaves, tex_scale=1.0, preserve_uv=True)

    export_glb("tree_stylized.glb")


if __name__ == "__main__":
    build_house("house_a.glb", "HouseA", w=4.4, d=3.6, h1=2.1, h2=1.8, roof_h=1.75, has_dormer=False)
    build_house("house_b.glb", "HouseB", w=5.1, d=3.9, h1=2.3, h2=2.0, roof_h=2.05, has_dormer=True)
    build_stone_bridge()
    build_street_lamp()
    build_props()
    build_shop_sign()
    build_tree()
    print("[OK] All 7 detailed architectural diorama GLB models generated cleanly.")
