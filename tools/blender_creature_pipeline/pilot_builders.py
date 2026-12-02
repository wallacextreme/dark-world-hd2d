"""Dedicated Blender 5.3 procedural 3D creature builders for the 4 Wave B Pilot Creatures."""

from __future__ import annotations

import math
from typing import Tuple

import bmesh

from blender_core import (
    CreatureRig,
    MaterialFactory,
    bm_armor_plate,
    bm_blade,
    bm_crystal,
    bm_gear,
    bm_lathe_profile,
    bm_tapered_tube,
)


def _bm_box(sx: float, sy: float, sz: float) -> bmesh.types.BMesh:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _bm_cone(r1: float, r2: float, h: float, segs: int = 12) -> bmesh.types.BMesh:
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _bm_uv_sphere(r: float, segs: int = 14, rings: int = 10) -> bmesh.types.BMesh:
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# ---------------------------------------------------------------------------
# PILOT 1: lobo_magitek (64x64, Quadruped Biomechanical Wolf)
# ---------------------------------------------------------------------------

def build_lobo_magitek(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("lobo_magitek", archetype="quadruped")
    rig.define_bones({
        "root": ((0.0, 0.0, 0.72), (0.0, 0.0, 1.0), None),
        "spine": ((-0.28, 0.0, 0.76), (0.34, 0.0, 0.86), "root"),
        "head": ((0.38, 0.0, 0.90), (0.82, 0.0, 0.94), "spine"),
        "jaw": ((0.52, 0.0, 0.82), (0.84, 0.0, 0.78), "head"),
        "leg_FL": ((0.30, 0.22, 0.70), (0.36, 0.22, 0.06), "spine"),
        "leg_FR": ((0.30, -0.22, 0.70), (0.36, -0.22, 0.06), "spine"),
        "leg_BL": ((-0.36, 0.20, 0.68), (-0.42, 0.20, 0.06), "root"),
        "leg_BR": ((-0.36, -0.20, 0.68), (-0.42, -0.20, 0.06), "root"),
        "tail_0": ((-0.46, 0.0, 0.82), (-0.98, 0.0, 1.06), "root"),
    })

    m_armor = mats.pbr("lobo_armor", "#4c628a", "#222c44", metallic=0.52, roughness=0.34, bump_strength=0.14)
    m_plate = mats.pbr("lobo_plate", "#98abc8", "#445472", metallic=0.60, roughness=0.28, bump_strength=0.10)
    m_joint = mats.pbr("lobo_joint", "#2a3040", "#141824", metallic=0.30, roughness=0.62, bump_strength=0.20)
    m_cyan = mats.emissive("lobo_cyan", "#4fe8ff", strength=5.0)
    m_pink = mats.emissive("lobo_pink", "#ff5a7a", strength=4.2)

    # Ribcage & arched canine torso (continuous hip-to-shoulder volume)
    torso_bm = bm_tapered_tube([
        ((-0.44, 0.0, 0.76), 0.22, 0.19),
        ((-0.18, 0.0, 0.72), 0.18, 0.17),
        ((0.12, 0.0, 0.80), 0.29, 0.24),
        ((0.36, 0.0, 0.86), 0.26, 0.23),
    ], segments=14)
    rig.add_part("torso", torso_bm, "spine", m_armor, subsurf=1, secondary_bone=("root", 0.35, "X"))

    # Muscular Shoulder & Haunch Armor Pads so limbs blend organically into body
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        sh_pad = bm_armor_plate(0.28, 0.22, 0.32, curve=0.06, taper_top=0.80)
        rig.add_part(f"shoulder_pad_{side}", sh_pad, "spine", m_plate, location=(0.24, sy_sign * 0.22, 0.78), rotation_deg=(sy_sign * 10, 8, 0), bevel=0.015)
        hp_pad = bm_armor_plate(0.26, 0.20, 0.28, curve=0.06, taper_top=0.78)
        rig.add_part(f"haunch_pad_{side}", hp_pad, "root", m_armor, location=(-0.34, sy_sign * 0.20, 0.74), rotation_deg=(sy_sign * 10, -10, 0), bevel=0.015)

    # Ribbed chest shell armor & shoulder reactor collar
    chest_plate = bm_armor_plate(0.42, 0.48, 0.36, curve=0.10, taper_top=0.82)
    rig.add_part("chest_shell", chest_plate, "spine", m_plate, location=(0.24, 0.0, 0.88), rotation_deg=(0, 12, 0), bevel=0.015)

    collar = bm_lathe_profile([(0.24, 0.22, -0.06), (0.28, 0.25, 0.0), (0.21, 0.20, 0.09)], segments=12)
    rig.add_part("neck_collar", collar, "spine", m_plate, location=(0.36, 0.0, 0.88), rotation_deg=(0, 56, 0), bevel=0.01)

    # Side energy conduit coils on flanks
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        coil = _bm_cone(0.065, 0.055, 0.22, segs=10)
        rig.add_part(f"flank_coil_{side}", coil, "spine", m_pink, location=(0.14, sy_sign * 0.26, 0.84), rotation_deg=(0, 82, 0))

    # 5 Dorsal voltaic fin spikes along the wolf's spine
    for i, (px, pz, sc, ang) in enumerate([
        (0.32, 1.07, 1.05, -24), (0.16, 1.04, 0.96, -30), (0.00, 0.99, 0.86, -34),
        (-0.16, 0.94, 0.78, -38), (-0.30, 0.90, 0.68, -42),
    ]):
        fin = bm_blade(0.24 * sc, 0.13 * sc, 0.05, curve_x=-0.06)
        rig.add_part(f"dorsal_fin_{i}", fin, "spine", m_plate, location=(px, 0.0, pz), rotation_deg=(0, ang, 0), bevel=0.006)
        core = _bm_uv_sphere(0.032 * sc, segs=8, rings=6)
        rig.add_part(f"dorsal_pip_{i}", core, "spine", m_cyan, location=(px - 0.03, 0.0, pz + 0.05))

    # Angular Wolf Skull + Snout + Visor + Mechanical Ears
    skull = bm_tapered_tube([
        ((0.36, 0.0, 0.92), 0.18, 0.17),
        ((0.54, 0.0, 0.95), 0.15, 0.16),
        ((0.74, 0.0, 0.91), 0.09, 0.10),
        ((0.88, 0.0, 0.89), 0.05, 0.06),
    ], segments=12)
    rig.add_part("skull", skull, "head", m_armor, bevel=0.01)

    helm_crest = bm_blade(0.30, 0.14, 0.07, curve_x=-0.06)
    rig.add_part("head_crest", helm_crest, "head", m_plate, location=(0.48, 0.0, 1.02), rotation_deg=(0, -56, 0))

    for sy_sign, side in [(1, "L"), (-1, "R")]:
        ear = bm_blade(0.28, 0.10, 0.04, curve_x=-0.05)
        rig.add_part(f"ear_{side}", ear, "head", m_plate, location=(0.44, sy_sign * 0.11, 1.04), rotation_deg=(sy_sign * 14, -48, 0))
        visor = _bm_box(0.14, 0.04, 0.045)
        rig.add_part(f"visor_{side}", visor, "head", m_cyan, location=(0.64, sy_sign * 0.11, 0.96), rotation_deg=(0, -12, sy_sign * 18))

    jaw_bm = bm_tapered_tube([
        ((0.46, 0.0, 0.84), 0.11, 0.10),
        ((0.68, 0.0, 0.82), 0.08, 0.07),
        ((0.85, 0.0, 0.82), 0.045, 0.045),
    ], segments=10)
    rig.add_part("jaw", jaw_bm, "jaw", m_joint)
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        fang = bm_crystal(0.08, 0.022, sides=4)
        rig.add_part(f"fang_{side}", fang, "jaw", m_plate, location=(0.79, sy_sign * 0.045, 0.82), rotation_deg=(0, 15, 0))

    # 4 Articulated Canine Legs (digitigrade stance: elbow/hock curves + paws)
    leg_defs = [
        ("leg_FL", (0.28, 0.21, 0.74), (0.20, 0.22, 0.44), (0.34, 0.22, 0.14), (0.44, 0.22, 0.04), 1.05),
        ("leg_FR", (0.28, -0.21, 0.74), (0.20, -0.22, 0.44), (0.34, -0.22, 0.14), (0.44, -0.22, 0.04), 1.05),
        ("leg_BL", (-0.34, 0.19, 0.72), (-0.50, 0.20, 0.44), (-0.52, 0.20, 0.16), (-0.36, 0.20, 0.04), 1.0),
        ("leg_BR", (-0.34, -0.19, 0.72), (-0.50, -0.20, 0.44), (-0.52, -0.20, 0.16), (-0.36, -0.20, 0.04), 1.0),
    ]
    for bname, p0, p1, p2, p3, sc in leg_defs:
        limb = bm_tapered_tube([
            (p0, 0.12 * sc, 0.10 * sc),
            (p1, 0.085 * sc, 0.075 * sc),
            (p2, 0.06 * sc, 0.06 * sc),
            (p3, 0.085 * sc, 0.095 * sc),
        ], segments=10)
        rig.add_part(f"mesh_{bname}", limb, bname, m_armor, bevel=0.008)
        kpad = _bm_uv_sphere(0.068 * sc, segs=8, rings=6)
        rig.add_part(f"knee_{bname}", kpad, bname, m_plate, location=p1)
        for ci, cy_off in enumerate((-0.04, 0.0, 0.04)):
            claw = bm_blade(0.11, 0.036, 0.024, curve_x=0.02)
            rig.add_part(f"claw_{bname}_{ci}", claw, bname, m_plate, location=(p3[0] + 0.04, p3[1] + cy_off, 0.04), rotation_deg=(0, 82, 0))

    # Whip Tail firmly embedded into pelvis (-0.38) + Plasma Emitter Tip
    tail_bm = bm_tapered_tube([
        ((-0.38, 0.0, 0.78), 0.10, 0.09),
        ((-0.62, 0.0, 0.89), 0.068, 0.065),
        ((-0.84, 0.0, 1.04), 0.046, 0.046),
        ((-1.02, 0.0, 1.16), 0.026, 0.026),
    ], segments=10)
    rig.add_part("tail", tail_bm, "tail_0", m_armor)
    t_blade = bm_blade(0.19, 0.095, 0.03, curve_x=0.02)
    rig.add_part("tail_plasma_tip", t_blade, "tail_0", m_cyan, location=(-1.00, 0.0, 1.15), rotation_deg=(0, -52, 0))

    actions = rig.build_default_actions()
    return rig, actions, "#4fe8ff"


# ---------------------------------------------------------------------------
# PILOT 2: colosso_magitek (128x128, Hero Boss MK-IV Armored Behemoth)
# ---------------------------------------------------------------------------

def build_colosso_magitek(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("colosso_magitek", archetype="biped")
    rig.define_bones({
        "root": ((0.0, 0.0, 1.0), (0.0, 0.0, 1.3), None),
        "chest": ((0.0, 0.0, 1.25), (0.0, 0.0, 2.35), "root"),
        "head": ((0.06, 0.0, 2.38), (0.12, 0.0, 2.86), "chest"),
        "arm_L": ((0.0, 0.88, 2.24), (0.0, 1.05, 1.25), "chest"),
        "arm_R": ((0.0, -0.88, 2.24), (0.0, -1.05, 1.25), "chest"),
        "weapon": ((0.22, -1.05, 1.25), (0.95, -1.05, 1.25), "arm_R"),
        "leg_L": ((0.0, 0.42, 1.15), (0.0, 0.44, 0.06), "root"),
        "leg_R": ((0.0, -0.42, 1.15), (0.0, -0.44, 0.06), "root"),
    })

    m_bronze = mats.pbr("col_bronze", "#c79448", "#5a3c1c", metallic=0.85, roughness=0.34, bump_strength=0.16)
    m_steel = mats.pbr("col_steel", "#5c6882", "#1f2432", metallic=0.76, roughness=0.40, bump_strength=0.18)
    m_dark = mats.pbr("col_dark", "#252936", "#101218", metallic=0.55, roughness=0.60, bump_strength=0.22)
    m_core = mats.emissive("col_core", "#4be0ff", strength=5.4)
    m_heat = mats.emissive("col_heat", "#ff5e3a", strength=4.2)

    # Massive inverted-trapezoid torso & armored pelvis
    pelvis = bm_lathe_profile([(0.34, 0.48, 0.92), (0.42, 0.56, 1.12), (0.38, 0.50, 1.30)], segments=12)
    rig.add_part("pelvis", pelvis, "root", m_dark, bevel=0.02)
    belt_plate = bm_armor_plate(0.40, 0.46, 0.34, curve=0.08)
    rig.add_part("loin_plate", belt_plate, "root", m_bronze, location=(0.24, 0.0, 1.08), rotation_deg=(0, 8, 0), bevel=0.02)

    torso = bm_lathe_profile([
        (0.38, 0.52, 1.26), (0.56, 0.78, 1.72), (0.66, 0.90, 2.26), (0.46, 0.68, 2.48)
    ], segments=14)
    rig.add_part("torso", torso, "chest", m_steel, bevel=0.02)

    # Layered V-ribbed breastplate leaving center open for the glowing Ether Reactor Core
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        pec = bm_armor_plate(0.46, 0.48, 0.62, curve=0.10, taper_top=1.08)
        rig.add_part(f"chest_plate_{side}", pec, "chest", m_bronze, location=(0.40, sy_sign * 0.34, 1.96), rotation_deg=(sy_sign * -10, 12, sy_sign * -24), bevel=0.02)

    # Recessed Ether Reactor Housing + Blazing Cyan Core
    ring = bm_gear(0.28, 0.18, 0.14, teeth=10)
    rig.add_part("reactor_housing", ring, "chest", m_bronze, location=(0.55, 0.0, 1.92), rotation_deg=(0, 0, 90))
    core = _bm_uv_sphere(0.18, segs=14, rings=10)
    rig.add_part("reactor_core", core, "chest", m_core, location=(0.56, 0.0, 1.92))

    # Asymmetrical Boiler Pauldrons & Twin Smokestacks
    pauldron_L = bm_armor_plate(0.68, 0.72, 0.78, curve=0.14, taper_top=0.82)
    rig.add_part("pauldron_L", pauldron_L, "chest", m_bronze, location=(0.0, 0.96, 2.32), rotation_deg=(18, 0, 0), bevel=0.025)
    boiler_L = bm_lathe_profile([(0.24, 0.24, 0.0), (0.28, 0.28, 0.32), (0.18, 0.18, 0.46)], segments=12)
    rig.add_part("boiler_L", boiler_L, "chest", m_steel, location=(-0.18, 0.92, 2.52), rotation_deg=(12, -16, 0))
    for s_off in (-0.12, 0.12):
        stack = _bm_cone(0.08, 0.095, 0.56, segs=10)
        rig.add_part(f"stack_L_{s_off}", stack, "chest", m_dark, location=(-0.22 + s_off, 0.96, 2.95), rotation_deg=(10, -18, 0))
        vent = _bm_uv_sphere(0.055, segs=8, rings=6)
        rig.add_part(f"stack_glow_{s_off}", vent, "chest", m_heat, location=(-0.28 + s_off, 0.96, 3.22))

    pauldron_R = bm_armor_plate(0.64, 0.66, 0.68, curve=0.14, taper_top=0.72)
    rig.add_part("pauldron_R", pauldron_R, "chest", m_bronze, location=(0.0, -0.95, 2.26), rotation_deg=(-16, 0, 0), bevel=0.025)
    for si, sy in enumerate((-0.78, -1.04)):
        sp = bm_crystal(0.32, 0.075, sides=6)
        rig.add_part(f"pauldron_R_spike_{si}", sp, "chest", m_steel, location=(0.06, sy, 2.58), rotation_deg=(-22, 10, 0))

    # Horned Siege Helmet + Glowing Visor Slit
    helm = bm_lathe_profile([(0.28, 0.32, 0.0), (0.34, 0.38, 0.24), (0.28, 0.32, 0.44), (0.12, 0.14, 0.54)], segments=12)
    rig.add_part("helmet", helm, "head", m_steel, location=(0.06, 0.0, 2.38), bevel=0.015)
    visor = _bm_box(0.14, 0.42, 0.065)
    rig.add_part("helm_visor", visor, "head", m_core, location=(0.30, 0.0, 2.64))
    crest = bm_blade(0.34, 0.14, 0.08, curve_x=0.06)
    rig.add_part("helm_crest", crest, "head", m_bronze, location=(0.14, 0.0, 2.86), rotation_deg=(0, 24, 0))
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        horn = bm_blade(0.52, 0.14, 0.10, curve_x=0.14)
        rig.add_part(f"horn_{side}", horn, "head", m_bronze, location=(0.06, sy_sign * 0.26, 2.74), rotation_deg=(sy_sign * 28, 12, 0))

    # Left Arm + 3-Claw Arcane Magitek Pincer
    arm_L = bm_tapered_tube([((0.0, 0.92, 2.18), 0.22, 0.22), ((0.06, 1.00, 1.70), 0.20, 0.20), ((0.18, 1.02, 1.24), 0.26, 0.24)], segments=12)
    rig.add_part("arm_L_mesh", arm_L, "arm_L", m_steel, bevel=0.015)
    palm_L = _bm_uv_sphere(0.14, segs=10, rings=8)
    rig.add_part("arm_L_emitter", palm_L, "arm_L", m_core, location=(0.30, 1.02, 1.18))
    for ci, ang in enumerate((-32, 0, 32)):
        claw = bm_blade(0.36, 0.10, 0.06, curve_x=0.08)
        rig.add_part(f"pincer_{ci}", claw, "arm_L", m_bronze, location=(0.24, 1.02 + math.sin(math.radians(ang)) * 0.18, 1.12), rotation_deg=(ang * 0.4, 138, 0))

    # Right Arm + Giant Siege Piston Hammer
    arm_R = bm_tapered_tube([((0.0, -0.92, 2.18), 0.24, 0.24), ((0.08, -1.02, 1.66), 0.22, 0.22), ((0.22, -1.04, 1.22), 0.26, 0.24)], segments=12)
    rig.add_part("arm_R_mesh", arm_R, "arm_R", m_steel, bevel=0.015)

    haft = bm_tapered_tube([((-0.18, -1.06, 1.22), 0.075, 0.075), ((0.96, -1.06, 1.24), 0.085, 0.085)], segments=10)
    rig.add_part("hammer_haft", haft, "weapon", m_dark)
    h_head = _bm_box(0.56, 0.56, 0.88)
    rig.add_part("hammer_head", h_head, "weapon", m_bronze, location=(0.98, -1.06, 1.24), rotation_deg=(0, 8, 0), bevel=0.03)
    h_band = _bm_box(0.62, 0.62, 0.24)
    rig.add_part("hammer_band", h_band, "weapon", m_steel, location=(0.98, -1.06, 1.24), rotation_deg=(0, 8, 0), bevel=0.02)
    h_glow = _bm_box(0.58, 0.58, 0.09)
    rig.add_part("hammer_glow", h_glow, "weapon", m_core, location=(0.98, -1.06, 1.56), rotation_deg=(0, 8, 0))

    # Thick Armored Pillar Legs & Tread Boots
    for sy_sign, bname in [(1, "leg_L"), (-1, "leg_R")]:
        leg = bm_tapered_tube([
            ((0.0, sy_sign * 0.42, 1.12), 0.25, 0.26),
            ((0.04, sy_sign * 0.44, 0.62), 0.23, 0.24),
            ((0.0, sy_sign * 0.44, 0.16), 0.28, 0.28),
        ], segments=12)
        rig.add_part(f"{bname}_pillar", leg, bname, m_steel, bevel=0.015)
        knee = bm_armor_plate(0.28, 0.34, 0.34, curve=0.08)
        rig.add_part(f"{bname}_knee", knee, bname, m_bronze, location=(0.24, sy_sign * 0.44, 0.64), bevel=0.02)
        foot = _bm_box(0.64, 0.48, 0.20)
        rig.add_part(f"{bname}_foot", foot, bname, m_bronze, location=(0.12, sy_sign * 0.44, 0.10), bevel=0.02)

    actions = rig.build_default_actions()
    return rig, actions, "#4be0ff"


# ---------------------------------------------------------------------------
# PILOT 3: terro_boss_fosso_r01 (128x128, Vigia da Fenda — Floating Obsidian Sentinel)
# ---------------------------------------------------------------------------

def build_terro_boss_fosso_r01(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("terro_boss_fosso_r01", archetype="obsidian_sentinel")
    rig.define_bones({
        "root": ((0.0, 0.0, 1.2), (0.0, 0.0, 1.6), None),
        "chest": ((0.0, 0.0, 1.25), (0.0, 0.0, 2.30), "root"),
        "head": ((0.04, 0.0, 2.38), (0.08, 0.0, 3.02), "chest"),
        "arm_L": ((0.0, 0.72, 2.15), (0.28, 0.85, 1.15), "chest"),
        "arm_R": ((0.0, -0.72, 2.15), (0.28, -0.85, 1.15), "chest"),
        "weapon": ((0.28, -0.85, 1.15), (0.78, -0.85, 0.90), "arm_R"),
        "halo": ((-0.32, 0.0, 2.20), (-0.32, 0.0, 2.75), "chest"),
    })

    m_obs = mats.pbr("vig_obsidian", "#28324a", "#0b0e18", metallic=0.22, roughness=0.68, bump_strength=0.28, noise_scale=18.0)
    m_quartz = mats.pbr("vig_quartz", "#7f96b8", "#35455e", metallic=0.35, roughness=0.28, bump_strength=0.14)
    m_abyss = mats.emissive("vig_abyss", "#5ad8ff", strength=5.4)
    m_rift = mats.emissive("vig_rift", "#ff3c9c", strength=4.5)

    # Tapered floating obsidian monolith torso
    core_col = bm_lathe_profile([
        (0.08, 0.08, 0.25), (0.26, 0.28, 0.82), (0.48, 0.52, 1.56), (0.56, 0.62, 2.18), (0.32, 0.36, 2.42)
    ], segments=8)
    rig.add_part("torso_monolith", core_col, "chest", m_obs, bevel=0.025, smooth=False)

    # Jagged split rib plates with glowing rift core inside
    rift_core = _bm_uv_sphere(0.24, segs=12, rings=10)
    rig.add_part("abyss_core", rift_core, "chest", m_abyss, location=(0.34, 0.0, 1.78))
    rift_spine = bm_crystal(1.15, 0.14, sides=5)
    rig.add_part("rift_fissure", rift_spine, "chest", m_rift, location=(0.24, 0.0, 0.85), rotation_deg=(0, 8, 0))

    for sy_sign, side in [(1, "L"), (-1, "R")]:
        shroud = bm_armor_plate(0.46, 0.44, 0.88, curve=0.14, taper_top=1.18)
        rig.add_part(f"rib_slab_{side}", shroud, "chest", m_obs, location=(0.22, sy_sign * 0.42, 1.78), rotation_deg=(sy_sign * -12, 14, sy_sign * -26), bevel=0.02, smooth=False)
        edge_trim = bm_blade(0.68, 0.16, 0.06, curve_x=-0.08)
        rig.add_part(f"shoulder_fin_{side}", edge_trim, "chest", m_quartz, location=(-0.10, sy_sign * 0.68, 2.18), rotation_deg=(sy_sign * 34, -22, 0), smooth=False)

    # Split Obsidian Mask Head with Piercing Cyclops Eye & Crown Shards
    mask_l = bm_armor_plate(0.32, 0.24, 0.66, curve=0.06, taper_top=0.65)
    rig.add_part("mask_L", mask_l, "head", m_obs, location=(0.14, 0.15, 2.68), rotation_deg=(0, 8, -12), bevel=0.015, smooth=False)
    mask_r = bm_armor_plate(0.32, 0.24, 0.66, curve=0.06, taper_top=0.65)
    rig.add_part("mask_R", mask_r, "head", m_obs, location=(0.14, -0.15, 2.68), rotation_deg=(0, 8, 12), bevel=0.015, smooth=False)
    eye = _bm_uv_sphere(0.11, segs=10, rings=8)
    rig.add_part("abyss_eye", eye, "head", m_abyss, location=(0.28, 0.0, 2.68))

    for ci, (ang_y, ang_x, h) in enumerate([(-24, -10, 0.52), (24, 12, 0.58), (0, -28, 0.46)]):
        sh = bm_crystal(h, 0.08, sides=5)
        rig.add_part(f"crown_shard_{ci}", sh, "head", m_quartz, location=(-0.02, ang_y * 0.008, 2.94), rotation_deg=(ang_y, ang_x, 0), smooth=False)

    # 4 Orbiting Floating Obsidian Obelisks on Halo Bone
    for i, ang in enumerate((38, 142, 218, 322)):
        rad = math.radians(ang)
        py = math.cos(rad) * 1.12
        pz = 2.15 + math.sin(rad) * 0.92
        ob = bm_crystal(0.56, 0.12, sides=4)
        rig.add_part(f"orbit_shard_{i}", ob, "halo", m_obs, location=(-0.38, py, pz), rotation_deg=(ang * 0.15, 18, 0), smooth=False)
        ocore = bm_crystal(0.28, 0.06, sides=4)
        rig.add_part(f"orbit_core_{i}", ocore, "halo", m_rift if i % 2 else m_abyss, location=(-0.34, py, pz + 0.16), rotation_deg=(ang * 0.15, 18, 0))

    # Elongated Spectral-Stone Clawed Arms
    for sy_sign, bname, has_glaive in [(1, "arm_L", False), (-1, "arm_R", True)]:
        arm = bm_tapered_tube([
            ((0.0, sy_sign * 0.68, 2.12), 0.16, 0.16),
            ((0.18, sy_sign * 0.86, 1.62), 0.14, 0.14),
            ((0.32, sy_sign * 0.82, 1.12), 0.17, 0.15),
        ], segments=8)
        rig.add_part(f"{bname}_mesh", arm, bname, m_obs, smooth=False)
        for ci, off in enumerate((-0.07, 0.0, 0.07)):
            cl = bm_blade(0.38, 0.075, 0.04, curve_x=0.10)
            rig.add_part(f"{bname}_claw_{ci}", cl, bname, m_quartz, location=(0.34, sy_sign * 0.82 + off, 1.06), rotation_deg=(0, 148, 0))
        if has_glaive:
            gl = bm_blade(0.95, 0.14, 0.05, curve_x=0.12)
            rig.add_part("rift_glaive", gl, "weapon", m_abyss, location=(0.36, -0.84, 1.10), rotation_deg=(0, 108, 0))

    actions = rig.build_default_actions()
    return rig, actions, "#5ad8ff"


# ---------------------------------------------------------------------------
# PILOT 4: arena_b6_phoenix (128x128, Soltravi — Celestial Multi-Wing Firebird)
# ---------------------------------------------------------------------------

def build_arena_b6_phoenix(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("arena_b6_phoenix", archetype="avian")
    rig.define_bones({
        "root": ((0.0, 0.0, 1.3), (0.0, 0.0, 1.7), None),
        "chest": ((0.0, 0.0, 1.25), (0.18, 0.0, 2.15), "root"),
        "head": ((0.22, 0.0, 2.25), (0.58, 0.0, 2.65), "chest"),
        "jaw": ((0.48, 0.0, 2.48), (0.76, 0.0, 2.42), "head"),
        "wing_L": ((0.02, 0.34, 1.98), (-0.18, 1.55, 2.68), "chest"),
        "wing_R": ((0.02, -0.34, 1.98), (-0.18, -1.55, 2.68), "chest"),
        "leg_L": ((0.02, 0.22, 1.20), (0.14, 0.24, 0.56), "root"),
        "leg_R": ((0.02, -0.22, 1.20), (0.14, -0.24, 0.56), "root"),
        "tail_0": ((-0.26, 0.0, 1.32), (-1.15, 0.0, 0.42), "root"),
    })

    m_gold = mats.pbr("phx_gold", "#f2c14e", "#7d4c14", metallic=0.62, roughness=0.34, bump_strength=0.10)
    m_crim = mats.pbr("phx_crimson", "#cc3224", "#5c1212", metallic=0.22, roughness=0.45, sheen=0.45, bump_strength=0.16)
    m_ember = mats.emissive("phx_ember", "#ff8428", strength=3.6)
    m_solar = mats.emissive("phx_solar", "#ffd85a", strength=4.2)

    # Sculpted Avian Torso & Curved Majestic Neck
    body = bm_tapered_tube([
        ((-0.26, 0.0, 1.34), 0.24, 0.22),
        ((0.0, 0.0, 1.66), 0.36, 0.32),
        ((0.16, 0.0, 2.02), 0.30, 0.28),
        ((0.26, 0.0, 2.34), 0.17, 0.16),
    ], segments=14)
    rig.add_part("avian_body", body, "chest", m_crim, subsurf=1, secondary_bone=("root", 0.3, "Z"))

    # Golden Armor Breastplate & Solar Heart Core
    breast = bm_armor_plate(0.46, 0.46, 0.56, curve=0.14, taper_top=0.82)
    rig.add_part("breast_gold", breast, "chest", m_gold, location=(0.24, 0.0, 1.78), rotation_deg=(0, 16, 0), bevel=0.02)
    solar_core = _bm_uv_sphere(0.15, segs=12, rings=10)
    rig.add_part("solar_heart", solar_core, "chest", m_solar, location=(0.39, 0.0, 1.82))

    # Fierce Raptor Head, Hooked Golden Beak & Triple Flame Plume Crest
    skull = bm_tapered_tube([
        ((0.24, 0.0, 2.40), 0.16, 0.14),
        ((0.40, 0.0, 2.54), 0.14, 0.13),
        ((0.56, 0.0, 2.52), 0.09, 0.08),
    ], segments=12)
    rig.add_part("head_mesh", skull, "head", m_gold, bevel=0.01)

    beak_top = bm_blade(0.32, 0.10, 0.08, curve_x=-0.10)
    rig.add_part("beak_upper", beak_top, "head", m_gold, location=(0.54, 0.0, 2.53), rotation_deg=(0, 88, 0))
    beak_bot = bm_blade(0.22, 0.075, 0.055, curve_x=0.04)
    rig.add_part("beak_lower", beak_bot, "jaw", m_gold, location=(0.52, 0.0, 2.45), rotation_deg=(0, 98, 0))

    for sy_sign, side in [(1, "L"), (-1, "R")]:
        eye = _bm_uv_sphere(0.045, segs=8, rings=6)
        rig.add_part(f"eye_{side}", eye, "head", m_solar, location=(0.46, sy_sign * 0.11, 2.56))

    # 3 Arched Flame Crown Plumes
    for ci, (ang_y, sc, mat_c) in enumerate([(-22, 1.0, m_solar), (-44, 1.22, m_ember), (-68, 0.96, m_crim)]):
        plume = bm_blade(0.62 * sc, 0.15, 0.045, curve_x=-0.16)
        rig.add_part(f"crest_plume_{ci}", plume, "head", mat_c, location=(0.28, 0.0, 2.66), rotation_deg=(0, ang_y, 0))

    # Massive Broad-Fanned Eagle/Phoenix Wings (oriented wide to camera!)
    for sy_sign, bname in [(1, "wing_L"), (-1, "wing_R")]:
        w_arm = bm_tapered_tube([
            ((0.0, sy_sign * 0.28, 1.98), 0.12, 0.10),
            ((-0.24, sy_sign * 0.78, 2.34), 0.09, 0.08),
            ((-0.52, sy_sign * 1.26, 2.68), 0.06, 0.05),
        ], segments=10)
        rig.add_part(f"{bname}_arm", w_arm, bname, m_gold)

        for fi in range(7):
            frac = fi / 6.0
            span_x = -0.08 - frac * 0.56
            span_y = sy_sign * (0.36 + frac * 0.96)
            base_z = 2.00 + frac * 0.56
            f_len = 0.94 + math.sin(frac * math.pi * 0.85) * 0.68
            rot_x = sy_sign * (48 - frac * 18)
            rot_y = -28 + frac * 10
            rot_z = sy_sign * 42
            f_mat = m_solar if fi == 6 else (m_ember if fi in (4, 5) else m_crim)
            feather = bm_blade(f_len, 0.48, 0.055, curve_x=-0.16)
            rig.add_part(
                f"{bname}_primary_{fi}",
                feather,
                bname,
                f_mat,
                location=(span_x, span_y, base_z),
                rotation_deg=(rot_x, rot_y, rot_z),
                secondary_bone=("chest", 0.12, "Y"),
            )

        for ci in range(4):
            cf = ci / 3.0
            cov = bm_blade(0.62, 0.34, 0.05, curve_x=-0.10)
            rig.add_part(
                f"{bname}_covert_{ci}",
                cov,
                bname,
                m_gold,
                location=(-0.06 - cf * 0.24, sy_sign * (0.34 + cf * 0.64), 2.04 + cf * 0.38),
                rotation_deg=(sy_sign * (42 - cf * 12), -24, sy_sign * 40),
            )

    # Folded Golden Raptor Talons
    for sy_sign, bname in [(1, "leg_L"), (-1, "leg_R")]:
        leg = bm_tapered_tube([
            ((0.02, sy_sign * 0.22, 1.24), 0.13, 0.13),
            ((0.18, sy_sign * 0.24, 0.96), 0.08, 0.08),
            ((0.06, sy_sign * 0.24, 0.72), 0.06, 0.06),
        ], segments=10)
        rig.add_part(f"{bname}_mesh", leg, bname, m_gold)
        for ci, cy in enumerate((-0.06, 0.0, 0.06)):
            cl = bm_blade(0.24, 0.055, 0.03, curve_x=0.08)
            rig.add_part(f"{bname}_talon_{ci}", cl, bname, m_gold, location=(0.08, sy_sign * 0.24 + cy, 0.70), rotation_deg=(0, 118, 0))

    # 3 Wide-Fanned Flowing Solar Tail Ribbons
    for ti, (y_off, spread_x, spread_z, mat_t, t_len) in enumerate([
        (-0.28, -22, -108, m_crim, 1.25),
        (0.0, 0, -126, m_gold, 1.48),
        (0.28, 22, -140, m_ember, 1.22),
    ]):
        tail_f = bm_blade(t_len, 0.28, 0.045, curve_x=-0.22)
        rig.add_part(f"tail_plume_{ti}", tail_f, "tail_0", mat_t, location=(-0.22, y_off * 0.5, 1.34), rotation_deg=(spread_x, spread_z, 0))

    actions = rig.build_default_actions()
    return rig, actions, "#ff9e36"


PILOT_REGISTRY = {
    "lobo_magitek": {"fn": build_lobo_magitek, "cell": 64, "floating": False, "palette": 24},
    "colosso_magitek": {"fn": build_colosso_magitek, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_fosso_r01": {"fn": build_terro_boss_fosso_r01, "cell": 128, "floating": True, "palette": 26},
    "arena_b6_phoenix": {"fn": build_arena_b6_phoenix, "cell": 128, "floating": True, "palette": 26},
}
