"""Core Blender 5.3 procedural modeling, rigging, PBR material, and dual-pass HD-2D renderer."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector


def hex_to_rgba(hex_str: str, alpha: float = 1.0) -> Tuple[float, float, float, float]:
    """Convert #RRGGBB to linear RGBA tuple for Blender shader nodes."""
    s = hex_str.strip().lstrip("#")
    r_srgb = int(s[0:2], 16) / 255.0
    g_srgb = int(s[2:4], 16) / 255.0
    b_srgb = int(s[4:6], 16) / 255.0

    def to_lin(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (to_lin(r_srgb), to_lin(g_srgb), to_lin(b_srgb), alpha)


def lerp_hex(hex_a: str, hex_b: str, t: float) -> str:
    sa = hex_a.strip().lstrip("#")
    sb = hex_b.strip().lstrip("#")
    t = max(0.0, min(1.0, t))
    vals = []
    for i in (0, 2, 4):
        ca = int(sa[i : i + 2], 16)
        cb = int(sb[i : i + 2], 16)
        vals.append(int(round(ca + (cb - ca) * t)))
    return f"#{vals[0]:02x}{vals[1]:02x}{vals[2]:02x}"


def reset_scene() -> bpy.types.Scene:
    """Reset Blender to a clean EEVEE scene configured for Intel UHD 630 OpenGL."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.resolution_percentage = 100

    # Fast crisp EEVEE settings (no blurry TAA smear for pixel art downsampling)
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 4
    if hasattr(scene.eevee, "use_shadows"):
        scene.eevee.use_shadows = True
    if hasattr(scene.eevee, "use_raytracing"):
        scene.eevee.use_raytracing = False

    # Standard view transform keeps curated hex palette hues clean
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.28

    world = bpy.data.worlds.new("HD2D_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = hex_to_rgba("#2a3552")
    bg.inputs["Strength"].default_value = 1.45
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    return scene


class MaterialFactory:
    """Builds stylized PBR and emissive materials with procedural surface richness."""

    def __init__(self) -> None:
        self.materials: List[bpy.types.Material] = []
        self.emissive_nodes: List[Tuple[bpy.types.Node, float]] = []

    def pbr(
        self,
        name: str,
        base_hex: str,
        shadow_hex: Optional[str] = None,
        metallic: float = 0.25,
        roughness: float = 0.45,
        bump_strength: float = 0.14,
        noise_scale: float = 14.0,
        sheen: float = 0.0,
        coat: float = 0.0,
    ) -> bpy.types.Material:
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        mat["is_emissive"] = False
        nt = mat.node_tree
        nt.nodes.clear()

        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = noise_scale
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.62
        nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.26
        ramp.color_ramp.elements[1].position = 0.78
        s_hex = shadow_hex if shadow_hex else lerp_hex(base_hex, "#141824", 0.30)
        hi_hex = lerp_hex(base_hex, "#ffffff", 0.14)
        ramp.color_ramp.elements[0].color = hex_to_rgba(s_hex)
        ramp.color_ramp.elements[1].color = hex_to_rgba(base_hex)
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])

        # Add subtle Fresnel/Facing rim-pop so 3D volumes separate cleanly in pixel art
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.16
        mix_rim = nt.nodes.new("ShaderNodeMixRGB")
        mix_rim.blend_type = "MIX"
        mix_rim.inputs["Color2"].default_value = hex_to_rgba(hi_hex)
        nt.links.new(lw.outputs["Facing"], mix_rim.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mix_rim.inputs["Color1"])
        nt.links.new(mix_rim.outputs["Color"], bsdf.inputs["Base Color"])

        # Cap metallic slightly so EEVEE midtones stay rich & readable at small pixel sizes
        bsdf.inputs["Metallic"].default_value = min(metallic, 0.56)
        bsdf.inputs["Roughness"].default_value = max(0.34, roughness)
        if "Sheen Weight" in bsdf.inputs:
            bsdf.inputs["Sheen Weight"].default_value = sheen
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat

        if bump_strength > 0.0:
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bump_strength
            bump.inputs["Distance"].default_value = 0.03
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

        self.materials.append(mat)
        return mat

    def emissive(self, name: str, hex_color: str, strength: float = 4.2) -> bpy.types.Material:
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        mat["is_emissive"] = True
        mat["base_emissive_strength"] = strength
        nt = mat.node_tree
        nt.nodes.clear()

        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        rgba = hex_to_rgba(hex_color)
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = 0.22
        bsdf.inputs["Emission Color"].default_value = rgba
        bsdf.inputs["Emission Strength"].default_value = strength
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        self.materials.append(mat)
        self.emissive_nodes.append((bsdf, strength))
        return mat

    def set_emission_multiplier(self, mult: float) -> None:
        for node, base_s in self.emissive_nodes:
            node.inputs["Emission Strength"].default_value = max(0.05, base_s * mult)

    def prepare_emission_pass(self) -> Dict[str, dict]:
        """Swap non-emissive surfaces to pure pitch black for clean pixel-locked emission render."""
        saved: Dict[str, dict] = {}
        black = bpy.data.materials.get("_PURE_BLACK_MAT")
        if black is None:
            black = bpy.data.materials.new("_PURE_BLACK_MAT")
            black.use_nodes = True
            nt = black.node_tree
            nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            emis = nt.nodes.new("ShaderNodeEmission")
            emis.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
            emis.inputs["Strength"].default_value = 0.0
            nt.links.new(emis.outputs["Emission"], out.inputs["Surface"])

        for obj in bpy.data.objects:
            if obj.type != "MESH":
                continue
            saved[obj.name] = [slot.material for slot in obj.material_slots]
            for slot in obj.material_slots:
                if slot.material and slot.material.get("is_emissive", False):
                    continue
                slot.material = black
        return saved

    def restore_beauty_pass(self, saved: Dict[str, list]) -> None:
        for obj_name, mats in saved.items():
            obj = bpy.data.objects.get(obj_name)
            if not obj:
                continue
            for idx, m in enumerate(mats):
                if idx < len(obj.material_slots):
                    obj.material_slots[idx].material = m


# ---------------------------------------------------------------------------
# Procedural BMesh Geometry Primitives (clean watertight topology)
# ---------------------------------------------------------------------------

def bm_lathe_profile(
    profile: Sequence[Tuple[float, float, float]],
    segments: int = 16,
    cap_bottom: bool = True,
    cap_top: bool = True,
) -> bmesh.types.BMesh:
    """Revolve (radius_x, radius_y, z) rings around Z axis to sculpt anatomical torsos/heads."""
    bm = bmesh.new()
    rings = []
    for rx, ry, z in profile:
        ring = []
        for s in range(segments):
            ang = 2.0 * math.pi * s / segments
            v = bm.verts.new((math.cos(ang) * rx, math.sin(ang) * ry, z))
            ring.append(v)
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0 = rings[i]
        r1 = rings[i + 1]
        for s in range(segments):
            ns = (s + 1) % segments
            bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))

    if cap_bottom and rings:
        bm.faces.new(list(reversed(rings[0])))
    if cap_top and rings:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_tapered_tube(
    points_rad: Sequence[Tuple[Tuple[float, float, float], float, float]],
    segments: int = 12,
    cap_ends: bool = True,
) -> bmesh.types.BMesh:
    """Create a swept elliptical tube along 3D spine points: ((x,y,z), rad_lateral, rad_depth)."""
    bm = bmesh.new()
    rings = []
    n_pts = len(points_rad)
    for i, (pt, rx, ry) in enumerate(points_rad):
        p = Vector(pt)
        if i == 0:
            tangent = (Vector(points_rad[1][0]) - p).normalized()
        elif i == n_pts - 1:
            tangent = (p - Vector(points_rad[-2][0])).normalized()
        else:
            tangent = (Vector(points_rad[i + 1][0]) - Vector(points_rad[i - 1][0])).normalized()
        if tangent.length < 1e-6:
            tangent = Vector((0.0, 0.0, 1.0))

        ref = Vector((0.0, 1.0, 0.0)) if abs(tangent.y) < 0.9 else Vector((1.0, 0.0, 0.0))
        binorm = tangent.cross(ref).normalized()
        normal = binorm.cross(tangent).normalized()

        ring = []
        for s in range(segments):
            ang = 2.0 * math.pi * s / segments
            offset = normal * (math.cos(ang) * rx) + binorm * (math.sin(ang) * ry)
            ring.append(bm.verts.new(p + offset))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segments):
            ns = (s + 1) % segments
            bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))

    if cap_ends and rings:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_armor_plate(
    width: float,
    depth: float,
    height: float,
    curve: float = 0.08,
    taper_top: float = 0.78,
) -> bmesh.types.BMesh:
    """Create a beveled multi-segment armor/chitin plate curved cleanly along Y."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=2, use_grid_fill=True)
    for v in bm.verts:
        nx = v.co.x * 2.0  # -1..1
        ny = v.co.y * 2.0
        nz = v.co.z * 2.0
        taper = 1.0 - (1.0 - taper_top) * ((nz + 1.0) * 0.5)
        v.co.x = v.co.x * width * taper - curve * (ny * ny)
        v.co.y = v.co.y * depth * taper
        v.co.z = v.co.z * height
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_blade(
    length: float,
    base_width: float,
    thickness: float,
    curve_x: float = 0.14,
    segments: int = 8,
) -> bmesh.types.BMesh:
    """Create a sculpted tapered diamond-section blade, feather, horn, or wing vane along +Z."""
    bm = bmesh.new()
    rings = []
    for i in range(segments):
        t = i / (segments - 1)
        z = t * length
        # Widest near 25%, needle tip at 1.0
        w = base_width * (1.0 - t ** 1.45) * (0.72 + 0.45 * math.sin(t * math.pi))
        th = thickness * (1.0 - t * 0.85)
        cx = curve_x * (t * t)
        if i == segments - 1:
            w = max(0.012, base_width * 0.05)
            th = max(0.008, thickness * 0.15)
        pts = [
            (cx + w * 0.5, 0.0, z),
            (cx, th * 0.5, z),
            (cx - w * 0.5, 0.0, z),
            (cx, -th * 0.5, z),
        ]
        rings.append([bm.verts.new(p) for p in pts])

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(4):
            ns = (s + 1) % 4
            bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_gear(outer_r: float, inner_r: float, thickness: float, teeth: int = 10) -> bmesh.types.BMesh:
    """Build a toothed mechanical wheel or halo ring aligned in the XZ plane (hole along Y)."""
    bm = bmesh.new()
    steps = teeth * 4
    hy = thickness * 0.5
    front_out, front_in, back_out, back_in = [], [], [], []
    for i in range(steps):
        ang = 2.0 * math.pi * i / steps
        phase = i % 4
        r = outer_r if phase in (1, 2) else outer_r * 0.83
        ca, sa = math.cos(ang), math.sin(ang)
        front_out.append(bm.verts.new((ca * r, -hy, sa * r)))
        front_in.append(bm.verts.new((ca * inner_r, -hy, sa * inner_r)))
        back_out.append(bm.verts.new((ca * r, hy, sa * r)))
        back_in.append(bm.verts.new((ca * inner_r, hy, sa * inner_r)))

    for i in range(steps):
        ni = (i + 1) % steps
        bm.faces.new((front_in[i], front_out[i], front_out[ni], front_in[ni]))
        bm.faces.new((back_out[i], back_in[i], back_in[ni], back_out[ni]))
        bm.faces.new((front_out[i], back_out[i], back_out[ni], front_out[ni]))
        bm.faces.new((back_in[i], front_in[i], front_in[ni], back_in[ni]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_crystal(height: float, radius: float, sides: int = 6) -> bmesh.types.BMesh:
    """Sharp polygonal crystal prism pointing along +Z."""
    bm = bmesh.new()
    base = [bm.verts.new((math.cos(2 * math.pi * i / sides) * radius, math.sin(2 * math.pi * i / sides) * radius, 0.0)) for i in range(sides)]
    mid = [bm.verts.new((math.cos(2 * math.pi * i / sides) * radius * 0.82, math.sin(2 * math.pi * i / sides) * radius * 0.82, height * 0.68)) for i in range(sides)]
    tip = bm.verts.new((0.0, 0.0, height))
    for i in range(sides):
        ni = (i + 1) % sides
        bm.faces.new((base[i], base[ni], mid[ni], mid[i]))
        bm.faces.new((mid[i], mid[ni], tip))
    bm.faces.new(list(reversed(base)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# ---------------------------------------------------------------------------
# Rig & Skinned Part Builder + 7-State Animation System
# ---------------------------------------------------------------------------

class CreatureRig:
    """Builds an articulated Blender Armature, attaches sculpted anatomical meshes, and keys 7x4 Actions."""

    def __init__(self, creature_id: str, archetype: str = "biped") -> None:
        self.creature_id = creature_id
        self.archetype = archetype
        self.mesh_objects: List[bpy.types.Object] = []
        self.bone_specs: Dict[str, Tuple[Tuple[float, float, float], Tuple[float, float, float], Optional[str]]] = {}

        arm_data = bpy.data.armatures.new(f"{creature_id}_Armature")
        arm_data.display_type = "STICK"
        self.armature = bpy.data.objects.new(f"{creature_id}_Rig", arm_data)
        bpy.context.scene.collection.objects.link(self.armature)

    def define_bones(
        self,
        specs: Dict[str, Tuple[Tuple[float, float, float], Tuple[float, float, float], Optional[str]]],
    ) -> None:
        """Create skeleton hierarchy: {bone_name: (head_xyz, tail_xyz, parent_name)}."""
        self.bone_specs = specs
        bpy.context.view_layer.objects.active = self.armature
        bpy.ops.object.mode_set(mode="EDIT")
        eb = self.armature.data.edit_bones
        created: Dict[str, bpy.types.EditBone] = {}
        for bname, (head, tail, _parent) in specs.items():
            b = eb.new(bname)
            b.head = Vector(head)
            t = Vector(tail)
            if (t - b.head).length < 0.02:
                t = b.head + Vector((0.0, 0.0, 0.1))
            b.tail = t
            created[bname] = b
        for bname, (_head, _tail, parent) in specs.items():
            if parent and parent in created:
                created[bname].parent = created[parent]
        bpy.ops.object.mode_set(mode="OBJECT")

    def add_part(
        self,
        name: str,
        bm: bmesh.types.BMesh,
        bone_name: str,
        material: bpy.types.Material,
        location: Tuple[float, float, float] = (0.0, 0.0, 0.0),
        rotation_deg: Tuple[float, float, float] = (0.0, 0.0, 0.0),
        scale: Tuple[float, float, float] = (1.0, 1.0, 1.0),
        subsurf: int = 0,
        bevel: float = 0.0,
        smooth: bool = True,
        secondary_bone: Optional[Tuple[str, float, str]] = None,
    ) -> bpy.types.Object:
        """Attach a sculpted BMesh piece skinned to the rig with optional gradient blend to a second bone.

        secondary_bone=(other_bone, mix_weight_at_max, axis='X'|'Y'|'Z') blends smoothly along local mesh axis.
        """
        # Bake transform directly into mesh vertices in world space so bone skinning stays clean & predictable
        rot = Euler(tuple(math.radians(a) for a in rotation_deg), "XYZ").to_matrix().to_4x4()
        scl = Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
        loc = Matrix.Translation(Vector(location))
        xform = loc @ rot @ scl
        bmesh.ops.transform(bm, matrix=xform, verts=bm.verts)

        mesh = bpy.data.meshes.new(f"{self.creature_id}_{name}_Mesh")
        bm.to_mesh(mesh)
        bm.free()

        if smooth:
            for poly in mesh.polygons:
                poly.use_smooth = True

        obj = bpy.data.objects.new(f"{self.creature_id}_{name}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.parent = self.armature
        obj.data.materials.append(material)

        # Modifiers BEFORE armature for crisp subsurf/bevel silhouette
        if bevel > 0.0:
            bev = obj.modifiers.new("Bevel", "BEVEL")
            bev.width = bevel
            bev.segments = 2
            bev.limit_method = "ANGLE"
            bev.angle_limit = math.radians(32.0)

        if subsurf > 0:
            sub = obj.modifiers.new("Subsurf", "SUBSURF")
            sub.levels = subsurf
            sub.render_levels = subsurf

        # Clean deterministic vertex group weights (zero bone_heat failure in headless Blender)
        vg1 = obj.vertex_groups.new(name=bone_name)
        n_verts = len(mesh.vertices)
        if secondary_bone and n_verts > 0:
            other_bone, max_w, axis = secondary_bone
            vg2 = obj.vertex_groups.new(name=other_bone)
            idx_ax = {"X": 0, "Y": 1, "Z": 2}[axis.upper()]
            coords = [v.co[idx_ax] for v in mesh.vertices]
            c_min, c_max = min(coords), max(coords)
            span = max(1e-5, c_max - c_min)
            for v in mesh.vertices:
                t = max(0.0, min(1.0, (v.co[idx_ax] - c_min) / span))
                w2 = t * max_w
                w1 = 1.0 - w2
                vg1.add([v.index], w1, "REPLACE")
                if w2 > 0.001:
                    vg2.add([v.index], w2, "REPLACE")
        else:
            vg1.add(list(range(n_verts)), 1.0, "REPLACE")

        arm_mod = obj.modifiers.new("Armature", "ARMATURE")
        arm_mod.object = self.armature

        # Quick box-style UV projection so GLB + procedural maps stay valid
        bpy.context.view_layer.objects.active = obj
        uv_layer = obj.data.uv_layers.new(name="UVMap")
        if uv_layer and len(obj.data.loops) > 0:
            verts = obj.data.vertices
            for loop in obj.data.loops:
                co = verts[loop.vertex_index].co
                uv_layer.data[loop.index].uv = (co.x * 0.25 + co.y * 0.15 + 0.5, co.z * 0.25 + 0.2)

        self.mesh_objects.append(obj)
        return obj

    def _pose_bone(
        self,
        bname: str,
        rot_deg: Tuple[float, float, float] = (0.0, 0.0, 0.0),
        loc: Tuple[float, float, float] = (0.0, 0.0, 0.0),
        scale: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    ) -> None:
        pb = self.armature.pose.bones.get(bname)
        if not pb:
            return
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
        pb.location = Vector(loc)
        pb.scale = Vector(scale)

    def _reset_pose(self) -> None:
        for pb in self.armature.pose.bones:
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = (0.0, 0.0, 0.0)
            pb.location = (0.0, 0.0, 0.0)
            pb.scale = (1.0, 1.0, 1.0)

    def apply_pose(
        self,
        pose_dict: Dict[str, Dict[str, Tuple[float, float, float]]],
    ) -> None:
        self._reset_pose()
        for bname, tf in pose_dict.items():
            self._pose_bone(
                bname,
                rot_deg=tf.get("rot", (0.0, 0.0, 0.0)),
                loc=tf.get("loc", (0.0, 0.0, 0.0)),
                scale=tf.get("scale", (1.0, 1.0, 1.0)),
            )
        bpy.context.view_layer.update()

    def build_default_actions(
        self,
        state_poses: Optional[Dict[str, List[Dict[str, Dict[str, Tuple[float, float, float]]]]]] = None,
    ) -> Dict[str, Tuple[bpy.types.Action, List[float]]]:
        """Generate crisp 4-frame Blender Actions for all 7 Dark World combat rows + emission boosts."""
        poses = state_poses if state_poses is not None else generate_archetype_poses(self.archetype)
        if not self.armature.animation_data:
            self.armature.animation_data_create()

        actions_meta: Dict[str, Tuple[bpy.types.Action, List[float]]] = {}
        emission_curves = {
            "idle": [1.0, 1.15, 1.3, 1.1],
            "move": [1.05, 1.15, 1.2, 1.1],
            "windup": [1.3, 1.75, 2.2, 2.6],
            "attack_phys": [1.2, 2.3, 2.0, 1.15],
            "attack_magic": [1.4, 2.1, 2.8, 2.4],
            "hit": [0.7, 1.5, 0.85, 1.0],
            "death": [0.9, 0.45, 0.18, 0.05],
        }

        for state_name in ["idle", "move", "windup", "attack_phys", "attack_magic", "hit", "death"]:
            act = bpy.data.actions.new(name=f"{self.creature_id}_{state_name}")
            act.use_fake_user = True
            self.armature.animation_data.action = act
            frames = poses[state_name]
            for f_idx, pose_map in enumerate(frames):
                frame_num = f_idx + 1
                self.apply_pose(pose_map)
                for pb in self.armature.pose.bones:
                    pb.keyframe_insert(data_path="location", frame=frame_num)
                    pb.keyframe_insert(data_path="rotation_euler", frame=frame_num)
                    pb.keyframe_insert(data_path="scale", frame=frame_num)
            actions_meta[state_name] = (act, emission_curves[state_name])

        # Push onto NLA tracks so GLB export retains every named animation cleanly
        for state_name, (act, _) in actions_meta.items():
            track = self.armature.animation_data.nla_tracks.new()
            track.name = state_name
            strip = track.strips.new(state_name, 1, act)
            strip.action_frame_end = 4
        self.armature.animation_data.action = actions_meta["idle"][0]
        return actions_meta


def generate_archetype_poses(
    archetype: str,
) -> Dict[str, List[Dict[str, Dict[str, Tuple[float, float, float]]]]]:
    """Generate distinct 4-frame 3D skeletal poses tailored to quadruped / biped / avian / float / dragon / multi."""
    def m(b: str, rot=(0, 0, 0), loc=(0, 0, 0), scale=(1, 1, 1)):
        return {b: {"rot": rot, "loc": loc, "scale": scale}}

    def merge(*dicts):
        out = {}
        for d in dicts:
            out.update(d)
        return out

    if archetype == "quadruped":
        return {
            "idle": [
                merge(m("root", loc=(0, 0, 0)), m("spine", rot=(0, 2, 0)), m("head", rot=(0, -3, 0)), m("tail_0", rot=(0, -8, 6))),
                merge(m("root", loc=(0, 0, -0.02)), m("spine", rot=(0, 5, 0)), m("head", rot=(0, 1, 0)), m("tail_0", rot=(0, -14, -4))),
                merge(m("root", loc=(0, 0, 0.02)), m("spine", rot=(0, 0, 0)), m("head", rot=(0, -6, 3)), m("tail_0", rot=(0, -6, -10))),
                merge(m("root", loc=(0, 0, 0)), m("spine", rot=(0, 3, 0)), m("head", rot=(0, -2, -2)), m("tail_0", rot=(0, -10, 2))),
            ],
            "move": [
                merge(m("root", loc=(-0.05, 0, 0.04)), m("spine", rot=(0, -6, 0)), m("leg_FL", rot=(0, -28, 0)), m("leg_FR", rot=(0, 18, 0)), m("leg_BL", rot=(0, 26, 0)), m("leg_BR", rot=(0, -18, 0)), m("tail_0", rot=(0, 8, 8))),
                merge(m("root", loc=(0.04, 0, 0.12)), m("spine", rot=(0, -2, 0)), m("leg_FL", rot=(0, -38, 0)), m("leg_FR", rot=(0, -24, 0)), m("leg_BL", rot=(0, 34, 0)), m("leg_BR", rot=(0, 22, 0)), m("tail_0", rot=(0, 16, 0))),
                merge(m("root", loc=(0.06, 0, 0.03)), m("spine", rot=(0, 8, 0)), m("leg_FL", rot=(0, 22, 0)), m("leg_FR", rot=(0, -26, 0)), m("leg_BL", rot=(0, -24, 0)), m("leg_BR", rot=(0, 20, 0)), m("tail_0", rot=(0, -8, -8))),
                merge(m("root", loc=(-0.02, 0, 0.0)), m("spine", rot=(0, 4, 0)), m("leg_FL", rot=(0, 12, 0)), m("leg_FR", rot=(0, 14, 0)), m("leg_BL", rot=(0, -12, 0)), m("leg_BR", rot=(0, -16, 0)), m("tail_0", rot=(0, -4, 4))),
            ],
            "windup": [
                merge(m("root", loc=(-0.08, 0, -0.05)), m("spine", rot=(0, 14, 0)), m("head", rot=(0, 16, 0)), m("jaw", rot=(0, 14, 0))),
                merge(m("root", loc=(-0.16, 0, -0.10)), m("spine", rot=(0, 22, 0)), m("head", rot=(0, 22, 0)), m("jaw", rot=(0, 26, 0)), m("leg_FL", rot=(0, -24, 0)), m("leg_BL", rot=(0, 24, 0))),
                merge(m("root", loc=(-0.22, 0, -0.14)), m("spine", rot=(0, 28, 0)), m("head", rot=(0, 28, 0)), m("jaw", rot=(0, 34, 0)), m("leg_FL", rot=(0, -32, 0)), m("leg_BL", rot=(0, 32, 0))),
                merge(m("root", loc=(-0.16, 0, -0.08)), m("spine", rot=(0, 20, 0)), m("head", rot=(0, 18, 0)), m("jaw", rot=(0, 38, 0))),
            ],
            "attack_phys": [
                merge(m("root", loc=(-0.12, 0, -0.08)), m("spine", rot=(0, 18, 0)), m("head", rot=(0, 14, 0)), m("jaw", rot=(0, 28, 0))),
                merge(m("root", loc=(0.24, 0, 0.16)), m("spine", rot=(0, -18, 0)), m("head", rot=(0, -14, 0)), m("jaw", rot=(0, 44, 0)), m("leg_FL", rot=(0, -48, 0)), m("leg_FR", rot=(0, -40, 0)), m("tail_0", rot=(0, 22, 0))),
                merge(m("root", loc=(0.30, 0, 0.04)), m("spine", rot=(0, 8, 0)), m("head", rot=(0, 12, 0)), m("jaw", rot=(0, 8, 0)), m("leg_FL", rot=(0, -20, 0)), m("leg_FR", rot=(0, 24, 0))),
                merge(m("root", loc=(0.06, 0, 0.0)), m("spine", rot=(0, 4, 0)), m("head", rot=(0, 0, 0)), m("jaw", rot=(0, 0, 0))),
            ],
            "attack_magic": [
                merge(m("root", loc=(0, 0, 0.02)), m("spine", rot=(0, -10, 0)), m("head", rot=(0, -24, 0)), m("jaw", rot=(0, 20, 0))),
                merge(m("root", loc=(-0.06, 0, 0.08)), m("spine", rot=(0, -22, 0)), m("head", rot=(0, -44, 0)), m("jaw", rot=(0, 42, 0)), m("tail_0", rot=(0, 24, 0))),
                merge(m("root", loc=(0.08, 0, 0.05)), m("spine", rot=(0, -14, 0)), m("head", rot=(0, -34, 0)), m("jaw", rot=(0, 46, 0)), m("tail_0", rot=(0, 28, 12))),
                merge(m("root", loc=(0.02, 0, 0.0)), m("spine", rot=(0, -4, 0)), m("head", rot=(0, -12, 0)), m("jaw", rot=(0, 10, 0))),
            ],
            "hit": [
                merge(m("root", loc=(-0.06, 0, 0.04)), m("spine", rot=(0, -12, 0)), m("head", rot=(10, -16, -8))),
                merge(m("root", loc=(-0.22, 0, 0.10)), m("spine", rot=(10, -22, 0)), m("head", rot=(16, -28, -16)), m("leg_FL", rot=(0, -30, 0))),
                merge(m("root", loc=(-0.14, 0, 0.02)), m("spine", rot=(4, -10, 0)), m("head", rot=(6, -12, -6))),
                merge(m("root", loc=(-0.04, 0, 0.0)), m("spine", rot=(0, -4, 0)), m("head", rot=(0, -4, 0))),
            ],
            "death": [
                merge(m("root", loc=(-0.04, 0, -0.06)), m("spine", rot=(6, 10, 0)), m("head", rot=(8, 18, -8)), m("jaw", rot=(0, 20, 0))),
                merge(m("root", loc=(-0.08, 0, -0.22)), m("spine", rot=(14, 18, 0)), m("head", rot=(14, 28, -10)), m("leg_FL", rot=(0, -48, 0)), m("leg_FR", rot=(0, -44, 0)), m("leg_BL", rot=(0, 46, 0)), m("leg_BR", rot=(0, 42, 0))),
                merge(m("root", loc=(-0.10, 0, -0.34)), m("spine", rot=(20, 24, 0)), m("head", rot=(18, 34, -10)), m("leg_FL", rot=(0, -68, 0)), m("leg_FR", rot=(0, -64, 0)), m("leg_BL", rot=(0, 66, 0)), m("leg_BR", rot=(0, 62, 0))),
                merge(m("root", loc=(-0.12, 0, -0.40)), m("spine", rot=(24, 28, 0)), m("head", rot=(20, 38, -8)), m("leg_FL", rot=(0, -76, 0)), m("leg_FR", rot=(0, -72, 0)), m("leg_BL", rot=(0, 74, 0)), m("leg_BR", rot=(0, 70, 0))),
            ],
        }

    if archetype in ("avian", "dragon"):
        hover = 0.08 if archetype == "avian" else 0.0
        return {
            "idle": [
                merge(m("root", loc=(0, 0, hover)), m("chest", rot=(0, 3, 0)), m("head", rot=(0, -4, 0)), m("wing_L", rot=(-10, 0, 4)), m("wing_R", rot=(10, 0, -4)), m("tail_0", rot=(0, -6, 0))),
                merge(m("root", loc=(0, 0, hover + 0.09)), m("chest", rot=(0, 0, 0)), m("head", rot=(0, 2, 0)), m("wing_L", rot=(16, -6, 8)), m("wing_R", rot=(-16, -6, -8)), m("tail_0", rot=(0, 8, 0))),
                merge(m("root", loc=(0, 0, hover + 0.14)), m("chest", rot=(0, -3, 0)), m("head", rot=(0, -2, 0)), m("wing_L", rot=(24, -10, 4)), m("wing_R", rot=(-24, -10, -4)), m("tail_0", rot=(0, 14, 0))),
                merge(m("root", loc=(0, 0, hover + 0.04)), m("chest", rot=(0, 2, 0)), m("head", rot=(0, 0, 0)), m("wing_L", rot=(-4, 0, -2)), m("wing_R", rot=(4, 0, 2)), m("tail_0", rot=(0, 0, 0))),
            ],
            "move": [
                merge(m("root", loc=(0.06, 0, hover + 0.10)), m("chest", rot=(0, 10, 0)), m("wing_L", rot=(22, -8, 8)), m("wing_R", rot=(-22, -8, -8))),
                merge(m("root", loc=(0.14, 0, hover + 0.18)), m("chest", rot=(0, 14, 0)), m("wing_L", rot=(-18, 6, 4)), m("wing_R", rot=(18, 6, -4)), m("leg_L", rot=(0, -20, 0)), m("leg_R", rot=(0, 20, 0))),
                merge(m("root", loc=(0.08, 0, hover + 0.08)), m("chest", rot=(0, 8, 0)), m("wing_L", rot=(-26, 8, -4)), m("wing_R", rot=(26, 8, 4)), m("leg_L", rot=(0, 16, 0)), m("leg_R", rot=(0, -16, 0))),
                merge(m("root", loc=(0.0, 0, hover + 0.04)), m("chest", rot=(0, 4, 0)), m("wing_L", rot=(8, 0, 2)), m("wing_R", rot=(-8, 0, -2))),
            ],
            "windup": [
                merge(m("root", loc=(-0.08, 0, hover + 0.04)), m("chest", rot=(0, -10, 0)), m("head", rot=(0, -10, 0)), m("wing_L", rot=(20, -12, 10)), m("wing_R", rot=(-20, -12, -10))),
                merge(m("root", loc=(-0.16, 0, hover + 0.0)), m("chest", rot=(0, -18, 0)), m("head", rot=(0, -16, 0)), m("wing_L", rot=(30, -18, 12)), m("wing_R", rot=(-30, -18, -12)), m("jaw", rot=(0, 18, 0))),
                merge(m("root", loc=(-0.22, 0, hover - 0.05)), m("chest", rot=(0, -24, 0)), m("head", rot=(0, -20, 0)), m("wing_L", rot=(36, -22, 14)), m("wing_R", rot=(-36, -22, -14)), m("jaw", rot=(0, 28, 0))),
                merge(m("root", loc=(-0.16, 0, hover + 0.02)), m("chest", rot=(0, -16, 0)), m("head", rot=(0, -12, 0)), m("wing_L", rot=(24, -14, 10)), m("wing_R", rot=(-24, -14, -10)), m("jaw", rot=(0, 32, 0))),
            ],
            "attack_phys": [
                merge(m("root", loc=(-0.10, 0, hover + 0.12)), m("chest", rot=(0, -14, 0)), m("wing_L", rot=(28, -12, 10)), m("wing_R", rot=(-28, -12, -10))),
                merge(m("root", loc=(0.24, 0, hover + 0.02)), m("chest", rot=(0, 24, 0)), m("head", rot=(0, 14, 0)), m("wing_L", rot=(-26, 16, -8)), m("wing_R", rot=(26, 16, 8)), m("leg_L", rot=(0, -38, 0)), m("leg_R", rot=(0, -32, 0))),
                merge(m("root", loc=(0.28, 0, hover - 0.04)), m("chest", rot=(0, 28, 0)), m("head", rot=(0, 16, 0)), m("jaw", rot=(0, 30, 0)), m("wing_L", rot=(-18, 12, -6)), m("wing_R", rot=(18, 12, 6))),
                merge(m("root", loc=(0.08, 0, hover + 0.04)), m("chest", rot=(0, 8, 0)), m("wing_L", rot=(0, 0, 4)), m("wing_R", rot=(0, 0, -4))),
            ],
            "attack_magic": [
                merge(m("root", loc=(0, 0, hover + 0.14)), m("chest", rot=(0, -12, 0)), m("head", rot=(0, -18, 0)), m("wing_L", rot=(24, -8, 10)), m("wing_R", rot=(-24, -8, -10))),
                merge(m("root", loc=(-0.06, 0, hover + 0.24)), m("chest", rot=(0, -22, 0)), m("head", rot=(0, -30, 0)), m("jaw", rot=(0, 36, 0)), m("wing_L", rot=(34, -14, 14)), m("wing_R", rot=(-34, -14, -14))),
                merge(m("root", loc=(0.14, 0, hover + 0.20)), m("chest", rot=(0, 6, 0)), m("head", rot=(0, -6, 0)), m("jaw", rot=(0, 40, 0)), m("wing_L", rot=(16, 14, 8)), m("wing_R", rot=(-16, 14, -8))),
                merge(m("root", loc=(0.04, 0, hover + 0.08)), m("chest", rot=(0, -4, 0)), m("wing_L", rot=(8, 0, 4)), m("wing_R", rot=(-8, 0, -4))),
            ],
            "hit": [
                merge(m("root", loc=(-0.10, 0, hover + 0.05)), m("chest", rot=(0, -16, 0)), m("head", rot=(12, -20, -10)), m("wing_L", rot=(-18, 0, 10)), m("wing_R", rot=(18, 0, -10))),
                merge(m("root", loc=(-0.22, 0, hover + 0.12)), m("chest", rot=(10, -24, -6)), m("head", rot=(16, -28, -14)), m("wing_L", rot=(-26, 0, 14)), m("wing_R", rot=(26, 0, -14))),
                merge(m("root", loc=(-0.12, 0, hover + 0.04)), m("chest", rot=(4, -12, 0)), m("head", rot=(6, -12, -6))),
                merge(m("root", loc=(-0.03, 0, hover)), m("chest", rot=(0, -4, 0))),
            ],
            "death": [
                merge(m("root", loc=(-0.06, 0, hover)), m("chest", rot=(10, 8, 0)), m("wing_L", rot=(-22, 0, -8)), m("wing_R", rot=(22, 0, 8))),
                merge(m("root", loc=(-0.12, 0, -0.30)), m("chest", rot=(20, 28, 0)), m("head", rot=(18, 26, -12)), m("wing_L", rot=(-36, 0, -14)), m("wing_R", rot=(36, 0, 14))),
                merge(m("root", loc=(-0.18, 0, -0.66)), m("chest", rot=(32, 48, 0)), m("head", rot=(24, 42, -16)), m("wing_L", rot=(-48, 0, -18)), m("wing_R", rot=(48, 0, 18))),
                merge(m("root", loc=(-0.22, 0, -0.88)), m("chest", rot=(38, 62, 0)), m("head", rot=(28, 50, -18)), m("wing_L", rot=(-54, 0, -20)), m("wing_R", rot=(54, 0, 20))),
            ],
        }

    if archetype in ("floating", "obsidian_sentinel", "seraph"):
        return {
            "idle": [
                merge(m("root", loc=(0, 0, 0.16)), m("chest", rot=(0, 3, 0)), m("head", rot=(0, -2, 0)), m("arm_L", rot=(0, 0, 6)), m("arm_R", rot=(0, 0, -6)), m("halo", rot=(0, 0, 0))),
                merge(m("root", loc=(0, 0, 0.25)), m("chest", rot=(0, 0, 0)), m("head", rot=(0, 2, 0)), m("arm_L", rot=(8, 0, 14)), m("arm_R", rot=(-8, 0, -14)), m("halo", rot=(0, 22, 0))),
                merge(m("root", loc=(0, 0, 0.29)), m("chest", rot=(0, -2, 0)), m("head", rot=(0, 0, 0)), m("arm_L", rot=(4, 0, 10)), m("arm_R", rot=(-4, 0, -10)), m("halo", rot=(0, 45, 0))),
                merge(m("root", loc=(0, 0, 0.20)), m("chest", rot=(0, 2, 0)), m("head", rot=(0, -1, 0)), m("arm_L", rot=(0, 0, 4)), m("arm_R", rot=(0, 0, -4)), m("halo", rot=(0, 68, 0))),
            ],
            "move": [
                merge(m("root", loc=(0.06, 0, 0.22)), m("chest", rot=(0, 12, 0)), m("arm_L", rot=(0, -14, 16)), m("arm_R", rot=(0, -14, -16)), m("halo", rot=(0, 30, 0))),
                merge(m("root", loc=(0.14, 0, 0.30)), m("chest", rot=(0, 18, 0)), m("arm_L", rot=(0, -24, 20)), m("arm_R", rot=(0, -24, -20)), m("halo", rot=(0, 60, 0))),
                merge(m("root", loc=(0.10, 0, 0.24)), m("chest", rot=(0, 14, 0)), m("arm_L", rot=(0, -18, 12)), m("arm_R", rot=(0, -18, -12)), m("halo", rot=(0, 90, 0))),
                merge(m("root", loc=(0.02, 0, 0.18)), m("chest", rot=(0, 8, 0)), m("arm_L", rot=(0, -10, 8)), m("arm_R", rot=(0, -10, -8)), m("halo", rot=(0, 120, 0))),
            ],
            "windup": [
                merge(m("root", loc=(-0.08, 0, 0.20)), m("chest", rot=(0, -10, 0)), m("arm_L", rot=(-22, -26, 22)), m("arm_R", rot=(22, -26, -22)), m("halo", rot=(0, 45, 10))),
                merge(m("root", loc=(-0.15, 0, 0.28)), m("chest", rot=(0, -18, 0)), m("arm_L", rot=(-36, -42, 34)), m("arm_R", rot=(36, -42, -34)), m("halo", rot=(0, 90, 18))),
                merge(m("root", loc=(-0.20, 0, 0.34)), m("chest", rot=(0, -22, 0)), m("arm_L", rot=(-45, -52, 42)), m("arm_R", rot=(45, -52, -42)), m("halo", rot=(0, 135, 24))),
                merge(m("root", loc=(-0.12, 0, 0.26)), m("chest", rot=(0, -14, 0)), m("arm_L", rot=(-30, -34, 30)), m("arm_R", rot=(30, -34, -30)), m("halo", rot=(0, 180, 15))),
            ],
            "attack_phys": [
                merge(m("root", loc=(-0.10, 0, 0.22)), m("chest", rot=(0, -14, -12)), m("arm_R", rot=(25, -40, -32)), m("arm_L", rot=(-15, -18, 18))),
                merge(m("root", loc=(0.24, 0, 0.18)), m("chest", rot=(0, 24, 24)), m("arm_R", rot=(-35, 65, 22)), m("arm_L", rot=(15, -24, 26)), m("weapon", rot=(0, 45, 0))),
                merge(m("root", loc=(0.28, 0, 0.16)), m("chest", rot=(0, 26, 18)), m("arm_R", rot=(-20, 72, 16)), m("arm_L", rot=(10, -20, 18)), m("weapon", rot=(0, 55, 0))),
                merge(m("root", loc=(0.06, 0, 0.18)), m("chest", rot=(0, 6, 4)), m("arm_R", rot=(0, 12, -4))),
            ],
            "attack_magic": [
                merge(m("root", loc=(0, 0, 0.28)), m("chest", rot=(0, -10, 0)), m("head", rot=(0, -12, 0)), m("arm_L", rot=(24, 48, 34)), m("arm_R", rot=(-24, 48, -34)), m("halo", rot=(0, 60, 0))),
                merge(m("root", loc=(-0.04, 0, 0.36)), m("chest", rot=(0, -18, 0)), m("head", rot=(0, -22, 0)), m("arm_L", rot=(34, 72, 48)), m("arm_R", rot=(-34, 72, -48)), m("halo", rot=(0, 120, 0), scale=(1.15, 1.15, 1.15))),
                merge(m("root", loc=(0.12, 0, 0.34)), m("chest", rot=(0, 6, 0)), m("head", rot=(0, -8, 0)), m("arm_L", rot=(18, 84, 30)), m("arm_R", rot=(-18, 84, -30)), m("halo", rot=(0, 180, 0), scale=(1.22, 1.22, 1.22))),
                merge(m("root", loc=(0.04, 0, 0.22)), m("chest", rot=(0, -2, 0)), m("arm_L", rot=(8, 25, 14)), m("arm_R", rot=(-8, 25, -14)), m("halo", rot=(0, 240, 0))),
            ],
            "hit": [
                merge(m("root", loc=(-0.08, 0, 0.22)), m("chest", rot=(8, -16, -10)), m("head", rot=(10, -20, -12)), m("arm_L", rot=(-20, 0, 24)), m("arm_R", rot=(20, 0, -24))),
                merge(m("root", loc=(-0.22, 0, 0.26)), m("chest", rot=(14, -26, -16)), m("head", rot=(14, -26, -18)), m("arm_L", rot=(-32, -16, 36)), m("arm_R", rot=(32, -16, -36))),
                merge(m("root", loc=(-0.12, 0, 0.20)), m("chest", rot=(6, -12, -6)), m("head", rot=(6, -12, -8))),
                merge(m("root", loc=(-0.03, 0, 0.16)), m("chest", rot=(0, -4, 0))),
            ],
            "death": [
                merge(m("root", loc=(-0.04, 0, 0.14)), m("chest", rot=(8, 10, 0)), m("head", rot=(10, 16, -8)), m("halo", rot=(18, 25, 12))),
                merge(m("root", loc=(-0.10, 0, -0.30)), m("chest", rot=(22, 34, -12)), m("head", rot=(16, 30, -16)), m("arm_L", rot=(-18, -32, 34)), m("arm_R", rot=(18, -32, -34)), m("halo", rot=(36, 45, 22))),
                merge(m("root", loc=(-0.16, 0, -0.82)), m("chest", rot=(36, 60, -20)), m("head", rot=(22, 48, -20)), m("arm_L", rot=(-28, -50, 48)), m("arm_R", rot=(28, -50, -48)), m("halo", rot=(55, 65, 32), scale=(0.8, 0.8, 0.8))),
                merge(m("root", loc=(-0.20, 0, -1.16)), m("chest", rot=(48, 84, -26)), m("head", rot=(28, 65, -24)), m("halo", rot=(75, 85, 40), scale=(0.65, 0.65, 0.65))),
            ],
        }

    # Default: heavy/standard biped mecha / warrior / titan
    return {
        "idle": [
            merge(m("root", loc=(0, 0, 0)), m("chest", rot=(0, 3, 0)), m("head", rot=(0, 0, 0)), m("arm_L", rot=(0, 6, 8)), m("arm_R", rot=(0, 8, -8))),
            merge(m("root", loc=(0, 0, -0.04)), m("chest", rot=(0, 7, 0)), m("head", rot=(0, 4, 0)), m("arm_L", rot=(0, 12, 10)), m("arm_R", rot=(0, 14, -10)), m("leg_L", rot=(0, -6, 0)), m("leg_R", rot=(0, -6, 0))),
            merge(m("root", loc=(0, 0, 0.02)), m("chest", rot=(0, 1, 0)), m("head", rot=(0, -3, 0)), m("arm_L", rot=(0, 4, 6)), m("arm_R", rot=(0, 4, -6))),
            merge(m("root", loc=(0, 0, 0)), m("chest", rot=(0, 4, 0)), m("head", rot=(0, 1, 0)), m("arm_L", rot=(0, 8, 7)), m("arm_R", rot=(0, 9, -7))),
        ],
        "move": [
            merge(m("root", loc=(-0.04, 0, 0.02)), m("chest", rot=(4, 8, -5)), m("leg_L", rot=(0, -26, 0)), m("leg_R", rot=(0, 22, 0)), m("arm_L", rot=(0, 24, 6)), m("arm_R", rot=(0, -20, -6))),
            merge(m("root", loc=(0.04, 0, 0.08)), m("chest", rot=(0, 10, 0)), m("leg_L", rot=(0, -10, 0)), m("leg_R", rot=(0, 8, 0)), m("arm_L", rot=(0, 10, 8)), m("arm_R", rot=(0, -8, -8))),
            merge(m("root", loc=(0.06, 0, 0.02)), m("chest", rot=(-4, 8, 5)), m("leg_L", rot=(0, 22, 0)), m("leg_R", rot=(0, -26, 0)), m("arm_L", rot=(0, -20, 6)), m("arm_R", rot=(0, 24, -6))),
            merge(m("root", loc=(0.0, 0, 0.06)), m("chest", rot=(0, 5, 0)), m("leg_L", rot=(0, 8, 0)), m("leg_R", rot=(0, -10, 0)), m("arm_L", rot=(0, -8, 8)), m("arm_R", rot=(0, 10, -8))),
        ],
        "windup": [
            merge(m("root", loc=(-0.06, 0, -0.05)), m("chest", rot=(-8, -12, -10)), m("arm_R", rot=(24, -36, -18)), m("arm_L", rot=(-14, 24, 14)), m("leg_L", rot=(0, -14, 0)), m("leg_R", rot=(0, 12, 0))),
            merge(m("root", loc=(-0.12, 0, -0.10)), m("chest", rot=(-14, -20, -18)), m("arm_R", rot=(38, -62, -26)), m("arm_L", rot=(-20, 34, 22)), m("leg_L", rot=(0, -22, 0)), m("leg_R", rot=(0, 18, 0))),
            merge(m("root", loc=(-0.16, 0, -0.12)), m("chest", rot=(-18, -24, -24)), m("arm_R", rot=(46, -78, -32)), m("arm_L", rot=(-24, 42, 26)), m("weapon", rot=(0, -24, 0))),
            merge(m("root", loc=(-0.10, 0, -0.08)), m("chest", rot=(-12, -16, -16)), m("arm_R", rot=(32, -52, -22)), m("arm_L", rot=(-18, 28, 20))),
        ],
        "attack_phys": [
            merge(m("root", loc=(-0.08, 0, -0.06)), m("chest", rot=(-10, -16, -18)), m("arm_R", rot=(35, -58, -25)), m("arm_L", rot=(-15, 28, 16))),
            merge(m("root", loc=(0.20, 0, -0.04)), m("chest", rot=(12, 24, 24)), m("arm_R", rot=(-28, 72, 20)), m("arm_L", rot=(16, -34, 24)), m("leg_L", rot=(0, -28, 0)), m("leg_R", rot=(0, 26, 0)), m("weapon", rot=(0, 36, 0))),
            merge(m("root", loc=(0.24, 0, -0.06)), m("chest", rot=(16, 28, 20)), m("arm_R", rot=(-18, 82, 16)), m("arm_L", rot=(12, -28, 18)), m("leg_L", rot=(0, -22, 0)), m("leg_R", rot=(0, 20, 0)), m("weapon", rot=(0, 48, 0))),
            merge(m("root", loc=(0.06, 0, 0.0)), m("chest", rot=(4, 8, 6)), m("arm_R", rot=(0, 16, -6)), m("arm_L", rot=(0, -8, 8))),
        ],
        "attack_magic": [
            merge(m("root", loc=(0, 0, 0.02)), m("chest", rot=(0, -8, 0)), m("head", rot=(0, -12, 0)), m("arm_L", rot=(22, 48, 26)), m("arm_R", rot=(-22, 48, -26))),
            merge(m("root", loc=(-0.04, 0, 0.08)), m("chest", rot=(0, -16, 0)), m("head", rot=(0, -22, 0)), m("arm_L", rot=(34, 72, 36)), m("arm_R", rot=(-34, 72, -36)), m("weapon", rot=(0, -18, 0))),
            merge(m("root", loc=(0.10, 0, 0.06)), m("chest", rot=(0, 10, 0)), m("head", rot=(0, -6, 0)), m("arm_L", rot=(16, 86, 22)), m("arm_R", rot=(-16, 86, -22)), m("weapon", rot=(0, 14, 0))),
            merge(m("root", loc=(0.02, 0, 0.0)), m("chest", rot=(0, 2, 0)), m("arm_L", rot=(8, 28, 10)), m("arm_R", rot=(-8, 28, -10))),
        ],
        "hit": [
            merge(m("root", loc=(-0.08, 0, 0.0)), m("chest", rot=(6, -14, -8)), m("head", rot=(10, -18, -10)), m("arm_L", rot=(-16, 12, 22)), m("arm_R", rot=(16, 12, -22))),
            merge(m("root", loc=(-0.20, 0, 0.02)), m("chest", rot=(12, -24, -14)), m("head", rot=(14, -26, -16)), m("arm_L", rot=(-26, 20, 32)), m("arm_R", rot=(26, 20, -32)), m("leg_L", rot=(0, -14, 0))),
            merge(m("root", loc=(-0.12, 0, 0.0)), m("chest", rot=(6, -12, -6)), m("head", rot=(6, -12, -8))),
            merge(m("root", loc=(-0.03, 0, 0.0)), m("chest", rot=(0, -4, 0))),
        ],
        "death": [
            merge(m("root", loc=(-0.06, 0, -0.04)), m("chest", rot=(8, 12, 0)), m("head", rot=(10, 20, -8)), m("arm_L", rot=(0, 14, 18)), m("arm_R", rot=(0, 14, -18))),
            merge(m("root", loc=(-0.14, 0, -0.34)), m("chest", rot=(22, 34, -8)), m("head", rot=(16, 36, -14)), m("leg_L", rot=(0, -48, 0)), m("leg_R", rot=(0, -48, 0)), m("arm_L", rot=(-18, 28, 30)), m("arm_R", rot=(18, 28, -30))),
            merge(m("root", loc=(-0.22, 0, -0.82)), m("chest", rot=(38, 66, -14)), m("head", rot=(22, 52, -18)), m("leg_L", rot=(0, -76, 0)), m("leg_R", rot=(0, -76, 0)), m("arm_L", rot=(-30, 48, 44)), m("arm_R", rot=(30, 48, -44))),
            merge(m("root", loc=(-0.28, 0, -1.12)), m("chest", rot=(52, 88, -18)), m("head", rot=(26, 68, -22)), m("leg_L", rot=(0, -86, 0)), m("leg_R", rot=(0, -86, 0)), m("arm_L", rot=(-40, 62, 56)), m("arm_R", rot=(40, 62, -56))),
        ],
    }


def setup_hd2d_lighting(scene: bpy.types.Scene, center: Vector, size_span: float, accent_hex: Optional[str] = None) -> None:
    """Create consistent 3-point HD-2D lighting rig (warm key upper-left-front, cool rim right-back, soft fill)."""
    key_data = bpy.data.lights.new("HD2D_KeyLight", "SUN")
    key_data.energy = 4.6
    key_data.color = hex_to_rgba("#ffe9c9")[:3]
    key_data.angle = math.radians(14.0)
    key_obj = bpy.data.objects.new("HD2D_KeyLight", key_data)
    scene.collection.objects.link(key_obj)
    key_obj.rotation_euler = Euler((math.radians(46), math.radians(-20), math.radians(-38)), "XYZ")

    rim_data = bpy.data.lights.new("HD2D_RimLight", "SUN")
    rim_data.energy = 3.2
    rim_data.color = hex_to_rgba("#82dcff")[:3]
    rim_data.angle = math.radians(10.0)
    rim_obj = bpy.data.objects.new("HD2D_RimLight", rim_data)
    scene.collection.objects.link(rim_obj)
    rim_obj.rotation_euler = Euler((math.radians(-42), math.radians(12), math.radians(135)), "XYZ")

    fill_data = bpy.data.lights.new("HD2D_FillLight", "AREA")
    fill_data.energy = 140.0 * (size_span ** 2)
    fill_data.size = size_span * 2.8
    fill_data.color = hex_to_rgba("#a4b8e2")[:3]
    fill_obj = bpy.data.objects.new("HD2D_FillLight", fill_data)
    scene.collection.objects.link(fill_obj)
    fill_obj.location = center + Vector((size_span * 1.8, -size_span * 3.0, size_span * 0.7))
    direction = (center - fill_obj.location).normalized()
    fill_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    if accent_hex:
        acc_data = bpy.data.lights.new("HD2D_AccentLight", "POINT")
        acc_data.energy = 36.0 * size_span
        acc_data.color = hex_to_rgba(accent_hex)[:3]
        acc_obj = bpy.data.objects.new("HD2D_AccentLight", acc_data)
        scene.collection.objects.link(acc_obj)
        acc_obj.location = center + Vector((size_span * 0.5, -size_span * 0.9, size_span * 0.35))


def compute_world_bounds_across_actions(
    rig: CreatureRig,
    poses_dict: Dict[str, List[dict]],
    exclude_death_from_scale: bool = True,
) -> Tuple[Vector, Vector]:
    """Compute union bounding box across animated poses."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    b_min = Vector((1e9, 1e9, 1e9))
    b_max = Vector((-1e9, -1e9, -1e9))

    for state_name, frame_list in poses_dict.items():
        if exclude_death_from_scale and state_name == "death":
            continue
        for fpose in frame_list:
            rig.apply_pose(fpose)
            depsgraph.update()
            for obj in rig.mesh_objects:
                eval_obj = obj.evaluated_get(depsgraph)
                mesh = eval_obj.to_mesh()
                mw = eval_obj.matrix_world
                for v in mesh.vertices:
                    wp = mw @ v.co
                    b_min.x = min(b_min.x, wp.x)
                    b_min.y = min(b_min.y, wp.y)
                    b_min.z = min(b_min.z, wp.z)
                    b_max.x = max(b_max.x, wp.x)
                    b_max.y = max(b_max.y, wp.y)
                    b_max.z = max(b_max.z, wp.z)
                eval_obj.to_mesh_clear()
    rig._reset_pose()
    return b_min, b_max


def setup_ortho_camera(
    scene: bpy.types.Scene,
    rig: CreatureRig,
    poses_dict: Dict[str, List[dict]],
    render_size: int,
    fill_ratio: float = 0.88,
) -> bpy.types.Object:
    """Mount fixed 3/4 right-facing orthographic camera computed from actual projected vertices across all live poses."""
    b_min, b_max = compute_world_bounds_across_actions(rig, poses_dict, exclude_death_from_scale=True)
    center = (b_min + b_max) * 0.5

    cam_data = bpy.data.cameras.new("HD2D_OrthoCam")
    cam_data.type = "ORTHO"
    cam_data.clip_start = 0.1
    cam_data.clip_end = 100.0
    cam_obj = bpy.data.objects.new("HD2D_OrthoCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    cam_dir_offset = Vector((0.36, -0.90, 0.25)).normalized()
    dist = 14.0
    cam_obj.location = center + cam_dir_offset * dist
    look_vec = (center - cam_obj.location).normalized()
    cam_obj.rotation_euler = look_vec.to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()

    cam_inv = cam_obj.matrix_world.inverted()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    xs, ys = [], []
    for state_name, frame_list in poses_dict.items():
        if state_name == "death":
            continue
        for fpose in frame_list:
            rig.apply_pose(fpose)
            depsgraph.update()
            for obj in rig.mesh_objects:
                eval_obj = obj.evaluated_get(depsgraph)
                mesh = eval_obj.to_mesh()
                mw = eval_obj.matrix_world
                for v in mesh.vertices:
                    lc = cam_inv @ (mw @ v.co)
                    xs.append(lc.x)
                    ys.append(lc.y)
                eval_obj.to_mesh_clear()
    rig._reset_pose()

    span_x = max(xs) - min(xs)
    span_y = max(ys) - min(ys)
    ortho_scale = max(span_x, span_y) / fill_ratio

    mid_cam_x = (max(xs) + min(xs)) * 0.5
    mid_cam_y = (max(ys) + min(ys)) * 0.5
    cam_right = cam_obj.matrix_world.to_3x3() @ Vector((1, 0, 0))
    cam_up = cam_obj.matrix_world.to_3x3() @ Vector((0, 1, 0))
    cam_obj.location += cam_right * mid_cam_x + cam_up * mid_cam_y

    cam_data.ortho_scale = ortho_scale
    scene.render.resolution_x = render_size
    scene.render.resolution_y = render_size
    return cam_obj


def export_and_render_creature(
    scene: bpy.types.Scene,
    rig: CreatureRig,
    mat_factory: MaterialFactory,
    actions_meta: Dict[str, Tuple[bpy.types.Action, List[float]]],
    out_dir_models: Path,
    temp_render_dir: Path,
    render_size: int = 256,
    accent_hex: Optional[str] = None,
    out_dir_blend: Optional[Path] = None,
) -> None:
    """Save .blend (in git/godot-ignored blend dir), export .glb with skeletal animations, and render 28 Beauty + 28 Emission frames."""
    out_dir_models.mkdir(parents=True, exist_ok=True)
    blend_dir = out_dir_blend if out_dir_blend is not None else out_dir_models
    blend_dir.mkdir(parents=True, exist_ok=True)
    temp_render_dir.mkdir(parents=True, exist_ok=True)

    # Extract pose dictionary from rigged actions by querying evaluated poses
    poses_bounds = {}
    for sname, (act, _) in actions_meta.items():
        rig.armature.animation_data.action = act
        flist = []
        for f in range(1, 5):
            scene.frame_set(f)
            bpy.context.view_layer.update()
            pmap = {}
            for pb in rig.armature.pose.bones:
                pmap[pb.name] = {
                    "rot": tuple(math.degrees(a) for a in pb.rotation_euler),
                    "loc": tuple(pb.location),
                    "scale": tuple(pb.scale),
                }
            flist.append(pmap)
        poses_bounds[sname] = flist

    rig._reset_pose()
    bpy.context.view_layer.update()

    cam_obj = setup_ortho_camera(scene, rig, poses_bounds, render_size=render_size, fill_ratio=0.91)
    b_min, b_max = compute_world_bounds_across_actions(rig, poses_bounds, exclude_death_from_scale=True)
    center = (b_min + b_max) * 0.5
    span = max(1.0, (b_max - b_min).length * 0.5)
    setup_hd2d_lighting(scene, center, span, accent_hex=accent_hex)

    # 1. Save .blend cleanly outside Godot res:// import scan
    blend_path = blend_dir / f"{rig.creature_id}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    # 2. Export .glb (apply modifiers for Godot 4.4.1 import, keep armature & NLA tracks)
    glb_path = out_dir_models / f"{rig.creature_id}.glb"
    bpy.ops.object.select_all(action="DESELECT")
    rig.armature.select_set(True)
    for o in rig.mesh_objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_animations=True,
        export_nla_strips=True,
        export_materials="EXPORT",
    )

    # 3. Render Beauty Pass (28 frames: row r 0..6, col c 0..3)
    state_order = ["idle", "move", "windup", "attack_phys", "attack_magic", "hit", "death"]
    for r_idx, state_name in enumerate(state_order):
        act, em_curve = actions_meta[state_name]
        rig.armature.animation_data.action = act
        for c_idx in range(4):
            scene.frame_set(c_idx + 1)
            mat_factory.set_emission_multiplier(em_curve[c_idx])
            bpy.context.view_layer.update()
            out_png = temp_render_dir / f"beauty_r{r_idx}_c{c_idx}.png"
            scene.render.filepath = str(out_png)
            bpy.ops.render.render(write_still=True)

    # 4. Render Pixel-Exact Emission Mask Pass (1 TAA sample is instant and sharp)
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 1
    saved_mats = mat_factory.prepare_emission_pass()
    saved_bg_strength = scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
    # Turn off scene lights temporarily so ONLY pure Emission shader contributes pixels
    light_energies = {}
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            light_energies[o.name] = o.data.energy
            o.data.energy = 0.0

    for r_idx, state_name in enumerate(state_order):
        act, em_curve = actions_meta[state_name]
        rig.armature.animation_data.action = act
        for c_idx in range(4):
            scene.frame_set(c_idx + 1)
            mat_factory.set_emission_multiplier(em_curve[c_idx])
            bpy.context.view_layer.update()
            out_png = temp_render_dir / f"emissive_r{r_idx}_c{c_idx}.png"
            scene.render.filepath = str(out_png)
            bpy.ops.render.render(write_still=True)

    # Restore lighting & materials in case caller inspects scene
    mat_factory.restore_beauty_pass(saved_mats)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = saved_bg_strength
    for lname, eng in light_energies.items():
        if lname in bpy.data.objects:
            bpy.data.objects[lname].data.energy = eng
    mat_factory.set_emission_multiplier(1.0)
