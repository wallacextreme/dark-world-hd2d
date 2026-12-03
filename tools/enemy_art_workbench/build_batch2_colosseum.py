"""Build ETAPA 2 — Batch 2 (5 Colosseum creatures) in Blender 5.3.

1. arena_spore       (64x64,  organic_flora_aquatic, common)
2. arena_b1_behemoth (128x128, quadruped_beast, boss)
3. arena_b2_flora    (128x128, organic_flora_aquatic, boss)
4. arena_b3_drake    (128x128, winged_avian_dragon, boss)
5. arena_b4_sandlion (128x128, quadruped_beast/arachnid, boss)

Run:
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --gpu-backend opengl \
      --python "tools/enemy_art_workbench/build_batch2_colosseum.py"
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2d_rig_kit as kit


# ============================================================================
# 1. ARENA SPORE (64x64 — Floating Toxic Violet Mushroom + Acid Lime Pustules)
# ============================================================================
def build_arena_spore() -> None:
    kit.open_studio_template(is_boss=False, x_offset=0.06, foot_margin_px=4.5)

    m_cap = kit.make_toon_mat("AS_VioletCap", "#210e36", "#4b1c70", "#8236ba", "#c778f5", "#e8baff", 0.48)
    m_gill = kit.make_toon_mat("AS_UnderGill", "#17142e", "#2d2857", "#4d4785", "#7a73b8", "#a8a3e0", 0.30)
    m_stalk = kit.make_toon_mat("AS_SageStalk", "#222e2a", "#43594b", "#708c73", "#a8c7a3", "#d4f0cc", 0.38)
    m_lime = kit.make_toon_mat("AS_AcidLime", "#1f6b14", "#46ba24", "#9eff4d", "#ebffbf", "#ffffff", 0.25, emissive_hex="#94ff42")

    arm = kit.create_armature("ArenaSpore", rot_z_deg=-48.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0.22), (0, 0, 0.55)),
        ("stalk", "root", (0, 0, 0.40), (0, 0, 1.32)),
        ("cap", "stalk", (0, 0, 1.32), (0, 0, 2.02)),
        ("tendrils", "stalk", (0, 0, 0.52), (0, 0, 0.16)),
        ("spores", "cap", (0, 0, 1.65), (0, 0, 2.05)),
    ])

    # Twisted Fleshy Stalk + Hanging Root Tendrils (hovering cleanly above floor Z=0.18)
    stalk = kit.add_lofted_tube("AS_Stalk", [
        ((-0.04, 0.0, 0.44), 0.24, 0.24),
        ((0.02, 0.0, 0.84), 0.28, 0.26),
        ((0.0, 0.0, 1.34), 0.34, 0.32),
    ], 10, mat=m_stalk)
    kit.bind_to_bone(stalk, arm, "stalk")

    for ti, ang_deg in enumerate((-120, -35, 45, 135)):
        a = math.radians(ang_deg)
        tend = kit.add_spike_or_claw(
            f"AS_Tendril{ti}",
            (math.cos(a) * 0.18, math.sin(a) * 0.18, 0.52),
            (math.cos(a) * 0.16 - 0.10, math.sin(a) * 0.16, -0.34),
            radius=0.075, curve_mid=(-0.06, 0.0, -0.10), mat=m_stalk,
        )
        kit.bind_to_bone(tend, arm, "tendrils")

    # Menacing Acid Eyes on Upper Stalk under Cap Rim
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye = kit.add_dome_or_orb(f"AS_Eye{sname}", (0.24, 0.12 * sgn, 1.18), (0.07, 0.065, 0.055), 8, 6, mat=m_lime)
        kit.bind_to_bone(eye, arm, "stalk")

    # Broad Mushroom Cap + Dark Underside Gill + 6 Glowing Pustule Pods
    gill = kit.add_dome_or_orb("AS_Gill", (0.0, 0.0, 1.34), (0.68, 0.68, 0.18), 14, 6, mat=m_gill)
    kit.bind_to_bone(gill, arm, "cap")
    cap = kit.add_dome_or_orb("AS_Cap", (0.0, 0.0, 1.38), (0.76, 0.76, 0.56), 14, 8, hemi_z_cut=-0.05, mat=m_cap)
    kit.bind_to_bone(cap, arm, "cap")

    pustules = [
        (0.46, -0.28, 1.66, 0.14),
        (0.50, 0.24, 1.60, 0.13),
        (0.08, -0.52, 1.62, 0.12),
        (-0.14, 0.50, 1.64, 0.12),
        (0.14, -0.04, 1.92, 0.16),
        (-0.42, -0.14, 1.68, 0.13),
    ]
    for pi, (px, py, pz, pr) in enumerate(pustules):
        pod = kit.add_dome_or_orb(f"AS_Pod{pi}", (px, py, pz), (pr, pr, pr * 0.75), 8, 6, mat=m_lime)
        kit.bind_to_bone(pod, arm, "cap")

    # 3 Orbiting Toxic Spore Orbs
    for oi, (ox, oy, oz) in enumerate(((0.86, -0.32, 1.48), (-0.72, -0.38, 1.32), (0.10, 0.78, 1.72))):
        orb = kit.add_dome_or_orb(f"AS_Orb{oi}", (ox, oy, oz), (0.12, 0.12, 0.12), 8, 6, mat=m_lime)
        kit.bind_to_bone(orb, arm, "spores")

    # FX: Toxic Bash Arc & Spore Burst Ring
    slam_fx = kit.add_crescent_arc(
        "AS_SlamArcFX", radius_outer=0.84, radius_inner=0.50, arc_deg_start=-44, arc_deg_end=76,
        thickness=0.055, center=(0.40, -0.10, 1.24), rot_deg=(12, 18, 0), mat=m_lime
    )
    kit.bind_to_bone(slam_fx, arm, "root")
    ring_fx = kit.add_torus_ring("AS_SporeRingFX", (0.76, -0.12, 1.34), 0.36, 0.06, (68, 12, -22), 16, 6, mat=m_lime)
    kit.bind_to_bone(ring_fx, arm, "root")

    poses = {}
    poses[1] = {"root": {"loc": (0, 0, 0.0)}, "spores": {"rot": (0, 0, 0)}}
    poses[2] = {"root": {"loc": (0, 0, 0.10)}, "cap": {"scale": (1.06, 1.06, 0.94)}, "spores": {"rot": (0, 0, 45)}, "tendrils": {"rot": (0, -8, 0)}}
    poses[3] = {"root": {"loc": (0, 0, 0.16)}, "cap": {"scale": (1.10, 1.10, 0.90)}, "spores": {"rot": (0, 0, 90)}, "tendrils": {"rot": (0, -14, 0)}}
    poses[4] = {"root": {"loc": (0, 0, 0.06)}, "spores": {"rot": (0, 0, 135)}}

    poses[5] = {"root": {"loc": (0.06, 0, 0.14)}, "stalk": {"rot": (0, 18, 0)}, "spores": {"rot": (0, 0, 40)}, "tendrils": {"rot": (0, -20, 0)}}
    poses[6] = {"root": {"loc": (0.12, 0, 0.24)}, "stalk": {"rot": (0, 22, 0)}, "spores": {"rot": (0, 0, 90)}, "tendrils": {"rot": (0, -28, 0)}}
    poses[7] = {"root": {"loc": (0.08, 0, 0.10)}, "stalk": {"rot": (0, 14, 0)}, "cap": {"scale": (1.12, 1.12, 0.86)}, "spores": {"rot": (0, 0, 140)}}
    poses[8] = {"root": {"loc": (0.02, 0, 0.04)}, "spores": {"rot": (0, 0, 180)}}

    poses[9] = {"root": {"loc": (-0.06, 0, -0.06)}, "cap": {"scale": (1.16, 1.16, 0.80)}, "stalk": {"rot": (0, -12, 0)}, "spores": {"scale": (1.15, 1.15, 1.15), "rot": (0, 0, 60)}}
    poses[10] = {"root": {"loc": (-0.10, 0, -0.10)}, "cap": {"scale": (1.24, 1.24, 0.72)}, "stalk": {"rot": (0, -18, 0)}, "spores": {"scale": (1.28, 1.28, 1.28), "rot": (0, 0, 130)}}
    poses[11] = {"root": {"loc": (-0.12, 0, -0.12)}, "cap": {"scale": (1.28, 1.28, 0.68)}, "spores": {"scale": (1.35, 1.35, 1.35), "rot": (0, 0, 200)}}
    poses[12] = {"root": {"loc": (-0.14, 0, -0.12)}, "cap": {"scale": (1.32, 1.32, 0.65)}, "spores": {"scale": (1.40, 1.40, 1.40), "rot": (0, 0, 270)}}

    poses[13] = {"root": {"loc": (0.14, 0, 0.14)}, "stalk": {"rot": (0, 24, 0)}}
    poses[14] = {"root": {"loc": (0.28, 0, 0.08)}, "stalk": {"rot": (0, 38, 10)}, "cap": {"scale": (0.94, 0.94, 1.12)}}
    poses[15] = {"root": {"loc": (0.22, 0, 0.06)}, "stalk": {"rot": (0, 30, 8)}}
    poses[16] = {"root": {"loc": (0.08, 0, 0.02)}, "stalk": {"rot": (0, 10, 0)}}

    poses[17] = {"root": {"loc": (0, 0, 0.18)}, "cap": {"scale": (1.18, 1.18, 0.85)}, "spores": {"rot": (0, 0, 60), "scale": (1.2, 1.2, 1.2)}}
    poses[18] = {"root": {"loc": (0.06, 0, 0.24)}, "cap": {"scale": (1.26, 1.26, 0.80)}, "spores": {"loc": (0.25, 0, 0), "rot": (0, 0, 160), "scale": (1.35, 1.35, 1.35)}}
    poses[19] = {"root": {"loc": (0.10, 0, 0.22)}, "cap": {"scale": (1.22, 1.22, 0.84)}, "spores": {"loc": (0.30, 0, 0), "rot": (0, 0, 260), "scale": (1.40, 1.40, 1.40)}}
    poses[20] = {"root": {"loc": (0.04, 0, 0.10)}, "spores": {"rot": (0, 0, 320)}}

    poses[21] = {"root": {"loc": (-0.16, 0, 0.06)}, "stalk": {"rot": (0, -24, -10)}, "cap": {"scale": (0.9, 1.12, 0.9)}}
    poses[22] = {"root": {"loc": (-0.26, 0, 0.0)}, "stalk": {"rot": (0, -34, -16)}, "cap": {"scale": (0.85, 1.18, 0.88)}}
    poses[23] = {"root": {"loc": (-0.14, 0, 0.04)}, "stalk": {"rot": (0, -18, -8)}}
    poses[24] = {"root": {"loc": (-0.06, 0, 0.02)}, "stalk": {"rot": (0, -8, 0)}}

    poses[25] = {"root": {"loc": (0, 0, -0.10)}, "cap": {"scale": (1.18, 1.18, 0.72)}, "stalk": {"rot": (0, 14, 0)}}
    poses[26] = {"root": {"loc": (0, 0, -0.22)}, "cap": {"scale": (1.28, 1.28, 0.45)}, "stalk": {"scale": (1.1, 1.1, 0.55)}}
    poses[27] = {"root": {"loc": (0, 0, -0.28), "scale": (1.15, 1.15, 0.25)}, "spores": {"scale": (0.2, 0.2, 0.2)}}
    poses[28] = {"root": {"loc": (0, 0, -0.32), "scale": (0.70, 0.70, 0.12)}, "spores": {"scale": (0.02, 0.02, 0.02)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={slam_fx: [14, 15], ring_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("arena_spore")


# ============================================================================
# 2. GORGON BEHEMOTH (128x128 Boss — Armored Obsidian Beast + Ram Horns)
# ============================================================================
def build_arena_b1_behemoth() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.14, foot_margin_px=6.5)

    m_hide = kit.make_toon_mat("GB_ObsidianHide", "#1b1433", "#36255c", "#5b418a", "#9478c9", "#bfa8ff", 0.48)
    m_scar = kit.make_toon_mat("GB_ScarFlesh", "#3b1c26", "#6e3840", "#a66462", "#d99d91", "#ffd0c2", 0.35)
    m_horn = kit.make_toon_mat("GB_BronzeHorn", "#381d18", "#703a21", "#b86b2c", "#f5be62", "#ffe6a6", 0.45)
    m_bone = kit.make_toon_mat("GB_FangBone", "#3d332c", "#7a6955", "#c4ae8c", "#fff0cf", "#ffffff", 0.35)
    m_iron = kit.make_toon_mat("GB_AnkleIron", "#171c2b", "#303b54", "#576887", "#95a8c9", "#bfd8ff", 0.40)
    m_lava = kit.make_toon_mat("GB_MoltenEmber", "#8f1900", "#d94200", "#ff841a", "#ffe875", "#ffffff", 0.25, emissive_hex="#ff7b1c")

    arm = kit.create_armature("GorgonBehemoth", rot_z_deg=-42.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.8)),
        ("body", "root", (-0.30, 0, 1.85), (0.65, 0, 2.55)),
        ("head", "body", (0.85, 0, 2.75), (1.65, 0, 3.05)),
        ("tail", "body", (-1.15, 0, 1.95), (-2.15, 0, 3.25)),
        ("arm_r", "body", (0.75, -1.02, 2.65), (1.25, -1.08, 0.15)),
        ("arm_l", "body", (0.75, 1.02, 2.65), (1.15, 1.08, 0.15)),
        ("leg_r", "body", (-0.85, -0.78, 1.75), (-0.82, -0.82, 0.08)),
        ("leg_l", "body", (-0.85, 0.78, 1.75), (-0.86, 0.82, 0.08)),
    ])

    # Massive Hunched Gorilla-Quadruped Torso + Twin Spiked Shoulder Humps + Lava Runes
    torso = kit.add_lofted_tube("GB_Torso", [
        ((-1.25, 0.0, 1.80), 0.72, 0.68),
        ((-0.25, 0.0, 2.15), 0.88, 0.84),
        ((0.72, 0.0, 2.65), 1.04, 1.00),
    ], 12, mat=m_hide)
    kit.bind_to_bone(torso, arm, "body")
    chest_plate = kit.add_lofted_tube("GB_Chest", [
        ((0.45, 0.0, 1.95), 0.72, 0.68),
        ((0.92, 0.0, 2.48), 0.78, 0.74),
    ], 10, mat=m_scar)
    kit.bind_to_bone(chest_plate, arm, "body")
    chest_rune = kit.add_dome_or_orb("GB_ChestEmber", (1.06, -0.04, 2.44), (0.28, 0.34, 0.34), 10, 6, mat=m_lava)
    kit.bind_to_bone(chest_rune, arm, "body")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        hump = kit.add_dome_or_orb(f"GB_ShoulderHump{sname}", (0.35, 0.62 * sgn, 3.18), (0.68, 0.56, 0.60), 10, 8, mat=m_hide)
        kit.bind_to_bone(hump, arm, "body")
        for si, sx in enumerate((0.05, 0.42, 0.72)):
            sp = kit.add_spike_or_claw(f"GB_BackSpike{sname}_{si}", (sx, 0.55 * sgn, 3.58), (-0.12, 0.14 * sgn, 0.58), 0.14, 6, mat=m_horn)
            kit.bind_to_bone(sp, arm, "body")

    # Bestial Gorgon Skull + Sweeping Bronze Ram Horns + Ivory Tusk Jaw + Molten Eyes
    skull = kit.add_beveled_armor_plate("GB_Skull", (1.28, 0.0, 2.94), (0.94, 0.88, 0.76), 0.14, (0, 10, 0), taper_top_x=0.82, mat=m_hide)
    kit.bind_to_bone(skull, arm, "head")
    muzzle = kit.add_beveled_armor_plate("GB_Jaw", (1.68, 0.0, 2.74), (0.64, 0.58, 0.36), 0.08, mat=m_scar)
    kit.bind_to_bone(muzzle, arm, "head")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye = kit.add_dome_or_orb(f"GB_Eye{sname}", (1.64, 0.24 * sgn, 3.04), (0.14, 0.12, 0.10), 8, 6, mat=m_lava)
        kit.bind_to_bone(eye, arm, "head")
        tusk = kit.add_spike_or_claw(f"GB_Tusk{sname}", (1.78, 0.20 * sgn, 2.66), (0.36, 0.06 * sgn, 0.32), 0.09, 6, mat=m_bone)
        kit.bind_to_bone(tusk, arm, "head")
        horn = kit.add_lofted_tube(f"GB_Horn{sname}", [
            ((1.18, 0.32 * sgn, 3.24), 0.22, 0.22),
            ((1.05, 0.62 * sgn, 3.85), 0.18, 0.18),
            ((1.58, 0.52 * sgn, 4.35), 0.12, 0.12),
            ((2.12, 0.34 * sgn, 4.18), 0.04, 0.04),
        ], 8, mat=m_horn)
        kit.bind_to_bone(horn, arm, "head")

    # Arching Whip-Spiked Tail
    tail = kit.add_lofted_tube("GB_Tail", [
        ((-1.20, 0.0, 1.92), 0.24, 0.24),
        ((-1.82, 0.0, 2.48), 0.18, 0.18),
        ((-2.02, 0.0, 3.28), 0.12, 0.12),
        ((-1.86, 0.0, 3.72), 0.04, 0.04),
    ], 8, mat=m_hide)
    kit.bind_to_bone(tail, arm, "tail")

    # Huge Knuckle-Walking Forearms & Hind Legs at Z = 0.0
    for sgn, bname, side in ((-1.0, "arm_r", "R"), (1.0, "arm_l", "L")):
        y = 1.02 * sgn
        fore = kit.add_lofted_tube(f"GB_ForeArm{side}", [
            ((0.74, y, 2.58), 0.38, 0.36),
            ((1.02, y * 1.04, 1.42), 0.36, 0.34),
            ((1.22, y * 1.02, 0.28), 0.38, 0.36),
        ], 10, mat=m_scar)
        kit.bind_to_bone(fore, arm, bname)
        cuff = kit.add_beveled_armor_plate(f"GB_Cuff{side}", (1.16, y * 1.02, 0.72), (0.54, 0.54, 0.28), 0.06, mat=m_iron)
        kit.bind_to_bone(cuff, arm, bname)
        fist = kit.add_beveled_armor_plate(f"GB_Fist{side}", (1.32, y * 1.02, 0.20), (0.68, 0.60, 0.40), 0.08, mat=m_bone)
        kit.bind_to_bone(fist, arm, bname)

    for sgn, bname, side in ((-1.0, "leg_r", "R"), (1.0, "leg_l", "L")):
        y = 0.78 * sgn
        hind = kit.add_lofted_tube(f"GB_HindLeg{side}", [
            ((-0.85, y, 1.72), 0.40, 0.38),
            ((-0.88, y, 0.92), 0.34, 0.32),
            ((-0.80, y, 0.22), 0.34, 0.32),
        ], 10, mat=m_hide)
        kit.bind_to_bone(hind, arm, bname)
        hoof = kit.add_beveled_armor_plate(f"GB_Hoof{side}", (-0.70, y, 0.18), (0.68, 0.54, 0.36), 0.06, mat=m_iron)
        kit.bind_to_bone(hoof, arm, bname)

    slam_fx = kit.add_crescent_arc(
        "GB_SlamArcFX", radius_outer=1.95, radius_inner=1.18, arc_deg_start=-44, arc_deg_end=72,
        thickness=0.12, center=(1.35, -0.25, 2.05), rot_deg=(12, 16, -8), mat=m_lava
    )
    kit.bind_to_bone(slam_fx, arm, "root")
    meteo_fx = kit.add_torus_ring("GB_MeteorRingFX", (2.05, -0.10, 2.85), 0.72, 0.12, (62, 16, -20), 20, 6, mat=m_lava)
    kit.bind_to_bone(meteo_fx, arm, "root")

    poses = {}
    poses[1] = {}
    poses[2] = {"body": {"loc": (0, 0, -0.10), "rot": (0, 4, 0)}, "head": {"rot": (0, 6, 0)}, "tail": {"rot": (0, 10, 8)}}
    poses[3] = {"body": {"loc": (0, 0, -0.16), "rot": (0, 7, 0)}, "head": {"rot": (0, 10, 0)}, "tail": {"rot": (0, 16, -8)}}
    poses[4] = {"body": {"loc": (0, 0, -0.06), "rot": (0, 3, 0)}}

    poses[5] = {"body": {"loc": (0.14, 0, 0.12)}, "arm_r": {"rot": (0, -28, 0)}, "arm_l": {"rot": (0, 24, 0)}, "leg_r": {"rot": (0, 24, 0)}, "leg_l": {"rot": (0, -28, 0)}}
    poses[6] = {"body": {"loc": (0.26, 0, -0.08)}, "arm_r": {"rot": (0, -8, 0)}, "arm_l": {"rot": (0, 8, 0)}}
    poses[7] = {"body": {"loc": (0.14, 0, 0.14)}, "arm_r": {"rot": (0, 24, 0)}, "arm_l": {"rot": (0, -28, 0)}, "leg_r": {"rot": (0, -28, 0)}, "leg_l": {"rot": (0, 24, 0)}}
    poses[8] = {"body": {"loc": (0.04, 0, -0.06)}}

    poses[9] = {"body": {"loc": (-0.18, 0, -0.18), "rot": (0, -14, 0)}, "arm_r": {"rot": (0, -35, 0)}, "arm_l": {"rot": (0, -35, 0)}}
    poses[10] = {"body": {"loc": (-0.28, 0, -0.28), "rot": (0, -22, 0)}, "arm_r": {"rot": (0, -58, 0)}, "arm_l": {"rot": (0, -58, 0)}, "head": {"rot": (0, 18, 0)}}
    poses[11] = {"body": {"loc": (-0.34, 0, -0.32), "rot": (0, -26, 0)}, "arm_r": {"rot": (0, -72, 0)}, "arm_l": {"rot": (0, -72, 0)}}
    poses[12] = {"body": {"loc": (-0.38, 0, -0.34), "rot": (0, -28, 0)}, "arm_r": {"rot": (0, -80, 0)}, "arm_l": {"rot": (0, -80, 0)}}

    poses[13] = {"body": {"loc": (0.22, 0, 0.14), "rot": (0, 12, 0)}, "arm_r": {"rot": (0, 32, 0)}, "arm_l": {"rot": (0, 32, 0)}}
    poses[14] = {"body": {"loc": (0.42, 0, -0.18), "rot": (0, 26, 0)}, "arm_r": {"rot": (0, 62, 0)}, "arm_l": {"rot": (0, 58, 0)}, "head": {"rot": (0, 22, 0)}}
    poses[15] = {"body": {"loc": (0.34, 0, -0.14), "rot": (0, 20, 0)}, "arm_r": {"rot": (0, 50, 0)}, "arm_l": {"rot": (0, 48, 0)}}
    poses[16] = {"body": {"loc": (0.12, 0, -0.04)}, "arm_r": {"rot": (0, 16, 0)}}

    poses[17] = {"body": {"loc": (-0.10, 0, 0.12), "rot": (0, -22, 0)}, "head": {"rot": (0, -26, 0)}, "arm_r": {"rot": (-18, -42, 0)}, "arm_l": {"rot": (18, -42, 0)}}
    poses[18] = {"body": {"loc": (-0.16, 0, 0.24), "rot": (0, -32, 0)}, "head": {"rot": (0, -34, 0)}, "arm_r": {"rot": (-26, -64, 0)}, "arm_l": {"rot": (26, -64, 0)}}
    poses[19] = {"body": {"loc": (-0.12, 0, 0.22), "rot": (0, -30, 0)}, "head": {"rot": (0, -30, 0)}, "arm_r": {"rot": (-24, -60, 0)}, "arm_l": {"rot": (24, -60, 0)}}
    poses[20] = {"body": {"loc": (-0.04, 0, 0.08), "rot": (0, -14, 0)}}

    poses[21] = {"body": {"loc": (-0.24, 0, 0.06), "rot": (0, -18, -12)}, "head": {"rot": (0, -20, 0)}}
    poses[22] = {"body": {"loc": (-0.38, 0, -0.04), "rot": (0, -28, -18)}, "head": {"rot": (0, -28, 0)}, "arm_r": {"rot": (-28, -32, 0)}, "arm_l": {"rot": (28, -32, 0)}}
    poses[23] = {"body": {"loc": (-0.22, 0, -0.08), "rot": (0, -16, -8)}}
    poses[24] = {"body": {"loc": (-0.08, 0, 0.0), "rot": (0, -6, 0)}}

    # Ground-collapse Death (zero upright tail-stand)
    poses[25] = {"body": {"loc": (0.0, 0, -0.45), "rot": (0, 12, 0)}, "arm_r": {"rot": (0, -26, 0)}, "leg_r": {"rot": (0, 26, 0)}}
    poses[26] = {"body": {"loc": (0.0, 0, -0.95), "rot": (0, 18, 0)}, "arm_r": {"rot": (0, -52, 0)}, "arm_l": {"rot": (0, -48, 0)}, "leg_r": {"rot": (0, 52, 0)}, "leg_l": {"rot": (0, 48, 0)}}
    poses[27] = {"body": {"loc": (0.0, 0, -1.25), "rot": (0, 12, 0), "scale": (1.0, 0.9, 0.65)}}
    poses[28] = {"root": {"scale": (0.90, 0.90, 0.22), "loc": (0.0, 0, -0.04)}, "body": {"loc": (0.0, 0, -1.35), "rot": (0, 6, 0)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={slam_fx: [14, 15], meteo_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("arena_b1_behemoth")


# ============================================================================
# 3. FLORA DEVORADORA (128x128 Boss — Carnivorous Queen Rafflesia + Thorn Vines)
# ============================================================================
def build_arena_b2_flora() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.16, foot_margin_px=6.5)

    m_stem = kit.make_toon_mat("FD_ThornStem", "#11241c", "#1d4a31", "#337d46", "#6cc46f", "#a8f09e", 0.45)
    m_petal = kit.make_toon_mat("FD_CrimsonPetal", "#380d24", "#70173e", "#b52656", "#f06586", "#ffa6ba", 0.48)
    m_maw = kit.make_toon_mat("FD_AbyssMaw", "#14081a", "#260f2e", "#401a4a", "#662c70", "#8a4796", 0.20)
    m_fang = kit.make_toon_mat("FD_IvoryFang", "#3d332c", "#7a6955", "#c9b28d", "#fff2cf", "#ffffff", 0.35)
    m_acid = kit.make_toon_mat("FD_AcidCore", "#297300", "#61c912", "#a8ff3d", "#f0ffc2", "#ffffff", 0.25, emissive_hex="#9cff38")

    arm = kit.create_armature("FloraDevoradora", rot_z_deg=-48.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.6)),
        ("stem", "root", (0, 0, 0.45), (0.15, 0, 2.75)),
        ("head", "stem", (0.20, 0, 2.85), (0.85, 0, 3.65)),
        ("vine_r", "stem", (0.10, -0.52, 1.65), (1.35, -1.15, 2.55)),
        ("vine_l", "stem", (0.10, 0.52, 1.65), (1.20, 1.18, 2.75)),
    ])

    # Twisted Root Base (grounded at Z = 0.0) & S-Curved Thorny Stem
    for ri, ang_deg in enumerate((0, 72, 144, 216, 288)):
        a = math.radians(ang_deg)
        rt = kit.add_lofted_tube(f"FD_Root{ri}", [
            ((math.cos(a) * 0.25, math.sin(a) * 0.25, 0.52), 0.28, 0.26),
            ((math.cos(a) * 0.85, math.sin(a) * 0.85, 0.24), 0.22, 0.20),
            ((math.cos(a) * 1.42, math.sin(a) * 1.42, 0.12), 0.10, 0.10),
        ], 8, mat=m_stem)
        kit.bind_to_bone(rt, arm, "root")

    stem = kit.add_lofted_tube("FD_Stem", [
        ((0.0, 0.0, 0.25), 0.52, 0.52),
        ((-0.18, 0.0, 1.25), 0.44, 0.44),
        ((0.08, 0.0, 2.25), 0.46, 0.44),
        ((0.30, 0.0, 2.95), 0.56, 0.52),
    ], 10, mat=m_stem)
    kit.bind_to_bone(stem, arm, "stem")

    # Sweeping Thorny Whip-Vines (Left & Right)
    for sgn, bname, side in ((-1.0, "vine_r", "R"), (1.0, "vine_l", "L")):
        vine = kit.add_lofted_tube(f"FD_Vine{side}", [
            ((0.08, 0.42 * sgn, 1.60), 0.22, 0.22),
            ((0.55, 0.92 * sgn, 1.92), 0.18, 0.18),
            ((1.15, 1.10 * sgn, 2.48), 0.14, 0.14),
            ((1.58, 0.95 * sgn, 2.95), 0.05, 0.05),
        ], 8, mat=m_stem)
        kit.bind_to_bone(vine, arm, bname)
        for ti, (tx, tz) in enumerate(((0.62, 2.02), (1.05, 2.40), (1.35, 2.75))):
            thorn = kit.add_spike_or_claw(f"FD_Thorn{side}_{ti}", (tx, 0.98 * sgn, tz), (0.24, 0.12 * sgn, 0.26), 0.085, 6, mat=m_petal)
            kit.bind_to_bone(thorn, arm, bname)

    # Colossal 6-Petal Carnivorous Rafflesia Maw + Ivory Fangs + Glowing Acid Core Eye
    maw_cup = kit.add_dome_or_orb("FD_MawCup", (0.58, 0.0, 3.38), (0.86, 1.06, 0.98), 14, 8, mat=m_maw)
    kit.bind_to_bone(maw_cup, arm, "head")
    core_eye = kit.add_dome_or_orb("FD_AcidCore", (1.28, -0.04, 3.42), (0.34, 0.40, 0.40), 12, 8, mat=m_acid)
    kit.bind_to_bone(core_eye, arm, "head")

    for pi in range(6):
        ang = math.radians(pi * 60.0 + 15.0)
        py = math.cos(ang) * 0.98
        pz = 3.40 + math.sin(ang) * 0.92
        petal = kit.add_dome_or_orb(
            f"FD_Petal{pi}", (0.48, py, pz), (0.38, 0.72, 0.68), 10, 6, mat=m_petal
        )
        kit.bind_to_bone(petal, arm, "head")
        if pi in (1, 2, 4, 5):
            pod = kit.add_dome_or_orb(f"FD_PetalPod{pi}", (0.72, py * 0.92, pz), (0.14, 0.16, 0.16), 8, 6, mat=m_acid)
            kit.bind_to_bone(pod, arm, "head")

    # Ring of 8 Sharp Ivory Teeth framing the open Maw
    for fi in range(8):
        ang = math.radians(fi * 45.0)
        fy = math.cos(ang) * 0.56
        fz = 3.40 + math.sin(ang) * 0.54
        fang = kit.add_spike_or_claw(
            f"FD_Fang{fi}", (1.16, fy, fz), (0.26, -fy * 0.42, (3.40 - fz) * 0.42), 0.08, 6, mat=m_fang
        )
        kit.bind_to_bone(fang, arm, "head")

    lash_fx = kit.add_crescent_arc(
        "FD_VineLashFX", radius_outer=2.0, radius_inner=1.22, arc_deg_start=-44, arc_deg_end=76,
        thickness=0.11, center=(1.08, -0.25, 2.55), rot_deg=(12, 16, -8), mat=m_acid
    )
    kit.bind_to_bone(lash_fx, arm, "root")
    pollen_fx = kit.add_torus_ring("FD_PollenRingFX", (1.68, -0.10, 3.25), 0.72, 0.12, (64, 16, -22), 20, 6, mat=m_acid)
    kit.bind_to_bone(pollen_fx, arm, "root")

    poses = {}
    poses[1] = {}
    poses[2] = {"stem": {"rot": (0, 6, 0)}, "head": {"rot": (0, -6, 6)}, "vine_r": {"rot": (0, 12, 0)}, "vine_l": {"rot": (0, -12, 0)}}
    poses[3] = {"stem": {"rot": (0, 10, 0)}, "head": {"rot": (0, -10, -6)}, "vine_r": {"rot": (0, 18, 0)}, "vine_l": {"rot": (0, -18, 0)}}
    poses[4] = {"stem": {"rot": (0, 4, 0)}, "head": {"rot": (0, -4, 2)}}

    poses[5] = {"stem": {"rot": (0, 14, -8)}, "head": {"rot": (0, 8, 0)}, "vine_r": {"rot": (0, 22, 0)}, "vine_l": {"rot": (0, -22, 0)}}
    poses[6] = {"stem": {"rot": (0, 18, 0)}, "vine_r": {"rot": (0, -12, 0)}, "vine_l": {"rot": (0, 12, 0)}}
    poses[7] = {"stem": {"rot": (0, 14, 8)}, "vine_r": {"rot": (0, -24, 0)}, "vine_l": {"rot": (0, 24, 0)}}
    poses[8] = {"stem": {"rot": (0, 6, 0)}}

    poses[9] = {"stem": {"rot": (0, -14, 0)}, "head": {"rot": (0, -18, 0), "scale": (1.1, 1.1, 1.1)}, "vine_r": {"rot": (0, -32, 0)}, "vine_l": {"rot": (0, -32, 0)}}
    poses[10] = {"stem": {"rot": (0, -22, 0)}, "head": {"rot": (0, -26, 0), "scale": (1.18, 1.18, 1.18)}, "vine_r": {"rot": (0, -48, 0)}, "vine_l": {"rot": (0, -48, 0)}}
    poses[11] = {"stem": {"rot": (0, -28, 0)}, "head": {"rot": (0, -32, 0), "scale": (1.24, 1.24, 1.24)}, "vine_r": {"rot": (0, -60, 0)}, "vine_l": {"rot": (0, -60, 0)}}
    poses[12] = {"stem": {"rot": (0, -30, 0)}, "head": {"rot": (0, -36, 0), "scale": (1.28, 1.28, 1.28)}, "vine_r": {"rot": (0, -68, 0)}, "vine_l": {"rot": (0, -68, 0)}}

    poses[13] = {"stem": {"rot": (0, 22, 10)}, "head": {"rot": (0, 18, 0)}, "vine_r": {"rot": (0, 42, 0)}}
    poses[14] = {"stem": {"rot": (0, 36, 18)}, "head": {"rot": (0, 28, 0)}, "vine_r": {"rot": (0, 68, 18)}, "vine_l": {"rot": (0, 58, -18)}}
    poses[15] = {"stem": {"rot": (0, 28, 12)}, "vine_r": {"rot": (0, 54, 12)}, "vine_l": {"rot": (0, 46, -12)}}
    poses[16] = {"stem": {"rot": (0, 12, 4)}}

    poses[17] = {"stem": {"rot": (0, -14, 0)}, "head": {"rot": (0, -20, 0), "scale": (1.16, 1.16, 1.16)}}
    poses[18] = {"stem": {"rot": (0, 16, 0)}, "head": {"rot": (0, 10, 0), "scale": (1.26, 1.26, 1.26)}, "vine_r": {"rot": (-22, -40, 0)}, "vine_l": {"rot": (22, -40, 0)}}
    poses[19] = {"stem": {"rot": (0, 20, 0)}, "head": {"rot": (0, 14, 0), "scale": (1.30, 1.30, 1.30)}, "vine_r": {"rot": (-28, -48, 0)}, "vine_l": {"rot": (28, -48, 0)}}
    poses[20] = {"stem": {"rot": (0, 8, 0)}}

    poses[21] = {"stem": {"rot": (0, -22, -12)}, "head": {"rot": (0, -24, 0)}}
    poses[22] = {"stem": {"rot": (0, -32, -18)}, "head": {"rot": (0, -34, 0)}, "vine_r": {"rot": (0, -40, 0)}, "vine_l": {"rot": (0, -40, 0)}}
    poses[23] = {"stem": {"rot": (0, -18, -8)}}
    poses[24] = {"stem": {"rot": (0, -8, 0)}}

    poses[25] = {"stem": {"rot": (0, 24, 0)}, "head": {"rot": (0, 26, 0)}}
    poses[26] = {"stem": {"rot": (0, 52, 0)}, "head": {"rot": (0, 32, 0)}, "vine_r": {"rot": (0, 48, 0)}}
    poses[27] = {"stem": {"rot": (0, 76, 0), "loc": (0, 0, -0.35)}, "head": {"scale": (0.85, 0.85, 0.85)}}
    poses[28] = {"root": {"scale": (0.90, 0.90, 0.22), "loc": (0, 0, -0.02)}, "stem": {"rot": (0, 82, 0), "loc": (0, 0, -0.45)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={lash_fx: [14, 15], pollen_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("arena_b2_flora")


# ============================================================================
# 4. TIRANODRACO DAS CINZAS (128x128 Boss — Winged Volcanic Ash Wyvern)
# ============================================================================
def build_arena_b3_drake() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.14, foot_margin_px=6.5)

    m_scale = kit.make_toon_mat("TD_AshEmerald", "#142622", "#264d3e", "#3d7a58", "#74bd87", "#abffc0", 0.45)
    m_belly = kit.make_toon_mat("TD_BellyOchre", "#38251d", "#704d2c", "#b58545", "#edd180", "#fff0bd", 0.35)
    m_wing = kit.make_toon_mat("TD_RustWing", "#3b1719", "#752b22", "#bd492a", "#f0854a", "#ffc28a", 0.45)
    m_horn = kit.make_toon_mat("TD_WyrmHorn", "#2e2421", "#5e4b3d", "#997d5e", "#dec69e", "#fff0cf", 0.40)
    m_fire = kit.make_toon_mat("TD_MagmaGlow", "#8f1c00", "#d94b00", "#ff961a", "#fff080", "#ffffff", 0.25, emissive_hex="#ff8e24")

    arm = kit.create_armature("TiranodracoCinzas", rot_z_deg=-42.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.8)),
        ("body", "root", (-0.25, 0, 1.78), (0.55, 0, 2.38)),
        ("neck", "body", (0.52, 0, 2.38), (1.12, 0, 3.38)),
        ("head", "neck", (1.12, 0, 3.38), (1.78, 0, 3.68)),
        ("jaw", "head", (1.28, 0, 3.35), (1.82, 0, 3.25)),
        ("tail", "body", (-0.75, 0, 1.68), (-2.15, 0, 2.15)),
        ("wing_r", "body", (0.28, -0.52, 2.38), (-0.85, -1.38, 4.45)),
        ("wing_l", "body", (0.28, 0.52, 2.38), (-0.75, 1.48, 4.65)),
        ("leg_r", "body", (-0.25, -0.56, 1.55), (-0.15, -0.58, 0.05)),
        ("leg_l", "body", (-0.25, 0.56, 1.55), (-0.22, 0.58, 0.05)),
    ])

    # Muscular Wyvern Torso + Ochre Plated Chest Belly
    torso = kit.add_lofted_tube("TD_Torso", [
        ((-0.88, 0.0, 1.62), 0.54, 0.52),
        ((-0.15, 0.0, 1.88), 0.72, 0.68),
        ((0.55, 0.0, 2.32), 0.76, 0.72),
    ], 10, mat=m_scale)
    kit.bind_to_bone(torso, arm, "body")
    belly = kit.add_dome_or_orb("TD_BellyChest", (0.48, -0.04, 2.14), (0.64, 0.62, 0.68), 10, 8, mat=m_belly)
    kit.bind_to_bone(belly, arm, "body")

    # S-Curved Armored Dragon Neck + Magma Throat Core
    neck = kit.add_lofted_tube("TD_Neck", [
        ((0.48, 0.0, 2.32), 0.52, 0.48),
        ((0.76, 0.0, 2.86), 0.42, 0.40),
        ((1.12, 0.0, 3.38), 0.38, 0.36),
    ], 10, mat=m_scale)
    kit.bind_to_bone(neck, arm, "neck")
    throat_glow = kit.add_dome_or_orb("TD_ThroatMagma", (0.98, -0.02, 2.98), (0.32, 0.28, 0.32), 8, 6, mat=m_fire)
    kit.bind_to_bone(throat_glow, arm, "neck")

    # Horned Wyvern Skull + Hinged Fanged Jaw + Molten Eyes
    skull = kit.add_beveled_armor_plate("TD_Skull", (1.36, 0.0, 3.58), (0.96, 0.68, 0.56), 0.10, (0, 8, 0), taper_top_x=0.76, mat=m_scale)
    kit.bind_to_bone(skull, arm, "head")
    snout = kit.add_beveled_armor_plate("TD_Snout", (1.84, 0.0, 3.52), (0.62, 0.44, 0.34), 0.06, (0, 6, 0), taper_top_x=0.70, mat=m_scale)
    kit.bind_to_bone(snout, arm, "head")
    jaw = kit.add_beveled_armor_plate("TD_Jaw", (1.68, 0.0, 3.24), (0.78, 0.44, 0.24), 0.05, (0, -10, 0), mat=m_belly)
    kit.bind_to_bone(jaw, arm, "jaw")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye = kit.add_dome_or_orb(f"TD_Eye{sname}", (1.58, 0.24 * sgn, 3.64), (0.13, 0.09, 0.08), 8, 6, mat=m_fire)
        kit.bind_to_bone(eye, arm, "head")
        horn = kit.add_spike_or_claw(f"TD_Horn{sname}", (1.08, 0.22 * sgn, 3.76), (-0.72, 0.14 * sgn, 0.72), 0.14, 6, mat=m_horn)
        kit.bind_to_bone(horn, arm, "head")

    # Wide Sculpted Dragon Wings (Wing Arm Bones + Layered Bat Membrane Webs)
    for sgn, bname, side in ((-1.0, "wing_r", "R"), (1.0, "wing_l", "L")):
        y0 = 0.52 * sgn
        wing_arm = kit.add_lofted_tube(f"TD_WingBone{side}", [
            ((0.28, y0, 2.38), 0.16, 0.16),
            ((-0.24, y0 + 0.48 * sgn, 3.55), 0.14, 0.14),
            ((-0.78, y0 + 0.96 * sgn, 4.48), 0.10, 0.10),
        ], 8, mat=m_scale)
        kit.bind_to_bone(wing_arm, arm, bname)
        membrane = kit.add_cape_or_cloth(f"TD_WingMembrane{side}", [
            [(0.24, y0, 2.32), (-0.22, y0 + 0.48 * sgn, 3.52), (-0.78, y0 + 0.96 * sgn, 4.45)],
            [(-0.28, y0, 1.98), (-0.82, y0 + 0.40 * sgn, 2.75), (-1.45, y0 + 0.85 * sgn, 3.35)],
            [(-0.62, y0, 1.72), (-1.18, y0 + 0.30 * sgn, 2.15), (-1.82, y0 + 0.65 * sgn, 2.35)],
        ], thickness=0.07, mat=m_wing)
        kit.bind_to_bone(membrane, arm, bname)

    # Barbed Dragon Tail
    tail = kit.add_lofted_tube("TD_Tail", [
        ((-0.82, 0.0, 1.62), 0.34, 0.32),
        ((-1.48, 0.0, 1.68), 0.22, 0.20),
        ((-2.08, 0.0, 2.10), 0.12, 0.12),
        ((-2.42, 0.0, 2.48), 0.04, 0.04),
    ], 8, mat=m_scale)
    kit.bind_to_bone(tail, arm, "tail")

    # Muscular Clawed Dragon Legs at Z = 0.0
    for sgn, bname, side in ((-1.0, "leg_r", "R"), (1.0, "leg_l", "L")):
        y = 0.56 * sgn
        leg = kit.add_lofted_tube(f"TD_Leg{side}", [
            ((-0.25, y, 1.56), 0.34, 0.32),
            ((-0.12, y, 0.86), 0.26, 0.26),
            ((-0.18, y, 0.20), 0.24, 0.24),
        ], 10, mat=m_scale)
        kit.bind_to_bone(leg, arm, bname)
        claw_ft = kit.add_beveled_armor_plate(f"TD_Foot{side}", (0.04, y, 0.16), (0.66, 0.46, 0.32), 0.06, mat=m_horn)
        kit.bind_to_bone(claw_ft, arm, bname)

    bite_fx = kit.add_crescent_arc(
        "TD_FireSlashFX", radius_outer=1.88, radius_inner=1.12, arc_deg_start=-46, arc_deg_end=76,
        thickness=0.11, center=(1.35, -0.15, 2.55), rot_deg=(12, 16, -8), mat=m_fire
    )
    kit.bind_to_bone(bite_fx, arm, "root")
    breath_fx = kit.add_torus_ring("TD_BreathRingFX", (2.15, -0.06, 3.15), 0.68, 0.12, (62, 16, -22), 20, 6, mat=m_fire)
    kit.bind_to_bone(breath_fx, arm, "root")

    poses = {}
    poses[1] = {}
    poses[2] = {"body": {"loc": (0, 0, -0.08)}, "wing_r": {"rot": (-14, -8, 0)}, "wing_l": {"rot": (14, -8, 0)}, "neck": {"rot": (0, 5, 0)}}
    poses[3] = {"body": {"loc": (0, 0, -0.14)}, "wing_r": {"rot": (-24, -14, 0)}, "wing_l": {"rot": (24, -14, 0)}, "neck": {"rot": (0, 8, 0)}, "jaw": {"rot": (0, 14, 0)}}
    poses[4] = {"body": {"loc": (0, 0, -0.05)}, "wing_r": {"rot": (-10, -4, 0)}, "wing_l": {"rot": (10, -4, 0)}}

    poses[5] = {"body": {"loc": (0.12, 0, 0.24), "rot": (0, 8, 0)}, "wing_r": {"rot": (-32, -18, 0)}, "wing_l": {"rot": (32, -18, 0)}, "leg_r": {"rot": (0, -24, 0)}, "leg_l": {"rot": (0, 24, 0)}}
    poses[6] = {"body": {"loc": (0.24, 0, 0.42), "rot": (0, 12, 0)}, "wing_r": {"rot": (22, 10, 0)}, "wing_l": {"rot": (-22, 10, 0)}}
    poses[7] = {"body": {"loc": (0.14, 0, 0.18), "rot": (0, 6, 0)}, "wing_r": {"rot": (-26, -12, 0)}, "wing_l": {"rot": (26, -12, 0)}}
    poses[8] = {"body": {"loc": (0.04, 0, 0.04)}}

    poses[9] = {"body": {"loc": (-0.16, 0, -0.14), "rot": (0, -14, 0)}, "neck": {"rot": (0, -16, 0)}, "jaw": {"rot": (0, 22, 0)}, "wing_r": {"rot": (-28, 0, 0)}, "wing_l": {"rot": (28, 0, 0)}}
    poses[10] = {"body": {"loc": (-0.26, 0, -0.22), "rot": (0, -22, 0)}, "neck": {"rot": (0, -24, 0)}, "jaw": {"rot": (0, 32, 0)}, "wing_r": {"rot": (-42, 0, 0)}, "wing_l": {"rot": (42, 0, 0)}}
    poses[11] = {"body": {"loc": (-0.32, 0, -0.26), "rot": (0, -26, 0)}, "neck": {"rot": (0, -30, 0)}, "jaw": {"rot": (0, 38, 0)}}
    poses[12] = {"body": {"loc": (-0.34, 0, -0.28), "rot": (0, -28, 0)}, "neck": {"rot": (0, -34, 0)}, "jaw": {"rot": (0, 42, 0)}}

    poses[13] = {"body": {"loc": (0.20, 0, 0.14), "rot": (0, 16, 0)}, "neck": {"rot": (0, 22, 0)}, "jaw": {"rot": (0, 36, 0)}}
    poses[14] = {"body": {"loc": (0.38, 0, 0.06), "rot": (0, 28, 0)}, "neck": {"rot": (0, 38, 0)}, "head": {"rot": (0, 18, 0)}, "jaw": {"rot": (0, 42, 0)}, "wing_r": {"rot": (24, 18, 0)}, "wing_l": {"rot": (-24, 18, 0)}}
    poses[15] = {"body": {"loc": (0.30, 0, 0.04), "rot": (0, 22, 0)}, "neck": {"rot": (0, 28, 0)}, "jaw": {"rot": (0, 14, 0)}}
    poses[16] = {"body": {"loc": (0.10, 0, 0.0), "rot": (0, 8, 0)}}

    poses[17] = {"body": {"loc": (-0.12, 0, 0.12), "rot": (0, -18, 0)}, "neck": {"rot": (0, -24, 0)}, "jaw": {"rot": (0, 28, 0)}, "wing_r": {"rot": (-36, 0, 0)}, "wing_l": {"rot": (36, 0, 0)}}
    poses[18] = {"body": {"loc": (0.12, 0, 0.22), "rot": (0, 10, 0)}, "neck": {"rot": (0, 18, 0)}, "jaw": {"rot": (0, 44, 0)}, "wing_r": {"rot": (28, 0, 0)}, "wing_l": {"rot": (-28, 0, 0)}}
    poses[19] = {"body": {"loc": (0.18, 0, 0.24), "rot": (0, 14, 0)}, "neck": {"rot": (0, 22, 0)}, "jaw": {"rot": (0, 46, 0)}}
    poses[20] = {"body": {"loc": (0.06, 0, 0.08)}}

    poses[21] = {"body": {"loc": (-0.22, 0, 0.08), "rot": (0, -22, -12)}, "neck": {"rot": (0, -22, 0)}}
    poses[22] = {"body": {"loc": (-0.34, 0, 0.02), "rot": (0, -32, -18)}, "neck": {"rot": (0, -30, 0)}, "wing_r": {"rot": (-34, 0, 0)}, "wing_l": {"rot": (34, 0, 0)}}
    poses[23] = {"body": {"loc": (-0.20, 0, 0.02), "rot": (0, -16, -8)}}
    poses[24] = {"body": {"loc": (-0.06, 0, 0.0), "rot": (0, -6, 0)}}

    poses[25] = {"body": {"loc": (0, 0, -0.45), "rot": (0, 16, 0)}, "wing_r": {"rot": (32, 0, 0)}, "wing_l": {"rot": (-32, 0, 0)}}
    poses[26] = {"body": {"loc": (0, 0, -0.95), "rot": (0, 24, 0)}, "neck": {"rot": (0, 32, 0)}, "wing_r": {"rot": (52, 0, 0)}, "wing_l": {"rot": (-52, 0, 0)}}
    poses[27] = {"body": {"loc": (0, 0, -1.25), "rot": (0, 16, 0), "scale": (1.0, 0.9, 0.65)}, "neck": {"rot": (0, 38, 0)}}
    poses[28] = {"root": {"scale": (0.90, 0.90, 0.22), "loc": (0, 0, -0.04)}, "body": {"loc": (0, 0, -1.34), "rot": (0, 8, 0)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={bite_fx: [14, 15], breath_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("arena_b3_drake")


# ============================================================================
# 5. LEÃO-FORMIGA ABISSAL (128x128 Boss — Desert Antlion + Scorpion Venom Tail)
# ============================================================================
def build_arena_b4_sandlion() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.10, foot_margin_px=6.5)

    m_ochre = kit.make_toon_mat("SL_SandOchre", "#3b2119", "#784623", "#c47d33", "#f7cc6a", "#ffe9a8", 0.46)
    m_chitin = kit.make_toon_mat("SL_DarkChitin", "#1f1324", "#3d222b", "#633834", "#945b48", "#c28870", 0.38)
    m_bone = kit.make_toon_mat("SL_BoneTrim", "#423428", "#806b4f", "#cfb582", "#fff2bd", "#ffffff", 0.42)
    m_venom = kit.make_toon_mat("SL_CyanVenom", "#006b8f", "#00b8db", "#4cf5ff", "#ebffff", "#ffffff", 0.25, emissive_hex="#4cf5ff")

    arm = kit.create_armature("SandlionAbyssal", rot_z_deg=-42.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.8)),
        ("body", "root", (-0.30, 0, 1.55), (0.55, 0, 1.65)),
        ("head", "body", (0.85, 0, 1.68), (1.45, 0, 1.72)),
        ("pinc_r", "head", (1.28, -0.35, 1.58), (2.25, -0.45, 1.48)),
        ("pinc_l", "head", (1.28, 0.35, 1.58), (2.25, 0.45, 1.48)),
        ("tail1", "body", (-0.95, 0, 1.72), (-1.45, 0, 2.95)),
        ("tail2", "tail1", (-1.45, 0, 2.95), (-0.55, 0, 4.25)),
        ("legs_r", "body", (0.10, -0.75, 1.35), (0.10, -0.95, 0.06)),
        ("legs_l", "body", (0.10, 0.75, 1.35), (0.10, 0.95, 0.06)),
    ])

    # Segmented Armored Antlion Thorax & Abdomen
    abdomen = kit.add_lofted_tube("SL_Thorax", [
        ((-1.05, 0.0, 1.56), 0.72, 0.62),
        ((-0.25, 0.0, 1.68), 0.96, 0.82),
        ((0.68, 0.0, 1.65), 0.88, 0.76),
    ], 12, mat=m_ochre)
    kit.bind_to_bone(abdomen, arm, "body")
    for ci, cx in enumerate((-0.65, 0.0, 0.62)):
        ridge = kit.add_beveled_armor_plate(f"SL_CarapacePlate{ci}", (cx, 0.0, 2.18), (0.54, 1.34 - abs(cx) * 0.25, 0.34), 0.08, (0, -6, 0), mat=m_chitin)
        kit.bind_to_bone(ridge, arm, "body")

    # Armored Head + 4 Glowing Cyan Compound Eyes + Giant Pincer Mandibles
    head = kit.add_beveled_armor_plate("SL_Head", (1.12, 0.0, 1.66), (0.76, 1.12, 0.68), 0.12, mat=m_chitin)
    kit.bind_to_bone(head, arm, "head")
    collar = kit.add_beveled_armor_plate("SL_BoneCollar", (0.86, 0.0, 1.80), (0.34, 1.24, 0.62), 0.08, mat=m_bone)
    kit.bind_to_bone(collar, arm, "head")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        e1 = kit.add_dome_or_orb(f"SL_EyeA{sname}", (1.44, 0.28 * sgn, 1.82), (0.12, 0.12, 0.10), 8, 6, mat=m_venom)
        e2 = kit.add_dome_or_orb(f"SL_EyeB{sname}", (1.36, 0.46 * sgn, 1.72), (0.09, 0.09, 0.08), 8, 6, mat=m_venom)
        kit.bind_to_bone(e1, arm, "head")
        kit.bind_to_bone(e2, arm, "head")

    for sgn, bname, side in ((-1.0, "pinc_r", "R"), (1.0, "pinc_l", "L")):
        pinc = kit.add_spike_or_claw(
            f"SL_Pincer{side}", (1.28, 0.42 * sgn, 1.54), (1.08, -0.22 * sgn, 0.04),
            radius=0.22, curve_mid=(0.0, 0.36 * sgn, 0.05), mat=m_bone,
        )
        kit.bind_to_bone(pinc, arm, bname)

    # Towering 5-Segment Arching Scorpion Tail + Glowing Cyan Venom Stinger Bulb
    tail_low = kit.add_lofted_tube("SL_TailLower", [
        ((-0.95, 0.0, 1.72), 0.38, 0.34),
        ((-1.42, 0.0, 2.34), 0.32, 0.28),
        ((-1.45, 0.0, 2.98), 0.28, 0.25),
    ], 10, mat=m_chitin)
    kit.bind_to_bone(tail_low, arm, "tail1")
    tail_up = kit.add_lofted_tube("SL_TailUpper", [
        ((-1.45, 0.0, 2.98), 0.26, 0.24),
        ((-1.15, 0.0, 3.82), 0.24, 0.22),
        ((-0.45, 0.0, 4.32), 0.22, 0.20),
        ((0.28, 0.0, 4.28), 0.28, 0.24),
    ], 10, mat=m_ochre)
    kit.bind_to_bone(tail_up, arm, "tail2")
    venom_bulb = kit.add_dome_or_orb("SL_VenomBulb", (0.38, 0.0, 4.24), (0.28, 0.26, 0.26), 10, 8, mat=m_venom)
    kit.bind_to_bone(venom_bulb, arm, "tail2")
    stinger = kit.add_spike_or_claw("SL_Stinger", (0.52, 0.0, 4.18), (0.58, 0.0, -0.34), 0.12, 6, mat=m_bone)
    kit.bind_to_bone(stinger, arm, "tail2")

    # 6 Articulated Chitin Insectoid Legs Grounded at Z = 0.0
    for sgn, bname, side in ((-1.0, "legs_r", "R"), (1.0, "legs_l", "L")):
        for li, lx in enumerate((0.55, -0.05, -0.65)):
            leg = kit.add_lofted_tube(f"SL_Leg{side}_{li}", [
                ((lx, 0.72 * sgn, 1.35), 0.16, 0.16),
                ((lx + 0.06, 1.12 * sgn, 0.92), 0.14, 0.14),
                ((lx + 0.10, 0.98 * sgn, 0.12), 0.12, 0.12),
            ], 8, mat=m_chitin)
            kit.bind_to_bone(leg, arm, bname)
            tip = kit.add_beveled_armor_plate(f"SL_ClawFoot{side}_{li}", (lx + 0.14, 0.98 * sgn, 0.12), (0.28, 0.24, 0.24), 0.04, mat=m_bone)
            kit.bind_to_bone(tip, arm, bname)

    clamp_fx = kit.add_crescent_arc(
        "SL_PincerArcFX", radius_outer=1.65, radius_inner=0.95, arc_deg_start=-48, arc_deg_end=76,
        thickness=0.11, center=(1.35, -0.15, 1.72), rot_deg=(12, 16, -8), mat=m_bone
    )
    kit.bind_to_bone(clamp_fx, arm, "root")
    venom_fx = kit.add_torus_ring("SL_VenomRingFX", (1.65, -0.10, 3.15), 0.68, 0.12, (62, 16, -22), 20, 6, mat=m_venom)
    kit.bind_to_bone(venom_fx, arm, "root")

    poses = {}
    poses[1] = {}
    poses[2] = {"body": {"loc": (0, 0, -0.08)}, "tail2": {"rot": (0, 10, 0)}, "pinc_r": {"rot": (0, 0, 8)}, "pinc_l": {"rot": (0, 0, -8)}}
    poses[3] = {"body": {"loc": (0, 0, -0.12)}, "tail2": {"rot": (0, 18, 0)}, "pinc_r": {"rot": (0, 0, 14)}, "pinc_l": {"rot": (0, 0, -14)}}
    poses[4] = {"body": {"loc": (0, 0, -0.04)}, "tail2": {"rot": (0, 6, 0)}}

    poses[5] = {"body": {"loc": (0.14, 0, 0.08)}, "legs_r": {"rot": (0, -24, 0)}, "legs_l": {"rot": (0, 24, 0)}, "tail1": {"rot": (0, 10, 0)}}
    poses[6] = {"body": {"loc": (0.24, 0, -0.06)}, "legs_r": {"rot": (0, 18, 0)}, "legs_l": {"rot": (0, -18, 0)}}
    poses[7] = {"body": {"loc": (0.14, 0, 0.08)}, "legs_r": {"rot": (0, -24, 0)}, "legs_l": {"rot": (0, 24, 0)}}
    poses[8] = {"body": {"loc": (0.04, 0, -0.04)}}

    poses[9] = {"body": {"loc": (-0.16, 0, -0.14)}, "tail1": {"rot": (0, -16, 0)}, "tail2": {"rot": (0, -20, 0)}, "pinc_r": {"rot": (0, 0, -22)}, "pinc_l": {"rot": (0, 0, 22)}}
    poses[10] = {"body": {"loc": (-0.26, 0, -0.22)}, "tail1": {"rot": (0, -24, 0)}, "tail2": {"rot": (0, -30, 0)}, "pinc_r": {"rot": (0, 0, -32)}, "pinc_l": {"rot": (0, 0, 32)}}
    poses[11] = {"body": {"loc": (-0.30, 0, -0.26)}, "tail1": {"rot": (0, -30, 0)}, "tail2": {"rot": (0, -36, 0)}, "pinc_r": {"rot": (0, 0, -38)}, "pinc_l": {"rot": (0, 0, 38)}}
    poses[12] = {"body": {"loc": (-0.34, 0, -0.28)}, "tail1": {"rot": (0, -34, 0)}, "tail2": {"rot": (0, -40, 0)}, "pinc_r": {"rot": (0, 0, -42)}, "pinc_l": {"rot": (0, 0, 42)}}

    poses[13] = {"body": {"loc": (0.24, 0, 0.06)}, "pinc_r": {"rot": (0, 0, 12)}, "pinc_l": {"rot": (0, 0, -12)}}
    poses[14] = {"body": {"loc": (0.42, 0, -0.06)}, "pinc_r": {"rot": (0, 0, 26)}, "pinc_l": {"rot": (0, 0, -26)}, "tail2": {"rot": (0, 28, 0)}}
    poses[15] = {"body": {"loc": (0.34, 0, -0.04)}, "pinc_r": {"rot": (0, 0, 20)}, "pinc_l": {"rot": (0, 0, -20)}}
    poses[16] = {"body": {"loc": (0.12, 0, 0.0)}}

    poses[17] = {"body": {"loc": (-0.08, 0, -0.06)}, "tail1": {"rot": (0, 18, 0)}, "tail2": {"rot": (0, 34, 0)}}
    poses[18] = {"body": {"loc": (0.14, 0, -0.10)}, "tail1": {"rot": (0, 34, 0)}, "tail2": {"rot": (0, 52, 0)}}
    poses[19] = {"body": {"loc": (0.18, 0, -0.12)}, "tail1": {"rot": (0, 38, 0)}, "tail2": {"rot": (0, 58, 0)}}
    poses[20] = {"body": {"loc": (0.06, 0, -0.04)}, "tail1": {"rot": (0, 16, 0)}, "tail2": {"rot": (0, 24, 0)}}

    poses[21] = {"body": {"loc": (-0.22, 0, 0.08), "rot": (0, -16, -10)}, "tail2": {"rot": (0, -22, 0)}}
    poses[22] = {"body": {"loc": (-0.34, 0, 0.02), "rot": (0, -24, -16)}, "tail2": {"rot": (0, -32, 0)}}
    poses[23] = {"body": {"loc": (-0.20, 0, 0.0), "rot": (0, -14, -8)}}
    poses[24] = {"body": {"loc": (-0.06, 0, 0.0), "rot": (0, -6, 0)}}

    poses[25] = {"body": {"loc": (0, 0, -0.38)}, "tail1": {"rot": (0, -22, 0)}, "legs_r": {"rot": (0, 24, 0)}, "legs_l": {"rot": (0, 24, 0)}}
    poses[26] = {"body": {"loc": (0, 0, -0.78)}, "tail1": {"rot": (0, -45, 0)}, "tail2": {"rot": (0, -35, 0)}, "legs_r": {"rot": (0, 52, 0)}, "legs_l": {"rot": (0, 52, 0)}}
    poses[27] = {"body": {"loc": (0, 0, -1.04), "scale": (1.0, 0.9, 0.65)}, "tail1": {"rot": (0, -65, 0)}}
    poses[28] = {"root": {"scale": (0.90, 0.90, 0.22), "loc": (0, 0, -0.04)}, "body": {"loc": (0, 0, -1.12)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={clamp_fx: [14, 15], venom_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("arena_b4_sandlion")


def main() -> None:
    build_arena_spore()
    build_arena_b1_behemoth()
    build_arena_b2_flora()
    build_arena_b3_drake()
    build_arena_b4_sandlion()


if __name__ == "__main__":
    main()
