"""Build OBSERVADOR ABISSAL (Boss 001) — Dark World Master Boss Factory Pilot.

Profile: `tentacled_creature` (1 central eye + cavernous fanged maw + 10 independent eyestalks).
Produces:
- Editable Blender 5.3 source: assets/3d/enemies/observador/observador.blend (HD2D_ToonShader + 3 AOVs)
- Runtime Bestiary 3D PBR model: assets/models/enemies/observador/observador.glb
- Gate 1 Turnaround Contact Sheet (Front/Back/Left/Right + 3/4 Combat):
    tools/qa_screenshots/observador_gate1_turnaround.png

Run:
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --gpu-backend opengl \
      --python-exit-code 1 --python "tools/enemy_art_workbench/build_observador_boss.py"
"""

import math
import os
import shutil
import subprocess
import sys
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

WORKBENCH_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(WORKBENCH_DIR, "..", ".."))
sys.path.insert(0, WORKBENCH_DIR)

import hd2d_rig_kit as kit
import boss_rig_profiles as profiles

BODY_CENTER = Vector((0.0, 0.0, 2.75))
BODY_RADIUS = 1.14
TURNAROUND_TMP = os.path.join(ROOT, "tools", "enemy_art_workbench", "_tmp_aov", "_obs_turnaround")
TURNAROUND_OUT = os.path.join(ROOT, "tools", "qa_screenshots", "observador_gate1_turnaround.png")


def ensure_collection(name: str, parent: bpy.types.Collection | None = None) -> bpy.types.Collection:
    if name in bpy.data.collections:
        col = bpy.data.collections[name]
    else:
        col = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(col)
    return col


def move_to_collection(obj: bpy.types.Object, col: bpy.types.Collection) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def _noise_3d(p: Vector) -> float:
    return (
        0.48 * math.sin(p.x * 3.1 + p.z * 2.7) * math.cos(p.y * 2.9)
        + 0.32 * math.sin(p.y * 4.8 - p.x * 3.4) * math.sin(p.z * 4.2)
        + 0.20 * math.cos(p.z * 6.5 + p.y * 5.1)
    )


def build_sculpted_orb_body(mat_skin: bpy.types.Material, col: bpy.types.Collection) -> bpy.types.Object:
    """Create organic furrowed, plated beholder orb (no smooth sphere!)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=22, radius=BODY_RADIUS)

    eye_socket_dir = Vector((1.0, 0.0, 0.08)).normalized()
    mouth_socket_dir = Vector((0.86, 0.0, -0.50)).normalized()

    for v in bm.verts:
        n = v.co.normalized()
        # Slightly wider jowls and domed cranium
        scale_vec = Vector((0.96, 1.06, 1.04))
        p = Vector((v.co.x * scale_vec.x, v.co.y * scale_vec.y, v.co.z * scale_vec.z))

        # Carve orbital depression for huge central eye
        eye_dot = n.dot(eye_socket_dir)
        if eye_dot > 0.72:
            t_eye = (eye_dot - 0.72) / 0.28
            p -= n * (0.28 * t_eye)

        # Carve oral depression below eye
        mouth_dot = n.dot(mouth_socket_dir)
        if mouth_dot > 0.70 and n.z < 0.05:
            t_m = (mouth_dot - 0.70) / 0.30
            p -= n * (0.34 * t_m)

        # Organic skin folds, tubercles & ridges
        disp = 0.085 * _noise_3d(n * 2.4)
        # Longitudinal chitinous dorsal ribs
        if n.x < 0.45:
            disp += 0.045 * abs(math.sin(math.atan2(n.y, max(0.05, abs(n.x))) * 5.0))
        p += n * disp
        v.co = p + BODY_CENTER

    mesh = bpy.data.meshes.new("OBS_BodyMesh")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new("OBS_OrganicBody", mesh)
    col.objects.link(obj)
    obj.data.materials.append(mat_skin)
    return obj


def build_armor_crests_and_brow(mat_ridge: bpy.types.Material, col: bpy.types.Collection) -> list[bpy.types.Object]:
    """Curved organic supraorbital brow ridge, cheek plates, and sculpted carapace ridges (no boxy blocks)."""
    objs = []
    # Heavy furrowed supraorbital brow arch framing the central eye
    brow_rings = [
        ((0.92, -0.60, 3.24), 0.14, 0.12),
        ((1.06, -0.34, 3.48), 0.19, 0.14),
        ((1.12, 0.00, 3.58), 0.21, 0.15),
        ((1.06, 0.34, 3.48), 0.19, 0.14),
        ((0.92, 0.60, 3.24), 0.14, 0.12),
    ]
    objs.append(move_to_collection(kit.add_lofted_tube("OBS_BrowArch", brow_rings, 10, mat=mat_ridge), col))

    # Secondary upper cranial rib hugging the skull contour cleanly
    crest_rings = [
        ((-0.78, 0.0, 2.95), 0.38, 0.24),
        ((-0.62, 0.0, 3.55), 0.52, 0.26),
        ((-0.12, 0.0, 3.88), 0.64, 0.24),
        ((0.46, 0.0, 3.74), 0.56, 0.20),
        ((0.92, 0.0, 3.48), 0.34, 0.14),
    ]
    objs.append(move_to_collection(kit.add_lofted_tube("OBS_CranialCarapace", crest_rings, 12, mat=mat_ridge), col))

    # Lateral organic cheek & temple folds hugging the sphere
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        fold_rings = [
            ((-0.45, 0.92 * sgn, 3.10), 0.22, 0.16),
            ((0.12, 1.10 * sgn, 2.96), 0.28, 0.18),
            ((0.68, 0.88 * sgn, 2.62), 0.22, 0.16),
            ((0.92, 0.52 * sgn, 2.38), 0.15, 0.12),
        ]
        objs.append(move_to_collection(kit.add_lofted_tube(f"OBS_CheekFold{sname}", fold_rings, 10, mat=mat_ridge), col))

    # Curved armored dorsal scales hugging rear curvature
    for idx, (z_c, rad_xy, rad_z) in enumerate(((3.32, 0.88, 0.42), (2.78, 0.96, 0.44), (2.24, 0.84, 0.38))):
        scale_dome = kit.add_dome_or_orb(
            f"OBS_DorsalCarapace_{idx}",
            (-0.42, 0.0, z_c),
            (0.66, rad_xy, rad_z),
            segments=14, rings=8, mat=mat_ridge,
        )
        objs.append(move_to_collection(scale_dome, col))

    return objs


def build_central_eye(arm_obj: bpy.types.Object, mats: dict, col: bpy.types.Collection) -> list[bpy.types.Object]:
    """Central colossal eye: sclera + luminous amber iris + original Dark World fractured vertical slit pupil + upper/lower eyelids."""
    eye_center = Vector((0.88, 0.0, 2.92))
    eye_r = 0.56  # Diameter 1.12m (~22.4px at 0.05m/px!)
    objs = []

    # 1. Sclera Sphere (bound to EYE_MAIN)
    sclera = kit.add_dome_or_orb("OBS_MainEyeSclera", tuple(eye_center), (eye_r, eye_r * 1.06, eye_r), 20, 14, mat=mats["sclera"])
    move_to_collection(sclera, col)
    kit.bind_to_bone(sclera, arm_obj, "EYE_MAIN")
    objs.append(sclera)

    # 2. Luminous Golden-Amber Iris (proud dome on front of sclera)
    iris = kit.add_dome_or_orb(
        "OBS_MainEyeIris",
        tuple(eye_center + Vector((eye_r * 0.44, 0.0, 0.0))),
        (eye_r * 0.62, eye_r * 0.66, eye_r * 0.66),
        20, 12, mat=mats["iris_glow"]
    )
    move_to_collection(iris, col)
    kit.bind_to_bone(iris, arm_obj, "EYE_MAIN")
    objs.append(iris)

    # 3. Inner Radiant Corona Ring (subtle concentric glow emphasis)
    corona = kit.add_torus_ring(
        "OBS_MainEyeCorona",
        tuple(eye_center + Vector((eye_r * 0.90, 0.0, 0.0))),
        eye_r * 0.36, 0.045, rot_deg=(0.0, 90.0, 0.0), major_seg=18, minor_seg=6, mat=mats["iris_bright"]
    )
    move_to_collection(corona, col)
    kit.bind_to_bone(corona, arm_obj, "EYE_MAIN")
    objs.append(corona)

    # 4. Original Dark World Vertical Fractured Abyssal Slit Pupil (3 jagged shards = original abyssal rune motif)
    slit_main = kit.add_beveled_armor_plate(
        "OBS_MainEyePupilCenter",
        tuple(eye_center + Vector((eye_r * 0.98, 0.0, 0.0))),
        (0.10, 0.11, eye_r * 0.68), 0.015, rot_deg=(0, 0, 0), taper_top_x=0.75, taper_top_y=0.45, mat=mats["pupil"]
    )
    move_to_collection(slit_main, col)
    kit.bind_to_bone(slit_main, arm_obj, "EYE_MAIN")
    objs.append(slit_main)

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        barb = kit.add_spike_or_claw(
            f"OBS_MainEyePupilBarb{sname}",
            tuple(eye_center + Vector((eye_r * 0.97, 0.04 * sgn, 0.04))),
            (-0.02, 0.14 * sgn, 0.14), radius=0.045, segments=6, mat=mats["pupil"]
        )
        move_to_collection(barb, col)
        kit.bind_to_bone(barb, arm_obj, "EYE_MAIN")
        objs.append(barb)

    # 5. Articulated Heavy Upper & Lower Eyelids (sculpted higher so huge golden iris pops!)
    lid_u = kit.add_dome_or_orb(
        "OBS_MainEyelidUpper",
        tuple(eye_center + Vector((0.02, 0.0, 0.14))),
        (eye_r * 1.12, eye_r * 1.15, eye_r * 0.92),
        18, 10, hemi_z_cut=0.28, mat=mats["skin"]
    )
    move_to_collection(lid_u, col)
    kit.bind_to_bone(lid_u, arm_obj, "EYELID_MAIN_U")
    objs.append(lid_u)

    lid_l = kit.add_dome_or_orb(
        "OBS_MainEyelidLower",
        tuple(eye_center + Vector((0.02, 0.0, -0.14))),
        (eye_r * 1.10, eye_r * 1.12, eye_r * 0.48),
        16, 8, hemi_z_cut=-0.95, mat=mats["skin"]
    )
    move_to_collection(lid_l, col)
    kit.bind_to_bone(lid_l, arm_obj, "EYELID_MAIN_L")
    objs.append(lid_l)

    return objs


def build_cavernous_maw(arm_obj: bpy.types.Object, mats: dict, col: bpy.types.Collection) -> list[bpy.types.Object]:
    """Deep oral cavity, sculpted gums, and 16 chunky staggered ivory fangs (readable at 128x128)."""
    objs = []

    # Deep violet-black interior cavern backing (bound to BODY_CORE)
    cavern = kit.add_dome_or_orb("OBS_OralCavern", (0.70, 0.0, 2.02), (0.48, 0.68, 0.44), 14, 10, mat=mats["maw_dark"])
    move_to_collection(cavern, col)
    kit.bind_to_bone(cavern, arm_obj, "BODY_CORE")
    objs.append(cavern)

    # Upper Gum Arc + 8 staggered Upper Fangs (bound to JAW_UPPER)
    ugum_rings = []
    for k in range(9):
        t = (k / 8.0) * 2.0 - 1.0
        ang = t * math.radians(52.0)
        px = 0.72 + math.cos(ang) * 0.44
        py = math.sin(ang) * 0.68
        pz = 2.18 + (t ** 2) * 0.14
        ugum_rings.append(((px, py, pz), 0.13, 0.11))
    ugum = kit.add_lofted_tube("OBS_UpperGum", ugum_rings, 8, mat=mats["gums"], smooth=True)
    move_to_collection(ugum, col)
    kit.bind_to_bone(ugum, arm_obj, "JAW_UPPER")
    objs.append(ugum)

    upper_angles = [-44, -31, -19, -7, 7, 19, 31, 44]
    for i, deg in enumerate(upper_angles):
        ang = math.radians(deg)
        t = abs(deg) / 48.0
        fx = 0.74 + math.cos(ang) * 0.43
        fy = math.sin(ang) * 0.66
        fz = 2.16 + (t ** 2) * 0.12
        fang_len = 0.28 if i in (1, 3, 4, 6) else 0.22
        fang_rad = 0.068 if i in (1, 3, 4, 6) else 0.056
        fang = kit.add_spike_or_claw(
            f"OBS_UpperFang_{i:02d}",
            (fx, fy, fz),
            (0.05, -math.sin(ang) * 0.04, -fang_len),
            radius=fang_rad,
            segments=6,
            curve_mid=(0.03, 0.0, -fang_len * 0.15),
            mat=mats["fang"],
        )
        move_to_collection(fang, col)
        kit.bind_to_bone(fang, arm_obj, "JAW_UPPER")
        objs.append(fang)

    # Lower Jaw Curved Organic Chin Ridge + Gum Arc + 8 staggered Lower Fangs (bound to JAW_LOWER)
    chin_rings = []
    for k in range(7):
        t = (k / 6.0) * 2.0 - 1.0
        ang = t * math.radians(54.0)
        cx = 0.62 + math.cos(ang) * 0.46
        cy = math.sin(ang) * 0.72
        cz = 1.68 + (t ** 2) * 0.24
        rad = 0.22 - (t ** 2) * 0.08
        chin_rings.append(((cx, cy, cz), rad, rad * 0.85))
    chin = kit.add_lofted_tube("OBS_LowerJawSkin", chin_rings, 10, mat=mats["skin"], smooth=True)
    move_to_collection(chin, col)
    kit.bind_to_bone(chin, arm_obj, "JAW_LOWER")
    objs.append(chin)

    lgum_rings = []
    for k in range(9):
        t = (k / 8.0) * 2.0 - 1.0
        ang = t * math.radians(50.0)
        px = 0.70 + math.cos(ang) * 0.42
        py = math.sin(ang) * 0.64
        pz = 1.84 + (t ** 2) * 0.18
        lgum_rings.append(((px, py, pz), 0.12, 0.10))
    lgum = kit.add_lofted_tube("OBS_LowerGum", lgum_rings, 8, mat=mats["gums"], smooth=True)
    move_to_collection(lgum, col)
    kit.bind_to_bone(lgum, arm_obj, "JAW_LOWER")
    objs.append(lgum)

    lower_angles = [-40, -26, -13, -3, 5, 16, 28, 42]
    for i, deg in enumerate(lower_angles):
        ang = math.radians(deg)
        t = abs(deg) / 48.0
        fx = 0.72 + math.cos(ang) * 0.41
        fy = math.sin(ang) * 0.62
        fz = 1.84 + (t ** 2) * 0.16
        fang_len = 0.27 if i in (1, 5) else 0.21
        fang_rad = 0.066 if i in (1, 5) else 0.055
        fang = kit.add_spike_or_claw(
            f"OBS_LowerFang_{i:02d}",
            (fx, fy, fz),
            (0.05, -math.sin(ang) * 0.04, fang_len),
            radius=fang_rad,
            segments=6,
            curve_mid=(0.03, 0.0, fang_len * 0.15),
            mat=mats["fang"],
        )
        move_to_collection(fang, col)
        kit.bind_to_bone(fang, arm_obj, "JAW_LOWER")
        objs.append(fang)

    return objs


def get_observador_stalk_specs() -> list[dict]:
    """EXACTLY 10 independent organic eyestalks fanned asymmetrically with zero central-eye occlusion."""
    return [
        # Left Fan (+Y) — 5 independent stalks
        {
            "tag": "T01",
            "ctrl_pts": [(0.05, 0.48, 3.62), (0.02, 0.68, 4.10), (0.18, 0.88, 4.48), (0.32, 0.96, 4.82)],
            "gaze_default": (2.2, 1.35, 4.75),
            "r_base": 0.23, "r_mid": 0.165, "r_tip": 0.15, "eye_radius": 0.195,
        },
        {
            "tag": "T03",
            "ctrl_pts": [(-0.08, 0.86, 3.28), (-0.12, 1.28, 3.72), (0.04, 1.62, 4.00), (0.28, 1.88, 4.18)],
            "gaze_default": (2.3, 2.35, 3.90),
            "r_base": 0.23, "r_mid": 0.165, "r_tip": 0.15, "eye_radius": 0.190,
        },
        {
            "tag": "T05",
            "ctrl_pts": [(-0.10, 0.98, 2.82), (-0.15, 1.54, 2.98), (0.08, 2.02, 3.06), (0.36, 2.30, 3.12)],
            "gaze_default": (2.5, 2.55, 2.95),
            "r_base": 0.24, "r_mid": 0.170, "r_tip": 0.15, "eye_radius": 0.195,
        },
        {
            "tag": "T07",
            "ctrl_pts": [(-0.05, 0.88, 2.26), (0.04, 1.40, 2.08), (0.22, 1.78, 1.98), (0.46, 1.96, 2.06)],
            "gaze_default": (2.5, 2.15, 1.95),
            "r_base": 0.22, "r_mid": 0.160, "r_tip": 0.145, "eye_radius": 0.185,
        },
        {
            "tag": "T09",
            "ctrl_pts": [(0.08, 0.56, 1.86), (0.14, 0.82, 1.44), (0.34, 0.96, 1.18), (0.60, 0.96, 1.14)],
            "gaze_default": (2.5, 1.05, 1.25),
            "r_base": 0.22, "r_mid": 0.160, "r_tip": 0.145, "eye_radius": 0.185,
        },
        # Right Fan (-Y) — 5 independent stalks (staggered heights/depths for organic asymmetry)
        {
            "tag": "T02",
            "ctrl_pts": [(-0.02, -0.50, 3.58), (-0.10, -0.76, 4.08), (0.06, -0.96, 4.44), (0.28, -1.04, 4.72)],
            "gaze_default": (2.3, -1.35, 4.50),
            "r_base": 0.23, "r_mid": 0.165, "r_tip": 0.15, "eye_radius": 0.195,
        },
        {
            "tag": "T04",
            "ctrl_pts": [(-0.14, -0.84, 3.24), (-0.22, -1.34, 3.64), (-0.08, -1.78, 3.92), (0.22, -2.06, 4.08)],
            "gaze_default": (2.4, -2.40, 3.85),
            "r_base": 0.23, "r_mid": 0.165, "r_tip": 0.15, "eye_radius": 0.190,
        },
        {
            "tag": "T06",
            "ctrl_pts": [(-0.08, -0.98, 2.86), (-0.22, -1.58, 3.06), (-0.12, -2.06, 3.24), (0.14, -2.32, 3.38)],
            "gaze_default": (2.3, -2.65, 3.15),
            "r_base": 0.22, "r_mid": 0.160, "r_tip": 0.145, "eye_radius": 0.190,
        },
        {
            "tag": "T08",
            "ctrl_pts": [(-0.10, -0.92, 2.34), (-0.18, -1.56, 2.20), (0.04, -2.08, 2.12), (0.34, -2.32, 2.22)],
            "gaze_default": (2.5, -2.55, 2.10),
            "r_base": 0.23, "r_mid": 0.165, "r_tip": 0.15, "eye_radius": 0.190,
        },
        {
            "tag": "T10",
            "ctrl_pts": [(0.06, -0.52, 1.84), (0.16, -0.84, 1.48), (0.38, -1.04, 1.28), (0.64, -1.06, 1.26)],
            "gaze_default": (2.5, -1.15, 1.35),
            "r_base": 0.22, "r_mid": 0.160, "r_tip": 0.145, "eye_radius": 0.185,
        },
    ]


def render_turnaround_sheet(arm_obj: bpy.types.Object, col_cams: bpy.types.Collection) -> None:
    """Gate 1: Render 4 orthogonal views + Official 3/4 Combat View and assemble contact sheet."""
    if os.path.exists(TURNAROUND_TMP):
        shutil.rmtree(TURNAROUND_TMP)
    os.makedirs(TURNAROUND_TMP, exist_ok=True)
    os.makedirs(os.path.dirname(TURNAROUND_OUT), exist_ok=True)

    scene = bpy.context.scene
    scene.frame_set(1)
    orig_cam = scene.camera
    orig_res_x, orig_res_y = scene.render.resolution_x, scene.render.resolution_y

    # Temporarily route Compositor File Output into turnaround dir
    comp = scene.compositing_node_group
    fo = next(n for n in comp.nodes if n.bl_idname == "CompositorNodeOutputFile")
    orig_fo_dir = fo.directory
    fo.directory = TURNAROUND_TMP + os.sep
    scene.render.resolution_x = 384
    scene.render.resolution_y = 384

    # World space center of Observador
    center_w = Vector((0.0, 0.0, 2.85))
    az_arm = math.radians(-72.0)

    def make_view_cam(name: str, yaw_offset_deg: float, elev_deg: float = 90.0) -> bpy.types.Object:
        cam_d = bpy.data.cameras.new(name)
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = 5.8
        cam_d.clip_start = 0.1
        cam_d.clip_end = 100.0
        cam_o = bpy.data.objects.new(name, cam_d)
        col_cams.objects.link(cam_o)
        # Camera looks from angle toward center_w
        # When yaw_offset_deg = 0, camera looks squarely at creature front (+X local -> az_arm)
        look_az = az_arm + math.radians(180.0 + yaw_offset_deg)
        # Compute look direction in XY + slight elevation
        pitch_rad = math.radians(elev_deg)
        rot = Euler((pitch_rad, 0.0, look_az - math.radians(90.0)), "XYZ")
        cam_o.rotation_euler = rot
        fwd = (rot.to_matrix() @ Vector((0.0, 0.0, -1.0))).normalized()
        cam_o.location = center_w - fwd * 14.0
        return cam_o

    # Wait: verify Front camera looks squarely at +X local (`az_arm` direction)!
    # At Euler((90 deg, 0, rot_z)), look_dir = Rz(rot_z) @ Rx(90) @ (0,0,-1) = Rz(rot_z) @ (0, +1, 0) = (-sin(rot_z), cos(rot_z), 0).
    # We want look_dir = -(cos(az_arm), sin(az_arm), 0) = (-cos(az_arm), -sin(az_arm), 0) for FRONT view!
    # (-sin(rot_z), cos(rot_z)) == (-cos(a), -sin(a)) => rot_z = 90 + a (in degrees: 90 + (-72) + offset)!
    views = []
    for label, yaw_deg in (("front", 0.0), ("right", -90.0), ("back", 180.0), ("left", 90.0)):
        cam_d = bpy.data.cameras.new(f"TurnCam_{label}")
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = 5.8
        cam_o = bpy.data.objects.new(f"TurnCam_{label}", cam_d)
        col_cams.objects.link(cam_o)
        rot = Euler((math.radians(90.0), 0.0, math.radians(-72.0 + 90.0 + yaw_deg)), "XYZ")
        cam_o.rotation_euler = rot
        fwd = (rot.to_matrix() @ Vector((0.0, 0.0, -1.0))).normalized()
        cam_o.location = center_w - fwd * 14.0
        views.append((label, cam_o))

    views.append(("combat34", orig_cam))

    rendered_paths = {}
    for label, cam_o in views:
        scene.camera = cam_o
        scene.render.filepath = os.path.join(TURNAROUND_TMP, f"raw_{label}.png")
        bpy.ops.render.render(write_still=False)
        albedo_p = os.path.join(TURNAROUND_TMP, "albedo.png")
        if not os.path.isfile(albedo_p):
            albedo_p = os.path.join(TURNAROUND_TMP, "albedo0001.png")
        dst_p = os.path.join(TURNAROUND_TMP, f"view_{label}.png")
        shutil.copy2(albedo_p, dst_p)
        rendered_paths[label] = dst_p

    # Restore studio settings before saving .blend
    scene.camera = orig_cam
    scene.render.resolution_x = orig_res_x
    scene.render.resolution_y = orig_res_y
    fo.directory = orig_fo_dir
    scene.render.filepath = "//_tmp_render/frame_"

    # Compose 5-panel labeled turnaround contact sheet via system Python + Pillow
    py_script = f"""
import os
from PIL import Image, ImageDraw
panels = {[(k, rendered_paths[k]) for k in ("front", "back", "left", "right", "combat34")]}
cw, ch = 384, 384
sheet = Image.new("RGBA", (cw * 5, ch + 36), (14, 18, 28, 255))
draw = ImageDraw.Draw(sheet)
titles = {{"front": "1. FRENTE", "back": "2. COSTAS", "left": "3. ESQUERDA", "right": "4. DIREITA", "combat34": "5. COMBATE 3/4 (72/-22)"}}
for i, (k, p) in enumerate(panels):
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", (cw, ch), (20, 25, 38, 255))
    bg.alpha_composite(im)
    sheet.paste(bg, (i * cw, 36))
    draw.text((i * cw + 12, 10), titles[k], fill=(245, 208, 97, 255))
sheet.save({TURNAROUND_OUT!r})
print("TURNAROUND_SAVED:", {TURNAROUND_OUT!r})
"""
    res = subprocess.run(["python", "-c", py_script], check=False)
    shutil.rmtree(TURNAROUND_TMP, ignore_errors=True)
    if res.returncode != 0:
        raise RuntimeError("Failed assembling turnaround contact sheet")


def convert_materials_to_gltf_pbr(mat_defs: dict[str, dict]) -> None:
    """In-memory swap to Principled BSDF for rich Bestiary 3D GLB shading (NEVER saved over .blend!)."""
    for mat_name, spec in mat_defs.items():
        mat = bpy.data.materials.get(mat_name)
        if not mat or not mat.use_nodes:
            continue
        nt = mat.node_tree
        nt.nodes.clear()
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = kit.hex_to_linear_rgba(spec["base"])
        bsdf.inputs["Roughness"].default_value = spec.get("roughness", 0.68)
        if spec.get("emissive"):
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = kit.hex_to_linear_rgba(spec["emissive"])
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = spec.get("em_strength", 2.2)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])


def build_observador() -> None:
    # Boss camera lock: 128x128 * 0.05 = 6.4m ortho, foot margin 4px
    scene = kit.open_studio_template(is_boss=True, x_offset=0.04, foot_margin_px=4.0)

    col_studio = ensure_collection("00_STUDIO")
    col_body = ensure_collection("01_BODY")
    col_eye = ensure_collection("02_MAIN_EYE")
    col_mouth = ensure_collection("03_MOUTH")
    col_tent = ensure_collection("04_TENTACLES")
    col_rig = ensure_collection("05_RIG")
    col_cams = ensure_collection("90_TURNAROUND_CAMERAS")

    for obj in list(scene.collection.objects):
        move_to_collection(obj, col_studio)

    mat_defs = {
        "OBS_Skin": {"deep": "#261321", "mid": "#582634", "base": "#8c3d3b", "hi": "#c97b52", "rim": "#8fb6e8", "rim_s": 0.38, "roughness": 0.76},
        "OBS_Ridge": {"deep": "#20101e", "mid": "#49202e", "base": "#753335", "hi": "#b26748", "rim": "#8fb6e8", "rim_s": 0.34, "roughness": 0.62},
        "OBS_MawDark": {"deep": "#150a16", "mid": "#210e22", "base": "#2e122e", "hi": "#421a3e", "rim": "#421a3e", "rim_s": 0.0, "roughness": 0.90},
        "OBS_Gums": {"deep": "#1b0d1b", "mid": "#3a1829", "base": "#632638", "hi": "#8a3b4c", "rim": "#c27c92", "rim_s": 0.25, "roughness": 0.45},
        "OBS_Sclera": {"deep": "#4e444f", "mid": "#8c7f7c", "base": "#cbc0b0", "hi": "#eee6d4", "rim": "#fff4dc", "rim_s": 0.30, "roughness": 0.14},
        "OBS_Fang": {"deep": "#54474a", "mid": "#968578", "base": "#d4c3aa", "hi": "#f2e7d0", "rim": "#fff4dc", "rim_s": 0.28, "roughness": 0.36},
        "OBS_IrisGlow": {"deep": "#7a3410", "mid": "#c46818", "base": "#f2a628", "hi": "#ffd85c", "rim": "#ffe89a", "rim_s": 0.25, "emissive": "#f0a42a", "em_strength": 2.4, "roughness": 0.20},
        "OBS_IrisBright": {"deep": "#a84a12", "mid": "#e8881e", "base": "#ffc63e", "hi": "#fff08e", "rim": "#fff4c0", "rim_s": 0.20, "emissive": "#ffca45", "em_strength": 2.8, "roughness": 0.15},
        "OBS_Pupil": {"deep": "#160a18", "mid": "#1f0d22", "base": "#2b122d", "hi": "#3d1a3f", "rim": "#4a224d", "rim_s": 0.08, "roughness": 0.08},
        "OBS_ArcaneFlare": {"deep": "#7d28b8", "mid": "#c846ff", "base": "#ff9e38", "hi": "#ffe694", "rim": "#ffffff", "rim_s": 0.30, "emissive": "#ffaa3b", "em_strength": 3.0, "roughness": 0.10},
    }

    mats = {
        "skin": kit.make_toon_mat("OBS_Skin", mat_defs["OBS_Skin"]["deep"], mat_defs["OBS_Skin"]["mid"], mat_defs["OBS_Skin"]["base"], mat_defs["OBS_Skin"]["hi"], mat_defs["OBS_Skin"]["rim"], mat_defs["OBS_Skin"]["rim_s"]),
        "ridge": kit.make_toon_mat("OBS_Ridge", mat_defs["OBS_Ridge"]["deep"], mat_defs["OBS_Ridge"]["mid"], mat_defs["OBS_Ridge"]["base"], mat_defs["OBS_Ridge"]["hi"], mat_defs["OBS_Ridge"]["rim"], mat_defs["OBS_Ridge"]["rim_s"]),
        "maw_dark": kit.make_toon_mat("OBS_MawDark", mat_defs["OBS_MawDark"]["deep"], mat_defs["OBS_MawDark"]["mid"], mat_defs["OBS_MawDark"]["base"], mat_defs["OBS_MawDark"]["hi"], mat_defs["OBS_MawDark"]["rim"], 0.0),
        "gums": kit.make_toon_mat("OBS_Gums", mat_defs["OBS_Gums"]["deep"], mat_defs["OBS_Gums"]["mid"], mat_defs["OBS_Gums"]["base"], mat_defs["OBS_Gums"]["hi"], mat_defs["OBS_Gums"]["rim"], 0.25),
        "sclera": kit.make_toon_mat("OBS_Sclera", mat_defs["OBS_Sclera"]["deep"], mat_defs["OBS_Sclera"]["mid"], mat_defs["OBS_Sclera"]["base"], mat_defs["OBS_Sclera"]["hi"], mat_defs["OBS_Sclera"]["rim"], 0.30),
        "fang": kit.make_toon_mat("OBS_Fang", mat_defs["OBS_Fang"]["deep"], mat_defs["OBS_Fang"]["mid"], mat_defs["OBS_Fang"]["base"], mat_defs["OBS_Fang"]["hi"], mat_defs["OBS_Fang"]["rim"], 0.28),
        "iris_glow": kit.make_toon_mat("OBS_IrisGlow", mat_defs["OBS_IrisGlow"]["deep"], mat_defs["OBS_IrisGlow"]["mid"], mat_defs["OBS_IrisGlow"]["base"], mat_defs["OBS_IrisGlow"]["hi"], mat_defs["OBS_IrisGlow"]["rim"], 0.25, emissive_hex=mat_defs["OBS_IrisGlow"]["emissive"]),
        "iris_bright": kit.make_toon_mat("OBS_IrisBright", mat_defs["OBS_IrisBright"]["deep"], mat_defs["OBS_IrisBright"]["mid"], mat_defs["OBS_IrisBright"]["base"], mat_defs["OBS_IrisBright"]["hi"], mat_defs["OBS_IrisBright"]["rim"], 0.20, emissive_hex=mat_defs["OBS_IrisBright"]["emissive"]),
        "pupil": kit.make_toon_mat("OBS_Pupil", mat_defs["OBS_Pupil"]["deep"], mat_defs["OBS_Pupil"]["mid"], mat_defs["OBS_Pupil"]["base"], mat_defs["OBS_Pupil"]["hi"], mat_defs["OBS_Pupil"]["rim"], 0.08),
        "flare": kit.make_toon_mat("OBS_ArcaneFlare", mat_defs["OBS_ArcaneFlare"]["deep"], mat_defs["OBS_ArcaneFlare"]["mid"], mat_defs["OBS_ArcaneFlare"]["base"], mat_defs["OBS_ArcaneFlare"]["hi"], mat_defs["OBS_ArcaneFlare"]["rim"], 0.30, emissive_hex=mat_defs["OBS_ArcaneFlare"]["emissive"]),
    }

    # Rotate -72° so giant central eye + grinning fang maw read 3/4 front-right toward heroes!
    arm = kit.create_armature("ObservadorBoss", rot_z_deg=-72.0)
    move_to_collection(arm, col_rig)

    kit.add_bones(arm, [
        ("ROOT", None, (0.0, 0.0, 0.0), (0.0, 0.0, 0.70)),
        ("BODY_FLOAT", "ROOT", (0.0, 0.0, 1.40), (0.0, 0.0, 2.75)),
        ("BODY_CORE", "BODY_FLOAT", (0.0, 0.0, 2.75), (0.0, 0.0, 3.85)),
        ("MAIN_EYE_GAZE", "ROOT", (3.20, 0.0, 2.88), (3.20, 0.0, 3.25)),
        ("EYE_MAIN", "BODY_CORE", (0.88, 0.0, 2.92), (1.42, 0.0, 2.92)),
        ("EYELID_MAIN_U", "BODY_CORE", (0.86, 0.0, 3.04), (1.36, 0.0, 3.04)),
        ("EYELID_MAIN_L", "BODY_CORE", (0.86, 0.0, 2.78), (1.36, 0.0, 2.78)),
        ("JAW_UPPER", "BODY_CORE", (0.45, 0.0, 2.25), (1.15, 0.0, 2.25)),
        ("JAW_LOWER", "BODY_CORE", (0.38, 0.0, 1.92), (1.10, 0.0, 1.80)),
    ])

    # Align central eye / eyelid / jaw rolls (+Z up) and add Damped Track gaze on EYE_MAIN
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for bname in ("EYE_MAIN", "EYELID_MAIN_U", "EYELID_MAIN_L", "JAW_UPPER", "JAW_LOWER"):
        arm.data.edit_bones[bname].align_roll(Vector((0.0, 0.0, 1.0)))
    bpy.ops.object.mode_set(mode="POSE")
    con_main = arm.pose.bones["EYE_MAIN"].constraints.new("DAMPED_TRACK")
    con_main.name = "MainEyeGazeTrack"
    con_main.target = arm
    con_main.subtarget = "MAIN_EYE_GAZE"
    con_main.track_axis = "TRACK_Y"
    bpy.ops.object.mode_set(mode="OBJECT")

    # Build Body + Carapace + Central Eye + Cavernous Maw
    body_obj = build_sculpted_orb_body(mats["skin"], col_body)
    kit.bind_to_bone(body_obj, arm, "BODY_CORE")
    for plate_obj in build_armor_crests_and_brow(mats["ridge"], col_body):
        kit.bind_to_bone(plate_obj, arm, "BODY_CORE")

    build_central_eye(arm, mats, col_eye)
    build_cavernous_maw(arm, mats, col_mouth)

    # Build 10 Independent Eyestalks via Boss Factory Profile `tentacled_creature`
    stalk_specs = get_observador_stalk_specs()
    assert len(stalk_specs) == 10, f"Expected exactly 10 eyestalks, got {len(stalk_specs)}"
    tent_info = profiles.build_tentacle_crown(arm, "BODY_CORE", stalk_specs, mats, collection=col_tent)

    # Emissive Arcane Convergence Flare Meshes (ONLY active during Windup & Attack Magic frames!)
    beam_cone = kit.add_spike_or_claw(
        "OBS_OcularBeamFlare", (1.52, 0.0, 2.92), (1.42, 0.0, -0.08), radius=0.30, segments=10, mat=mats["flare"]
    )
    move_to_collection(beam_cone, col_eye)
    kit.bind_to_bone(beam_cone, arm, "BODY_CORE")

    charge_ring = kit.add_torus_ring(
        "OBS_OcularChargeRing", (1.58, 0.0, 2.92), 0.56, 0.065, rot_deg=(0, 90, 0), major_seg=20, minor_seg=6, mat=mats["flare"]
    )
    move_to_collection(charge_ring, col_eye)
    kit.bind_to_bone(charge_ring, arm, "BODY_CORE")

    slash_arc = kit.add_crescent_arc(
        "OBS_TentacleLashArcFX", radius_outer=1.95, radius_inner=1.35, arc_deg_start=-48, arc_deg_end=52,
        thickness=0.09, center=(2.02, -0.10, 2.55), rot_deg=(12, 0, -8), mat=mats["flare"]
    )
    move_to_collection(slash_arc, col_tent)
    kit.bind_to_bone(slash_arc, arm, "ROOT")

    # Build 28 stepped keyframes across 7 animation states (4 frames per state)
    states = ["idle", "move", "windup", "attack_phys", "attack_magic", "hit", "death"]
    poses: dict[int, dict[str, dict]] = {}

    for row_idx, st_name in enumerate(states):
        for col_idx in range(4):
            frame = row_idx * 4 + col_idx + 1
            fdict: dict[str, dict] = {}

            if st_name == "idle":
                bob_z = [0.0, 0.14, 0.22, 0.08][col_idx]
                fdict["BODY_FLOAT"] = {"loc": (0.0, 0.0, bob_z)}
                fdict["BODY_CORE"] = {"rot": (0.0, [-2.5, 0.0, 2.5, 0.0][col_idx], [-3.0, 0.0, 3.0, 0.0][col_idx])}
                fdict["MAIN_EYE_GAZE"] = {"loc": (0.0, [-0.35, 0.0, 0.40, 0.10][col_idx], [0.0, 0.22, -0.15, 0.05][col_idx])}
                fdict["EYELID_MAIN_U"] = {"rot": (22.0 if col_idx != 2 else -18.0, 0.0, 0.0)}
                fdict["EYELID_MAIN_L"] = {"rot": (-6.0, 0.0, 0.0)}
                fdict["JAW_LOWER"] = {"rot": ([4.0, 10.0, 14.0, 6.0][col_idx], 0.0, 0.0)}

            elif st_name == "move":
                glide_x = [0.0, 0.24, 0.36, 0.14][col_idx]
                glide_z = [0.06, 0.20, 0.10, -0.04][col_idx]
                fdict["BODY_FLOAT"] = {"loc": (glide_x, 0.0, glide_z)}
                fdict["BODY_CORE"] = {"rot": (-12.0, 4.0 * math.sin(col_idx), 0.0)}
                fdict["MAIN_EYE_GAZE"] = {"loc": (0.4, 0.0, -0.10)}
                fdict["EYELID_MAIN_U"] = {"rot": (16.0, 0.0, 0.0)}
                fdict["JAW_LOWER"] = {"rot": (12.0, 0.0, 0.0)}

            elif st_name == "windup":
                pull = [-0.14, -0.26, -0.32, -0.22][col_idx]
                fdict["BODY_FLOAT"] = {"loc": (pull, 0.0, [0.10, 0.24, 0.34, 0.28][col_idx])}
                fdict["BODY_CORE"] = {"rot": (10.0, 0.0, -4.0 * col_idx)}
                fdict["MAIN_EYE_GAZE"] = {"loc": (0.6, 0.0, -0.15)}
                fdict["EYELID_MAIN_U"] = {"rot": (24.0, 0.0, 0.0)}
                fdict["JAW_LOWER"] = {"rot": (26.0 + 4.0 * col_idx, 0.0, 0.0)}

            elif st_name == "attack_phys":
                lung_x = [-0.18, 0.48, 0.34, 0.06][col_idx]
                bite_rot = [28.0, 6.0, 18.0, 8.0][col_idx]
                fdict["BODY_FLOAT"] = {"loc": (lung_x, 0.0, [0.16, -0.08, 0.04, 0.06][col_idx])}
                fdict["BODY_CORE"] = {"rot": ([-8.0, -18.0, -12.0, 0.0][col_idx], 0.0, 0.0)}
                fdict["MAIN_EYE_GAZE"] = {"loc": (0.8, 0.0, -0.2)}
                fdict["EYELID_MAIN_U"] = {"rot": (20.0, 0.0, 0.0)}
                fdict["JAW_LOWER"] = {"rot": (bite_rot, 0.0, 0.0)}

            elif st_name == "attack_magic":
                recoil_x = [0.05, -0.22, -0.28, -0.06][col_idx]
                fdict["BODY_FLOAT"] = {"loc": (recoil_x, 0.0, [0.24, 0.32, 0.28, 0.12][col_idx])}
                fdict["BODY_CORE"] = {"rot": (14.0 if col_idx in (1, 2) else 4.0, 0.0, 0.0)}
                fdict["MAIN_EYE_GAZE"] = {"loc": (1.2, 0.0, 0.0)}
                fdict["EYELID_MAIN_U"] = {"rot": (28.0, 0.0, 0.0)}
                fdict["EYELID_MAIN_L"] = {"rot": (-14.0, 0.0, 0.0)}
                fdict["JAW_LOWER"] = {"rot": (34.0, 0.0, 0.0)}

            elif st_name == "hit":
                hit_x = [-0.36, -0.28, -0.14, 0.0][col_idx]
                fdict["BODY_FLOAT"] = {"loc": (hit_x, 0.0, [-0.12, -0.18, -0.06, 0.02][col_idx])}
                fdict["BODY_CORE"] = {"rot": (16.0 if col_idx < 2 else 6.0, 10.0 if col_idx == 0 else -6.0, 0.0)}
                fdict["EYELID_MAIN_U"] = {"rot": (-36.0 if col_idx in (0, 1) else 8.0, 0.0, 0.0)}
                fdict["JAW_LOWER"] = {"rot": (22.0, 0.0, 0.0)}

            elif st_name == "death":
                # Progressive levitation failure: sphere drops onto stone floor Z -> 0 without sinking below floor!
                drop_z = [-0.35, -0.82, -1.24, -1.42][col_idx]
                sq = [1.0, 0.96, 0.90, 0.84][col_idx]
                fdict["BODY_FLOAT"] = {"loc": (-0.08 * col_idx, 0.0, drop_z)}
                fdict["BODY_CORE"] = {
                    "rot": (-10.0 * (col_idx + 1), 6.0 * col_idx, 0.0),
                    "scale": (1.0 + (1.0 - sq) * 0.4, sq, 1.0 + (1.0 - sq) * 0.4),
                }
                fdict["EYELID_MAIN_U"] = {"rot": (-48.0 if col_idx >= 2 else (-28.0 if col_idx == 1 else -14.0), 0.0, 0.0)}
                fdict["JAW_LOWER"] = {"rot": ([18.0, 28.0, 32.0, 26.0][col_idx], 0.0, 0.0)}

            # Merge 10 independent tentacle wave poses
            fdict.update(profiles.compute_tentacle_wave_poses(stalk_specs, frame, st_name, col_idx))
            poses[frame] = fdict

    obj_vis = {
        charge_ring: [11, 12, 17, 18],
        beam_cone: [18, 19],
        slash_arc: [14, 15],
    }
    # Extinguish ocular emissive glow on final defeated frame 28 (v5.0 §8)
    for o in bpy.data.objects:
        if any(k in o.name for k in ("EyeIris", "EyeCorona")):
            obj_vis[o] = list(range(1, 28))

    kit.set_constant_keyframes(arm, poses, object_visibility=obj_vis)

    # Programmatic Anatomy & Rig Assertions (Gate 1 & Gate 2)
    bone_names = {b.name for b in arm.data.bones}
    for i in range(1, 11):
        tag = f"T{i:02d}"
        for suffix in ("BASE", "MID1", "MID2", "TIP", "EYE", "GAZE", "BLINK"):
            assert f"{tag}_{suffix}" in bone_names, f"Missing bone {tag}_{suffix}"
    assert "EYE_MAIN" in bone_names and "JAW_LOWER" in bone_names
    assert tent_info["tentacle_count"] == 10

    # Verify non-zero motion variance across frames 1..28 on all 10 tentacles + EYE_MAIN + JAW_LOWER
    test_samples = {b: set() for b in [f"T{i:02d}_BASE" for i in range(1, 11)] + ["EYE_MAIN", "JAW_LOWER", "BODY_FLOAT"]}
    for fr in (1, 3, 11, 14, 18, 21, 28):
        scene.frame_set(fr)
        bpy.context.view_layer.update()
        for b in test_samples:
            pb = arm.pose.bones[b]
            sig = tuple(round(x, 3) for x in pb.matrix.to_translation()) + tuple(round(x, 3) for x in pb.matrix.to_euler())
            test_samples[b].add(sig)
    for b, sigs in test_samples.items():
        assert len(sigs) >= 3, f"Bone {b} appears static across keyframes ({len(sigs)} states)"
    print(f"RIG_VERIFIED_OK tentacles=10 central_eyes=1 jaws=2 sampled_dynamic_bones={len(test_samples)}")

    # Render Gate 1 Turnaround Contact Sheet (before PBR swap so HD2D_ToonShader renders crisply)
    render_turnaround_sheet(arm, col_cams)

    # Save .blend with HD2D_ToonShader intact (source of truth for render_and_pixelize.py)
    blend_dir = os.path.join(ROOT, "assets", "3d", "enemies", "observador")
    os.makedirs(blend_dir, exist_ok=True)
    blend_path = os.path.join(blend_dir, "observador.blend")
    glb_stage_path = os.path.join(blend_dir, "observador.glb")
    model_dir = os.path.join(ROOT, "assets", "models", "enemies", "observador")
    os.makedirs(model_dir, exist_ok=True)
    glb_runtime_path = os.path.join(model_dir, "observador.glb")

    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    # Hide temporary attack FX arcs & turnaround cams, convert in-memory materials to PBR for rich Bestiary 3D GLB
    for fx_obj in (beam_cone, charge_ring, slash_arc):
        fx_obj.hide_render = True
        fx_obj.hide_viewport = True
    convert_materials_to_gltf_pbr(mat_defs)

    bpy.ops.object.select_all(action="DESELECT")
    for obj in scene.objects:
        if obj.type in ("MESH", "ARMATURE") and not obj.hide_render:
            obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=glb_stage_path,
        export_format="GLB",
        use_selection=True,
        export_animations=True,
    )
    shutil.copy2(glb_stage_path, glb_runtime_path)
    print(f"OBSERVADOR_BUILD_OK blend={blend_path} glb={glb_runtime_path} glb_bytes={os.path.getsize(glb_runtime_path)}")


if __name__ == "__main__":
    build_observador()
