"""Build ETAPA 2 — Batch 3 (5 Bosses 128x128: Colosseum Final 2 + O Fosso R01-R03) in Blender 5.3.

Refined pass v2:
1. arena_b5_leviathan    - Forward-arched gaping shark-serpent + crisp fins + flat vortex + sink death
2. arena_b6_phoenix      - Wide dramatic V-wingspan Soltravi firebird + sleek talons + crash death
3. terro_boss_fosso_r01  - Continuous articulated monolith arms + deeper basalt contrast + shatter collapse
4. terro_boss_fosso_r02  - Rich deep-violet royal mushroom + felled topple death
5. terro_boss_fosso_r03  - Crisp steel rim control + forward drill-crash death

Run:
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --gpu-backend opengl \
      --python "tools/enemy_art_workbench/build_batch3_colosseum_fosso.py"
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hd2d_rig_kit as kit


# ============================================================================
# 1. ARENA B5 LEVIATHAN (128x128 Boss — Tubarão Abissal Cicatrizado)
# ============================================================================
def build_arena_b5_leviathan() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.10, foot_margin_px=6.5)

    m_skin = kit.make_toon_mat("LV_AbyssSkin", "#0a1729", "#17314f", "#2c5780", "#598eb8", "#8cd4f5", 0.36)
    m_belly = kit.make_toon_mat("LV_Belly", "#2c3c4f", "#52687d", "#879eb3", "#bfcfde", "#a8daf5", 0.28)
    m_scar = kit.make_toon_mat("LV_Scar", "#450c14", "#8a1b2a", "#d13447", "#f56c7a", "#ffa3b0", 0.30)
    m_bone = kit.make_toon_mat("LV_Bone", "#4a4139", "#857768", "#c4b7a3", "#f2eadc", "#ffffff", 0.25)
    m_aqua = kit.make_toon_mat("LV_AquaEmis", "#0b666e", "#18b5bf", "#5cf7ff", "#d9ffff", "#ffffff", 0.20, emissive_hex="#4cf2ff")

    arm = kit.create_armature("LeviathanBoss", rot_z_deg=-40.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("vortex", "root", (0, 0, 0.14), (0, 0, 0.45)),
        ("torso_low", "root", (-0.25, 0, 0.38), (-0.10, 0, 1.75)),
        ("torso_mid", "torso_low", (-0.08, 0, 1.75), (0.58, 0, 3.12)),
        ("tail", "torso_low", (-0.62, 0, 0.72), (-1.78, 0, 2.38)),
        ("fin_r", "torso_mid", (0.28, -0.70, 2.02), (0.04, -1.78, 1.48)),
        ("fin_l", "torso_mid", (0.28, 0.70, 2.02), (0.04, 1.78, 1.48)),
        ("head", "torso_mid", (0.58, 0, 3.12), (1.72, 0, 3.45)),
        ("jaw", "head", (0.72, 0, 2.86), (1.62, 0, 2.28)),
    ])

    # Flat Tidal Whirlpool Vortex Base (strictly flat at Z=0.14..0.28 so rotation never clips bottom!)
    vortex_outer = kit.add_torus_ring("LV_VortexOuter", (0.0, 0.0, 0.18), 1.44, 0.14, (0, 0, 0), 22, 8, mat=m_skin)
    kit.bind_to_bone(vortex_outer, arm, "vortex")
    vortex_glow = kit.add_torus_ring("LV_VortexGlow", (0.0, 0.0, 0.24), 1.12, 0.09, (0, 0, 0), 22, 6, mat=m_aqua)
    kit.bind_to_bone(vortex_glow, arm, "vortex")
    vortex_inner = kit.add_torus_ring("LV_VortexInner", (0.0, 0.0, 0.30), 0.80, 0.10, (0, 0, 0), 18, 6, mat=m_belly)
    kit.bind_to_bone(vortex_inner, arm, "vortex")
    for si, ang_deg in enumerate((0, 60, 120, 180, 240, 300)):
        a = math.radians(ang_deg)
        splash = kit.add_spike_or_claw(
            f"LV_Splash{si}",
            (math.cos(a) * 1.24, math.sin(a) * 1.24, 0.20),
            (math.cos(a) * 0.26, math.sin(a) * 0.26, 0.42),
            radius=0.12, curve_mid=(0.0, 0.0, 0.16), mat=m_aqua if si % 2 == 0 else m_belly,
        )
        kit.bind_to_bone(splash, arm, "vortex")

    # Arched Shark-Serpent Torso Lunging Forward
    torso_low = kit.add_lofted_tube("LV_TorsoLow", [
        ((-0.42, 0.0, 0.26), 0.68, 0.62),
        ((-0.26, 0.0, 1.02), 0.72, 0.66),
        ((-0.02, 0.0, 1.78), 0.76, 0.70),
    ], 12, mat=m_skin)
    kit.bind_to_bone(torso_low, arm, "torso_low")

    torso_mid = kit.add_lofted_tube("LV_TorsoMid", [
        ((-0.02, 0.0, 1.74), 0.78, 0.72),
        ((0.32, 0.0, 2.52), 0.86, 0.76),
        ((0.74, 0.0, 3.12), 0.74, 0.68),
    ], 12, mat=m_skin)
    kit.bind_to_bone(torso_mid, arm, "torso_mid")

    belly_mid = kit.add_lofted_tube("LV_BellyMid", [
        ((0.20, 0.0, 0.56), 0.46, 0.36),
        ((0.46, 0.0, 1.56), 0.56, 0.44),
        ((0.76, 0.0, 2.55), 0.56, 0.44),
        ((0.86, 0.0, 2.86), 0.42, 0.36),
    ], 10, mat=m_belly)
    kit.bind_to_bone(belly_mid, arm, "torso_mid")

    # Iconic Tall Notched Shark Dorsal Fin Crest
    dorsal = kit.add_beveled_armor_plate(
        "LV_DorsalFin", (-0.34, 0.0, 3.16), (1.12, 0.16, 1.52), 0.05, rot_deg=(0, -34, 0), taper_top_x=0.18, mat=m_skin
    )
    kit.bind_to_bone(dorsal, arm, "torso_mid")
    dorsal_spine = kit.add_spike_or_claw("LV_DorsalSpike", (-0.18, 0.0, 3.45), (-0.72, 0.0, 0.98), 0.14, 6, mat=m_bone)
    kit.bind_to_bone(dorsal_spine, arm, "torso_mid")

    # Glowing Bioluminescent Gill Slits & Crimson Battle Scars
    for gi in range(3):
        gz = 2.28 + gi * 0.28
        for sgn, sname in ((-1.0, "R"), (1.0, "L")):
            gill = kit.add_beveled_armor_plate(
                f"LV_Gill{sname}_{gi}", (0.42 - gi * 0.08, 0.72 * sgn, gz), (0.30, 0.08, 0.09), 0.02, rot_deg=(0, 24, 0), mat=m_aqua
            )
            kit.bind_to_bone(gill, arm, "torso_mid")

    for sci, (sx, sy, sz, rot_s) in enumerate((
        (0.56, -0.62, 2.74, (14, -22, 18)),
        (0.32, -0.68, 2.18, (-12, 24, -10)),
        (1.18, -0.38, 3.50, (8, -28, 12)),
        (0.40, 0.60, 2.48, (-10, -18, 12)),
    )):
        scar = kit.add_beveled_armor_plate(f"LV_Scar{sci}", (sx, sy, sz), (0.52, 0.14, 0.10), 0.02, rot_deg=rot_s, mat=m_scar)
        kit.bind_to_bone(scar, arm, "head" if sci == 2 else "torso_mid")

    # Sweeping Rear Shark Crescent Tail Fin
    tail_stalk = kit.add_lofted_tube("LV_TailStalk", [
        ((-0.42, 0.0, 0.58), 0.44, 0.42),
        ((-1.22, -0.18, 1.38), 0.28, 0.26),
        ((-1.78, -0.22, 2.38), 0.16, 0.15),
    ], 10, mat=m_skin)
    kit.bind_to_bone(tail_stalk, arm, "tail")
    tail_blade_up = kit.add_beveled_armor_plate(
        "LV_TailFinUp", (-1.88, -0.22, 3.04), (0.82, 0.14, 1.34), 0.04, rot_deg=(0, -30, 0), taper_top_x=0.16, mat=m_skin
    )
    kit.bind_to_bone(tail_blade_up, arm, "tail")
    tail_blade_lo = kit.add_beveled_armor_plate(
        "LV_TailFinLo", (-1.82, -0.20, 1.88), (0.60, 0.12, 0.82), 0.03, rot_deg=(0, 38, 0), taper_top_x=0.22, mat=m_belly
    )
    kit.bind_to_bone(tail_blade_lo, arm, "tail")

    # Twin Broad Pectoral Shark Fins
    for sgn, bname, side in ((-1.0, "fin_r", "R"), (1.0, "fin_l", "L")):
        fin = kit.add_beveled_armor_plate(
            f"LV_PecFin{side}", (0.12, 1.24 * sgn, 1.80), (0.86, 1.28, 0.18), 0.04,
            rot_deg=(24 * sgn, 12, -24 * sgn), taper_top_x=0.40, mat=m_skin
        )
        kit.bind_to_bone(fin, arm, bname)
        trim = kit.add_beveled_armor_plate(
            f"LV_PecTrim{side}", (0.04, 1.56 * sgn, 1.66), (0.30, 0.76, 0.11), 0.02,
            rot_deg=(24 * sgn, 12, -24 * sgn), mat=m_aqua
        )
        kit.bind_to_bone(trim, arm, bname)

    # Wide Gaping Predator Shark Snout + Articulated Lower Jaw + Prominent Ivory Fangs
    snout = kit.add_lofted_tube("LV_Snout", [
        ((0.62, 0.0, 3.24), 0.66, 0.62),
        ((1.24, 0.0, 3.48), 0.56, 0.44),
        ((1.88, 0.0, 3.56), 0.26, 0.18),
    ], 10, mat=m_skin)
    kit.bind_to_bone(snout, arm, "head")
    brow = kit.add_beveled_armor_plate("LV_Brow", (1.22, 0.0, 3.74), (0.84, 0.68, 0.24), 0.06, (0, -14, 0), taper_top_x=0.60, mat=m_skin)
    kit.bind_to_bone(brow, arm, "head")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye = kit.add_dome_or_orb(f"LV_Eye{sname}", (1.32, 0.42 * sgn, 3.54), (0.16, 0.11, 0.10), 8, 6, mat=m_aqua)
        kit.bind_to_bone(eye, arm, "head")
        horn = kit.add_spike_or_claw(f"LV_HeadFin{sname}", (0.86, 0.38 * sgn, 3.70), (-0.48, 0.18 * sgn, 0.48), 0.11, 6, mat=m_bone)
        kit.bind_to_bone(horn, arm, "head")

    lower_jaw = kit.add_lofted_tube("LV_LowerJaw", [
        ((0.68, 0.0, 2.74), 0.48, 0.36),
        ((1.22, 0.0, 2.42), 0.38, 0.26),
        ((1.68, 0.0, 2.24), 0.20, 0.14),
    ], 10, mat=m_belly)
    kit.bind_to_bone(lower_jaw, arm, "jaw")

    for ti, tx in enumerate((1.12, 1.38, 1.62)):
        for sgn, sname in ((-1.0, "R"), (1.0, "L")):
            ut = kit.add_spike_or_claw(f"LV_UTooth{sname}_{ti}", (tx, 0.24 * sgn, 3.16), (0.06, 0.0, -0.34), 0.075, 5, mat=m_bone)
            kit.bind_to_bone(ut, arm, "head")
            lt = kit.add_spike_or_claw(f"LV_LTooth{sname}_{ti}", (tx - 0.08, 0.20 * sgn, 2.40), (0.06, 0.0, 0.32), 0.07, 5, mat=m_bone)
            kit.bind_to_bone(lt, arm, "jaw")

    bite_fx = kit.add_crescent_arc(
        "LV_BiteArcFX", radius_outer=1.84, radius_inner=1.08, arc_deg_start=-50, arc_deg_end=72,
        thickness=0.12, center=(1.68, -0.18, 2.86), rot_deg=(12, 18, -6), mat=m_aqua
    )
    kit.bind_to_bone(bite_fx, arm, "root")
    whirl_fx = kit.add_torus_ring("LV_WhirlpoolFX", (1.76, -0.08, 3.04), 0.72, 0.12, (62, 18, -24), 20, 6, mat=m_aqua)
    kit.bind_to_bone(whirl_fx, arm, "root")

    poses = {}
    poses[1] = {"vortex": {"rot": (0, 0, 0)}}
    poses[2] = {"torso_mid": {"rot": (0, 6, 0)}, "jaw": {"rot": (0, 14, 0)}, "fin_r": {"rot": (12, 0, 0)}, "fin_l": {"rot": (-12, 0, 0)}, "vortex": {"rot": (0, 30, 0)}, "tail": {"rot": (0, 0, 10)}}
    poses[3] = {"torso_mid": {"rot": (0, 10, 0)}, "jaw": {"rot": (0, 22, 0)}, "fin_r": {"rot": (20, 0, 0)}, "fin_l": {"rot": (-20, 0, 0)}, "vortex": {"rot": (0, 60, 0)}, "tail": {"rot": (0, 0, -10)}}
    poses[4] = {"torso_mid": {"rot": (0, 4, 0)}, "vortex": {"rot": (0, 90, 0)}}

    poses[5] = {"torso_low": {"loc": (0.14, 0, 0.10), "rot": (0, 10, -8)}, "tail": {"rot": (0, 0, 22)}, "fin_r": {"rot": (24, 0, 0)}, "vortex": {"rot": (0, 45, 0)}}
    poses[6] = {"torso_low": {"loc": (0.28, 0, 0.16), "rot": (0, 16, 8)}, "tail": {"rot": (0, 0, -22)}, "fin_l": {"rot": (-24, 0, 0)}, "vortex": {"rot": (0, 90, 0)}}
    poses[7] = {"torso_low": {"loc": (0.16, 0, 0.08), "rot": (0, 10, 12)}, "tail": {"rot": (0, 0, -18)}, "vortex": {"rot": (0, 135, 0)}}
    poses[8] = {"torso_low": {"loc": (0.04, 0, 0.02)}, "vortex": {"rot": (0, 180, 0)}}

    poses[9] = {"torso_low": {"loc": (-0.12, 0, -0.06), "rot": (0, -12, 0)}, "torso_mid": {"rot": (0, -16, 0)}, "jaw": {"rot": (0, 26, 0)}, "vortex": {"scale": (1.06, 1.0, 1.06), "rot": (0, 35, 0)}}
    poses[10] = {"torso_low": {"loc": (-0.20, 0, -0.10), "rot": (0, -20, 0)}, "torso_mid": {"rot": (0, -24, 0)}, "jaw": {"rot": (0, 36, 0)}, "vortex": {"scale": (1.10, 1.0, 1.10), "rot": (0, 75, 0)}}
    poses[11] = {"torso_low": {"loc": (-0.24, 0, -0.12), "rot": (0, -24, 0)}, "torso_mid": {"rot": (0, -28, 0)}, "jaw": {"rot": (0, 42, 0)}, "vortex": {"scale": (1.14, 1.0, 1.14), "rot": (0, 120, 0)}}
    poses[12] = {"torso_low": {"loc": (-0.28, 0, -0.14), "rot": (0, -26, 0)}, "torso_mid": {"rot": (0, -32, 0)}, "jaw": {"rot": (0, 46, 0)}, "vortex": {"scale": (1.16, 1.0, 1.16), "rot": (0, 165, 0)}}

    poses[13] = {"torso_low": {"loc": (0.20, 0, 0.12), "rot": (0, 16, 0)}, "torso_mid": {"rot": (0, 18, 0)}, "jaw": {"rot": (0, 34, 0)}}
    poses[14] = {"torso_low": {"loc": (0.40, 0, -0.04), "rot": (0, 26, 0)}, "torso_mid": {"rot": (0, 28, 0)}, "jaw": {"rot": (0, -10, 0)}, "tail": {"rot": (0, 0, 26)}}
    poses[15] = {"torso_low": {"loc": (0.32, 0, -0.02), "rot": (0, 20, 0)}, "torso_mid": {"rot": (0, 22, 0)}, "jaw": {"rot": (0, 4, 0)}}
    poses[16] = {"torso_low": {"loc": (0.12, 0, 0.0)}, "torso_mid": {"rot": (0, 10, 0)}}

    poses[17] = {"torso_mid": {"rot": (0, -18, 0)}, "head": {"rot": (0, -22, 0)}, "jaw": {"rot": (0, 30, 0)}, "vortex": {"scale": (1.08, 1.0, 1.08), "rot": (0, 60, 0)}}
    poses[18] = {"torso_mid": {"rot": (0, -26, 0)}, "head": {"rot": (0, -28, 0)}, "jaw": {"rot": (0, 42, 0)}, "vortex": {"scale": (1.12, 1.0, 1.12), "rot": (0, 140, 0)}}
    poses[19] = {"torso_mid": {"rot": (0, -24, 0)}, "head": {"rot": (0, -26, 0)}, "jaw": {"rot": (0, 40, 0)}, "vortex": {"scale": (1.14, 1.0, 1.14), "rot": (0, 220, 0)}}
    poses[20] = {"torso_mid": {"rot": (0, -10, 0)}, "jaw": {"rot": (0, 18, 0)}, "vortex": {"rot": (0, 280, 0)}}

    poses[21] = {"torso_low": {"loc": (-0.20, 0, 0.04), "rot": (0, -14, -10)}, "head": {"rot": (0, -20, 0)}, "jaw": {"rot": (0, 22, 0)}}
    poses[22] = {"torso_low": {"loc": (-0.34, 0, -0.02), "rot": (0, -22, -16)}, "head": {"rot": (0, -28, 0)}, "jaw": {"rot": (0, 30, 0)}, "fin_r": {"rot": (28, 0, 0)}}
    poses[23] = {"torso_low": {"loc": (-0.18, 0, -0.02), "rot": (0, -12, -8)}}
    poses[24] = {"torso_low": {"loc": (-0.06, 0, 0.0), "rot": (0, -4, 0)}}

    # Sink & Pitch Downward into Vortex (Note: local +Y of vertical bone is world +Z!)
    poses[25] = {"torso_low": {"loc": (0, 0, -0.45), "rot": (0, 28, 0)}, "torso_mid": {"rot": (0, 24, 0)}, "jaw": {"rot": (0, 24, 0)}}
    poses[26] = {"torso_low": {"loc": (0, 0, -1.05), "rot": (0, 48, 0)}, "torso_mid": {"rot": (0, 34, 0)}, "fin_r": {"rot": (-28, 0, 0)}, "fin_l": {"rot": (28, 0, 0)}}
    poses[27] = {"torso_low": {"loc": (0, 0, -1.45), "rot": (0, 62, 0)}, "root": {"scale": (1.0, 0.45, 1.0)}, "vortex": {"scale": (1.10, 1.10, 0.55)}}
    poses[28] = {"root": {"scale": (1.02, 0.24, 1.02), "loc": (0, 0, 0.02)}, "torso_low": {"loc": (0, 0, -1.65), "rot": (0, 72, 0)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={bite_fx: [14, 15], whirl_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("arena_b5_leviathan")


# ============================================================================
# 2. ARENA B6 PHOENIX (128x128 Boss — Soltravi, A Fênix Eterna)
# ============================================================================
def build_arena_b6_phoenix() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.04, foot_margin_px=6.5)

    m_crim = kit.make_toon_mat("PX_Crimson", "#360a0d", "#75171c", "#bd2d26", "#f06043", "#ffb366", 0.36)
    m_gold = kit.make_toon_mat("PX_Gold", "#4a280a", "#8f5114", "#d98d26", "#ffd466", "#ffe399", 0.38)
    m_talon = kit.make_toon_mat("PX_Talon", "#241a18", "#4a3731", "#7d6155", "#b59684", "#ffdcb0", 0.28)
    m_solar = kit.make_toon_mat("PX_SolarEmis", "#993008", "#f26a13", "#ffbe33", "#fff7b8", "#ffffff", 0.20, emissive_hex="#ffae2b")

    # rot_z_deg = -32.0 opens BOTH wings wide across camera-X while preserving proud 3/4 raptor profile!
    arm = kit.create_armature("PhoenixBoss", rot_z_deg=-32.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.8)),
        ("body", "root", (-0.10, 0, 2.05), (0.28, 0, 2.88)),
        ("neck", "body", (0.28, 0, 2.92), (0.58, 0, 3.64)),
        ("head", "neck", (0.58, 0, 3.64), (1.05, 0, 3.98)),
        ("wing_r", "body", (0.04, -0.44, 2.86), (-0.18, -1.92, 4.18)),
        ("wing_l", "body", (0.04, 0.44, 2.86), (-0.18, 1.92, 4.18)),
        ("talons", "body", (0.08, 0, 1.88), (0.36, 0, 1.22)),
        ("tail", "body", (-0.36, 0, 1.95), (-1.42, 0, 0.82)),
    ])

    # Sculpted Raptor Breast + Golden Chest Armor + Radiant Solar Heart Orb
    torso = kit.add_lofted_tube("PX_Torso", [
        ((-0.36, 0.0, 1.96), 0.32, 0.30),
        ((0.04, 0.0, 2.45), 0.54, 0.48),
        ((0.28, 0.0, 2.98), 0.48, 0.42),
    ], 12, mat=m_crim)
    kit.bind_to_bone(torso, arm, "body")
    breastplate = kit.add_beveled_armor_plate("PX_Breastplate", (0.36, 0.0, 2.62), (0.44, 0.58, 0.68), 0.06, (0, 18, 0), taper_top_x=0.72, mat=m_gold)
    kit.bind_to_bone(breastplate, arm, "body")
    solar_core = kit.add_dome_or_orb("PX_SolarCore", (0.52, 0.0, 2.72), (0.24, 0.26, 0.28), 10, 8, mat=m_solar)
    kit.bind_to_bone(solar_core, arm, "body")

    # Proud Neck, Golden Crest Skull, Fierce Hooked Beak, Glowing Solar Crown
    neck = kit.add_lofted_tube("PX_Neck", [
        ((0.26, 0.0, 2.94), 0.26, 0.24),
        ((0.46, 0.0, 3.34), 0.22, 0.20),
        ((0.58, 0.0, 3.68), 0.20, 0.18),
    ], 10, mat=m_crim)
    kit.bind_to_bone(neck, arm, "neck")
    skull = kit.add_dome_or_orb("PX_Skull", (0.72, 0.0, 3.88), (0.32, 0.26, 0.26), 10, 8, mat=m_gold)
    kit.bind_to_bone(skull, arm, "head")
    beak_up = kit.add_spike_or_claw("PX_BeakUp", (0.94, 0.0, 3.88), (0.48, 0.0, -0.14), 0.13, 6, curve_mid=(0.06, 0.0, 0.05), mat=m_gold)
    kit.bind_to_bone(beak_up, arm, "head")
    beak_lo = kit.add_spike_or_claw("PX_BeakLo", (0.90, 0.0, 3.76), (0.32, 0.0, 0.02), 0.085, 5, mat=m_talon)
    kit.bind_to_bone(beak_lo, arm, "head")
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye = kit.add_dome_or_orb(f"PX_Eye{sname}", (0.86, 0.18 * sgn, 3.94), (0.09, 0.07, 0.07), 8, 6, mat=m_solar)
        kit.bind_to_bone(eye, arm, "head")
    for ci, (len_c, off_y) in enumerate(((0.95, 0.0), (0.74, -0.18), (0.74, 0.18))):
        crest = kit.add_spike_or_claw(
            f"PX_CrownPlume{ci}", (0.60, off_y, 4.10), (-len_c, off_y * 0.6, 0.56 - ci * 0.08),
            radius=0.10, curve_mid=(0.0, 0.0, 0.16), mat=m_solar if ci == 0 else m_crim
        )
        kit.bind_to_bone(crest, arm, "head")

    # Wide Sweeping Multi-Pinion Phoenix Wings flaring UP and OUTWARD!
    for sgn, bname, side in ((-1.0, "wing_r", "R"), (1.0, "wing_l", "L")):
        wing_arm = kit.add_lofted_tube(f"PX_WingArm{side}", [
            ((0.06, 0.40 * sgn, 2.88), 0.20, 0.18),
            ((-0.06, 1.12 * sgn, 3.62), 0.16, 0.14),
            ((-0.18, 1.88 * sgn, 4.22), 0.10, 0.09),
        ], 8, mat=m_gold)
        kit.bind_to_bone(wing_arm, arm, bname)

        sh_crest = kit.add_beveled_armor_plate(
            f"PX_WingShoulder{side}", (-0.04, 0.92 * sgn, 3.36), (0.42, 0.98, 0.34), 0.04,
            rot_deg=(32 * sgn, -6, -8 * sgn), mat=m_crim
        )
        kit.bind_to_bone(sh_crest, arm, bname)

        # 6 Long Sweeping Pinion Feathers radiating outward into wide wing fan!
        pinions = [
            (0.76, 3.16, 0.88, -32, m_crim),
            (1.06, 3.44, 1.08, -42, m_crim),
            (1.36, 3.68, 1.24, -54, m_gold),
            (1.62, 3.90, 1.32, -66, m_gold),
            (1.86, 4.08, 1.22, -76, m_solar),
            (2.02, 4.22, 1.02, -84, m_solar),
        ]
        for fi, (fy, fz, flen, fan_deg, fmat) in enumerate(pinions):
            dy = math.sin(math.radians(abs(fan_deg))) * flen * sgn * 0.52
            dz = -math.cos(math.radians(abs(fan_deg))) * flen * 0.72
            pin = kit.add_spike_or_claw(
                f"PX_Pinion{side}_{fi}",
                (-0.10 - fi * 0.03, fy * sgn, fz),
                (-0.24, dy, dz),
                radius=0.16, curve_mid=(-0.08, 0.08 * sgn, 0.12), mat=fmat
            )
            kit.bind_to_bone(pin, arm, bname)

    # Tucked Feathered Haunches & Razor Golden Talons (no thick cylindrical stilts!)
    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        haunch = kit.add_dome_or_orb(f"PX_Haunch{sname}", (0.04, 0.26 * sgn, 1.92), (0.24, 0.18, 0.24), 8, 6, mat=m_crim)
        kit.bind_to_bone(haunch, arm, "talons")
        shin = kit.add_lofted_tube(f"PX_Shin{sname}", [
            ((0.06, 0.26 * sgn, 1.78), 0.11, 0.10),
            ((0.20, 0.28 * sgn, 1.44), 0.07, 0.07),
            ((0.30, 0.26 * sgn, 1.22), 0.06, 0.06),
        ], 6, mat=m_talon)
        kit.bind_to_bone(shin, arm, "talons")
        for ci, cy in enumerate((-0.07, 0.0, 0.07)):
            claw = kit.add_spike_or_claw(
                f"PX_Claw{sname}_{ci}", (0.30, 0.26 * sgn + cy, 1.22), (0.26, cy * 0.4, -0.22), 0.055, 5, mat=m_gold
            )
            kit.bind_to_bone(claw, arm, "talons")

    # 5 Flowing Phoenix Flame Tail Ribbons
    for ti, (ty, dz, dlen, tmat) in enumerate((
        (0.0, 0.0, 1.65, m_solar),
        (-0.24, -0.08, 1.40, m_crim),
        (0.24, -0.08, 1.40, m_crim),
        (-0.46, -0.18, 1.12, m_gold),
        (0.46, -0.18, 1.12, m_gold),
    )):
        plume = kit.add_lofted_tube(f"PX_TailPlume{ti}", [
            ((-0.34, ty * 0.35, 1.96), 0.14, 0.12),
            ((-0.90, ty * 0.85, 1.32 + dz), 0.18, 0.10),
            ((-0.34 - dlen * 0.82, ty * 1.10, 0.68 + dz * 0.4), 0.04, 0.04),
        ], 8, mat=tmat)
        kit.bind_to_bone(plume, arm, "tail")

    # FX: Diving Solar Talon Slash & Supernova Ring
    slash_fx = kit.add_crescent_arc(
        "PX_TalonArcFX", radius_outer=1.82, radius_inner=1.10, arc_deg_start=-48, arc_deg_end=76,
        thickness=0.11, center=(1.35, -0.14, 2.08), rot_deg=(12, 18, -6), mat=m_solar
    )
    kit.bind_to_bone(slash_fx, arm, "root")
    nova_fx = kit.add_torus_ring("PX_SolarRingFX", (1.35, -0.06, 2.88), 0.78, 0.11, (64, 14, -22), 20, 6, mat=m_solar)
    kit.bind_to_bone(nova_fx, arm, "root")

    poses = {}
    poses[1] = {"body": {"loc": (0, 0, 0.0)}, "wing_r": {"rot": (24, 0, 0)}, "wing_l": {"rot": (-24, 0, 0)}}
    poses[2] = {"body": {"loc": (0, 0, 0.16)}, "wing_r": {"rot": (34, 8, 0)}, "wing_l": {"rot": (-34, 8, 0)}, "tail": {"rot": (0, -8, 0)}}
    poses[3] = {"body": {"loc": (0, 0, 0.28)}, "wing_r": {"rot": (10, -8, 0)}, "wing_l": {"rot": (-10, -8, 0)}, "tail": {"rot": (0, 10, 0)}}
    poses[4] = {"body": {"loc": (0, 0, 0.12)}, "wing_r": {"rot": (28, 4, 0)}, "wing_l": {"rot": (-28, 4, 0)}}

    poses[5] = {"body": {"loc": (0.14, 0, 0.18), "rot": (0, 14, 0)}, "wing_r": {"rot": (26, -8, 0)}, "wing_l": {"rot": (-26, -8, 0)}}
    poses[6] = {"body": {"loc": (0.24, 0, 0.30), "rot": (0, 18, 0)}, "wing_r": {"rot": (-22, 8, 0)}, "wing_l": {"rot": (22, 8, 0)}}
    poses[7] = {"body": {"loc": (0.16, 0, 0.14), "rot": (0, 12, 0)}, "wing_r": {"rot": (16, 0, 0)}, "wing_l": {"rot": (-16, 0, 0)}}
    poses[8] = {"body": {"loc": (0.04, 0, 0.04)}}

    poses[9] = {"body": {"loc": (-0.14, 0, 0.18), "rot": (0, -14, 0)}, "wing_r": {"rot": (-22, -14, 0)}, "wing_l": {"rot": (22, -14, 0)}}
    poses[10] = {"body": {"loc": (-0.22, 0, 0.28), "rot": (0, -22, 0)}, "wing_r": {"rot": (-32, -22, 0)}, "wing_l": {"rot": (32, -22, 0)}}
    poses[11] = {"body": {"loc": (-0.26, 0, 0.34), "rot": (0, -26, 0)}, "wing_r": {"rot": (-36, -26, 0)}, "wing_l": {"rot": (36, -26, 0)}}
    poses[12] = {"body": {"loc": (-0.28, 0, 0.36), "rot": (0, -28, 0)}, "wing_r": {"rot": (-40, -28, 0)}, "wing_l": {"rot": (40, -28, 0)}}

    poses[13] = {"body": {"loc": (0.20, 0, 0.20), "rot": (0, 18, 0)}, "talons": {"rot": (0, -28, 0)}, "wing_r": {"rot": (24, 0, 0)}, "wing_l": {"rot": (-24, 0, 0)}}
    poses[14] = {"body": {"loc": (0.38, 0, -0.08), "rot": (0, 32, 0)}, "talons": {"rot": (0, -48, 0)}, "wing_r": {"rot": (38, 12, 0)}, "wing_l": {"rot": (-38, 12, 0)}}
    poses[15] = {"body": {"loc": (0.30, 0, -0.04), "rot": (0, 24, 0)}, "talons": {"rot": (0, -34, 0)}, "wing_r": {"rot": (28, 8, 0)}, "wing_l": {"rot": (-28, 8, 0)}}
    poses[16] = {"body": {"loc": (0.10, 0, 0.02)}, "talons": {"rot": (0, -12, 0)}}

    poses[17] = {"body": {"loc": (-0.08, 0, 0.24), "rot": (0, -18, 0)}, "neck": {"rot": (0, -18, 0)}, "wing_r": {"rot": (-26, -18, 0)}, "wing_l": {"rot": (26, -18, 0)}}
    poses[18] = {"body": {"loc": (-0.04, 0, 0.36), "rot": (0, -26, 0)}, "neck": {"rot": (0, -24, 0)}, "wing_r": {"rot": (-34, -24, 0)}, "wing_l": {"rot": (34, -24, 0)}}
    poses[19] = {"body": {"loc": (0.04, 0, 0.34), "rot": (0, -22, 0)}, "neck": {"rot": (0, -20, 0)}, "wing_r": {"rot": (-30, -20, 0)}, "wing_l": {"rot": (30, -20, 0)}}
    poses[20] = {"body": {"loc": (0.02, 0, 0.14), "rot": (0, -10, 0)}}

    poses[21] = {"body": {"loc": (-0.20, 0, 0.08), "rot": (0, -18, -12)}, "wing_r": {"rot": (14, 0, 0)}, "wing_l": {"rot": (-14, 0, 0)}}
    poses[22] = {"body": {"loc": (-0.34, 0, -0.04), "rot": (0, -28, -18)}, "wing_r": {"rot": (28, 12, 0)}, "wing_l": {"rot": (-28, 12, 0)}}
    poses[23] = {"body": {"loc": (-0.18, 0, 0.0), "rot": (0, -14, -8)}}
    poses[24] = {"body": {"loc": (-0.06, 0, 0.04), "rot": (0, -4, 0)}}

    # Wing-folded grounded ember collapse
    poses[25] = {"body": {"loc": (0, 0, -0.58), "rot": (0, 26, 0)}, "wing_r": {"rot": (36, 0, 0)}, "wing_l": {"rot": (-36, 0, 0)}}
    poses[26] = {"body": {"loc": (0, 0, -1.24), "rot": (0, 48, 0)}, "wing_r": {"rot": (54, 0, 0)}, "wing_l": {"rot": (-54, 0, 0)}}
    poses[27] = {"body": {"loc": (0, 0, -1.62), "rot": (0, 64, 0)}, "root": {"scale": (0.96, 0.45, 0.96)}}
    poses[28] = {"root": {"scale": (0.95, 0.25, 0.95), "loc": (0, 0, 0.02)}, "body": {"loc": (0, 0, -1.78), "rot": (0, 74, 0)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={slash_fx: [14, 15], nova_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("arena_b6_phoenix")


# ============================================================================
# 3. TERRO BOSS FOSSO R01 (128x128 Boss — Vigia da Fenda)
# ============================================================================
def build_terro_boss_fosso_r01() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.08, foot_margin_px=6.5)

    m_basalt = kit.make_toon_mat("VF_Basalt", "#10121f", "#20243b", "#394163", "#5f6b94", "#7ab8ff", 0.26)
    m_slate = kit.make_toon_mat("VF_SlateTrim", "#171a30", "#2f3559", "#4f5987", "#7c88bd", "#99c8ff", 0.26)
    m_cyan = kit.make_toon_mat("VF_RiftCyan", "#0b5470", "#19a3cf", "#5ce8ff", "#e0fcff", "#ffffff", 0.18, emissive_hex="#47e0ff")
    m_crimson = kit.make_toon_mat("VF_AlertCrimson", "#5c0b1e", "#b8183b", "#ff476c", "#ffc4d0", "#ffffff", 0.18, emissive_hex="#ff3860")

    arm = kit.create_armature("VigiaFendaBoss", rot_z_deg=-52.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.8)),
        ("torso", "root", (0, 0, 1.05), (0, 0, 3.25)),
        ("head", "torso", (0, 0, 3.25), (0.15, 0, 4.45)),
        ("arm_r", "torso", (0, -1.06, 2.85), (0.34, -1.48, 1.35)),
        ("arm_l", "torso", (0, 1.06, 2.85), (0.34, 1.48, 1.35)),
        ("shards", "torso", (0, 0, 2.25), (0, 0, 3.05)),
    ])

    # Inverted Obelisk Monolith Torso (hovering Z=0.68..3.30)
    obelisk = kit.add_lofted_tube("VF_Obelisk", [
        ((0.0, 0.0, 0.68), 0.16, 0.14),
        ((0.0, 0.0, 1.32), 0.56, 0.44),
        ((0.0, 0.0, 2.25), 0.88, 0.68),
        ((0.0, 0.0, 3.22), 1.04, 0.74),
    ], 8, mat=m_basalt, smooth=False)
    kit.bind_to_bone(obelisk, arm, "torso")

    for ri, (rz, sx, sy) in enumerate(((1.55, 1.05, 0.85), (2.15, 1.48, 1.10), (2.82, 1.72, 1.20))):
        rib = kit.add_beveled_armor_plate(f"VF_Rib{ri}", (0.04, 0.0, rz), (sx, sy, 0.34), 0.05, mat=m_slate)
        kit.bind_to_bone(rib, arm, "torso")

    core_frame = kit.add_torus_ring("VF_CoreFrame", (0.58, 0.0, 2.38), 0.46, 0.10, (0, 90, 0), 16, 6, mat=m_slate)
    kit.bind_to_bone(core_frame, arm, "torso")
    rift_core = kit.add_dome_or_orb("VF_RiftCore", (0.58, 0.0, 2.38), (0.32, 0.38, 0.38), 12, 8, mat=m_cyan)
    kit.bind_to_bone(rift_core, arm, "torso")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        pauldron = kit.add_beveled_armor_plate(
            f"VF_Pauldron{sname}", (-0.04, 1.02 * sgn, 3.12), (1.05, 0.76, 0.72), 0.07,
            rot_deg=(14 * sgn, 0, 0), taper_top_x=0.72, mat=m_basalt
        )
        kit.bind_to_bone(pauldron, arm, "torso")
        trim = kit.add_beveled_armor_plate(
            f"VF_PauldronRune{sname}", (0.42, 1.02 * sgn, 3.12), (0.14, 0.48, 0.18), 0.02, mat=m_cyan
        )
        kit.bind_to_bone(trim, arm, "torso")

    helm = kit.add_beveled_armor_plate(
        "VF_Helm", (0.04, 0.0, 3.92), (0.94, 0.98, 1.06), 0.07, taper_top_x=0.45, taper_top_y=0.45, mat=m_basalt
    )
    kit.bind_to_bone(helm, arm, "head")
    visor_slot = kit.add_beveled_armor_plate("VF_VisorSlot", (0.46, 0.0, 3.82), (0.24, 0.78, 0.24), 0.03, mat=m_slate)
    kit.bind_to_bone(visor_slot, arm, "head")
    eye_orb = kit.add_dome_or_orb("VF_VisorEye", (0.54, 0.0, 3.82), (0.16, 0.30, 0.12), 10, 6, mat=m_crimson)
    kit.bind_to_bone(eye_orb, arm, "head")
    crest_sp = kit.add_spike_or_claw("VF_HelmCrest", (0.0, 0.0, 4.38), (0.0, 0.0, 0.56), 0.14, 6, mat=m_slate)
    kit.bind_to_bone(crest_sp, arm, "head")

    # Continuous Connected Stone-Tendon Arms + Segmented Cuffs (ZERO detached floating cubes!)
    for sgn, bname, side in ((-1.0, "arm_r", "R"), (1.0, "arm_l", "L")):
        y = 1.06 * sgn
        tendon = kit.add_lofted_tube(f"VF_ArmCore{side}", [
            ((0.02, y, 2.90), 0.24, 0.24),
            ((0.18, y * 1.24, 2.26), 0.22, 0.22),
            ((0.36, y * 1.32, 1.66), 0.22, 0.22),
            ((0.44, y * 1.26, 1.22), 0.24, 0.24),
        ], 8, mat=m_basalt)
        kit.bind_to_bone(tendon, arm, bname)
        for seg_i, (sx, sy, sz, sr) in enumerate((
            (0.06, y * 1.06, 2.74, 0.28),
            (0.18, y * 1.24, 2.24, 0.26),
            (0.32, y * 1.30, 1.72, 0.24),
        )):
            seg = kit.add_beveled_armor_plate(
                f"VF_ArmSeg{side}_{seg_i}", (sx, sy, sz), (sr * 1.9, sr * 1.9, 0.36), 0.05, mat=m_slate if seg_i % 2 else m_basalt
            )
            kit.bind_to_bone(seg, arm, bname)
        claw = kit.add_beveled_armor_plate(f"VF_ClawBase{side}", (0.44, y * 1.24, 1.22), (0.48, 0.44, 0.44), 0.05, mat=m_basalt)
        kit.bind_to_bone(claw, arm, bname)
        for fi, fy in enumerate((-0.14, 0.0, 0.14)):
            finger = kit.add_spike_or_claw(
                f"VF_Finger{side}_{fi}", (0.46, y * 1.24 + fy, 1.06), (0.16, -0.06 * sgn, -0.34), 0.075, 5, mat=m_cyan if fi == 1 else m_slate
            )
            kit.bind_to_bone(finger, arm, bname)

    for si, (sx, sy, sz) in enumerate(((1.12, -1.05, 2.75), (-1.05, -0.95, 2.45), (-0.95, 1.05, 2.95), (1.02, 0.98, 2.35))):
        sh = kit.add_beveled_armor_plate(f"VF_Shard{si}", (sx, sy, sz), (0.28, 0.22, 0.62), 0.03, (12 * si, 18, 20 * si), taper_top_x=0.35, mat=m_basalt)
        kit.bind_to_bone(sh, arm, "shards")
        tip = kit.add_dome_or_orb(f"VF_ShardTip{si}", (sx, sy, sz), (0.14, 0.14, 0.16), 6, 4, mat=m_cyan)
        kit.bind_to_bone(tip, arm, "shards")

    slash_fx = kit.add_crescent_arc(
        "VF_SlashFX", radius_outer=1.92, radius_inner=1.18, arc_deg_start=-52, arc_deg_end=76,
        thickness=0.12, center=(1.35, -0.14, 2.38), rot_deg=(10, 14, -8), mat=m_cyan
    )
    kit.bind_to_bone(slash_fx, arm, "root")
    ring_fx = kit.add_torus_ring("VF_RiftRingFX", (1.38, -0.08, 2.45), 0.84, 0.11, (64, 16, -24), 20, 6, mat=m_cyan)
    kit.bind_to_bone(ring_fx, arm, "root")

    poses = {}
    poses[1] = {"shards": {"rot": (0, 0, 0)}}
    poses[2] = {"torso": {"loc": (0, 0, 0.18)}, "arm_r": {"rot": (0, -8, 0)}, "arm_l": {"rot": (0, 8, 0)}, "shards": {"rot": (0, 0, 45)}}
    poses[3] = {"torso": {"loc": (0, 0, 0.30)}, "arm_r": {"rot": (0, -14, 0)}, "arm_l": {"rot": (0, 14, 0)}, "shards": {"rot": (0, 0, 90)}}
    poses[4] = {"torso": {"loc": (0, 0, 0.14)}, "shards": {"rot": (0, 0, 135)}}

    poses[5] = {"torso": {"loc": (0.14, 0, 0.22), "rot": (0, 12, 0)}, "arm_r": {"rot": (0, -18, 0)}, "arm_l": {"rot": (0, 14, 0)}, "shards": {"rot": (0, 0, 60)}}
    poses[6] = {"torso": {"loc": (0.26, 0, 0.32), "rot": (0, 16, 0)}, "shards": {"rot": (0, 0, 120)}}
    poses[7] = {"torso": {"loc": (0.16, 0, 0.18), "rot": (0, 10, 0)}, "shards": {"rot": (0, 0, 180)}}
    poses[8] = {"torso": {"loc": (0.04, 0, 0.06)}, "shards": {"rot": (0, 0, 240)}}

    poses[9] = {"torso": {"loc": (-0.14, 0, 0.18), "rot": (0, -14, 0)}, "arm_r": {"rot": (-14, -28, 0)}, "arm_l": {"rot": (14, -28, 0)}, "shards": {"scale": (1.16, 1.16, 1.16), "rot": (0, 0, 70)}}
    poses[10] = {"torso": {"loc": (-0.24, 0, 0.28), "rot": (0, -20, 0)}, "arm_r": {"rot": (-22, -44, 0)}, "arm_l": {"rot": (22, -44, 0)}, "shards": {"scale": (1.24, 1.24, 1.24), "rot": (0, 0, 140)}}
    poses[11] = {"torso": {"loc": (-0.28, 0, 0.32), "rot": (0, -24, 0)}, "arm_r": {"rot": (-28, -54, 0)}, "arm_l": {"rot": (28, -54, 0)}, "shards": {"scale": (1.30, 1.30, 1.30), "rot": (0, 0, 210)}}
    poses[12] = {"torso": {"loc": (-0.30, 0, 0.34), "rot": (0, -26, 0)}, "arm_r": {"rot": (-32, -60, 0)}, "arm_l": {"rot": (32, -60, 0)}, "shards": {"scale": (1.34, 1.34, 1.34), "rot": (0, 0, 280)}}

    poses[13] = {"torso": {"loc": (0.20, 0, 0.14), "rot": (0, 14, 0)}, "arm_r": {"rot": (0, -38, 0)}, "arm_l": {"rot": (0, 20, 0)}}
    poses[14] = {"torso": {"loc": (0.40, 0, -0.06), "rot": (0, 26, 0)}, "arm_r": {"rot": (20, 62, 0)}, "arm_l": {"rot": (-14, 44, 0)}}
    poses[15] = {"torso": {"loc": (0.30, 0, -0.02), "rot": (0, 20, 0)}, "arm_r": {"rot": (16, 48, 0)}, "arm_l": {"rot": (-12, 34, 0)}}
    poses[16] = {"torso": {"loc": (0.12, 0, 0.04)}, "arm_r": {"rot": (0, 16, 0)}}

    poses[17] = {"torso": {"loc": (-0.08, 0, 0.22), "rot": (0, -14, 0)}, "arm_r": {"rot": (-22, -28, 0)}, "arm_l": {"rot": (22, -28, 0)}, "shards": {"rot": (0, 0, 80)}}
    poses[18] = {"torso": {"loc": (0.04, 0, 0.34), "rot": (0, -18, 0)}, "arm_r": {"rot": (-30, -40, 0)}, "arm_l": {"rot": (30, -40, 0)}, "shards": {"rot": (0, 0, 170), "scale": (1.28, 1.28, 1.28)}}
    poses[19] = {"torso": {"loc": (0.10, 0, 0.30), "rot": (0, -12, 0)}, "arm_r": {"rot": (-26, -36, 0)}, "arm_l": {"rot": (26, -36, 0)}, "shards": {"rot": (0, 0, 260), "scale": (1.32, 1.32, 1.32)}}
    poses[20] = {"torso": {"loc": (0.04, 0, 0.14)}, "shards": {"rot": (0, 0, 320)}}

    poses[21] = {"torso": {"loc": (-0.20, 0, 0.08), "rot": (0, -16, -10)}, "head": {"rot": (0, -20, 0)}}
    poses[22] = {"torso": {"loc": (-0.34, 0, -0.04), "rot": (0, -26, -16)}, "head": {"rot": (0, -28, 0)}, "arm_r": {"rot": (22, -24, 0)}, "arm_l": {"rot": (-22, -24, 0)}}
    poses[23] = {"torso": {"loc": (-0.18, 0, 0.0), "rot": (0, -14, -8)}}
    poses[24] = {"torso": {"loc": (-0.06, 0, 0.02), "rot": (0, -4, 0)}}

    # Ground-shatter monolith collapse (local Y = world Z!)
    poses[25] = {"torso": {"loc": (0, 0, -0.45), "rot": (0, 22, 0)}, "arm_r": {"rot": (24, 18, 0)}, "arm_l": {"rot": (-24, 18, 0)}, "shards": {"loc": (0, 0, -0.35)}}
    poses[26] = {"torso": {"loc": (0, 0, -0.95), "rot": (0, 48, 0)}, "arm_r": {"rot": (42, 30, 0)}, "arm_l": {"rot": (-42, 30, 0)}, "shards": {"loc": (0, 0, -0.85), "scale": (0.75, 0.75, 0.75)}}
    poses[27] = {"torso": {"loc": (0, 0, -1.25), "rot": (0, 68, 0)}, "root": {"scale": (1.02, 0.42, 1.02)}, "shards": {"loc": (0, 0, -1.25), "scale": (0.35, 0.35, 0.35)}}
    poses[28] = {"root": {"scale": (1.05, 0.24, 1.05), "loc": (0, 0, 0.02)}, "torso": {"loc": (0, 0, -1.38), "rot": (0, 78, 0)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={slash_fx: [14, 15], ring_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r01")


# ============================================================================
# 4. TERRO BOSS FOSSO R02 (128x128 Boss — Micélio Soberano)
# ============================================================================
def build_terro_boss_fosso_r02() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.08, foot_margin_px=6.5)

    m_bark = kit.make_toon_mat("MS_Bark", "#181321", "#2f253b", "#4e3e5e", "#78648c", "#7ee0ce", 0.32)
    m_cap = kit.make_toon_mat("MS_CapViolet", "#180a2e", "#33155e", "#5c289c", "#9454d6", "#b599ff", 0.30)
    m_gill = kit.make_toon_mat("MS_GillDark", "#101629", "#1f2b4a", "#354975", "#5673ad", "#7ae0d6", 0.28)
    m_cyan = kit.make_toon_mat("MS_SporeCyan", "#0e6b54", "#20ba8c", "#63ffd0", "#dcfff4", "#ffffff", 0.18, emissive_hex="#4affc6")
    m_amber = kit.make_toon_mat("MS_AmberEmis", "#5c2d0c", "#a85816", "#eb9734", "#ffe094", "#ffffff", 0.18, emissive_hex="#ffaa33")

    arm = kit.create_armature("MicelioSoberanoBoss", rot_z_deg=-50.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("trunk", "root", (0, 0, 0.45), (0, 0, 3.05)),
        ("cap", "trunk", (0, 0, 3.05), (0, 0, 4.75)),
        ("arm_r", "trunk", (0, -0.78, 2.38), (0.38, -1.48, 1.35)),
        ("arm_l", "trunk", (0, 0.78, 2.38), (0.38, 1.48, 1.35)),
        ("spores", "cap", (0, 0, 3.55), (0, 0, 4.35)),
    ])

    for ri, ang_deg in enumerate((25, 115, 205, 295)):
        a = math.radians(ang_deg)
        rt = kit.add_lofted_tube(f"MS_Root{ri}", [
            ((math.cos(a) * 0.32, math.sin(a) * 0.32, 0.75), 0.34, 0.32),
            ((math.cos(a) * 0.92, math.sin(a) * 0.92, 0.34), 0.26, 0.24),
            ((math.cos(a) * 1.44, math.sin(a) * 1.44, 0.14), 0.14, 0.14),
        ], 8, mat=m_bark)
        kit.bind_to_bone(rt, arm, "root")

    trunk = kit.add_lofted_tube("MS_Trunk", [
        ((0.0, 0.0, 0.16), 0.72, 0.68),
        ((-0.10, 0.0, 1.15), 0.56, 0.54),
        ((0.02, 0.0, 2.15), 0.64, 0.60),
        ((0.08, 0.0, 3.12), 0.76, 0.70),
    ], 12, mat=m_bark)
    kit.bind_to_bone(trunk, arm, "trunk")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        eye = kit.add_dome_or_orb(f"MS_Eye{sname}", (0.58, 0.26 * sgn, 2.68), (0.14, 0.11, 0.10), 8, 6, mat=m_cyan)
        kit.bind_to_bone(eye, arm, "trunk")
        cheek_sh = kit.add_dome_or_orb(f"MS_Shelf{sname}", (0.28, 0.62 * sgn, 1.88), (0.38, 0.44, 0.16), 10, 6, hemi_z_cut=-0.05, mat=m_cap)
        kit.bind_to_bone(cheek_sh, arm, "trunk")
    chest_cavity = kit.add_dome_or_orb("MS_ChestGlow", (0.58, 0.0, 1.92), (0.22, 0.24, 0.34), 10, 6, mat=m_cyan)
    kit.bind_to_bone(chest_cavity, arm, "trunk")

    gill_main = kit.add_dome_or_orb("MS_MainGill", (0.0, 0.0, 3.12), (1.58, 1.58, 0.34), 16, 6, mat=m_gill)
    kit.bind_to_bone(gill_main, arm, "cap")
    cap_main = kit.add_dome_or_orb("MS_MainCap", (0.0, 0.0, 3.20), (1.72, 1.72, 0.96), 16, 10, hemi_z_cut=-0.05, mat=m_cap)
    kit.bind_to_bone(cap_main, arm, "cap")
    cap_crown = kit.add_dome_or_orb("MS_CrownCap", (0.0, 0.0, 3.96), (1.02, 1.02, 0.64), 14, 8, hemi_z_cut=-0.05, mat=m_cap)
    kit.bind_to_bone(cap_crown, arm, "cap")
    cap_spire = kit.add_dome_or_orb("MS_SpireCap", (0.0, 0.0, 4.46), (0.48, 0.48, 0.42), 10, 6, hemi_z_cut=-0.05, mat=m_gill)
    kit.bind_to_bone(cap_spire, arm, "cap")

    pustules = [
        (0.98, -0.58, 3.74, 0.22),
        (1.04, 0.52, 3.68, 0.20),
        (0.24, -1.10, 3.66, 0.19),
        (-0.34, 1.05, 3.68, 0.19),
        (-0.88, -0.45, 3.76, 0.20),
        (0.32, 0.0, 4.38, 0.22),
    ]
    for pi, (px, py, pz, pr) in enumerate(pustules):
        p_mat = m_amber if pi % 2 == 0 else m_cyan
        pod = kit.add_dome_or_orb(f"MS_Pod{pi}", (px, py, pz), (pr, pr, pr * 0.72), 8, 6, mat=p_mat)
        kit.bind_to_bone(pod, arm, "cap")

    for li, ang_deg in enumerate((-65, -18, 22, 68, 140, 215)):
        a = math.radians(ang_deg)
        lx, ly = math.cos(a) * 1.32, math.sin(a) * 1.32
        cord = kit.add_spike_or_claw(f"MS_Cord{li}", (lx, ly, 3.04), (0.0, 0.0, -0.42), 0.04, 5, mat=m_bark)
        kit.bind_to_bone(cord, arm, "cap")
        lant = kit.add_dome_or_orb(f"MS_Lantern{li}", (lx, ly, 2.58), (0.13, 0.13, 0.15), 8, 6, mat=m_cyan)
        kit.bind_to_bone(lant, arm, "cap")

    for sgn, bname, side in ((-1.0, "arm_r", "R"), (1.0, "arm_l", "L")):
        y = 0.82 * sgn
        arm_tube = kit.add_lofted_tube(f"MS_Arm{side}", [
            ((0.05, y, 2.38), 0.30, 0.28),
            ((0.28, y * 1.48, 1.88), 0.26, 0.24),
            ((0.46, y * 1.62, 1.24), 0.34, 0.32),
        ], 10, mat=m_bark)
        kit.bind_to_bone(arm_tube, arm, bname)
        sh_cap = kit.add_dome_or_orb(f"MS_ArmCap{side}", (0.10, y * 1.15, 2.55), (0.48, 0.56, 0.24), 10, 6, hemi_z_cut=-0.05, mat=m_cap)
        kit.bind_to_bone(sh_cap, arm, bname)
        fist = kit.add_dome_or_orb(f"MS_Fist{side}", (0.50, y * 1.64, 1.12), (0.40, 0.38, 0.36), 10, 6, mat=m_gill)
        kit.bind_to_bone(fist, arm, bname)
        knuckle = kit.add_dome_or_orb(f"MS_FistGlow{side}", (0.72, y * 1.66, 1.12), (0.16, 0.16, 0.16), 8, 6, mat=m_cyan)
        kit.bind_to_bone(knuckle, arm, bname)

    for oi, (ox, oy, oz) in enumerate(((1.65, -0.78, 3.32), (-1.45, -0.88, 3.15), (-0.82, 1.48, 3.45), (0.85, 1.45, 3.20))):
        orb = kit.add_dome_or_orb(f"MS_OrbitSpore{oi}", (ox, oy, oz), (0.20, 0.20, 0.20), 8, 6, mat=m_cyan if oi % 2 == 0 else m_amber)
        kit.bind_to_bone(orb, arm, "spores")

    slam_fx = kit.add_crescent_arc(
        "MS_RootArcFX", radius_outer=1.92, radius_inner=1.18, arc_deg_start=-46, arc_deg_end=76,
        thickness=0.12, center=(1.28, -0.18, 2.25), rot_deg=(12, 16, -6), mat=m_cyan
    )
    kit.bind_to_bone(slam_fx, arm, "root")
    corona_fx = kit.add_torus_ring("MS_SporeCoronaFX", (1.35, -0.06, 3.05), 0.88, 0.12, (62, 18, -22), 20, 6, mat=m_cyan)
    kit.bind_to_bone(corona_fx, arm, "root")

    poses = {}
    poses[1] = {"spores": {"rot": (0, 0, 0)}}
    poses[2] = {"trunk": {"loc": (0, 0, -0.08)}, "cap": {"scale": (1.06, 0.94, 1.06)}, "spores": {"rot": (0, 0, 45)}}
    poses[3] = {"trunk": {"loc": (0, 0, -0.14)}, "cap": {"scale": (1.10, 0.90, 1.10)}, "spores": {"rot": (0, 0, 90)}}
    poses[4] = {"trunk": {"loc": (0, 0, -0.05)}, "spores": {"rot": (0, 0, 135)}}

    poses[5] = {"trunk": {"loc": (0.12, 0, 0.10), "rot": (0, 10, 0)}, "arm_r": {"rot": (0, -20, 0)}, "arm_l": {"rot": (0, 20, 0)}, "spores": {"rot": (0, 0, 60)}}
    poses[6] = {"trunk": {"loc": (0.24, 0, -0.04), "rot": (0, 16, 0)}, "arm_r": {"rot": (0, 18, 0)}, "arm_l": {"rot": (0, -18, 0)}, "spores": {"rot": (0, 0, 120)}}
    poses[7] = {"trunk": {"loc": (0.12, 0, 0.10), "rot": (0, 8, 0)}, "spores": {"rot": (0, 0, 180)}}
    poses[8] = {"trunk": {"loc": (0.04, 0, 0.0)}, "spores": {"rot": (0, 0, 240)}}

    poses[9] = {"trunk": {"loc": (-0.12, 0, -0.10), "rot": (0, -10, 0)}, "cap": {"scale": (1.12, 0.84, 1.12)}, "arm_r": {"rot": (0, -34, 0)}, "arm_l": {"rot": (0, -34, 0)}, "spores": {"rot": (0, 0, 75), "scale": (1.16, 1.16, 1.16)}}
    poses[10] = {"trunk": {"loc": (-0.20, 0, -0.18), "rot": (0, -16, 0)}, "cap": {"scale": (1.18, 0.78, 1.18)}, "arm_r": {"rot": (0, -56, 0)}, "arm_l": {"rot": (0, -56, 0)}, "spores": {"rot": (0, 0, 150), "scale": (1.26, 1.26, 1.26)}}
    poses[11] = {"trunk": {"loc": (-0.24, 0, -0.20), "rot": (0, -20, 0)}, "cap": {"scale": (1.22, 0.74, 1.22)}, "arm_r": {"rot": (0, -68, 0)}, "arm_l": {"rot": (0, -68, 0)}, "spores": {"rot": (0, 0, 225), "scale": (1.32, 1.32, 1.32)}}
    poses[12] = {"trunk": {"loc": (-0.26, 0, -0.22), "rot": (0, -22, 0)}, "cap": {"scale": (1.25, 0.70, 1.25)}, "arm_r": {"rot": (0, -76, 0)}, "arm_l": {"rot": (0, -76, 0)}, "spores": {"rot": (0, 0, 300), "scale": (1.36, 1.36, 1.36)}}

    poses[13] = {"trunk": {"loc": (0.18, 0, 0.06), "rot": (0, 12, 0)}, "arm_r": {"rot": (0, 28, 0)}, "arm_l": {"rot": (0, 24, 0)}}
    poses[14] = {"trunk": {"loc": (0.36, 0, -0.14), "rot": (0, 24, 0)}, "arm_r": {"rot": (0, 62, 0)}, "arm_l": {"rot": (0, 56, 0)}}
    poses[15] = {"trunk": {"loc": (0.28, 0, -0.10), "rot": (0, 18, 0)}, "arm_r": {"rot": (0, 48, 0)}, "arm_l": {"rot": (0, 44, 0)}}
    poses[16] = {"trunk": {"loc": (0.10, 0, -0.02)}, "arm_r": {"rot": (0, 16, 0)}}

    poses[17] = {"trunk": {"loc": (0, 0, 0.14)}, "cap": {"scale": (1.14, 0.88, 1.14)}, "arm_r": {"rot": (-24, -44, 0)}, "arm_l": {"rot": (24, -44, 0)}, "spores": {"rot": (0, 0, 80)}}
    poses[18] = {"trunk": {"loc": (0.08, 0, 0.22)}, "cap": {"scale": (1.22, 0.80, 1.22)}, "arm_r": {"rot": (-34, -64, 0)}, "arm_l": {"rot": (34, -64, 0)}, "spores": {"rot": (0, 0, 175), "scale": (1.32, 1.32, 1.32)}}
    poses[19] = {"trunk": {"loc": (0.12, 0, 0.20)}, "cap": {"scale": (1.20, 0.82, 1.20)}, "arm_r": {"rot": (-30, -58, 0)}, "arm_l": {"rot": (30, -58, 0)}, "spores": {"rot": (0, 0, 270), "scale": (1.36, 1.36, 1.36)}}
    poses[20] = {"trunk": {"loc": (0.04, 0, 0.08)}, "spores": {"rot": (0, 0, 330)}}

    poses[21] = {"trunk": {"loc": (-0.20, 0, 0.04), "rot": (0, -16, -10)}}
    poses[22] = {"trunk": {"loc": (-0.34, 0, -0.04), "rot": (0, -26, -16)}, "arm_r": {"rot": (22, -24, 0)}, "arm_l": {"rot": (-22, -24, 0)}}
    poses[23] = {"trunk": {"loc": (-0.18, 0, -0.02), "rot": (0, -14, -8)}}
    poses[24] = {"trunk": {"loc": (-0.06, 0, 0.0), "rot": (0, -4, 0)}}

    # Felled topple death: canopy pitches forward + squashes vertically along local Y (=world Z!)
    poses[25] = {"trunk": {"loc": (0, 0, -0.25), "rot": (0, 26, 0)}, "cap": {"scale": (1.10, 0.78, 1.10)}}
    poses[26] = {"trunk": {"loc": (0, 0, -0.68), "rot": (0, 52, 0)}, "cap": {"scale": (1.18, 0.54, 1.18)}}
    poses[27] = {"trunk": {"loc": (0, 0, -1.05), "rot": (0, 68, 0)}, "root": {"scale": (1.02, 0.46, 1.02)}, "spores": {"scale": (0.2, 0.2, 0.2)}}
    poses[28] = {"root": {"scale": (1.05, 0.25, 1.05), "loc": (0, 0, 0.02)}, "trunk": {"loc": (0, 0, -1.18), "rot": (0, 76, 0)}, "spores": {"scale": (0.02, 0.02, 0.02)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={slam_fx: [14, 15], corona_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r02")


# ============================================================================
# 5. TERRO BOSS FOSSO R03 (128x128 Boss — Escavador Ferro-Negro)
# ============================================================================
def build_terro_boss_fosso_r03() -> None:
    kit.open_studio_template(is_boss=True, x_offset=0.14, foot_margin_px=6.5)

    m_iron = kit.make_toon_mat("EF_BlackIron", "#101218", "#222630", "#3c4354", "#66708a", "#ffaa66", 0.28)
    m_steel = kit.make_toon_mat("EF_Steel", "#20252b", "#404854", "#6e7a8c", "#a3b1c4", "#d6e2f2", 0.30)
    m_brass = kit.make_toon_mat("EF_Brass", "#422a0d", "#825518", "#c48529", "#f5c15b", "#ffe39c", 0.32)
    m_magma = kit.make_toon_mat("EF_MagmaEmis", "#801a08", "#db4112", "#ff8826", "#ffe899", "#ffffff", 0.18, emissive_hex="#ff6f1f")

    arm = kit.create_armature("EscavadorBoss", rot_z_deg=-54.0)
    kit.add_bones(arm, [
        ("root", None, (0, 0, 0), (0, 0, 0.7)),
        ("pelvis", "root", (0, 0, 1.35), (0, 0, 1.75)),
        ("torso", "pelvis", (0, 0, 1.75), (0.15, 0, 3.65)),
        ("head", "torso", (0.25, 0, 3.55), (0.58, 0, 4.18)),
        ("arm_r", "torso", (0.10, -1.25, 3.15), (0.85, -1.35, 2.05)),
        ("drill", "arm_r", (0.85, -1.35, 2.05), (2.25, -1.35, 1.85)),
        ("arm_l", "torso", (0.10, 1.25, 3.15), (0.55, 1.35, 1.75)),
        ("leg_r", "pelvis", (-0.05, -0.78, 1.35), (0.0, -0.82, 0.06)),
        ("leg_l", "pelvis", (-0.05, 0.78, 1.35), (0.0, 0.82, 0.06)),
    ])

    pelvis = kit.add_beveled_armor_plate("EF_Pelvis", (0.0, 0.0, 1.52), (1.18, 1.62, 0.68), 0.09, mat=m_iron)
    kit.bind_to_bone(pelvis, arm, "pelvis")
    belt_buckle = kit.add_beveled_armor_plate("EF_WaistGuard", (0.52, 0.0, 1.56), (0.34, 0.88, 0.44), 0.05, mat=m_brass)
    kit.bind_to_bone(belt_buckle, arm, "pelvis")

    for sgn, bname, side in ((-1.0, "leg_r", "R"), (1.0, "leg_l", "L")):
        y = 0.78 * sgn
        thigh = kit.add_lofted_tube(f"EF_Thigh{side}", [
            ((-0.05, y, 1.48), 0.36, 0.34),
            ((0.02, y, 0.88), 0.40, 0.38),
            ((0.04, y, 0.34), 0.38, 0.36),
        ], 10, mat=m_iron)
        kit.bind_to_bone(thigh, arm, bname)
        knee = kit.add_beveled_armor_plate(f"EF_Knee{side}", (0.36, y, 0.86), (0.36, 0.56, 0.48), 0.05, mat=m_brass)
        kit.bind_to_bone(knee, arm, bname)
        tread = kit.add_beveled_armor_plate(f"EF_Boot{side}", (0.16, y, 0.24), (1.08, 0.68, 0.48), 0.07, mat=m_steel)
        kit.bind_to_bone(tread, arm, bname)

    chassis = kit.add_beveled_armor_plate("EF_Chassis", (0.0, 0.0, 2.75), (1.42, 1.98, 1.88), 0.14, (0, 6, 0), taper_top_x=0.88, mat=m_iron)
    kit.bind_to_bone(chassis, arm, "torso")
    collar = kit.add_beveled_armor_plate("EF_Collar", (0.16, 0.0, 3.62), (1.02, 1.56, 0.44), 0.07, mat=m_brass)
    kit.bind_to_bone(collar, arm, "torso")

    furnace_core = kit.add_dome_or_orb("EF_FurnaceCore", (0.68, 0.0, 2.58), (0.28, 0.52, 0.58), 10, 8, mat=m_magma)
    kit.bind_to_bone(furnace_core, arm, "torso")
    for gi in (-0.28, 0.0, 0.28):
        bar = kit.add_beveled_armor_plate(f"EF_GrateBar{gi}", (0.86, gi, 2.58), (0.14, 0.08, 0.94), 0.02, mat=m_iron)
        kit.bind_to_bone(bar, arm, "torso")

    for sgn, sname in ((-1.0, "R"), (1.0, "L")):
        pauldron = kit.add_beveled_armor_plate(
            f"EF_Pauldron{sname}", (0.04, 1.24 * sgn, 3.38), (1.18, 0.88, 0.86), 0.09,
            rot_deg=(16 * sgn, 0, 0), taper_top_x=0.72, mat=m_steel
        )
        kit.bind_to_bone(pauldron, arm, "torso")
        hazard = kit.add_beveled_armor_plate(f"EF_HazardTrim{sname}", (0.58, 1.24 * sgn, 3.32), (0.16, 0.64, 0.26), 0.03, mat=m_brass)
        kit.bind_to_bone(hazard, arm, "torso")
        stack = kit.add_lofted_tube(f"EF_Chimney{sname}", [
            ((-0.55, 0.64 * sgn, 3.35), 0.24, 0.24),
            ((-0.92, 0.72 * sgn, 4.18), 0.20, 0.20),
            ((-1.08, 0.76 * sgn, 4.72), 0.26, 0.26),
        ], 10, mat=m_iron)
        kit.bind_to_bone(stack, arm, "torso")
        vent = kit.add_dome_or_orb(f"EF_StackGlow{sname}", (-1.08, 0.76 * sgn, 4.72), (0.18, 0.18, 0.12), 8, 6, mat=m_magma)
        kit.bind_to_bone(vent, arm, "torso")

    helm = kit.add_beveled_armor_plate("EF_Helm", (0.48, 0.0, 3.84), (0.86, 0.86, 0.74), 0.09, taper_top_x=0.78, mat=m_steel)
    kit.bind_to_bone(helm, arm, "head")
    visor = kit.add_beveled_armor_plate("EF_Visor", (0.88, 0.0, 3.84), (0.18, 0.56, 0.24), 0.03, mat=m_magma)
    kit.bind_to_bone(visor, arm, "head")
    cage = kit.add_beveled_armor_plate("EF_HelmCage", (0.94, 0.0, 3.84), (0.14, 0.64, 0.08), 0.015, mat=m_iron)
    kit.bind_to_bone(cage, arm, "head")

    upper_r = kit.add_lofted_tube("EF_UpperArmR", [
        ((0.10, -1.25, 3.05), 0.34, 0.32),
        ((0.46, -1.36, 2.38), 0.32, 0.30),
        ((0.82, -1.36, 2.08), 0.38, 0.36),
    ], 10, mat=m_iron)
    kit.bind_to_bone(upper_r, arm, "arm_r")
    drill_collar = kit.add_beveled_armor_plate("EF_DrillCollar", (0.88, -1.36, 2.06), (0.48, 0.84, 0.84), 0.06, mat=m_brass)
    kit.bind_to_bone(drill_collar, arm, "drill")
    drill_cone = kit.add_lofted_tube("EF_SiegeDrill", [
        ((1.05, -1.36, 2.02), 0.52, 0.52),
        ((1.52, -1.36, 1.96), 0.38, 0.38),
        ((1.98, -1.36, 1.90), 0.22, 0.22),
        ((2.42, -1.36, 1.84), 0.04, 0.04),
    ], 12, mat=m_steel, smooth=False)
    kit.bind_to_bone(drill_cone, arm, "drill")
    for r_i, (rx, rr) in enumerate(((1.26, 0.49), (1.62, 0.36), (1.96, 0.24))):
        flange = kit.add_torus_ring(f"EF_DrillFlange{r_i}", (rx, -1.36, 2.00 - r_i * 0.05), rr, 0.075, (0, 90, 0), 14, 5, mat=m_brass if r_i == 0 else m_magma)
        kit.bind_to_bone(flange, arm, "drill")

    upper_l = kit.add_lofted_tube("EF_UpperArmL", [
        ((0.10, 1.25, 3.05), 0.34, 0.32),
        ((0.36, 1.38, 2.34), 0.32, 0.30),
        ((0.62, 1.38, 1.78), 0.36, 0.34),
    ], 10, mat=m_iron)
    kit.bind_to_bone(upper_l, arm, "arm_l")
    gauntlet_l = kit.add_beveled_armor_plate("EF_CrusherPalmL", (0.76, 1.38, 1.62), (0.64, 0.62, 0.58), 0.07, mat=m_steel)
    kit.bind_to_bone(gauntlet_l, arm, "arm_l")
    for ci, (cy, cz) in enumerate(((-0.20, 0.16), (0.20, 0.16), (0.0, -0.22))):
        prong = kit.add_spike_or_claw(f"EF_CrusherProng{ci}", (0.98, 1.38 + cy, 1.62 + cz), (0.56, -cy * 0.4, -cz * 0.4), 0.11, 6, mat=m_brass)
        kit.bind_to_bone(prong, arm, "arm_l")

    gouge_fx = kit.add_crescent_arc(
        "EF_DrillArcFX", radius_outer=1.96, radius_inner=1.22, arc_deg_start=-48, arc_deg_end=74,
        thickness=0.12, center=(1.58, -0.28, 2.08), rot_deg=(10, 16, -6), mat=m_magma
    )
    kit.bind_to_bone(gouge_fx, arm, "root")
    seismic_fx = kit.add_torus_ring("EF_SeismicRingFX", (1.65, -0.18, 2.45), 0.84, 0.12, (62, 16, -20), 20, 6, mat=m_magma)
    kit.bind_to_bone(seismic_fx, arm, "root")

    poses = {}
    poses[1] = {}
    poses[2] = {"torso": {"loc": (0, 0, -0.08)}, "arm_r": {"rot": (0, 6, 0)}, "drill": {"rot": (60, 0, 0)}, "arm_l": {"rot": (0, 6, 0)}}
    poses[3] = {"torso": {"loc": (0, 0, -0.14)}, "arm_r": {"rot": (0, 10, 0)}, "drill": {"rot": (120, 0, 0)}, "arm_l": {"rot": (0, 10, 0)}}
    poses[4] = {"torso": {"loc": (0, 0, -0.04)}, "drill": {"rot": (180, 0, 0)}}

    poses[5] = {"pelvis": {"loc": (0.12, 0, 0.08)}, "leg_r": {"rot": (0, -24, 0)}, "leg_l": {"rot": (0, 22, 0)}, "arm_r": {"rot": (0, 12, 0)}, "arm_l": {"rot": (0, -18, 0)}, "drill": {"rot": (90, 0, 0)}}
    poses[6] = {"pelvis": {"loc": (0.24, 0, -0.06)}, "torso": {"rot": (0, 8, 0)}, "drill": {"rot": (180, 0, 0)}}
    poses[7] = {"pelvis": {"loc": (0.14, 0, 0.08)}, "leg_r": {"rot": (0, 22, 0)}, "leg_l": {"rot": (0, -24, 0)}, "arm_r": {"rot": (0, -16, 0)}, "arm_l": {"rot": (0, 18, 0)}, "drill": {"rot": (270, 0, 0)}}
    poses[8] = {"pelvis": {"loc": (0.04, 0, -0.02)}}

    poses[9] = {"torso": {"rot": (0, -14, -10)}, "arm_r": {"rot": (0, -34, -14)}, "arm_l": {"rot": (0, -24, 0)}, "drill": {"rot": (120, 0, 0)}}
    poses[10] = {"torso": {"rot": (0, -22, -16)}, "arm_r": {"rot": (0, -52, -22)}, "arm_l": {"rot": (0, -36, 0)}, "drill": {"rot": (240, 0, 0)}}
    poses[11] = {"torso": {"rot": (0, -26, -20)}, "arm_r": {"rot": (0, -64, -26)}, "arm_l": {"rot": (0, -44, 0)}, "drill": {"rot": (360, 0, 0)}}
    poses[12] = {"torso": {"rot": (0, -28, -22)}, "arm_r": {"rot": (0, -72, -28)}, "arm_l": {"rot": (0, -48, 0)}, "drill": {"rot": (480, 0, 0)}}

    poses[13] = {"torso": {"rot": (0, 14, 12)}, "arm_r": {"rot": (0, 32, 14)}, "drill": {"rot": (180, 0, 0)}}
    poses[14] = {"torso": {"loc": (0.26, 0, -0.10), "rot": (0, 26, 18)}, "arm_r": {"rot": (0, 62, 22)}, "arm_l": {"rot": (0, 34, 0)}, "drill": {"rot": (360, 0, 0)}}
    poses[15] = {"torso": {"loc": (0.20, 0, -0.06), "rot": (0, 20, 14)}, "arm_r": {"rot": (0, 48, 16)}, "drill": {"rot": (540, 0, 0)}}
    poses[16] = {"torso": {"loc": (0.08, 0, 0.0), "rot": (0, 8, 4)}, "arm_r": {"rot": (0, 16, 4)}}

    poses[17] = {"torso": {"rot": (0, -16, 0)}, "arm_r": {"rot": (-24, -44, 0)}, "arm_l": {"rot": (24, -44, 0)}, "drill": {"rot": (160, 0, 0)}}
    poses[18] = {"torso": {"loc": (0, 0, 0.14), "rot": (0, -24, 0)}, "arm_r": {"rot": (-34, -64, 0)}, "arm_l": {"rot": (34, -64, 0)}, "drill": {"rot": (320, 0, 0)}}
    poses[19] = {"torso": {"loc": (0.06, 0, 0.10), "rot": (0, -20, 0)}, "arm_r": {"rot": (-30, -56, 0)}, "arm_l": {"rot": (30, -56, 0)}, "drill": {"rot": (480, 0, 0)}}
    poses[20] = {"torso": {"loc": (0, 0, 0.04), "rot": (0, -8, 0)}}

    poses[21] = {"torso": {"loc": (-0.18, 0, 0.04), "rot": (0, -16, -10)}, "head": {"rot": (0, -18, 0)}}
    poses[22] = {"torso": {"loc": (-0.30, 0, -0.04), "rot": (0, -26, -16)}, "head": {"rot": (0, -28, 0)}, "arm_r": {"rot": (22, -26, 0)}, "arm_l": {"rot": (-22, -26, 0)}}
    poses[23] = {"torso": {"loc": (-0.16, 0, -0.02), "rot": (0, -14, -8)}}
    poses[24] = {"torso": {"loc": (-0.06, 0, 0.0), "rot": (0, -4, 0)}}

    # Grounded forward furnace slam collapse (local Y = world Z!)
    poses[25] = {"pelvis": {"loc": (0, 0, -0.35)}, "torso": {"rot": (0, 26, 0)}, "leg_r": {"rot": (0, 28, 0)}, "leg_l": {"rot": (0, 28, 0)}}
    poses[26] = {"pelvis": {"loc": (0, 0, -0.82)}, "torso": {"rot": (0, 48, 0)}, "leg_r": {"rot": (0, 56, 0)}, "leg_l": {"rot": (0, 56, 0)}, "arm_r": {"rot": (0, -28, 0)}, "arm_l": {"rot": (0, -28, 0)}}
    poses[27] = {"pelvis": {"loc": (0, 0, -1.10)}, "torso": {"rot": (0, 62, 0)}, "root": {"scale": (1.02, 0.45, 1.02)}}
    poses[28] = {"root": {"scale": (1.05, 0.26, 1.05), "loc": (0, 0, 0.02)}, "pelvis": {"loc": (0, 0, -1.24)}, "torso": {"rot": (0, 72, 0)}}

    kit.set_constant_keyframes(arm, poses, object_visibility={gouge_fx: [14, 15], seismic_fx: [11, 12, 18, 19, 20]})
    kit.save_and_export("terro_boss_fosso_r03")


def main() -> None:
    build_arena_b5_leviathan()
    build_arena_b6_phoenix()
    build_terro_boss_fosso_r01()
    build_terro_boss_fosso_r02()
    build_terro_boss_fosso_r03()


if __name__ == "__main__":
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        targets = set(sys.argv[idx + 1:])
        if "arena_b5_leviathan" in targets:
            build_arena_b5_leviathan()
        if "arena_b6_phoenix" in targets:
            build_arena_b6_phoenix()
        if "terro_boss_fosso_r01" in targets:
            build_terro_boss_fosso_r01()
        if "terro_boss_fosso_r02" in targets:
            build_terro_boss_fosso_r02()
        if "terro_boss_fosso_r03" in targets:
            build_terro_boss_fosso_r03()
    else:
        main()
