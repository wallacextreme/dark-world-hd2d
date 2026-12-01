"""
Sprint 6 Etapa 6.2 — Blender 5.3 Golden Runic Save Crystal (.glb)
Exports res://assets/models/props/save_crystal.glb
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "models" / "props"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name: str, base_color: tuple, roughness: float = 0.5, metallic: float = 0.0, emission: tuple = None, emission_strength: float = 0.0):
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


def box_project_uvs(bm: bmesh.types.BMesh, tex_scale: float = 0.7) -> None:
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


def add_cyl(bm: bmesh.types.BMesh, center: tuple, r1: float, r2: float, depth: float, segs: int = 8) -> None:
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    cx, cy, cz = center
    for v in ret["verts"]:
        v.co.x += cx
        v.co.y += cy
        v.co.z += cz


def add_box(bm: bmesh.types.BMesh, center: tuple, size: tuple, rot_z: float = 0.0, rot_y: float = 0.0) -> None:
    ret = bmesh.ops.create_cube(bm, size=1.0)
    rot_m = Euler((0.0, rot_y, rot_z), "XYZ").to_matrix().to_4x4()
    cx, cy, cz = center
    sx, sy, sz = size
    for v in ret["verts"]:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
        v.co = rot_m @ v.co
        v.co.x += cx
        v.co.y += cy
        v.co.z += cz


def add_ring(bm: bmesh.types.BMesh, radius: float, thickness: float, segs: int = 16, tilt_x: float = 0.0, tilt_y: float = 0.0) -> None:
    rot_m = Euler((tilt_x, tilt_y, 0.0), "XYZ").to_matrix().to_4x4()
    for i in range(segs):
        a = (i / float(segs)) * math.tau
        na = ((i + 1) / float(segs)) * math.tau
        mx = math.cos((a + na) * 0.5) * radius
        my = math.sin((a + na) * 0.5) * radius
        seg_len = 2.0 * radius * math.sin(math.pi / float(segs)) * 1.08
        ret = bmesh.ops.create_cube(bm, size=1.0)
        local_rot = Euler((0.0, 0.0, (a + na) * 0.5 + math.pi * 0.5), "XYZ").to_matrix().to_4x4()
        for v in ret["verts"]:
            v.co.x *= seg_len
            v.co.y *= thickness
            v.co.z *= thickness * 1.3
            v.co = local_rot @ v.co
            v.co.x += mx
            v.co.y += my
            v.co = rot_m @ v.co


def build_save_crystal() -> None:
    clear_scene()
    mat_stone = make_material("SavePedestal_Stone", (0.26, 0.25, 0.30), roughness=0.82)
    mat_gold = make_material("SavePedestal_Gold", (0.85, 0.66, 0.24), roughness=0.28, metallic=0.85)
    mat_crystal = make_material("SaveCrystal_Amber", (1.0, 0.84, 0.34), roughness=0.12, metallic=0.10, emission=(1.0, 0.72, 0.22), emission_strength=3.4)

    # Tiered carved octagonal stone base (-col)
    bm_stone = bmesh.new()
    add_cyl(bm_stone, (0.0, 0.0, 0.12), 0.78, 0.70, 0.24, segs=8)
    add_cyl(bm_stone, (0.0, 0.0, 0.38), 0.52, 0.44, 0.32, segs=8)
    finalize_obj(bm_stone, "SavePedestal_Stone-col", mat_stone)

    # Golden ornamental rim + 4 floating claw prongs
    bm_gold = bmesh.new()
    add_cyl(bm_gold, (0.0, 0.0, 0.56), 0.48, 0.48, 0.07, segs=8)
    for i in range(4):
        a = i * math.pi * 0.5 + math.pi * 0.25
        add_box(bm_gold, (math.cos(a) * 0.38, math.sin(a) * 0.38, 0.82), (0.07, 0.07, 0.46), rot_z=a, rot_y=0.22)
    finalize_obj(bm_gold, "SavePedestal_BrassTrim", mat_gold)

    # Orbiting golden rings around floating crystal
    bm_r1 = bmesh.new()
    add_ring(bm_r1, 0.52, 0.04, segs=20, tilt_x=0.38, tilt_y=0.22)
    finalize_obj(bm_r1, "SaveRingOuter", mat_gold, origin=(0.0, 0.0, 1.42))

    bm_r2 = bmesh.new()
    add_ring(bm_r2, 0.38, 0.032, segs=18, tilt_x=-0.42, tilt_y=0.35)
    finalize_obj(bm_r2, "SaveRingInner", mat_gold, origin=(0.0, 0.0, 1.42))

    # Octagonal double-pyramid golden-amber crystal core
    bm_core = bmesh.new()
    add_cyl(bm_core, (0.0, 0.0, 0.28), 0.30, 0.02, 0.56, segs=8)
    add_cyl(bm_core, (0.0, 0.0, -0.28), 0.02, 0.30, 0.56, segs=8)
    finalize_obj(bm_core, "SaveCrystalCore", mat_crystal, origin=(0.0, 0.0, 1.42))

    out_path = OUT_DIR / "save_crystal.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format="GLB",
        use_selection=False,
        export_apply=True,
    )
    print(f"[OK] Exported {out_path}")


if __name__ == "__main__":
    build_save_crystal()
