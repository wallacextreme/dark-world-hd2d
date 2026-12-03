"""Build ETAPA 2 — Batch 4 (5 Bosses 128x128: O Fosso R04-R08) in Blender 5.3.

1. terro_boss_fosso_r04 (128x128, aquatic_hydra, boss)      - Hidra das Eclusas
2. terro_boss_fosso_r05 (128x128, construct_thane, boss)    - Thane Autômato Khazad
3. terro_boss_fosso_r06 (128x128, flora_ent, boss)          - Arbórea Ancestral
4. terro_boss_fosso_r07 (128x128, dragon_ignisaur, boss)    - Ignisaur Cinzento
5. terro_boss_fosso_r08 (128x128, elemental_monolith, boss) - Monólito Prismático

Run:
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --gpu-backend opengl \
      --python "tools/enemy_art_workbench/build_batch4_fosso.py"
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2d_rig_kit as kit


# ============================================================================
# 1. HIDRA DAS ECLUSAS (terro_boss_fosso_r04 — 3-Headed Lock Serpent Hydra)
# ============================================================================
def build_terro_boss_fosso_r04() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.10, foot_margin_px=6.5)

    m_scale = kit.make_toon_mat("HY_Scale", "#0c2422", "#184a42", "#2a7d6c", "#57b89e", "#91f2d9", 0.34)
    m_belly = kit.make_toon_mat("HY_Belly", "#293d3b", "#4a6b65", "#7ca39a", "#b5d6cd", "#c8f5ea", 0.28)
    m_iron = kit.make_toon_mat("HY_Iron", "#1c1d24", "#383945", "#5e6070", "#8f92a6", "#b8c4db", 0.28)
    m_venom = kit.make_toon_mat("HY_Venom", "#1f6e0b", "#49bf19", "#9aff3d", "#e6ffc2", "#ffffff", 0.18, emissive_hex="#8cff2e")
    m_bone = kit.make_toon_mat("HY_Bone", "#4a4139", "#857768", "#c4b7a3", "#f2eadc", "#ffffff", 0.24)

    arm = kit.create_armature("HidraEclusasBoss", rot_z_deg=-42.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("basin", "root", (0, 0, 0.14), (0, 0, 0.45)),
        ("body", "root", (-0.10, 0, 0.42), (0.15, 0, 1.95)),
        ("neck_c", "body", (0.15, 0.0, 1.95), (0.65, 0.0, 4.35)),
        ("neck_r", "body", (0.20, -0.68, 1.80), (1.10, -1.12, 3.45)),
        ("neck_l", "body", (0.18, 0.68, 1.85), (0.85, 1.15, 3.85)),
        ("tail", "body", (-0.75, 0, 0.85), (-1.85, 0, 2.35)),
    ])

    # Flooded Iron-Grate Catacomb Sluice Basin Base (Z=0.12..0.38)
    rim_outer = kit.add_torus_ring("HY_SluiceOuter", (0.0, 0.0, 0.18), 1.48, 0.14, (0, 0, 0), 20, 8, mat=m_iron)
    kit.bind_to_bone(rim_outer, arm, "basin")
    water_glow = kit.add_torus_ring("HY_VenomPool", (0.0, 0.0, 0.24), 1.12, 0.10, (0, 0, 0), 20, 6, mat=m_venom)
    kit.bind_to_bone(water_glow, arm, "basin")
    grate = kit.add_beveled_armor_plate("HY_IronGrate", (0.0, 0.0, 0.16), (2.05, 2.05, 0.14), 0.03, mat=m_iron)
    kit.bind_to_bone(grate, arm, "basin")
    for gi in range(4):
        a = math.radians(gi * 90 + 45)
        chain_post = kit.add_beveled_armor_plate(
            f"HY_SluicePost{gi}", (math.cos(a) * 1.42, math.sin(a) * 1.42, 0.34), (0.24, 0.24, 0.48), 0.04, mat=m_iron
        )
        kit.bind_to_bone(chain_post, arm, "basin")

    # Massive Coiled Scaled Body + Rusted Lock Shackles
    torso = kit.add_lofted_tube("HY_Torso", [
        ((-0.45, 0.0, 0.35), 0.78, 0.72),
        ((-0.15, 0.0, 1.05), 0.86, 0.78),
        ((0.18, 0.0, 1.85), 0.88, 0.82),
    ], 12, mat=m_scale)
    kit.bind_to_bone(torso, arm, "body")
    belly = kit.add_lofted_tube("HY_ChestBelly", [
        ((0.28, 0.0, 0.55), 0.54, 0.40),
        ((0.46, 0.0, 1.35), 0.60, 0.44),
        ((0.52, 0.0, 1.92), 0.52, 0.40),
    ], 10, mat=m_belly)
    kit.bind_to_bone(belly, arm, "body")
    shackle_chest = kit.add_torus_ring("HY_ChestShackle", (0.04, 0.0, 1.48), 0.84, 0.09, (0, 10, 0), 18, 6, mat=m_iron)
    kit.bind_to_bone(shackle_chest, arm, "body")

    # Spiked Sweeping Serpent Tail behind
    tail = kit.add_lofted_tube("HY_Tail", [
        ((-0.55, 0.0, 0.72), 0.46, 0.44),
        ((-1.25, -0.18, 1.45), 0.30, 0.28),
        ((-1.82, -0.22, 2.38), 0.14, 0.12),
    ], 10, mat=m_scale)
    kit.bind_to_bone(tail, arm, "tail")
    tail_fin = kit.add_beveled_armor_plate("HY_TailFin", (-1.85, -0.22, 2.65), (0.68, 0.12, 0.92), 0.03, (0, -28, 0), taper_top_x=0.22, mat=m_venom)
    kit.bind_to_bone(tail_fin, arm, "tail")

    # Helper to sculpt each distinct S-curved serpent neck + horned viper head + fanged maw
    def build_hydra_head(tag: str, bname: str, pts: list[tuple[float, float, float]], head_pos: tuple[float, float, float], yaw_deg: float, neck_r: float) -> None:
        neck = kit.add_lofted_tube(f"HY_Neck_{tag}", [
            (pts[0], neck_r, neck_r),
            (pts[1], neck_r * 0.84, neck_r * 0.82),
            (pts[2], neck_r * 0.72, neck_r * 0.70),
        ], 10, mat=m_scale)
        kit.bind_to_bone(neck, arm, bname)

        hx, hy, hz = head_pos
        col = kit.add_torus_ring(f"HY_Collar_{tag}", pts[1], neck_r * 0.95, 0.06, (0, 12, yaw_deg), 14, 5, mat=m_iron)
        kit.bind_to_bone(col, arm, bname)

        skull = kit.add_beveled_armor_plate(
            f"HY_Skull_{tag}", (hx, hy, hz), (0.78, 0.56, 0.44), 0.07,
            rot_deg=(0, -8, yaw_deg), taper_top_x=0.72, mat=m_scale
        )
        kit.bind_to_bone(skull, arm, bname)
        jaw = kit.add_beveled_armor_plate(
            f"HY_Jaw_{tag}", (hx + 0.18, hy, hz - 0.30), (0.68, 0.42, 0.22), 0.05,
            rot_deg=(0, 22, yaw_deg), taper_top_x=0.65, mat=m_belly
        )
        kit.bind_to_bone(jaw, arm, bname)
        throat_glow = kit.add_dome_or_orb(f"HY_Throat_{tag}", (hx + 0.16, hy, hz - 0.14), (0.20, 0.16, 0.12), 8, 6, mat=m_venom)
        kit.bind_to_bone(throat_glow, arm, bname)

        for sgn, sname in ((-1.0, "R"), (1.0, "L")):
            eye = kit.add_dome_or_orb(f"HY_Eye_{tag}_{sname}", (hx + 0.18, hy + 0.22 * sgn, hz + 0.10), (0.10, 0.07, 0.07), 6, 5, mat=m_venom)
            kit.bind_to_bone(eye, arm, bname)
            horn = kit.add_spike_or_claw(
                f"HY_Horn_{tag}_{sname}", (hx - 0.14, hy + 0.18 * sgn, hz + 0.18),
                (-0.44, 0.12 * sgn, 0.46), 0.09, 5, mat=m_bone
            )
            kit.bind_to_bone(horn, arm, bname)
            fang = kit.add_spike_or_claw(
                f"HY_Fang_{tag}_{sname}", (hx + 0.36, hy + 0.14 * sgn, hz - 0.08),
                (0.04, 0.0, -0.24), 0.05, 5, mat=m_bone
            )
            kit.bind_to_bone(fang, arm, bname)

    # Center Alpha Head (towering highest at Z=4.42)
    build_hydra_head("C", "neck_c", [(0.12, 0.0, 1.88), (0.04, 0.0, 3.12), (0.48, 0.0, 4.22)], (0.86, 0.0, 4.38), 0.0, 0.34)
    # Right Snarling Head (lower forward-right Z=3.40)
    build_hydra_head("R", "neck_r", [(0.22, -0.62, 1.76), (0.58, -1.04, 2.55), (0.98, -1.10, 3.25)], (1.34, -1.10, 3.38), -16.0, 0.28)
    # Left Lunging Head (mid-high left Z=3.85)
    build_hydra_head("L", "neck_l", [(0.18, 0.62, 1.82), (0.44, 1.06, 2.82), (0.76, 1.12, 3.65)], (1.12, 1.12, 3.82), 14.0, 0.29)

    bite_fx = kit.add_crescent_arc(
        "HY_BiteArcFX", radius_outer=1.90, radius_inner=1.15, arc_deg_start=-48, arc_deg_end=76,
        thickness=0.11, center=(1.42, -0.16, 3.35), rot_deg=(12, 16, -8), mat=m_venom
    )
    kit.bind_to_bone(bite_fx, arm, "root")
    venom_fx = kit.add_torus_ring("HY_VenomRingFX", (1.45, -0.10, 3.55), 0.80, 0.11, (62, 18, -22), 20, 6, mat=m_venom)
    kit.bind_to_bone(venom_fx, arm, "root")

    poses = {}
    poses[1] = {"basin": {"rot": (0, 0, 0)}}
    poses[2] = {"neck_c": {"rot": (0, 8, 0)}, "neck_r": {"rot": (0, -8, -8)}, "neck_l": {"rot": (0, 10, 8)}, "basin": {"rot": (0, 30, 0)}, "tail": {"rot": (0, 0, 10)}}
    poses[3] = {"neck_c": {"rot": (0, 14, 0)}, "neck_r": {"rot": (0, 10, 8)}, "neck_l": {"rot": (0, -8, -8)}, "basin": {"rot": (0, 60, 0)}, "tail": {"rot": (0, 0, -10)}}
    poses[4] = {"neck_c": {"rot": (0, 5, 0)}, "basin": {"rot": (0, 90, 0)}}

    poses[5] = {"body": {"loc": (0.14, 0, 0.10), "rot": (0, 10, 0)}, "neck_r": {"rot": (0, 18, 0)}, "neck_l": {"rot": (0, -14, 0)}, "basin": {"rot": (0, 45, 0)}}
    poses[6] = {"body": {"loc": (0.26, 0, -0.04), "rot": (0, 16, 0)}, "neck_r": {"rot": (0, -14, 0)}, "neck_l": {"rot": (0, 18, 0)}, "basin": {"rot": (0, 90, 0)}}
    poses[7] = {"body": {"loc": (0.14, 0, 0.08), "rot": (0, 8, 0)}, "tail": {"rot": (0, 0, 20)}, "basin": {"rot": (0, 135, 0)}}
    poses[8] = {"body": {"loc": (0.04, 0, 0.0)}, "basin": {"rot": (0, 180, 0)}}

    poses[9] = {"body": {"loc": (-0.12, 0, -0.08), "rot": (0, -10, 0)}, "neck_c": {"rot": (0, -22, 0)}, "neck_r": {"rot": (-12, -24, 0)}, "neck_l": {"rot": (12, -24, 0)}, "basin": {"rot": (0, 40, 0)}}
    poses[10] = {"body": {"loc": (-0.20, 0, -0.14), "rot": (0, -16, 0)}, "neck_c": {"rot": (0, -34, 0)}, "neck_r": {"rot": (-20, -36, 0)}, "neck_l": {"rot": (20, -36, 0)}, "basin": {"rot": (0, 80, 0)}}
    poses[11] = {"body": {"loc": (-0.24, 0, -0.16), "rot": (0, -20, 0)}, "neck_c": {"rot": (0, -40, 0)}, "neck_r": {"rot": (-24, -44, 0)}, "neck_l": {"rot": (24, -44, 0)}, "basin": {"rot": (0, 125, 0)}}
    poses[12] = {"body": {"loc": (-0.28, 0, -0.18), "rot": (0, -22, 0)}, "neck_c": {"rot": (0, -44, 0)}, "neck_r": {"rot": (-26, -48, 0)}, "neck_l": {"rot": (26, -48, 0)}, "basin": {"rot": (0, 170, 0)}}

    poses[13] = {"body": {"loc": (0.18, 0, 0.06), "rot": (0, 14, 0)}, "neck_c": {"rot": (0, 22, 0)}, "neck_r": {"rot": (0, 28, 0)}}
    poses[14] = {"body": {"loc": (0.36, 0, -0.06), "rot": (0, 24, 0)}, "neck_c": {"rot": (0, 42, 0)}, "neck_r": {"rot": (0, 46, 0)}, "neck_l": {"rot": (0, 32, 0)}}
    poses[15] = {"body": {"loc": (0.28, 0, -0.04), "rot": (0, 18, 0)}, "neck_c": {"rot": (0, 32, 0)}, "neck_r": {"rot": (0, 36, 0)}}
    poses[16] = {"body": {"loc": (0.10, 0, 0.0)}, "neck_c": {"rot": (0, 12, 0)}}

    poses[17] = {"neck_c": {"rot": (0, -24, 0)}, "neck_r": {"rot": (-18, -26, 0)}, "neck_l": {"rot": (18, -26, 0)}, "basin": {"rot": (0, 70, 0)}}
    poses[18] = {"body": {"loc": (0, 0, 0.10)}, "neck_c": {"rot": (0, -34, 0)}, "neck_r": {"rot": (-26, -34, 0)}, "neck_l": {"rot": (26, -34, 0)}, "basin": {"rot": (0, 150, 0)}}
    poses[19] = {"body": {"loc": (0.08, 0, 0.08)}, "neck_c": {"rot": (0, -28, 0)}, "neck_r": {"rot": (-22, -28, 0)}, "neck_l": {"rot": (22, -28, 0)}, "basin": {"rot": (0, 230, 0)}}
    poses[20] = {"body": {"loc": (0.04, 0, 0.02)}, "basin": {"rot": (0, 290, 0)}}

    poses[21] = {"body": {"loc": (-0.20, 0, 0.04), "rot": (0, -14, -10)}, "neck_c": {"rot": (0, -20, 0)}}
    poses[22] = {"body": {"loc": (-0.34, 0, -0.02), "rot": (0, -22, -16)}, "neck_c": {"rot": (0, -28, 0)}, "neck_r": {"rot": (-18, -20, 0)}, "neck_l": {"rot": (18, -20, 0)}}
    poses[23] = {"body": {"loc": (-0.18, 0, -0.02), "rot": (0, -12, -8)}}
    poses[24] = {"body": {"loc": (-0.06, 0, 0.0), "rot": (0, -4, 0)}}

    poses[25] = {"body": {"loc": (0, 0, -0.25), "rot": (0, 24, 0)}, "neck_c": {"rot": (0, 34, 0)}, "neck_r": {"rot": (0, 38, 0)}, "neck_l": {"rot": (0, 38, 0)}}
    poses[26] = {"body": {"loc": (0, 0, -0.65), "rot": (0, 48, 0)}, "neck_c": {"rot": (0, 56, 0)}, "neck_r": {"rot": (20, 56, 0)}, "neck_l": {"rot": (-20, 56, 0)}}
    poses[27] = {"body": {"loc": (0, 0, -0.95), "rot": (0, 65, 0)}, "root": {"scale": (1.02, 0.45, 1.02)}}
    poses[28] = {"root": {"scale": (1.04, 0.24, 1.04), "loc": (0, 0, 0.02)}, "body": {"loc": (0, 0, -1.08), "rot": (0, 74, 0)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={bite_fx: [14, 15], venom_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r04")


# ============================================================================
# 2. THANE AUTÔMATO KHAZAD (terro_boss_fosso_r05 — Dwarven Steam-Runic King)
# ============================================================================
def build_terro_boss_fosso_r05() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.10, foot_margin_px=6.5)

    m_bronze = kit.make_toon_mat("KZ_Bronze", "#301c0e", "#613819", "#9c5f28", "#d6954b", "#ffd28c", 0.34)
    m_slate = kit.make_toon_mat("KZ_Slate", "#171a24", "#2e3447", "#4f5875", "#7d89ad", "#b0c4eb", 0.30)
    m_steel = kit.make_toon_mat("KZ_Steel", "#242830", "#495161", "#7b879e", "#b4c2d9", "#dce8ff", 0.30)
    m_rune = kit.make_toon_mat("KZ_RuneGold", "#8c3b08", "#de7812", "#ffbe2e", "#fff5b8", "#ffffff", 0.18, emissive_hex="#ffb326")

    arm = kit.create_armature("KhazadThaneBoss", rot_z_deg=-54.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("pelvis", "root", (0, 0, 1.25), (0, 0, 1.65)),
        ("torso", "pelvis", (0, 0, 1.65), (0.05, 0, 3.45)),
        ("head", "torso", (0.10, 0, 3.45), (0.25, 0, 4.35)),
        ("arm_r", "torso", (0.05, -1.18, 3.02), (0.72, -1.32, 1.68)),
        ("arm_l", "torso", (0.05, 1.18, 3.02), (0.58, 1.38, 1.88)),
        ("leg_r", "pelvis", (-0.04, -0.70, 1.25), (0.0, -0.74, 0.06)),
        ("leg_l", "pelvis", (-0.04, 0.70, 1.25), (0.0, 0.74, 0.06)),
    ])

    pelvis = kit.add_beveled_armor_plate("KZ_Pelvis", (0.0, 0.0, 1.42), (1.16, 1.56, 0.64), 0.08, mat=m_slate)
    kit.bind_to_bone(pelvis, arm, "pelvis")
    buckle = kit.add_beveled_armor_plate("KZ_BeltBuckle", (0.52, 0.0, 1.46), (0.28, 0.78, 0.44), 0.05, mat=m_bronze)
    kit.bind_to_bone(buckle, arm, "pelvis")

    for sgn, bname, side in ((-1.0, "leg_r", "R"), (1.0, "leg_l", "L")):
        y = 0.70 * sgn
        greave = kit.add_lofted_tube(f"KZ_Greave{side}", [
            ((-0.04, y, 1.38), 0.36, 0.34),
            ((0.02, y, 0.78), 0.38, 0.36),
            ((0.04, y, 0.28), 0.36, 0.34),
        ], 10, mat=m_slate)
        kit.bind_to_bone(greave, arm, bname)
        knee = kit.add_beveled_armor_plate(f"KZ_Knee{side}", (0.34, y, 0.78), (0.32, 0.52, 0.44), 0.05, mat=m_bronze)
        kit.bind_to_bone(knee, arm, bname)
        boot = kit.add_beveled_armor_plate(f"KZ_Boot{side}", (0.14, y, 0.22), (0.98, 0.62, 0.44), 0.07, mat=m_bronze)
        kit.bind_to_bone(boot, arm, bname)

    # Broad Barrel Bronze & Slate Cuirass + Glowing Anvil Chest Core + Twin Steam Tanks
    cuirass = kit.add_beveled_armor_plate("KZ_Cuirass", (0.0, 0.0, 2.62), (1.34, 1.88, 1.72), 0.14, (0, 4, 0), taper_top_x=0.88, mat=m_slate)
    kit.bind_to_bone(cuirass, arm, "torso")
    breast = kit.add_beveled_armor_plate("KZ_Breastplate", (0.22, 0.0, 2.75), (1.10, 1.54, 1.24), 0.10, taper_top_x=0.92, mat=m_bronze)
    kit.bind_to_bone(breast, arm, "torso")
    anvil_core = kit.add_beveled_armor_plate("KZ_AnvilCore", (0.76, 0.0, 2.58), (0.20, 0.62, 0.56), 0.04, mat=m_rune)
    kit.bind_to_bone(anvil_core, arm, "torso")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        pauldron = kit.add_beveled_armor_plate(
            f"KZ_Pauldron{sname}", (0.04, 1.20 * sgn, 3.28), (1.16, 0.86, 0.78), 0.09,
            rot_deg=(16 * sgn, 0, 0), taper_top_x=0.72, mat=m_bronze
        )
        kit.bind_to_bone(pauldron, arm, "torso")
        p_rune = kit.add_beveled_armor_plate(f"KZ_PauldronRune{sname}", (0.54, 1.20 * sgn, 3.24), (0.16, 0.54, 0.22), 0.02, mat=m_rune)
        kit.bind_to_bone(p_rune, arm, "torso")
        boiler = kit.add_lofted_tube(f"KZ_Boiler{sname}", [
            ((-0.58, 0.56 * sgn, 2.55), 0.28, 0.28),
            ((-0.78, 0.60 * sgn, 3.55), 0.26, 0.26),
            ((-0.86, 0.62 * sgn, 4.32), 0.18, 0.18),
        ], 10, mat=m_bronze)
        kit.bind_to_bone(boiler, arm, "torso")
        cap_b = kit.add_dome_or_orb(f"KZ_BoilerCap{sname}", (-0.86, 0.62 * sgn, 4.36), (0.20, 0.20, 0.14), 8, 6, mat=m_rune)
        kit.bind_to_bone(cap_b, arm, "torso")

    # Regal Khazad Crown-Helm + Glowing Visor + Iconic Braided Steel Dwarven Beard
    helm = kit.add_beveled_armor_plate("KZ_Helm", (0.24, 0.0, 3.84), (0.94, 0.94, 0.86), 0.09, taper_top_x=0.82, mat=m_bronze)
    kit.bind_to_bone(helm, arm, "head")
    crown = kit.add_beveled_armor_plate("KZ_Crown", (0.26, 0.0, 4.32), (0.76, 0.82, 0.34), 0.05, taper_top_x=0.65, mat=m_steel)
    kit.bind_to_bone(crown, arm, "head")
    visor = kit.add_beveled_armor_plate("KZ_Visor", (0.68, 0.0, 3.84), (0.18, 0.64, 0.20), 0.03, mat=m_rune)
    kit.bind_to_bone(visor, arm, "head")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        horn = kit.add_spike_or_claw(f"KZ_CrownHorn{sname}", (0.20, 0.44 * sgn, 4.18), (-0.18, 0.34 * sgn, 0.54), 0.13, 6, mat=m_steel)
        kit.bind_to_bone(horn, arm, "head")
    for bi, (bz, bw, bh) in enumerate(((3.42, 0.84, 0.34), (3.08, 0.72, 0.34), (2.76, 0.46, 0.32))):
        beard_tier = kit.add_beveled_armor_plate(f"KZ_BeardTier{bi}", (0.68 - bi * 0.02, 0.0, bz), (0.28, bw, bh), 0.04, mat=m_steel if bi != 1 else m_bronze)
        kit.bind_to_bone(beard_tier, arm, "head")

    # RIGHT ARM: Monumental Runic Khazad Great-Hammer
    upper_r = kit.add_lofted_tube("KZ_ArmR", [
        ((0.08, -1.18, 2.98), 0.32, 0.30),
        ((0.42, -1.32, 2.28), 0.30, 0.28),
        ((0.76, -1.30, 1.72), 0.32, 0.30),
    ], 10, mat=m_slate)
    kit.bind_to_bone(upper_r, arm, "arm_r")
    shaft = kit.add_lofted_tube("KZ_HammerShaft", [
        ((0.45, -1.32, 1.15), 0.12, 0.12),
        ((1.05, -1.30, 2.15), 0.12, 0.12),
        ((1.65, -1.26, 3.15), 0.14, 0.14),
    ], 8, mat=m_bronze)
    kit.bind_to_bone(shaft, arm, "arm_r")
    hammer_head = kit.add_beveled_armor_plate("KZ_HammerHead", (1.68, -1.26, 3.22), (1.08, 0.78, 0.76), 0.09, (0, 24, 0), mat=m_steel)
    kit.bind_to_bone(hammer_head, arm, "arm_r")
    hammer_rune = kit.add_beveled_armor_plate("KZ_HammerRune", (2.14, -1.26, 3.04), (0.16, 0.56, 0.52), 0.03, (0, 24, 0), mat=m_rune)
    kit.bind_to_bone(hammer_rune, arm, "arm_r")

    # LEFT ARM: Towering Hexagonal Bronze Rune Tower-Shield
    upper_l = kit.add_lofted_tube("KZ_ArmL", [
        ((0.08, 1.18, 2.98), 0.32, 0.30),
        ((0.42, 1.34, 2.34), 0.30, 0.28),
        ((0.68, 1.38, 1.88), 0.32, 0.30),
    ], 10, mat=m_slate)
    kit.bind_to_bone(upper_l, arm, "arm_l")
    shield = kit.add_beveled_armor_plate("KZ_TowerShield", (0.98, 1.40, 2.02), (0.28, 1.24, 1.68), 0.08, (0, 10, -24), taper_top_y=0.78, mat=m_bronze)
    kit.bind_to_bone(shield, arm, "arm_l")
    shield_trim = kit.add_beveled_armor_plate("KZ_ShieldRune", (1.10, 1.44, 2.04), (0.14, 0.56, 0.86), 0.03, (0, 10, -24), mat=m_rune)
    kit.bind_to_bone(shield_trim, arm, "arm_l")

    slam_fx = kit.add_crescent_arc(
        "KZ_HammerArcFX", radius_outer=1.96, radius_inner=1.20, arc_deg_start=-48, arc_deg_end=76,
        thickness=0.12, center=(1.55, -0.26, 2.38), rot_deg=(12, 16, -6), mat=m_rune
    )
    kit.bind_to_bone(slam_fx, arm, "root")
    ring_fx = kit.add_torus_ring("KZ_AnvilRingFX", (1.58, -0.14, 2.55), 0.84, 0.12, (62, 16, -20), 20, 6, mat=m_rune)
    kit.bind_to_bone(ring_fx, arm, "root")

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

    kit.set_constant_keyframes(arm, poses, object_visibility={slam_fx: [14, 15], ring_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r05")


# ============================================================================
# 3. ARBÓREA ANCESTRAL (terro_boss_fosso_r06 — Ancient Twisted Spirit Ent)
# ============================================================================
def build_terro_boss_fosso_r06() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.08, foot_margin_px=6.5)

    m_bark = kit.make_toon_mat("AR_Bark", "#1a120f", "#36241c", "#5e4030", "#8f674d", "#91f2d2", 0.30)
    m_moss = kit.make_toon_mat("AR_Moss", "#11291e", "#1f5238", "#358756", "#68c484", "#a8f5c0", 0.32)
    m_cyan = kit.make_toon_mat("AR_SpiritCyan", "#0d6e66", "#1ec4b3", "#66ffe8", "#dbfff9", "#ffffff", 0.18, emissive_hex="#47ffdf")
    m_amber = kit.make_toon_mat("AR_AmberCore", "#7a330a", "#c96114", "#ffa62b", "#ffefb3", "#ffffff", 0.18, emissive_hex="#ff9d24")

    arm = kit.create_armature("ArboreaBoss", rot_z_deg=-48.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("trunk", "root", (0, 0, 0.42), (0, 0, 3.15)),
        ("crown", "trunk", (0, 0, 3.15), (0, 0, 4.75)),
        ("arm_r", "trunk", (0, -0.82, 2.55), (0.65, -1.65, 1.35)),
        ("arm_l", "trunk", (0, 0.82, 2.55), (0.65, 1.65, 1.35)),
        ("wisps", "crown", (0, 0, 3.45), (0, 0, 4.35)),
    ])

    # 5 Twisted Buttress Roots planted cleanly at Z=0.0
    for ri, ang_deg in enumerate((0, 72, 144, 216, 288)):
        a = math.radians(ang_deg)
        rt = kit.add_lofted_tube(f"AR_Root{ri}", [
            ((math.cos(a) * 0.28, math.sin(a) * 0.28, 0.76), 0.34, 0.32),
            ((math.cos(a) * 0.88, math.sin(a) * 0.88, 0.36), 0.26, 0.24),
            ((math.cos(a) * 1.48, math.sin(a) * 1.48, 0.12), 0.12, 0.12),
        ], 8, mat=m_bark)
        kit.bind_to_bone(rt, arm, "root")

    # Gnarled Hollow Bark Trunk + Glowing Amber Spirit Heart
    trunk = kit.add_lofted_tube("AR_Trunk", [
        ((0.0, 0.0, 0.14), 0.76, 0.70),
        ((-0.14, 0.0, 1.18), 0.62, 0.56),
        ((0.06, 0.0, 2.25), 0.74, 0.68),
        ((0.12, 0.0, 3.22), 0.84, 0.78),
    ], 12, mat=m_bark)
    kit.bind_to_bone(trunk, arm, "trunk")

    heart = kit.add_dome_or_orb("AR_SpiritHeart", (0.58, 0.0, 2.02), (0.28, 0.30, 0.42), 10, 8, mat=m_amber)
    kit.bind_to_bone(heart, arm, "trunk")
    for ri, ry in enumerate((-0.34, 0.34)):
        rib = kit.add_spike_or_claw(f"AR_Rib{ri}", (0.48, ry, 1.62), (0.14, -ry * 0.4, 0.82), 0.13, 6, curve_mid=(0.14, 0.0, 0.0), mat=m_bark)
        kit.bind_to_bone(rib, arm, "trunk")

    # Ancient Bark Visage + Moss Brows + Cyan Spirit Eyes
    brow = kit.add_dome_or_orb("AR_MossBrow", (0.64, 0.0, 3.06), (0.42, 0.74, 0.26), 10, 6, mat=m_moss)
    kit.bind_to_bone(brow, arm, "trunk")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye = kit.add_dome_or_orb(f"AR_Eye{sname}", (0.74, 0.26 * sgn, 2.86), (0.14, 0.11, 0.09), 8, 6, mat=m_cyan)
        kit.bind_to_bone(eye, arm, "trunk")

    # Sprawling Gnarled Antler Branch Crown + Lush Moss Foliage Clusters + Spirit Blossoms
    for bi, (bx, by, tx, ty, tz) in enumerate((
        (0.0, 0.0, -0.15, 0.0, 1.68),
        (0.18, -0.45, 0.55, -1.15, 1.38),
        (0.18, 0.45, 0.55, 1.15, 1.38),
        (-0.35, -0.35, -0.95, -0.85, 1.45),
        (-0.35, 0.35, -0.95, 0.85, 1.45),
    )):
        br = kit.add_spike_or_claw(
            f"AR_Antler{bi}", (bx, by, 3.15), (tx, ty, tz), 0.24, 7,
            curve_mid=(tx * 0.15, ty * 0.15, 0.24), mat=m_bark
        )
        kit.bind_to_bone(br, arm, "crown")

    moss_clouds = [
        (0.0, 0.0, 4.15, 1.24, 1.24, 0.62),
        (0.45, -0.88, 3.92, 0.78, 0.78, 0.52),
        (0.45, 0.88, 3.92, 0.78, 0.78, 0.52),
        (-0.68, -0.58, 4.02, 0.84, 0.84, 0.54),
        (-0.68, 0.58, 4.02, 0.84, 0.84, 0.54),
        (0.0, 0.0, 4.62, 0.68, 0.68, 0.44),
    ]
    for mi, (mx, my, mz, rx, ry, rz) in enumerate(moss_clouds):
        foli = kit.add_dome_or_orb(f"AR_Foliage{mi}", (mx, my, mz), (rx, ry, rz), 12, 8, mat=m_moss)
        kit.bind_to_bone(foli, arm, "crown")

    for li, ang_deg in enumerate((-75, -25, 25, 75, 145, 215)):
        a = math.radians(ang_deg)
        lx, ly = math.cos(a) * 1.18, math.sin(a) * 1.18
        vine = kit.add_spike_or_claw(f"AR_Vine{li}", (lx, ly, 3.65), (0.0, 0.0, -0.56), 0.04, 5, mat=m_moss)
        kit.bind_to_bone(vine, arm, "crown")
        blos = kit.add_dome_or_orb(f"AR_Blossom{li}", (lx, ly, 3.05), (0.14, 0.14, 0.16), 8, 6, mat=m_cyan if li % 2 == 0 else m_amber)
        kit.bind_to_bone(blos, arm, "crown")

    # Long Articulated Wooden Root-Branch Arms + Triple Claw-Branches
    for sgn, bname, side in ((-1.0, "arm_r", "R"), (1.0, "arm_l", "L")):
        y = 0.82 * sgn
        limb = kit.add_lofted_tube(f"AR_Arm{side}", [
            ((0.08, y, 2.55), 0.30, 0.28),
            ((0.40, y * 1.62, 2.02), 0.24, 0.22),
            ((0.72, y * 1.88, 1.32), 0.28, 0.26),
        ], 10, mat=m_bark)
        kit.bind_to_bone(limb, arm, bname)
        m_pad = kit.add_dome_or_orb(f"AR_ArmMoss{side}", (0.18, y * 1.22, 2.68), (0.42, 0.44, 0.26), 10, 6, mat=m_moss)
        kit.bind_to_bone(m_pad, arm, bname)
        for ci, (cy, cz) in enumerate(((-0.14, -0.34), (0.14, -0.34), (0.0, -0.44))):
            claw = kit.add_spike_or_claw(f"AR_BranchClaw{side}_{ci}", (0.76, y * 1.88 + cy, 1.24), (0.34, cy * 0.4, cz), 0.09, 5, mat=m_bark)
            kit.bind_to_bone(claw, arm, bname)

    for oi, (ox, oy, oz) in enumerate(((1.55, -0.82, 3.55), (-1.38, -0.92, 3.35), (0.85, 1.48, 3.65))):
        wisp = kit.add_dome_or_orb(f"AR_Wisp{oi}", (ox, oy, oz), (0.18, 0.18, 0.18), 8, 6, mat=m_cyan if oi != 1 else m_amber)
        kit.bind_to_bone(wisp, arm, "wisps")

    lash_fx = kit.add_crescent_arc(
        "AR_BranchArcFX", radius_outer=1.94, radius_inner=1.20, arc_deg_start=-46, arc_deg_end=76,
        thickness=0.12, center=(1.38, -0.18, 2.25), rot_deg=(12, 16, -6), mat=m_cyan
    )
    kit.bind_to_bone(lash_fx, arm, "root")
    root_fx = kit.add_torus_ring("AR_RootRingFX", (1.42, -0.06, 2.98), 0.86, 0.12, (62, 18, -22), 20, 6, mat=m_cyan)
    kit.bind_to_bone(root_fx, arm, "root")

    poses = {}
    poses[1] = {"wisps": {"rot": (0, 0, 0)}}
    poses[2] = {"trunk": {"loc": (0, 0, -0.08)}, "crown": {"scale": (1.05, 0.95, 1.05)}, "wisps": {"rot": (0, 45, 0)}}
    poses[3] = {"trunk": {"loc": (0, 0, -0.14)}, "crown": {"scale": (1.08, 0.92, 1.08)}, "wisps": {"rot": (0, 90, 0)}}
    poses[4] = {"trunk": {"loc": (0, 0, -0.05)}, "wisps": {"rot": (0, 135, 0)}}

    poses[5] = {"trunk": {"loc": (0.12, 0, 0.10), "rot": (0, 10, 0)}, "arm_r": {"rot": (0, -22, 0)}, "arm_l": {"rot": (0, 22, 0)}, "wisps": {"rot": (0, 60, 0)}}
    poses[6] = {"trunk": {"loc": (0.24, 0, -0.04), "rot": (0, 16, 0)}, "arm_r": {"rot": (0, 20, 0)}, "arm_l": {"rot": (0, -20, 0)}, "wisps": {"rot": (0, 120, 0)}}
    poses[7] = {"trunk": {"loc": (0.12, 0, 0.10), "rot": (0, 8, 0)}, "wisps": {"rot": (0, 180, 0)}}
    poses[8] = {"trunk": {"loc": (0.04, 0, 0.0)}, "wisps": {"rot": (0, 240, 0)}}

    poses[9] = {"trunk": {"loc": (-0.12, 0, -0.10), "rot": (0, -10, 0)}, "arm_r": {"rot": (0, -34, 0)}, "arm_l": {"rot": (0, -34, 0)}, "wisps": {"rot": (0, 75, 0), "scale": (1.16, 1.16, 1.16)}}
    poses[10] = {"trunk": {"loc": (-0.20, 0, -0.18), "rot": (0, -16, 0)}, "arm_r": {"rot": (0, -56, 0)}, "arm_l": {"rot": (0, -56, 0)}, "wisps": {"rot": (0, 150, 0), "scale": (1.26, 1.26, 1.26)}}
    poses[11] = {"trunk": {"loc": (-0.24, 0, -0.20), "rot": (0, -20, 0)}, "arm_r": {"rot": (0, -68, 0)}, "arm_l": {"rot": (0, -68, 0)}, "wisps": {"rot": (0, 225, 0), "scale": (1.32, 1.32, 1.32)}}
    poses[12] = {"trunk": {"loc": (-0.26, 0, -0.22), "rot": (0, -22, 0)}, "arm_r": {"rot": (0, -76, 0)}, "arm_l": {"rot": (0, -76, 0)}, "wisps": {"rot": (0, 300, 0), "scale": (1.36, 1.36, 1.36)}}

    poses[13] = {"trunk": {"loc": (0.18, 0, 0.06), "rot": (0, 12, 0)}, "arm_r": {"rot": (0, 28, 0)}, "arm_l": {"rot": (0, 24, 0)}}
    poses[14] = {"trunk": {"loc": (0.36, 0, -0.12), "rot": (0, 24, 0)}, "arm_r": {"rot": (0, 62, 0)}, "arm_l": {"rot": (0, 56, 0)}}
    poses[15] = {"trunk": {"loc": (0.28, 0, -0.08), "rot": (0, 18, 0)}, "arm_r": {"rot": (0, 48, 0)}, "arm_l": {"rot": (0, 44, 0)}}
    poses[16] = {"trunk": {"loc": (0.10, 0, -0.02)}, "arm_r": {"rot": (0, 16, 0)}}

    poses[17] = {"trunk": {"loc": (0, 0, 0.14)}, "arm_r": {"rot": (-24, -44, 0)}, "arm_l": {"rot": (24, -44, 0)}, "wisps": {"rot": (0, 80, 0)}}
    poses[18] = {"trunk": {"loc": (0.08, 0, 0.22)}, "arm_r": {"rot": (-34, -64, 0)}, "arm_l": {"rot": (34, -64, 0)}, "wisps": {"rot": (0, 175, 0), "scale": (1.30, 1.30, 1.30)}}
    poses[19] = {"trunk": {"loc": (0.12, 0, 0.20)}, "arm_r": {"rot": (-30, -58, 0)}, "arm_l": {"rot": (30, -58, 0)}, "wisps": {"rot": (0, 270, 0), "scale": (1.34, 1.34, 1.34)}}
    poses[20] = {"trunk": {"loc": (0.04, 0, 0.08)}, "wisps": {"rot": (0, 330, 0)}}

    poses[21] = {"trunk": {"loc": (-0.20, 0, 0.04), "rot": (0, -16, -10)}}
    poses[22] = {"trunk": {"loc": (-0.34, 0, -0.04), "rot": (0, -26, -16)}, "arm_r": {"rot": (22, -24, 0)}, "arm_l": {"rot": (-22, -24, 0)}}
    poses[23] = {"trunk": {"loc": (-0.18, 0, -0.02), "rot": (0, -14, -8)}}
    poses[24] = {"trunk": {"loc": (-0.06, 0, 0.0), "rot": (0, -4, 0)}}

    poses[25] = {"trunk": {"loc": (0, 0, -0.25), "rot": (0, 26, 0)}, "crown": {"scale": (1.08, 0.78, 1.08)}}
    poses[26] = {"trunk": {"loc": (0, 0, -0.68), "rot": (0, 52, 0)}, "crown": {"scale": (1.14, 0.54, 1.14)}}
    poses[27] = {"trunk": {"loc": (0, 0, -1.05), "rot": (0, 68, 0)}, "root": {"scale": (1.02, 0.46, 1.02)}, "wisps": {"scale": (0.2, 0.2, 0.2)}}
    poses[28] = {"root": {"scale": (1.05, 0.25, 1.05), "loc": (0, 0, 0.02)}, "trunk": {"loc": (0, 0, -1.18), "rot": (0, 76, 0)}, "wisps": {"scale": (0.02, 0.02, 0.02)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={lash_fx: [14, 15], root_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r06")


# ============================================================================
# 4. IGNISAUR CINZENTO (terro_boss_fosso_r07 — Wingless Volcanic Ash Rex Wyrm)
# ============================================================================
def build_terro_boss_fosso_r07() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.14, foot_margin_px=6.5)

    m_ash = kit.make_toon_mat("IG_AshHide", "#1a181c", "#333038", "#57535e", "#878291", "#ff9466", 0.32)
    m_obs = kit.make_toon_mat("IG_Obsidian", "#121017", "#241f2e", "#3e364f", "#64587d", "#ffad80", 0.30)
    m_bone = kit.make_toon_mat("IG_Bone", "#453b32", "#7d6c5a", "#bdab93", "#f0e4d0", "#ffffff", 0.24)
    m_magma = kit.make_toon_mat("IG_Magma", "#851605", "#db3b0d", "#ff821c", "#ffe994", "#ffffff", 0.18, emissive_hex="#ff6a14")

    arm = kit.create_armature("IgnisaurBoss", rot_z_deg=-40.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("body", "root", (-0.35, 0, 1.55), (0.65, 0, 2.38)),
        ("neck", "body", (0.65, 0, 2.38), (1.05, 0, 3.25)),
        ("head", "neck", (1.05, 0, 3.25), (1.88, 0, 3.45)),
        ("jaw", "head", (1.12, 0, 2.95), (1.82, 0, 2.65)),
        ("tail", "body", (-0.55, 0, 1.50), (-1.95, 0, 1.95)),
        ("arm_r", "body", (0.62, -0.68, 2.15), (1.05, -0.78, 1.45)),
        ("arm_l", "body", (0.62, 0.68, 2.15), (1.05, 0.78, 1.45)),
        ("leg_r", "root", (-0.18, -0.66, 1.55), (-0.08, -0.70, 0.06)),
        ("leg_l", "root", (-0.18, 0.66, 1.55), (-0.08, 0.70, 0.06)),
    ])

    # Grounded Heavy Digitigrade Dinosaur Hind Legs (Z=0.0)
    for sgn, bname, side in ((-1.0, "leg_r", "R"), (1.0, "leg_l", "L")):
        y = 0.66 * sgn
        thigh = kit.add_lofted_tube(f"IG_Thigh{side}", [
            ((-0.18, y, 1.55), 0.44, 0.38),
            ((-0.34, y, 0.88), 0.34, 0.30),
            ((-0.08, y, 0.24), 0.30, 0.26),
        ], 10, mat=m_ash)
        kit.bind_to_bone(thigh, arm, bname)
        foot = kit.add_beveled_armor_plate(f"IG_Foot{side}", (0.04, y, 0.16), (0.88, 0.56, 0.32), 0.05, mat=m_obs)
        kit.bind_to_bone(foot, arm, bname)
        for ci, cy in enumerate((-0.16, 0.0, 0.16)):
            claw = kit.add_spike_or_claw(f"IG_FootClaw{side}_{ci}", (0.44, y + cy, 0.14), (0.32, 0.0, -0.06), 0.07, 5, mat=m_bone)
            kit.bind_to_bone(claw, arm, bname)

    # Massive Hunched Volcanic Saurian Torso + Magma Chest Cracks + Dorsal Plates
    torso = kit.add_lofted_tube("IG_Torso", [
        ((-0.65, 0.0, 1.55), 0.68, 0.64),
        ((0.05, 0.0, 1.98), 0.84, 0.78),
        ((0.72, 0.0, 2.48), 0.82, 0.76),
    ], 12, mat=m_ash)
    kit.bind_to_bone(torso, arm, "body")
    magma_chest = kit.add_dome_or_orb("IG_MagmaChest", (0.86, 0.0, 2.18), (0.48, 0.48, 0.52), 10, 8, mat=m_magma)
    kit.bind_to_bone(magma_chest, arm, "body")
    chest_armor = kit.add_beveled_armor_plate("IG_ChestRibs", (0.94, 0.0, 2.24), (0.24, 0.84, 0.86), 0.04, mat=m_obs)
    kit.bind_to_bone(chest_armor, arm, "body")

    # Stepped Obsidian & Magma Dorsal Spine Plates down back + Armored Sweeping Tail
    for di, (dx, dz, dh) in enumerate(((-0.52, 2.25, 0.74), (-0.12, 2.75, 0.92), (0.28, 3.05, 0.86), (0.64, 3.35, 0.68))):
        plate = kit.add_beveled_armor_plate(
            f"IG_SpinePlate{di}", (dx, 0.0, dz), (0.46, 0.16, dh), 0.04,
            rot_deg=(0, -24, 0), taper_top_x=0.22, mat=m_magma if di % 2 else m_obs
        )
        kit.bind_to_bone(plate, arm, "body" if di < 3 else "neck")

    tail = kit.add_lofted_tube("IG_Tail", [
        ((-0.58, 0.0, 1.52), 0.52, 0.48),
        ((-1.28, -0.12, 1.48), 0.34, 0.32),
        ((-1.92, -0.20, 1.92), 0.18, 0.16),
    ], 10, mat=m_ash)
    kit.bind_to_bone(tail, arm, "tail")
    tail_mace = kit.add_beveled_armor_plate("IG_TailMace", (-1.98, -0.20, 2.02), (0.46, 0.42, 0.42), 0.06, mat=m_obs)
    kit.bind_to_bone(tail_mace, arm, "tail")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        tsp = kit.add_spike_or_claw(f"IG_TailSpike{sname}", (-2.00, -0.20 + 0.18 * sgn, 2.04), (-0.28, 0.16 * sgn, 0.24), 0.09, 5, mat=m_bone)
        kit.bind_to_bone(tsp, arm, "tail")

    # Thick Saurian Neck + Giant Armored Ash-Rex Skull + Swept Horns + Tooth-Lined Magma Maw
    neck = kit.add_lofted_tube("IG_Neck", [
        ((0.58, 0.0, 2.38), 0.62, 0.56),
        ((0.88, 0.0, 2.86), 0.54, 0.48),
        ((1.12, 0.0, 3.30), 0.50, 0.44),
    ], 10, mat=m_ash)
    kit.bind_to_bone(neck, arm, "neck")
    skull = kit.add_beveled_armor_plate("IG_Skull", (1.42, 0.0, 3.46), (1.08, 0.84, 0.62), 0.08, (0, 6, 0), taper_top_x=0.72, mat=m_obs)
    kit.bind_to_bone(skull, arm, "head")
    snout = kit.add_beveled_armor_plate("IG_Snout", (1.92, 0.0, 3.36), (0.58, 0.58, 0.44), 0.06, taper_top_x=0.65, mat=m_ash)
    kit.bind_to_bone(snout, arm, "head")
    jaw = kit.add_beveled_armor_plate("IG_Jaw", (1.58, 0.0, 2.84), (0.94, 0.64, 0.28), 0.05, (0, 18, 0), taper_top_x=0.72, mat=m_ash)
    kit.bind_to_bone(jaw, arm, "jaw")
    maw_glow = kit.add_dome_or_orb("IG_MawGlow", (1.54, 0.0, 3.08), (0.28, 0.24, 0.18), 8, 6, mat=m_magma)
    kit.bind_to_bone(maw_glow, arm, "head")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye = kit.add_dome_or_orb(f"IG_Eye{sname}", (1.52, 0.34 * sgn, 3.56), (0.14, 0.10, 0.09), 8, 6, mat=m_magma)
        kit.bind_to_bone(eye, arm, "head")
        horn = kit.add_spike_or_claw(f"IG_SkullHorn{sname}", (1.08, 0.32 * sgn, 3.68), (-0.68, 0.24 * sgn, 0.64), 0.14, 6, mat=m_bone)
        kit.bind_to_bone(horn, arm, "head")
        for ti, tx in enumerate((1.52, 1.78, 2.02)):
            ut = kit.add_spike_or_claw(f"IG_UTooth{sname}_{ti}", (tx, 0.24 * sgn, 3.16), (0.04, 0.0, -0.22), 0.06, 5, mat=m_bone)
            kit.bind_to_bone(ut, arm, "head")

    # Short Vicious Clawed Forelimbs (Wingless Predator Silhouette)
    for sgn, bname, side in ((-1.0, "arm_r", "R"), (1.0, "arm_l", "L")):
        y = 0.68 * sgn
        fore = kit.add_lofted_tube(f"IG_Arm{side}", [
            ((0.62, y, 2.15), 0.24, 0.22),
            ((0.92, y * 1.14, 1.72), 0.20, 0.18),
            ((1.14, y * 1.12, 1.46), 0.18, 0.16),
        ], 8, mat=m_obs)
        kit.bind_to_bone(fore, arm, bname)
        for ci, cy in enumerate((-0.08, 0.0, 0.08)):
            cl = kit.add_spike_or_claw(f"IG_HandClaw{side}_{ci}", (1.16, y * 1.12 + cy, 1.44), (0.28, 0.0, -0.18), 0.06, 5, mat=m_bone)
            kit.bind_to_bone(cl, arm, bname)

    jaw_fx = kit.add_crescent_arc(
        "IG_JawArcFX", radius_outer=1.88, radius_inner=1.14, arc_deg_start=-50, arc_deg_end=72,
        thickness=0.12, center=(1.68, -0.16, 2.75), rot_deg=(12, 18, -6), mat=m_magma
    )
    kit.bind_to_bone(jaw_fx, arm, "root")
    ash_fx = kit.add_torus_ring("IG_AshRingFX", (1.76, -0.08, 3.05), 0.78, 0.12, (62, 18, -22), 20, 6, mat=m_magma)
    kit.bind_to_bone(ash_fx, arm, "root")

    poses = {}
    poses[1] = {}
    poses[2] = {"body": {"loc": (0, 0, -0.08), "rot": (0, 6, 0)}, "jaw": {"rot": (0, 14, 0)}, "tail": {"rot": (0, 6, 12)}}
    poses[3] = {"body": {"loc": (0, 0, -0.14), "rot": (0, 10, 0)}, "jaw": {"rot": (0, 22, 0)}, "tail": {"rot": (0, 10, -12)}}
    poses[4] = {"body": {"loc": (0, 0, -0.05), "rot": (0, 4, 0)}}

    poses[5] = {"body": {"loc": (0.14, 0, 0.08)}, "leg_r": {"rot": (0, -24, 0)}, "leg_l": {"rot": (0, 24, 0)}, "tail": {"rot": (0, 0, 18)}}
    poses[6] = {"body": {"loc": (0.26, 0, -0.06), "rot": (0, 10, 0)}, "leg_r": {"rot": (0, 18, 0)}, "leg_l": {"rot": (0, -18, 0)}, "tail": {"rot": (0, 0, -18)}}
    poses[7] = {"body": {"loc": (0.14, 0, 0.08)}, "leg_r": {"rot": (0, -24, 0)}, "leg_l": {"rot": (0, 24, 0)}}
    poses[8] = {"body": {"loc": (0.04, 0, -0.02)}}

    poses[9] = {"body": {"loc": (-0.14, 0, -0.10), "rot": (0, -14, 0)}, "jaw": {"rot": (0, 28, 0)}}
    poses[10] = {"body": {"loc": (-0.22, 0, -0.18), "rot": (0, -22, 0)}, "jaw": {"rot": (0, 38, 0)}}
    poses[11] = {"body": {"loc": (-0.26, 0, -0.22), "rot": (0, -26, 0)}, "jaw": {"rot": (0, 44, 0)}}
    poses[12] = {"body": {"loc": (-0.30, 0, -0.24), "rot": (0, -28, 0)}, "jaw": {"rot": (0, 48, 0)}}

    poses[13] = {"body": {"loc": (0.22, 0, 0.08), "rot": (0, 16, 0)}, "jaw": {"rot": (0, 34, 0)}}
    poses[14] = {"body": {"loc": (0.42, 0, -0.10), "rot": (0, 28, 0)}, "jaw": {"rot": (0, -8, 0)}, "tail": {"rot": (0, 0, 24)}}
    poses[15] = {"body": {"loc": (0.34, 0, -0.06), "rot": (0, 20, 0)}, "jaw": {"rot": (0, 4, 0)}}
    poses[16] = {"body": {"loc": (0.12, 0, 0.0)}}

    poses[17] = {"body": {"rot": (0, -18, 0)}, "neck": {"rot": (0, -20, 0)}, "jaw": {"rot": (0, 28, 0)}}
    poses[18] = {"body": {"loc": (0, 0, 0.14), "rot": (0, -26, 0)}, "neck": {"rot": (0, -28, 0)}, "jaw": {"rot": (0, 42, 0)}}
    poses[19] = {"body": {"loc": (0.08, 0, 0.12), "rot": (0, -22, 0)}, "neck": {"rot": (0, -24, 0)}, "jaw": {"rot": (0, 40, 0)}}
    poses[20] = {"body": {"loc": (0.04, 0, 0.04), "rot": (0, -10, 0)}}

    poses[21] = {"body": {"loc": (-0.20, 0, 0.04), "rot": (0, -14, -10)}, "head": {"rot": (0, -20, 0)}}
    poses[22] = {"body": {"loc": (-0.34, 0, -0.02), "rot": (0, -22, -16)}, "head": {"rot": (0, -28, 0)}}
    poses[23] = {"body": {"loc": (-0.18, 0, -0.02), "rot": (0, -12, -8)}}
    poses[24] = {"body": {"loc": (-0.06, 0, 0.0), "rot": (0, -4, 0)}}

    poses[25] = {"body": {"loc": (0, 0, -0.35), "rot": (0, 22, 0)}, "leg_r": {"rot": (0, 24, 0)}, "leg_l": {"rot": (0, 24, 0)}}
    poses[26] = {"body": {"loc": (0, 0, -0.82), "rot": (0, 42, 0)}, "leg_r": {"rot": (0, 52, 0)}, "leg_l": {"rot": (0, 52, 0)}}
    poses[27] = {"body": {"loc": (0, 0, -1.12), "rot": (0, 58, 0)}, "root": {"scale": (1.02, 0.45, 1.02)}}
    poses[28] = {"root": {"scale": (1.04, 0.25, 1.04), "loc": (0, 0, 0.02)}, "body": {"loc": (0, 0, -1.24), "rot": (0, 68, 0)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={jaw_fx: [14, 15], ash_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r07")


# ============================================================================
# 5. MONÓLITO PRISMÁTICO (terro_boss_fosso_r08 — Resonant Crystal Obelisk)
# ============================================================================
def build_terro_boss_fosso_r08() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.06, foot_margin_px=6.5)

    m_cryst = kit.make_toon_mat("MP_Crystal", "#1a1136", "#382370", "#6642bd", "#a57df2", "#d9c2ff", 0.34)
    m_gold = kit.make_toon_mat("MP_Gold", "#472c0b", "#8a5816", "#d4932a", "#ffd56b", "#fff0b3", 0.34)
    m_cyan = kit.make_toon_mat("MP_CyanEmis", "#0b5e73", "#1ab3d6", "#63f2ff", "#e3fdff", "#ffffff", 0.18, emissive_hex="#47ecff")
    m_mag = kit.make_toon_mat("MP_MagentaEmis", "#660b47", "#bf1985", "#ff54c3", "#ffd6f2", "#ffffff", 0.18, emissive_hex="#ff42bd")
    m_gold_em = kit.make_toon_mat("MP_GoldEmis", "#8a4a08", "#e08e16", "#ffd23d", "#fff8c7", "#ffffff", 0.18, emissive_hex="#ffcb33")

    arm = kit.create_armature("MonolitoPrismaticoBoss", rot_z_deg=-48.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("core", "root", (0, 0, 2.55), (0, 0, 3.25)),
        ("spire_top", "core", (0, 0, 3.15), (0, 0, 4.95)),
        ("spire_bot", "core", (0, 0, 2.15), (0, 0, 0.65)),
        ("ring_a", "core", (0, 0, 2.55), (0, 0, 3.05)),
        ("ring_b", "core", (0, 0, 2.55), (0, 0, 3.05)),
        ("prisms", "core", (0, 0, 2.55), (0, 0, 3.45)),
    ])

    # Suspended Radiant Prismatic Core + Golden Filigree Cradle
    core_gem = kit.add_dome_or_orb("MP_CoreGem", (0.0, 0.0, 2.65), (0.48, 0.48, 0.62), 8, 6, mat=m_gold_em)
    kit.bind_to_bone(core_gem, arm, "core")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        fin = kit.add_beveled_armor_plate(f"MP_Filigree{sname}", (0.0, 0.78 * sgn, 2.65), (0.28, 0.42, 0.96), 0.04, (0, 0, 0), mat=m_gold)
        kit.bind_to_bone(fin, arm, "core")

    # Upper & Lower Faceted Crystal Obelisk Spires (6-sided sharp pyramid prisms)
    spire_top = kit.add_lofted_tube("MP_SpireTop", [
        ((0.0, 0.0, 3.20), 0.72, 0.72),
        ((0.0, 0.0, 4.05), 0.52, 0.52),
        ((0.0, 0.0, 4.98), 0.04, 0.04),
    ], 6, mat=m_cryst, smooth=False)
    kit.bind_to_bone(spire_top, arm, "spire_top")
    crown_band = kit.add_torus_ring("MP_CrownBand", (0.0, 0.0, 3.32), 0.74, 0.09, (0, 0, 0), 12, 5, mat=m_gold)
    kit.bind_to_bone(crown_band, arm, "spire_top")
    for ci, ang_deg in enumerate((0, 120, 240)):
        a = math.radians(ang_deg)
        rune = kit.add_beveled_armor_plate(
            f"MP_TopRune{ci}", (math.cos(a) * 0.56, math.sin(a) * 0.56, 3.78), (0.14, 0.14, 0.64), 0.02, mat=m_cyan if ci == 0 else m_mag
        )
        kit.bind_to_bone(rune, arm, "spire_top")

    spire_bot = kit.add_lofted_tube("MP_SpireBot", [
        ((0.0, 0.0, 2.08), 0.66, 0.66),
        ((0.0, 0.0, 1.35), 0.44, 0.44),
        ((0.0, 0.0, 0.65), 0.04, 0.04),
    ], 6, mat=m_cryst, smooth=False)
    kit.bind_to_bone(spire_bot, arm, "spire_bot")
    bot_band = kit.add_torus_ring("MP_BotBand", (0.0, 0.0, 1.96), 0.68, 0.08, (0, 0, 0), 12, 5, mat=m_gold)
    kit.bind_to_bone(bot_band, arm, "spire_bot")

    # Two Intersecting Golden Astrolabe Gyro-Rings with Crystal Nodes
    ring_a = kit.add_torus_ring("MP_GyroA", (0.0, 0.0, 2.65), 1.34, 0.09, (52, 24, 0), 22, 6, mat=m_gold)
    kit.bind_to_bone(ring_a, arm, "ring_a")
    node_a0 = kit.add_dome_or_orb("MP_NodeA0", (1.34, 0.0, 2.65), (0.16, 0.16, 0.16), 8, 6, mat=m_cyan)
    kit.bind_to_bone(node_a0, arm, "ring_a")
    node_a1 = kit.add_dome_or_orb("MP_NodeA1", (-1.34, 0.0, 2.65), (0.16, 0.16, 0.16), 8, 6, mat=m_cyan)
    kit.bind_to_bone(node_a1, arm, "ring_a")

    ring_b = kit.add_torus_ring("MP_GyroB", (0.0, 0.0, 2.65), 1.08, 0.08, (-48, 32, 20), 20, 6, mat=m_gold)
    kit.bind_to_bone(ring_b, arm, "ring_b")
    node_b0 = kit.add_dome_or_orb("MP_NodeB0", (0.0, 1.08, 2.65), (0.15, 0.15, 0.15), 8, 6, mat=m_mag)
    kit.bind_to_bone(node_b0, arm, "ring_b")

    # 4 Orbiting Faceted Elemental Crystal Prisms
    for pi, (px, py, pz) in enumerate(((1.48, -0.92, 3.10), (-1.35, -0.95, 2.45), (-1.15, 1.15, 3.25), (1.18, 1.10, 2.35))):
        pr = kit.add_lofted_tube(f"MP_OrbitPrism{pi}", [
            ((px, py, pz - 0.36), 0.03, 0.03),
            ((px, py, pz), 0.18, 0.18),
            ((px, py, pz + 0.36), 0.03, 0.03),
        ], 6, mat=m_cyan if pi % 2 == 0 else m_mag, smooth=False)
        kit.bind_to_bone(pr, arm, "prisms")

    slash_fx = kit.add_crescent_arc(
        "MP_BeamArcFX", radius_outer=1.94, radius_inner=1.20, arc_deg_start=-50, arc_deg_end=76,
        thickness=0.11, center=(1.35, -0.14, 2.65), rot_deg=(10, 14, -8), mat=m_cyan
    )
    kit.bind_to_bone(slash_fx, arm, "root")
    prism_fx = kit.add_torus_ring("MP_PrismRingFX", (1.40, -0.08, 2.75), 0.84, 0.11, (64, 16, -24), 20, 6, mat=m_mag)
    kit.bind_to_bone(prism_fx, arm, "root")

    poses = {}
    poses[1] = {"ring_a": {"rot": (0, 0, 0)}, "ring_b": {"rot": (0, 0, 0)}, "prisms": {"rot": (0, 0, 0)}}
    poses[2] = {"core": {"loc": (0, 0, 0.16)}, "ring_a": {"rot": (0, 45, 0)}, "ring_b": {"rot": (0, -45, 0)}, "prisms": {"rot": (0, 45, 0)}}
    poses[3] = {"core": {"loc": (0, 0, 0.28)}, "ring_a": {"rot": (0, 90, 0)}, "ring_b": {"rot": (0, -90, 0)}, "prisms": {"rot": (0, 90, 0)}}
    poses[4] = {"core": {"loc": (0, 0, 0.12)}, "ring_a": {"rot": (0, 135, 0)}, "ring_b": {"rot": (0, -135, 0)}, "prisms": {"rot": (0, 135, 0)}}

    poses[5] = {"core": {"loc": (0.14, 0, 0.20), "rot": (0, 12, 0)}, "ring_a": {"rot": (0, 60, 0)}, "prisms": {"rot": (0, 60, 0)}}
    poses[6] = {"core": {"loc": (0.26, 0, 0.30), "rot": (0, 16, 0)}, "ring_a": {"rot": (0, 120, 0)}, "prisms": {"rot": (0, 120, 0)}}
    poses[7] = {"core": {"loc": (0.16, 0, 0.16), "rot": (0, 10, 0)}, "ring_a": {"rot": (0, 180, 0)}, "prisms": {"rot": (0, 180, 0)}}
    poses[8] = {"core": {"loc": (0.04, 0, 0.04)}, "ring_a": {"rot": (0, 240, 0)}, "prisms": {"rot": (0, 240, 0)}}

    poses[9] = {"core": {"loc": (-0.12, 0, 0.18)}, "spire_top": {"loc": (0, 0, 0.18)}, "spire_bot": {"loc": (0, 0, -0.14)}, "ring_a": {"scale": (1.12, 1.12, 1.12), "rot": (0, 60, 0)}, "prisms": {"rot": (0, 75, 0)}}
    poses[10] = {"core": {"loc": (-0.20, 0, 0.28)}, "spire_top": {"loc": (0, 0, 0.30)}, "spire_bot": {"loc": (0, 0, -0.22)}, "ring_a": {"scale": (1.22, 1.22, 1.22), "rot": (0, 135, 0)}, "prisms": {"rot": (0, 150, 0)}}
    poses[11] = {"core": {"loc": (-0.24, 0, 0.34)}, "spire_top": {"loc": (0, 0, 0.36)}, "spire_bot": {"loc": (0, 0, -0.26)}, "ring_a": {"scale": (1.28, 1.28, 1.28), "rot": (0, 210, 0)}, "prisms": {"rot": (0, 225, 0)}}
    poses[12] = {"core": {"loc": (-0.26, 0, 0.36)}, "spire_top": {"loc": (0, 0, 0.40)}, "spire_bot": {"loc": (0, 0, -0.28)}, "ring_a": {"scale": (1.32, 1.32, 1.32), "rot": (0, 285, 0)}, "prisms": {"rot": (0, 300, 0)}}

    poses[13] = {"core": {"loc": (0.20, 0, 0.14), "rot": (0, 14, 0)}, "ring_a": {"rot": (0, 90, 0)}, "prisms": {"rot": (0, 90, 0)}}
    poses[14] = {"core": {"loc": (0.40, 0, -0.04), "rot": (0, 26, 0)}, "ring_a": {"rot": (0, 180, 0)}, "prisms": {"rot": (0, 180, 0)}}
    poses[15] = {"core": {"loc": (0.30, 0, 0.0), "rot": (0, 18, 0)}, "ring_a": {"rot": (0, 270, 0)}, "prisms": {"rot": (0, 270, 0)}}
    poses[16] = {"core": {"loc": (0.12, 0, 0.04)}}

    poses[17] = {"core": {"loc": (-0.06, 0, 0.24)}, "spire_top": {"loc": (0, 0, 0.22)}, "ring_a": {"rot": (0, 80, 0)}, "ring_b": {"rot": (0, -80, 0)}, "prisms": {"rot": (0, 90, 0)}}
    poses[18] = {"core": {"loc": (0.04, 0, 0.36)}, "spire_top": {"loc": (0, 0, 0.32)}, "ring_a": {"rot": (0, 160, 0)}, "ring_b": {"rot": (0, -160, 0)}, "prisms": {"rot": (0, 180, 0), "scale": (1.28, 1.28, 1.28)}}
    poses[19] = {"core": {"loc": (0.10, 0, 0.32)}, "spire_top": {"loc": (0, 0, 0.28)}, "ring_a": {"rot": (0, 240, 0)}, "ring_b": {"rot": (0, -240, 0)}, "prisms": {"rot": (0, 270, 0), "scale": (1.32, 1.32, 1.32)}}
    poses[20] = {"core": {"loc": (0.04, 0, 0.14)}, "prisms": {"rot": (0, 320, 0)}}

    poses[21] = {"core": {"loc": (-0.20, 0, 0.08), "rot": (0, -16, -10)}}
    poses[22] = {"core": {"loc": (-0.34, 0, -0.04), "rot": (0, -26, -16)}}
    poses[23] = {"core": {"loc": (-0.18, 0, 0.0), "rot": (0, -14, -8)}}
    poses[24] = {"core": {"loc": (-0.06, 0, 0.02), "rot": (0, -4, 0)}}

    poses[25] = {"core": {"loc": (0, 0, -0.65), "rot": (0, 24, 0)}, "spire_top": {"loc": (0, 0, -0.25)}}
    poses[26] = {"core": {"loc": (0, 0, -1.35), "rot": (0, 52, 0)}, "spire_top": {"loc": (0, 0, -0.65)}, "prisms": {"scale": (0.65, 0.65, 0.65)}}
    poses[27] = {"core": {"loc": (0, 0, -1.85), "rot": (0, 72, 0)}, "root": {"scale": (1.02, 0.42, 1.02)}, "prisms": {"scale": (0.2, 0.2, 0.2)}}
    poses[28] = {"root": {"scale": (1.05, 0.22, 1.05), "loc": (0, 0, 0.02)}, "core": {"loc": (0, 0, -2.05), "rot": (0, 80, 0)}, "prisms": {"scale": (0.02, 0.02, 0.02)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={slash_fx: [14, 15], prism_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r08")


def main() -> None:
    build_terro_boss_fosso_r04()
    build_terro_boss_fosso_r05()
    build_terro_boss_fosso_r06()
    build_terro_boss_fosso_r07()
    build_terro_boss_fosso_r08()


if __name__ == "__main__":
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        targets = set(sys.argv[idx + 1:])
        if "terro_boss_fosso_r04" in targets:
            build_terro_boss_fosso_r04()
        if "terro_boss_fosso_r05" in targets:
            build_terro_boss_fosso_r05()
        if "terro_boss_fosso_r06" in targets:
            build_terro_boss_fosso_r06()
        if "terro_boss_fosso_r07" in targets:
            build_terro_boss_fosso_r07()
        if "terro_boss_fosso_r08" in targets:
            build_terro_boss_fosso_r08()
    else:
        main()
