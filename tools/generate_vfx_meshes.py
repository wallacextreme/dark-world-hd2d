"""Blender 5.3 Procedural 3D VFX Mesh Generator for Dark World HD-2D.

Exports 10 low-poly UV-mapped GLB meshes into res://assets/models/vfx/
with continuous 0..1 UVs tailored for erosion, swipe, shatter, and aura shaders.
"""

from __future__ import annotations

import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "models" / "vfx"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_default_vfx_mat(name: str = "VFXNeutralMat"):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.5
    return mat


def finalize_bmesh(bm: bmesh.types.BMesh, obj_name: str, mat) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(obj_name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(obj_name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def export_glb(filename: str) -> None:
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / filename),
        export_format="GLB",
        use_selection=False,
        export_apply=True,
    )


def add_uv_tube(
    bm: bmesh.types.BMesh,
    rings: list[tuple[float, float, float]],  # (z, radius, twist_rad)
    segs: int = 20,
    axis_y_forward: bool = False,
) -> None:
    """Builds an open tube with explicit continuous 0..1 UVs (no seam wrap artifact)."""
    uv_layer = bm.loops.layers.uv.verify()
    rows = len(rings)
    grid: list[list[bmesh.types.BMVert]] = []

    for r_idx, (d, rad, twist) in enumerate(rings):
        row_verts: list[bmesh.types.BMVert] = []
        for s in range(segs + 1):
            ang = (float(s) / float(segs)) * math.tau + twist
            ca = math.cos(ang) * rad
            sa = math.sin(ang) * rad
            if axis_y_forward:
                co = Vector((ca, d, sa))
            else:
                co = Vector((ca, sa, d))
            row_verts.append(bm.verts.new(co))
        grid.append(row_verts)

    for r in range(rows - 1):
        v0_t = float(r) / float(max(rows - 1, 1))
        v1_t = float(r + 1) / float(max(rows - 1, 1))
        for s in range(segs):
            u0 = float(s) / float(segs)
            u1 = float(s + 1) / float(segs)
            va = grid[r][s]
            vb = grid[r][s + 1]
            vc = grid[r + 1][s + 1]
            vd = grid[r + 1][s]
            face = bm.faces.new((va, vb, vc, vd))
            uvs = [(u0, v0_t), (u1, v0_t), (u1, v1_t), (u0, v1_t)]
            for loop, uv_coord in zip(face.loops, uvs):
                loop[uv_layer].uv = uv_coord


def build_energy_pillar() -> None:
    clear_scene()
    mat = make_default_vfx_mat("EnergyPillarMat")
    bm = bmesh.new()
    # Inner bright beam core
    add_uv_tube(bm, [(0.0, 0.36, 0.0), (1.2, 0.30, 0.4), (2.5, 0.24, 0.8), (3.6, 0.16, 1.2)], segs=18)
    # Outer twisted vortex sheath
    add_uv_tube(bm, [(0.0, 0.82, 0.0), (0.9, 0.68, 0.7), (2.2, 0.56, 1.5), (3.5, 0.64, 2.3)], segs=22)
    finalize_bmesh(bm, "VFXEnergyPillar", mat)
    export_glb("vfx_energy_pillar.glb")


def build_slash_arc() -> None:
    clear_scene()
    mat = make_default_vfx_mat("SlashArcMat")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()

    steps = 22
    arc_span = math.radians(155.0)
    start_ang = -arc_span * 0.5
    inner_top: list[bmesh.types.BMVert] = []
    outer_top: list[bmesh.types.BMVert] = []
    inner_bot: list[bmesh.types.BMVert] = []
    outer_bot: list[bmesh.types.BMVert] = []

    for i in range(steps + 1):
        t = float(i) / float(steps)
        ang = start_ang + t * arc_span
        taper = math.sin(t * math.pi)
        r_mid = 1.32
        half_w = 0.05 + 0.34 * taper
        half_h = 0.015 + 0.05 * taper
        cx = math.cos(ang)
        cy = math.sin(ang)
        inner_top.append(bm.verts.new((cx * (r_mid - half_w * 0.6), cy * (r_mid - half_w * 0.6), half_h)))
        outer_top.append(bm.verts.new((cx * (r_mid + half_w), cy * (r_mid + half_w), 0.0)))
        inner_bot.append(bm.verts.new((cx * (r_mid - half_w * 0.6), cy * (r_mid - half_w * 0.6), -half_h)))
        outer_bot.append(bm.verts.new((cx * (r_mid + half_w), cy * (r_mid + half_w), 0.0)))

    for i in range(steps):
        u0 = float(i) / float(steps)
        u1 = float(i + 1) / float(steps)
        # Top blade face
        f1 = bm.faces.new((inner_top[i], inner_top[i + 1], outer_top[i + 1], outer_top[i]))
        for lp, uv in zip(f1.loops, [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)]):
            lp[uv_layer].uv = uv
        # Bottom blade face
        f2 = bm.faces.new((inner_bot[i + 1], inner_bot[i], outer_bot[i], outer_bot[i + 1]))
        for lp, uv in zip(f2.loops, [(u1, 0.0), (u0, 0.0), (u0, 1.0), (u1, 1.0)]):
            lp[uv_layer].uv = uv
        # Spine thickness quad
        f3 = bm.faces.new((inner_bot[i], inner_bot[i + 1], inner_top[i + 1], inner_top[i]))
        for lp, uv in zip(f3.loops, [(u0, 0.1), (u1, 0.1), (u1, 0.25), (u0, 0.25)]):
            lp[uv_layer].uv = uv

    finalize_bmesh(bm, "VFXSlashArc", mat)
    export_glb("vfx_slash_arc.glb")


def build_shockwave_ring() -> None:
    clear_scene()
    mat = make_default_vfx_mat("ShockwaveRingMat")
    bm = bmesh.new()
    # Flat expanding ring on ground plane + raised inner crest
    add_uv_tube(
        bm,
        [(0.02, 0.45, 0.0), (0.14, 0.72, 0.2), (0.08, 1.02, 0.4), (0.02, 1.24, 0.6)],
        segs=28,
    )
    finalize_bmesh(bm, "VFXShockwaveRing", mat)
    export_glb("vfx_shockwave_ring.glb")


def build_nova_dome() -> None:
    clear_scene()
    mat = make_default_vfx_mat("NovaDomeMat")
    bm = bmesh.new()

    def build_hemi(radius: float, twist_scale: float) -> None:
        ring_defs: list[tuple[float, float, float]] = []
        lat_steps = 8
        for i in range(lat_steps + 1):
            phi = (float(i) / float(lat_steps)) * (math.pi * 0.48)
            z = math.sin(phi) * radius
            rad = max(0.06, math.cos(phi) * radius)
            ring_defs.append((z, rad, float(i) * twist_scale))
        add_uv_tube(bm, ring_defs, segs=24)

    build_hemi(0.76, 0.12)
    build_hemi(1.06, -0.18)
    finalize_bmesh(bm, "VFXNovaDome", mat)
    export_glb("vfx_nova_dome.glb")


def build_ice_cluster() -> None:
    clear_scene()
    mat = make_default_vfx_mat("IceClusterMat")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()

    spikes = [
        ((0.0, 0.0, 0.0), 0.28, 1.85, (0.06, -0.05, 0.1)),
        ((-0.44, 0.18, 0.0), 0.22, 1.38, (0.28, -0.20, 0.5)),
        ((0.46, -0.14, 0.0), 0.24, 1.48, (-0.22, 0.30, -0.4)),
        ((-0.18, -0.42, 0.0), 0.20, 1.15, (-0.34, -0.18, 1.1)),
        ((0.26, 0.42, 0.0), 0.21, 1.24, (0.30, 0.25, -0.9)),
    ]
    sides = 6
    for pos, rad, height, rot in spikes:
        rot_m = Euler(rot, "XYZ").to_matrix().to_4x4()
        base_v: list[bmesh.types.BMVert] = []
        mid_v: list[bmesh.types.BMVert] = []
        for s in range(sides):
            ang = (float(s) / float(sides)) * math.tau
            vb = rot_m @ Vector((math.cos(ang) * rad, math.sin(ang) * rad, 0.0)) + Vector(pos)
            vm = rot_m @ Vector((math.cos(ang) * rad * 0.62, math.sin(ang) * rad * 0.62, height * 0.65)) + Vector(pos)
            base_v.append(bm.verts.new(vb))
            mid_v.append(bm.verts.new(vm))
        tip = bm.verts.new(rot_m @ Vector((0.0, 0.0, height)) + Vector(pos))

        for s in range(sides):
            ns = (s + 1) % sides
            u0 = float(s) / float(sides)
            u1 = float(s + 1) / float(sides)
            f_shaft = bm.faces.new((base_v[s], base_v[ns], mid_v[ns], mid_v[s]))
            for lp, uv in zip(f_shaft.loops, [(u0, 0.0), (u1, 0.0), (u1, 0.65), (u0, 0.65)]):
                lp[uv_layer].uv = uv
            f_tip = bm.faces.new((mid_v[s], mid_v[ns], tip))
            for lp, uv in zip(f_tip.loops, [(u0, 0.65), (u1, 0.65), ((u0 + u1) * 0.5, 1.0)]):
                lp[uv_layer].uv = uv

    finalize_bmesh(bm, "VFXIceCluster", mat)
    export_glb("vfx_ice_cluster.glb")


def build_vortex_cone() -> None:
    clear_scene()
    mat = make_default_vfx_mat("VortexConeMat")
    bm = bmesh.new()
    rings = []
    for i in range(9):
        t = float(i) / 8.0
        z = 0.05 + t * 2.75
        rad = 0.25 + (t ** 1.15) * 1.12
        twist = t * math.pi * 1.45
        rings.append((z, rad, twist))
    add_uv_tube(bm, rings, segs=22)
    finalize_bmesh(bm, "VFXVortexCone", mat)
    export_glb("vfx_vortex_cone.glb")


def build_rune_disc() -> None:
    clear_scene()
    mat = make_default_vfx_mat("RuneDiscMat")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()

    segs = 32
    r_rings = [0.08, 0.42, 0.72, 1.0]
    ring_verts: list[list[bmesh.types.BMVert]] = []
    for rad in r_rings:
        row: list[bmesh.types.BMVert] = []
        for s in range(segs):
            ang = (float(s) / float(segs)) * math.tau
            row.append(bm.verts.new((math.cos(ang) * rad, math.sin(ang) * rad, 0.02)))
        ring_verts.append(row)

    for r_i in range(len(r_rings) - 1):
        for s in range(segs):
            ns = (s + 1) % segs
            va = ring_verts[r_i][s]
            vb = ring_verts[r_i + 1][s]
            vc = ring_verts[r_i + 1][ns]
            vd = ring_verts[r_i][ns]
            face = bm.faces.new((va, vb, vc, vd))
            for lp in face.loops:
                co = lp.vert.co
                lp[uv_layer].uv = (co.x * 0.5 + 0.5, co.y * 0.5 + 0.5)

    finalize_bmesh(bm, "VFXRuneDisc", mat)
    export_glb("vfx_rune_disc.glb")


def build_beam_cylinder() -> None:
    clear_scene()
    mat = make_default_vfx_mat("BeamCylinderMat")
    bm = bmesh.new()
    # Extends along +Y in Blender -> -Z forward in Godot (matches Node3D.look_at!)
    rings_inner = [(0.0, 0.16, 0.0), (0.33, 0.14, 0.4), (0.66, 0.14, 0.8), (1.0, 0.12, 1.2)]
    rings_outer = [(0.0, 0.34, 0.0), (0.33, 0.30, -0.5), (0.66, 0.28, -1.0), (1.0, 0.26, -1.5)]
    add_uv_tube(bm, rings_inner, segs=16, axis_y_forward=True)
    add_uv_tube(bm, rings_outer, segs=18, axis_y_forward=True)
    finalize_bmesh(bm, "VFXBeamCylinder", mat)
    export_glb("vfx_beam_cylinder.glb")


def build_break_shards() -> None:
    clear_scene()
    mat = make_default_vfx_mat("BreakShardsMat")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()

    count = 12
    for i in range(count):
        ang = (float(i) / float(count)) * math.tau
        elev = -0.35 + 0.70 * ((i % 3) / 2.0)
        dir_v = Vector((math.cos(ang), math.sin(ang), elev)).normalized()
        center = dir_v * (0.36 + 0.12 * (i % 2))
        rot_m = Matrix.Rotation(ang + (i * 0.4), 4, "Z") @ Matrix.Rotation(0.45 * ((i % 3) - 1), 4, "X")

        # Diamond crystal shard
        h = 0.26 + 0.08 * (i % 3)
        w = 0.10 + 0.03 * (i % 2)
        d = 0.06
        pts_local = [
            Vector((0.0, 0.0, h)),
            Vector((w, 0.0, 0.0)),
            Vector((0.0, d, 0.0)),
            Vector((-w, 0.0, 0.0)),
            Vector((0.0, -d, 0.0)),
            Vector((0.0, 0.0, -h * 0.7)),
        ]
        verts = [bm.verts.new(center + (rot_m @ p)) for p in pts_local]
        tris = [
            (verts[0], verts[1], verts[2]),
            (verts[0], verts[2], verts[3]),
            (verts[0], verts[3], verts[4]),
            (verts[0], verts[4], verts[1]),
            (verts[5], verts[2], verts[1]),
            (verts[5], verts[3], verts[2]),
            (verts[5], verts[4], verts[3]),
            (verts[5], verts[1], verts[4]),
        ]
        for va, vb, vc in tris:
            f = bm.faces.new((va, vb, vc))
            for lp, uv in zip(f.loops, [(0.5, 1.0), (0.0, 0.2), (1.0, 0.2)]):
                lp[uv_layer].uv = uv

    finalize_bmesh(bm, "VFXBreakShards", mat)
    export_glb("vfx_break_shards.glb")


def build_aura_shell() -> None:
    clear_scene()
    mat = make_default_vfx_mat("AuraShellMat")
    bm = bmesh.new()
    rings = [
        (0.02, 0.78, 0.0),
        (0.45, 0.62, 0.35),
        (1.05, 0.68, 0.75),
        (1.60, 0.88, 1.15),
        (1.95, 1.05, 1.50),
    ]
    add_uv_tube(bm, rings, segs=24)
    finalize_bmesh(bm, "VFXAuraShell", mat)
    export_glb("vfx_aura_shell.glb")


def main() -> None:
    build_energy_pillar()
    build_slash_arc()
    build_shockwave_ring()
    build_nova_dome()
    build_ice_cluster()
    build_vortex_cone()
    build_rune_disc()
    build_beam_cylinder()
    build_break_shards()
    build_aura_shell()
    print(f"[OK] Exported 10 VFX .glb meshes to {OUT_DIR}")


if __name__ == "__main__":
    main()
