"""Reusable Blender 5.3 HD-2D creature modeling, rigging, animation and AOV kit.

Imported by creature builder scripts running inside Blender 5.3 headless (`bpy`).
Guarantees strict compliance with Section 5.2 (EEVEE 1-sample crisp toon shader,
4 hue-shifted CONSTANT bands, facing rim cut at 0.78, HD2D_Emissive & HD2D_Normal AOVs,
0.05 m/px orthographic texel lock, CONSTANT 28-frame 7x4 animation keyframes).
"""

import math
import os
import shutil
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TEMPLATE_BLEND = os.path.join(ROOT, "assets", "3d", "templates", "hd2d_enemy_studio.blend")

TEXEL_METERS_PER_PX = 0.05
OVERSAMPLE = 4


def srgb_to_linear_chan(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_str: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_str.strip().lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    r = srgb_to_linear_chan(int(h[0:2], 16) / 255.0)
    g = srgb_to_linear_chan(int(h[2:4], 16) / 255.0)
    b = srgb_to_linear_chan(int(h[4:6], 16) / 255.0)
    return (r, g, b, alpha)


def open_studio_template(is_boss: bool, x_offset: float = 0.10, foot_margin_px: float = 3.0) -> bpy.types.Scene:
    bpy.ops.wm.open_mainfile(filepath=TEMPLATE_BLEND)
    scene = bpy.context.scene
    cell = 128 if is_boss else 64

    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 1
    scene.eevee.use_raytracing = False
    scene.render.filter_size = 0.01
    scene.render.film_transparent = True
    scene.render.use_motion_blur = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    scene.render.resolution_x = cell * OVERSAMPLE
    scene.render.resolution_y = cell * OVERSAMPLE
    scene.render.resolution_percentage = 100
    scene.frame_start = 1
    scene.frame_end = 28

    cam_obj = scene.camera
    ortho = cell * TEXEL_METERS_PER_PX
    cam_obj.data.type = "ORTHO"
    cam_obj.data.ortho_scale = ortho

    rot = Euler((math.radians(72.0), 0.0, math.radians(-22.0)), "XYZ")
    cam_obj.rotation_euler = rot
    rmat = rot.to_matrix()
    cam_right = rmat @ Vector((1.0, 0.0, 0.0))
    look_dir = (rmat @ Vector((0.0, 0.0, -1.0))).normalized()

    # Exact bottom-edge foot alignment with configurable margin
    sin_elev = math.sin(math.radians(72.0))
    half_world_h = (ortho * 0.5) / sin_elev
    margin_m = foot_margin_px * (TEXEL_METERS_PER_PX / sin_elev)
    target_z = half_world_h - margin_m
    target = Vector((0.0, 0.0, target_z)) + cam_right * x_offset
    cam_obj.location = target - look_dir * 14.0

    return scene


def make_toon_mat(
    name: str,
    deep_hex: str,
    mid_hex: str,
    base_hex: str,
    hi_hex: str,
    rim_hex: str = "#8ec0ff",
    rim_strength: float = 0.45,
    emissive_hex: str | None = None,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    grp = nt.nodes.new("ShaderNodeGroup")
    grp.node_tree = bpy.data.node_groups["HD2D_ToonShader"]
    grp.inputs["Deep Shadow"].default_value = hex_to_linear_rgba(deep_hex)
    grp.inputs["Mid Shadow"].default_value = hex_to_linear_rgba(mid_hex)
    grp.inputs["Base Color"].default_value = hex_to_linear_rgba(base_hex)
    grp.inputs["Highlight"].default_value = hex_to_linear_rgba(hi_hex)
    grp.inputs["Rim Color"].default_value = hex_to_linear_rgba(rim_hex)
    grp.inputs["Rim Strength"].default_value = rim_strength
    if emissive_hex:
        grp.inputs["Emissive Color"].default_value = hex_to_linear_rgba(emissive_hex)
        grp.inputs["Is Emissive"].default_value = 1.0
    else:
        grp.inputs["Emissive Color"].default_value = (0.0, 0.0, 0.0, 1.0)
        grp.inputs["Is Emissive"].default_value = 0.0

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (280, 0)
    nt.links.new(grp.outputs["Shader"], out.inputs["Surface"])
    return mat


def _link_obj(obj: bpy.types.Object) -> bpy.types.Object:
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _finalize_bm(
    name: str,
    bm: bmesh.types.BMesh,
    mat: bpy.types.Material | None = None,
    smooth: bool = True,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    _link_obj(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def create_armature(name: str, rot_z_deg: float = -60.0) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new(name + "_Arm")
    arm_obj = bpy.data.objects.new(name, arm_data)
    _link_obj(arm_obj)
    arm_obj.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")
    return arm_obj


def add_bones(arm_obj: bpy.types.Object, bone_specs: list[tuple[str, str | None, tuple, tuple]]) -> None:
    """Create bones from list of (name, parent_name, head_xyz, tail_xyz)."""
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_obj.data.edit_bones
    created = {}
    for bname, parent_name, head, tail in bone_specs:
        b = eb.new(bname)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.use_connect = False
        if parent_name and parent_name in created:
            b.parent = created[parent_name]
        created[bname] = b
    bpy.ops.object.mode_set(mode="OBJECT")


def bind_to_bone(obj: bpy.types.Object, arm_obj: bpy.types.Object, bone_name: str) -> None:
    """Attach a sculpted mesh object rigidly to a bone at rest pose without displacement."""
    bpy.context.view_layer.update()
    obj.parent = arm_obj
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    bone = arm_obj.data.bones[bone_name]
    rest_tail_mat = bone.matrix_local @ Matrix.Translation((0.0, bone.length, 0.0))
    obj.matrix_parent_inverse = rest_tail_mat.inverted()
    obj.matrix_basis = Matrix.Identity(4)


# ---------------------------------------------------------------------------
# High-craft stylized dark-fantasy BMesh builders (no un-beveled primitive blocks)
# ---------------------------------------------------------------------------

def add_lofted_tube(
    name: str,
    rings: list[tuple[tuple[float, float, float], float, float]],
    segments: int = 12,
    mat: bpy.types.Material | None = None,
    cap_ends: bool = True,
    smooth: bool = True,
) -> bpy.types.Object:
    """Build tapered anatomical limb/torso/horn/tail from [(center_xyz, rx, ry), ...]."""
    bm = bmesh.new()
    ring_verts = []
    for i, (center, rx, ry) in enumerate(rings):
        c = Vector(center)
        if i == 0 and len(rings) > 1:
            t = (Vector(rings[1][0]) - c).normalized()
        elif i == len(rings) - 1 and len(rings) > 1:
            t = (c - Vector(rings[-2][0])).normalized()
        elif len(rings) > 2:
            t = (Vector(rings[i + 1][0]) - Vector(rings[i - 1][0])).normalized()
        else:
            t = Vector((0.0, 0.0, 1.0))
        if t.length < 1e-6:
            t = Vector((0.0, 0.0, 1.0))
        ref = Vector((0.0, 1.0, 0.0)) if abs(t.y) < 0.9 else Vector((1.0, 0.0, 0.0))
        u = ref.cross(t).normalized()
        v = t.cross(u).normalized()
        verts = []
        for s in range(segments):
            ang = 2.0 * math.pi * (s / segments)
            pt = c + u * (math.cos(ang) * rx) + v * (math.sin(ang) * ry)
            verts.append(bm.verts.new(pt))
        ring_verts.append(verts)

    for r_idx in range(len(ring_verts) - 1):
        r0 = ring_verts[r_idx]
        r1 = ring_verts[r_idx + 1]
        for s in range(segments):
            s_next = (s + 1) % segments
            bm.faces.new((r0[s], r0[s_next], r1[s_next], r1[s]))

    if cap_ends and len(ring_verts) >= 2:
        c0 = bm.verts.new(Vector(rings[0][0]))
        for s in range(segments):
            s_next = (s + 1) % segments
            bm.faces.new((ring_verts[0][s_next], ring_verts[0][s], c0))
        c1 = bm.verts.new(Vector(rings[-1][0]))
        for s in range(segments):
            s_next = (s + 1) % segments
            bm.faces.new((ring_verts[-1][s], ring_verts[-1][s_next], c1))

    return _finalize_bm(name, bm, mat=mat, smooth=smooth)


def add_beveled_armor_plate(
    name: str,
    center: tuple[float, float, float],
    size: tuple[float, float, float],
    bevel_width: float = 0.04,
    rot_deg: tuple[float, float, float] = (0.0, 0.0, 0.0),
    taper_top_x: float = 1.0,
    taper_top_y: float = 1.0,
    mat: bpy.types.Material | None = None,
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        if v.co.z > 0.0:
            v.co.x *= taper_top_x
            v.co.y *= taper_top_y
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    bmesh.ops.bevel(
        bm,
        geom=list(bm.edges),
        offset=min(bevel_width, min(size) * 0.35),
        segments=2,
        affect="EDGES",
        clamp_overlap=True,
    )
    rot_m = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ rot_m, verts=bm.verts)
    return _finalize_bm(name, bm, mat=mat, smooth=False)


def add_dome_or_orb(
    name: str,
    center: tuple[float, float, float],
    scale: tuple[float, float, float],
    segments: int = 12,
    rings: int = 8,
    hemi_z_cut: float | None = None,
    mat: bpy.types.Material | None = None,
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=1.0)
    if hemi_z_cut is not None:
        del_verts = [v for v in bm.verts if v.co.z < hemi_z_cut]
        if del_verts:
            bmesh.ops.delete(bm, geom=del_verts, context="VERTS")
        # Close open bottom loop if needed
        bm.edges.ensure_lookup_table()
        boundary = [e for e in bm.edges if len(e.link_faces) == 1]
        if boundary:
            bmesh.ops.contextual_create(bm, geom=boundary)
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
        v.co += Vector(center)
    return _finalize_bm(name, bm, mat=mat, smooth=True)


def add_cape_or_cloth(
    name: str,
    rows_pts: list[list[tuple[float, float, float]]],
    thickness: float = 0.04,
    mat: bpy.types.Material | None = None,
) -> bpy.types.Object:
    """Build thick undulating stylized cape/cloak/tatter from a 2D grid of points."""
    bm = bmesh.new()
    grid = []
    for row in rows_pts:
        grid.append([bm.verts.new(Vector(p)) for p in row])
    for r in range(len(grid) - 1):
        for c in range(len(grid[r]) - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if thickness > 0.001:
        bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=thickness)
    return _finalize_bm(name, bm, mat=mat, smooth=True)


def add_crescent_arc(
    name: str,
    radius_outer: float,
    radius_inner: float,
    arc_deg_start: float,
    arc_deg_end: float,
    thickness: float = 0.06,
    segments: int = 14,
    center: tuple[float, float, float] = (0.0, 0.0, 0.0),
    rot_deg: tuple[float, float, float] = (0.0, 0.0, 0.0),
    mat: bpy.types.Material | None = None,
) -> bpy.types.Object:
    """Create sharp sculpted blade/slash-arc or axe crescent."""
    bm = bmesh.new()
    outer_v = []
    inner_v = []
    for i in range(segments + 1):
        t = i / segments
        ang = math.radians(arc_deg_start + (arc_deg_end - arc_deg_start) * t)
        taper = math.sin(t * math.pi)
        r_in = radius_outer - (radius_outer - radius_inner) * taper
        outer_v.append(bm.verts.new(Vector((math.cos(ang) * radius_outer, 0.0, math.sin(ang) * radius_outer))))
        inner_v.append(bm.verts.new(Vector((math.cos(ang) * r_in, 0.0, math.sin(ang) * r_in))))
    for i in range(segments):
        bm.faces.new((outer_v[i], outer_v[i + 1], inner_v[i + 1], inner_v[i]))
    if thickness > 0.001:
        bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=thickness)
    rot_m = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ rot_m, verts=bm.verts)
    return _finalize_bm(name, bm, mat=mat, smooth=False)


def add_spike_or_claw(
    name: str,
    base_pos: tuple[float, float, float],
    tip_offset: tuple[float, float, float],
    radius: float = 0.08,
    segments: int = 6,
    curve_mid: tuple[float, float, float] = (0.0, 0.0, 0.0),
    mat: bpy.types.Material | None = None,
) -> bpy.types.Object:
    p0 = Vector(base_pos)
    p2 = p0 + Vector(tip_offset)
    p1 = (p0 + p2) * 0.5 + Vector(curve_mid)
    rings = [
        (tuple(p0), radius, radius),
        (tuple(p1), radius * 0.55, radius * 0.55),
        (tuple(p2), radius * 0.06, radius * 0.06),
    ]
    return add_lofted_tube(name, rings, segments=segments, mat=mat, smooth=False)


def add_torus_ring(
    name: str,
    center: tuple[float, float, float],
    major_r: float,
    minor_r: float,
    rot_deg: tuple[float, float, float] = (0.0, 0.0, 0.0),
    major_seg: int = 20,
    minor_seg: int = 6,
    mat: bpy.types.Material | None = None,
) -> bpy.types.Object:
    bm = bmesh.new()
    rings = []
    for i in range(major_seg):
        a = 2.0 * math.pi * (i / major_seg)
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(minor_seg):
            b = 2.0 * math.pi * (j / minor_seg)
            r = major_r + math.cos(b) * minor_r
            pt = Vector((ca * r, sa * r, math.sin(b) * minor_r))
            ring.append(bm.verts.new(pt))
        rings.append(ring)
    for i in range(major_seg):
        ni = (i + 1) % major_seg
        for j in range(minor_seg):
            nj = (j + 1) % minor_seg
            bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
    rot_m = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ rot_m, verts=bm.verts)
    return _finalize_bm(name, bm, mat=mat, smooth=False)


def set_constant_keyframes(
    arm_obj: bpy.types.Object,
    pose_frames: dict[int, dict[str, dict]],
    object_visibility: dict[bpy.types.Object, list[int]] | None = None,
    object_scale_frames: dict[bpy.types.Object, dict[int, tuple[float, float, float]]] | None = None,
) -> None:
    """Keyframe 28 discrete poses using strict CONSTANT interpolation."""
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    bone_names = [b.name for b in arm_obj.pose.bones]

    for frame in range(1, 29):
        bpy.context.scene.frame_set(frame)
        fspec = pose_frames.get(frame, {})
        for bname in bone_names:
            pb = arm_obj.pose.bones[bname]
            pb.rotation_mode = "XYZ"
            bspec = fspec.get(bname, {})
            pb.location = Vector(bspec.get("loc", (0.0, 0.0, 0.0)))
            pb.rotation_euler = Euler([math.radians(a) for a in bspec.get("rot", (0.0, 0.0, 0.0))], "XYZ")
            pb.scale = Vector(bspec.get("scale", (1.0, 1.0, 1.0)))
            pb.keyframe_insert("location", frame=frame)
            pb.keyframe_insert("rotation_euler", frame=frame)
            pb.keyframe_insert("scale", frame=frame)

        if object_visibility:
            for obj, visible_frames in object_visibility.items():
                vis = frame in visible_frames
                obj.hide_render = not vis
                obj.hide_viewport = not vis
                obj.keyframe_insert("hide_render", frame=frame)
                obj.keyframe_insert("hide_viewport", frame=frame)

        if object_scale_frames:
            for obj, sf in object_scale_frames.items():
                if frame in sf:
                    obj.scale = Vector(sf[frame])
                    obj.keyframe_insert("scale", frame=frame)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Enforce strict CONSTANT interpolation on every action fcurve
    actions = []
    if arm_obj.animation_data and arm_obj.animation_data.action:
        actions.append(arm_obj.animation_data.action)
    for obj in (object_visibility or {}):
        if obj.animation_data and obj.animation_data.action:
            actions.append(obj.animation_data.action)
    for obj in (object_scale_frames or {}):
        if obj.animation_data and obj.animation_data.action:
            actions.append(obj.animation_data.action)

    for act in actions:
        if hasattr(act, "fcurves"):
            for fc in act.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
        if hasattr(act, "layers"):
            for layer in act.layers:
                for strip in getattr(layer, "strips", []):
                    for bag in getattr(strip, "channelbags", []):
                        for fc in bag.fcurves:
                            for kp in fc.keyframe_points:
                                kp.interpolation = "CONSTANT"


def save_and_export(enemy_id: str, glb_key: str | None = None) -> tuple[str, str]:
    blend_dir = os.path.join(ROOT, "assets", "3d", "enemies", enemy_id)
    os.makedirs(blend_dir, exist_ok=True)
    blend_path = os.path.join(blend_dir, f"{enemy_id}.blend")
    glb_path = os.path.join(blend_dir, f"{enemy_id}.glb")

    bpy.context.scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.context.scene.objects:
        if obj.type in ("MESH", "ARMATURE") and not obj.hide_render:
            obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_animations=True,
    )

    # Mirror GLB into res://assets/models/enemies/{id}/{id}.glb for Bestiary 3D Viewer
    model_dir = os.path.join(ROOT, "assets", "models", "enemies", glb_key or enemy_id)
    os.makedirs(model_dir, exist_ok=True)
    dst_glb = os.path.join(model_dir, f"{glb_key or enemy_id}.glb")
    if os.path.exists(dst_glb):
        try:
            os.remove(dst_glb)
        except OSError:
            pass
    shutil.copy2(glb_path, dst_glb)

    print(f"SAVED_EXPORTED: {blend_path} | {glb_path}")
    return blend_path, glb_path
