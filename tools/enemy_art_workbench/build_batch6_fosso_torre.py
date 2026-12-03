"""Build ETAPA 2 — Batch 6 (5 Bosses 128x128: Fosso Final R14-15 + Torre R01-R03) in Blender 5.3.

1. terro_boss_fosso_r14 (128x128, aberration_scar, boss)     - Avatar da Cicatriz
2. terro_boss_fosso_r15 (128x128, supreme_malakor, boss)     - Malakor, Soberano do Abismo (SUPREME BOSS)
3. terro_boss_torre_r01 (128x128, bronze_colossus, boss)     - Colosso de Bronze
4. terro_boss_torre_r02 (128x128, alabaster_archon, boss)    - Arconte de Alabastro
5. terro_boss_torre_r03 (128x128, eternal_librarian, boss)   - Bibliotecário Eterno

Run:
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --gpu-backend opengl \
      --python "tools/enemy_art_workbench/build_batch6_fosso_torre.py"
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2d_rig_kit as kit


# ============================================================================
# 1. AVATAR DA CICATRIZ (terro_boss_fosso_r14 — Living Rift Scar Aberration)
# ============================================================================
def build_terro_boss_fosso_r14() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.08, foot_margin_px=6.5)

    m_obs = kit.make_toon_mat("AC_Obsidian", "#0e0b14", "#1f172b", "#382a4d", "#5c467a", "#ff7096", 0.30)
    m_bas = kit.make_toon_mat("AC_Basalt", "#18141f", "#30283d", "#524566", "#806e9c", "#ffb3c6", 0.28)
    m_crim = kit.make_toon_mat("AC_ScarCrim", "#75081e", "#d6133a", "#ff4769", "#ffc7d1", "#ffffff", 0.18, emissive_hex="#ff2e58")
    m_vio = kit.make_toon_mat("AC_RiftViolet", "#520b73", "#a81cd6", "#e86bff", "#f8dbff", "#ffffff", 0.18, emissive_hex="#d947ff")

    arm = kit.create_armature("AvatarCicatrizBoss", rot_z_deg=-48.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("torso", "root", (0, 0, 1.35), (0, 0, 3.45)),
        ("head", "torso", (0, 0, 3.45), (0.12, 0, 4.55)),
        ("arm_r", "torso", (0.04, -1.04, 2.95), (0.76, -1.48, 1.62)),
        ("arm_l", "torso", (0.04, 1.04, 2.95), (0.76, 1.48, 1.62)),
        ("shards", "torso", (0, 0, 2.35), (0, 0, 3.25)),
    ])

    # Tapered Fractured Obsidian Monolith Halves split vertically by Blazing Rift Scar!
    lower_tip = kit.add_lofted_tube("AC_LowerSpire", [
        ((0.0, 0.0, 0.56), 0.12, 0.10),
        ((0.0, 0.0, 1.25), 0.54, 0.42),
        ((0.0, 0.0, 1.95), 0.78, 0.60),
    ], 8, mat=m_obs, smooth=False)
    kit.bind_to_bone(lower_tip, arm, "torso")

    scar_fissure = kit.add_beveled_armor_plate(
        "AC_ScarFissure", (0.28, 0.0, 2.48), (0.64, 0.36, 1.78), 0.04, taper_top_x=0.72, mat=m_crim
    )
    kit.bind_to_bone(scar_fissure, arm, "torso")
    scar_inner = kit.add_dome_or_orb("AC_ScarCore", (0.48, 0.0, 2.52), (0.28, 0.24, 0.42), 10, 8, mat=m_vio)
    kit.bind_to_bone(scar_inner, arm, "torso")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        half = kit.add_beveled_armor_plate(
            f"AC_SplitChest{sname}", (0.04, 0.54 * sgn, 2.65), (1.04, 0.74, 1.38), 0.08,
            rot_deg=(10 * sgn, 0, 0), taper_top_x=0.82, mat=m_obs
        )
        kit.bind_to_bone(half, arm, "torso")
        pauldron = kit.add_beveled_armor_plate(
            f"AC_Shoulder{sname}", (0.0, 1.08 * sgn, 3.28), (0.98, 0.72, 0.88), 0.06,
            rot_deg=(24 * sgn, -12, 0), taper_top_x=0.45, mat=m_bas
        )
        kit.bind_to_bone(pauldron, arm, "torso")

    # Split Asymmetric Obsidian Helm + Vertical Crimson Scar Eye + Jagged Crown Halo
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        cheek = kit.add_beveled_armor_plate(
            f"AC_HelmHalf{sname}", (0.12, 0.26 * sgn, 3.86), (0.76, 0.38, 0.92), 0.06,
            rot_deg=(10 * sgn, 0, 0), taper_top_x=0.45, mat=m_obs
        )
        kit.bind_to_bone(cheek, arm, "head")
    scar_eye = kit.add_beveled_armor_plate("AC_ScarEye", (0.46, 0.0, 3.86), (0.20, 0.16, 0.58), 0.03, mat=m_crim)
    kit.bind_to_bone(scar_eye, arm, "head")
    for ci, ang_deg in enumerate((-60, -20, 20, 60)):
        a = math.radians(ang_deg)
        sp = kit.add_spike_or_claw(
            f"AC_CrownHorn{ci}", (-0.08, math.sin(a) * 0.44, 4.24),
            (-0.18, math.sin(a) * 0.24, 0.68 - abs(ci - 1.5) * 0.10), 0.10, 5, mat=m_vio if ci in (1, 2) else m_bas
        )
        kit.bind_to_bone(sp, arm, "head")

    # Continuous Obsidian & Crimson Fissure-Claw Arms
    for sgn, bname, side in ((-1.0, "arm_r", "R"), (1.0, "arm_l", "L")):
        y = 1.04 * sgn
        arm_t = kit.add_lofted_tube(f"AC_Arm{side}", [
            ((0.04, y, 2.95), 0.28, 0.26),
            ((0.36, y * 1.32, 2.25), 0.24, 0.22),
            ((0.68, y * 1.42, 1.68), 0.28, 0.26),
        ], 8, mat=m_obs)
        kit.bind_to_bone(arm_t, arm, bname)
        gaunt = kit.add_beveled_armor_plate(f"AC_Gaunt{side}", (0.76, y * 1.42, 1.62), (0.52, 0.44, 0.44), 0.05, mat=m_bas)
        kit.bind_to_bone(gaunt, arm, bname)
        blade = kit.add_spike_or_claw(f"AC_RiftBlade{side}", (0.94, y * 1.42, 1.58), (0.72, -0.14 * sgn, -0.58), 0.14, 5, mat=m_crim)
        kit.bind_to_bone(blade, arm, bname)

    for si, (sx, sy, sz) in enumerate(((1.18, -1.04, 2.95), (-1.12, -0.96, 2.55), (-0.98, 1.12, 3.10), (1.08, 1.06, 2.45))):
        sh = kit.add_beveled_armor_plate(f"AC_Shard{si}", (sx, sy, sz), (0.28, 0.22, 0.64), 0.03, (14 * si, 20, 18 * si), taper_top_x=0.32, mat=m_obs)
        kit.bind_to_bone(sh, arm, "shards")
        glow = kit.add_dome_or_orb(f"AC_ShardGlow{si}", (sx, sy, sz), (0.14, 0.14, 0.18), 6, 4, mat=m_crim if si % 2 == 0 else m_vio)
        kit.bind_to_bone(glow, arm, "shards")

    scar_fx = kit.add_crescent_arc(
        "AC_ScarArcFX", radius_outer=1.94, radius_inner=1.20, arc_deg_start=-48, arc_deg_end=76,
        thickness=0.12, center=(1.42, -0.18, 2.45), rot_deg=(12, 16, -6), mat=m_crim
    )
    kit.bind_to_bone(scar_fx, arm, "root")
    ring_fx = kit.add_torus_ring("AC_RiftRingFX", (1.44, -0.08, 2.65), 0.84, 0.12, (62, 18, -22), 20, 6, mat=m_vio)
    kit.bind_to_bone(ring_fx, arm, "root")

    poses = {}
    poses[1] = {"shards": {"rot": (0, 0, 0)}}
    poses[2] = {"torso": {"loc": (0, 0, 0.16)}, "arm_r": {"rot": (0, -8, 0)}, "arm_l": {"rot": (0, 8, 0)}, "shards": {"rot": (0, 45, 0)}}
    poses[3] = {"torso": {"loc": (0, 0, 0.28)}, "arm_r": {"rot": (0, -14, 0)}, "arm_l": {"rot": (0, 14, 0)}, "shards": {"rot": (0, 90, 0)}}
    poses[4] = {"torso": {"loc": (0, 0, 0.12)}, "shards": {"rot": (0, 135, 0)}}

    poses[5] = {"torso": {"loc": (0.14, 0, 0.20), "rot": (0, 12, 0)}, "shards": {"rot": (0, 60, 0)}}
    poses[6] = {"torso": {"loc": (0.26, 0, 0.30), "rot": (0, 16, 0)}, "shards": {"rot": (0, 120, 0)}}
    poses[7] = {"torso": {"loc": (0.16, 0, 0.16), "rot": (0, 10, 0)}, "shards": {"rot": (0, 180, 0)}}
    poses[8] = {"torso": {"loc": (0.04, 0, 0.04)}, "shards": {"rot": (0, 240, 0)}}

    poses[9] = {"torso": {"loc": (-0.14, 0, 0.16), "rot": (0, -14, 0)}, "arm_r": {"rot": (-14, -30, 0)}, "arm_l": {"rot": (14, -30, 0)}, "shards": {"rot": (0, 75, 0), "scale": (1.16, 1.16, 1.16)}}
    poses[10] = {"torso": {"loc": (-0.22, 0, 0.24), "rot": (0, -22, 0)}, "arm_r": {"rot": (-22, -48, 0)}, "arm_l": {"rot": (22, -48, 0)}, "shards": {"rot": (0, 150, 0), "scale": (1.26, 1.26, 1.26)}}
    poses[11] = {"torso": {"loc": (-0.26, 0, 0.30), "rot": (0, -26, 0)}, "arm_r": {"rot": (-28, -58, 0)}, "arm_l": {"rot": (28, -58, 0)}, "shards": {"rot": (0, 225, 0), "scale": (1.32, 1.32, 1.32)}}
    poses[12] = {"torso": {"loc": (-0.28, 0, 0.32), "rot": (0, -28, 0)}, "arm_r": {"rot": (-32, -64, 0)}, "arm_l": {"rot": (32, -64, 0)}, "shards": {"rot": (0, 300, 0), "scale": (1.36, 1.36, 1.36)}}

    poses[13] = {"torso": {"loc": (0.20, 0, 0.14), "rot": (0, 14, 0)}, "arm_r": {"rot": (0, 32, 12)}}
    poses[14] = {"torso": {"loc": (0.38, 0, -0.06), "rot": (0, 26, 0)}, "arm_r": {"rot": (16, 62, 18)}, "arm_l": {"rot": (-14, 46, -12)}}
    poses[15] = {"torso": {"loc": (0.30, 0, -0.02), "rot": (0, 20, 0)}, "arm_r": {"rot": (12, 48, 14)}}
    poses[16] = {"torso": {"loc": (0.12, 0, 0.04)}, "arm_r": {"rot": (0, 16, 4)}}

    poses[17] = {"torso": {"loc": (-0.06, 0, 0.22), "rot": (0, -14, 0)}, "arm_r": {"rot": (-24, -34, 0)}, "arm_l": {"rot": (24, -34, 0)}, "shards": {"rot": (0, 80, 0)}}
    poses[18] = {"torso": {"loc": (0.04, 0, 0.34), "rot": (0, -20, 0)}, "arm_r": {"rot": (-34, -48, 0)}, "arm_l": {"rot": (34, -48, 0)}, "shards": {"rot": (0, 175, 0), "scale": (1.30, 1.30, 1.30)}}
    poses[19] = {"torso": {"loc": (0.10, 0, 0.30), "rot": (0, -16, 0)}, "arm_r": {"rot": (-30, -44, 0)}, "arm_l": {"rot": (30, -44, 0)}, "shards": {"rot": (0, 270, 0), "scale": (1.34, 1.34, 1.34)}}
    poses[20] = {"torso": {"loc": (0.04, 0, 0.12)}, "shards": {"rot": (0, 330, 0)}}

    poses[21] = {"torso": {"loc": (-0.20, 0, 0.06), "rot": (0, -16, -10)}, "head": {"rot": (0, -20, 0)}}
    poses[22] = {"torso": {"loc": (-0.34, 0, -0.04), "rot": (0, -26, -16)}, "head": {"rot": (0, -28, 0)}, "arm_r": {"rot": (22, -24, 0)}, "arm_l": {"rot": (-22, -24, 0)}}
    poses[23] = {"torso": {"loc": (-0.18, 0, 0.0), "rot": (0, -14, -8)}}
    poses[24] = {"torso": {"loc": (-0.06, 0, 0.02), "rot": (0, -4, 0)}}

    poses[25] = {"torso": {"loc": (0, 0, -0.45), "rot": (0, 24, 0)}, "shards": {"scale": (0.7, 0.7, 0.7)}}
    poses[26] = {"torso": {"loc": (0, 0, -0.95), "rot": (0, 48, 0)}, "shards": {"scale": (0.4, 0.4, 0.4)}}
    poses[27] = {"torso": {"loc": (0, 0, -1.28), "rot": (0, 68, 0)}, "root": {"scale": (1.03, 0.42, 1.03)}, "shards": {"scale": (0.15, 0.15, 0.15)}}
    poses[28] = {"root": {"scale": (1.05, 0.24, 1.05), "loc": (0, 0, 0.02)}, "torso": {"loc": (0, 0, -1.42), "rot": (0, 76, 0)}, "shards": {"scale": (0.02, 0.02, 0.02)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={scar_fx: [14, 15], ring_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r14")


# ============================================================================
# 2. MALAKOR, SOBERANO DO ABISMO (terro_boss_fosso_r15 — SUPREME BOSS)
# ============================================================================
def build_terro_boss_fosso_r15() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.10, foot_margin_px=6.5)

    m_plate = kit.make_toon_mat("MK_AbyssPlate", "#0f0a1c", "#21153b", "#3c2666", "#6645a3", "#ff85d6", 0.32)
    m_steel = kit.make_toon_mat("MK_Steel", "#201e2b", "#403c52", "#6b6587", "#9f99bd", "#d9c7ff", 0.28)
    m_blade = kit.make_toon_mat("MK_CrimsonBlade", "#4d0a18", "#94142d", "#d92646", "#ff6b81", "#ffc4cd", 0.30)
    m_mag = kit.make_toon_mat("MK_AbyssMag", "#7a0a58", "#d9189c", "#ff57ca", "#ffdcf5", "#ffffff", 0.18, emissive_hex="#ff3bc2")
    m_crim = kit.make_toon_mat("MK_AbyssCrim", "#800a1a", "#e01933", "#ff5468", "#ffd1d6", "#ffffff", 0.18, emissive_hex="#ff2e4d")

    arm = kit.create_armature("MalakorSupremeBoss", rot_z_deg=-48.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("pelvis", "root", (0, 0, 1.32), (0, 0, 1.72)),
        ("torso", "pelvis", (0, 0, 1.72), (0.06, 0, 3.62)),
        ("head", "torso", (0.10, 0, 3.62), (0.26, 0, 4.55)),
        ("wing_r", "torso", (-0.28, -0.62, 3.15), (-0.75, -1.92, 4.25)),
        ("wing_l", "torso", (-0.28, 0.62, 3.15), (-0.75, 1.92, 4.25)),
        ("arm_r", "torso", (0.06, -1.24, 3.18), (0.78, -1.38, 1.82)),
        ("arm_l", "torso", (0.06, 1.24, 3.18), (0.68, 1.38, 1.92)),
        ("leg_r", "pelvis", (-0.04, -0.62, 1.32), (0.0, -0.66, 0.06)),
        ("leg_l", "pelvis", (-0.04, 0.62, 1.32), (0.0, 0.66, 0.06)),
    ])

    # Grounded Sovereign Armored Greaves & Imperial Abyssal War-Skirt at Z=0.0
    pelvis = kit.add_beveled_armor_plate("MK_Belt", (0.02, 0.0, 1.54), (1.14, 1.56, 0.52), 0.07, mat=m_steel)
    kit.bind_to_bone(pelvis, arm, "pelvis")
    war_skirt = kit.add_lofted_tube("MK_WarSkirt", [
        ((-0.06, 0.0, 0.24), 0.96, 1.12),
        ((0.0, 0.0, 0.92), 0.80, 0.92),
        ((0.02, 0.0, 1.56), 0.68, 0.78),
    ], 10, mat=m_plate)
    kit.bind_to_bone(war_skirt, arm, "pelvis")

    for sgn, bname, side in ((-1.0, "leg_r", "R"), (1.0, "leg_l", "L")):
        y = 0.62 * sgn
        greave = kit.add_lofted_tube(f"MK_Leg{side}", [
            ((-0.04, y, 1.38), 0.30, 0.28),
            ((0.04, y, 0.72), 0.28, 0.26),
            ((0.06, y, 0.24), 0.26, 0.24),
        ], 8, mat=m_steel)
        kit.bind_to_bone(greave, arm, bname)
        boot = kit.add_beveled_armor_plate(f"MK_Sabatons{side}", (0.18, y, 0.16), (0.86, 0.48, 0.32), 0.05, mat=m_plate)
        kit.bind_to_bone(boot, arm, bname)

    # Massive Royal Obsidian Cuirass + Blazing Magenta Abyssal Core Sphere + Steel Ribs
    cuirass = kit.add_beveled_armor_plate("MK_Cuirass", (0.04, 0.0, 2.75), (1.26, 1.82, 1.78), 0.12, (0, 6, 0), taper_top_x=0.88, mat=m_plate)
    kit.bind_to_bone(cuirass, arm, "torso")
    core_ring = kit.add_torus_ring("MK_CoreRing", (0.64, 0.0, 2.66), 0.46, 0.09, (0, 90, 0), 16, 6, mat=m_steel)
    kit.bind_to_bone(core_ring, arm, "torso")
    abyss_core = kit.add_dome_or_orb("MK_AbyssCore", (0.66, 0.0, 2.66), (0.34, 0.38, 0.38), 12, 8, mat=m_mag)
    kit.bind_to_bone(abyss_core, arm, "torso")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        pauldron = kit.add_beveled_armor_plate(
            f"MK_Pauldron{sname}", (0.06, 1.24 * sgn, 3.38), (1.24, 0.92, 0.78), 0.08,
            rot_deg=(18 * sgn, 0, 0), taper_top_x=0.72, mat=m_steel
        )
        kit.bind_to_bone(pauldron, arm, "torso")
        gem = kit.add_dome_or_orb(f"MK_PauldronGem{sname}", (0.58, 1.24 * sgn, 3.36), (0.14, 0.18, 0.16), 8, 6, mat=m_mag)
        kit.bind_to_bone(gem, arm, "torso")

    # Sweeping Jagged Abyssal Wings (inside +-2.05m span)
    for sgn, bname, side in ((-1.0, "wing_r", "R"), (1.0, "wing_l", "L")):
        strut = kit.add_lofted_tube(f"MK_WingStrut{side}", [
            ((-0.24, 0.56 * sgn, 3.16), 0.18, 0.16),
            ((-0.52, 1.24 * sgn, 3.84), 0.14, 0.12),
            ((-0.78, 1.92 * sgn, 4.32), 0.08, 0.08),
        ], 8, mat=m_plate)
        kit.bind_to_bone(strut, arm, bname)
        for fi, (fy, fz, flen) in enumerate(((1.08, 3.68, 1.04), (1.42, 3.92, 1.22), (1.74, 4.14, 1.12), (1.96, 4.30, 0.92))):
            sp = kit.add_spike_or_claw(
                f"MK_WingFeather{side}_{fi}", (-0.54 - fi * 0.06, fy * sgn, fz),
                (-0.22, 0.18 * sgn, -flen), 0.15, 5, mat=m_mag if fi == 2 else m_plate
            )
            kit.bind_to_bone(sp, arm, bname)

    # Towering Twin-Horned Sovereign Crown-Helm + Blazing Eyes
    helm = kit.add_beveled_armor_plate("MK_Helm", (0.20, 0.0, 3.92), (0.88, 0.88, 0.86), 0.08, taper_top_x=0.72, mat=m_steel)
    kit.bind_to_bone(helm, arm, "head")
    crown = kit.add_beveled_armor_plate("MK_SovereignCrest", (0.20, 0.0, 4.44), (0.64, 0.24, 0.56), 0.04, taper_top_x=0.35, mat=m_mag)
    kit.bind_to_bone(crown, arm, "head")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye = kit.add_dome_or_orb(f"MK_Eye{sname}", (0.62, 0.18 * sgn, 3.96), (0.10, 0.11, 0.08), 8, 6, mat=m_crim)
        kit.bind_to_bone(eye, arm, "head")
        horn = kit.add_spike_or_claw(f"MK_SovereignHorn{sname}", (0.12, 0.42 * sgn, 4.24), (-0.28, 0.36 * sgn, 0.72), 0.14, 6, mat=m_plate)
        kit.bind_to_bone(horn, arm, "head")

    # RIGHT ARM: Colossal Crimson-Crystal Abyssal Greatsword (solidly docked in gauntlet!)
    arm_r = kit.add_lofted_tube("MK_ArmR", [
        ((0.08, -1.24, 3.16), 0.30, 0.28),
        ((0.46, -1.36, 2.38), 0.26, 0.24),
        ((0.82, -1.38, 1.82), 0.28, 0.26),
    ], 8, mat=m_plate)
    kit.bind_to_bone(arm_r, arm, "arm_r")
    gaunt_r = kit.add_beveled_armor_plate("MK_GauntR", (0.84, -1.38, 1.82), (0.42, 0.40, 0.40), 0.05, mat=m_steel)
    kit.bind_to_bone(gaunt_r, arm, "arm_r")
    hilt = kit.add_beveled_armor_plate("MK_SwordGuard", (1.00, -1.38, 2.02), (0.34, 0.84, 0.20), 0.04, (0, 26, 0), mat=m_steel)
    kit.bind_to_bone(hilt, arm, "arm_r")
    blade = kit.add_beveled_armor_plate(
        "MK_AbyssBlade", (1.46, -1.38, 3.12), (0.44, 0.14, 2.45), 0.03, (0, 26, 0), taper_top_x=0.22, mat=m_blade
    )
    kit.bind_to_bone(blade, arm, "arm_r")
    blade_core = kit.add_beveled_armor_plate(
        "MK_BladeCore", (1.44, -1.38, 3.04), (0.16, 0.18, 1.92), 0.015, (0, 26, 0), taper_top_x=0.35, mat=m_crim
    )
    kit.bind_to_bone(blade_core, arm, "arm_r")

    # LEFT ARM: Faceted Crimson-Obsidian Sovereign Aegis Shield
    arm_l = kit.add_lofted_tube("MK_ArmL", [
        ((0.08, 1.24, 3.16), 0.30, 0.28),
        ((0.42, 1.36, 2.42), 0.26, 0.24),
        ((0.68, 1.38, 1.92), 0.28, 0.26),
    ], 8, mat=m_plate)
    kit.bind_to_bone(arm_l, arm, "arm_l")
    shield = kit.add_beveled_armor_plate("MK_AegisShield", (0.98, 1.40, 2.10), (0.32, 1.18, 1.72), 0.07, (0, 12, -24), taper_top_y=0.72, mat=m_blade)
    kit.bind_to_bone(shield, arm, "arm_l")
    shield_core = kit.add_beveled_armor_plate("MK_ShieldCore", (1.10, 1.44, 2.12), (0.14, 0.44, 0.92), 0.03, (0, 12, -24), mat=m_mag)
    kit.bind_to_bone(shield_core, arm, "arm_l")

    cleave_fx = kit.add_crescent_arc(
        "MK_SovereignArcFX", radius_outer=1.96, radius_inner=1.20, arc_deg_start=-48, arc_deg_end=76,
        thickness=0.12, center=(1.55, -0.24, 2.45), rot_deg=(12, 16, -6), mat=m_crim
    )
    kit.bind_to_bone(cleave_fx, arm, "root")
    corona_fx = kit.add_torus_ring("MK_AbyssRingFX", (1.58, -0.14, 2.68), 0.86, 0.12, (62, 16, -20), 20, 6, mat=m_mag)
    kit.bind_to_bone(corona_fx, arm, "root")

    poses = {}
    poses[1] = {"wing_r": {"rot": (12, 0, 0)}, "wing_l": {"rot": (-12, 0, 0)}}
    poses[2] = {"torso": {"loc": (0, 0, -0.08)}, "wing_r": {"rot": (22, 0, 0)}, "wing_l": {"rot": (-22, 0, 0)}, "arm_r": {"rot": (0, 6, 0)}}
    poses[3] = {"torso": {"loc": (0, 0, -0.14)}, "wing_r": {"rot": (6, 0, 0)}, "wing_l": {"rot": (-6, 0, 0)}, "arm_r": {"rot": (0, 10, 0)}}
    poses[4] = {"torso": {"loc": (0, 0, -0.04)}, "wing_r": {"rot": (16, 0, 0)}, "wing_l": {"rot": (-16, 0, 0)}}

    poses[5] = {"pelvis": {"loc": (0.12, 0, 0.08)}, "leg_r": {"rot": (0, -24, 0)}, "leg_l": {"rot": (0, 22, 0)}, "arm_r": {"rot": (0, 16, 0)}, "arm_l": {"rot": (0, -18, 0)}}
    poses[6] = {"pelvis": {"loc": (0.24, 0, -0.06)}, "torso": {"rot": (0, 8, 0)}}
    poses[7] = {"pelvis": {"loc": (0.14, 0, 0.08)}, "leg_r": {"rot": (0, 22, 0)}, "leg_l": {"rot": (0, -24, 0)}, "arm_r": {"rot": (0, -16, 0)}, "arm_l": {"rot": (0, 18, 0)}}
    poses[8] = {"pelvis": {"loc": (0.04, 0, -0.02)}}

    poses[9] = {"torso": {"rot": (0, -14, -10)}, "arm_r": {"rot": (0, -34, -16)}, "arm_l": {"rot": (0, -18, 10)}, "wing_r": {"rot": (-14, -12, 0)}, "wing_l": {"rot": (14, -12, 0)}}
    poses[10] = {"torso": {"rot": (0, -22, -16)}, "arm_r": {"rot": (0, -54, -22)}, "arm_l": {"rot": (0, -28, 16)}}
    poses[11] = {"torso": {"rot": (0, -26, -20)}, "arm_r": {"rot": (0, -68, -26)}, "arm_l": {"rot": (0, -34, 20)}}
    poses[12] = {"torso": {"rot": (0, -28, -22)}, "arm_r": {"rot": (0, -76, -28)}, "arm_l": {"rot": (0, -38, 22)}}

    poses[13] = {"torso": {"rot": (0, 14, 10)}, "arm_r": {"rot": (0, 32, 12)}}
    poses[14] = {"torso": {"loc": (0.26, 0, -0.10), "rot": (0, 26, 18)}, "arm_r": {"rot": (0, 62, 22)}, "arm_l": {"rot": (0, -16, -12)}}
    poses[15] = {"torso": {"loc": (0.20, 0, -0.06), "rot": (0, 20, 14)}, "arm_r": {"rot": (0, 48, 16)}}
    poses[16] = {"torso": {"loc": (0.08, 0, 0.0), "rot": (0, 8, 4)}, "arm_r": {"rot": (0, 16, 4)}}

    poses[17] = {"torso": {"rot": (0, -16, 0)}, "arm_r": {"rot": (-22, -44, 0)}, "arm_l": {"rot": (22, -44, 0)}}
    poses[18] = {"torso": {"loc": (0, 0, 0.14), "rot": (0, -24, 0)}, "arm_r": {"rot": (-32, -62, 0)}, "arm_l": {"rot": (32, -62, 0)}}
    poses[19] = {"torso": {"loc": (0.06, 0, 0.10), "rot": (0, -20, 0)}, "arm_r": {"rot": (-28, -54, 0)}, "arm_l": {"rot": (28, -54, 0)}}
    poses[20] = {"torso": {"loc": (0, 0, 0.04), "rot": (0, -8, 0)}}

    poses[21] = {"torso": {"loc": (-0.18, 0, 0.04), "rot": (0, -16, -10)}, "head": {"rot": (0, -18, 0)}}
    poses[22] = {"torso": {"loc": (-0.30, 0, -0.04), "rot": (0, -26, -16)}, "head": {"rot": (0, -28, 0)}, "arm_r": {"rot": (22, -26, 0)}, "arm_l": {"rot": (-22, -26, 0)}}
    poses[23] = {"torso": {"loc": (-0.16, 0, -0.02), "rot": (0, -14, -8)}}
    poses[24] = {"torso": {"loc": (-0.06, 0, 0.0), "rot": (0, -4, 0)}}

    poses[25] = {"pelvis": {"loc": (0, 0, -0.35)}, "torso": {"rot": (0, 26, 0)}, "wing_r": {"rot": (34, 0, 0)}, "wing_l": {"rot": (-34, 0, 0)}}
    poses[26] = {"pelvis": {"loc": (0, 0, -0.82)}, "torso": {"rot": (0, 48, 0)}, "wing_r": {"rot": (52, 0, 0)}, "wing_l": {"rot": (-52, 0, 0)}, "arm_r": {"rot": (0, -28, 0)}}
    poses[27] = {"pelvis": {"loc": (0, 0, -1.10)}, "torso": {"rot": (0, 62, 0)}, "root": {"scale": (1.03, 0.45, 1.03)}}
    poses[28] = {"root": {"scale": (1.05, 0.24, 1.05), "loc": (0, 0, 0.02)}, "pelvis": {"loc": (0, 0, -1.24)}, "torso": {"rot": (0, 72, 0)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={cleave_fx: [14, 15], corona_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r15")


# ============================================================================
# 3. COLOSSO DE BRONZE (terro_boss_torre_r01 — Living Bronze Bell Colossus)
# ============================================================================
def build_terro_boss_torre_r01() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.10, foot_margin_px=6.5)

    m_bronze = kit.make_toon_mat("CB_Bronze", "#331e0c", "#663d18", "#a66729", "#de9f52", "#ffe0a8", 0.30)
    m_silver = kit.make_toon_mat("CB_Silver", "#292d36", "#525a6b", "#8591a8", "#bcc7db", "#e6f2ff", 0.26)
    m_gold = kit.make_toon_mat("CB_Gold", "#4a2e0a", "#8f5c14", "#d99626", "#ffd466", "#fff0b3", 0.30)
    m_cyan = kit.make_toon_mat("CB_CelestCyan", "#0b5e73", "#1ab3d6", "#63f2ff", "#e3fdff", "#ffffff", 0.18, emissive_hex="#47ebff")

    arm = kit.create_armature("ColossoBronzeBoss", rot_z_deg=-52.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("pelvis", "root", (0, 0, 1.32), (0, 0, 1.72)),
        ("torso", "pelvis", (0, 0, 1.72), (0.06, 0, 3.55)),
        ("head", "torso", (0.10, 0, 3.55), (0.22, 0, 4.48)),
        ("arm_r", "torso", (0.06, -1.16, 3.12), (0.76, -1.32, 1.76)),
        ("arm_l", "torso", (0.06, 1.16, 3.12), (0.64, 1.34, 1.88)),
        ("leg_r", "pelvis", (-0.04, -0.68, 1.32), (0.0, -0.72, 0.06)),
        ("leg_l", "pelvis", (-0.04, 0.68, 1.32), (0.0, 0.72, 0.06)),
        ("chimes", "torso", (0, 0, 3.25), (0, 0, 4.15)),
    ])

    pelvis = kit.add_beveled_armor_plate("CB_Pelvis", (0.0, 0.0, 1.50), (1.12, 1.50, 0.56), 0.07, mat=m_silver)
    kit.bind_to_bone(pelvis, arm, "pelvis")

    for sgn, bname, side in ((-1.0, "leg_r", "R"), (1.0, "leg_l", "L")):
        y = 0.68 * sgn
        pillar = kit.add_lofted_tube(f"CB_Leg{side}", [
            ((-0.04, y, 1.44), 0.34, 0.32),
            ((0.02, y, 0.80), 0.36, 0.34),
            ((0.04, y, 0.26), 0.36, 0.34),
        ], 10, mat=m_bronze)
        kit.bind_to_bone(pillar, arm, bname)
        cuff = kit.add_beveled_armor_plate(f"CB_Boot{side}", (0.12, y, 0.22), (0.94, 0.58, 0.42), 0.06, mat=m_silver)
        kit.bind_to_bone(cuff, arm, bname)

    # Silver-Banded Bronze Bell Cuirass + Glowing Resonance Core
    cuirass = kit.add_beveled_armor_plate("CB_Cuirass", (0.0, 0.0, 2.68), (1.26, 1.78, 1.72), 0.14, (0, 4, 0), taper_top_x=0.88, mat=m_bronze)
    kit.bind_to_bone(cuirass, arm, "torso")
    ribs = kit.add_beveled_armor_plate("CB_SilverBelt", (0.04, 0.0, 2.28), (1.32, 1.84, 0.48), 0.05, mat=m_silver)
    kit.bind_to_bone(ribs, arm, "torso")
    bell_core = kit.add_dome_or_orb("CB_BellCore", (0.64, 0.0, 2.68), (0.28, 0.36, 0.36), 10, 8, mat=m_cyan)
    kit.bind_to_bone(bell_core, arm, "torso")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        pauldron = kit.add_dome_or_orb(f"CB_BellShoulder{sname}", (0.04, 1.12 * sgn, 3.22), (0.58, 0.48, 0.56), 10, 8, mat=m_gold)
        kit.bind_to_bone(pauldron, arm, "torso")

    # Domed Bronze Temple-Bell Head + Celestial Cyan Visor + Bell Loop Crown
    helm = kit.add_dome_or_orb("CB_BellHelm", (0.16, 0.0, 3.74), (0.54, 0.54, 0.68), 12, 8, hemi_z_cut=-0.05, mat=m_bronze)
    kit.bind_to_bone(helm, arm, "head")
    visor = kit.add_beveled_armor_plate("CB_Visor", (0.62, 0.0, 3.92), (0.16, 0.56, 0.22), 0.03, mat=m_cyan)
    kit.bind_to_bone(visor, arm, "head")
    top_loop = kit.add_torus_ring("CB_BellLoop", (0.16, 0.0, 4.50), 0.22, 0.07, (0, 90, 0), 14, 5, mat=m_gold)
    kit.bind_to_bone(top_loop, arm, "head")

    for ci, (cx, cy, cz) in enumerate(((0.95, -0.95, 3.65), (-0.95, -0.88, 3.85), (-0.88, 0.95, 3.75), (0.92, 0.92, 3.55))):
        ch = kit.add_dome_or_orb(f"CB_ChimeOrb{ci}", (cx, cy, cz), (0.18, 0.18, 0.18), 8, 6, mat=m_gold if ci % 2 == 0 else m_cyan)
        kit.bind_to_bone(ch, arm, "chimes")

    # RIGHT ARM: Colossal Golden Temple Pole-Axe / Halberd anchored solidly in wrist
    arm_r = kit.add_lofted_tube("CB_ArmR", [
        ((0.06, -1.16, 3.08), 0.30, 0.28),
        ((0.44, -1.30, 2.38), 0.28, 0.26),
        ((0.76, -1.32, 1.78), 0.30, 0.28),
    ], 10, mat=m_bronze)
    kit.bind_to_bone(arm_r, arm, "arm_r")
    shaft = kit.add_lofted_tube("CB_PoleShaft", [
        ((0.46, -1.32, 0.72), 0.10, 0.10),
        ((0.92, -1.32, 2.15), 0.10, 0.10),
        ((1.38, -1.32, 3.65), 0.10, 0.10),
    ], 8, mat=m_bronze)
    kit.bind_to_bone(shaft, arm, "arm_r")
    axe_head = kit.add_beveled_armor_plate("CB_AxeBlade", (1.62, -1.32, 3.45), (0.76, 0.16, 1.12), 0.05, (0, 20, 0), taper_top_x=0.85, mat=m_gold)
    kit.bind_to_bone(axe_head, arm, "arm_r")
    axe_edge = kit.add_beveled_armor_plate("CB_AxeGlow", (1.92, -1.32, 3.40), (0.14, 0.18, 0.96), 0.02, (0, 20, 0), mat=m_cyan)
    kit.bind_to_bone(axe_edge, arm, "arm_r")

    # LEFT ARM: Heavy Silver Buckler-Gauntlet
    arm_l = kit.add_lofted_tube("CB_ArmL", [
        ((0.06, 1.16, 3.08), 0.30, 0.28),
        ((0.40, 1.32, 2.40), 0.28, 0.26),
        ((0.66, 1.34, 1.88), 0.30, 0.28),
    ], 10, mat=m_bronze)
    kit.bind_to_bone(arm_l, arm, "arm_l")
    buckler = kit.add_beveled_armor_plate("CB_BucklerL", (0.86, 1.38, 1.86), (0.48, 0.64, 0.92), 0.06, (0, 10, -18), mat=m_silver)
    kit.bind_to_bone(buckler, arm, "arm_l")

    bell_fx = kit.add_crescent_arc(
        "CB_BellArcFX", radius_outer=1.96, radius_inner=1.20, arc_deg_start=-48, arc_deg_end=76,
        thickness=0.12, center=(1.52, -0.22, 2.48), rot_deg=(12, 16, -6), mat=m_cyan
    )
    kit.bind_to_bone(bell_fx, arm, "root")
    chime_fx = kit.add_torus_ring("CB_ChimeRingFX", (1.56, -0.12, 2.68), 0.84, 0.12, (62, 16, -20), 20, 6, mat=m_cyan)
    kit.bind_to_bone(chime_fx, arm, "root")

    poses = {}
    poses[1] = {"chimes": {"rot": (0, 0, 0)}}
    poses[2] = {"torso": {"loc": (0, 0, -0.08)}, "chimes": {"rot": (0, 45, 0)}}
    poses[3] = {"torso": {"loc": (0, 0, -0.14)}, "chimes": {"rot": (0, 90, 0)}}
    poses[4] = {"torso": {"loc": (0, 0, -0.04)}, "chimes": {"rot": (0, 135, 0)}}

    poses[5] = {"pelvis": {"loc": (0.12, 0, 0.08)}, "leg_r": {"rot": (0, -24, 0)}, "leg_l": {"rot": (0, 22, 0)}, "arm_r": {"rot": (0, 16, 0)}, "arm_l": {"rot": (0, -18, 0)}, "chimes": {"rot": (0, 60, 0)}}
    poses[6] = {"pelvis": {"loc": (0.24, 0, -0.06)}, "torso": {"rot": (0, 8, 0)}, "chimes": {"rot": (0, 120, 0)}}
    poses[7] = {"pelvis": {"loc": (0.14, 0, 0.08)}, "leg_r": {"rot": (0, 22, 0)}, "leg_l": {"rot": (0, -24, 0)}, "arm_r": {"rot": (0, -16, 0)}, "arm_l": {"rot": (0, 18, 0)}, "chimes": {"rot": (0, 180, 0)}}
    poses[8] = {"pelvis": {"loc": (0.04, 0, -0.02)}, "chimes": {"rot": (0, 240, 0)}}

    poses[9] = {"torso": {"rot": (0, -14, -10)}, "arm_r": {"rot": (0, -34, -16)}, "arm_l": {"rot": (0, -18, 10)}, "chimes": {"rot": (0, 75, 0), "scale": (1.16, 1.16, 1.16)}}
    poses[10] = {"torso": {"rot": (0, -22, -16)}, "arm_r": {"rot": (0, -54, -22)}, "arm_l": {"rot": (0, -28, 16)}, "chimes": {"rot": (0, 150, 0), "scale": (1.26, 1.26, 1.26)}}
    poses[11] = {"torso": {"rot": (0, -26, -20)}, "arm_r": {"rot": (0, -68, -26)}, "arm_l": {"rot": (0, -34, 20)}, "chimes": {"rot": (0, 225, 0), "scale": (1.32, 1.32, 1.32)}}
    poses[12] = {"torso": {"rot": (0, -28, -22)}, "arm_r": {"rot": (0, -76, -28)}, "arm_l": {"rot": (0, -38, 22)}, "chimes": {"rot": (0, 300, 0), "scale": (1.36, 1.36, 1.36)}}

    poses[13] = {"torso": {"rot": (0, 14, 10)}, "arm_r": {"rot": (0, 32, 12)}}
    poses[14] = {"torso": {"loc": (0.26, 0, -0.10), "rot": (0, 26, 18)}, "arm_r": {"rot": (0, 62, 22)}, "arm_l": {"rot": (0, -16, -12)}}
    poses[15] = {"torso": {"loc": (0.20, 0, -0.06), "rot": (0, 20, 14)}, "arm_r": {"rot": (0, 48, 16)}}
    poses[16] = {"torso": {"loc": (0.08, 0, 0.0), "rot": (0, 8, 4)}, "arm_r": {"rot": (0, 16, 4)}}

    poses[17] = {"torso": {"rot": (0, -16, 0)}, "arm_r": {"rot": (-22, -44, 0)}, "arm_l": {"rot": (22, -44, 0)}, "chimes": {"rot": (0, 80, 0)}}
    poses[18] = {"torso": {"loc": (0, 0, 0.14), "rot": (0, -24, 0)}, "arm_r": {"rot": (-32, -62, 0)}, "arm_l": {"rot": (32, -62, 0)}, "chimes": {"rot": (0, 175, 0), "scale": (1.30, 1.30, 1.30)}}
    poses[19] = {"torso": {"loc": (0.06, 0, 0.10), "rot": (0, -20, 0)}, "arm_r": {"rot": (-28, -54, 0)}, "arm_l": {"rot": (28, -54, 0)}, "chimes": {"rot": (0, 270, 0), "scale": (1.34, 1.34, 1.34)}}
    poses[20] = {"torso": {"loc": (0, 0, 0.04), "rot": (0, -8, 0)}, "chimes": {"rot": (0, 330, 0)}}

    poses[21] = {"torso": {"loc": (-0.18, 0, 0.04), "rot": (0, -16, -10)}, "head": {"rot": (0, -18, 0)}}
    poses[22] = {"torso": {"loc": (-0.30, 0, -0.04), "rot": (0, -26, -16)}, "head": {"rot": (0, -28, 0)}, "arm_r": {"rot": (22, -26, 0)}, "arm_l": {"rot": (-22, -26, 0)}}
    poses[23] = {"torso": {"loc": (-0.16, 0, -0.02), "rot": (0, -14, -8)}}
    poses[24] = {"torso": {"loc": (-0.06, 0, 0.0), "rot": (0, -4, 0)}}

    poses[25] = {"pelvis": {"loc": (0, 0, -0.35)}, "torso": {"rot": (0, 26, 0)}, "leg_r": {"rot": (0, 28, 0)}, "leg_l": {"rot": (0, 28, 0)}}
    poses[26] = {"pelvis": {"loc": (0, 0, -0.82)}, "torso": {"rot": (0, 48, 0)}, "leg_r": {"rot": (0, 56, 0)}, "leg_l": {"rot": (0, 56, 0)}, "chimes": {"scale": (0.5, 0.5, 0.5)}}
    poses[27] = {"pelvis": {"loc": (0, 0, -1.10)}, "torso": {"rot": (0, 62, 0)}, "root": {"scale": (1.03, 0.45, 1.03)}, "chimes": {"scale": (0.15, 0.15, 0.15)}}
    poses[28] = {"root": {"scale": (1.05, 0.25, 1.05), "loc": (0, 0, 0.02)}, "pelvis": {"loc": (0, 0, -1.24)}, "torso": {"rot": (0, 72, 0)}, "chimes": {"scale": (0.02, 0.02, 0.02)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={bell_fx: [14, 15], chime_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_torre_r01")


# ============================================================================
# 4. ARCONTE DE ALABASTRO (terro_boss_torre_r02 — Celestial Marble Archon)
# ============================================================================
def build_terro_boss_torre_r02() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.06, foot_margin_px=6.5)

    m_marble = kit.make_toon_mat("AA_Alabaster", "#3d3a45", "#6e6a7a", "#a6a1b5", "#d6d2e3", "#fff0c4", 0.20)
    m_gold = kit.make_toon_mat("AA_Gold", "#472c0a", "#8a5814", "#cf8e24", "#fad061", "#ffedb3", 0.28)
    m_dark = kit.make_toon_mat("AA_MarbleDark", "#1e1e2b", "#3a3a52", "#616182", "#9292b8", "#c7d9ff", 0.24)
    m_celest = kit.make_toon_mat("AA_CelestGold", "#8c4c08", "#e09216", "#ffd447", "#fff9cc", "#ffffff", 0.18, emissive_hex="#ffca38")

    arm = kit.create_armature("ArconteAlabastroBoss", rot_z_deg=-38.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("torso", "root", (0, 0, 1.35), (0.04, 0, 3.45)),
        ("head", "torso", (0.08, 0, 3.45), (0.20, 0, 4.35)),
        ("wing_r", "torso", (-0.16, -0.46, 3.05), (-0.42, -1.92, 4.28)),
        ("wing_l", "torso", (-0.16, 0.46, 3.05), (-0.42, 1.92, 4.28)),
        ("arm_r", "torso", (0.06, -0.92, 3.05), (0.76, -1.18, 1.88)),
        ("arm_l", "torso", (0.06, 0.92, 3.05), (0.68, 1.18, 2.02)),
        ("halo", "head", (0.0, 0, 4.05), (0.0, 0, 4.65)),
    ])

    # Fluted Marble Archon Robes + Cathedral Cuirass (hovering Z >= 0.55)
    skirt = kit.add_lofted_tube("AA_MarbleRobe", [
        ((0.0, 0.0, 0.58), 0.16, 0.14),
        ((0.0, 0.0, 1.32), 0.62, 0.68),
        ((0.02, 0.0, 2.15), 0.56, 0.62),
    ], 10, mat=m_marble)
    kit.bind_to_bone(skirt, arm, "torso")
    trim_belt = kit.add_torus_ring("AA_GoldBelt", (0.02, 0.0, 2.05), 0.58, 0.08, (0, 0, 0), 16, 5, mat=m_gold)
    kit.bind_to_bone(trim_belt, arm, "torso")

    cuirass = kit.add_beveled_armor_plate("AA_Cuirass", (0.04, 0.0, 2.82), (0.86, 1.24, 1.24), 0.09, taper_top_x=0.88, mat=m_marble)
    kit.bind_to_bone(cuirass, arm, "torso")
    stole = kit.add_beveled_armor_plate("AA_DarkStole", (0.38, 0.0, 2.02), (0.28, 0.54, 1.65), 0.03, mat=m_dark)
    kit.bind_to_bone(stole, arm, "torso")
    chest_seal = kit.add_dome_or_orb("AA_ChestSeal", (0.48, 0.0, 2.86), (0.20, 0.24, 0.26), 10, 8, mat=m_celest)
    kit.bind_to_bone(chest_seal, arm, "torso")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        pauldron = kit.add_beveled_armor_plate(
            f"AA_Pauldron{sname}", (0.04, 0.84 * sgn, 3.24), (0.78, 0.64, 0.56), 0.06,
            rot_deg=(16 * sgn, 0, 0), mat=m_gold
        )
        kit.bind_to_bone(pauldron, arm, "torso")

    # Blindfolded Alabaster Seraph Mask + Glowing Golden Judgment Halo
    helm = kit.add_dome_or_orb("AA_SeraphHead", (0.14, 0.0, 3.78), (0.38, 0.36, 0.48), 10, 8, mat=m_marble)
    kit.bind_to_bone(helm, arm, "head")
    blindfold = kit.add_beveled_armor_plate("AA_Blindfold", (0.42, 0.0, 3.84), (0.20, 0.58, 0.16), 0.02, mat=m_gold)
    kit.bind_to_bone(blindfold, arm, "head")
    crown_tip = kit.add_spike_or_claw("AA_MitreCrest", (0.12, 0.0, 4.18), (0.0, 0.0, 0.52), 0.14, 6, mat=m_gold)
    kit.bind_to_bone(crown_tip, arm, "head")
    halo_ring = kit.add_torus_ring("AA_JudgmentHalo", (-0.16, 0.0, 4.02), 0.84, 0.08, (0, 90, 0), 20, 6, mat=m_celest)
    kit.bind_to_bone(halo_ring, arm, "halo")

    # Wide Sculpted Alabaster & Gold Feathered Angelic Wings (inside +-2.08m!)
    for sgn, bname, side in ((-1.0, "wing_r", "R"), (1.0, "wing_l", "L")):
        strut = kit.add_lofted_tube(f"AA_WingArm{side}", [
            ((-0.14, 0.44 * sgn, 3.05), 0.16, 0.14),
            ((-0.30, 1.16 * sgn, 3.74), 0.13, 0.11),
            ((-0.44, 1.88 * sgn, 4.28), 0.08, 0.07),
        ], 8, mat=m_gold)
        kit.bind_to_bone(strut, arm, bname)
        for fi, (fy, fz, flen) in enumerate(((0.88, 3.44, 0.94), (1.20, 3.68, 1.18), (1.52, 3.92, 1.28), (1.80, 4.14, 1.14), (1.98, 4.28, 0.92))):
            pin = kit.add_spike_or_claw(
                f"AA_AngelPinion{side}_{fi}", (-0.34 - fi * 0.03, fy * sgn, fz),
                (-0.18, 0.18 * sgn, -flen), 0.15, 5, mat=m_gold if fi == 3 else m_marble
            )
            kit.bind_to_bone(pin, arm, bname)

    # RIGHT ARM: Tall Golden Judgment Halberd/Spear anchored solidly in wrist
    arm_r = kit.add_lofted_tube("AA_ArmR", [
        ((0.06, -0.92, 3.04), 0.22, 0.20),
        ((0.42, -1.12, 2.38), 0.18, 0.16),
        ((0.76, -1.18, 1.88), 0.20, 0.18),
    ], 8, mat=m_marble)
    kit.bind_to_bone(arm_r, arm, "arm_r")
    spear_shaft = kit.add_lofted_tube("AA_SpearShaft", [
        ((0.42, -1.18, 0.78), 0.08, 0.08),
        ((0.88, -1.18, 2.22), 0.08, 0.08),
        ((1.34, -1.18, 3.68), 0.08, 0.08),
    ], 8, mat=m_gold)
    kit.bind_to_bone(spear_shaft, arm, "arm_r")
    spear_tip = kit.add_spike_or_claw("AA_SpearTip", (1.34, -1.18, 3.68), (0.34, 0.0, 0.98), 0.16, 5, mat=m_celest)
    kit.bind_to_bone(spear_tip, arm, "arm_r")

    # LEFT ARM: Golden Scales of Judgment
    arm_l = kit.add_lofted_tube("AA_ArmL", [
        ((0.06, 0.92, 3.04), 0.22, 0.20),
        ((0.40, 1.12, 2.42), 0.18, 0.16),
        ((0.68, 1.18, 2.02), 0.20, 0.18),
    ], 8, mat=m_marble)
    kit.bind_to_bone(arm_l, arm, "arm_l")
    crossbar = kit.add_beveled_armor_plate("AA_ScaleBar", (0.86, 1.18, 2.18), (0.72, 0.14, 0.12), 0.02, mat=m_gold)
    kit.bind_to_bone(crossbar, arm, "arm_l")
    pan_a = kit.add_dome_or_orb("AA_ScalePanA", (1.16, 1.18, 1.90), (0.18, 0.18, 0.14), 8, 6, mat=m_celest)
    kit.bind_to_bone(pan_a, arm, "arm_l")
    pan_b = kit.add_dome_or_orb("AA_ScalePanB", (0.56, 1.18, 1.90), (0.18, 0.18, 0.14), 8, 6, mat=m_celest)
    kit.bind_to_bone(pan_b, arm, "arm_l")

    spear_fx = kit.add_crescent_arc(
        "AA_SpearArcFX", radius_outer=1.92, radius_inner=1.18, arc_deg_start=-48, arc_deg_end=76,
        thickness=0.11, center=(1.42, -0.18, 2.45), rot_deg=(12, 16, -6), mat=m_celest
    )
    kit.bind_to_bone(spear_fx, arm, "root")
    judge_fx = kit.add_torus_ring("AA_JudgeRingFX", (1.42, -0.06, 2.75), 0.84, 0.11, (62, 18, -22), 20, 6, mat=m_celest)
    kit.bind_to_bone(judge_fx, arm, "root")

    poses = {}
    poses[1] = {"wing_r": {"rot": (16, 0, 0)}, "wing_l": {"rot": (-16, 0, 0)}}
    poses[2] = {"torso": {"loc": (0, 0, 0.16)}, "wing_r": {"rot": (28, 6, 0)}, "wing_l": {"rot": (-28, 6, 0)}, "halo": {"rot": (0, 30, 0)}}
    poses[3] = {"torso": {"loc": (0, 0, 0.28)}, "wing_r": {"rot": (4, -6, 0)}, "wing_l": {"rot": (-4, -6, 0)}, "halo": {"rot": (0, 60, 0)}}
    poses[4] = {"torso": {"loc": (0, 0, 0.12)}, "wing_r": {"rot": (20, 4, 0)}, "wing_l": {"rot": (-20, 4, 0)}, "halo": {"rot": (0, 90, 0)}}

    poses[5] = {"torso": {"loc": (0.14, 0, 0.20), "rot": (0, 14, 0)}, "wing_r": {"rot": (26, -8, 0)}, "wing_l": {"rot": (-26, -8, 0)}}
    poses[6] = {"torso": {"loc": (0.24, 0, 0.30), "rot": (0, 18, 0)}, "wing_r": {"rot": (-8, 8, 0)}, "wing_l": {"rot": (8, 8, 0)}}
    poses[7] = {"torso": {"loc": (0.16, 0, 0.16), "rot": (0, 10, 0)}}
    poses[8] = {"torso": {"loc": (0.04, 0, 0.04)}}

    poses[9] = {"torso": {"loc": (-0.14, 0, 0.16), "rot": (0, -14, 0)}, "arm_r": {"rot": (0, -34, -14)}, "arm_l": {"rot": (0, -24, 12)}, "wing_r": {"rot": (-12, -14, 0)}, "wing_l": {"rot": (12, -14, 0)}}
    poses[10] = {"torso": {"loc": (-0.22, 0, 0.24), "rot": (0, -22, 0)}, "arm_r": {"rot": (0, -54, -20)}, "arm_l": {"rot": (0, -34, 18)}}
    poses[11] = {"torso": {"loc": (-0.26, 0, 0.30), "rot": (0, -26, 0)}, "arm_r": {"rot": (0, -68, -24)}, "arm_l": {"rot": (0, -40, 22)}}
    poses[12] = {"torso": {"loc": (-0.28, 0, 0.32), "rot": (0, -28, 0)}, "arm_r": {"rot": (0, -76, -26)}, "arm_l": {"rot": (0, -44, 24)}}

    poses[13] = {"torso": {"loc": (0.18, 0, 0.14), "rot": (0, 14, 0)}, "arm_r": {"rot": (0, 28, 12)}}
    poses[14] = {"torso": {"loc": (0.36, 0, -0.06), "rot": (0, 26, 0)}, "arm_r": {"rot": (0, 62, 20)}}
    poses[15] = {"torso": {"loc": (0.28, 0, -0.02), "rot": (0, 20, 0)}, "arm_r": {"rot": (0, 48, 14)}}
    poses[16] = {"torso": {"loc": (0.10, 0, 0.04)}, "arm_r": {"rot": (0, 16, 4)}}

    poses[17] = {"torso": {"loc": (0, 0, 0.22), "rot": (0, -14, 0)}, "arm_l": {"rot": (0, -46, 0)}, "halo": {"rot": (0, 80, 0)}}
    poses[18] = {"torso": {"loc": (0.06, 0, 0.34), "rot": (0, -20, 0)}, "arm_l": {"rot": (0, -64, 0)}, "halo": {"rot": (0, 175, 0)}}
    poses[19] = {"torso": {"loc": (0.10, 0, 0.30), "rot": (0, -16, 0)}, "arm_l": {"rot": (0, -58, 0)}, "halo": {"rot": (0, 270, 0)}}
    poses[20] = {"torso": {"loc": (0.04, 0, 0.12)}, "halo": {"rot": (0, 330, 0)}}

    poses[21] = {"torso": {"loc": (-0.20, 0, 0.06), "rot": (0, -16, -10)}, "head": {"rot": (0, -20, 0)}}
    poses[22] = {"torso": {"loc": (-0.34, 0, -0.04), "rot": (0, -26, -16)}, "head": {"rot": (0, -28, 0)}, "arm_r": {"rot": (20, -24, 0)}}
    poses[23] = {"torso": {"loc": (-0.18, 0, 0.0), "rot": (0, -14, -8)}}
    poses[24] = {"torso": {"loc": (-0.06, 0, 0.02), "rot": (0, -4, 0)}}

    poses[25] = {"torso": {"loc": (0, 0, -0.45), "rot": (0, 26, 0)}, "wing_r": {"rot": (34, 0, 0)}, "wing_l": {"rot": (-34, 0, 0)}}
    poses[26] = {"torso": {"loc": (0, 0, -0.98), "rot": (0, 50, 0)}, "wing_r": {"rot": (52, 0, 0)}, "wing_l": {"rot": (-52, 0, 0)}}
    poses[27] = {"torso": {"loc": (0, 0, -1.32), "rot": (0, 68, 0)}, "root": {"scale": (1.03, 0.42, 1.03)}}
    poses[28] = {"root": {"scale": (1.04, 0.24, 1.04), "loc": (0, 0, 0.02)}, "torso": {"loc": (0, 0, -1.45), "rot": (0, 76, 0)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={spear_fx: [14, 15], judge_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_torre_r02")


# ============================================================================
# 5. BIBLIOTECÁRIO ETERNO (terro_boss_torre_r03 — Arcane Eternal Librarian)
# ============================================================================
def build_terro_boss_torre_r03() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.08, foot_margin_px=6.5)

    m_robe = kit.make_toon_mat("BE_Robe", "#101630", "#202c5e", "#384e9c", "#6480d4", "#ffe099", 0.30)
    m_gold = kit.make_toon_mat("BE_Gold", "#472c0a", "#8a5814", "#cf8e24", "#fad061", "#ffedb3", 0.30)
    m_parch = kit.make_toon_mat("BE_Parchment", "#453a2a", "#806d4f", "#bfaa80", "#eddcb4", "#fff5d6", 0.22)
    m_cyan = kit.make_toon_mat("BE_ArcaneCyan", "#0b5e73", "#1ab3d6", "#63f2ff", "#e3fdff", "#ffffff", 0.18, emissive_hex="#47ebff")
    m_agold = kit.make_toon_mat("BE_ArcaneGold", "#8c4c08", "#e09216", "#ffd447", "#fff9cc", "#ffffff", 0.18, emissive_hex="#ffca38")

    arm = kit.create_armature("BibliotecarioBoss", rot_z_deg=-50.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("sigil", "root", (0, 0, 0.14), (0, 0, 0.45)),
        ("torso", "root", (0, 0, 1.32), (0.04, 0, 3.45)),
        ("head", "torso", (0.06, 0, 3.45), (0.18, 0, 4.42)),
        ("arm_r", "torso", (0.06, -0.94, 3.02), (0.76, -1.16, 1.88)),
        ("arm_l", "torso", (0.06, 0.94, 3.02), (0.68, 1.16, 2.08)),
        ("tomes", "torso", (0, 0, 2.65), (0, 0, 3.65)),
    ])

    # Flat Glowing Arcane Floor Sigil Ring (spins horizontally with rot=(0, angle, 0)!)
    sigil_ring = kit.add_torus_ring("BE_FloorSigil", (0.0, 0.0, 0.18), 1.32, 0.09, (0, 0, 0), 22, 6, mat=m_cyan)
    kit.bind_to_bone(sigil_ring, arm, "sigil")
    sigil_in = kit.add_torus_ring("BE_FloorSigilIn", (0.0, 0.0, 0.20), 0.88, 0.06, (0, 0, 0), 18, 5, mat=m_agold)
    kit.bind_to_bone(sigil_in, arm, "sigil")

    # Tall Flowing Royal-Indigo & Gold-Brocade Archmage Robes (hovering Z >= 0.48)
    robe_skirt = kit.add_lofted_tube("BE_RobeLower", [
        ((0.0, 0.0, 0.52), 0.92, 0.96),
        ((0.0, 0.0, 1.38), 0.74, 0.78),
        ((0.02, 0.0, 2.38), 0.64, 0.72),
        ((0.04, 0.0, 3.28), 0.72, 0.82),
    ], 12, mat=m_robe)
    kit.bind_to_bone(robe_skirt, arm, "torso")
    stole = kit.add_beveled_armor_plate("BE_GoldStole", (0.54, 0.0, 2.02), (0.28, 0.56, 2.15), 0.03, mat=m_gold)
    kit.bind_to_bone(stole, arm, "torso")
    brooch = kit.add_dome_or_orb("BE_Brooch", (0.68, 0.0, 2.98), (0.18, 0.22, 0.22), 8, 6, mat=m_cyan)
    kit.bind_to_bone(brooch, arm, "torso")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        mantle = kit.add_beveled_armor_plate(
            f"BE_Mantle{sname}", (0.0, 0.86 * sgn, 3.18), (0.88, 0.68, 0.56), 0.06,
            rot_deg=(16 * sgn, 0, 0), mat=m_gold
        )
        kit.bind_to_bone(mantle, arm, "torso")

    # Tall Archmage Hood + Ornate Golden Owl-Scholar Mask + Cyan Eyes
    hood = kit.add_lofted_tube("BE_Hood", [
        ((0.02, 0.0, 3.45), 0.62, 0.58),
        ((-0.02, 0.0, 3.96), 0.54, 0.50),
        ((-0.24, 0.0, 4.48), 0.14, 0.14),
    ], 10, mat=m_robe)
    kit.bind_to_bone(hood, arm, "head")
    owl_mask = kit.add_beveled_armor_plate("BE_OwlMask", (0.44, 0.0, 3.84), (0.34, 0.62, 0.58), 0.05, taper_top_x=0.72, mat=m_gold)
    kit.bind_to_bone(owl_mask, arm, "head")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye = kit.add_dome_or_orb(f"BE_Eye{sname}", (0.58, 0.16 * sgn, 3.88), (0.10, 0.09, 0.08), 8, 6, mat=m_cyan)
        kit.bind_to_bone(eye, arm, "head")
        brow = kit.add_spike_or_claw(f"BE_OwlFeather{sname}", (0.38, 0.22 * sgn, 4.08), (-0.18, 0.24 * sgn, 0.36), 0.09, 5, mat=m_gold)
        kit.bind_to_bone(brow, arm, "head")

    # RIGHT ARM: Tall Golden Astrolabe-Key Staff anchored in gauntlet
    arm_r = kit.add_lofted_tube("BE_ArmR", [
        ((0.06, -0.94, 3.02), 0.22, 0.20),
        ((0.42, -1.12, 2.38), 0.18, 0.16),
        ((0.76, -1.16, 1.88), 0.20, 0.18),
    ], 8, mat=m_robe)
    kit.bind_to_bone(arm_r, arm, "arm_r")
    staff = kit.add_lofted_tube("BE_Staff", [
        ((0.52, -1.16, 0.74), 0.08, 0.08),
        ((0.92, -1.16, 2.22), 0.08, 0.08),
        ((1.32, -1.16, 3.72), 0.09, 0.09),
    ], 8, mat=m_gold)
    kit.bind_to_bone(staff, arm, "arm_r")
    astro_ring = kit.add_torus_ring("BE_AstrolabeRing", (1.36, -1.16, 4.02), 0.36, 0.07, (0, 75, 0), 16, 5, mat=m_gold)
    kit.bind_to_bone(astro_ring, arm, "arm_r")
    astro_orb = kit.add_dome_or_orb("BE_AstrolabeOrb", (1.36, -1.16, 4.02), (0.20, 0.20, 0.20), 8, 6, mat=m_cyan)
    kit.bind_to_bone(astro_orb, arm, "arm_r")

    # LEFT ARM: Open Glowing Forbidden Grimoire
    arm_l = kit.add_lofted_tube("BE_ArmL", [
        ((0.06, 0.94, 3.02), 0.22, 0.20),
        ((0.40, 1.10, 2.42), 0.18, 0.16),
        ((0.68, 1.16, 2.08), 0.20, 0.18),
    ], 8, mat=m_robe)
    kit.bind_to_bone(arm_l, arm, "arm_l")
    grim_cover = kit.add_beveled_armor_plate("BE_HandGrimCover", (0.86, 1.16, 2.16), (0.58, 0.68, 0.14), 0.03, (0, -28, 0), mat=m_gold)
    kit.bind_to_bone(grim_cover, arm, "arm_l")
    grim_pages = kit.add_beveled_armor_plate("BE_HandGrimPages", (0.88, 1.16, 2.22), (0.48, 0.56, 0.12), 0.02, (0, -28, 0), mat=m_cyan)
    kit.bind_to_bone(grim_pages, arm, "arm_l")

    # 4 Orbiting Open Hardcover Forbidden Tomes!
    for ti, (tx, ty, tz, yaw) in enumerate((
        (1.32, -0.96, 3.25, -24),
        (-1.24, -0.88, 2.95, 32),
        (-1.05, 1.18, 3.45, 18),
        (1.12, 1.14, 2.85, -18),
    )):
        cover = kit.add_beveled_armor_plate(f"BE_OrbitBook{ti}", (tx, ty, tz), (0.48, 0.58, 0.14), 0.03, (28, -22, yaw), mat=m_gold if ti % 2 == 0 else m_robe)
        kit.bind_to_bone(cover, arm, "tomes")
        pages = kit.add_beveled_armor_plate(f"BE_OrbitPages{ti}", (tx, ty, tz + 0.05), (0.38, 0.48, 0.10), 0.02, (28, -22, yaw), mat=m_parch if ti % 2 else m_agold)
        kit.bind_to_bone(pages, arm, "tomes")

    page_fx = kit.add_crescent_arc(
        "BE_PageArcFX", radius_outer=1.94, radius_inner=1.20, arc_deg_start=-48, arc_deg_end=76,
        thickness=0.11, center=(1.42, -0.18, 2.48), rot_deg=(12, 16, -6), mat=m_cyan
    )
    kit.bind_to_bone(page_fx, arm, "root")
    seal_fx = kit.add_torus_ring("BE_SigilRingFX", (1.44, -0.06, 2.72), 0.84, 0.11, (62, 18, -22), 20, 6, mat=m_agold)
    kit.bind_to_bone(seal_fx, arm, "root")

    poses = {}
    poses[1] = {"tomes": {"rot": (0, 0, 0)}, "sigil": {"rot": (0, 0, 0)}}
    poses[2] = {"torso": {"loc": (0, 0, 0.16)}, "tomes": {"rot": (0, 45, 0)}, "sigil": {"rot": (0, -30, 0)}}
    poses[3] = {"torso": {"loc": (0, 0, 0.28)}, "tomes": {"rot": (0, 90, 0)}, "sigil": {"rot": (0, -60, 0)}}
    poses[4] = {"torso": {"loc": (0, 0, 0.12)}, "tomes": {"rot": (0, 135, 0)}, "sigil": {"rot": (0, -90, 0)}}

    poses[5] = {"torso": {"loc": (0.14, 0, 0.20), "rot": (0, 12, 0)}, "tomes": {"rot": (0, 60, 0)}, "sigil": {"rot": (0, -45, 0)}}
    poses[6] = {"torso": {"loc": (0.24, 0, 0.28), "rot": (0, 16, 0)}, "tomes": {"rot": (0, 120, 0)}, "sigil": {"rot": (0, -90, 0)}}
    poses[7] = {"torso": {"loc": (0.16, 0, 0.16), "rot": (0, 10, 0)}, "tomes": {"rot": (0, 180, 0)}, "sigil": {"rot": (0, -135, 0)}}
    poses[8] = {"torso": {"loc": (0.04, 0, 0.04)}, "tomes": {"rot": (0, 240, 0)}, "sigil": {"rot": (0, -180, 0)}}

    poses[9] = {"torso": {"loc": (-0.12, 0, 0.16), "rot": (0, -12, 0)}, "arm_r": {"rot": (0, -32, -12)}, "arm_l": {"rot": (0, -24, 12)}, "tomes": {"rot": (0, 75, 0), "scale": (1.16, 1.16, 1.16)}}
    poses[10] = {"torso": {"loc": (-0.20, 0, 0.24), "rot": (0, -20, 0)}, "arm_r": {"rot": (0, -50, -18)}, "arm_l": {"rot": (0, -34, 18)}, "tomes": {"rot": (0, 150, 0), "scale": (1.26, 1.26, 1.26)}}
    poses[11] = {"torso": {"loc": (-0.24, 0, 0.30), "rot": (0, -24, 0)}, "arm_r": {"rot": (0, -64, -22)}, "arm_l": {"rot": (0, -40, 22)}, "tomes": {"rot": (0, 225, 0), "scale": (1.32, 1.32, 1.32)}}
    poses[12] = {"torso": {"loc": (-0.26, 0, 0.32), "rot": (0, -26, 0)}, "arm_r": {"rot": (0, -72, -24)}, "arm_l": {"rot": (0, -44, 24)}, "tomes": {"rot": (0, 300, 0), "scale": (1.36, 1.36, 1.36)}}

    poses[13] = {"torso": {"loc": (0.18, 0, 0.14), "rot": (0, 14, 0)}, "arm_r": {"rot": (0, 28, 12)}}
    poses[14] = {"torso": {"loc": (0.36, 0, -0.04), "rot": (0, 24, 0)}, "arm_r": {"rot": (0, 58, 18)}}
    poses[15] = {"torso": {"loc": (0.28, 0, 0.0), "rot": (0, 18, 0)}, "arm_r": {"rot": (0, 44, 14)}}
    poses[16] = {"torso": {"loc": (0.10, 0, 0.04)}, "arm_r": {"rot": (0, 16, 4)}}

    poses[17] = {"torso": {"loc": (0, 0, 0.22), "rot": (0, -14, 0)}, "arm_l": {"rot": (0, -46, 0)}, "tomes": {"rot": (0, 80, 0)}}
    poses[18] = {"torso": {"loc": (0.06, 0, 0.34), "rot": (0, -20, 0)}, "arm_l": {"rot": (0, -64, 0)}, "tomes": {"rot": (0, 175, 0), "scale": (1.28, 1.28, 1.28)}}
    poses[19] = {"torso": {"loc": (0.10, 0, 0.30), "rot": (0, -16, 0)}, "arm_l": {"rot": (0, -58, 0)}, "tomes": {"rot": (0, 270, 0), "scale": (1.34, 1.34, 1.34)}}
    poses[20] = {"torso": {"loc": (0.04, 0, 0.12)}, "tomes": {"rot": (0, 330, 0)}}

    poses[21] = {"torso": {"loc": (-0.20, 0, 0.06), "rot": (0, -16, -10)}, "head": {"rot": (0, -20, 0)}}
    poses[22] = {"torso": {"loc": (-0.34, 0, -0.04), "rot": (0, -26, -16)}, "head": {"rot": (0, -28, 0)}, "arm_r": {"rot": (20, -24, 0)}}
    poses[23] = {"torso": {"loc": (-0.18, 0, 0.0), "rot": (0, -14, -8)}}
    poses[24] = {"torso": {"loc": (-0.06, 0, 0.02), "rot": (0, -4, 0)}}

    poses[25] = {"torso": {"loc": (0, 0, -0.45), "rot": (0, 24, 0)}, "tomes": {"scale": (0.7, 0.7, 0.7)}}
    poses[26] = {"torso": {"loc": (0, 0, -0.95), "rot": (0, 48, 0)}, "tomes": {"scale": (0.4, 0.4, 0.4)}}
    poses[27] = {"torso": {"loc": (0, 0, -1.28), "rot": (0, 66, 0)}, "root": {"scale": (1.03, 0.42, 1.03)}, "tomes": {"scale": (0.15, 0.15, 0.15)}}
    poses[28] = {"root": {"scale": (1.04, 0.24, 1.04), "loc": (0, 0, 0.02)}, "torso": {"loc": (0, 0, -1.42), "rot": (0, 76, 0)}, "tomes": {"scale": (0.02, 0.02, 0.02)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={page_fx: [14, 15], seal_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_torre_r03")


def main() -> None:
    build_terro_boss_fosso_r14()
    build_terro_boss_fosso_r15()
    build_terro_boss_torre_r01()
    build_terro_boss_torre_r02()
    build_terro_boss_torre_r03()


if __name__ == "__main__":
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        targets = set(sys.argv[idx + 1:])
        if "terro_boss_fosso_r14" in targets:
            build_terro_boss_fosso_r14()
        if "terro_boss_fosso_r15" in targets:
            build_terro_boss_fosso_r15()
        if "terro_boss_torre_r01" in targets:
            build_terro_boss_torre_r01()
        if "terro_boss_torre_r02" in targets:
            build_terro_boss_torre_r02()
        if "terro_boss_torre_r03" in targets:
            build_terro_boss_torre_r03()
    else:
        main()
