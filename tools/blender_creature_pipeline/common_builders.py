"""Dedicated Blender 5.3 procedural 3D builders for the 6 Common Campaign enemies (64x64, Wave C1)."""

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
from pilot_builders import _bm_box, _bm_cone, _bm_uv_sphere


def _biped_bones(h_scale: float = 1.0):
    s = h_scale
    return {
        "root": ((0.0, 0.0, 0.72 * s), (0.0, 0.0, 0.96 * s), None),
        "chest": ((0.0, 0.0, 0.84 * s), (0.0, 0.0, 1.48 * s), "root"),
        "head": ((0.02, 0.0, 1.50 * s), (0.05, 0.0, 1.88 * s), "chest"),
        "arm_L": ((0.0, 0.36 * s, 1.40 * s), (0.14, 0.44 * s, 0.88 * s), "chest"),
        "arm_R": ((0.0, -0.36 * s, 1.40 * s), (0.14, -0.44 * s, 0.88 * s), "chest"),
        "weapon": ((0.18, -0.44 * s, 0.88 * s), (0.64, -0.44 * s, 0.96 * s), "arm_R"),
        "leg_L": ((0.0, 0.19 * s, 0.78 * s), (0.0, 0.20 * s, 0.05), "root"),
        "leg_R": ((0.0, -0.19 * s, 0.78 * s), (0.0, -0.20 * s, 0.05), "root"),
    }


def build_soldado_imperial(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("soldado_imperial", archetype="biped")
    rig.define_bones(_biped_bones(1.0))

    m_steel = mats.pbr("imp_steel", "#687da3", "#263042", metallic=0.58, roughness=0.34, bump_strength=0.14)
    m_trim = mats.pbr("imp_trim", "#b8c4da", "#4f5e78", metallic=0.65, roughness=0.28)
    m_cape = mats.pbr("imp_cape", "#9e2a34", "#461116", metallic=0.12, roughness=0.70, sheen=0.4)
    m_visor = mats.emissive("imp_visor", "#ff9c42", strength=4.6)

    torso = bm_lathe_profile([(0.20, 0.26, 0.72), (0.26, 0.34, 1.08), (0.28, 0.36, 1.42), (0.18, 0.22, 1.54)], segments=12)
    rig.add_part("torso", torso, "chest", m_steel, bevel=0.015)

    # Flowing crimson cape at back (-X)
    cape = bm_armor_plate(0.10, 0.56, 1.15, curve=0.12, taper_top=0.68)
    rig.add_part("cape", cape, "chest", m_cape, location=(-0.26, 0.0, 0.92), rotation_deg=(0, -14, 0), secondary_bone=("root", 0.35, "Z"))

    # Double-tiered Left Pauldron + Regular Right Pauldron
    pL1 = bm_armor_plate(0.34, 0.36, 0.32, curve=0.08)
    rig.add_part("pauldron_L1", pL1, "chest", m_trim, location=(0.0, 0.42, 1.44), rotation_deg=(18, 0, 0), bevel=0.015)
    pL2 = bm_armor_plate(0.26, 0.28, 0.26, curve=0.06)
    rig.add_part("pauldron_L2", pL2, "chest", m_steel, location=(0.0, 0.48, 1.54), rotation_deg=(24, 0, 0), bevel=0.01)
    pR = bm_armor_plate(0.28, 0.28, 0.26, curve=0.06)
    rig.add_part("pauldron_R", pR, "chest", m_steel, location=(0.0, -0.38, 1.42), rotation_deg=(-18, 0, 0), bevel=0.01)

    # Closed Barbute Helmet + Glowing T-Visor
    helm = bm_lathe_profile([(0.17, 0.18, 0.0), (0.21, 0.22, 0.16), (0.18, 0.19, 0.32), (0.08, 0.08, 0.40)], segments=12)
    rig.add_part("helmet", helm, "head", m_steel, location=(0.03, 0.0, 1.52), bevel=0.01)
    visor_h = _bm_box(0.08, 0.24, 0.04)
    rig.add_part("visor_h", visor_h, "head", m_visor, location=(0.20, 0.0, 1.72))
    visor_v = _bm_box(0.08, 0.05, 0.12)
    rig.add_part("visor_v", visor_v, "head", m_visor, location=(0.20, 0.0, 1.66))
    crest = bm_blade(0.24, 0.08, 0.05, curve_x=-0.05)
    rig.add_part("helm_crest", crest, "head", m_cape, location=(0.0, 0.0, 1.88), rotation_deg=(0, -34, 0))

    # Left Arm + Rectangular Tower Shield
    armL = bm_tapered_tube([((0.0, 0.36, 1.38), 0.10, 0.10), ((0.14, 0.44, 0.90), 0.10, 0.10)], segments=10)
    rig.add_part("arm_L", armL, "arm_L", m_steel)
    shield = bm_armor_plate(0.10, 0.44, 0.78, curve=0.08, taper_top=0.92)
    rig.add_part("tower_shield", shield, "arm_L", m_trim, location=(0.28, 0.50, 1.02), rotation_deg=(0, 8, -28), bevel=0.015)
    sh_boss = _bm_uv_sphere(0.08, segs=10, rings=8)
    rig.add_part("shield_boss", sh_boss, "arm_L", m_visor, location=(0.35, 0.48, 1.02))

    # Right Arm + Long-Hafted Halberd
    armR = bm_tapered_tube([((0.0, -0.36, 1.38), 0.10, 0.10), ((0.16, -0.44, 0.88), 0.10, 0.10)], segments=10)
    rig.add_part("arm_R", armR, "arm_R", m_steel)
    haft = bm_tapered_tube([((-0.18, -0.44, 0.62), 0.04, 0.04), ((0.78, -0.44, 1.68), 0.04, 0.04)], segments=8)
    rig.add_part("halberd_haft", haft, "weapon", m_steel)
    axe_blade = bm_blade(0.42, 0.28, 0.04, curve_x=0.08)
    rig.add_part("halberd_axe", axe_blade, "weapon", m_trim, location=(0.62, -0.44, 1.48), rotation_deg=(0, 42, 0))
    spear_tip = bm_blade(0.36, 0.10, 0.04)
    rig.add_part("halberd_tip", spear_tip, "weapon", m_trim, location=(0.76, -0.44, 1.66), rotation_deg=(0, 42, 0))

    # Armored Greaves & Boots
    for sy_sign, bname in [(1, "leg_L"), (-1, "leg_R")]:
        leg = bm_tapered_tube([((0.0, sy_sign * 0.19, 0.78), 0.13, 0.13), ((0.02, sy_sign * 0.20, 0.12), 0.11, 0.11)], segments=10)
        rig.add_part(f"{bname}_greave", leg, bname, m_steel)
        boot = _bm_box(0.30, 0.22, 0.14)
        rig.add_part(f"{bname}_boot", boot, bname, m_trim, location=(0.06, sy_sign * 0.20, 0.08), bevel=0.01)

    actions = rig.build_default_actions()
    return rig, actions, "#ff9c42"


def build_arqueiro_imperial(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("arqueiro_imperial", archetype="biped")
    rig.define_bones(_biped_bones(0.96))

    m_moss = mats.pbr("arq_moss", "#3c6848", "#1a3022", metallic=0.10, roughness=0.68, sheen=0.35)
    m_leather = mats.pbr("arq_leather", "#8a5c32", "#3e2612", metallic=0.18, roughness=0.52)
    m_bow = mats.pbr("arq_bow", "#8ea2bc", "#354258", metallic=0.60, roughness=0.30)
    m_string = mats.emissive("arq_cyan", "#78f0ff", strength=5.0)

    torso = bm_lathe_profile([(0.16, 0.22, 0.68), (0.21, 0.28, 1.05), (0.22, 0.30, 1.38), (0.14, 0.18, 1.48)], segments=12)
    rig.add_part("tunic", torso, "chest", m_moss, bevel=0.01)

    # Diagonal Quiver on Back with 4 Fletched Arrows
    quiv = _bm_cone(0.09, 0.11, 0.68, segs=10)
    rig.add_part("quiver", quiv, "chest", m_leather, location=(-0.24, 0.16, 1.24), rotation_deg=(24, -18, 0))
    for ai, off in enumerate((-0.04, 0.0, 0.04)):
        fletch = bm_blade(0.22, 0.07, 0.03)
        rig.add_part(f"arrow_back_{ai}", fletch, "chest", m_string, location=(-0.34, 0.24 + off, 1.56), rotation_deg=(24, -18, 0))

    # Asymmetrical Ranger Hood & Glowing Eyes
    hood = bm_lathe_profile([(0.18, 0.20, 0.0), (0.22, 0.24, 0.18), (0.14, 0.16, 0.36), (0.04, 0.04, 0.46)], segments=12)
    rig.add_part("hood", hood, "head", m_moss, location=(0.0, 0.0, 1.44))
    hood_tip = bm_blade(0.28, 0.12, 0.08, curve_x=-0.10)
    rig.add_part("hood_tail", hood_tip, "head", m_moss, location=(-0.12, 0.0, 1.72), rotation_deg=(0, -72, 0))
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        eye = _bm_uv_sphere(0.036, segs=8, rings=6)
        rig.add_part(f"eye_{side}", eye, "head", m_string, location=(0.17, sy_sign * 0.06, 1.62))

    # Leather Left Pauldron & Arms
    sh = bm_armor_plate(0.26, 0.26, 0.22, curve=0.08)
    rig.add_part("pauldron", sh, "chest", m_leather, location=(0.0, 0.34, 1.36), rotation_deg=(16, 0, 0))
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.32, 1.34), 0.08, 0.08), ((0.22, sy_sign * 0.32, 1.08), 0.07, 0.07)], segments=8)
        rig.add_part(f"{bname}_mesh", arm, bname, m_moss)

    # Compound Magitek Recurve Bow + Glowing Ether String & Bolt
    bow_top = bm_blade(0.62, 0.09, 0.05, curve_x=-0.22)
    rig.add_part("bow_upper", bow_top, "weapon", m_bow, location=(0.48, -0.30, 1.12), rotation_deg=(0, 8, 0))
    bow_bot = bm_blade(0.62, 0.09, 0.05, curve_x=-0.22)
    rig.add_part("bow_lower", bow_bot, "weapon", m_bow, location=(0.48, -0.30, 1.10), rotation_deg=(0, 172, 0))
    bstring = bm_tapered_tube([((0.26, -0.30, 1.66), 0.015, 0.015), ((0.26, -0.30, 0.56), 0.015, 0.015)], segments=6)
    rig.add_part("bow_string", bstring, "weapon", m_string)
    bolt = bm_blade(0.68, 0.08, 0.03)
    rig.add_part("ether_bolt", bolt, "weapon", m_string, location=(0.24, -0.30, 1.11), rotation_deg=(0, 90, 0))

    for sy_sign, bname in [(1, "leg_L"), (-1, "leg_R")]:
        leg = bm_tapered_tube([((0.0, sy_sign * 0.16, 0.72), 0.10, 0.10), ((0.02, sy_sign * 0.16, 0.06), 0.08, 0.09)], segments=8)
        rig.add_part(f"{bname}_mesh", leg, bname, m_leather)

    actions = rig.build_default_actions()
    return rig, actions, "#78f0ff"


def build_automato_bronze(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("automato_bronze", archetype="biped")
    rig.define_bones(_biped_bones(1.04))

    m_brass = mats.pbr("auto_brass", "#d6a45c", "#68441c", metallic=0.64, roughness=0.32, bump_strength=0.14)
    m_iron = mats.pbr("auto_iron", "#4e5668", "#20242e", metallic=0.58, roughness=0.45)
    m_amber = mats.emissive("auto_amber", "#ffb838", strength=5.0)

    # Hunchback cylindrical riveted boiler torso
    barrel = bm_lathe_profile([(0.24, 0.28, 0.72), (0.34, 0.38, 1.12), (0.36, 0.40, 1.48), (0.20, 0.24, 1.64)], segments=14)
    rig.add_part("boiler_body", barrel, "chest", m_brass, bevel=0.02)
    belt = bm_lathe_profile([(0.36, 0.40, 1.10), (0.37, 0.41, 1.24)], segments=14)
    rig.add_part("rivet_band", belt, "chest", m_iron)

    # Exposed Spinning Gears mounted on Back/Shoulders
    g1 = bm_gear(0.28, 0.10, 0.07, teeth=9)
    rig.add_part("back_gear_L", g1, "chest", m_brass, location=(-0.28, 0.20, 1.56), rotation_deg=(0, 0, 90))
    g2 = bm_gear(0.22, 0.08, 0.07, teeth=8)
    rig.add_part("back_gear_R", g2, "chest", m_iron, location=(-0.26, -0.18, 1.72), rotation_deg=(0, 0, 90))

    # Recessed Cyclops Head Dome & Glowing Amber Lens
    dome = bm_lathe_profile([(0.20, 0.22, 0.0), (0.22, 0.24, 0.16), (0.14, 0.15, 0.28)], segments=12)
    rig.add_part("head_dome", dome, "head", m_iron, location=(0.06, 0.0, 1.56))
    eye_ring = bm_gear(0.11, 0.06, 0.06, teeth=8)
    rig.add_part("cyclops_bezel", eye_ring, "head", m_brass, location=(0.24, 0.0, 1.66), rotation_deg=(0, 0, 90))
    eye = _bm_uv_sphere(0.075, segs=10, rings=8)
    rig.add_part("cyclops_eye", eye, "head", m_amber, location=(0.26, 0.0, 1.66))

    # Thick Piston Arms + Hydraulic Warhammer
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.40, 1.44), 0.14, 0.14), ((0.16, sy_sign * 0.46, 0.88), 0.15, 0.15)], segments=10)
        rig.add_part(f"{bname}_piston", arm, bname, m_iron)
        cuff = _bm_cone(0.16, 0.15, 0.22, segs=10)
        rig.add_part(f"{bname}_cuff", cuff, bname, m_brass, location=(0.16, sy_sign * 0.46, 0.90))

    haft = bm_tapered_tube([((-0.08, -0.46, 0.88), 0.05, 0.05), ((0.64, -0.46, 0.92), 0.05, 0.05)], segments=8)
    rig.add_part("hammer_haft", haft, "weapon", m_iron)
    mhead = _bm_box(0.36, 0.36, 0.56)
    rig.add_part("hammer_block", mhead, "weapon", m_brass, location=(0.66, -0.46, 0.92), bevel=0.02)
    mglow = _bm_uv_sphere(0.10, segs=8, rings=6)
    rig.add_part("hammer_furnace", mglow, "weapon", m_amber, location=(0.68, -0.46, 1.18))

    for sy_sign, bname in [(1, "leg_L"), (-1, "leg_R")]:
        leg = bm_tapered_tube([((0.0, sy_sign * 0.20, 0.78), 0.14, 0.14), ((0.0, sy_sign * 0.20, 0.10), 0.16, 0.16)], segments=10)
        rig.add_part(f"{bname}_pillar", leg, bname, m_brass)

    actions = rig.build_default_actions()
    return rig, actions, "#ffb838"


def build_sentinela_magitek(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("sentinela_magitek", archetype="biped")
    rig.define_bones(_biped_bones(1.02))

    m_cobalt = mats.pbr("sent_cobalt", "#4270b8", "#182c50", metallic=0.60, roughness=0.30)
    m_silver = mats.pbr("sent_silver", "#dce6f8", "#6d80a0", metallic=0.58, roughness=0.25)
    m_ether = mats.emissive("sent_ether", "#4be0ff", strength=5.2)

    torso = bm_lathe_profile([(0.16, 0.20, 0.78), (0.22, 0.30, 1.18), (0.24, 0.32, 1.48), (0.14, 0.18, 1.56)], segments=12)
    rig.add_part("cuirass", torso, "chest", m_cobalt, bevel=0.015)

    for sy_sign, side in [(1, "L"), (-1, "R")]:
        wing_p = bm_blade(0.42, 0.16, 0.05, curve_x=-0.06)
        rig.add_part(f"wing_pauldron_{side}", wing_p, "chest", m_silver, location=(-0.02, sy_sign * 0.34, 1.46), rotation_deg=(sy_sign * 34, -22, 0))

    helm = bm_lathe_profile([(0.15, 0.16, 0.0), (0.18, 0.19, 0.18), (0.12, 0.13, 0.38)], segments=12)
    rig.add_part("helm", helm, "head", m_cobalt, location=(0.02, 0.0, 1.54))
    plume = bm_blade(0.46, 0.14, 0.05, curve_x=-0.16)
    rig.add_part("silver_plume", plume, "head", m_silver, location=(-0.02, 0.0, 1.88), rotation_deg=(0, -32, 0))
    visor = _bm_box(0.08, 0.20, 0.04)
    rig.add_part("visor", visor, "head", m_ether, location=(0.18, 0.0, 1.70))

    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.34, 1.42), 0.09, 0.09), ((0.18, sy_sign * 0.42, 0.90), 0.08, 0.08)], segments=10)
        rig.add_part(f"{bname}_mesh", arm, bname, m_cobalt)

    # Triple-Pronged Glowing Ether Trident Lance
    haft = bm_tapered_tube([((-0.24, -0.42, 0.76), 0.036, 0.036), ((0.88, -0.42, 1.38), 0.04, 0.04)], segments=8)
    rig.add_part("lance_haft", haft, "weapon", m_silver)
    for pi, py in enumerate((-0.09, 0.0, 0.09)):
        prong = bm_blade(0.42 if pi == 1 else 0.28, 0.08, 0.035)
        rig.add_part(f"lance_prong_{pi}", prong, "weapon", m_ether, location=(0.86, -0.42 + py, 1.38), rotation_deg=(0, 62, 0))

    for sy_sign, bname in [(1, "leg_L"), (-1, "leg_R")]:
        leg = bm_tapered_tube([((0.0, sy_sign * 0.18, 0.78), 0.11, 0.11), ((0.02, sy_sign * 0.18, 0.06), 0.09, 0.09)], segments=10)
        rig.add_part(f"{bname}_mesh", leg, bname, m_cobalt)

    actions = rig.build_default_actions()
    return rig, actions, "#4be0ff"


def build_mago_sombrio(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("mago_sombrio", archetype="biped")
    rig.define_bones(_biped_bones(0.98))

    m_robe = mats.pbr("mag_robe", "#5e388a", "#1e1432", metallic=0.10, roughness=0.72, sheen=0.45)
    m_trim = mats.pbr("mag_gold", "#c8a048", "#584018", metallic=0.58, roughness=0.36)
    m_shadow = mats.pbr("mag_void", "#14101c", "#08060c", metallic=0.05, roughness=0.85)
    m_violet = mats.emissive("mag_violet", "#d46cff", strength=5.4)

    # Tattered Long Warlock Robe Skirt + Chest
    robe = bm_lathe_profile([(0.34, 0.36, 0.06), (0.28, 0.30, 0.68), (0.22, 0.26, 1.15), (0.24, 0.28, 1.44), (0.14, 0.16, 1.54)], segments=14)
    rig.add_part("warlock_robe", robe, "chest", m_robe, secondary_bone=("root", 0.5, "Z"))
    collar = bm_armor_plate(0.32, 0.42, 0.24, curve=0.10)
    rig.add_part("rune_stole", collar, "chest", m_trim, location=(0.10, 0.0, 1.40), rotation_deg=(0, 16, 0))

    # Shadowed Void Face & Wide Crooked Witch/Warlock Hat
    face = _bm_uv_sphere(0.15, segs=10, rings=8)
    rig.add_part("void_face", face, "head", m_shadow, location=(0.02, 0.0, 1.62))
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        eye = _bm_uv_sphere(0.04, segs=8, rings=6)
        rig.add_part(f"eye_{side}", eye, "head", m_violet, location=(0.15, sy_sign * 0.06, 1.64))

    brim = bm_lathe_profile([(0.44, 0.44, 1.72), (0.20, 0.20, 1.80), (0.14, 0.14, 2.02), (0.04, 0.04, 2.28)], segments=14)
    rig.add_part("wizard_hat", brim, "head", m_robe, rotation_deg=(0, -8, 0))
    hat_tip = bm_blade(0.34, 0.14, 0.10, curve_x=-0.16)
    rig.add_part("hat_crooked_tip", hat_tip, "head", m_robe, location=(-0.04, 0.0, 2.22), rotation_deg=(0, -68, 0))

    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        sleeve = bm_tapered_tube([((0.0, sy_sign * 0.30, 1.38), 0.11, 0.11), ((0.18, sy_sign * 0.40, 0.88), 0.14, 0.12)], segments=10)
        rig.add_part(f"{bname}_sleeve", sleeve, bname, m_robe)

    # Arcane Staff with Orbiting Violet Crystal
    staff = bm_tapered_tube([((0.20, -0.42, 0.12), 0.036, 0.036), ((0.28, -0.42, 1.76), 0.042, 0.042)], segments=8)
    rig.add_part("staff_shaft", staff, "weapon", m_trim)
    cage = bm_gear(0.16, 0.11, 0.05, teeth=6)
    rig.add_part("staff_cage", cage, "weapon", m_trim, location=(0.28, -0.42, 1.88), rotation_deg=(0, 0, 90))
    orb = bm_crystal(0.28, 0.09, sides=6)
    rig.add_part("staff_crystal", orb, "weapon", m_violet, location=(0.28, -0.42, 1.74))

    for sy_sign, bname in [(1, "leg_L"), (-1, "leg_R")]:
        boot = _bm_box(0.20, 0.14, 0.12)
        rig.add_part(f"{bname}_boot", boot, bname, m_shadow, location=(0.06, sy_sign * 0.14, 0.06))

    actions = rig.build_default_actions()
    return rig, actions, "#d46cff"


def build_espectro_eter(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("espectro_eter", archetype="floating")
    rig.define_bones({
        "root": ((0.0, 0.0, 0.9), (0.0, 0.0, 1.2), None),
        "chest": ((0.0, 0.0, 0.95), (0.0, 0.0, 1.60), "root"),
        "head": ((0.04, 0.0, 1.64), (0.08, 0.0, 2.02), "chest"),
        "arm_L": ((0.0, 0.38, 1.50), (0.22, 0.48, 0.88), "chest"),
        "arm_R": ((0.0, -0.38, 1.50), (0.22, -0.48, 0.88), "chest"),
        "weapon": ((0.22, -0.48, 0.88), (0.58, -0.48, 0.88), "arm_R"),
        "halo": ((-0.18, 0.0, 1.52), (-0.18, 0.0, 1.86), "chest"),
    })

    m_ect = mats.pbr("esp_ecto", "#4ca0dc", "#142a46", metallic=0.18, roughness=0.35, sheen=0.6)
    m_bone = mats.pbr("esp_bone", "#b4d2e8", "#48627a", metallic=0.15, roughness=0.45)
    m_orb = mats.emissive("esp_orb", "#bceeff", strength=5.5)

    # Footless Twisting Spectral Tail-Body
    wisp = bm_tapered_tube([
        ((-0.24, 0.0, 0.22), 0.04, 0.04),
        ((-0.10, 0.0, 0.56), 0.14, 0.14),
        ((0.0, 0.0, 0.98), 0.26, 0.28),
        ((0.04, 0.0, 1.48), 0.28, 0.32),
    ], segments=12)
    rig.add_part("spectral_body", wisp, "chest", m_ect, secondary_bone=("root", 0.45, "Z"))

    # Exposed Floating Rib Cage
    for ri, rz in enumerate((1.16, 1.28, 1.40)):
        rib = bm_armor_plate(0.32, 0.44 - ri * 0.02, 0.075, curve=0.10)
        rig.add_part(f"rib_{ri}", rib, "chest", m_bone, location=(0.08, 0.0, rz))

    # Hooded Skull Mask & Ice-Blue Eyes
    cowl = bm_lathe_profile([(0.20, 0.22, 0.0), (0.24, 0.24, 0.18), (0.16, 0.18, 0.38)], segments=12)
    rig.add_part("cowl", cowl, "head", m_ect, location=(0.02, 0.0, 1.62))
    skull = _bm_uv_sphere(0.14, segs=10, rings=8)
    rig.add_part("skull_face", skull, "head", m_bone, location=(0.09, 0.0, 1.76))
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        eye = _bm_uv_sphere(0.038, segs=8, rings=6)
        rig.add_part(f"eye_{side}", eye, "head", m_orb, location=(0.21, sy_sign * 0.055, 1.78))

    # Long Clawed Spectral Hands
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.34, 1.46), 0.09, 0.09), ((0.22, sy_sign * 0.46, 0.94), 0.06, 0.06)], segments=8)
        rig.add_part(f"{bname}_wisp", arm, bname, m_ect)
        for ci, cy in enumerate((-0.04, 0.0, 0.04)):
            cl = bm_blade(0.24, 0.045, 0.025, curve_x=0.06)
            rig.add_part(f"{bname}_claw_{ci}", cl, bname, m_orb if bname == "arm_R" else m_bone, location=(0.24, sy_sign * 0.46 + cy, 0.90), rotation_deg=(0, 136, 0))

    # 3 Orbiting Arcane Soul Orbs on Halo Bone
    for oi, ang in enumerate((30, 150, 270)):
        rad = math.radians(ang)
        py = math.cos(rad) * 0.56
        pz = 1.56 + math.sin(rad) * 0.42
        orb = _bm_uv_sphere(0.085, segs=10, rings=8)
        rig.add_part(f"soul_orb_{oi}", orb, "halo", m_orb, location=(-0.18, py, pz))

    actions = rig.build_default_actions()
    return rig, actions, "#bceeff"


COMMON_REGISTRY = {
    "soldado_imperial": {"fn": build_soldado_imperial, "cell": 64, "floating": False, "palette": 24},
    "arqueiro_imperial": {"fn": build_arqueiro_imperial, "cell": 64, "floating": False, "palette": 24},
    "automato_bronze": {"fn": build_automato_bronze, "cell": 64, "floating": False, "palette": 24},
    "sentinela_magitek": {"fn": build_sentinela_magitek, "cell": 64, "floating": False, "palette": 24},
    "mago_sombrio": {"fn": build_mago_sombrio, "cell": 64, "floating": False, "palette": 24},
    "espectro_eter": {"fn": build_espectro_eter, "cell": 64, "floating": True, "palette": 24},
}
