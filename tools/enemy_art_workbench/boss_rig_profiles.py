"""Reusable Boss Factory Rig Profiles for Dark World HD-2D (Blender 5.3).

Universal Layer vs Creature-Specific Layer:
- Implemented & homologated profile: `tentacled_creature` (Boss 001: Observador).
- Documented future profile contracts (YAGNI — no empty boilerplate rigs):
  humanoid_colossus, quadruped_beast, winged_archon, serpentine_leviathan,
  segmented_horror, titan_construct.
"""

import math
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

import hd2d_rig_kit as kit

RIG_PROFILES = {
    "tentacled_creature": {
        "status": "IMPLEMENTED",
        "pilot": "observador",
        "supports_gaze_targets": True,
        "supports_independent_blinks": True,
        "min_stalk_radius_m": 0.13,
        "min_eye_diameter_m": 0.30,
    },
    "humanoid_colossus": {"status": "PLANNED", "notes": "Bipedal armored torso + cape + weapon IK/FK"},
    "quadruped_beast": {"status": "PLANNED", "notes": "Spine + 4 limbs + jaw + tail chain"},
    "winged_archon": {"status": "PLANNED", "notes": "Biped/floating torso + multi-segment twin/quad wings"},
    "serpentine_leviathan": {"status": "PLANNED", "notes": "Multi-segment harmonic spline body + fin crests"},
    "segmented_horror": {"status": "PLANNED", "notes": "Centipede/hydra articulated carapace segments"},
    "titan_construct": {"status": "PLANNED", "notes": "Oversized hydraulic joints + siege emitters"},
}

GOLDEN_ANGLE_RAD = 2.399963229728653


def _build_bone_matrix(head: Vector, tail: Vector) -> Matrix:
    direction = (tail - head).normalized()
    up = Vector((0.0, 0.0, 1.0)) if abs(direction.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    x_axis = up.cross(direction).normalized()
    z_axis = direction.cross(x_axis).normalized()
    rot = Matrix((x_axis, direction, z_axis)).transposed().to_4x4()
    return Matrix.Translation(head) @ rot


def build_tentacle_crown(
    arm_obj: bpy.types.Object,
    parent_bone_name: str,
    stalk_specs: list[dict],
    mats: dict[str, bpy.types.Material],
    collection: bpy.types.Collection | None = None,
) -> dict:
    """Create N independent organic eyestalks with segmented chains, eyelids & Damped Track gaze targets.

    Each entry in `stalk_specs`:
      {
        "tag": "T01",
        "root": (x, y, z),          # Embedded slightly inside body sphere for organic fusion
        "ctrl_pts": [(x,y,z), ...], # Root -> mid1 -> mid2 -> tip (4 control points)
        "gaze_default": (x, y, z),
        "r_base": 0.21,
        "r_mid": 0.16,
        "r_tip": 0.14,
        "eye_radius": 0.185,        # Diameter = 0.37m (~7.4px at 0.05m/px)
        "phase_idx": 0,
      }
    """
    target_col = collection or bpy.context.scene.collection

    def link_to_col(obj: bpy.types.Object) -> bpy.types.Object:
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        target_col.objects.link(obj)
        return obj

    # Add armature bones for all stalks first
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_obj.data.edit_bones
    parent_eb = eb[parent_bone_name]
    root_eb = eb["ROOT"]

    for sp in stalk_specs:
        tag = sp["tag"]
        pts = [Vector(p) for p in sp["ctrl_pts"]]
        p_root, p_mid1, p_mid2, p_tip = pts[0], pts[1], pts[2], pts[3]
        gaze_pos = Vector(sp["gaze_default"])

        b_base = eb.new(f"{tag}_BASE")
        b_base.head = p_root
        b_base.tail = p_mid1
        b_base.parent = parent_eb
        b_base.use_connect = False

        b_m1 = eb.new(f"{tag}_MID1")
        b_m1.head = p_mid1
        b_m1.tail = p_mid2
        b_m1.parent = b_base
        b_m1.use_connect = True

        b_m2 = eb.new(f"{tag}_MID2")
        b_m2.head = p_mid2
        b_m2.tail = p_tip
        b_m2.parent = b_m1
        b_m2.use_connect = True

        eye_fwd = (gaze_pos - p_tip).normalized()
        if eye_fwd.length < 1e-4:
            eye_fwd = Vector((1.0, 0.0, 0.0))

        b_tip = eb.new(f"{tag}_TIP")
        b_tip.head = p_tip
        b_tip.tail = p_tip + (p_tip - p_mid2).normalized() * 0.16
        b_tip.parent = b_m2
        b_tip.use_connect = True

        # Gaze target bone (world-level child of ROOT for independent looking)
        b_gaze = eb.new(f"{tag}_GAZE")
        b_gaze.head = gaze_pos
        b_gaze.tail = gaze_pos + Vector((0.0, 0.0, 0.25))
        b_gaze.parent = root_eb
        b_gaze.use_connect = False

        # Secondary eyeball bone (+Y points along gaze direction, +Z up)
        b_eye = eb.new(f"{tag}_EYE")
        b_eye.head = p_tip
        b_eye.tail = p_tip + eye_fwd * 0.28
        b_eye.parent = b_tip
        b_eye.use_connect = False
        b_eye.align_roll(Vector((0.0, 0.0, 1.0)))

        # Upper blink eyelid flap bone pivoted at eyeball center (+Y forward, +Z up)
        b_blink = eb.new(f"{tag}_BLINK")
        b_blink.head = p_tip + eye_fwd * 0.04
        b_blink.tail = p_tip + eye_fwd * 0.24
        b_blink.parent = b_tip
        b_blink.use_connect = False
        b_blink.align_roll(Vector((0.0, 0.0, 1.0)))

    bpy.ops.object.mode_set(mode="OBJECT")

    # Configure Damped Track constraint on each T{i}_EYE -> T{i}_GAZE
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for sp in stalk_specs:
        tag = sp["tag"]
        pb_eye = arm_obj.pose.bones[f"{tag}_EYE"]
        con = pb_eye.constraints.new("DAMPED_TRACK")
        con.name = f"{tag}_GazeTrack"
        con.target = arm_obj
        con.subtarget = f"{tag}_GAZE"
        con.track_axis = "TRACK_Y"
        con.influence = 1.0
    bpy.ops.object.mode_set(mode="OBJECT")

    # Build deformable organic stalk + fleshy collar + eye cup + 3-part eyeball
    created_objects = []

    for sp in stalk_specs:
        tag = sp["tag"]
        pts = [Vector(p) for p in sp["ctrl_pts"]]
        p_root, p_mid1, p_mid2, p_tip = pts[0], pts[1], pts[2], pts[3]
        r_base = float(sp.get("r_base", 0.22))
        r_mid = float(sp.get("r_mid", 0.165))
        r_tip = float(sp.get("r_tip", 0.145))
        eye_r = float(sp.get("eye_radius", 0.185))

        # 1. Fleshy Root Collar Socket seamlessly integrating tentacle into main body
        collar_dir = (p_mid1 - p_root).normalized()
        collar_rings = [
            (tuple(p_root - collar_dir * 0.10), r_base * 1.48, r_base * 1.48),
            (tuple(p_root + collar_dir * 0.10), r_base * 1.24, r_base * 1.24),
            (tuple(p_root + collar_dir * 0.26), r_base * 1.02, r_base * 1.02),
        ]
        collar_obj = kit.add_lofted_tube(f"{tag}_Socket", collar_rings, segments=10, mat=mats["ridge"], smooth=True)
        link_to_col(collar_obj)
        kit.bind_to_bone(collar_obj, arm_obj, parent_bone_name)
        created_objects.append(collar_obj)

        # 2. Deformable Multi-Ring Ribbed Stalk (skinned across BASE / MID1 / MID2 / TIP!)
        rings_spec = []
        samples = 13
        for k in range(samples):
            t = k / (samples - 1)
            # Quadratic-cubic smooth interpolation across 4 control points
            u = 1.0 - t
            pos = (
                p_root * (u ** 3)
                + p_mid1 * (3.0 * (u ** 2) * t)
                + p_mid2 * (3.0 * u * (t ** 2))
                + p_tip * (t ** 3)
            )
            rib_pulse = 1.0 + 0.08 * math.sin(t * math.pi * 6.0)
            if t < 0.5:
                rad = (r_base * (1.0 - t * 2.0) + r_mid * (t * 2.0)) * rib_pulse
            else:
                rad = (r_mid * (1.0 - (t - 0.5) * 2.0) + r_tip * ((t - 0.5) * 2.0)) * rib_pulse
            if k == samples - 1:
                rad = max(r_tip, eye_r * 0.88)
            rings_spec.append((tuple(pos), rad, rad * 0.94))

        stalk_obj = kit.add_lofted_tube(f"{tag}_StalkMesh", rings_spec, segments=10, mat=mats["skin"], smooth=True)
        link_to_col(stalk_obj)

        # Rigid skinning via vertex groups driven by Armature modifier (in armature local space)
        stalk_obj.parent = arm_obj
        stalk_obj.matrix_parent_inverse = Matrix.Identity(4)
        stalk_obj.matrix_basis = Matrix.Identity(4)
        mod = stalk_obj.modifiers.new("Armature", "ARMATURE")
        mod.object = arm_obj

        vg_base = stalk_obj.vertex_groups.new(name=f"{tag}_BASE")
        vg_m1 = stalk_obj.vertex_groups.new(name=f"{tag}_MID1")
        vg_m2 = stalk_obj.vertex_groups.new(name=f"{tag}_MID2")
        vg_tip = stalk_obj.vertex_groups.new(name=f"{tag}_TIP")

        for v in stalk_obj.data.vertices:
            # Project onto spline parameter approximation by normalized distance to endpoints
            v_world = v.co
            d0 = (v_world - p_root).length
            d3 = (v_world - p_tip).length
            t_est = d0 / max(1e-4, d0 + d3)
            w_base = max(0.0, 1.0 - abs(t_est - 0.0) / 0.38)
            w_m1 = max(0.0, 1.0 - abs(t_est - 0.33) / 0.36)
            w_m2 = max(0.0, 1.0 - abs(t_est - 0.68) / 0.36)
            w_tip = max(0.0, 1.0 - abs(t_est - 1.0) / 0.35)
            total_w = w_base + w_m1 + w_m2 + w_tip
            if total_w < 1e-4:
                vg_m1.add([v.index], 1.0, "REPLACE")
            else:
                if w_base > 0:
                    vg_base.add([v.index], w_base / total_w, "REPLACE")
                if w_m1 > 0:
                    vg_m1.add([v.index], w_m1 / total_w, "REPLACE")
                if w_m2 > 0:
                    vg_m2.add([v.index], w_m2 / total_w, "REPLACE")
                if w_tip > 0:
                    vg_tip.add([v.index], w_tip / total_w, "REPLACE")
        created_objects.append(stalk_obj)

        # 3. Eye Cup / Outer Rim & Eyelid Hood bound to TIP/BLINK
        gaze_pos = Vector(sp["gaze_default"])
        eye_fwd = (gaze_pos - p_tip).normalized()
        up_ref = Vector((0.0, 0.0, 1.0)) if abs(eye_fwd.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        right_ax = eye_fwd.cross(up_ref).normalized()
        up_ax = right_ax.cross(eye_fwd).normalized()

        cup_rings = [
            (tuple(p_tip - eye_fwd * 0.08), eye_r * 0.96, eye_r * 0.96),
            (tuple(p_tip + eye_fwd * 0.02), eye_r * 1.18, eye_r * 1.16),
            (tuple(p_tip + eye_fwd * 0.11), eye_r * 1.04, eye_r * 1.00),
        ]
        cup_obj = kit.add_lofted_tube(f"{tag}_EyeCup", cup_rings, segments=12, mat=mats["ridge"], smooth=True)
        link_to_col(cup_obj)
        kit.bind_to_bone(cup_obj, arm_obj, f"{tag}_TIP")
        created_objects.append(cup_obj)

        # Upper Blink Hood Dome rotated around X by T{i}_BLINK
        lid_center = p_tip + eye_fwd * 0.05 + up_ax * (eye_r * 0.42)
        lid_obj = kit.add_dome_or_orb(
            f"{tag}_Eyelid",
            tuple(lid_center),
            (eye_r * 1.16, eye_r * 1.16, eye_r * 0.72),
            segments=10,
            rings=6,
            hemi_z_cut=-0.05,
            mat=mats["skin"],
        )
        link_to_col(lid_obj)
        kit.bind_to_bone(lid_obj, arm_obj, f"{tag}_BLINK")
        created_objects.append(lid_obj)

        # 4. Secondary Eyeball (Sclera + Glowing Amber Iris + Dark Slit Pupil) bound to T{i}_EYE
        sclera_obj = kit.add_dome_or_orb(
            f"{tag}_EyeSclera",
            tuple(p_tip + eye_fwd * 0.05),
            (eye_r, eye_r, eye_r),
            segments=12,
            rings=8,
            mat=mats["sclera"],
        )
        link_to_col(sclera_obj)
        kit.bind_to_bone(sclera_obj, arm_obj, f"{tag}_EYE")
        created_objects.append(sclera_obj)

        iris_center = p_tip + eye_fwd * (0.05 + eye_r * 0.48)
        iris_obj = kit.add_dome_or_orb(
            f"{tag}_EyeIris",
            tuple(iris_center),
            (eye_r * 0.68, eye_r * 0.68, eye_r * 0.68),
            segments=12,
            rings=6,
            mat=mats["iris_glow"],
        )
        link_to_col(iris_obj)
        kit.bind_to_bone(iris_obj, arm_obj, f"{tag}_EYE")
        created_objects.append(iris_obj)

        pupil_center = p_tip + eye_fwd * (0.05 + eye_r * 0.66)
        pupil_obj = kit.add_dome_or_orb(
            f"{tag}_EyePupil",
            tuple(pupil_center),
            (eye_r * 0.30, eye_r * 0.56, eye_r * 0.44),
            segments=8,
            rings=5,
            mat=mats["pupil"],
        )
        link_to_col(pupil_obj)
        kit.bind_to_bone(pupil_obj, arm_obj, f"{tag}_EYE")
        created_objects.append(pupil_obj)

    return {
        "profile": "tentacled_creature",
        "tentacle_count": len(stalk_specs),
        "objects": created_objects,
    }


def compute_tentacle_wave_poses(
    stalk_specs: list[dict],
    frame: int,
    state_name: str,
    col_in_row: int,
) -> dict[str, dict]:
    """Generate golden-ratio staggered organic motion + gaze + independent blinks for N tentacles."""
    out: dict[str, dict] = {}
    phase_t = col_in_row / 4.0

    for idx, sp in enumerate(stalk_specs):
        tag = sp["tag"]
        phi = idx * GOLDEN_ANGLE_RAD
        wave = math.sin(phase_t * 2.0 * math.pi + phi)
        wave2 = math.cos(phase_t * 2.0 * math.pi + phi * 1.37)

        if state_name == "idle":
            out[f"{tag}_BASE"] = {"rot": (4.0 * wave, 3.0 * wave2, 5.0 * wave)}
            out[f"{tag}_MID1"] = {"rot": (7.0 * wave2, 0.0, 9.0 * wave)}
            out[f"{tag}_MID2"] = {"rot": (9.0 * wave, 0.0, -7.0 * wave2)}
            out[f"{tag}_TIP"] = {"rot": (6.0 * wave2, 0.0, 6.0 * wave)}
            out[f"{tag}_GAZE"] = {"loc": (0.35 * wave2, 0.45 * wave, 0.30 * math.sin(phi + col_in_row))}
            blink = ((idx + col_in_row) % 5 == 0) and (col_in_row in (1, 2))
            out[f"{tag}_BLINK"] = {"rot": (-44.0 if blink else 16.0, 0.0, 0.0)}

        elif state_name == "move":
            # Hovering jet sweep: stalks trail slightly backward while undulating
            out[f"{tag}_BASE"] = {"rot": (-8.0 + 4.0 * wave, 4.0 * wave2, 7.0 * wave)}
            out[f"{tag}_MID1"] = {"rot": (-10.0 + 6.0 * wave2, 0.0, 10.0 * wave)}
            out[f"{tag}_MID2"] = {"rot": (8.0 * wave, 0.0, -6.0 * wave2)}
            out[f"{tag}_TIP"] = {"rot": (5.0 * wave2, 0.0, 5.0 * wave)}
            out[f"{tag}_GAZE"] = {"loc": (0.45, 0.25 * wave, 0.15 * wave2)}
            out[f"{tag}_BLINK"] = {"rot": (16.0, 0.0, 0.0)}

        elif state_name == "windup":
            # Converge menacingly toward target party on cols 1..3
            ramp = (col_in_row + 1) / 4.0
            out[f"{tag}_BASE"] = {"rot": (12.0 * ramp + 3.0 * wave, 0.0, -5.0 * wave * ramp)}
            out[f"{tag}_MID1"] = {"rot": (14.0 * ramp, 0.0, 6.0 * wave2)}
            out[f"{tag}_MID2"] = {"rot": (-10.0 * ramp, 0.0, 4.0 * wave)}
            out[f"{tag}_TIP"] = {"rot": (8.0 * ramp, 0.0, 0.0)}
            out[f"{tag}_GAZE"] = {"loc": (1.2 * ramp, -0.25 * wave, -0.15 * ramp)}
            out[f"{tag}_BLINK"] = {"rot": (22.0, 0.0, 0.0)}

        elif state_name == "attack_phys":
            # Staggered whip strike (selected front tentacles lash forward on cols 1..2)
            lunge = [0.25, 1.0, 0.85, 0.20][col_in_row]
            striker = 1.45 if (idx % 2 == 0) else 0.75
            out[f"{tag}_BASE"] = {"rot": (18.0 * lunge * striker, 5.0 * wave, 8.0 * wave2)}
            out[f"{tag}_MID1"] = {"rot": (22.0 * lunge * striker, 0.0, -10.0 * wave)}
            out[f"{tag}_MID2"] = {"rot": (16.0 * lunge * striker, 0.0, 8.0 * wave2)}
            out[f"{tag}_TIP"] = {"rot": (-12.0 * lunge, 0.0, 0.0)}
            out[f"{tag}_GAZE"] = {"loc": (1.4 * lunge, 0.20 * wave, 0.0)}
            out[f"{tag}_BLINK"] = {"rot": (20.0, 0.0, 0.0)}

        elif state_name == "attack_magic":
            # Spread wide into arcane firing crown, recoil on cols 2..3
            flare = [0.4, 1.0, 0.9, 0.35][col_in_row]
            recoil = -1.0 if col_in_row == 2 else 0.6
            out[f"{tag}_BASE"] = {"rot": (-6.0 * flare + 5.0 * recoil, 4.0 * wave, 11.0 * wave2)}
            out[f"{tag}_MID1"] = {"rot": (10.0 * flare, 0.0, -9.0 * wave)}
            out[f"{tag}_MID2"] = {"rot": (12.0 * recoil, 0.0, 7.0 * wave2)}
            out[f"{tag}_TIP"] = {"rot": (8.0 * flare, 0.0, 0.0)}
            out[f"{tag}_GAZE"] = {"loc": (1.6 * flare, 0.0, 0.2 * wave)}
            out[f"{tag}_BLINK"] = {"rot": (26.0, 0.0, 0.0)}

        elif state_name == "hit":
            # Spastic defensive curl & recoil
            jerk = [1.0, 0.85, 0.45, 0.15][col_in_row]
            out[f"{tag}_BASE"] = {"rot": (-18.0 * jerk, 10.0 * wave * jerk, 16.0 * wave2 * jerk)}
            out[f"{tag}_MID1"] = {"rot": (-16.0 * jerk, 0.0, -18.0 * wave * jerk)}
            out[f"{tag}_MID2"] = {"rot": (-12.0 * jerk, 0.0, 14.0 * wave2 * jerk)}
            out[f"{tag}_TIP"] = {"rot": (-10.0 * jerk, 0.0, 0.0)}
            out[f"{tag}_GAZE"] = {"loc": (-0.6 * jerk, 0.5 * wave, 0.5 * wave2)}
            out[f"{tag}_BLINK"] = {"rot": (-42.0 if col_in_row in (0, 1) else 8.0, 0.0, 0.0)}

        elif state_name == "death":
            # Progressive limp collapse to ground
            droop = [0.35, 0.70, 0.95, 1.15][col_in_row]
            out[f"{tag}_BASE"] = {"rot": (14.0 * droop, 6.0 * wave, 12.0 * wave2 * droop)}
            out[f"{tag}_MID1"] = {"rot": (24.0 * droop, 0.0, 14.0 * wave)}
            out[f"{tag}_MID2"] = {"rot": (26.0 * droop, 0.0, -12.0 * wave2)}
            out[f"{tag}_TIP"] = {"rot": (18.0 * droop, 0.0, 0.0)}
            out[f"{tag}_GAZE"] = {"loc": (0.1, 0.0, -1.8 * droop)}
            out[f"{tag}_BLINK"] = {"rot": (-48.0 if col_in_row >= 1 else -15.0, 0.0, 0.0)}

    return out
