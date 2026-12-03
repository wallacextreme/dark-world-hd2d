"""Build ETAPA 2 — Batch 1 (5 remaining Campaign creatures) in Blender 5.3.

1. arqueiro_imperial (64x64, biped_humanoid)
2. sentinela_magitek (64x64, biped_humanoid)
3. mago_sombrio      (64x64, biped_humanoid)
4. automato_bronze   (64x64, colossus_mech)
5. lobo_magitek      (64x64, quadruped_beast)

Run:
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --gpu-backend opengl \
      --python "tools/enemy_art_workbench/build_batch1_campaign.py"
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2d_rig_kit as kit


# ============================================================================
# 1. ARQUEIRO IMPERIAL (64x64 — Emerald Hooded Ranger + Quiver + Warbow)
# ============================================================================
def build_arqueiro_imperial() -> None:
    kit.open_studio_template(is_boss=False, x_offset=0.16, foot_margin_px=4.5)

    m_cloak = kit.make_toon_mat("AI_EmeraldCloak", "#112422", "#1e4a38", "#318050", "#6ec77c", "#a3f0b0", 0.45)
    m_leather = kit.make_toon_mat("AI_Leather", "#26161c", "#4d2b26", "#804c36", "#bd835b", "#e6b894", 0.35)
    m_slate = kit.make_toon_mat("AI_DarkSlate", "#181a2b", "#2d324d", "#4c5475", "#828db0", "#9db4e0", 0.35)
    m_wood = kit.make_toon_mat("AI_BowWood", "#2e1918", "#5e3422", "#995c34", "#d99d5b", "#ffe0a3", 0.40)
    m_skin = kit.make_toon_mat("AI_FaceShadow", "#291c2b", "#4f3745", "#805c64", "#b58b8e", "#d4b0b0", 0.25)
    m_gold = kit.make_toon_mat("AI_BrassTrim", "#38221b", "#6e4728", "#b88238", "#f2cf72", "#ffe8a6", 0.45)
    m_glow = kit.make_toon_mat("AI_ArrowGlow", "#146e38", "#2eb85c", "#70ff88", "#eaffcf", "#ffffff", 0.25, emissive_hex="#68ff84")
    m_optic = kit.make_toon_mat("AI_OpticGlow", "#8f3200", "#d66c00", "#ffad26", "#fff099", "#ffffff", 0.20, emissive_hex="#ffb833")

    arm = kit.create_armature("ArqueiroImperial", rot_z_deg=-56.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.35)),
        ("pelvis", "root", (0, 0, 0.86), (0, 0, 1.04)),
        ("chest", "pelvis", (0, 0, 1.04), (0, 0, 1.60)),
        ("head", "chest", (0, 0, 1.62), (0, 0, 2.12)),
        ("cape", "chest", (-0.22, 0.06, 1.54), (-0.54, 0.20, 0.60)),
        ("arm_l", "chest", (0.04, 0.30, 1.48), (0.48, 0.26, 1.32)),   # Bow hand (+Y hero-facing)
        ("arm_r", "chest", (0.04, -0.30, 1.48), (0.30, -0.36, 1.24)), # Draw hand (-Y foreground)
        ("leg_r", "pelvis", (0.02, -0.17, 0.85), (0.06, -0.18, 0.04)),
        ("leg_l", "pelvis", (-0.04, 0.17, 0.85), (-0.04, 0.18, 0.04)),
    ])

    pelvis = kit.add_beveled_armor_plate("AI_Pelvis", (0.0, 0.0, 0.94), (0.44, 0.44, 0.24), 0.04, mat=m_slate)
    kit.bind_to_bone(pelvis, arm, "pelvis")
    belt = kit.add_beveled_armor_plate("AI_Belt", (0.02, -0.02, 1.04), (0.48, 0.46, 0.09), 0.02, mat=m_gold)
    kit.bind_to_bone(belt, arm, "pelvis")
    skirt = kit.add_beveled_armor_plate("AI_TunicSkirt", (0.08, -0.04, 0.78), (0.42, 0.44, 0.24), 0.04, taper_top_x=0.86, mat=m_cloak)
    kit.bind_to_bone(skirt, arm, "pelvis")

    jerkin = kit.add_beveled_armor_plate("AI_Jerkin", (0.02, -0.02, 1.34), (0.48, 0.50, 0.50), 0.05, taper_top_x=1.08, mat=m_leather)
    kit.bind_to_bone(jerkin, arm, "chest")
    mantle = kit.add_beveled_armor_plate("AI_Mantle", (0.0, 0.0, 1.54), (0.56, 0.62, 0.20), 0.05, taper_top_x=0.86, mat=m_cloak)
    kit.bind_to_bone(mantle, arm, "chest")
    quiver = kit.add_lofted_tube("AI_Quiver", [
        ((-0.24, -0.16, 1.12), 0.09, 0.09),
        ((-0.34, 0.06, 1.72), 0.11, 0.11),
    ], 8, mat=m_leather)
    kit.bind_to_bone(quiver, arm, "chest")
    for fi, dy in enumerate((-0.05, 0.0, 0.05)):
        fletch = kit.add_spike_or_claw(f"AI_Fletch{fi}", (-0.34, 0.06 + dy, 1.72), (-0.08, dy * 0.6, 0.22), 0.04, 6, mat=m_gold)
        kit.bind_to_bone(fletch, arm, "chest")

    hood = kit.add_lofted_tube("AI_Hood", [
        ((-0.08, 0.0, 1.62), 0.30, 0.30),
        ((0.02, 0.0, 1.92), 0.34, 0.32),
        ((-0.18, 0.04, 2.18), 0.20, 0.18),
        ((-0.44, 0.08, 2.10), 0.05, 0.05),
    ], 10, mat=m_cloak)
    kit.bind_to_bone(hood, arm, "head")
    face = kit.add_dome_or_orb("AI_Face", (0.12, -0.06, 1.88), (0.19, 0.18, 0.19), 10, 6, mat=m_skin)
    kit.bind_to_bone(face, arm, "head")
    optic = kit.add_dome_or_orb("AI_Optic", (0.25, -0.14, 1.91), (0.065, 0.055, 0.05), 8, 6, mat=m_optic)
    kit.bind_to_bone(optic, arm, "head")

    cape = kit.add_cape_or_cloth("AI_Cape", [
        [(-0.18, -0.16, 1.54), (-0.22, 0.04, 1.56), (-0.18, 0.24, 1.54)],
        [(-0.38, -0.18, 1.12), (-0.44, 0.06, 1.14), (-0.38, 0.30, 1.10)],
        [(-0.58, -0.16, 0.62), (-0.66, 0.08, 0.60), (-0.58, 0.36, 0.64)],
        [(-0.70, -0.12, 0.24), (-0.82, 0.10, 0.18), (-0.70, 0.40, 0.26)],
    ], thickness=0.05, mat=m_cloak)
    kit.bind_to_bone(cape, arm, "cape")

    arm_l = kit.add_lofted_tube("AI_ArmL", [((0.04, 0.30, 1.48), 0.10, 0.10), ((0.54, 0.28, 1.38), 0.095, 0.095)], 8, mat=m_cloak)
    kit.bind_to_bone(arm_l, arm, "arm_l")
    bow = kit.add_crescent_arc(
        "AI_Warbow", radius_outer=0.62, radius_inner=0.47, arc_deg_start=-78, arc_deg_end=78,
        thickness=0.065, center=(0.00, 0.28, 1.38), rot_deg=(0, 0, -6), mat=m_wood
    )
    kit.bind_to_bone(bow, arm, "arm_l")
    bow_grip = kit.add_beveled_armor_plate("AI_BowGrip", (0.54, 0.28, 1.38), (0.14, 0.12, 0.20), 0.02, mat=m_gold)
    kit.bind_to_bone(bow_grip, arm, "arm_l")

    arm_r = kit.add_lofted_tube("AI_ArmR", [((0.04, -0.30, 1.48), 0.10, 0.10), ((0.26, -0.36, 1.26), 0.09, 0.09)], 8, mat=m_leather)
    kit.bind_to_bone(arm_r, arm, "arm_r")
    bracer = kit.add_beveled_armor_plate("AI_BracerR", (0.26, -0.36, 1.28), (0.14, 0.14, 0.18), 0.02, mat=m_gold)
    kit.bind_to_bone(bracer, arm, "arm_r")

    for side, sgn, bname in (("R", -1.0, "leg_r"), ("L", 1.0, "leg_l")):
        y = 0.17 * sgn
        xs = 0.05 if side == "R" else -0.05
        leg = kit.add_lofted_tube(f"AI_Leg{side}", [((xs, y, 0.85), 0.12, 0.12), ((xs + 0.03, y, 0.12), 0.11, 0.11)], 8, mat=m_slate)
        kit.bind_to_bone(leg, arm, bname)
        boot = kit.add_beveled_armor_plate(f"AI_Boot{side}", (xs + 0.08, y, 0.12), (0.28, 0.20, 0.24), 0.04, taper_top_x=0.82, mat=m_leather)
        kit.bind_to_bone(boot, arm, bname)

    arrow_fx = kit.add_spike_or_claw("AI_ArrowFX", (0.28, 0.16, 1.38), (0.78, 0.04, 0.04), 0.065, 6, mat=m_glow)
    kit.bind_to_bone(arrow_fx, arm, "arm_l")
    streak_fx = kit.add_crescent_arc(
        "AI_StreakFX", radius_outer=0.80, radius_inner=0.52, arc_deg_start=-30, arc_deg_end=35,
        thickness=0.06, center=(0.45, 0.18, 1.38), rot_deg=(0, 0, -10), mat=m_glow
    )
    kit.bind_to_bone(streak_fx, arm, "root")
    volley_fx = kit.add_torus_ring("AI_VolleyFX", (0.70, 0.18, 1.62), 0.30, 0.055, (62, 16, -22), 16, 6, mat=m_glow)
    kit.bind_to_bone(volley_fx, arm, "root")

    poses = {}
    poses[1] = {}
    poses[2] = {"pelvis": {"loc": (0, 0, -0.04)}, "chest": {"rot": (0, 4, 0)}, "cape": {"rot": (0, -6, 4)}}
    poses[3] = {"pelvis": {"loc": (0, 0, -0.06)}, "chest": {"rot": (0, 6, 0)}, "cape": {"rot": (0, -10, -4)}, "arm_l": {"rot": (0, -5, 0)}}
    poses[4] = {"pelvis": {"loc": (0, 0, -0.02)}, "chest": {"rot": (0, 2, 0)}, "cape": {"rot": (0, -3, 2)}}

    poses[5] = {"pelvis": {"loc": (0.05, 0, 0.04)}, "chest": {"rot": (0, 12, 0)}, "leg_r": {"rot": (0, -30, 0)}, "leg_l": {"rot": (0, 26, 0)}, "cape": {"rot": (0, -16, 0)}}
    poses[6] = {"pelvis": {"loc": (0.10, 0, -0.04)}, "chest": {"rot": (0, 16, 0)}, "leg_r": {"rot": (0, -10, 0)}, "leg_l": {"rot": (0, 10, 0)}, "cape": {"rot": (0, -22, 4)}}
    poses[7] = {"pelvis": {"loc": (0.05, 0, 0.04)}, "chest": {"rot": (0, 12, 0)}, "leg_r": {"rot": (0, 26, 0)}, "leg_l": {"rot": (0, -30, 0)}, "cape": {"rot": (0, -16, -4)}}
    poses[8] = {"pelvis": {"loc": (0.02, 0, -0.03)}, "chest": {"rot": (0, 8, 0)}, "cape": {"rot": (0, -10, 0)}}

    poses[9] = {"chest": {"rot": (0, -6, 12)}, "arm_l": {"rot": (0, -14, -8)}, "arm_r": {"rot": (0, -24, 15)}}
    poses[10] = {"pelvis": {"loc": (-0.06, 0, -0.06)}, "chest": {"rot": (0, -10, 18)}, "arm_l": {"rot": (0, -18, -14)}, "arm_r": {"rot": (0, -45, 25)}}
    poses[11] = {"pelvis": {"loc": (-0.10, 0, -0.08)}, "chest": {"rot": (0, -14, 22)}, "arm_l": {"rot": (0, -20, -16)}, "arm_r": {"rot": (0, -62, 32)}, "cape": {"rot": (0, -18, 0)}}
    poses[12] = {"pelvis": {"loc": (-0.12, 0, -0.08)}, "chest": {"rot": (0, -16, 24)}, "arm_l": {"rot": (0, -22, -18)}, "arm_r": {"rot": (0, -70, 35)}, "cape": {"rot": (0, -22, 4)}}

    poses[13] = {"pelvis": {"loc": (0.06, 0, -0.04)}, "chest": {"rot": (0, 6, 16)}, "arm_l": {"rot": (0, -18, -10)}, "arm_r": {"rot": (0, -65, 28)}}
    poses[14] = {"pelvis": {"loc": (0.14, 0, -0.04)}, "chest": {"rot": (0, 14, 10)}, "arm_l": {"rot": (0, -28, -4)}, "arm_r": {"rot": (-18, -82, 45)}, "cape": {"rot": (0, -24, 0)}}
    poses[15] = {"pelvis": {"loc": (0.10, 0, -0.02)}, "chest": {"rot": (0, 10, 8)}, "arm_l": {"rot": (0, -22, -4)}, "arm_r": {"rot": (-14, -68, 35)}, "cape": {"rot": (0, -16, 4)}}
    poses[16] = {"pelvis": {"loc": (0.04, 0, 0.0)}, "chest": {"rot": (0, 4, 4)}, "arm_l": {"rot": (0, -8, 0)}}

    poses[17] = {"chest": {"rot": (0, -16, 12)}, "arm_l": {"rot": (0, -42, -10)}, "arm_r": {"rot": (0, -40, 18)}}
    poses[18] = {"pelvis": {"loc": (-0.06, 0, 0.04)}, "chest": {"rot": (0, -24, 16)}, "arm_l": {"rot": (0, -56, -12)}, "arm_r": {"rot": (0, -70, 30)}, "cape": {"rot": (0, -18, 0)}}
    poses[19] = {"pelvis": {"loc": (0.04, 0, 0.06)}, "chest": {"rot": (0, -20, 12)}, "arm_l": {"rot": (0, -58, -10)}, "arm_r": {"rot": (-22, -85, 42)}, "cape": {"rot": (0, -24, 4)}}
    poses[20] = {"chest": {"rot": (0, -10, 6)}, "arm_l": {"rot": (0, -28, 0)}}

    poses[21] = {"pelvis": {"loc": (-0.16, 0, 0.04)}, "chest": {"rot": (0, -24, -12)}, "head": {"rot": (0, -18, 0)}, "cape": {"rot": (0, 18, 0)}}
    poses[22] = {"pelvis": {"loc": (-0.26, 0, 0.0)}, "chest": {"rot": (0, -34, -18)}, "head": {"rot": (0, -26, 0)}, "arm_l": {"rot": (24, -30, 28)}, "arm_r": {"rot": (-28, -42, 0)}, "cape": {"rot": (0, 28, 0)}}
    poses[23] = {"pelvis": {"loc": (-0.16, 0, -0.04)}, "chest": {"rot": (0, -20, -10)}, "cape": {"rot": (0, 12, 0)}}
    poses[24] = {"pelvis": {"loc": (-0.06, 0, 0.0)}, "chest": {"rot": (0, -8, 0)}}

    poses[25] = {"pelvis": {"loc": (-0.08, 0, -0.14)}, "chest": {"rot": (0, 22, 0)}, "leg_r": {"rot": (0, 26, 0)}, "leg_l": {"rot": (0, 20, 0)}}
    poses[26] = {"pelvis": {"loc": (-0.18, 0, -0.44)}, "chest": {"rot": (0, 44, 0)}, "leg_r": {"rot": (0, 62, 0)}, "leg_l": {"rot": (0, 56, 0)}}
    poses[27] = {"pelvis": {"loc": (-0.26, 0, -0.76), "rot": (0, 74, 0)}, "chest": {"rot": (0, 14, 0)}}
    poses[28] = {"root": {"scale": (0.84, 0.84, 0.18), "loc": (-0.28, 0, -0.02)}, "pelvis": {"loc": (-0.28, 0, -0.80), "rot": (0, 82, 0)}}

    kit.set_constant_keyframes(
        arm,
        poses,
        object_visibility={arrow_fx: [10, 11, 12, 13, 18], streak_fx: [14, 15], volley_fx: [18, 19, 20]},
    )
    kit.save_and_export("arqueiro_imperial")


# ============================================================================
# 2. SENTINELA MAGITEK (64x64 — Heavy Obsidian-Indigo Tower Shield + Plasma Lance)
# ============================================================================
def build_sentinela_magitek() -> None:
    kit.open_studio_template(is_boss=False, x_offset=0.16, foot_margin_px=4.5)

    m_armor = kit.make_toon_mat("SM_MagitekPlate", "#191730", "#302d5c", "#545494", "#9ca6de", "#b5d6ff", 0.50)
    m_dark = kit.make_toon_mat("SM_ObsidianIron", "#121224", "#21213d", "#393c61", "#687099", "#829fd6", 0.35)
    m_gold = kit.make_toon_mat("SM_RoyalGold", "#38241d", "#734c29", "#c28c3a", "#fae07a", "#fff2bd", 0.48)
    m_cloth = kit.make_toon_mat("SM_IndigoTabard", "#1e1038", "#3d1e6e", "#6a36b0", "#a773eb", "#cfa6ff", 0.40)
    m_cyan = kit.make_toon_mat("SM_PlasmaCyan", "#00698f", "#00b4d8", "#48f4ff", "#e8ffff", "#ffffff", 0.25, emissive_hex="#4af4ff")

    arm = kit.create_armature("SentinelaMagitek", rot_z_deg=-56.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.35)),
        ("pelvis", "root", (0, 0, 0.90), (0, 0, 1.08)),
        ("chest", "pelvis", (0, 0, 1.08), (0, 0, 1.70)),
        ("head", "chest", (0, 0, 1.72), (0, 0, 2.22)),
        ("arm_r", "chest", (0.04, -0.40, 1.58), (0.38, -0.46, 1.06)),
        ("weapon", "arm_r", (0.40, -0.46, 1.04), (1.02, -0.46, 1.82)),
        ("arm_l", "chest", (0.04, 0.40, 1.58), (0.34, 0.42, 1.12)),
        ("leg_r", "pelvis", (0.02, -0.20, 0.88), (0.06, -0.22, 0.04)),
        ("leg_l", "pelvis", (-0.04, 0.20, 0.88), (-0.04, 0.22, 0.04)),
    ])

    pelvis = kit.add_beveled_armor_plate("SM_Pelvis", (0.0, 0.0, 0.96), (0.56, 0.56, 0.28), 0.05, mat=m_dark)
    kit.bind_to_bone(pelvis, arm, "pelvis")
    tabard = kit.add_beveled_armor_plate("SM_Tabard", (0.24, -0.06, 0.72), (0.16, 0.32, 0.52), 0.03, (0, -8, 0), taper_top_y=0.82, mat=m_cloth)
    kit.bind_to_bone(tabard, arm, "pelvis")

    cuirass = kit.add_beveled_armor_plate("SM_Cuirass", (0.02, 0.0, 1.40), (0.64, 0.68, 0.60), 0.07, taper_top_x=1.18, taper_top_y=1.14, mat=m_armor)
    kit.bind_to_bone(cuirass, arm, "chest")
    chest_core = kit.add_beveled_armor_plate("SM_ChestCore", (0.36, -0.04, 1.42), (0.12, 0.22, 0.24), 0.02, mat=m_cyan)
    kit.bind_to_bone(chest_core, arm, "chest")
    pack = kit.add_beveled_armor_plate("SM_BackPack", (-0.36, 0.04, 1.48), (0.32, 0.46, 0.50), 0.05, mat=m_dark)
    kit.bind_to_bone(pack, arm, "chest")
    pack_cell = kit.add_dome_or_orb("SM_PackCell", (-0.42, 0.04, 1.76), (0.12, 0.16, 0.12), 8, 6, mat=m_cyan)
    kit.bind_to_bone(pack_cell, arm, "chest")

    helm = kit.add_beveled_armor_plate("SM_Helm", (0.04, 0.0, 1.94), (0.48, 0.46, 0.44), 0.08, taper_top_x=0.85, mat=m_armor)
    kit.bind_to_bone(helm, arm, "head")
    visor = kit.add_beveled_armor_plate("SM_Visor", (0.28, -0.04, 1.94), (0.12, 0.34, 0.09), 0.02, mat=m_cyan)
    kit.bind_to_bone(visor, arm, "head")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        horn = kit.add_spike_or_claw(f"SM_Horn{sname}", (0.04, 0.18 * sgn, 2.12), (-0.18, 0.20 * sgn, 0.36), 0.065, 6, mat=m_gold)
        kit.bind_to_bone(horn, arm, "head")

    paul_r = kit.add_beveled_armor_plate("SM_PauldronR", (0.02, -0.44, 1.62), (0.44, 0.36, 0.34), 0.06, (-14, 0, 0), mat=m_gold)
    kit.bind_to_bone(paul_r, arm, "arm_r")
    arm_r = kit.add_lofted_tube("SM_ArmR", [((0.04, -0.40, 1.54), 0.13, 0.13), ((0.38, -0.46, 1.06), 0.12, 0.12)], 8, mat=m_dark)
    kit.bind_to_bone(arm_r, arm, "arm_r")

    shaft = kit.add_lofted_tube("SM_LanceShaft", [((-0.24, -0.46, 0.36), 0.05, 0.05), ((0.98, -0.44, 1.84), 0.055, 0.055)], 8, mat=m_dark)
    kit.bind_to_bone(shaft, arm, "weapon")
    emitter = kit.add_beveled_armor_plate("SM_LanceEmitter", (0.98, -0.44, 1.84), (0.20, 0.18, 0.22), 0.03, (0, 40, 0), mat=m_gold)
    kit.bind_to_bone(emitter, arm, "weapon")
    prong_u = kit.add_spike_or_claw("SM_ProngUp", (1.04, -0.44, 1.94), (0.36, 0.0, 0.40), 0.075, 6, mat=m_cyan)
    kit.bind_to_bone(prong_u, arm, "weapon")
    prong_d = kit.add_spike_or_claw("SM_ProngDn", (1.06, -0.44, 1.76), (0.32, 0.0, 0.14), 0.06, 6, mat=m_armor)
    kit.bind_to_bone(prong_d, arm, "weapon")

    paul_l = kit.add_beveled_armor_plate("SM_PauldronL", (0.02, 0.44, 1.62), (0.44, 0.36, 0.34), 0.06, (14, 0, 0), mat=m_armor)
    kit.bind_to_bone(paul_l, arm, "arm_l")
    arm_l = kit.add_lofted_tube("SM_ArmL", [((0.04, 0.40, 1.54), 0.13, 0.13), ((0.32, 0.40, 1.12), 0.12, 0.12)], 8, mat=m_dark)
    kit.bind_to_bone(arm_l, arm, "arm_l")
    tower = kit.add_beveled_armor_plate("SM_TowerShield", (0.38, 0.36, 1.12), (0.18, 0.56, 1.06), 0.05, (0, 8, -22), taper_top_y=1.12, mat=m_armor)
    kit.bind_to_bone(tower, arm, "arm_l")
    tower_trim = kit.add_beveled_armor_plate("SM_ShieldTrim", (0.45, 0.32, 1.14), (0.10, 0.36, 0.82), 0.03, (0, 8, -22), mat=m_gold)
    kit.bind_to_bone(tower_trim, arm, "arm_l")
    tower_glow = kit.add_beveled_armor_plate("SM_ShieldGlow", (0.50, 0.30, 1.16), (0.08, 0.18, 0.48), 0.02, (0, 8, -22), mat=m_cyan)
    kit.bind_to_bone(tower_glow, arm, "arm_l")

    for side, sgn, bname in (("R", -1.0, "leg_r"), ("L", 1.0, "leg_l")):
        y = 0.20 * sgn
        xs = 0.05 if side == "R" else -0.05
        leg = kit.add_lofted_tube(f"SM_Leg{side}", [((xs, y, 0.88), 0.15, 0.15), ((xs + 0.03, y, 0.14), 0.14, 0.14)], 8, mat=m_dark)
        kit.bind_to_bone(leg, arm, bname)
        boot = kit.add_beveled_armor_plate(f"SM_Boot{side}", (xs + 0.08, y, 0.12), (0.32, 0.24, 0.24), 0.04, taper_top_x=0.84, mat=m_armor)
        kit.bind_to_bone(boot, arm, bname)

    slash_fx = kit.add_crescent_arc(
        "SM_PlasmaArc", radius_outer=0.86, radius_inner=0.50, arc_deg_start=-46, arc_deg_end=82,
        thickness=0.06, center=(0.36, -0.18, 1.32), rot_deg=(12, 22, -10), mat=m_cyan
    )
    kit.bind_to_bone(slash_fx, arm, "root")
    shield_fx = kit.add_torus_ring("SM_BarrierFX", (0.82, -0.10, 1.36), 0.34, 0.06, (72, 12, -20), 16, 6, mat=m_cyan)
    kit.bind_to_bone(shield_fx, arm, "root")

    poses = {}
    poses[1] = {}
    poses[2] = {"pelvis": {"loc": (0, 0, -0.04)}, "chest": {"rot": (0, 3, 0)}, "weapon": {"rot": (0, 4, 0)}}
    poses[3] = {"pelvis": {"loc": (0, 0, -0.06)}, "chest": {"rot": (0, 5, 0)}, "weapon": {"rot": (0, 7, 0)}}
    poses[4] = {"pelvis": {"loc": (0, 0, -0.02)}, "chest": {"rot": (0, 2, 0)}}

    poses[5] = {"pelvis": {"loc": (0.05, 0, 0.04)}, "chest": {"rot": (0, 8, 0)}, "leg_r": {"rot": (0, -24, 0)}, "leg_l": {"rot": (0, 22, 0)}}
    poses[6] = {"pelvis": {"loc": (0.08, 0, -0.04)}, "chest": {"rot": (0, 12, 0)}, "leg_r": {"rot": (0, -8, 0)}, "leg_l": {"rot": (0, 8, 0)}}
    poses[7] = {"pelvis": {"loc": (0.05, 0, 0.04)}, "chest": {"rot": (0, 8, 0)}, "leg_r": {"rot": (0, 22, 0)}, "leg_l": {"rot": (0, -24, 0)}}
    poses[8] = {"pelvis": {"loc": (0.02, 0, -0.03)}, "chest": {"rot": (0, 4, 0)}}

    poses[9] = {"chest": {"rot": (0, -10, -8)}, "arm_r": {"rot": (0, -40, 0)}, "weapon": {"rot": (0, -22, 0)}, "arm_l": {"rot": (0, 14, 24)}}
    poses[10] = {"pelvis": {"loc": (-0.08, 0, -0.08)}, "chest": {"rot": (0, -16, -14)}, "arm_r": {"rot": (-10, -68, 0)}, "weapon": {"rot": (0, -32, 0)}, "arm_l": {"rot": (0, 20, 32)}}
    poses[11] = {"pelvis": {"loc": (-0.12, 0, -0.10)}, "chest": {"rot": (0, -22, -18)}, "arm_r": {"rot": (-16, -88, 0)}, "weapon": {"rot": (0, -38, 0)}, "arm_l": {"rot": (0, 24, 38)}}
    poses[12] = {"pelvis": {"loc": (-0.14, 0, -0.10)}, "chest": {"rot": (0, -24, -20)}, "arm_r": {"rot": (-18, -96, 0)}, "weapon": {"rot": (0, -40, 0)}, "arm_l": {"rot": (0, 26, 40)}}

    poses[13] = {"pelvis": {"loc": (0.14, 0, -0.04)}, "chest": {"rot": (0, 14, 10)}, "arm_r": {"rot": (0, 24, 10)}, "weapon": {"rot": (0, 30, 0)}}
    poses[14] = {"pelvis": {"loc": (0.26, 0, -0.08)}, "chest": {"rot": (0, 26, 20)}, "leg_r": {"rot": (0, -28, 0)}, "leg_l": {"rot": (0, 28, 0)}, "arm_r": {"rot": (12, 62, 16)}, "weapon": {"rot": (0, 54, 0)}}
    poses[15] = {"pelvis": {"loc": (0.22, 0, -0.06)}, "chest": {"rot": (0, 22, 16)}, "arm_r": {"rot": (10, 52, 12)}, "weapon": {"rot": (0, 46, 0)}}
    poses[16] = {"pelvis": {"loc": (0.08, 0, -0.02)}, "chest": {"rot": (0, 8, 4)}, "arm_r": {"rot": (0, 14, 0)}}

    poses[17] = {"chest": {"rot": (0, -6, 12)}, "arm_l": {"rot": (0, -26, -24)}, "arm_r": {"rot": (0, 18, 0)}}
    poses[18] = {"pelvis": {"loc": (0.12, 0, -0.06)}, "chest": {"rot": (0, 14, 18)}, "arm_l": {"rot": (0, -42, -32)}, "arm_r": {"rot": (0, 44, 0)}, "weapon": {"rot": (0, 52, 0)}}
    poses[19] = {"pelvis": {"loc": (0.16, 0, -0.06)}, "chest": {"rot": (0, 18, 20)}, "arm_l": {"rot": (0, -48, -36)}, "arm_r": {"rot": (0, 48, 0)}, "weapon": {"rot": (0, 58, 0)}}
    poses[20] = {"pelvis": {"loc": (0.06, 0, -0.02)}, "chest": {"rot": (0, 8, 8)}, "arm_l": {"rot": (0, -20, -14)}}

    poses[21] = {"pelvis": {"loc": (-0.14, 0, 0.04)}, "chest": {"rot": (0, -22, -10)}, "head": {"rot": (0, -18, 0)}}
    poses[22] = {"pelvis": {"loc": (-0.24, 0, 0.0)}, "chest": {"rot": (0, -32, -16)}, "head": {"rot": (0, -26, 0)}, "arm_r": {"rot": (-30, -45, 0)}, "arm_l": {"rot": (26, -32, 34)}}
    poses[23] = {"pelvis": {"loc": (-0.14, 0, -0.04)}, "chest": {"rot": (0, -18, -8)}}
    poses[24] = {"pelvis": {"loc": (-0.06, 0, 0.0)}, "chest": {"rot": (0, -6, 0)}}

    poses[25] = {"pelvis": {"loc": (-0.08, 0, -0.14)}, "chest": {"rot": (0, 22, 0)}, "leg_r": {"rot": (0, 24, 0)}, "leg_l": {"rot": (0, 20, 0)}}
    poses[26] = {"pelvis": {"loc": (-0.20, 0, -0.45)}, "chest": {"rot": (0, 42, 0)}, "leg_r": {"rot": (0, 62, 0)}, "leg_l": {"rot": (0, 58, 0)}}
    poses[27] = {"pelvis": {"loc": (-0.28, 0, -0.78), "rot": (0, 74, 0)}, "chest": {"rot": (0, 14, 0)}}
    poses[28] = {"root": {"scale": (0.85, 0.85, 0.18), "loc": (-0.30, 0, -0.02)}, "pelvis": {"loc": (-0.30, 0, -0.82), "rot": (0, 82, 0)}}

    kit.set_constant_keyframes(
        arm,
        poses,
        object_visibility={slash_fx: [14, 15], shield_fx: [11, 12, 18, 19, 20]},
    )
    kit.save_and_export("sentinela_magitek")


# ============================================================================
# 3. MAGO SOMBRIO DA BRUMA (64x64 — Violet Hooded Occult Mage + Crystal Staff)
# ============================================================================
def build_mago_sombrio() -> None:
    kit.open_studio_template(is_boss=False, x_offset=0.14, foot_margin_px=4.5)

    m_hood = kit.make_toon_mat("MS_VioletHood", "#210e36", "#451a6e", "#7932b0", "#c278f5", "#e5b8ff", 0.50)
    m_coat = kit.make_toon_mat("MS_OccultCoat", "#141226", "#262342", "#3e3c66", "#6e6e9e", "#959cd6", 0.40)
    m_wood = kit.make_toon_mat("MS_GnarlStaff", "#24131c", "#472529", "#754138", "#a86c54", "#cf9b84", 0.30)
    m_gold = kit.make_toon_mat("MS_ArcaneTrim", "#38221d", "#70482b", "#b8823c", "#f2cf72", "#ffe6a6", 0.45)
    m_void = kit.make_toon_mat("MS_FaceVoid", "#0c0a1a", "#16132e", "#242047", "#383266", "#585299", 0.15)
    m_orb = kit.make_toon_mat("MS_CyanCrystal", "#00698f", "#00b4d8", "#4cf5ff", "#ebffff", "#ffffff", 0.25, emissive_hex="#4cf5ff")
    m_hex = kit.make_toon_mat("MS_MagentaHex", "#5c0f70", "#a624c9", "#ed5eff", "#ffd6ff", "#ffffff", 0.30, emissive_hex="#e65eff")

    arm = kit.create_armature("MagoSombrio", rot_z_deg=-56.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.35)),
        ("pelvis", "root", (0, 0, 0.85), (0, 0, 1.02)),
        ("chest", "pelvis", (0, 0, 1.02), (0, 0, 1.60)),
        ("head", "chest", (0, 0, 1.62), (0, 0, 2.16)),
        ("robe", "pelvis", (0, 0, 0.90), (0, 0, 0.10)),
        ("arm_r", "chest", (0.04, -0.32, 1.48), (0.42, -0.38, 1.18)),
        ("staff", "arm_r", (0.44, -0.38, 1.16), (0.64, -0.38, 2.10)),
        ("arm_l", "chest", (0.04, 0.32, 1.48), (0.36, 0.34, 1.24)),
    ])

    robe_skirt = kit.add_lofted_tube("MS_RobeSkirt", [
        ((0.0, 0.0, 0.04), 0.38, 0.40),
        ((0.0, 0.0, 0.50), 0.30, 0.32),
        ((0.0, 0.0, 0.96), 0.25, 0.26),
    ], 10, mat=m_coat)
    kit.bind_to_bone(robe_skirt, arm, "robe")
    stole = kit.add_beveled_armor_plate("MS_VioletStole", (0.22, -0.04, 0.62), (0.14, 0.24, 0.72), 0.03, (0, -8, 0), mat=m_hood)
    kit.bind_to_bone(stole, arm, "robe")
    sash = kit.add_beveled_armor_plate("MS_Sash", (0.02, -0.02, 1.02), (0.48, 0.48, 0.10), 0.02, mat=m_gold)
    kit.bind_to_bone(sash, arm, "pelvis")

    torso = kit.add_beveled_armor_plate("MS_Torso", (0.0, 0.0, 1.32), (0.46, 0.48, 0.52), 0.05, mat=m_coat)
    kit.bind_to_bone(torso, arm, "chest")
    mantle = kit.add_beveled_armor_plate("MS_Mantle", (-0.02, 0.0, 1.54), (0.58, 0.70, 0.26), 0.05, (0, 8, 0), taper_top_x=0.82, mat=m_hood)
    kit.bind_to_bone(mantle, arm, "chest")

    hood = kit.add_lofted_tube("MS_Hood", [
        ((-0.06, 0.0, 1.62), 0.32, 0.32),
        ((0.04, 0.0, 1.94), 0.36, 0.34),
        ((-0.14, 0.04, 2.24), 0.22, 0.20),
        ((-0.46, 0.08, 2.22), 0.05, 0.05),
    ], 10, mat=m_hood)
    kit.bind_to_bone(hood, arm, "head")
    face = kit.add_dome_or_orb("MS_VoidFace", (0.14, -0.06, 1.90), (0.20, 0.20, 0.22), 10, 6, mat=m_void)
    kit.bind_to_bone(face, arm, "head")
    eye_r = kit.add_dome_or_orb("MS_EyeR", (0.28, -0.15, 1.93), (0.055, 0.045, 0.04), 8, 6, mat=m_hex)
    kit.bind_to_bone(eye_r, arm, "head")
    eye_l = kit.add_dome_or_orb("MS_EyeL", (0.30, -0.01, 1.93), (0.055, 0.045, 0.04), 8, 6, mat=m_hex)
    kit.bind_to_bone(eye_l, arm, "head")

    sleeve_r = kit.add_lofted_tube("MS_SleeveR", [((0.04, -0.32, 1.48), 0.13, 0.13), ((0.42, -0.38, 1.18), 0.15, 0.14)], 8, mat=m_coat)
    kit.bind_to_bone(sleeve_r, arm, "arm_r")
    sleeve_l = kit.add_lofted_tube("MS_SleeveL", [((0.04, 0.32, 1.48), 0.13, 0.13), ((0.36, 0.34, 1.24), 0.15, 0.14)], 8, mat=m_coat)
    kit.bind_to_bone(sleeve_l, arm, "arm_l")

    staff_shaft = kit.add_lofted_tube("MS_Staff", [
        ((0.40, -0.38, 0.08), 0.05, 0.05),
        ((0.44, -0.38, 1.18), 0.05, 0.05),
        ((0.56, -0.38, 1.94), 0.06, 0.06),
        ((0.42, -0.38, 2.24), 0.05, 0.05),
        ((0.66, -0.38, 2.34), 0.04, 0.04),
    ], 8, mat=m_wood)
    kit.bind_to_bone(staff_shaft, arm, "staff")
    staff_orb = kit.add_dome_or_orb("MS_StaffCrystal", (0.64, -0.38, 2.12), (0.14, 0.14, 0.16), 10, 6, mat=m_orb)
    kit.bind_to_bone(staff_orb, arm, "staff")

    sweep_fx = kit.add_crescent_arc(
        "MS_SweepFX", radius_outer=0.82, radius_inner=0.48, arc_deg_start=-40, arc_deg_end=72,
        thickness=0.055, center=(0.38, -0.16, 1.32), rot_deg=(16, 18, 0), mat=m_hex
    )
    kit.bind_to_bone(sweep_fx, arm, "root")
    hex_fx = kit.add_torus_ring("MS_HexRingFX", (0.76, -0.12, 1.56), 0.36, 0.06, (72, 12, -22), 18, 6, mat=m_hex)
    kit.bind_to_bone(hex_fx, arm, "root")
    orb_fx = kit.add_dome_or_orb("MS_HexCoreFX", (0.76, -0.12, 1.56), (0.18, 0.18, 0.18), 10, 6, mat=m_orb)
    kit.bind_to_bone(orb_fx, arm, "root")

    poses = {}
    poses[1] = {}
    poses[2] = {"pelvis": {"loc": (0, 0, -0.04)}, "chest": {"rot": (0, 4, 0)}, "staff": {"rot": (0, 4, 0)}}
    poses[3] = {"pelvis": {"loc": (0, 0, -0.06)}, "chest": {"rot": (0, 6, 0)}, "staff": {"rot": (0, 8, 0)}}
    poses[4] = {"pelvis": {"loc": (0, 0, -0.02)}, "chest": {"rot": (0, 2, 0)}}

    poses[5] = {"pelvis": {"loc": (0.06, 0, 0.05)}, "chest": {"rot": (0, 14, 0)}, "robe": {"rot": (0, -14, 0)}, "arm_r": {"rot": (0, 14, 0)}}
    poses[6] = {"pelvis": {"loc": (0.10, 0, 0.02)}, "chest": {"rot": (0, 18, 0)}, "robe": {"rot": (0, -18, 0)}, "arm_r": {"rot": (0, 20, 0)}}
    poses[7] = {"pelvis": {"loc": (0.06, 0, 0.05)}, "chest": {"rot": (0, 14, 0)}, "robe": {"rot": (0, -14, 0)}, "arm_r": {"rot": (0, 10, 0)}}
    poses[8] = {"pelvis": {"loc": (0.02, 0, 0.0)}, "chest": {"rot": (0, 8, 0)}, "robe": {"rot": (0, -8, 0)}}

    poses[9] = {"chest": {"rot": (0, -10, 0)}, "arm_r": {"rot": (0, -35, 0)}, "arm_l": {"rot": (0, -30, 0)}}
    poses[10] = {"pelvis": {"loc": (-0.06, 0, 0.04)}, "chest": {"rot": (0, -18, 0)}, "arm_r": {"rot": (-12, -62, 0)}, "arm_l": {"rot": (12, -55, 0)}}
    poses[11] = {"pelvis": {"loc": (-0.10, 0, 0.08)}, "chest": {"rot": (0, -22, 0)}, "arm_r": {"rot": (-16, -78, 0)}, "arm_l": {"rot": (16, -72, 0)}}
    poses[12] = {"pelvis": {"loc": (-0.12, 0, 0.10)}, "chest": {"rot": (0, -24, 0)}, "arm_r": {"rot": (-18, -86, 0)}, "arm_l": {"rot": (18, -80, 0)}}

    poses[13] = {"pelvis": {"loc": (0.12, 0, 0.0)}, "chest": {"rot": (0, 16, 12)}, "arm_r": {"rot": (0, 26, 0)}, "staff": {"rot": (0, 24, 0)}}
    poses[14] = {"pelvis": {"loc": (0.24, 0, -0.06)}, "chest": {"rot": (0, 28, 22)}, "arm_r": {"rot": (12, 62, 14)}, "staff": {"rot": (0, 52, 0)}}
    poses[15] = {"pelvis": {"loc": (0.18, 0, -0.04)}, "chest": {"rot": (0, 22, 16)}, "arm_r": {"rot": (10, 50, 10)}, "staff": {"rot": (0, 44, 0)}}
    poses[16] = {"pelvis": {"loc": (0.06, 0, 0.0)}, "chest": {"rot": (0, 8, 4)}, "arm_r": {"rot": (0, 16, 0)}}

    poses[17] = {"chest": {"rot": (0, -10, 0)}, "arm_r": {"rot": (-14, -40, 0)}, "arm_l": {"rot": (0, 24, 0)}}
    poses[18] = {"pelvis": {"loc": (0.10, 0, 0.06)}, "chest": {"rot": (0, 16, 0)}, "arm_r": {"rot": (0, 42, 0)}, "staff": {"rot": (0, 40, 0)}, "arm_l": {"rot": (0, 52, 0)}}
    poses[19] = {"pelvis": {"loc": (0.14, 0, 0.08)}, "chest": {"rot": (0, 20, 0)}, "arm_r": {"rot": (0, 48, 0)}, "staff": {"rot": (0, 46, 0)}, "arm_l": {"rot": (0, 58, 0)}}
    poses[20] = {"pelvis": {"loc": (0.06, 0, 0.02)}, "chest": {"rot": (0, 8, 0)}, "arm_r": {"rot": (0, 22, 0)}}

    poses[21] = {"pelvis": {"loc": (-0.16, 0, 0.04)}, "chest": {"rot": (0, -24, -12)}, "head": {"rot": (0, -20, 0)}}
    poses[22] = {"pelvis": {"loc": (-0.26, 0, 0.0)}, "chest": {"rot": (0, -34, -18)}, "head": {"rot": (0, -28, 0)}, "arm_r": {"rot": (-28, -42, 0)}, "arm_l": {"rot": (28, -40, 0)}}
    poses[23] = {"pelvis": {"loc": (-0.16, 0, -0.02)}, "chest": {"rot": (0, -20, -10)}}
    poses[24] = {"pelvis": {"loc": (-0.06, 0, 0.0)}, "chest": {"rot": (0, -8, 0)}}

    poses[25] = {"pelvis": {"loc": (-0.08, 0, -0.14)}, "chest": {"rot": (0, 24, 0)}}
    poses[26] = {"pelvis": {"loc": (-0.18, 0, -0.44)}, "chest": {"rot": (0, 46, 0)}, "robe": {"scale": (1.1, 1.1, 0.6)}}
    poses[27] = {"pelvis": {"loc": (-0.24, 0, -0.74), "rot": (0, 74, 0)}, "robe": {"scale": (1.15, 1.15, 0.3)}}
    poses[28] = {"root": {"scale": (0.82, 0.82, 0.16), "loc": (-0.26, 0, -0.02)}, "pelvis": {"loc": (-0.26, 0, -0.78), "rot": (0, 82, 0)}}

    kit.set_constant_keyframes(
        arm,
        poses,
        object_visibility={sweep_fx: [14, 15], hex_fx: [11, 12, 18, 19, 20], orb_fx: [18, 19]},
    )
    kit.save_and_export("mago_sombrio")


# ============================================================================
# 4. AUTÔMATO DE BRONZE (64x64 — Compact Clockwork Bronze Swordsman Automaton)
# ============================================================================
def build_automato_bronze() -> None:
    kit.open_studio_template(is_boss=False, x_offset=0.14, foot_margin_px=4.5)

    m_bronze = kit.make_toon_mat("AB_Bronze", "#38201b", "#704626", "#b87e34", "#f5cf6e", "#ffe8a3", 0.50)
    m_copper = kit.make_toon_mat("AB_Copper", "#3b191d", "#6e2e2a", "#ad5338", "#e89468", "#ffcda3", 0.42)
    m_iron = kit.make_toon_mat("AB_PistonIron", "#171a2b", "#2d344d", "#525e7a", "#8e9eb8", "#a8c7f0", 0.40)
    m_blade = kit.make_toon_mat("AB_Runeblade", "#2e1c1a", "#633d28", "#b57d3c", "#fae38c", "#fff5c2", 0.50)
    m_core = kit.make_toon_mat("AB_FurnaceCore", "#8f2c00", "#d66000", "#ffa826", "#fff2a6", "#ffffff", 0.25, emissive_hex="#ffb330")
    m_eye = kit.make_toon_mat("AB_EmeraldEye", "#0a6b48", "#1bb575", "#5effa6", "#e0fff0", "#ffffff", 0.25, emissive_hex="#54ffa3")

    arm = kit.create_armature("AutomatoBronze", rot_z_deg=-56.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.35)),
        ("pelvis", "root", (0, 0, 0.84), (0, 0, 1.02)),
        ("chest", "pelvis", (0, 0, 1.02), (0, 0, 1.68)),
        ("head", "chest", (0, 0, 1.70), (0, 0, 2.16)),
        ("arm_r", "chest", (0.0, -0.44, 1.54), (0.34, -0.48, 1.02)),
        ("weapon", "arm_r", (0.36, -0.48, 1.00), (0.98, -0.48, 1.72)),
        ("arm_l", "chest", (0.0, 0.44, 1.54), (0.28, 0.48, 1.02)),
        ("leg_r", "pelvis", (0.0, -0.22, 0.82), (0.04, -0.22, 0.04)),
        ("leg_l", "pelvis", (0.0, 0.22, 0.82), (-0.04, 0.22, 0.04)),
    ])

    pelvis = kit.add_beveled_armor_plate("AB_Pelvis", (0.0, 0.0, 0.90), (0.54, 0.60, 0.26), 0.05, mat=m_iron)
    kit.bind_to_bone(pelvis, arm, "pelvis")
    chest = kit.add_beveled_armor_plate("AB_ChestBarrel", (0.0, 0.0, 1.38), (0.64, 0.72, 0.64), 0.08, taper_top_x=1.12, taper_top_y=1.10, mat=m_bronze)
    kit.bind_to_bone(chest, arm, "chest")
    furnace = kit.add_beveled_armor_plate("AB_ChestFurnace", (0.34, -0.02, 1.38), (0.12, 0.34, 0.16), 0.02, mat=m_core)
    kit.bind_to_bone(furnace, arm, "chest")
    pipe = kit.add_lofted_tube("AB_Exhaust", [((-0.34, 0.10, 1.48), 0.09, 0.09), ((-0.46, 0.12, 2.02), 0.11, 0.11)], 8, mat=m_iron, smooth=False)
    kit.bind_to_bone(pipe, arm, "chest")
    pipe_glow = kit.add_dome_or_orb("AB_ExhaustGlow", (-0.46, 0.12, 2.03), (0.08, 0.08, 0.05), 8, 6, mat=m_core)
    kit.bind_to_bone(pipe_glow, arm, "chest")
    gear_ring = kit.add_torus_ring("AB_WindupKey", (-0.42, -0.14, 1.56), 0.16, 0.04, (90, 0, 20), 12, 6, mat=m_copper)
    kit.bind_to_bone(gear_ring, arm, "chest")

    helm = kit.add_dome_or_orb("AB_HelmDome", (0.04, 0.0, 1.90), (0.34, 0.34, 0.32), 12, 8, hemi_z_cut=-0.45, mat=m_bronze)
    kit.bind_to_bone(helm, arm, "head")
    visor_band = kit.add_beveled_armor_plate("AB_VisorBand", (0.20, -0.02, 1.88), (0.26, 0.36, 0.14), 0.03, mat=m_copper)
    kit.bind_to_bone(visor_band, arm, "head")
    eye = kit.add_dome_or_orb("AB_EyeLens", (0.34, -0.04, 1.88), (0.08, 0.10, 0.08), 8, 6, mat=m_eye)
    kit.bind_to_bone(eye, arm, "head")

    paul_r = kit.add_dome_or_orb("AB_PaulR", (0.0, -0.46, 1.60), (0.26, 0.22, 0.22), 10, 6, mat=m_copper)
    kit.bind_to_bone(paul_r, arm, "arm_r")
    arm_r = kit.add_lofted_tube("AB_ArmR", [((0.0, -0.44, 1.52), 0.14, 0.14), ((0.34, -0.48, 1.02), 0.15, 0.15)], 8, mat=m_iron)
    kit.bind_to_bone(arm_r, arm, "arm_r")
    guard = kit.add_beveled_armor_plate("AB_SwordGuard", (0.42, -0.48, 1.06), (0.14, 0.16, 0.32), 0.03, (0, 42, 0), mat=m_copper)
    kit.bind_to_bone(guard, arm, "weapon")
    blade = kit.add_beveled_armor_plate("AB_SwordBlade", (0.78, -0.48, 1.48), (0.98, 0.09, 0.22), 0.02, (0, -48, 0), taper_top_x=0.72, mat=m_blade)
    kit.bind_to_bone(blade, arm, "weapon")
    blade_rune = kit.add_beveled_armor_plate("AB_SwordRune", (0.76, -0.48, 1.46), (0.58, 0.11, 0.07), 0.01, (0, -48, 0), mat=m_core)
    kit.bind_to_bone(blade_rune, arm, "weapon")

    paul_l = kit.add_dome_or_orb("AB_PaulL", (0.0, 0.46, 1.60), (0.26, 0.22, 0.22), 10, 6, mat=m_copper)
    kit.bind_to_bone(paul_l, arm, "arm_l")
    arm_l = kit.add_lofted_tube("AB_ArmL", [((0.0, 0.44, 1.52), 0.14, 0.14), ((0.28, 0.48, 1.02), 0.16, 0.16)], 8, mat=m_bronze)
    kit.bind_to_bone(arm_l, arm, "arm_l")

    for side, sgn, bname in (("R", -1.0, "leg_r"), ("L", 1.0, "leg_l")):
        y = 0.22 * sgn
        xs = 0.04 if side == "R" else -0.04
        leg = kit.add_lofted_tube(f"AB_Leg{side}", [((xs, y, 0.82), 0.15, 0.15), ((xs + 0.02, y, 0.14), 0.16, 0.16)], 8, mat=m_iron)
        kit.bind_to_bone(leg, arm, bname)
        foot = kit.add_beveled_armor_plate(f"AB_Foot{side}", (xs + 0.08, y, 0.12), (0.34, 0.26, 0.24), 0.04, taper_top_x=0.82, mat=m_bronze)
        kit.bind_to_bone(foot, arm, bname)

    slash_fx = kit.add_crescent_arc(
        "AB_SlashFX", radius_outer=0.84, radius_inner=0.48, arc_deg_start=-48, arc_deg_end=80,
        thickness=0.06, center=(0.36, -0.18, 1.28), rot_deg=(12, 22, -10), mat=m_core
    )
    kit.bind_to_bone(slash_fx, arm, "root")
    pulse_fx = kit.add_torus_ring("AB_ShockRingFX", (0.82, -0.18, 1.32), 0.34, 0.06, (72, 12, -20), 16, 6, mat=m_core)
    kit.bind_to_bone(pulse_fx, arm, "root")

    poses = {}
    poses[1] = {}
    poses[2] = {"pelvis": {"loc": (0, 0, -0.04)}, "chest": {"rot": (0, 3, 0)}}
    poses[3] = {"pelvis": {"loc": (0, 0, -0.06)}, "chest": {"rot": (0, 5, 0)}, "weapon": {"rot": (0, 6, 0)}}
    poses[4] = {"pelvis": {"loc": (0, 0, -0.02)}, "chest": {"rot": (0, 2, 0)}}

    poses[5] = {"pelvis": {"loc": (0.04, 0, 0.04)}, "chest": {"rot": (0, 10, -4)}, "leg_r": {"rot": (0, -24, 0)}, "leg_l": {"rot": (0, 22, 0)}}
    poses[6] = {"pelvis": {"loc": (0.08, 0, -0.04)}, "chest": {"rot": (0, 12, 0)}, "leg_r": {"rot": (0, -8, 0)}, "leg_l": {"rot": (0, 8, 0)}}
    poses[7] = {"pelvis": {"loc": (0.04, 0, 0.04)}, "chest": {"rot": (0, 10, 4)}, "leg_r": {"rot": (0, 22, 0)}, "leg_l": {"rot": (0, -24, 0)}}
    poses[8] = {"pelvis": {"loc": (0.02, 0, -0.03)}, "chest": {"rot": (0, 5, 0)}}

    poses[9] = {"chest": {"rot": (0, -10, -8)}, "arm_r": {"rot": (0, -42, 0)}, "weapon": {"rot": (0, -24, 0)}}
    poses[10] = {"pelvis": {"loc": (-0.08, 0, -0.08)}, "chest": {"rot": (0, -18, -14)}, "arm_r": {"rot": (-12, -72, 0)}, "weapon": {"rot": (0, -34, 0)}}
    poses[11] = {"pelvis": {"loc": (-0.12, 0, -0.10)}, "chest": {"rot": (0, -22, -18)}, "arm_r": {"rot": (-18, -92, 0)}, "weapon": {"rot": (0, -40, 0)}}
    poses[12] = {"pelvis": {"loc": (-0.14, 0, -0.10)}, "chest": {"rot": (0, -24, -20)}, "arm_r": {"rot": (-20, -100, 0)}, "weapon": {"rot": (0, -42, 0)}}

    poses[13] = {"pelvis": {"loc": (0.14, 0, -0.04)}, "chest": {"rot": (0, 16, 12)}, "arm_r": {"rot": (0, 24, 10)}, "weapon": {"rot": (0, 32, 0)}}
    poses[14] = {"pelvis": {"loc": (0.26, 0, -0.08)}, "chest": {"rot": (0, 28, 22)}, "arm_r": {"rot": (12, 64, 16)}, "weapon": {"rot": (0, 56, 0)}}
    poses[15] = {"pelvis": {"loc": (0.22, 0, -0.06)}, "chest": {"rot": (0, 22, 16)}, "arm_r": {"rot": (10, 52, 12)}, "weapon": {"rot": (0, 48, 0)}}
    poses[16] = {"pelvis": {"loc": (0.08, 0, -0.02)}, "chest": {"rot": (0, 8, 6)}, "arm_r": {"rot": (0, 14, 0)}}

    poses[17] = {"chest": {"rot": (0, -8, 0)}, "arm_r": {"rot": (0, 18, 0)}, "weapon": {"rot": (0, 38, 0)}, "arm_l": {"rot": (0, -28, 0)}}
    poses[18] = {"pelvis": {"loc": (0.16, 0, -0.06)}, "chest": {"rot": (0, 18, 0)}, "arm_r": {"rot": (0, 46, 0)}, "weapon": {"rot": (0, 62, 0)}, "arm_l": {"rot": (0, -42, 0)}}
    poses[19] = {"pelvis": {"loc": (0.20, 0, -0.06)}, "chest": {"rot": (0, 22, 0)}, "arm_r": {"rot": (0, 52, 0)}, "weapon": {"rot": (0, 66, 0)}, "arm_l": {"rot": (0, -46, 0)}}
    poses[20] = {"pelvis": {"loc": (0.08, 0, -0.02)}, "chest": {"rot": (0, 10, 0)}, "arm_r": {"rot": (0, 24, 0)}}

    poses[21] = {"pelvis": {"loc": (-0.14, 0, 0.04)}, "chest": {"rot": (0, -22, -12)}, "head": {"rot": (0, -18, 0)}}
    poses[22] = {"pelvis": {"loc": (-0.24, 0, 0.0)}, "chest": {"rot": (0, -32, -18)}, "head": {"rot": (0, -26, 0)}, "arm_r": {"rot": (-28, -42, 0)}, "arm_l": {"rot": (28, -36, 0)}}
    poses[23] = {"pelvis": {"loc": (-0.14, 0, -0.04)}, "chest": {"rot": (0, -18, -8)}}
    poses[24] = {"pelvis": {"loc": (-0.06, 0, 0.0)}, "chest": {"rot": (0, -6, 0)}}

    poses[25] = {"pelvis": {"loc": (-0.08, 0, -0.14)}, "chest": {"rot": (0, 22, 0)}, "leg_r": {"rot": (0, 24, 0)}, "leg_l": {"rot": (0, 20, 0)}}
    poses[26] = {"pelvis": {"loc": (-0.20, 0, -0.44)}, "chest": {"rot": (0, 42, 0)}, "leg_r": {"rot": (0, 62, 0)}, "leg_l": {"rot": (0, 58, 0)}}
    poses[27] = {"pelvis": {"loc": (-0.28, 0, -0.76), "rot": (0, 74, 0)}, "chest": {"rot": (0, 14, 0)}}
    poses[28] = {"root": {"scale": (0.85, 0.85, 0.18), "loc": (-0.30, 0, -0.02)}, "pelvis": {"loc": (-0.30, 0, -0.80), "rot": (0, 82, 0)}}

    kit.set_constant_keyframes(
        arm,
        poses,
        object_visibility={slash_fx: [14, 15], pulse_fx: [11, 12, 18, 19, 20]},
    )
    kit.save_and_export("automato_bronze")


# ============================================================================
# 5. LOBO MECÂNICO MAGITEK (64x64 — First Quadruped Beast Rig Archetype!)
# ============================================================================
def build_lobo_magitek() -> None:
    kit.open_studio_template(is_boss=False, x_offset=0.06, foot_margin_px=4.5)

    m_fur = kit.make_toon_mat("LM_DarkFur", "#24131f", "#4a2433", "#7d404a", "#bd787b", "#e3aeb0", 0.40)
    m_plate = kit.make_toon_mat("LM_SteelArmor", "#191d33", "#323d5e", "#5d6f96", "#a8bce0", "#bfd8ff", 0.50)
    m_brass = kit.make_toon_mat("LM_BrassTrim", "#38221b", "#6e4628", "#b57e36", "#f2cf70", "#ffe8a6", 0.45)
    m_cyan = kit.make_toon_mat("LM_FlankVent", "#00698f", "#00b4d8", "#48f4ff", "#ebffff", "#ffffff", 0.25, emissive_hex="#4cf5ff")
    m_eye = kit.make_toon_mat("LM_AmberEye", "#8f2200", "#d65800", "#ffa21f", "#fff099", "#ffffff", 0.25, emissive_hex="#ffb02e")

    arm = kit.create_armature("LoboMagitek", rot_z_deg=-40.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.35)),
        ("body", "root", (-0.10, 0, 0.92), (0.35, 0, 0.96)),
        ("neck", "body", (0.45, 0, 1.02), (0.86, 0, 1.24)),
        ("jaw", "neck", (0.86, 0, 1.12), (1.18, 0, 1.04)),
        ("tail", "body", (-0.64, 0, 0.96), (-1.12, 0, 1.18)),
        ("leg_fr", "body", (0.38, -0.26, 0.88), (0.44, -0.28, 0.04)),
        ("leg_fl", "body", (0.38, 0.26, 0.88), (0.42, 0.28, 0.04)),
        ("leg_br", "body", (-0.48, -0.24, 0.88), (-0.54, -0.26, 0.04)),
        ("leg_bl", "body", (-0.48, 0.24, 0.88), (-0.52, 0.26, 0.04)),
    ])

    torso = kit.add_lofted_tube("LM_Torso", [
        ((-0.66, 0.0, 0.90), 0.26, 0.26),
        ((-0.20, 0.0, 0.92), 0.30, 0.28),
        ((0.36, 0.0, 0.98), 0.36, 0.34),
        ((0.62, 0.0, 1.04), 0.24, 0.24),
    ], 10, mat=m_fur)
    kit.bind_to_bone(torso, arm, "body")
    spine_plate = kit.add_beveled_armor_plate("LM_SpineArmor", (0.04, 0.0, 1.24), (1.06, 0.44, 0.22), 0.05, (0, -6, 0), taper_top_x=0.84, mat=m_plate)
    kit.bind_to_bone(spine_plate, arm, "body")
    for si, sx in enumerate((-0.26, 0.06, 0.34)):
        fin = kit.add_spike_or_claw(f"LM_BackSpike{si}", (sx, 0.0, 1.32), (-0.12, 0.0, 0.24), 0.065, 6, mat=m_brass)
        kit.bind_to_bone(fin, arm, "body")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        vent = kit.add_beveled_armor_plate(f"LM_FlankVent{sname}", (-0.06, 0.32 * sgn, 0.98), (0.42, 0.10, 0.14), 0.02, mat=m_cyan)
        kit.bind_to_bone(vent, arm, "body")

    head = kit.add_beveled_armor_plate("LM_Skull", (0.76, 0.0, 1.24), (0.48, 0.40, 0.34), 0.07, (0, 8, 0), taper_top_x=0.82, mat=m_plate)
    kit.bind_to_bone(head, arm, "neck")
    snout = kit.add_beveled_armor_plate("LM_Snout", (1.08, 0.0, 1.18), (0.38, 0.24, 0.20), 0.04, (0, 6, 0), taper_top_x=0.72, mat=m_fur)
    kit.bind_to_bone(snout, arm, "neck")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        ear = kit.add_spike_or_claw(f"LM_Ear{sname}", (0.64, 0.15 * sgn, 1.38), (-0.12, 0.06 * sgn, 0.32), 0.07, 6, mat=m_plate)
        kit.bind_to_bone(ear, arm, "neck")
        eye = kit.add_dome_or_orb(f"LM_Eye{sname}", (0.94, 0.16 * sgn, 1.28), (0.075, 0.055, 0.05), 8, 6, mat=m_eye)
        kit.bind_to_bone(eye, arm, "neck")
    jaw = kit.add_beveled_armor_plate("LM_Jaw", (1.02, 0.0, 1.04), (0.34, 0.22, 0.12), 0.03, (0, -8, 0), mat=m_brass)
    kit.bind_to_bone(jaw, arm, "jaw")

    tail = kit.add_lofted_tube("LM_Tail", [
        ((-0.62, 0.0, 0.96), 0.11, 0.11),
        ((-0.92, 0.0, 1.12), 0.09, 0.09),
        ((-1.18, 0.0, 1.24), 0.04, 0.04),
    ], 8, mat=m_plate)
    kit.bind_to_bone(tail, arm, "tail")

    leg_defs = [
        ("FR", 0.38, -0.26, "leg_fr"),
        ("FL", 0.38, 0.26, "leg_fl"),
        ("BR", -0.48, -0.24, "leg_br"),
        ("BL", -0.48, 0.24, "leg_bl"),
    ]
    for lname, lx, ly, bname in leg_defs:
        leg = kit.add_lofted_tube(f"LM_Leg{lname}", [
            ((lx, ly, 0.86), 0.14, 0.14),
            ((lx - 0.06 if lx < 0 else lx + 0.04, ly, 0.44), 0.11, 0.11),
            ((lx + 0.06, ly, 0.10), 0.10, 0.10),
        ], 8, mat=m_fur)
        kit.bind_to_bone(leg, arm, bname)
        paw = kit.add_beveled_armor_plate(f"LM_Paw{lname}", (lx + 0.12, ly, 0.10), (0.24, 0.18, 0.18), 0.03, taper_top_x=0.80, mat=m_plate)
        kit.bind_to_bone(paw, arm, bname)

    bite_fx = kit.add_crescent_arc(
        "LM_BiteArcFX", radius_outer=0.72, radius_inner=0.40, arc_deg_start=-50, arc_deg_end=72,
        thickness=0.055, center=(0.86, -0.10, 1.05), rot_deg=(12, 16, -8), mat=m_eye
    )
    kit.bind_to_bone(bite_fx, arm, "root")
    howl_fx = kit.add_torus_ring("LM_HowlRingFX", (0.98, -0.04, 1.54), 0.34, 0.06, (62, 16, -22), 16, 6, mat=m_cyan)
    kit.bind_to_bone(howl_fx, arm, "root")

    poses = {}
    poses[1] = {}
    poses[2] = {"body": {"loc": (0, 0, -0.05)}, "neck": {"rot": (0, 4, 0)}, "tail": {"rot": (0, 8, 8)}}
    poses[3] = {"body": {"loc": (0, 0, -0.08)}, "neck": {"rot": (0, 7, 0)}, "jaw": {"rot": (0, 12, 0)}, "tail": {"rot": (0, 12, -8)}}
    poses[4] = {"body": {"loc": (0, 0, -0.03)}, "neck": {"rot": (0, 3, 0)}, "tail": {"rot": (0, 4, 4)}}

    poses[5] = {"body": {"loc": (0.08, 0, 0.08), "rot": (0, -8, 0)}, "leg_fr": {"rot": (0, -34, 0)}, "leg_fl": {"rot": (0, -24, 0)}, "leg_br": {"rot": (0, 32, 0)}, "leg_bl": {"rot": (0, 22, 0)}, "tail": {"rot": (0, -14, 0)}}
    poses[6] = {"body": {"loc": (0.14, 0, -0.04), "rot": (0, 4, 0)}, "leg_fr": {"rot": (0, 16, 0)}, "leg_fl": {"rot": (0, 24, 0)}, "leg_br": {"rot": (0, -22, 0)}, "leg_bl": {"rot": (0, -14, 0)}}
    poses[7] = {"body": {"loc": (0.08, 0, 0.10), "rot": (0, -10, 0)}, "leg_fr": {"rot": (0, -28, 0)}, "leg_fl": {"rot": (0, -38, 0)}, "leg_br": {"rot": (0, 26, 0)}, "leg_bl": {"rot": (0, 34, 0)}, "tail": {"rot": (0, -18, 0)}}
    poses[8] = {"body": {"loc": (0.02, 0, -0.02)}, "leg_fr": {"rot": (0, 8, 0)}, "leg_bl": {"rot": (0, -8, 0)}}

    poses[9] = {"body": {"loc": (-0.08, 0, -0.14), "rot": (0, 8, 0)}, "neck": {"rot": (0, -10, 0)}, "jaw": {"rot": (0, 18, 0)}}
    poses[10] = {"body": {"loc": (-0.14, 0, -0.22), "rot": (0, 14, 0)}, "neck": {"rot": (0, -16, 0)}, "jaw": {"rot": (0, 26, 0)}, "leg_fr": {"rot": (0, -22, 0)}, "leg_fl": {"rot": (0, -22, 0)}}
    poses[11] = {"body": {"loc": (-0.18, 0, -0.26), "rot": (0, 16, 0)}, "neck": {"rot": (0, -20, 0)}, "jaw": {"rot": (0, 32, 0)}, "tail": {"rot": (0, 24, 0)}}
    poses[12] = {"body": {"loc": (-0.20, 0, -0.28), "rot": (0, 18, 0)}, "neck": {"rot": (0, -22, 0)}, "jaw": {"rot": (0, 36, 0)}, "tail": {"rot": (0, 28, 0)}}

    poses[13] = {"body": {"loc": (0.14, 0, 0.14), "rot": (0, -14, 0)}, "jaw": {"rot": (0, 38, 0)}, "leg_fr": {"rot": (0, -45, 0)}, "leg_fl": {"rot": (0, -45, 0)}, "leg_br": {"rot": (0, 40, 0)}, "leg_bl": {"rot": (0, 40, 0)}}
    poses[14] = {"body": {"loc": (0.28, 0, 0.08), "rot": (0, 10, 0)}, "neck": {"rot": (0, 16, 0)}, "jaw": {"rot": (0, 42, 0)}, "leg_fr": {"rot": (0, -52, 0)}, "leg_fl": {"rot": (0, -48, 0)}, "leg_br": {"rot": (0, 38, 0)}, "leg_bl": {"rot": (0, 38, 0)}}
    poses[15] = {"body": {"loc": (0.22, 0, 0.04), "rot": (0, 6, 0)}, "jaw": {"rot": (0, 10, 0)}, "leg_fr": {"rot": (0, -36, 0)}, "leg_fl": {"rot": (0, -32, 0)}}
    poses[16] = {"body": {"loc": (0.08, 0, -0.02)}, "leg_fr": {"rot": (0, -10, 0)}}

    poses[17] = {"body": {"loc": (-0.06, 0, -0.04), "rot": (0, -18, 0)}, "neck": {"rot": (0, -32, 0)}, "jaw": {"rot": (0, 28, 0)}}
    poses[18] = {"body": {"loc": (-0.08, 0, 0.02), "rot": (0, -24, 0)}, "neck": {"rot": (0, -46, 0)}, "jaw": {"rot": (0, 42, 0)}, "tail": {"rot": (0, -18, 0)}}
    poses[19] = {"body": {"loc": (-0.06, 0, 0.04), "rot": (0, -26, 0)}, "neck": {"rot": (0, -50, 0)}, "jaw": {"rot": (0, 46, 0)}, "tail": {"rot": (0, -22, 0)}}
    poses[20] = {"body": {"loc": (-0.02, 0, 0.0), "rot": (0, -12, 0)}, "neck": {"rot": (0, -22, 0)}, "jaw": {"rot": (0, 16, 0)}}

    poses[21] = {"body": {"loc": (-0.16, 0, 0.06), "rot": (0, -18, -10)}, "neck": {"rot": (0, -20, 0)}, "jaw": {"rot": (0, 22, 0)}}
    poses[22] = {"body": {"loc": (-0.26, 0, 0.02), "rot": (0, -26, -16)}, "neck": {"rot": (0, -26, 0)}, "jaw": {"rot": (0, 30, 0)}, "leg_fr": {"rot": (0, -34, 0)}, "leg_fl": {"rot": (0, -34, 0)}}
    poses[23] = {"body": {"loc": (-0.16, 0, -0.02), "rot": (0, -16, -8)}}
    poses[24] = {"body": {"loc": (-0.06, 0, 0.0), "rot": (0, -6, 0)}}

    poses[25] = {"body": {"loc": (0.0, 0, -0.22), "rot": (0, 12, 0)}, "leg_fr": {"rot": (0, -32, 0)}, "leg_fl": {"rot": (0, -28, 0)}, "leg_br": {"rot": (0, 32, 0)}, "leg_bl": {"rot": (0, 28, 0)}}
    poses[26] = {"body": {"loc": (0.0, 0, -0.44), "rot": (0, 18, 0)}, "neck": {"rot": (0, 20, 0)}, "leg_fr": {"rot": (0, -56, 0)}, "leg_fl": {"rot": (0, -52, 0)}, "leg_br": {"rot": (0, 56, 0)}, "leg_bl": {"rot": (0, 52, 0)}}
    poses[27] = {"body": {"loc": (0.0, 0, -0.58), "rot": (0, 12, 0), "scale": (1.0, 0.9, 0.65)}, "neck": {"rot": (0, 24, 0)}, "leg_fr": {"rot": (0, -72, 0)}, "leg_br": {"rot": (0, 72, 0)}}
    poses[28] = {"root": {"scale": (0.90, 0.90, 0.22), "loc": (0.0, 0, -0.02)}, "body": {"loc": (0.0, 0, -0.62), "rot": (0, 6, 0)}}

    kit.set_constant_keyframes(
        arm,
        poses,
        object_visibility={bite_fx: [14, 15], howl_fx: [11, 12, 18, 19, 20]},
    )
    kit.save_and_export("lobo_magitek")


def main() -> None:
    build_arqueiro_imperial()
    build_sentinela_magitek()
    build_mago_sombrio()
    build_automato_bronze()
    build_lobo_magitek()


if __name__ == "__main__":
    main()
