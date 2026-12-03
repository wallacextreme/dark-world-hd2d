"""Build ETAPA 2 — Batch 5 (5 Bosses 128x128: O Fosso R09-R13) in Blender 5.3.

1. terro_boss_fosso_r09 (128x128, spectral_king, boss)      - Rei Espectral Vorath
2. terro_boss_fosso_r10 (128x128, winged_mantis, boss)      - Arauto da Fenda
3. terro_boss_fosso_r11 (128x128, forge_colossus, boss)     - Ferreiro de Cinzas
4. terro_boss_fosso_r12 (128x128, bone_goliath, boss)       - Goliath Ossificado
5. terro_boss_fosso_r13 (128x128, chimera_core, boss)       - Núcleo Quimérico

Run:
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --gpu-backend opengl \
      --python "tools/enemy_art_workbench/build_batch5_fosso.py"
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2d_rig_kit as kit


# ============================================================================
# 1. REI ESPECTRAL VORATH (terro_boss_fosso_r09 — Crowned Spectral Monarch)
# ============================================================================
def build_terro_boss_fosso_r09() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.10, foot_margin_px=6.5)

    m_shroud = kit.make_toon_mat("VR_Shroud", "#0e1024", "#1c2147", "#333e7a", "#5b6cb3", "#8ae6ff", 0.32)
    m_gold = kit.make_toon_mat("VR_Gold", "#3b260c", "#784d14", "#bd8224", "#f2c45a", "#ffe9a6", 0.34)
    m_bone = kit.make_toon_mat("VR_Bone", "#2f333d", "#555c6e", "#8790a6", "#b8c2d9", "#94d9f5", 0.20)
    m_cyan = kit.make_toon_mat("VR_SoulCyan", "#0b5973", "#1ab3db", "#66f2ff", "#e3fdff", "#ffffff", 0.18, emissive_hex="#47ebff")

    arm = kit.create_armature("VorathBoss", rot_z_deg=-52.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("torso", "root", (0, 0, 1.35), (0.06, 0, 3.35)),
        ("cloak", "torso", (-0.15, 0, 2.75), (-0.45, 0, 0.65)),
        ("head", "torso", (0.12, 0, 3.38), (0.28, 0, 4.45)),
        ("arm_r", "torso", (0.05, -0.98, 2.98), (0.85, -1.22, 1.85)),
        ("arm_l", "torso", (0.05, 0.98, 2.98), (0.68, 1.24, 2.15)),
        ("souls", "torso", (0, 0, 2.55), (0, 0, 3.45)),
    ])

    # Billowing Ragged Royal Spectral Shroud & Robe Tails (hovering Z >= 0.45)
    robe_rows = []
    for rz, rw, rx in ((3.05, 0.85, -0.24), (2.25, 1.05, -0.34), (1.35, 1.25, -0.44), (0.55, 1.48, -0.58)):
        row = []
        for ci in range(5):
            t = (ci - 2) / 2.0
            row.append((rx + abs(t) * 0.16, t * rw, rz + (0.14 if rz < 0.7 and ci % 2 == 1 else 0.0)))
        robe_rows.append(row)
    shroud = kit.add_cape_or_cloth("VR_RoyalShroud", robe_rows, thickness=0.07, mat=m_shroud)
    kit.bind_to_bone(shroud, arm, "cloak")

    # Regal Gold-Trimmed Chestplate + Exposed Skeletal Ribcage + Spectral Soul Core
    cuirass = kit.add_beveled_armor_plate("VR_Cuirass", (0.04, 0.0, 2.65), (0.98, 1.38, 1.34), 0.10, (0, 6, 0), taper_top_x=0.88, mat=m_shroud)
    kit.bind_to_bone(cuirass, arm, "torso")
    core = kit.add_dome_or_orb("VR_SoulCore", (0.48, 0.0, 2.58), (0.24, 0.28, 0.38), 10, 8, mat=m_cyan)
    kit.bind_to_bone(core, arm, "torso")
    for ri in (-0.28, 0.0, 0.28):
        rib = kit.add_beveled_armor_plate(f"VR_RibCage{ri}", (0.52, 0.0, 2.58 + ri * 0.85), (0.22, 0.72, 0.10), 0.02, mat=m_bone)
        kit.bind_to_bone(rib, arm, "torso")

    skirt = kit.add_lofted_tube("VR_LowerWaist", [
        ((-0.08, 0.0, 0.85), 0.22, 0.20),
        ((0.0, 0.0, 1.55), 0.48, 0.44),
        ((0.06, 0.0, 2.15), 0.56, 0.50),
    ], 10, mat=m_shroud)
    kit.bind_to_bone(skirt, arm, "torso")
    sash = kit.add_beveled_armor_plate("VR_GoldSash", (0.38, 0.0, 1.98), (0.36, 0.92, 0.24), 0.04, mat=m_gold)
    kit.bind_to_bone(sash, arm, "torso")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        pauldron = kit.add_beveled_armor_plate(
            f"VR_Pauldron{sname}", (0.04, 0.92 * sgn, 3.16), (0.92, 0.74, 0.62), 0.07,
            rot_deg=(18 * sgn, 0, 0), taper_top_x=0.70, mat=m_gold
        )
        kit.bind_to_bone(pauldron, arm, "torso")
        sp = kit.add_spike_or_claw(f"VR_PauldronSpike{sname}", (0.06, 1.10 * sgn, 3.42), (-0.10, 0.34 * sgn, 0.52), 0.11, 6, mat=m_gold)
        kit.bind_to_bone(sp, arm, "torso")

    # Cursed Royal Crowned Lich-King Skull
    skull = kit.add_dome_or_orb("VR_Skull", (0.18, 0.0, 3.68), (0.38, 0.34, 0.44), 10, 8, mat=m_bone)
    kit.bind_to_bone(skull, arm, "head")
    jaw = kit.add_beveled_armor_plate("VR_Jaw", (0.28, 0.0, 3.36), (0.36, 0.38, 0.24), 0.04, mat=m_bone)
    kit.bind_to_bone(jaw, arm, "head")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye = kit.add_dome_or_orb(f"VR_Eye{sname}", (0.48, 0.15 * sgn, 3.74), (0.10, 0.08, 0.08), 8, 6, mat=m_cyan)
        kit.bind_to_bone(eye, arm, "head")
    crown_band = kit.add_torus_ring("VR_CrownBand", (0.18, 0.0, 4.02), 0.40, 0.08, (0, 8, 0), 16, 6, mat=m_gold)
    kit.bind_to_bone(crown_band, arm, "head")
    for ci, ang_deg in enumerate((0, 72, 144, 216, 288)):
        a = math.radians(ang_deg)
        spike = kit.add_spike_or_claw(
            f"VR_CrownSpire{ci}", (0.18 + math.cos(a) * 0.36, math.sin(a) * 0.36, 4.06),
            (math.cos(a) * 0.10, math.sin(a) * 0.10, 0.82 if ci == 0 else 0.62), 0.09, 5, mat=m_gold
        )
        kit.bind_to_bone(spike, arm, "head")

    # RIGHT ARM: Colossal Runic Spectral Greatsword
    arm_r = kit.add_lofted_tube("VR_ArmR", [
        ((0.06, -0.96, 2.98), 0.22, 0.20),
        ((0.46, -1.14, 2.34), 0.18, 0.16),
        ((0.86, -1.22, 1.88), 0.20, 0.18),
    ], 8, mat=m_bone)
    kit.bind_to_bone(arm_r, arm, "arm_r")
    gaunt_r = kit.add_beveled_armor_plate("VR_GauntletR", (0.86, -1.22, 1.86), (0.36, 0.34, 0.34), 0.04, mat=m_gold)
    kit.bind_to_bone(gaunt_r, arm, "arm_r")
    guard = kit.add_beveled_armor_plate("VR_SwordGuard", (1.02, -1.22, 2.10), (0.28, 0.72, 0.18), 0.03, (0, 26, 0), mat=m_gold)
    kit.bind_to_bone(guard, arm, "arm_r")
    blade = kit.add_beveled_armor_plate(
        "VR_Greatsword", (1.44, -1.22, 3.12), (0.34, 0.12, 2.25), 0.03, (0, 26, 0), taper_top_x=0.22, mat=m_bone
    )
    kit.bind_to_bone(blade, arm, "arm_r")
    fuller = kit.add_beveled_armor_plate(
        "VR_BladeFuller", (1.42, -1.22, 3.06), (0.14, 0.16, 1.72), 0.015, (0, 26, 0), taper_top_x=0.35, mat=m_cyan
    )
    kit.bind_to_bone(fuller, arm, "arm_r")

    # LEFT ARM: Skeletal Sorcery Claw + 3 Orbiting Soul Wisps
    arm_l = kit.add_lofted_tube("VR_ArmL", [
        ((0.06, 0.96, 2.98), 0.22, 0.20),
        ((0.42, 1.18, 2.45), 0.18, 0.16),
        ((0.76, 1.24, 2.18), 0.20, 0.18),
    ], 8, mat=m_bone)
    kit.bind_to_bone(arm_l, arm, "arm_l")
    claw_palm = kit.add_dome_or_orb("VR_ClawPalmL", (0.80, 1.24, 2.18), (0.20, 0.20, 0.20), 8, 6, mat=m_cyan)
    kit.bind_to_bone(claw_palm, arm, "arm_l")
    for wi, (wx, wy, wz) in enumerate(((1.22, -0.95, 3.25), (-1.15, -0.88, 2.95), (0.95, 1.28, 2.88))):
        wisp = kit.add_dome_or_orb(f"VR_SoulWisp{wi}", (wx, wy, wz), (0.20, 0.20, 0.24), 8, 6, mat=m_cyan)
        kit.bind_to_bone(wisp, arm, "souls")

    slash_fx = kit.add_crescent_arc(
        "VR_BladeArcFX", radius_outer=1.96, radius_inner=1.20, arc_deg_start=-48, arc_deg_end=76,
        thickness=0.11, center=(1.42, -0.22, 2.48), rot_deg=(12, 16, -6), mat=m_cyan
    )
    kit.bind_to_bone(slash_fx, arm, "root")
    soul_fx = kit.add_torus_ring("VR_SoulRingFX", (1.42, -0.10, 2.68), 0.84, 0.11, (62, 18, -22), 20, 6, mat=m_cyan)
    kit.bind_to_bone(soul_fx, arm, "root")

    poses = {}
    poses[1] = {"souls": {"rot": (0, 0, 0)}}
    poses[2] = {"torso": {"loc": (0, 0, 0.16)}, "cloak": {"rot": (0, -8, 0)}, "souls": {"rot": (0, 45, 0)}}
    poses[3] = {"torso": {"loc": (0, 0, 0.28)}, "cloak": {"rot": (0, -14, 0)}, "souls": {"rot": (0, 90, 0)}}
    poses[4] = {"torso": {"loc": (0, 0, 0.12)}, "souls": {"rot": (0, 135, 0)}}

    poses[5] = {"torso": {"loc": (0.14, 0, 0.20), "rot": (0, 14, 0)}, "cloak": {"rot": (0, 14, 0)}, "souls": {"rot": (0, 60, 0)}}
    poses[6] = {"torso": {"loc": (0.24, 0, 0.28), "rot": (0, 18, 0)}, "cloak": {"rot": (0, 20, 0)}, "souls": {"rot": (0, 120, 0)}}
    poses[7] = {"torso": {"loc": (0.16, 0, 0.16), "rot": (0, 10, 0)}, "souls": {"rot": (0, 180, 0)}}
    poses[8] = {"torso": {"loc": (0.04, 0, 0.04)}, "souls": {"rot": (0, 240, 0)}}

    poses[9] = {"torso": {"loc": (-0.14, 0, 0.16), "rot": (0, -14, 0)}, "arm_r": {"rot": (0, -34, -14)}, "arm_l": {"rot": (0, -24, 12)}, "souls": {"rot": (0, 75, 0), "scale": (1.16, 1.16, 1.16)}}
    poses[10] = {"torso": {"loc": (-0.22, 0, 0.24), "rot": (0, -22, 0)}, "arm_r": {"rot": (0, -54, -20)}, "arm_l": {"rot": (0, -34, 18)}, "souls": {"rot": (0, 150, 0), "scale": (1.26, 1.26, 1.26)}}
    poses[11] = {"torso": {"loc": (-0.26, 0, 0.30), "rot": (0, -26, 0)}, "arm_r": {"rot": (0, -68, -24)}, "arm_l": {"rot": (0, -40, 22)}, "souls": {"rot": (0, 225, 0), "scale": (1.32, 1.32, 1.32)}}
    poses[12] = {"torso": {"loc": (-0.28, 0, 0.32), "rot": (0, -28, 0)}, "arm_r": {"rot": (0, -76, -26)}, "arm_l": {"rot": (0, -44, 24)}, "souls": {"rot": (0, 300, 0), "scale": (1.36, 1.36, 1.36)}}

    poses[13] = {"torso": {"loc": (0.18, 0, 0.14), "rot": (0, 14, 0)}, "arm_r": {"rot": (0, 28, 12)}}
    poses[14] = {"torso": {"loc": (0.36, 0, -0.06), "rot": (0, 26, 0)}, "arm_r": {"rot": (0, 62, 20)}}
    poses[15] = {"torso": {"loc": (0.28, 0, -0.02), "rot": (0, 20, 0)}, "arm_r": {"rot": (0, 48, 14)}}
    poses[16] = {"torso": {"loc": (0.10, 0, 0.04)}, "arm_r": {"rot": (0, 16, 4)}}

    poses[17] = {"torso": {"loc": (0, 0, 0.22), "rot": (0, -14, 0)}, "arm_l": {"rot": (0, -46, 0)}, "souls": {"rot": (0, 80, 0)}}
    poses[18] = {"torso": {"loc": (0.06, 0, 0.34), "rot": (0, -20, 0)}, "arm_l": {"rot": (0, -64, 0)}, "souls": {"rot": (0, 175, 0), "scale": (1.28, 1.28, 1.28)}}
    poses[19] = {"torso": {"loc": (0.10, 0, 0.30), "rot": (0, -16, 0)}, "arm_l": {"rot": (0, -58, 0)}, "souls": {"rot": (0, 270, 0), "scale": (1.34, 1.34, 1.34)}}
    poses[20] = {"torso": {"loc": (0.04, 0, 0.12)}, "souls": {"rot": (0, 330, 0)}}

    poses[21] = {"torso": {"loc": (-0.20, 0, 0.06), "rot": (0, -16, -10)}, "head": {"rot": (0, -20, 0)}}
    poses[22] = {"torso": {"loc": (-0.34, 0, -0.04), "rot": (0, -26, -16)}, "head": {"rot": (0, -28, 0)}, "arm_r": {"rot": (20, -24, 0)}}
    poses[23] = {"torso": {"loc": (-0.18, 0, 0.0), "rot": (0, -14, -8)}}
    poses[24] = {"torso": {"loc": (-0.06, 0, 0.02), "rot": (0, -4, 0)}}

    poses[25] = {"torso": {"loc": (0, 0, -0.42), "rot": (0, 24, 0)}}
    poses[26] = {"torso": {"loc": (0, 0, -0.92), "rot": (0, 48, 0)}, "souls": {"scale": (0.5, 0.5, 0.5)}}
    poses[27] = {"torso": {"loc": (0, 0, -1.26), "rot": (0, 66, 0)}, "root": {"scale": (1.02, 0.42, 1.02)}, "souls": {"scale": (0.15, 0.15, 0.15)}}
    poses[28] = {"root": {"scale": (1.04, 0.24, 1.04), "loc": (0, 0, 0.02)}, "torso": {"loc": (0, 0, -1.38), "rot": (0, 76, 0)}, "souls": {"scale": (0.02, 0.02, 0.02)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={slash_fx: [14, 15], soul_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r09")


# ============================================================================
# 2. ARAUTO DA FENDA (terro_boss_fosso_r10 — Winged Insectoid Rift Mantis)
# ============================================================================
def build_terro_boss_fosso_r10() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.06, foot_margin_px=6.5)

    m_chitin = kit.make_toon_mat("AF_Chitin", "#170c24", "#33174d", "#5c2885", "#9152bf", "#e699ff", 0.34)
    m_obs = kit.make_toon_mat("AF_Obsidian", "#12111c", "#252338", "#403c5e", "#6c6694", "#c2b8ff", 0.30)
    m_bone = kit.make_toon_mat("AF_Bone", "#423832", "#7d6a5c", "#bdab99", "#f0e4d5", "#ffffff", 0.24)
    m_mag = kit.make_toon_mat("AF_RiftMag", "#6e0b4e", "#cc1990", "#ff54c6", "#ffd9f2", "#ffffff", 0.18, emissive_hex="#ff3dbd")

    arm = kit.create_armature("ArautoFendaBoss", rot_z_deg=-36.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("thorax", "root", (0, 0, 2.05), (0.20, 0, 3.05)),
        ("abdomen", "thorax", (-0.15, 0, 1.98), (-1.15, 0, 0.75)),
        ("head", "thorax", (0.28, 0, 3.12), (0.72, 0, 3.88)),
        ("wing_r", "thorax", (-0.08, -0.45, 2.95), (-0.45, -1.85, 4.18)),
        ("wing_l", "thorax", (-0.08, 0.45, 2.95), (-0.45, 1.85, 4.18)),
        ("arm_r", "thorax", (0.18, -0.68, 2.75), (1.05, -1.05, 1.75)),
        ("arm_l", "thorax", (0.18, 0.68, 2.75), (1.05, 1.05, 1.75)),
    ])

    # Segmented Mantis Thorax + Rift Stinger Abdomen (hovering Z >= 0.58)
    thorax = kit.add_lofted_tube("AF_Thorax", [
        ((-0.14, 0.0, 2.02), 0.34, 0.30),
        ((0.08, 0.0, 2.55), 0.56, 0.48),
        ((0.26, 0.0, 3.10), 0.48, 0.42),
    ], 10, mat=m_chitin)
    kit.bind_to_bone(thorax, arm, "thorax")
    carapace = kit.add_beveled_armor_plate("AF_ChestPlate", (0.34, 0.0, 2.66), (0.48, 0.76, 0.88), 0.06, (0, 12, 0), taper_top_x=0.72, mat=m_obs)
    kit.bind_to_bone(carapace, arm, "thorax")
    core = kit.add_dome_or_orb("AF_RiftHeart", (0.50, 0.0, 2.70), (0.22, 0.24, 0.28), 8, 6, mat=m_mag)
    kit.bind_to_bone(core, arm, "thorax")

    abdomen = kit.add_lofted_tube("AF_Abdomen", [
        ((-0.16, 0.0, 1.98), 0.36, 0.32),
        ((-0.65, 0.0, 1.38), 0.48, 0.42),
        ((-1.08, 0.0, 0.86), 0.28, 0.24),
        ((-1.32, 0.0, 0.62), 0.05, 0.05),
    ], 10, mat=m_chitin)
    kit.bind_to_bone(abdomen, arm, "abdomen")
    for ai, (ax, az, ar) in enumerate(((-0.48, 1.56, 0.46), (-0.82, 1.15, 0.42))):
        ring = kit.add_torus_ring(f"AF_AbdGlow{ai}", (ax, 0.0, az), ar, 0.06, (0, -40, 0), 14, 5, mat=m_mag)
        kit.bind_to_bone(ring, arm, "abdomen")

    # Triangular Mantis Head + 4 Glowing Magenta Eyes + Bone Mandibles + Swept Antenna Horns
    head = kit.add_beveled_armor_plate("AF_Head", (0.56, 0.0, 3.55), (0.72, 0.78, 0.62), 0.07, (0, 10, 0), taper_top_x=0.65, mat=m_obs)
    kit.bind_to_bone(head, arm, "head")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye_big = kit.add_dome_or_orb(f"AF_EyeBig{sname}", (0.78, 0.30 * sgn, 3.64), (0.16, 0.13, 0.14), 8, 6, mat=m_mag)
        kit.bind_to_bone(eye_big, arm, "head")
        eye_sm = kit.add_dome_or_orb(f"AF_EyeSm{sname}", (0.86, 0.16 * sgn, 3.48), (0.08, 0.07, 0.07), 6, 5, mat=m_mag)
        kit.bind_to_bone(eye_sm, arm, "head")
        horn = kit.add_spike_or_claw(f"AF_Horn{sname}", (0.38, 0.26 * sgn, 3.84), (-0.65, 0.28 * sgn, 0.72), 0.11, 6, mat=m_chitin)
        kit.bind_to_bone(horn, arm, "head")
        mand = kit.add_spike_or_claw(f"AF_Mandible{sname}", (0.82, 0.18 * sgn, 3.30), (0.28, -0.10 * sgn, -0.24), 0.08, 5, mat=m_bone)
        kit.bind_to_bone(mand, arm, "head")

    # Spread Crystal-Veined Dual Insect Wings (open in Idle & Attack within +-2.10m!)
    for sgn, bname, side in ((-1.0, "wing_r", "R"), (1.0, "wing_l", "L")):
        strut = kit.add_lofted_tube(f"AF_WingStrut{side}", [
            ((-0.06, 0.36 * sgn, 2.95), 0.14, 0.12),
            ((-0.26, 1.12 * sgn, 3.62), 0.11, 0.09),
            ((-0.44, 1.88 * sgn, 4.18), 0.07, 0.06),
        ], 6, mat=m_obs)
        kit.bind_to_bone(strut, arm, bname)
        wing_upper = kit.add_beveled_armor_plate(
            f"AF_WingUp{side}", (-0.28, 1.16 * sgn, 3.66), (0.54, 1.48, 0.12), 0.02,
            rot_deg=(34 * sgn, 12, -14 * sgn), taper_top_y=0.55, mat=m_chitin
        )
        kit.bind_to_bone(wing_upper, arm, bname)
        wing_vein = kit.add_beveled_armor_plate(
            f"AF_WingVein{side}", (-0.28, 1.24 * sgn, 3.68), (0.18, 1.18, 0.14), 0.015,
            rot_deg=(34 * sgn, 12, -14 * sgn), mat=m_mag
        )
        kit.bind_to_bone(wing_vein, arm, bname)
        wing_lower = kit.add_beveled_armor_plate(
            f"AF_WingLo{side}", (-0.26, 0.94 * sgn, 2.96), (0.42, 0.98, 0.10), 0.02,
            rot_deg=(-18 * sgn, 10, -10 * sgn), mat=m_chitin
        )
        kit.bind_to_bone(wing_lower, arm, bname)

    # Twin Colossal Serrated Mantis Scythe-Blades anchored solidly into wrists (ZERO floating gap!)
    for sgn, bname, side in ((-1.0, "arm_r", "R"), (1.0, "arm_l", "L")):
        y = 0.68 * sgn
        upper = kit.add_lofted_tube(f"AF_Arm{side}", [
            ((0.18, y, 2.75), 0.24, 0.22),
            ((0.64, y * 1.38, 2.24), 0.20, 0.18),
            ((0.98, y * 1.46, 1.84), 0.22, 0.20),
        ], 8, mat=m_chitin)
        kit.bind_to_bone(upper, arm, bname)
        wrist_hub = kit.add_dome_or_orb(f"AF_Wrist{side}", (0.98, y * 1.46, 1.84), (0.24, 0.22, 0.22), 8, 6, mat=m_obs)
        kit.bind_to_bone(wrist_hub, arm, bname)
        scythe_main = kit.add_lofted_tube(f"AF_Scythe{side}", [
            ((0.96, y * 1.46, 1.84), 0.20, 0.14),
            ((1.48, y * 1.38, 1.42), 0.24, 0.10),
            ((1.16, y * 1.24, 0.92), 0.04, 0.04),
        ], 8, mat=m_bone, smooth=False)
        kit.bind_to_bone(scythe_main, arm, bname)
        scythe_edge = kit.add_lofted_tube(f"AF_ScytheGlow{side}", [
            ((1.04, y * 1.46, 1.86), 0.10, 0.08),
            ((1.58, y * 1.38, 1.44), 0.12, 0.08),
            ((1.22, y * 1.24, 0.90), 0.03, 0.03),
        ], 6, mat=m_mag, smooth=False)
        kit.bind_to_bone(scythe_edge, arm, bname)

    slash_fx = kit.add_crescent_arc(
        "AF_ScytheArcFX", radius_outer=1.92, radius_inner=1.16, arc_deg_start=-48, arc_deg_end=76,
        thickness=0.11, center=(1.38, -0.18, 2.38), rot_deg=(12, 18, -6), mat=m_mag
    )
    kit.bind_to_bone(slash_fx, arm, "root")
    rift_fx = kit.add_torus_ring("AF_RiftRingFX", (1.40, -0.06, 2.95), 0.80, 0.11, (64, 16, -22), 20, 6, mat=m_mag)
    kit.bind_to_bone(rift_fx, arm, "root")

    poses = {}
    poses[1] = {"wing_r": {"rot": (16, 0, 0)}, "wing_l": {"rot": (-16, 0, 0)}}
    poses[2] = {"thorax": {"loc": (0, 0, 0.16)}, "wing_r": {"rot": (28, 6, 0)}, "wing_l": {"rot": (-28, 6, 0)}, "abdomen": {"rot": (0, -8, 0)}}
    poses[3] = {"thorax": {"loc": (0, 0, 0.28)}, "wing_r": {"rot": (4, -6, 0)}, "wing_l": {"rot": (-4, -6, 0)}, "abdomen": {"rot": (0, 10, 0)}}
    poses[4] = {"thorax": {"loc": (0, 0, 0.12)}, "wing_r": {"rot": (20, 4, 0)}, "wing_l": {"rot": (-20, 4, 0)}}

    poses[5] = {"thorax": {"loc": (0.14, 0, 0.18), "rot": (0, 14, 0)}, "wing_r": {"rot": (26, -8, 0)}, "wing_l": {"rot": (-26, -8, 0)}}
    poses[6] = {"thorax": {"loc": (0.24, 0, 0.30), "rot": (0, 18, 0)}, "wing_r": {"rot": (-8, 8, 0)}, "wing_l": {"rot": (8, 8, 0)}}
    poses[7] = {"thorax": {"loc": (0.16, 0, 0.14), "rot": (0, 12, 0)}, "wing_r": {"rot": (18, 0, 0)}, "wing_l": {"rot": (-18, 0, 0)}}
    poses[8] = {"thorax": {"loc": (0.04, 0, 0.04)}}

    poses[9] = {"thorax": {"loc": (-0.14, 0, 0.18), "rot": (0, -14, 0)}, "arm_r": {"rot": (0, -36, -12)}, "arm_l": {"rot": (0, -36, 12)}, "wing_r": {"rot": (-12, -16, 0)}, "wing_l": {"rot": (12, -16, 0)}}
    poses[10] = {"thorax": {"loc": (-0.22, 0, 0.28), "rot": (0, -22, 0)}, "arm_r": {"rot": (0, -56, -18)}, "arm_l": {"rot": (0, -56, 18)}}
    poses[11] = {"thorax": {"loc": (-0.26, 0, 0.34), "rot": (0, -26, 0)}, "arm_r": {"rot": (0, -68, -22)}, "arm_l": {"rot": (0, -68, 22)}}
    poses[12] = {"thorax": {"loc": (-0.28, 0, 0.36), "rot": (0, -28, 0)}, "arm_r": {"rot": (0, -74, -24)}, "arm_l": {"rot": (0, -74, 24)}}

    poses[13] = {"thorax": {"loc": (0.20, 0, 0.18), "rot": (0, 18, 0)}, "arm_r": {"rot": (0, 32, 14)}, "arm_l": {"rot": (0, 28, -14)}}
    poses[14] = {"thorax": {"loc": (0.38, 0, -0.06), "rot": (0, 30, 0)}, "arm_r": {"rot": (0, 64, 22)}, "arm_l": {"rot": (0, 58, -22)}}
    poses[15] = {"thorax": {"loc": (0.30, 0, -0.02), "rot": (0, 22, 0)}, "arm_r": {"rot": (0, 48, 16)}, "arm_l": {"rot": (0, 44, -16)}}
    poses[16] = {"thorax": {"loc": (0.10, 0, 0.02)}, "arm_r": {"rot": (0, 16, 4)}}

    poses[17] = {"thorax": {"loc": (-0.06, 0, 0.24), "rot": (0, -18, 0)}, "wing_r": {"rot": (-18, -18, 0)}, "wing_l": {"rot": (18, -18, 0)}, "arm_r": {"rot": (-22, -40, 0)}, "arm_l": {"rot": (22, -40, 0)}}
    poses[18] = {"thorax": {"loc": (0.04, 0, 0.36), "rot": (0, -24, 0)}, "arm_r": {"rot": (-32, -56, 0)}, "arm_l": {"rot": (32, -56, 0)}}
    poses[19] = {"thorax": {"loc": (0.10, 0, 0.32), "rot": (0, -20, 0)}, "arm_r": {"rot": (-28, -50, 0)}, "arm_l": {"rot": (28, -50, 0)}}
    poses[20] = {"thorax": {"loc": (0.04, 0, 0.14), "rot": (0, -8, 0)}}

    poses[21] = {"thorax": {"loc": (-0.20, 0, 0.08), "rot": (0, -18, -12)}}
    poses[22] = {"thorax": {"loc": (-0.34, 0, -0.04), "rot": (0, -28, -18)}}
    poses[23] = {"thorax": {"loc": (-0.18, 0, 0.0), "rot": (0, -14, -8)}}
    poses[24] = {"thorax": {"loc": (-0.06, 0, 0.04), "rot": (0, -4, 0)}}

    poses[25] = {"thorax": {"loc": (0, 0, -0.52), "rot": (0, 26, 0)}, "wing_r": {"rot": (34, 0, 0)}, "wing_l": {"rot": (-34, 0, 0)}}
    poses[26] = {"thorax": {"loc": (0, 0, -1.16), "rot": (0, 48, 0)}, "wing_r": {"rot": (52, 0, 0)}, "wing_l": {"rot": (-52, 0, 0)}}
    poses[27] = {"thorax": {"loc": (0, 0, -1.56), "rot": (0, 64, 0)}, "root": {"scale": (1.02, 0.44, 1.02)}}
    poses[28] = {"root": {"scale": (1.04, 0.24, 1.04), "loc": (0, 0, 0.02)}, "thorax": {"loc": (0, 0, -1.72), "rot": (0, 74, 0)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={slash_fx: [14, 15], rift_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r10")


# ============================================================================
# 3. FERREIRO DE CINZAS (terro_boss_fosso_r11 — Ashen Molten Forgemaster)
# ============================================================================
def build_terro_boss_fosso_r11() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.12, foot_margin_px=6.5)

    m_skin = kit.make_toon_mat("FC_CharSkin", "#1c1414", "#382422", "#613c36", "#945e53", "#ff9e66", 0.30)
    m_iron = kit.make_toon_mat("FC_Iron", "#14161c", "#292d38", "#495061", "#788299", "#ffb880", 0.30)
    m_apron = kit.make_toon_mat("FC_Apron", "#241712", "#4a2d21", "#7a4a35", "#ad7253", "#e6b38a", 0.28)
    m_molten = kit.make_toon_mat("FC_Molten", "#8a1805", "#e0420d", "#ff8c21", "#fff0a3", "#ffffff", 0.18, emissive_hex="#ff7317")

    arm = kit.create_armature("FerreiroCinzasBoss", rot_z_deg=-54.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("pelvis", "root", (0, 0, 1.32), (0, 0, 1.72)),
        ("torso", "pelvis", (0, 0, 1.72), (0.10, 0, 3.65)),
        ("head", "torso", (0.16, 0, 3.65), (0.34, 0, 4.42)),
        ("arm_r", "torso", (0.08, -1.24, 3.16), (0.76, -1.36, 1.76)),
        ("arm_l", "torso", (0.08, 1.24, 3.16), (0.64, 1.36, 1.88)),
        ("leg_r", "pelvis", (-0.04, -0.74, 1.32), (0.0, -0.78, 0.06)),
        ("leg_l", "pelvis", (-0.04, 0.74, 1.32), (0.0, 0.78, 0.06)),
    ])

    pelvis = kit.add_beveled_armor_plate("FC_Belt", (0.04, 0.0, 1.52), (1.16, 1.58, 0.56), 0.08, mat=m_apron)
    kit.bind_to_bone(pelvis, arm, "pelvis")
    buckle = kit.add_beveled_armor_plate("FC_EmberBuckle", (0.58, 0.0, 1.54), (0.24, 0.62, 0.40), 0.04, mat=m_molten)
    kit.bind_to_bone(buckle, arm, "pelvis")

    for sgn, bname, side in ((-1.0, "leg_r", "R"), (1.0, "leg_l", "L")):
        y = 0.74 * sgn
        leg = kit.add_lofted_tube(f"FC_Leg{side}", [
            ((-0.04, y, 1.46), 0.36, 0.34),
            ((0.02, y, 0.86), 0.38, 0.36),
            ((0.04, y, 0.28), 0.34, 0.32),
        ], 10, mat=m_skin)
        kit.bind_to_bone(leg, arm, bname)
        shin = kit.add_beveled_armor_plate(f"FC_Greave{side}", (0.28, y, 0.74), (0.34, 0.54, 0.56), 0.05, mat=m_iron)
        kit.bind_to_bone(shin, arm, bname)
        boot = kit.add_beveled_armor_plate(f"FC_Boot{side}", (0.14, y, 0.22), (0.98, 0.62, 0.44), 0.07, mat=m_iron)
        kit.bind_to_bone(boot, arm, bname)

    # Muscular Magma-Veined Forgemaster Torso + Leather Apron + Overflowing Back Furnace Brazier
    torso = kit.add_beveled_armor_plate("FC_Torso", (0.0, 0.0, 2.74), (1.32, 1.88, 1.80), 0.14, (0, 6, 0), taper_top_x=0.88, mat=m_skin)
    kit.bind_to_bone(torso, arm, "torso")
    apron = kit.add_beveled_armor_plate("FC_Apron", (0.48, 0.0, 2.08), (0.54, 1.32, 1.24), 0.06, mat=m_apron)
    kit.bind_to_bone(apron, arm, "torso")
    chest_vein = kit.add_dome_or_orb("FC_ChestMagma", (0.64, 0.0, 2.86), (0.28, 0.46, 0.34), 10, 6, mat=m_molten)
    kit.bind_to_bone(chest_vein, arm, "torso")

    brazier = kit.add_lofted_tube("FC_BackCrucible", [
        ((-0.78, 0.0, 2.45), 0.44, 0.52),
        ((-0.92, 0.0, 3.55), 0.62, 0.72),
        ((-0.98, 0.0, 4.18), 0.72, 0.82),
    ], 10, mat=m_iron)
    kit.bind_to_bone(brazier, arm, "torso")
    molten_pool = kit.add_dome_or_orb("FC_CrucibleFire", (-0.98, 0.0, 4.18), (0.52, 0.62, 0.36), 10, 6, mat=m_molten)
    kit.bind_to_bone(molten_pool, arm, "torso")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        pauldron = kit.add_beveled_armor_plate(
            f"FC_Pauldron{sname}", (0.06, 1.22 * sgn, 3.34), (1.12, 0.82, 0.72), 0.09,
            rot_deg=(18 * sgn, 0, 0), taper_top_x=0.72, mat=m_iron
        )
        kit.bind_to_bone(pauldron, arm, "torso")

    # Horned Iron Forge-Mask Helm
    helm = kit.add_beveled_armor_plate("FC_ForgeHelm", (0.24, 0.0, 3.92), (0.92, 0.90, 0.84), 0.09, taper_top_x=0.78, mat=m_iron)
    kit.bind_to_bone(helm, arm, "head")
    visor = kit.add_beveled_armor_plate("FC_Visor", (0.68, 0.0, 3.92), (0.16, 0.56, 0.22), 0.03, mat=m_molten)
    kit.bind_to_bone(visor, arm, "head")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        horn = kit.add_spike_or_claw(f"FC_HelmHorn{sname}", (0.16, 0.42 * sgn, 4.22), (-0.28, 0.34 * sgn, 0.56), 0.14, 6, mat=m_iron)
        kit.bind_to_bone(horn, arm, "head")

    # RIGHT ARM: White-Hot Molten Crucible Great-Maul
    arm_r = kit.add_lofted_tube("FC_ArmR", [
        ((0.08, -1.24, 3.12), 0.34, 0.32),
        ((0.46, -1.36, 2.38), 0.30, 0.28),
        ((0.82, -1.36, 1.78), 0.32, 0.30),
    ], 10, mat=m_skin)
    kit.bind_to_bone(arm_r, arm, "arm_r")
    shaft = kit.add_lofted_tube("FC_MaulShaft", [
        ((0.48, -1.36, 1.22), 0.12, 0.12),
        ((1.12, -1.36, 2.28), 0.12, 0.12),
        ((1.76, -1.36, 3.34), 0.14, 0.14),
    ], 8, mat=m_iron)
    kit.bind_to_bone(shaft, arm, "arm_r")
    maul_head = kit.add_beveled_armor_plate("FC_MaulHead", (1.82, -1.36, 3.42), (1.16, 0.84, 0.84), 0.09, (0, 26, 0), mat=m_iron)
    kit.bind_to_bone(maul_head, arm, "arm_r")
    maul_face = kit.add_dome_or_orb("FC_MaulMolten", (2.30, -1.36, 3.22), (0.20, 0.34, 0.34), 8, 6, mat=m_molten)
    kit.bind_to_bone(maul_face, arm, "arm_r")

    # LEFT ARM: Glowing Steel Forging Anvil-Slab Shield
    arm_l = kit.add_lofted_tube("FC_ArmL", [
        ((0.08, 1.24, 3.12), 0.34, 0.32),
        ((0.42, 1.36, 2.42), 0.30, 0.28),
        ((0.68, 1.38, 1.88), 0.32, 0.30),
    ], 10, mat=m_skin)
    kit.bind_to_bone(arm_l, arm, "arm_l")
    anvil = kit.add_beveled_armor_plate("FC_AnvilSlab", (1.02, 1.40, 2.02), (0.44, 1.12, 1.18), 0.08, (0, 12, -22), taper_top_y=0.72, mat=m_iron)
    kit.bind_to_bone(anvil, arm, "arm_l")
    hot_edge = kit.add_beveled_armor_plate("FC_AnvilGlow", (1.18, 1.42, 2.04), (0.16, 0.62, 0.56), 0.03, (0, 12, -22), mat=m_molten)
    kit.bind_to_bone(hot_edge, arm, "arm_l")

    maul_fx = kit.add_crescent_arc(
        "FC_MaulArcFX", radius_outer=1.96, radius_inner=1.20, arc_deg_start=-48, arc_deg_end=76,
        thickness=0.12, center=(1.55, -0.24, 2.45), rot_deg=(12, 16, -6), mat=m_molten
    )
    kit.bind_to_bone(maul_fx, arm, "root")
    forge_fx = kit.add_torus_ring("FC_ForgeRingFX", (1.58, -0.14, 2.65), 0.84, 0.12, (62, 16, -20), 20, 6, mat=m_molten)
    kit.bind_to_bone(forge_fx, arm, "root")

    poses = {}
    poses[1] = {}
    poses[2] = {"torso": {"loc": (0, 0, -0.08)}, "arm_r": {"rot": (0, 6, 0)}, "arm_l": {"rot": (0, 6, 0)}}
    poses[3] = {"torso": {"loc": (0, 0, -0.14)}, "arm_r": {"rot": (0, 10, 0)}, "arm_l": {"rot": (0, 10, 0)}}
    poses[4] = {"torso": {"loc": (0, 0, -0.04)}}

    poses[5] = {"pelvis": {"loc": (0.12, 0, 0.08)}, "leg_r": {"rot": (0, -24, 0)}, "leg_l": {"rot": (0, 22, 0)}, "arm_r": {"rot": (0, 16, 0)}, "arm_l": {"rot": (0, -18, 0)}}
    poses[6] = {"pelvis": {"loc": (0.24, 0, -0.06)}, "torso": {"rot": (0, 8, 0)}}
    poses[7] = {"pelvis": {"loc": (0.14, 0, 0.08)}, "leg_r": {"rot": (0, 22, 0)}, "leg_l": {"rot": (0, -24, 0)}, "arm_r": {"rot": (0, -16, 0)}, "arm_l": {"rot": (0, 18, 0)}}
    poses[8] = {"pelvis": {"loc": (0.04, 0, -0.02)}}

    poses[9] = {"torso": {"rot": (0, -14, -10)}, "arm_r": {"rot": (0, -34, -16)}, "arm_l": {"rot": (0, -18, 10)}}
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

    poses[25] = {"pelvis": {"loc": (0, 0, -0.35)}, "torso": {"rot": (0, 26, 0)}, "leg_r": {"rot": (0, 28, 0)}, "leg_l": {"rot": (0, 28, 0)}}
    poses[26] = {"pelvis": {"loc": (0, 0, -0.82)}, "torso": {"rot": (0, 48, 0)}, "leg_r": {"rot": (0, 56, 0)}, "leg_l": {"rot": (0, 56, 0)}, "arm_r": {"rot": (0, -28, 0)}, "arm_l": {"rot": (0, -28, 0)}}
    poses[27] = {"pelvis": {"loc": (0, 0, -1.10)}, "torso": {"rot": (0, 62, 0)}, "root": {"scale": (1.02, 0.45, 1.02)}}
    poses[28] = {"root": {"scale": (1.04, 0.25, 1.04), "loc": (0, 0, 0.02)}, "pelvis": {"loc": (0, 0, -1.24)}, "torso": {"rot": (0, 72, 0)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={maul_fx: [14, 15], forge_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r11")


# ============================================================================
# 4. GOLIATH OSSIFICADO (terro_boss_fosso_r12 — Ossified Titan Skeleton)
# ============================================================================
def build_terro_boss_fosso_r12() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.10, foot_margin_px=6.5)

    m_bone = kit.make_toon_mat("GO_Bone", "#3d352a", "#75654e", "#b59f7e", "#ebd8b5", "#c2ffde", 0.30)
    m_dark = kit.make_toon_mat("GO_DarkBone", "#241e18", "#473c30", "#736350", "#a69279", "#99e6c4", 0.28)
    m_bronze = kit.make_toon_mat("GO_Bronze", "#2e2214", "#5c4324", "#946d3a", "#cca05e", "#ffe0a8", 0.30)
    m_necro = kit.make_toon_mat("GO_NecroGreen", "#106b2e", "#24bf52", "#6bff91", "#e0ffea", "#ffffff", 0.18, emissive_hex="#47ff78")

    arm = kit.create_armature("GoliathBoss", rot_z_deg=-50.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("pelvis", "root", (0, 0, 1.38), (0, 0, 1.78)),
        ("spine", "pelvis", (0, 0, 1.78), (0.18, 0, 3.65)),
        ("head", "spine", (0.28, 0, 3.65), (0.58, 0, 4.48)),
        ("arm_r", "spine", (0.14, -1.24, 3.22), (0.85, -1.36, 1.72)),
        ("arm_l", "spine", (0.14, 1.24, 3.22), (0.68, 1.38, 1.76)),
        ("leg_r", "pelvis", (-0.06, -0.74, 1.38), (0.0, -0.78, 0.06)),
        ("leg_l", "pelvis", (-0.06, 0.74, 1.38), (0.0, 0.78, 0.06)),
    ])

    pelvis = kit.add_beveled_armor_plate("GO_Pelvis", (0.0, 0.0, 1.56), (1.02, 1.48, 0.56), 0.08, mat=m_dark)
    kit.bind_to_bone(pelvis, arm, "pelvis")

    for sgn, bname, side in ((-1.0, "leg_r", "R"), (1.0, "leg_l", "L")):
        y = 0.74 * sgn
        femur = kit.add_lofted_tube(f"GO_Leg{side}", [
            ((-0.06, y, 1.52), 0.28, 0.26),
            ((0.02, y, 0.88), 0.34, 0.32),
            ((0.04, y, 0.26), 0.28, 0.26),
        ], 8, mat=m_bone)
        kit.bind_to_bone(femur, arm, bname)
        knee_cap = kit.add_beveled_armor_plate(f"GO_Knee{side}", (0.28, y, 0.86), (0.34, 0.44, 0.44), 0.05, mat=m_bronze)
        kit.bind_to_bone(knee_cap, arm, bname)
        foot = kit.add_beveled_armor_plate(f"GO_Foot{side}", (0.16, y, 0.16), (0.94, 0.54, 0.32), 0.06, mat=m_dark)
        kit.bind_to_bone(foot, arm, bname)

    # Arched Titan Spine + Huge Ribcage Housing Necrotic Emerald Soul-Heart
    spine_col = kit.add_lofted_tube("GO_Spine", [
        ((-0.08, 0.0, 1.68), 0.38, 0.36),
        ((-0.24, 0.0, 2.55), 0.42, 0.38),
        ((0.12, 0.0, 3.45), 0.46, 0.42),
    ], 10, mat=m_dark)
    kit.bind_to_bone(spine_col, arm, "spine")
    soul_heart = kit.add_dome_or_orb("GO_SoulHeart", (0.34, 0.0, 2.68), (0.38, 0.42, 0.46), 10, 8, mat=m_necro)
    kit.bind_to_bone(soul_heart, arm, "spine")

    for ri, (rz, ry) in enumerate(((2.18, 0.88), (2.60, 1.04), (3.02, 0.98))):
        rib = kit.add_torus_ring(f"GO_RibCage{ri}", (0.12, 0.0, rz), ry, 0.14, (0, 8, 0), 14, 6, mat=m_bone)
        kit.bind_to_bone(rib, arm, "spine")
    for di, (dx, dz) in enumerate(((-0.46, 2.38), (-0.52, 2.95), (-0.32, 3.48))):
        sp = kit.add_spike_or_claw(f"GO_SpineSpike{di}", (dx, 0.0, dz), (-0.52, 0.0, 0.44), 0.14, 6, mat=m_bone)
        kit.bind_to_bone(sp, arm, "spine")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        pauldron = kit.add_beveled_armor_plate(
            f"GO_BonePauldron{sname}", (0.10, 1.18 * sgn, 3.36), (1.08, 0.86, 0.72), 0.08,
            rot_deg=(18 * sgn, 0, 0), taper_top_x=0.72, mat=m_bone
        )
        kit.bind_to_bone(pauldron, arm, "spine")
        sh_horn = kit.add_spike_or_claw(f"GO_ShoulderHorn{sname}", (0.04, 1.32 * sgn, 3.68), (-0.24, 0.36 * sgn, 0.68), 0.14, 6, mat=m_bronze)
        kit.bind_to_bone(sh_horn, arm, "spine")

    # Giant Horned Titan Skull + Glowing Green Sockets + Articulated Jaw
    skull = kit.add_beveled_armor_plate("GO_Skull", (0.48, 0.0, 4.02), (0.86, 0.78, 0.72), 0.08, taper_top_x=0.72, mat=m_bone)
    kit.bind_to_bone(skull, arm, "head")
    jaw = kit.add_beveled_armor_plate("GO_Jaw", (0.64, 0.0, 3.58), (0.64, 0.56, 0.28), 0.05, (0, 12, 0), mat=m_dark)
    kit.bind_to_bone(jaw, arm, "head")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye = kit.add_dome_or_orb(f"GO_Eye{sname}", (0.86, 0.22 * sgn, 4.04), (0.13, 0.10, 0.10), 8, 6, mat=m_necro)
        kit.bind_to_bone(eye, arm, "head")
        horn = kit.add_spike_or_claw(f"GO_SkullHorn{sname}", (0.34, 0.34 * sgn, 4.30), (-0.42, 0.26 * sgn, 0.68), 0.14, 6, mat=m_bone)
        kit.bind_to_bone(horn, arm, "head")

    # RIGHT ARM: Colossal Jagged Rib-Cleaver Greatblade
    arm_r = kit.add_lofted_tube("GO_ArmR", [
        ((0.14, -1.24, 3.18), 0.30, 0.28),
        ((0.52, -1.36, 2.38), 0.24, 0.22),
        ((0.88, -1.36, 1.72), 0.28, 0.26),
    ], 8, mat=m_bone)
    kit.bind_to_bone(arm_r, arm, "arm_r")
    cleaver = kit.add_beveled_armor_plate(
        "GO_RibCleaver", (1.42, -1.36, 2.86), (0.66, 0.14, 2.35), 0.04, (0, 28, 0), taper_top_x=0.35, mat=m_bone
    )
    kit.bind_to_bone(cleaver, arm, "arm_r")
    cleaver_glow = kit.add_beveled_armor_plate(
        "GO_CleaverEdge", (1.66, -1.36, 2.82), (0.16, 0.16, 1.92), 0.02, (0, 28, 0), taper_top_x=0.45, mat=m_necro
    )
    kit.bind_to_bone(cleaver_glow, arm, "arm_r")

    # LEFT ARM: Massive Skeletal Bone Crushing Claw
    arm_l = kit.add_lofted_tube("GO_ArmL", [
        ((0.14, 1.24, 3.18), 0.30, 0.28),
        ((0.46, 1.38, 2.40), 0.26, 0.24),
        ((0.72, 1.38, 1.76), 0.32, 0.30),
    ], 8, mat=m_bone)
    kit.bind_to_bone(arm_l, arm, "arm_l")
    claw_l = kit.add_beveled_armor_plate("GO_PalmL", (0.82, 1.38, 1.66), (0.48, 0.46, 0.42), 0.06, mat=m_dark)
    kit.bind_to_bone(claw_l, arm, "arm_l")
    for ci, cy in enumerate((-0.16, 0.0, 0.16)):
        kn = kit.add_spike_or_claw(f"GO_FingerL_{ci}", (0.98, 1.38 + cy, 1.54), (0.38, 0.0, -0.34), 0.09, 5, mat=m_bone)
        kit.bind_to_bone(kn, arm, "arm_l")

    cleave_fx = kit.add_crescent_arc(
        "GO_CleaverArcFX", radius_outer=1.96, radius_inner=1.20, arc_deg_start=-48, arc_deg_end=76,
        thickness=0.12, center=(1.55, -0.24, 2.45), rot_deg=(12, 16, -6), mat=m_necro
    )
    kit.bind_to_bone(cleave_fx, arm, "root")
    soul_fx = kit.add_torus_ring("GO_SoulRingFX", (1.58, -0.14, 2.68), 0.84, 0.12, (62, 16, -20), 20, 6, mat=m_necro)
    kit.bind_to_bone(soul_fx, arm, "root")

    poses = {}
    poses[1] = {}
    poses[2] = {"spine": {"loc": (0, 0, -0.08)}, "arm_r": {"rot": (0, 6, 0)}, "arm_l": {"rot": (0, 6, 0)}}
    poses[3] = {"spine": {"loc": (0, 0, -0.14)}, "arm_r": {"rot": (0, 10, 0)}, "arm_l": {"rot": (0, 10, 0)}}
    poses[4] = {"spine": {"loc": (0, 0, -0.04)}}

    poses[5] = {"pelvis": {"loc": (0.12, 0, 0.08)}, "leg_r": {"rot": (0, -24, 0)}, "leg_l": {"rot": (0, 22, 0)}, "arm_r": {"rot": (0, 16, 0)}, "arm_l": {"rot": (0, -18, 0)}}
    poses[6] = {"pelvis": {"loc": (0.24, 0, -0.06)}, "spine": {"rot": (0, 8, 0)}}
    poses[7] = {"pelvis": {"loc": (0.14, 0, 0.08)}, "leg_r": {"rot": (0, 22, 0)}, "leg_l": {"rot": (0, -24, 0)}, "arm_r": {"rot": (0, -16, 0)}, "arm_l": {"rot": (0, 18, 0)}}
    poses[8] = {"pelvis": {"loc": (0.04, 0, -0.02)}}

    poses[9] = {"spine": {"rot": (0, -14, -10)}, "arm_r": {"rot": (0, -34, -16)}, "arm_l": {"rot": (0, -18, 10)}}
    poses[10] = {"spine": {"rot": (0, -22, -16)}, "arm_r": {"rot": (0, -54, -22)}, "arm_l": {"rot": (0, -28, 16)}}
    poses[11] = {"spine": {"rot": (0, -26, -20)}, "arm_r": {"rot": (0, -68, -26)}, "arm_l": {"rot": (0, -34, 20)}}
    poses[12] = {"spine": {"rot": (0, -28, -22)}, "arm_r": {"rot": (0, -76, -28)}, "arm_l": {"rot": (0, -38, 22)}}

    poses[13] = {"spine": {"rot": (0, 14, 10)}, "arm_r": {"rot": (0, 32, 12)}}
    poses[14] = {"spine": {"loc": (0.26, 0, -0.10), "rot": (0, 26, 18)}, "arm_r": {"rot": (0, 62, 22)}, "arm_l": {"rot": (0, -16, -12)}}
    poses[15] = {"spine": {"loc": (0.20, 0, -0.06), "rot": (0, 20, 14)}, "arm_r": {"rot": (0, 48, 16)}}
    poses[16] = {"spine": {"loc": (0.08, 0, 0.0), "rot": (0, 8, 4)}, "arm_r": {"rot": (0, 16, 4)}}

    poses[17] = {"spine": {"rot": (0, -16, 0)}, "arm_r": {"rot": (-22, -44, 0)}, "arm_l": {"rot": (22, -44, 0)}}
    poses[18] = {"spine": {"loc": (0, 0, 0.14), "rot": (0, -24, 0)}, "arm_r": {"rot": (-32, -62, 0)}, "arm_l": {"rot": (32, -62, 0)}}
    poses[19] = {"spine": {"loc": (0.06, 0, 0.10), "rot": (0, -20, 0)}, "arm_r": {"rot": (-28, -54, 0)}, "arm_l": {"rot": (28, -54, 0)}}
    poses[20] = {"spine": {"loc": (0, 0, 0.04), "rot": (0, -8, 0)}}

    poses[21] = {"spine": {"loc": (-0.18, 0, 0.04), "rot": (0, -16, -10)}, "head": {"rot": (0, -18, 0)}}
    poses[22] = {"spine": {"loc": (-0.30, 0, -0.04), "rot": (0, -26, -16)}, "head": {"rot": (0, -28, 0)}, "arm_r": {"rot": (22, -26, 0)}, "arm_l": {"rot": (-22, -26, 0)}}
    poses[23] = {"spine": {"loc": (-0.16, 0, -0.02), "rot": (0, -14, -8)}}
    poses[24] = {"spine": {"loc": (-0.06, 0, 0.0), "rot": (0, -4, 0)}}

    poses[25] = {"pelvis": {"loc": (0, 0, -0.35)}, "spine": {"rot": (0, 26, 0)}, "leg_r": {"rot": (0, 28, 0)}, "leg_l": {"rot": (0, 28, 0)}}
    poses[26] = {"pelvis": {"loc": (0, 0, -0.82)}, "spine": {"rot": (0, 48, 0)}, "leg_r": {"rot": (0, 56, 0)}, "leg_l": {"rot": (0, 56, 0)}, "arm_r": {"rot": (0, -28, 0)}, "arm_l": {"rot": (0, -28, 0)}}
    poses[27] = {"pelvis": {"loc": (0, 0, -1.10)}, "spine": {"rot": (0, 62, 0)}, "root": {"scale": (1.02, 0.45, 1.02)}}
    poses[28] = {"root": {"scale": (1.05, 0.24, 1.05), "loc": (0, 0, 0.02)}, "pelvis": {"loc": (0, 0, -1.24)}, "spine": {"rot": (0, 72, 0)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={cleave_fx: [14, 15], soul_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r12")


# ============================================================================
# 5. NÚCLEO QUIMÉRICO (terro_boss_fosso_r13 — Biomechanical Brain Chimera)
# ============================================================================
def build_terro_boss_fosso_r13() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.08, foot_margin_px=6.5)

    m_flesh = kit.make_toon_mat("NQ_Flesh", "#3b0d1b", "#781934", "#bd2d54", "#f26689", "#ffb3c6", 0.32)
    m_brass = kit.make_toon_mat("NQ_Brass", "#36220c", "#6e4516", "#b07325", "#eba949", "#ffe09e", 0.34)
    m_obs = kit.make_toon_mat("NQ_Obsidian", "#14141f", "#29293d", "#484969", "#7678a3", "#b8c4ff", 0.30)
    m_amber = kit.make_toon_mat("NQ_BioAmber", "#8c3208", "#e06a12", "#ffba2e", "#fff4b8", "#ffffff", 0.18, emissive_hex="#ffab24")
    m_cyan = kit.make_toon_mat("NQ_BioCyan", "#0b5e73", "#1ab3d6", "#63f2ff", "#e3fdff", "#ffffff", 0.18, emissive_hex="#47ecff")

    arm = kit.create_armature("NucleoQuimericoBoss", rot_z_deg=-44.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("core", "root", (0, 0, 1.55), (0, 0, 3.25)),
        ("tent_r", "core", (0.20, -1.05, 2.35), (1.35, -1.55, 1.55)),
        ("tent_l", "core", (0.20, 1.05, 2.35), (1.35, 1.55, 1.55)),
        ("legs_r", "root", (0, -0.88, 1.48), (0, -1.42, 0.10)),
        ("legs_l", "root", (0, 0.88, 1.48), (0, 1.42, 0.10)),
        ("nodes", "core", (0, 0, 2.85), (0, 0, 3.75)),
    ])

    # Brass Containment Chassis + 4 Articulated Spider-Mech Legs at Z=0.0
    chassis = kit.add_torus_ring("NQ_ChassisRing", (0.0, 0.0, 1.65), 1.18, 0.24, (0, 0, 0), 20, 8, mat=m_brass)
    kit.bind_to_bone(chassis, arm, "core")
    under_hull = kit.add_dome_or_orb("NQ_UnderHull", (0.0, 0.0, 1.55), (1.08, 1.08, 0.48), 14, 6, mat=m_obs)
    kit.bind_to_bone(under_hull, arm, "core")

    for sgn, bname, side in ((-1.0, "legs_r", "R"), (1.0, "legs_l", "L")):
        for li, lx in enumerate((0.68, -0.68)):
            ly = 0.94 * sgn
            leg = kit.add_lofted_tube(f"NQ_SpiderLeg{side}_{li}", [
                ((lx, ly, 1.55), 0.24, 0.22),
                ((lx * 1.25, ly * 1.58, 1.25), 0.20, 0.18),
                ((lx * 1.32, ly * 1.52, 0.18), 0.18, 0.16),
            ], 8, mat=m_obs)
            kit.bind_to_bone(leg, arm, bname)
            joint = kit.add_dome_or_orb(f"NQ_LegJoint{side}_{li}", (lx * 1.25, ly * 1.58, 1.25), (0.24, 0.24, 0.24), 8, 6, mat=m_brass)
            kit.bind_to_bone(joint, arm, bname)
            foot = kit.add_beveled_armor_plate(f"NQ_ClawFoot{side}_{li}", (lx * 1.35, ly * 1.52, 0.14), (0.44, 0.36, 0.26), 0.04, mat=m_brass)
            kit.bind_to_bone(foot, arm, bname)

    # Massive Pulsing Crimson Visceral Brain-Core Dome + 3 Bio-Optical Amber Eyes
    brain_main = kit.add_dome_or_orb("NQ_BrainMain", (0.0, 0.0, 2.38), (1.06, 1.06, 0.96), 14, 10, mat=m_flesh)
    kit.bind_to_bone(brain_main, arm, "core")
    brain_lobe_r = kit.add_dome_or_orb("NQ_BrainLobeR", (-0.10, -0.58, 2.55), (0.72, 0.54, 0.72), 10, 8, mat=m_flesh)
    kit.bind_to_bone(brain_lobe_r, arm, "core")
    brain_lobe_l = kit.add_dome_or_orb("NQ_BrainLobeL", (-0.10, 0.58, 2.55), (0.72, 0.54, 0.72), 10, 8, mat=m_flesh)
    kit.bind_to_bone(brain_lobe_l, arm, "core")

    eye_center = kit.add_dome_or_orb("NQ_EyeCenter", (0.98, 0.0, 2.35), (0.24, 0.24, 0.24), 10, 8, mat=m_amber)
    kit.bind_to_bone(eye_center, arm, "core")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye_side = kit.add_dome_or_orb(f"NQ_Eye{sname}", (0.88, 0.44 * sgn, 2.68), (0.14, 0.14, 0.14), 8, 6, mat=m_amber)
        kit.bind_to_bone(eye_side, arm, "core")
        conduit = kit.add_lofted_tube(f"NQ_NerveSpire{sname}", [
            ((-0.38, 0.56 * sgn, 2.85), 0.22, 0.22),
            ((-0.68, 0.68 * sgn, 3.72), 0.18, 0.18),
            ((-0.82, 0.74 * sgn, 4.35), 0.20, 0.20),
        ], 8, mat=m_brass)
        kit.bind_to_bone(conduit, arm, "core")
        sp_tip = kit.add_dome_or_orb(f"NQ_SpireGlow{sname}", (-0.82, 0.74 * sgn, 4.38), (0.18, 0.18, 0.20), 8, 6, mat=m_cyan)
        kit.bind_to_bone(sp_tip, arm, "core")

    # Twin Writhing Crimson Tentacle-Pincers
    for sgn, bname, side in ((-1.0, "tent_r", "R"), (1.0, "tent_l", "L")):
        y = 0.96 * sgn
        tent = kit.add_lofted_tube(f"NQ_Tentacle{side}", [
            ((0.18, y, 2.25), 0.28, 0.26),
            ((0.68, y * 1.48, 2.48), 0.24, 0.22),
            ((1.14, y * 1.64, 1.92), 0.20, 0.18),
            ((1.42, y * 1.48, 1.56), 0.22, 0.20),
        ], 10, mat=m_flesh)
        kit.bind_to_bone(tent, arm, bname)
        pincer = kit.add_spike_or_claw(f"NQ_TentClaw{side}", (1.42, y * 1.48, 1.56), (0.46, -0.18 * sgn, -0.14), 0.12, 6, mat=m_brass)
        kit.bind_to_bone(pincer, arm, bname)

    for ni, (nx, ny, nz) in enumerate(((1.45, -0.92, 3.35), (-1.28, -0.98, 3.05), (0.85, 1.42, 3.45))):
        nd = kit.add_dome_or_orb(f"NQ_SynapseNode{ni}", (nx, ny, nz), (0.20, 0.20, 0.20), 8, 6, mat=m_cyan if ni % 2 == 0 else m_amber)
        kit.bind_to_bone(nd, arm, "nodes")

    lash_fx = kit.add_crescent_arc(
        "NQ_LashArcFX", radius_outer=1.94, radius_inner=1.20, arc_deg_start=-46, arc_deg_end=76,
        thickness=0.12, center=(1.42, -0.18, 2.05), rot_deg=(12, 16, -6), mat=m_amber
    )
    kit.bind_to_bone(lash_fx, arm, "root")
    syn_fx = kit.add_torus_ring("NQ_SynapseRingFX", (1.45, -0.08, 2.65), 0.84, 0.12, (62, 18, -22), 20, 6, mat=m_cyan)
    kit.bind_to_bone(syn_fx, arm, "root")

    poses = {}
    poses[1] = {"nodes": {"rot": (0, 0, 0)}}
    poses[2] = {"core": {"loc": (0, 0, -0.08), "scale": (1.05, 0.94, 1.05)}, "nodes": {"rot": (0, 45, 0)}}
    poses[3] = {"core": {"loc": (0, 0, -0.12), "scale": (1.08, 0.90, 1.08)}, "nodes": {"rot": (0, 90, 0)}}
    poses[4] = {"core": {"loc": (0, 0, -0.04)}, "nodes": {"rot": (0, 135, 0)}}

    poses[5] = {"core": {"loc": (0.14, 0, 0.08)}, "legs_r": {"rot": (0, -22, 0)}, "legs_l": {"rot": (0, 22, 0)}, "nodes": {"rot": (0, 60, 0)}}
    poses[6] = {"core": {"loc": (0.24, 0, -0.06)}, "legs_r": {"rot": (0, 18, 0)}, "legs_l": {"rot": (0, -18, 0)}, "nodes": {"rot": (0, 120, 0)}}
    poses[7] = {"core": {"loc": (0.14, 0, 0.08)}, "legs_r": {"rot": (0, -22, 0)}, "legs_l": {"rot": (0, 22, 0)}, "nodes": {"rot": (0, 180, 0)}}
    poses[8] = {"core": {"loc": (0.04, 0, -0.02)}, "nodes": {"rot": (0, 240, 0)}}

    poses[9] = {"core": {"loc": (-0.14, 0, -0.10)}, "tent_r": {"rot": (0, -34, -14)}, "tent_l": {"rot": (0, -34, 14)}, "nodes": {"rot": (0, 75, 0), "scale": (1.16, 1.16, 1.16)}}
    poses[10] = {"core": {"loc": (-0.22, 0, -0.18)}, "tent_r": {"rot": (0, -54, -20)}, "tent_l": {"rot": (0, -54, 20)}, "nodes": {"rot": (0, 150, 0), "scale": (1.26, 1.26, 1.26)}}
    poses[11] = {"core": {"loc": (-0.26, 0, -0.22)}, "tent_r": {"rot": (0, -66, -24)}, "tent_l": {"rot": (0, -66, 24)}, "nodes": {"rot": (0, 225, 0), "scale": (1.32, 1.32, 1.32)}}
    poses[12] = {"core": {"loc": (-0.28, 0, -0.24)}, "tent_r": {"rot": (0, -72, -26)}, "tent_l": {"rot": (0, -72, 26)}, "nodes": {"rot": (0, 300, 0), "scale": (1.36, 1.36, 1.36)}}

    poses[13] = {"core": {"loc": (0.18, 0, 0.06), "rot": (0, 10, 0)}, "tent_r": {"rot": (0, 28, 12)}, "tent_l": {"rot": (0, 24, -12)}}
    poses[14] = {"core": {"loc": (0.36, 0, -0.08), "rot": (0, 20, 0)}, "tent_r": {"rot": (0, 56, 22)}, "tent_l": {"rot": (0, 52, -22)}}
    poses[15] = {"core": {"loc": (0.28, 0, -0.04), "rot": (0, 14, 0)}, "tent_r": {"rot": (0, 44, 16)}, "tent_l": {"rot": (0, 40, -16)}}
    poses[16] = {"core": {"loc": (0.10, 0, 0.0)}}

    poses[17] = {"core": {"loc": (0, 0, 0.14)}, "tent_r": {"rot": (-24, -38, 0)}, "tent_l": {"rot": (24, -38, 0)}, "nodes": {"rot": (0, 80, 0)}}
    poses[18] = {"core": {"loc": (0.06, 0, 0.22)}, "tent_r": {"rot": (-34, -52, 0)}, "tent_l": {"rot": (34, -52, 0)}, "nodes": {"rot": (0, 175, 0), "scale": (1.30, 1.30, 1.30)}}
    poses[19] = {"core": {"loc": (0.10, 0, 0.20)}, "tent_r": {"rot": (-30, -48, 0)}, "tent_l": {"rot": (30, -48, 0)}, "nodes": {"rot": (0, 270, 0), "scale": (1.34, 1.34, 1.34)}}
    poses[20] = {"core": {"loc": (0.04, 0, 0.08)}, "nodes": {"rot": (0, 330, 0)}}

    poses[21] = {"core": {"loc": (-0.20, 0, 0.04), "rot": (0, -14, -10)}}
    poses[22] = {"core": {"loc": (-0.34, 0, -0.04), "rot": (0, -24, -16)}}
    poses[23] = {"core": {"loc": (-0.18, 0, -0.02), "rot": (0, -12, -8)}}
    poses[24] = {"core": {"loc": (-0.06, 0, 0.0), "rot": (0, -4, 0)}}

    poses[25] = {"core": {"loc": (0, 0, -0.35), "rot": (0, 16, 0)}, "legs_r": {"rot": (-22, 0, 0)}, "legs_l": {"rot": (22, 0, 0)}}
    poses[26] = {"core": {"loc": (0, 0, -0.78), "rot": (0, 28, 0)}, "legs_r": {"rot": (-44, 0, 0)}, "legs_l": {"rot": (44, 0, 0)}, "nodes": {"scale": (0.5, 0.5, 0.5)}}
    poses[27] = {"core": {"loc": (0, 0, -1.08), "rot": (0, 36, 0)}, "root": {"scale": (1.04, 0.42, 1.04)}, "nodes": {"scale": (0.15, 0.15, 0.15)}}
    poses[28] = {"root": {"scale": (1.05, 0.24, 1.05), "loc": (0, 0, 0.02)}, "core": {"loc": (0, 0, -1.22)}, "nodes": {"scale": (0.02, 0.02, 0.02)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={lash_fx: [14, 15], syn_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r13")


def main() -> None:
    build_terro_boss_fosso_r09()
    build_terro_boss_fosso_r10()
    build_terro_boss_fosso_r11()
    build_terro_boss_fosso_r12()
    build_terro_boss_fosso_r13()


if __name__ == "__main__":
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        targets = set(sys.argv[idx + 1:])
        if "terro_boss_fosso_r09" in targets:
            build_terro_boss_fosso_r09()
        if "terro_boss_fosso_r10" in targets:
            build_terro_boss_fosso_r10()
        if "terro_boss_fosso_r11" in targets:
            build_terro_boss_fosso_r11()
        if "terro_boss_fosso_r12" in targets:
            build_terro_boss_fosso_r12()
        if "terro_boss_fosso_r13" in targets:
            build_terro_boss_fosso_r13()
    else:
        main()
