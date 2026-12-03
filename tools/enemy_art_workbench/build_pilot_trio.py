"""Build the 3 ETAPA 1 Pilot Creatures in Blender 5.3 (`hd2d_enemy_studio.blend`).

1. soldado_imperial (64x64, biped_humanoid)
2. espectro_eter    (64x64, floating_arcane)
3. colosso_magitek  (128x128, colossus_mech)

Run:
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --gpu-backend opengl \
      --python "tools/enemy_art_workbench/build_pilot_trio.py"
"""

import math
import os
import sys
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2d_rig_kit as kit


# ============================================================================
# 1. SOLDADO IMPERIAL (64x64 — Dark Fantasy Imperial Halberdier + Buckler + Cape)
# ============================================================================
def build_soldado_imperial() -> None:
    kit.open_studio_template(is_boss=False, x_offset=0.16, foot_margin_px=4.5)

    # Hue-shifted 4-band palettes (Valenfort dark steel, crimson cloak, aged brass, amber visor)
    m_steel = kit.make_toon_mat("SI_Steel", "#1d2138", "#3a4566", "#6d7d9e", "#dce6f5", "#9ecaff", 0.45)
    m_iron = kit.make_toon_mat("SI_DarkIron", "#151629", "#272a42", "#444b66", "#7a849e", "#82a8e8", 0.35)
    m_cape = kit.make_toon_mat("SI_CrimsonCape", "#3b1024", "#781a30", "#bf2e3e", "#f06e65", "#ffb099", 0.40)
    m_brass = kit.make_toon_mat("SI_Brass", "#38221d", "#6e4729", "#b58038", "#f2cf72", "#ffe6a6", 0.48)
    m_wood = kit.make_toon_mat("SI_Wood", "#26161c", "#472924", "#6e4230", "#9c674a", "#c4947a", 0.30)
    m_skin = kit.make_toon_mat("SI_ShadowSkin", "#2a1b2e", "#4d3545", "#7a5864", "#a8828b", "#bfa2a8", 0.25)
    m_visor = kit.make_toon_mat("SI_VisorGlow", "#8f3200", "#d66800", "#ff9e1c", "#ffe680", "#ffffff", 0.20, emissive_hex="#ffb32e")
    m_slash = kit.make_toon_mat("SI_SlashArc", "#7a2c14", "#cc5820", "#ffae3d", "#fff2b0", "#ffffff", 0.35, emissive_hex="#ffcc55")
    m_rune = kit.make_toon_mat("SI_RuneGlow", "#661224", "#b8253b", "#ff524f", "#ffd1a8", "#ffffff", 0.25, emissive_hex="#ff6b3d")

    arm = kit.create_armature("SoldadoImperial", rot_z_deg=-56.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.35)),
        ("pelvis", "root", (0, 0, 0.88), (0, 0, 1.05)),
        ("chest", "pelvis", (0, 0, 1.05), (0, 0, 1.62)),
        ("head", "chest", (0, 0, 1.64), (0, 0, 2.15)),
        ("cape", "chest", (-0.22, 0.08, 1.56), (-0.52, 0.25, 0.65)),
        ("arm_r", "chest", (0.04, -0.34, 1.52), (0.34, -0.44, 1.02)),
        ("weapon", "arm_r", (0.36, -0.45, 1.00), (0.95, -0.45, 1.65)),
        ("arm_l", "chest", (0.04, 0.34, 1.52), (0.28, 0.42, 1.08)),
        ("leg_r", "pelvis", (0.02, -0.18, 0.86), (0.06, -0.20, 0.04)),
        ("leg_l", "pelvis", (-0.04, 0.18, 0.86), (-0.04, 0.20, 0.04)),
    ])

    # Pelvis & Tassets (crimson/brass knightly skirt armor)
    pelvis = kit.add_beveled_armor_plate("SI_Pelvis", (0.0, 0.0, 0.94), (0.50, 0.48, 0.26), 0.04, taper_top_x=0.92, mat=m_iron)
    kit.bind_to_bone(pelvis, arm, "pelvis")
    belt = kit.add_beveled_armor_plate("SI_Belt", (0.02, -0.02, 1.05), (0.52, 0.50, 0.10), 0.02, mat=m_brass)
    kit.bind_to_bone(belt, arm, "pelvis")
    tasset_f = kit.add_beveled_armor_plate("SI_TassetF", (0.16, -0.18, 0.80), (0.24, 0.18, 0.28), 0.03, (8, -12, 0), 0.85, mat=m_cape)
    kit.bind_to_bone(tasset_f, arm, "pelvis")
    tasset_b = kit.add_beveled_armor_plate("SI_TassetB", (-0.16, 0.16, 0.80), (0.24, 0.18, 0.28), 0.03, (-8, 12, 0), 0.85, mat=m_cape)
    kit.bind_to_bone(tasset_b, arm, "pelvis")

    # Chest Cuirass + Gorget + Shoulder Mantle
    cuirass = kit.add_beveled_armor_plate("SI_Cuirass", (0.03, -0.02, 1.36), (0.56, 0.56, 0.54), 0.06, taper_top_x=1.15, taper_top_y=1.12, mat=m_steel)
    kit.bind_to_bone(cuirass, arm, "chest")
    breast_trim = kit.add_beveled_armor_plate("SI_ChestTrim", (0.14, -0.22, 1.40), (0.34, 0.18, 0.30), 0.03, (0, -8, 0), mat=m_brass)
    kit.bind_to_bone(breast_trim, arm, "chest")
    gorget = kit.add_lofted_tube("SI_Gorget", [((0, 0, 1.58), 0.24, 0.24), ((0, 0, 1.70), 0.20, 0.20)], 10, mat=m_iron)
    kit.bind_to_bone(gorget, arm, "chest")

    # Iconic Imperial Sallet Helmet + Crimson Plume + Glowing Amber Visor
    helm = kit.add_dome_or_orb("SI_HelmDome", (0.02, -0.02, 1.92), (0.32, 0.30, 0.31), segments=12, rings=8, hemi_z_cut=-0.35, mat=m_steel)
    kit.bind_to_bone(helm, arm, "head")
    neck_guard = kit.add_beveled_armor_plate("SI_HelmTail", (-0.22, 0.04, 1.80), (0.26, 0.34, 0.18), 0.03, (0, 26, 0), mat=m_iron)
    kit.bind_to_bone(neck_guard, arm, "head")
    face_shadow = kit.add_dome_or_orb("SI_FaceShadow", (0.08, -0.10, 1.86), (0.20, 0.18, 0.18), segments=10, rings=6, mat=m_skin)
    kit.bind_to_bone(face_shadow, arm, "head")
    visor_brow = kit.add_beveled_armor_plate("SI_HelmBrow", (0.18, -0.18, 1.93), (0.24, 0.26, 0.09), 0.02, (0, -14, -20), mat=m_brass)
    kit.bind_to_bone(visor_brow, arm, "head")
    visor_eye = kit.add_beveled_armor_plate("SI_VisorEye", (0.22, -0.22, 1.87), (0.12, 0.14, 0.06), 0.01, (0, 0, -20), mat=m_visor)
    kit.bind_to_bone(visor_eye, arm, "head")
    plume = kit.add_lofted_tube("SI_Plume", [
        ((-0.02, 0.0, 2.20), 0.07, 0.07),
        ((-0.24, 0.06, 2.34), 0.11, 0.09),
        ((-0.52, 0.12, 2.24), 0.08, 0.07),
        ((-0.72, 0.16, 2.02), 0.03, 0.03),
    ], 8, mat=m_cape)
    kit.bind_to_bone(plume, arm, "head")

    # Billowing Crimson Cloak (sweeps cleanly behind left silhouette)
    cape_mesh = kit.add_cape_or_cloth("SI_Cloak", [
        [(-0.20, -0.18, 1.58), (-0.24, 0.05, 1.60), (-0.20, 0.26, 1.58)],
        [(-0.42, -0.20, 1.18), (-0.48, 0.08, 1.20), (-0.44, 0.34, 1.15)],
        [(-0.66, -0.18, 0.68), (-0.76, 0.12, 0.64), (-0.68, 0.42, 0.70)],
        [(-0.84, -0.14, 0.26), (-0.96, 0.15, 0.18), (-0.84, 0.48, 0.28)],
    ], thickness=0.055, mat=m_cape)
    kit.bind_to_bone(cape_mesh, arm, "cape")

    # Foreground Right Arm (-Y) + Spiked Pauldron + Long Halberd
    paul_r = kit.add_dome_or_orb("SI_PauldronR", (0.04, -0.36, 1.56), (0.24, 0.20, 0.18), 10, 6, hemi_z_cut=-0.2, mat=m_brass)
    kit.bind_to_bone(paul_r, arm, "arm_r")
    sp_r = kit.add_spike_or_claw("SI_SpikeR", (0.02, -0.44, 1.66), (-0.06, -0.14, 0.22), 0.05, mat=m_steel)
    kit.bind_to_bone(sp_r, arm, "arm_r")
    arm_r_tube = kit.add_lofted_tube("SI_ArmR", [
        ((0.04, -0.34, 1.50), 0.12, 0.12),
        ((0.20, -0.42, 1.26), 0.10, 0.10),
        ((0.36, -0.45, 1.02), 0.11, 0.11),
    ], 8, mat=m_iron)
    kit.bind_to_bone(arm_r_tube, arm, "arm_r")

    # Halberd (Heroic scale shaft + wide crescent axe head + pike spear + crimson tassel)
    shaft = kit.add_lofted_tube("SI_HalberdShaft", [
        ((-0.24, -0.46, 0.36), 0.045, 0.045),
        ((0.36, -0.45, 1.02), 0.045, 0.045),
        ((1.02, -0.42, 1.88), 0.048, 0.048),
    ], 8, mat=m_wood)
    kit.bind_to_bone(shaft, arm, "weapon")
    collar = kit.add_dome_or_orb("SI_HalberdCollar", (1.00, -0.42, 1.86), (0.09, 0.09, 0.11), 8, 6, mat=m_brass)
    kit.bind_to_bone(collar, arm, "weapon")
    pike = kit.add_spike_or_claw("SI_HalberdPike", (1.04, -0.42, 1.90), (0.30, 0.0, 0.42), 0.08, 6, mat=m_steel)
    kit.bind_to_bone(pike, arm, "weapon")
    axe_blade = kit.add_crescent_arc(
        "SI_HalberdAxe", radius_outer=0.38, radius_inner=0.14, arc_deg_start=-50, arc_deg_end=85,
        thickness=0.055, center=(0.94, -0.42, 1.84), rot_deg=(0, 42, 0), mat=m_steel
    )
    kit.bind_to_bone(axe_blade, arm, "weapon")
    tassel = kit.add_spike_or_claw("SI_HalberdTassel", (0.95, -0.42, 1.78), (-0.10, -0.02, -0.26), 0.065, 6, mat=m_cape)
    kit.bind_to_bone(tassel, arm, "weapon")

    # Background/Left Arm (+Y) + Kite Buckler Shield
    paul_l = kit.add_dome_or_orb("SI_PauldronL", (0.04, 0.34, 1.56), (0.24, 0.20, 0.18), 10, 6, hemi_z_cut=-0.2, mat=m_steel)
    kit.bind_to_bone(paul_l, arm, "arm_l")
    arm_l_tube = kit.add_lofted_tube("SI_ArmL", [
        ((0.04, 0.34, 1.50), 0.12, 0.12),
        ((0.20, 0.42, 1.24), 0.10, 0.10),
        ((0.30, 0.36, 1.06), 0.10, 0.10),
    ], 8, mat=m_iron)
    kit.bind_to_bone(arm_l_tube, arm, "arm_l")
    shield = kit.add_beveled_armor_plate("SI_Shield", (0.34, 0.30, 1.18), (0.14, 0.44, 0.62), 0.04, (0, 12, -25), taper_top_y=1.22, mat=m_steel)
    kit.bind_to_bone(shield, arm, "arm_l")
    shield_boss = kit.add_dome_or_orb("SI_ShieldBoss", (0.40, 0.24, 1.20), (0.10, 0.12, 0.16), 8, 6, mat=m_brass)
    kit.bind_to_bone(shield_boss, arm, "arm_l")

    # Armored Legs & Grounded Boots (Z = 0.0)
    for side, sgn, bname in (("R", -1.0, "leg_r"), ("L", 1.0, "leg_l")):
        y = 0.18 * sgn
        x_shift = 0.06 if side == "R" else -0.06
        leg = kit.add_lofted_tube(f"SI_Leg{side}", [
            ((x_shift, y, 0.88), 0.14, 0.14),
            ((x_shift + 0.02, y, 0.46), 0.13, 0.13),
            ((x_shift + 0.04, y, 0.12), 0.12, 0.12),
        ], 8, mat=m_iron)
        kit.bind_to_bone(leg, arm, bname)
        knee = kit.add_beveled_armor_plate(f"SI_Knee{side}", (x_shift + 0.10, y - 0.04, 0.50), (0.16, 0.18, 0.16), 0.03, mat=m_brass)
        kit.bind_to_bone(knee, arm, bname)
        boot = kit.add_beveled_armor_plate(f"SI_Boot{side}", (x_shift + 0.10, y - 0.02, 0.10), (0.30, 0.22, 0.20), 0.04, taper_top_x=0.82, mat=m_steel)
        kit.bind_to_bone(boot, arm, bname)

    # Action FX meshes shown only on Attack Phys (F14-15) and Windup/Magic (F11-12, 18-20)
    slash_arc = kit.add_crescent_arc(
        "SI_SlashFX", radius_outer=0.84, radius_inner=0.48, arc_deg_start=-48, arc_deg_end=82,
        thickness=0.06, center=(0.34, -0.16, 1.26), rot_deg=(12, 22, -10), mat=m_slash
    )
    kit.bind_to_bone(slash_arc, arm, "root")
    rune_ring = kit.add_torus_ring("SI_RuneFX", (0.88, -0.34, 1.38), 0.28, 0.055, (72, 12, -18), 16, 6, mat=m_rune)
    kit.bind_to_bone(rune_ring, arm, "root")

    # 28 Keyframed Discrete Poses (7 rows x 4 cols)
    poses = {}
    # Row 0: Idle (1..4)
    poses[1] = {"cape": {"rot": (0, 0, 0)}}
    poses[2] = {"pelvis": {"loc": (0, 0, -0.04)}, "chest": {"rot": (0, 4, 0)}, "cape": {"rot": (0, -6, 4)}, "weapon": {"rot": (0, 5, 0)}}
    poses[3] = {"pelvis": {"loc": (0, 0, -0.06)}, "chest": {"rot": (0, 6, 0)}, "cape": {"rot": (0, -10, -4)}, "weapon": {"rot": (0, 8, 0)}}
    poses[4] = {"pelvis": {"loc": (0, 0, -0.02)}, "chest": {"rot": (0, 2, 0)}, "cape": {"rot": (0, -3, 2)}, "weapon": {"rot": (0, 3, 0)}}

    # Row 1: Move / March (5..8)
    poses[5] = {"pelvis": {"loc": (0.04, 0, 0.04)}, "chest": {"rot": (0, 10, 0)}, "leg_r": {"rot": (0, -28, 0)}, "leg_l": {"rot": (0, 24, 0)}, "arm_r": {"rot": (0, 14, 0)}, "arm_l": {"rot": (0, -18, 0)}, "cape": {"rot": (0, -14, 0)}}
    poses[6] = {"pelvis": {"loc": (0.08, 0, -0.04)}, "chest": {"rot": (0, 14, 0)}, "leg_r": {"rot": (0, -10, 0)}, "leg_l": {"rot": (0, 8, 0)}, "arm_r": {"rot": (0, 8, 0)}, "cape": {"rot": (0, -18, 4)}}
    poses[7] = {"pelvis": {"loc": (0.04, 0, 0.04)}, "chest": {"rot": (0, 10, 0)}, "leg_r": {"rot": (0, 24, 0)}, "leg_l": {"rot": (0, -28, 0)}, "arm_r": {"rot": (0, -14, 0)}, "arm_l": {"rot": (0, 18, 0)}, "cape": {"rot": (0, -12, -4)}}
    poses[8] = {"pelvis": {"loc": (0.02, 0, -0.03)}, "chest": {"rot": (0, 6, 0)}, "leg_r": {"rot": (0, 6, 0)}, "leg_l": {"rot": (0, -6, 0)}, "cape": {"rot": (0, -8, 0)}}

    # Row 2: Windup / Telegraph (9..12)
    poses[9] = {"chest": {"rot": (0, -10, -8)}, "arm_r": {"rot": (0, -45, 0)}, "weapon": {"rot": (0, -25, 0)}, "arm_l": {"rot": (0, 15, 25)}}
    poses[10] = {"pelvis": {"loc": (-0.08, 0, -0.08)}, "chest": {"rot": (0, -18, -14)}, "arm_r": {"rot": (-12, -75, 0)}, "weapon": {"rot": (0, -35, 0)}, "arm_l": {"rot": (0, 22, 35)}, "cape": {"rot": (0, -16, 6)}}
    poses[11] = {"pelvis": {"loc": (-0.12, 0, -0.10)}, "chest": {"rot": (0, -24, -18)}, "arm_r": {"rot": (-18, -95, 0)}, "weapon": {"rot": (0, -42, 0)}, "arm_l": {"rot": (0, 26, 40)}, "cape": {"rot": (0, -22, 0)}}
    poses[12] = {"pelvis": {"loc": (-0.14, 0, -0.10)}, "chest": {"rot": (0, -26, -20)}, "arm_r": {"rot": (-20, -105, 0)}, "weapon": {"rot": (0, -45, 0)}, "arm_l": {"rot": (0, 28, 42)}, "cape": {"rot": (0, -26, -6)}}

    # Row 3: Attack Phys Halberd Cleave (13..16)
    poses[13] = {"pelvis": {"loc": (0.14, 0, -0.04)}, "chest": {"rot": (0, 16, 12)}, "leg_r": {"rot": (0, -26, 0)}, "leg_l": {"rot": (0, 26, 0)}, "arm_r": {"rot": (0, 22, 10)}, "weapon": {"rot": (0, 32, 0)}}
    poses[14] = {"pelvis": {"loc": (0.28, 0, -0.10)}, "chest": {"rot": (0, 30, 24)}, "leg_r": {"rot": (0, -34, 0)}, "leg_l": {"rot": (0, 34, 0)}, "arm_r": {"rot": (12, 68, 18)}, "weapon": {"rot": (0, 58, 0)}, "cape": {"rot": (0, -28, 0)}}
    poses[15] = {"pelvis": {"loc": (0.24, 0, -0.08)}, "chest": {"rot": (0, 24, 18)}, "leg_r": {"rot": (0, -28, 0)}, "leg_l": {"rot": (0, 28, 0)}, "arm_r": {"rot": (10, 58, 14)}, "weapon": {"rot": (0, 50, 0)}, "cape": {"rot": (0, -20, 4)}}
    poses[16] = {"pelvis": {"loc": (0.08, 0, -0.02)}, "chest": {"rot": (0, 10, 6)}, "arm_r": {"rot": (0, 18, 0)}, "weapon": {"rot": (0, 16, 0)}, "cape": {"rot": (0, -10, 0)}}

    # Row 4: Attack Magic / Rune Thrust (17..20)
    poses[17] = {"pelvis": {"loc": (-0.06, 0, -0.04)}, "chest": {"rot": (0, -8, 0)}, "arm_r": {"rot": (0, 20, -10)}, "weapon": {"rot": (0, 40, 0)}, "arm_l": {"rot": (0, -35, -15)}}
    poses[18] = {"pelvis": {"loc": (0.18, 0, -0.06)}, "chest": {"rot": (0, 20, 0)}, "leg_r": {"rot": (0, -24, 0)}, "leg_l": {"rot": (0, 22, 0)}, "arm_r": {"rot": (0, 48, 0)}, "weapon": {"rot": (0, 62, 0)}, "arm_l": {"rot": (0, -48, -22)}, "cape": {"rot": (0, -24, 0)}}
    poses[19] = {"pelvis": {"loc": (0.22, 0, -0.06)}, "chest": {"rot": (0, 22, 0)}, "leg_r": {"rot": (0, -26, 0)}, "leg_l": {"rot": (0, 24, 0)}, "arm_r": {"rot": (0, 54, 0)}, "weapon": {"rot": (0, 66, 0)}, "arm_l": {"rot": (0, -52, -24)}, "cape": {"rot": (0, -28, 4)}}
    poses[20] = {"pelvis": {"loc": (0.10, 0, -0.02)}, "chest": {"rot": (0, 10, 0)}, "arm_r": {"rot": (0, 25, 0)}, "weapon": {"rot": (0, 34, 0)}, "cape": {"rot": (0, -14, 0)}}

    # Row 5: Hit Stagger (21..24)
    poses[21] = {"pelvis": {"loc": (-0.16, 0, 0.04)}, "chest": {"rot": (0, -24, -12)}, "head": {"rot": (0, -20, 0)}, "arm_r": {"rot": (-25, -40, 0)}, "arm_l": {"rot": (25, -30, 35)}, "cape": {"rot": (0, 18, 0)}}
    poses[22] = {"pelvis": {"loc": (-0.26, 0, 0.0)}, "chest": {"rot": (0, -34, -18)}, "head": {"rot": (0, -28, 0)}, "arm_r": {"rot": (-35, -55, 0)}, "arm_l": {"rot": (35, -40, 45)}, "cape": {"rot": (0, 28, 0)}}
    poses[23] = {"pelvis": {"loc": (-0.18, 0, -0.04)}, "chest": {"rot": (0, -20, -10)}, "head": {"rot": (0, -15, 0)}, "arm_r": {"rot": (-20, -30, 0)}, "arm_l": {"rot": (20, -20, 25)}, "cape": {"rot": (0, 12, 0)}}
    poses[24] = {"pelvis": {"loc": (-0.06, 0, 0.0)}, "chest": {"rot": (0, -8, 0)}, "cape": {"rot": (0, 4, 0)}}

    # Row 6: Death Collapse (25..28)
    poses[25] = {"pelvis": {"loc": (-0.10, 0, -0.14)}, "chest": {"rot": (0, -22, 0)}, "leg_r": {"rot": (0, 28, 0)}, "leg_l": {"rot": (0, 22, 0)}, "arm_r": {"rot": (0, -20, 0)}, "cape": {"rot": (0, 14, 0)}}
    poses[26] = {"pelvis": {"loc": (-0.22, 0, -0.45)}, "chest": {"rot": (0, 42, 0)}, "head": {"rot": (0, 25, 0)}, "leg_r": {"rot": (0, 65, 0)}, "leg_l": {"rot": (0, 60, 0)}, "arm_r": {"rot": (0, 45, 0)}, "weapon": {"rot": (0, 35, 0)}}
    poses[27] = {"pelvis": {"loc": (-0.30, 0, -0.78), "rot": (0, 72, 0)}, "chest": {"rot": (0, 15, 0)}, "arm_r": {"rot": (0, 40, 0)}, "cape": {"rot": (0, -20, 0)}}
    poses[28] = {"root": {"scale": (0.85, 0.85, 0.18), "loc": (-0.32, 0, -0.02)}, "pelvis": {"loc": (-0.32, 0, -0.82), "rot": (0, 82, 0)}}

    kit.set_constant_keyframes(
        arm,
        poses,
        object_visibility={slash_arc: [14, 15], rune_ring: [11, 12, 18, 19, 20]},
    )
    kit.save_and_export("soldado_imperial")


# ============================================================================
# 2. ESPECTRO DO ÉTER (64x64 — Hovering Hooded Spectral Wraith + Ribcage + 3 Orbs)
# ============================================================================
def build_espectro_eter() -> None:
    kit.open_studio_template(is_boss=False, x_offset=0.12, foot_margin_px=4.5)

    m_hood = kit.make_toon_mat("EE_SpectralRobe", "#121536", "#213375", "#3864cc", "#7ab3ff", "#b5f0ff", 0.55)
    m_mantle = kit.make_toon_mat("EE_DeepMantle", "#110d29", "#201b4f", "#383482", "#6c73c4", "#96b8ff", 0.45)
    m_bone = kit.make_toon_mat("EE_PhantomBone", "#263159", "#516694", "#92b0d9", "#e0f3ff", "#ffffff", 0.50)
    m_void = kit.make_toon_mat("EE_HoodVoid", "#0c0c1f", "#141430", "#1e1f45", "#2e3166", "#455599", 0.15)
    m_eye = kit.make_toon_mat("EE_CyanEye", "#006b99", "#00b8e6", "#45f5ff", "#e0ffff", "#ffffff", 0.25, emissive_hex="#4cf6ff")
    m_orb_v = kit.make_toon_mat("EE_VioletOrb", "#420f70", "#7c26c9", "#bd5eff", "#f0ccff", "#ffffff", 0.30, emissive_hex="#c45eff")

    arm = kit.create_armature("EspectroEter", rot_z_deg=-56.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0.28), (0, 0, 0.70)),
        ("torso", "root", (0, 0, 1.05), (0, 0, 1.65)),
        ("head", "torso", (0, 0, 1.68), (0, 0, 2.25)),
        ("skirt", "root", (0, 0, 1.05), (0, 0, 0.32)),
        ("arm_r", "torso", (0.04, -0.34, 1.54), (0.52, -0.45, 1.15)),
        ("arm_l", "torso", (0.04, 0.34, 1.54), (0.48, 0.45, 1.18)),
        ("orbs", "torso", (0.0, 0.0, 1.45), (0.0, 0.0, 1.85)),
    ])

    # Jagged Overhanging Cowl + Void Interior + Twin Glowing Cyan Eyes + Gaunt Jaw
    cowl_outer = kit.add_lofted_tube("EE_CowlOuter", [
        ((-0.18, 0.02, 1.65), 0.34, 0.34),
        ((-0.05, 0.0, 1.98), 0.38, 0.36),
        ((0.20, -0.02, 2.22), 0.28, 0.28),
        ((0.46, -0.04, 2.10), 0.06, 0.06),
    ], 10, mat=m_hood)
    kit.bind_to_bone(cowl_outer, arm, "head")
    hood_void = kit.add_dome_or_orb("EE_HoodVoid", (0.14, -0.08, 1.92), (0.22, 0.24, 0.26), 10, 6, mat=m_void)
    kit.bind_to_bone(hood_void, arm, "head")
    eye_r = kit.add_dome_or_orb("EE_EyeR", (0.28, -0.18, 1.96), (0.075, 0.05, 0.045), 8, 6, mat=m_eye)
    kit.bind_to_bone(eye_r, arm, "head")
    eye_l = kit.add_dome_or_orb("EE_EyeL", (0.31, -0.04, 1.96), (0.075, 0.05, 0.045), 8, 6, mat=m_eye)
    kit.bind_to_bone(eye_l, arm, "head")
    jaw = kit.add_spike_or_claw("EE_PhantomJaw", (0.18, -0.10, 1.82), (0.08, -0.04, -0.14), 0.09, 6, mat=m_bone)
    kit.bind_to_bone(jaw, arm, "head")

    # Tattered Spectral Mantle + Ribcage + Pulsing Aether Heart Core
    mantle = kit.add_beveled_armor_plate("EE_Mantle", (-0.02, 0.0, 1.54), (0.58, 0.72, 0.26), 0.05, (0, 8, 0), taper_top_x=0.80, mat=m_mantle)
    kit.bind_to_bone(mantle, arm, "torso")
    core = kit.add_dome_or_orb("EE_AetherCore", (0.14, -0.10, 1.32), (0.16, 0.16, 0.20), 10, 8, mat=m_eye)
    kit.bind_to_bone(core, arm, "torso")

    # 3 Curved Spectral Ribs wrapping the open chest cavity
    for r_i, rz in enumerate((1.46, 1.32, 1.18)):
        for sgn, sname in ((-1.0, "R"), (1.0, "L")):
            rib = kit.add_spike_or_claw(
                f"EE_Rib{r_i}{sname}",
                (0.02, 0.08 * sgn, rz),
                (0.24, -0.22 * sgn, -0.05),
                radius=0.055,
                curve_mid=(0.06, 0.14 * sgn, 0.02),
                mat=m_bone,
            )
            kit.bind_to_bone(rib, arm, "torso")

    # Undulating Hovering Lower Cloak Wisps (no feet — floating above Z = 0.22)
    wisps = kit.add_cape_or_cloth("EE_HoverSkirt", [
        [(-0.22, -0.24, 1.15), (0.16, -0.20, 1.15), (0.20, 0.18, 1.15), (-0.22, 0.24, 1.15)],
        [(-0.34, -0.28, 0.80), (0.10, -0.22, 0.80), (0.14, 0.22, 0.80), (-0.34, 0.28, 0.80)],
        [(-0.50, -0.20, 0.44), (-0.06, -0.12, 0.50), (0.04, 0.20, 0.46), (-0.54, 0.24, 0.42)],
        [(-0.68, -0.10, 0.22), (-0.22, -0.02, 0.30), (-0.12, 0.16, 0.24), (-0.72, 0.14, 0.20)],
    ], thickness=0.05, mat=m_hood)
    kit.bind_to_bone(wisps, arm, "skirt")

    # Long Tattered Sleeves & 3-Fingered Spectral Claws
    for sgn, bname, side in ((-1.0, "arm_r", "R"), (1.0, "arm_l", "L")):
        y0 = 0.34 * sgn
        sleeve = kit.add_lofted_tube(f"EE_Sleeve{side}", [
            ((0.02, y0, 1.54), 0.14, 0.14),
            ((0.28, y0 * 1.15, 1.32), 0.16, 0.14),
            ((0.52, y0 * 1.10, 1.18), 0.10, 0.10),
        ], 8, mat=m_mantle)
        kit.bind_to_bone(sleeve, arm, bname)
        for ci, dz in enumerate((-0.05, 0.0, 0.05)):
            claw = kit.add_spike_or_claw(
                f"EE_Claw{side}_{ci}",
                (0.52, y0 * 1.10 + (ci - 1) * 0.04, 1.18 + dz),
                (0.32, -0.06 * sgn, -0.06 + dz),
                radius=0.048,
                curve_mid=(0.06, 0.0, 0.05),
                mat=m_bone,
            )
            kit.bind_to_bone(claw, arm, bname)

    # 3 Orbiting Glowing Ether Orbs
    orb1 = kit.add_dome_or_orb("EE_Orb1", (0.58, -0.34, 1.78), (0.14, 0.14, 0.14), 10, 6, mat=m_eye)
    kit.bind_to_bone(orb1, arm, "orbs")
    orb2 = kit.add_dome_or_orb("EE_Orb2", (-0.42, -0.44, 1.50), (0.13, 0.13, 0.13), 10, 6, mat=m_orb_v)
    kit.bind_to_bone(orb2, arm, "orbs")
    orb3 = kit.add_dome_or_orb("EE_Orb3", (-0.12, 0.56, 1.88), (0.12, 0.12, 0.12), 10, 6, mat=m_eye)
    kit.bind_to_bone(orb3, arm, "orbs")

    # Sculpted Spectral Slash & Arcane Vortex Ring FX
    claw_fx = kit.add_crescent_arc(
        "EE_ClawArcFX", radius_outer=0.84, radius_inner=0.50, arc_deg_start=-36, arc_deg_end=64,
        thickness=0.055, center=(0.34, -0.16, 1.26), rot_deg=(18, 18, 0), mat=m_eye
    )
    kit.bind_to_bone(claw_fx, arm, "root")
    vortex_fx = kit.add_torus_ring("EE_VortexFX", (0.58, -0.18, 1.38), 0.34, 0.06, (72, 12, -22), 18, 6, mat=m_orb_v)
    kit.bind_to_bone(vortex_fx, arm, "root")

    poses = {}
    # R0: Idle floating bob & orb orbit (1..4)
    poses[1] = {"root": {"loc": (0, 0, 0.0)}, "orbs": {"rot": (0, 0, 0)}}
    poses[2] = {"root": {"loc": (0, 0, 0.12)}, "orbs": {"rot": (8, 0, 45)}, "skirt": {"rot": (0, -8, 0)}, "arm_r": {"rot": (0, 10, 0)}, "arm_l": {"rot": (0, -10, 0)}}
    poses[3] = {"root": {"loc": (0, 0, 0.18)}, "orbs": {"rot": (0, 8, 90)}, "skirt": {"rot": (0, -14, 0)}, "arm_r": {"rot": (0, 14, 6)}}
    poses[4] = {"root": {"loc": (0, 0, 0.08)}, "orbs": {"rot": (-8, 0, 135)}, "skirt": {"rot": (0, -6, 0)}}

    # R1: Move / Phantom Glide Rush (5..8)
    poses[5] = {"root": {"loc": (0.08, 0, 0.10)}, "torso": {"rot": (0, 22, 0)}, "skirt": {"rot": (0, -24, 0)}, "orbs": {"rot": (0, 0, 30)}, "arm_r": {"rot": (0, -18, 0)}, "arm_l": {"rot": (0, -18, 0)}}
    poses[6] = {"root": {"loc": (0.14, 0, 0.20)}, "torso": {"rot": (0, 26, 0)}, "skirt": {"rot": (0, -30, 4)}, "orbs": {"rot": (0, 0, 80)}, "arm_r": {"rot": (0, -24, 0)}, "arm_l": {"rot": (0, -24, 0)}}
    poses[7] = {"root": {"loc": (0.10, 0, 0.14)}, "torso": {"rot": (0, 24, 0)}, "skirt": {"rot": (0, -26, -4)}, "orbs": {"rot": (0, 0, 130)}, "arm_r": {"rot": (0, -20, 0)}}
    poses[8] = {"root": {"loc": (0.04, 0, 0.06)}, "torso": {"rot": (0, 18, 0)}, "skirt": {"rot": (0, -18, 0)}, "orbs": {"rot": (0, 0, 175)}}

    # R2: Windup / Abyssal Charge (9..12)
    poses[9] = {"torso": {"rot": (0, -14, 0)}, "arm_r": {"rot": (0, -40, 15)}, "arm_l": {"rot": (0, -40, -15)}, "orbs": {"scale": (1.12, 1.12, 1.12), "rot": (0, 0, 45)}}
    poses[10] = {"root": {"loc": (-0.08, 0, 0.14)}, "torso": {"rot": (0, -22, 0)}, "arm_r": {"rot": (0, -65, 25)}, "arm_l": {"rot": (0, -65, -25)}, "orbs": {"scale": (1.22, 1.22, 1.22), "rot": (0, 0, 110)}}
    poses[11] = {"root": {"loc": (-0.12, 0, 0.18)}, "torso": {"rot": (0, -26, 0)}, "arm_r": {"rot": (0, -80, 30)}, "arm_l": {"rot": (0, -80, -30)}, "orbs": {"scale": (1.30, 1.30, 1.30), "rot": (0, 0, 180)}}
    poses[12] = {"root": {"loc": (-0.14, 0, 0.22)}, "torso": {"rot": (0, -28, 0)}, "arm_r": {"rot": (0, -88, 32)}, "arm_l": {"rot": (0, -88, -32)}, "orbs": {"scale": (1.36, 1.36, 1.36), "rot": (0, 0, 250)}}

    # R3: Attack Phys / Double Spectral Claw Slash (13..16)
    poses[13] = {"root": {"loc": (0.12, 0, 0.10)}, "torso": {"rot": (0, 22, 14)}, "arm_r": {"rot": (0, 35, 10)}, "arm_l": {"rot": (0, 20, -10)}}
    poses[14] = {"root": {"loc": (0.28, 0, 0.04)}, "torso": {"rot": (0, 34, 24)}, "arm_r": {"rot": (16, 70, 20)}, "arm_l": {"rot": (-12, 62, -16)}, "skirt": {"rot": (0, -28, 0)}}
    poses[15] = {"root": {"loc": (0.22, 0, 0.06)}, "torso": {"rot": (0, 28, 18)}, "arm_r": {"rot": (12, 58, 14)}, "arm_l": {"rot": (-10, 52, -12)}, "skirt": {"rot": (0, -22, 0)}}
    poses[16] = {"root": {"loc": (0.08, 0, 0.04)}, "torso": {"rot": (0, 10, 6)}, "arm_r": {"rot": (0, 20, 0)}, "arm_l": {"rot": (0, 16, 0)}}

    # R4: Attack Magic / Aether Vortex Cast (17..20)
    poses[17] = {"root": {"loc": (0, 0, 0.16)}, "torso": {"rot": (0, -10, 0)}, "arm_r": ({"rot": (-22, -62, 0)}), "arm_l": ({"rot": (22, -62, 0)}), "orbs": {"rot": (0, 24, 60)}}
    poses[18] = {"root": {"loc": (0.06, 0, 0.24)}, "torso": {"rot": (0, 12, 0)}, "arm_r": {"rot": (-28, -92, 0)}, "arm_l": {"rot": (28, -92, 0)}, "orbs": {"loc": (0.28, -0.10, 0.0), "rot": (0, 40, 160), "scale": (1.28, 1.28, 1.28)}}
    poses[19] = {"root": {"loc": (0.10, 0, 0.24)}, "torso": {"rot": (0, 16, 0)}, "arm_r": {"rot": (-25, -88, 0)}, "arm_l": {"rot": (25, -88, 0)}, "orbs": {"loc": (0.34, -0.14, 0.0), "rot": (0, 50, 260), "scale": (1.35, 1.35, 1.35)}}
    poses[20] = {"root": {"loc": (0.04, 0, 0.14)}, "torso": {"rot": (0, 8, 0)}, "arm_r": {"rot": (-15, -45, 0)}, "arm_l": {"rot": (15, -45, 0)}, "orbs": {"rot": (0, 15, 320)}}

    # R5: Hit Recoil (21..24)
    poses[21] = {"root": {"loc": (-0.18, 0, 0.08)}, "torso": {"rot": (0, -28, -14)}, "head": {"rot": (0, -22, 0)}, "skirt": {"rot": (0, 20, 0)}}
    poses[22] = {"root": {"loc": (-0.28, 0, 0.04)}, "torso": {"rot": (0, -38, -20)}, "head": {"rot": (0, -28, 0)}, "arm_r": {"rot": (-35, -30, 0)}, "arm_l": {"rot": (35, -30, 0)}, "skirt": {"rot": (0, 32, 0)}}
    poses[23] = {"root": {"loc": (-0.16, 0, 0.06)}, "torso": {"rot": (0, -22, -10)}, "skirt": {"rot": (0, 16, 0)}}
    poses[24] = {"root": {"loc": (-0.06, 0, 0.04)}, "torso": {"rot": (0, -10, 0)}}

    # R6: Death Dissipation (25..28)
    poses[25] = {"root": {"loc": (0, 0, -0.06), "scale": (0.94, 0.94, 0.90)}, "torso": {"rot": (0, 22, 20)}, "orbs": {"scale": (0.8, 0.8, 0.8)}}
    poses[26] = {"root": {"loc": (0, 0, -0.18), "scale": (0.80, 0.80, 0.65)}, "torso": {"rot": (0, 40, 48)}, "orbs": {"scale": (0.55, 0.55, 0.55), "rot": (0, 0, 120)}}
    poses[27] = {"root": {"loc": (0, 0, -0.26), "scale": (0.62, 0.62, 0.35)}, "torso": {"rot": (0, 60, 85)}, "orbs": {"scale": (0.30, 0.30, 0.30), "rot": (0, 0, 220)}}
    poses[28] = {"root": {"loc": (0, 0, -0.30), "scale": (0.36, 0.36, 0.14)}, "orbs": {"scale": (0.05, 0.05, 0.05)}}

    kit.set_constant_keyframes(
        arm,
        poses,
        object_visibility={claw_fx: [14, 15], vortex_fx: [18, 19, 20]},
    )
    kit.save_and_export("espectro_eter")


# ============================================================================
# 3. COLOSSO MAGITEK MK-IV (128x128 — Monumental Siege Mech Boss)
# ============================================================================
def build_colosso_magitek() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.22, foot_margin_px=6.5)

    # Rich 48-64 color boss palette: dark brass, gunmetal steel, copper trim, cyan+gold Magitek core
    m_brass = kit.make_toon_mat("CM_BrassArmor", "#38201b", "#704626", "#b87e34", "#f5cf6e", "#ffe8a3", 0.50)
    m_metal = kit.make_toon_mat("CM_Gunmetal", "#181c2e", "#323b54", "#5c6a87", "#9cb0cc", "#a8d2ff", 0.45)
    m_copper = kit.make_toon_mat("CM_CopperTrim", "#3b191d", "#70302b", "#b35539", "#eb996a", "#ffd1a8", 0.42)
    m_iron = kit.make_toon_mat("CM_DarkChassis", "#121424", "#22263b", "#39405c", "#626d8a", "#7da0d6", 0.30)
    m_core = kit.make_toon_mat("CM_AetherCore", "#00698f", "#00b4d8", "#48f4ff", "#ebffff", "#ffffff", 0.25, emissive_hex="#4af4ff")
    m_furnace = kit.make_toon_mat("CM_FurnaceGlow", "#8f2200", "#d45500", "#ff9e1f", "#fff099", "#ffffff", 0.20, emissive_hex="#ffb638")

    arm = kit.create_armature("ColossoMagitek", rot_z_deg=-56.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.8)),
        ("pelvis", "root", (0, 0, 1.55), (0, 0, 1.95)),
        ("torso", "pelvis", (0, 0, 1.98), (0, 0, 3.65)),
        ("head", "torso", (0.18, -0.10, 3.65), (0.35, -0.10, 4.35)),
        ("arm_r", "torso", (0.0, -1.15, 3.35), (0.55, -1.30, 2.05)),   # Siege Cannon Arm (foreground -Y)
        ("arm_l", "torso", (0.0, 1.15, 3.35), (0.45, 1.30, 1.95)),    # Crushing Claw Gauntlet (+Y)
        ("leg_r", "pelvis", (0.0, -0.58, 1.55), (0.05, -0.62, 0.05)),
        ("leg_l", "pelvis", (0.0, 0.58, 1.55), (-0.05, 0.62, 0.05)),
    ])

    # Pelvis & Heavy Waist Hydraulics
    pelvis = kit.add_beveled_armor_plate("CM_Pelvis", (0.0, 0.0, 1.72), (1.35, 1.48, 0.56), 0.10, taper_top_x=0.88, mat=m_iron)
    kit.bind_to_bone(pelvis, arm, "pelvis")
    waist_belt = kit.add_beveled_armor_plate("CM_WaistPlate", (0.28, -0.10, 1.96), (0.98, 1.42, 0.28), 0.06, mat=m_brass)
    kit.bind_to_bone(waist_belt, arm, "pelvis")

    # Monumental Ribbed Torso Carapace + Circular Reactor Core + Dorsal Steam Stacks
    hull = kit.add_beveled_armor_plate("CM_TorsoHull", (0.0, 0.0, 2.86), (1.42, 1.78, 1.52), 0.14, taper_top_x=1.18, taper_top_y=1.16, mat=m_metal)
    kit.bind_to_bone(hull, arm, "torso")
    chest_cowling = kit.add_beveled_armor_plate("CM_ChestCowling", (0.42, -0.05, 2.94), (0.86, 1.46, 1.12), 0.10, (0, -8, 0), mat=m_brass)
    kit.bind_to_bone(chest_cowling, arm, "torso")
    reactor_rim = kit.add_torus_ring("CM_ReactorRim", (0.88, -0.08, 2.86), 0.42, 0.10, (0, 90, 0), 18, 6, mat=m_copper)
    kit.bind_to_bone(reactor_rim, arm, "torso")
    reactor_core = kit.add_dome_or_orb("CM_ReactorCore", (0.86, -0.08, 2.86), (0.24, 0.34, 0.34), 12, 8, mat=m_core)
    kit.bind_to_bone(reactor_core, arm, "torso")

    # Twin Massive Dorsal Steam/Ether Chimneys + Glowing Grates
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        stack = kit.add_lofted_tube(f"CM_Chimney{sname}", [
            ((-0.55, 0.48 * sgn, 3.25), 0.22, 0.22),
            ((-0.78, 0.56 * sgn, 4.15), 0.20, 0.20),
            ((-0.88, 0.60 * sgn, 4.65), 0.26, 0.26),
        ], 10, mat=m_iron, smooth=False)
        kit.bind_to_bone(stack, arm, "torso")
        ember = kit.add_dome_or_orb(f"CM_ChimneyGlow{sname}", (-0.88, 0.60 * sgn, 4.66), (0.17, 0.17, 0.10), 8, 6, mat=m_furnace)
        kit.bind_to_bone(ember, arm, "torso")

    # Recessed Heavy Armored Turret-Head + Cyan-Gold Visor + Horn Crest
    head_box = kit.add_beveled_armor_plate("CM_HeadTurret", (0.24, -0.06, 3.88), (0.82, 0.88, 0.68), 0.10, taper_top_x=0.84, taper_top_y=0.86, mat=m_metal)
    kit.bind_to_bone(head_box, arm, "head")
    visor_hood = kit.add_beveled_armor_plate("CM_HeadBrow", (0.48, -0.10, 4.02), (0.62, 0.84, 0.22), 0.06, (0, 10, 0), mat=m_brass)
    kit.bind_to_bone(visor_hood, arm, "head")
    visor_slit = kit.add_beveled_armor_plate("CM_VisorSlit", (0.64, -0.14, 3.86), (0.22, 0.58, 0.12), 0.02, mat=m_core)
    kit.bind_to_bone(visor_slit, arm, "head")
    crest = kit.add_spike_or_claw("CM_HeadCrest", (0.20, -0.06, 4.22), (-0.28, 0.04, 0.52), 0.12, 6, mat=m_copper)
    kit.bind_to_bone(crest, arm, "head")

    # Foreground Right Arm (-Y): Giant Spiked Pauldron + Magitek Siege Cannon
    paul_r = kit.add_beveled_armor_plate("CM_PauldronR", (0.02, -1.16, 3.55), (1.18, 0.98, 0.88), 0.14, (-16, 0, 0), taper_top_x=0.78, mat=m_brass)
    kit.bind_to_bone(paul_r, arm, "arm_r")
    for si, sx in enumerate((-0.25, 0.10, 0.38)):
        sp = kit.add_spike_or_claw(f"CM_SpikeR_{si}", (sx, -1.25, 3.92), (sx * 0.3, -0.25, 0.48), 0.11, 6, mat=m_metal)
        kit.bind_to_bone(sp, arm, "arm_r")
    upper_r = kit.add_lofted_tube("CM_UpperArmR", [
        ((0.0, -1.15, 3.30), 0.30, 0.30),
        ((0.18, -1.24, 2.55), 0.28, 0.28),
    ], 10, mat=m_iron)
    kit.bind_to_bone(upper_r, arm, "arm_r")
    cannon_body = kit.add_beveled_armor_plate("CM_CannonHull", (0.58, -1.28, 2.34), (1.45, 0.68, 0.68), 0.10, (0, 8, 0), mat=m_brass)
    kit.bind_to_bone(cannon_body, arm, "arm_r")
    cannon_barrel = kit.add_lofted_tube("CM_CannonBarrel", [
        ((0.95, -1.28, 2.28), 0.24, 0.24),
        ((1.62, -1.28, 2.18), 0.28, 0.28),
    ], 10, mat=m_metal, smooth=False)
    kit.bind_to_bone(cannon_barrel, arm, "arm_r")
    cannon_coil = kit.add_torus_ring("CM_CannonCoil", (1.26, -1.28, 2.24), 0.28, 0.06, (0, 82, 0), 16, 6, mat=m_core)
    kit.bind_to_bone(cannon_coil, arm, "arm_r")
    cannon_muzzle = kit.add_dome_or_orb("CM_CannonMuzzle", (1.60, -1.28, 2.18), (0.16, 0.20, 0.20), 10, 6, mat=m_furnace)
    kit.bind_to_bone(cannon_muzzle, arm, "arm_r")

    # Background Left Arm (+Y): Asymmetric Spiked Pauldron + 3-Claw Crushing Gauntlet
    paul_l = kit.add_beveled_armor_plate("CM_PauldronL", (-0.02, 1.16, 3.58), (1.24, 0.98, 0.94), 0.14, (16, 0, 0), taper_top_x=0.76, mat=m_brass)
    kit.bind_to_bone(paul_l, arm, "arm_l")
    for si, sx in enumerate((-0.28, 0.08, 0.36)):
        sp = kit.add_spike_or_claw(f"CM_SpikeL_{si}", (sx, 1.25, 3.96), (sx * 0.3, 0.25, 0.54), 0.12, 6, mat=m_copper)
        kit.bind_to_bone(sp, arm, "arm_l")
    upper_l = kit.add_lofted_tube("CM_UpperArmL", [
        ((0.0, 1.15, 3.30), 0.30, 0.30),
        ((0.16, 1.26, 2.48), 0.30, 0.30),
    ], 10, mat=m_iron)
    kit.bind_to_bone(upper_l, arm, "arm_l")
    gauntlet_l = kit.add_beveled_armor_plate("CM_GauntletL", (0.34, 1.28, 2.02), (0.68, 0.62, 0.72), 0.10, (0, 10, 0), taper_top_x=0.88, mat=m_metal)
    kit.bind_to_bone(gauntlet_l, arm, "arm_l")
    for ci, cx in enumerate((0.20, 0.38, 0.56)):
        claw = kit.add_spike_or_claw(f"CM_GauntletClaw{ci}", (cx, 1.28, 1.68), (0.14, -0.06, -0.36), 0.085, 6, mat=m_brass)
        kit.bind_to_bone(claw, arm, "arm_l")

    # Heavy Hydraulic Piston Legs & Tread Feet (Z = 0.0)
    for side, sgn, bname in (("R", -1.0, "leg_r"), ("L", 1.0, "leg_l")):
        y = 0.60 * sgn
        thigh = kit.add_lofted_tube(f"CM_Thigh{side}", [((0, y, 1.56), 0.34, 0.34), ((0.06, y, 0.88), 0.30, 0.30)], 10, mat=m_iron)
        kit.bind_to_bone(thigh, arm, bname)
        knee = kit.add_beveled_armor_plate(f"CM_Knee{side}", (0.28, y, 0.88), (0.42, 0.44, 0.44), 0.08, mat=m_brass)
        kit.bind_to_bone(knee, arm, bname)
        shin = kit.add_lofted_tube(f"CM_Shin{side}", [((0.04, y, 0.86), 0.34, 0.34), ((0.02, y, 0.30), 0.40, 0.40)], 10, mat=m_metal)
        kit.bind_to_bone(shin, arm, bname)
        foot = kit.add_beveled_armor_plate(f"CM_Foot{side}", (0.18, y, 0.18), (0.86, 0.64, 0.36), 0.07, taper_top_x=0.82, mat=m_brass)
        kit.bind_to_bone(foot, arm, bname)

    # FX Meshes: Haymaker Smash Arc (Attack Phys F14-15) & Cannon/Reactor Beam Core (Windup/Magic)
    smash_fx = kit.add_crescent_arc(
        "CM_SmashFX", radius_outer=1.72, radius_inner=1.02, arc_deg_start=-44, arc_deg_end=72,
        thickness=0.12, center=(0.88, 0.22, 2.38), rot_deg=(12, 16, -8), mat=m_furnace
    )
    kit.bind_to_bone(smash_fx, arm, "root")
    beam_ring = kit.add_torus_ring("CM_CannonRingFX", (1.76, -1.18, 2.38), 0.52, 0.10, (0, 82, 0), 20, 6, mat=m_core)
    kit.bind_to_bone(beam_ring, arm, "root")
    beam_orb = kit.add_dome_or_orb("CM_CannonBlastFX", (2.06, -1.18, 2.38), (0.72, 0.42, 0.42), 12, 8, mat=m_core)
    kit.bind_to_bone(beam_orb, arm, "root")

    poses = {}
    # R0: Idle hydraulic heavy breath (1..4)
    poses[1] = {}
    poses[2] = {"pelvis": {"loc": (0, 0, -0.06)}, "torso": {"rot": (0, 3, 0)}, "arm_r": {"rot": (0, 4, 0)}, "arm_l": {"rot": (0, 4, 0)}}
    poses[3] = {"pelvis": {"loc": (0, 0, -0.10)}, "torso": {"rot": (0, 5, 0)}, "arm_r": {"rot": (0, 7, 0)}, "arm_l": {"rot": (0, 7, 0)}}
    poses[4] = {"pelvis": {"loc": (0, 0, -0.04)}, "torso": {"rot": (0, 2, 0)}, "arm_r": {"rot": (0, 2, 0)}}

    # R1: Heavy Siege Stomp (5..8)
    poses[5] = {"pelvis": {"loc": (0.06, 0, 0.08)}, "torso": {"rot": (0, 10, -6)}, "leg_r": {"rot": (0, -22, 0)}, "leg_l": {"rot": (0, 18, 0)}, "arm_r": {"rot": (0, 12, 0)}, "arm_l": {"rot": (0, -14, 0)}}
    poses[6] = {"pelvis": {"loc": (0.12, 0, -0.08)}, "torso": {"rot": (0, 14, 0)}, "leg_r": {"rot": (0, -6, 0)}, "leg_l": {"rot": (0, 6, 0)}, "arm_r": {"rot": (0, 6, 0)}}
    poses[7] = {"pelvis": {"loc": (0.06, 0, 0.08)}, "torso": {"rot": (0, 10, 6)}, "leg_r": {"rot": (0, 18, 0)}, "leg_l": {"rot": (0, -22, 0)}, "arm_r": {"rot": (0, -10, 0)}, "arm_l": {"rot": (0, 16, 0)}}
    poses[8] = {"pelvis": {"loc": (0.02, 0, -0.06)}, "torso": {"rot": (0, 6, 0)}}

    # R2: Windup Reactor Overcharge (9..12)
    poses[9] = {"pelvis": {"loc": (-0.08, 0, -0.10)}, "torso": {"rot": (0, -10, 0)}, "arm_r": {"rot": (0, -22, 0)}, "arm_l": {"rot": (0, -32, 0)}}
    poses[10] = {"pelvis": {"loc": (-0.14, 0, -0.18)}, "torso": {"rot": (0, -16, 0)}, "arm_r": {"rot": (0, -34, 0)}, "arm_l": {"rot": (0, -48, 0)}}
    poses[11] = {"pelvis": {"loc": (-0.18, 0, -0.22)}, "torso": {"rot": (0, -20, 0)}, "arm_r": {"rot": (0, -38, 0)}, "arm_l": {"rot": (0, -58, 0)}}
    poses[12] = {"pelvis": {"loc": (-0.20, 0, -0.24)}, "torso": {"rot": (0, -22, 0)}, "arm_r": ({"rot": (0, -42, 0)}), "arm_l": {"rot": (0, -64, 0)}}

    # R3: Attack Phys Crushing Gauntlet Smash (13..16)
    poses[13] = {"pelvis": {"loc": (0.16, 0, -0.06)}, "torso": {"rot": (0, 16, -16)}, "arm_l": {"rot": (0, 28, -12)}, "arm_r": {"rot": (0, -20, 0)}, "leg_r": {"rot": (0, -18, 0)}, "leg_l": {"rot": (0, 20, 0)}}
    poses[14] = {"pelvis": {"loc": (0.34, 0, -0.16)}, "torso": {"rot": (0, 28, -28)}, "arm_l": {"rot": (12, 74, -18)}, "arm_r": {"rot": (0, -30, 0)}, "leg_r": {"rot": (0, -24, 0)}, "leg_l": {"rot": (0, 24, 0)}}
    poses[15] = {"pelvis": {"loc": (0.28, 0, -0.12)}, "torso": {"rot": (0, 22, -20)}, "arm_l": {"rot": (10, 62, -14)}, "arm_r": {"rot": (0, -22, 0)}}
    poses[16] = {"pelvis": {"loc": (0.10, 0, -0.04)}, "torso": {"rot": (0, 10, -8)}, "arm_l": {"rot": (0, 22, 0)}}

    # R4: Attack Magic / Siege Cannon Beam Discharge (17..20)
    poses[17] = {"pelvis": {"loc": (-0.06, 0, -0.12)}, "torso": {"rot": (0, 6, 12)}, "arm_r": {"rot": (0, -16, 10)}, "arm_l": {"rot": (0, -25, 0)}}
    poses[18] = {"pelvis": {"loc": (-0.22, 0, -0.16)}, "torso": {"rot": (0, -10, 16)}, "arm_r": {"rot": (0, -26, 14)}, "arm_l": {"rot": (0, -35, 0)}, "leg_r": {"rot": (0, 16, 0)}, "leg_l": {"rot": (0, -14, 0)}}
    poses[19] = {"pelvis": {"loc": (-0.26, 0, -0.18)}, "torso": {"rot": (0, -14, 18)}, "arm_r": {"rot": (0, -28, 16)}, "arm_l": {"rot": (0, -38, 0)}, "leg_r": {"rot": (0, 18, 0)}, "leg_l": {"rot": (0, -16, 0)}}
    poses[20] = {"pelvis": {"loc": (-0.12, 0, -0.08)}, "torso": {"rot": (0, -4, 8)}, "arm_r": {"rot": (0, -12, 6)}}

    # R5: Hit Heavy Stagger (21..24)
    poses[21] = {"pelvis": {"loc": (-0.20, 0, 0.04)}, "torso": {"rot": (0, -20, -12)}, "head": {"rot": (0, -18, 0)}, "arm_r": {"rot": (-18, -28, 0)}, "arm_l": {"rot": (18, -28, 0)}}
    poses[22] = {"pelvis": {"loc": (-0.32, 0, -0.04)}, "torso": {"rot": (0, -30, -18)}, "head": {"rot": (0, -24, 0)}, "arm_r": {"rot": (-28, -42, 0)}, "arm_l": {"rot": (28, -42, 0)}}
    poses[23] = {"pelvis": {"loc": (-0.20, 0, -0.06)}, "torso": {"rot": (0, -18, -8)}}
    poses[24] = {"pelvis": {"loc": (-0.08, 0, 0.0)}, "torso": {"rot": (0, -6, 0)}}

    # R6: Death Hull Collapse (25..28)
    poses[25] = {"pelvis": {"loc": (0.0, 0, -0.35)}, "torso": {"rot": (0, 18, 0)}, "leg_r": {"rot": (0, -30, 0)}, "leg_l": {"rot": (0, -25, 0)}, "arm_r": {"rot": (0, 20, 0)}, "arm_l": {"rot": (0, 20, 0)}}
    poses[26] = {"pelvis": {"loc": (0.14, 0, -0.82), "rot": (0, 32, 0)}, "torso": {"rot": (0, 22, 0)}, "leg_r": {"rot": (0, -52, 0)}, "leg_l": {"rot": (0, -48, 0)}, "arm_r": {"rot": (0, 38, 0)}, "arm_l": {"rot": (0, 44, 0)}}
    poses[27] = {"pelvis": {"loc": (0.28, 0, -1.28), "rot": (0, 68, 0)}, "torso": {"rot": (0, 16, 0)}, "arm_r": {"rot": (0, 28, 0)}, "arm_l": {"rot": (0, 35, 0)}}
    poses[28] = {"root": {"scale": (0.90, 0.90, 0.24), "loc": (0.30, 0, -0.02)}, "pelvis": {"loc": (0.30, 0, -1.36), "rot": (0, 82, 0)}}

    kit.set_constant_keyframes(
        arm,
        poses,
        object_visibility={smash_fx: [14, 15], beam_ring: [11, 12, 18, 19, 20], beam_orb: [18, 19]},
    )
    kit.save_and_export("colosso_magitek")


def main() -> None:
    build_soldado_imperial()
    build_espectro_eter()
    build_colosso_magitek()


if __name__ == "__main__":
    main()
