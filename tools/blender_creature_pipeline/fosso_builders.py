"""Dedicated Blender 5.3 procedural 3D builders for Lote C3: terro_boss_fosso_r02..r15 (14 unique bosses)."""

from __future__ import annotations

import math
from typing import Tuple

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


def _boss_biped_bones():
    return {
        "root": ((0.0, 0.0, 1.0), (0.0, 0.0, 1.3), None),
        "chest": ((0.0, 0.0, 1.25), (0.0, 0.0, 2.30), "root"),
        "head": ((0.06, 0.0, 2.38), (0.14, 0.0, 2.92), "chest"),
        "arm_L": ((0.0, 0.82, 2.20), (0.16, 1.00, 1.20), "chest"),
        "arm_R": ((0.0, -0.82, 2.20), (0.16, -1.00, 1.20), "chest"),
        "weapon": ((0.22, -1.00, 1.20), (0.98, -1.00, 1.20), "arm_R"),
        "leg_L": ((0.0, 0.38, 1.15), (0.0, 0.40, 0.06), "root"),
        "leg_R": ((0.0, -0.38, 1.15), (0.0, -0.40, 0.06), "root"),
    }


def _boss_float_bones():
    return {
        "root": ((0.0, 0.0, 1.1), (0.0, 0.0, 1.5), None),
        "chest": ((0.0, 0.0, 1.25), (0.0, 0.0, 2.30), "root"),
        "head": ((0.06, 0.0, 2.38), (0.12, 0.0, 3.00), "chest"),
        "arm_L": ((0.0, 0.72, 2.15), (0.28, 0.90, 1.15), "chest"),
        "arm_R": ((0.0, -0.72, 2.15), (0.28, -0.90, 1.15), "chest"),
        "weapon": ((0.28, -0.90, 1.15), (0.90, -0.90, 1.15), "arm_R"),
        "halo": ((-0.26, 0.0, 2.15), (-0.26, 0.0, 2.75), "chest"),
    }


def _add_leg_pair(rig: CreatureRig, mat_a, mat_b, r: float = 0.22, y_off: float = 0.38) -> None:
    for sy_sign, bname in [(1, "leg_L"), (-1, "leg_R")]:
        leg = bm_tapered_tube([((0.0, sy_sign * y_off, 1.14), r, r), ((0.04, sy_sign * y_off, 0.14), r * 0.95, r * 1.05)], segments=10)
        rig.add_part(f"{bname}_col", leg, bname, mat_a)
        foot = _bm_box(0.52, 0.42, 0.18)
        rig.add_part(f"{bname}_foot", foot, bname, mat_b, location=(0.10, sy_sign * y_off, 0.09), bevel=0.02)


def build_fosso_r02(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_fosso_r02", archetype="biped")
    rig.define_bones(_boss_biped_bones())
    m_cap = mats.pbr("fr2_cap", "#9c48c8", "#3a1654", metallic=0.12, roughness=0.52, bump_strength=0.20)
    m_stem = mats.pbr("fr2_stem", "#92a498", "#3e4e44", metallic=0.08, roughness=0.68)
    m_spore = mats.emissive("fr2_spore", "#7affb2", strength=5.0)

    trunk = bm_lathe_profile([(0.44, 0.46, 0.08), (0.38, 0.40, 0.95), (0.34, 0.36, 1.85), (0.28, 0.30, 2.35)], segments=14)
    rig.add_part("fungal_tower", trunk, "chest", m_stem, subsurf=1, secondary_bone=("root", 0.4, "Z"))
    # 3 Tiered Asymmetric Mushroom Caps
    for ti, (px, py, pz, r, tilt) in enumerate([(-0.18, 0.42, 1.92, 0.68, 16), (0.22, -0.36, 2.38, 0.82, -14), (0.0, 0.0, 2.84, 1.05, 6)]):
        cap = bm_lathe_profile([(r, r * 0.95, 0.0), (r * 0.85, r * 0.82, 0.24), (r * 0.32, r * 0.32, 0.46)], segments=14)
        rig.add_part(f"tier_cap_{ti}", cap, "head" if ti == 2 else "chest", m_cap, location=(px, py, pz), rotation_deg=(tilt, 8, 0), subsurf=1)
        for gi in range(3):
            g = _bm_uv_sphere(0.11, segs=8, rings=6)
            rig.add_part(f"spore_{ti}_{gi}", g, "head" if ti == 2 else "chest", m_spore, location=(px + 0.35, py + (gi - 1) * 0.24, pz + 0.14))

    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.48, 2.02), 0.14, 0.14), ((0.22, sy_sign * 0.78, 1.24), 0.12, 0.12)], segments=10)
        rig.add_part(f"{bname}_root", arm, bname, m_stem)

    staff = bm_tapered_tube([((0.26, -0.82, 0.18), 0.065, 0.065), ((0.44, -0.82, 2.48), 0.08, 0.08)], segments=8)
    rig.add_part("living_staff", staff, "weapon", m_stem)
    orb = _bm_uv_sphere(0.22, segs=10, rings=8)
    rig.add_part("staff_spore_core", orb, "weapon", m_spore, location=(0.44, -0.82, 2.58))
    _add_leg_pair(rig, m_stem, m_cap, 0.20, 0.34)
    return rig, rig.build_default_actions(), "#7affb2"


def build_fosso_r03(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_fosso_r03", archetype="quadruped")
    rig.define_bones({
        "root": ((0.0, 0.0, 0.95), (0.0, 0.0, 1.35), None),
        "spine": ((-0.52, 0.0, 1.05), (0.58, 0.0, 1.22), "root"),
        "head": ((0.64, 0.0, 1.18), (1.42, 0.0, 1.14), "spine"),
        "jaw": ((0.82, 0.0, 0.96), (1.36, 0.0, 0.92), "head"),
        "leg_FL": ((0.48, 0.56, 1.00), (0.56, 0.64, 0.08), "spine"),
        "leg_FR": ((0.48, -0.56, 1.00), (0.56, -0.64, 0.08), "spine"),
        "leg_BL": ((-0.54, 0.52, 1.00), (-0.58, 0.60, 0.08), "root"),
        "leg_BR": ((-0.54, -0.52, 1.00), (-0.58, -0.60, 0.08), "root"),
        "tail_0": ((-0.68, 0.0, 1.22), (-1.18, 0.0, 1.64), "root"),
    })
    m_iron = mats.pbr("fr3_iron", "#7a685e", "#2d2724", metallic=0.64, roughness=0.42, bump_strength=0.22)
    m_brass = mats.pbr("fr3_brass", "#b88a48", "#4f3616", metallic=0.65, roughness=0.35)
    m_furn = mats.emissive("fr3_furnace", "#ff9c42", strength=5.4)

    hull = bm_tapered_tube([((-0.68, 0.0, 1.10), 0.48, 0.46), ((0.0, 0.0, 1.24), 0.62, 0.62), ((0.62, 0.0, 1.16), 0.46, 0.44)], segments=12)
    rig.add_part("beetle_hull", hull, "spine", m_iron, bevel=0.02)
    # Conical Helical Nose Drill
    drill = _bm_cone(0.36, 0.03, 0.95, segs=12)
    rig.add_part("nose_drill", drill, "head", m_brass, location=(1.08, 0.0, 1.14), rotation_deg=(0, 90, 0))
    for ri, rx in enumerate((0.82, 0.98, 1.14)):
        g = bm_gear(0.34 - ri * 0.07, 0.18 - ri * 0.04, 0.06, teeth=8)
        rig.add_part(f"drill_flange_{ri}", g, "head", m_iron, location=(rx, 0.0, 1.14), rotation_deg=(0, 0, 90))
    # Rear Steam Furnace
    furn = bm_lathe_profile([(0.32, 0.34, 1.14), (0.38, 0.38, 1.56), (0.24, 0.24, 1.78)], segments=12)
    rig.add_part("rear_furnace", furn, "tail_0", m_iron, location=(-0.74, 0.0, 0.0), rotation_deg=(0, -18, 0))
    glow = _bm_uv_sphere(0.22, segs=10, rings=8)
    rig.add_part("furnace_glow", glow, "tail_0", m_furn, location=(-0.92, 0.0, 1.52))
    # Hydraulic Shovel Claws
    for sy_sign, bname in [(1, "leg_FL"), (-1, "leg_FR")]:
        shovel = bm_armor_plate(0.46, 0.36, 0.42, curve=0.14)
        rig.add_part(f"shovel_{bname}", shovel, bname, m_brass, location=(0.72, sy_sign * 0.62, 0.72), rotation_deg=(0, 42, 0))
    for bname, px, py in [("leg_FL", 0.48, 0.56), ("leg_FR", 0.48, -0.56), ("leg_BL", -0.54, 0.52), ("leg_BR", -0.54, -0.52)]:
        tread = _bm_box(0.42, 0.28, 0.32)
        rig.add_part(f"tread_{bname}", tread, bname, m_iron, location=(px, py, 0.20), bevel=0.02)
    return rig, rig.build_default_actions(), "#ff9c42"


def build_fosso_r04(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_fosso_r04", archetype="dragon")
    rig.define_bones({
        "root": ((0.0, 0.0, 0.9), (0.0, 0.0, 1.3), None),
        "chest": ((0.0, 0.0, 1.05), (0.24, 0.0, 2.05), "root"),
        "head": ((0.30, 0.0, 2.15), (0.98, 0.0, 2.68), "chest"),
        "jaw": ((0.58, 0.0, 2.48), (1.02, 0.0, 2.42), "head"),
        "wing_L": ((0.18, 0.38, 1.92), (0.86, 0.54, 2.38), "chest"),
        "wing_R": ((0.18, -0.38, 1.92), (0.86, -0.54, 2.38), "chest"),
        "leg_L": ((0.0, 0.34, 0.95), (0.10, 0.36, 0.08), "root"),
        "leg_R": ((0.0, -0.34, 0.95), (0.10, -0.36, 0.08), "root"),
        "tail_0": ((-0.32, 0.0, 1.02), (-1.45, 0.0, 0.72), "root"),
    })
    m_hydra = mats.pbr("fr4_scale", "#368c94", "#143c44", metallic=0.28, roughness=0.36, coat=0.4)
    m_fin = mats.emissive("fr4_fin", "#40f0c8", strength=4.8)

    body = bm_tapered_tube([((-0.44, 0.0, 0.92), 0.36, 0.36), ((0.0, 0.0, 1.36), 0.44, 0.44), ((0.22, 0.0, 1.88), 0.32, 0.34)], segments=14)
    rig.add_part("hydra_torso", body, "chest", m_hydra, subsurf=1, secondary_bone=("root", 0.35, "Z"))
    # 3 Distinct Hydra Necks & Heads at Different Heights
    heads = [
        ("head", (0.26, 0.0, 1.95), (0.58, 0.0, 2.52), (0.98, 0.0, 2.64), 1.08),
        ("wing_L", (0.18, 0.34, 1.88), (0.48, 0.54, 2.24), (0.88, 0.50, 2.28), 0.92),
        ("wing_R", (0.18, -0.34, 1.88), (0.46, -0.54, 2.02), (0.86, -0.48, 1.96), 0.92),
    ]
    for hi, (hb, p0, p1, p2, sc) in enumerate(heads):
        neck = bm_tapered_tube([(p0, 0.16 * sc, 0.16 * sc), (p1, 0.14 * sc, 0.14 * sc), (p2, 0.12 * sc, 0.11 * sc)], segments=10)
        rig.add_part(f"neck_{hi}", neck, hb, m_hydra)
        snout = _bm_box(0.42 * sc, 0.24 * sc, 0.20 * sc)
        rig.add_part(f"head_{hi}", snout, hb, m_hydra, location=(p2[0] + 0.12, p2[1], p2[2] - 0.02), rotation_deg=(0, 10, 0), bevel=0.02)
        gill = bm_blade(0.38 * sc, 0.16, 0.04, curve_x=-0.10)
        rig.add_part(f"gill_{hi}", gill, hb, m_fin, location=(p2[0] - 0.06, p2[1], p2[2] + 0.10), rotation_deg=(0, -45, 0))
        eye = _bm_uv_sphere(0.045, segs=8, rings=6)
        rig.add_part(f"eye_{hi}", eye, hb, m_fin, location=(p2[0] + 0.20, p2[1] - 0.09, p2[2] + 0.04))

    tail = bm_tapered_tube([((-0.42, 0.0, 0.92), 0.28, 0.28), ((-1.05, 0.0, 0.68), 0.14, 0.14), ((-1.52, 0.0, 0.88), 0.06, 0.06)], segments=10)
    rig.add_part("hydra_tail", tail, "tail_0", m_hydra)
    t_fin = bm_blade(0.42, 0.24, 0.04)
    rig.add_part("tail_fin", t_fin, "tail_0", m_fin, location=(-1.50, 0.0, 0.88), rotation_deg=(0, -68, 0))
    _add_leg_pair(rig, m_hydra, m_hydra, 0.22, 0.34)
    return rig, rig.build_default_actions(), "#40f0c8"


def build_fosso_r05(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_fosso_r05", archetype="biped")
    rig.define_bones(_boss_biped_bones())
    m_steel = mats.pbr("fr5_steel", "#70809a", "#263040", metallic=0.64, roughness=0.34)
    m_gold = mats.pbr("fr5_gold", "#d4a44a", "#5c4014", metallic=0.65, roughness=0.30)
    m_steam = mats.emissive("fr5_steam", "#ff8c3a", strength=5.0)

    # Stocky Broad Armored Dwarf-Automaton
    torso = bm_lathe_profile([(0.44, 0.56, 0.84), (0.56, 0.72, 1.48), (0.54, 0.68, 2.08), (0.36, 0.44, 2.34)], segments=14)
    rig.add_part("dwarf_armor", torso, "chest", m_steel, bevel=0.02)
    helm = bm_lathe_profile([(0.30, 0.34, 2.26), (0.34, 0.38, 2.52), (0.20, 0.22, 2.78)], segments=12)
    rig.add_part("runic_helm", helm, "head", m_gold, bevel=0.015)
    visor = _bm_box(0.14, 0.40, 0.07)
    rig.add_part("helm_slit", visor, "head", m_steam, location=(0.30, 0.0, 2.52))
    # Braided Metal Beard hanging over Chest
    for bi, by in enumerate((-0.16, 0.0, 0.16)):
        braid = bm_tapered_tube([((0.36, by, 2.30), 0.09, 0.09), ((0.44, by, 1.66), 0.06, 0.06)], segments=8)
        rig.add_part(f"metal_beard_{bi}", braid, "head", m_gold)
    # Steam-Boiler Backpack
    pack = bm_lathe_profile([(0.34, 0.44, 1.42), (0.36, 0.46, 2.18), (0.22, 0.28, 2.42)], segments=12)
    rig.add_part("steam_backpack", pack, "chest", m_steel, location=(-0.56, 0.0, 0.0), bevel=0.02)
    pipe = _bm_uv_sphere(0.16, segs=10, rings=8)
    rig.add_part("boiler_core", pipe, "chest", m_steam, location=(-0.74, 0.0, 1.88))

    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.72, 2.02), 0.24, 0.24), ((0.18, sy_sign * 0.90, 1.22), 0.22, 0.22)], segments=10)
        rig.add_part(f"{bname}_arm", arm, bname, m_steel)
    # Double Runic Battleaxe
    haft = bm_tapered_tube([((-0.14, -0.92, 0.88), 0.07, 0.07), ((0.88, -0.92, 1.72), 0.07, 0.07)], segments=8)
    rig.add_part("axe_haft", haft, "weapon", m_steel)
    axe = bm_armor_plate(0.48, 0.12, 0.88, curve=0.06)
    rig.add_part("runic_axe_blade", axe, "weapon", m_gold, location=(0.82, -0.92, 1.62), rotation_deg=(0, 42, 0), bevel=0.02)
    rune = _bm_box(0.28, 0.15, 0.28)
    rig.add_part("axe_rune", rune, "weapon", m_steam, location=(0.86, -0.92, 1.64), rotation_deg=(0, 42, 0))
    _add_leg_pair(rig, m_steel, m_gold, 0.26, 0.38)
    return rig, rig.build_default_actions(), "#ff8c3a"


def build_fosso_r06(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_fosso_r06", archetype="biped")
    rig.define_bones(_boss_biped_bones())
    m_bark = mats.pbr("fr6_bark", "#7a5438", "#3d281c", metallic=0.05, roughness=0.78, bump_strength=0.35)
    m_leaf = mats.pbr("fr6_leaf", "#2e6432", "#143018", metallic=0.04, roughness=0.68)
    m_sap = mats.emissive("fr6_sap", "#8eff68", strength=5.0)

    trunk = bm_tapered_tube([
        ((0.0, 0.0, 0.88), 0.44, 0.48), ((0.06, 0.04, 1.56), 0.42, 0.44),
        ((0.0, -0.04, 2.26), 0.50, 0.52), ((0.08, 0.0, 2.86), 0.34, 0.36),
    ], segments=12)
    rig.add_part("ancient_trunk", trunk, "chest", m_bark, secondary_bone=("root", 0.35, "Z"))
    # Gnarled Branch Crown + Hanging Glowing Lanterns
    for bi, (bx, by, bz, rx, ry, r) in enumerate([(-0.18, 0.52, 2.74, 28, -24, 0.42), (0.14, -0.48, 2.82, -26, 18, 0.46), (-0.12, 0.0, 3.04, 0, -14, 0.52)]):
        bough = bm_tapered_tube([((0, by * 0.4, 2.52), 0.16, 0.16), ((bx, by, bz), 0.12, 0.12)], segments=8)
        rig.add_part(f"bough_{bi}", bough, "head", m_bark)
        canopy = _bm_uv_sphere(r, segs=10, rings=8)
        rig.add_part(f"canopy_{bi}", canopy, "head", m_leaf, location=(bx, by, bz + 0.16))
        lantern = _bm_uv_sphere(0.11, segs=8, rings=6)
        rig.add_part(f"lantern_{bi}", lantern, "head", m_sap, location=(bx + 0.18, by, bz - 0.24))

    for sy_sign, side in [(1, "L"), (-1, "R")]:
        eye = _bm_uv_sphere(0.085, segs=8, rings=6)
        rig.add_part(f"sap_eye_{side}", eye, "chest", m_sap, location=(0.38, sy_sign * 0.18, 2.18))
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        limb = bm_tapered_tube([((0.0, sy_sign * 0.46, 2.14), 0.20, 0.20), ((0.38, sy_sign * 0.88, 1.18), 0.14, 0.14)], segments=8)
        rig.add_part(f"{bname}_bough", limb, bname, m_bark)
    _add_leg_pair(rig, m_bark, m_bark, 0.24, 0.36)
    return rig, rig.build_default_actions(), "#8eff68"


def build_fosso_r07(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_fosso_r07", archetype="dragon")
    rig.define_bones({
        "root": ((0.0, 0.0, 0.95), (0.0, 0.0, 1.3), None),
        "chest": ((0.0, 0.0, 1.05), (0.34, 0.0, 1.88), "root"),
        "head": ((0.40, 0.0, 1.94), (1.06, 0.0, 2.12), "chest"),
        "jaw": ((0.64, 0.0, 1.80), (1.06, 0.0, 1.72), "head"),
        "wing_L": ((0.06, 0.42, 1.78), (-0.34, 1.38, 2.38), "chest"),
        "wing_R": ((0.06, -0.42, 1.78), (-0.34, -1.38, 2.38), "chest"),
        "leg_L": ((0.0, 0.38, 0.98), (0.14, 0.40, 0.08), "root"),
        "leg_R": ((0.0, -0.38, 0.98), (0.14, -0.40, 0.08), "root"),
        "tail_0": ((-0.32, 0.0, 1.06), (-1.42, 0.0, 0.82), "root"),
    })
    m_basalt = mats.pbr("fr7_bas", "#504648", "#241e20", metallic=0.22, roughness=0.68, bump_strength=0.30)
    m_ember = mats.emissive("fr7_emb", "#ff5218", strength=5.4)

    body = bm_tapered_tube([((-0.34, 0.0, 1.06), 0.34, 0.34), ((0.10, 0.0, 1.48), 0.44, 0.42), ((0.38, 0.0, 1.88), 0.30, 0.30)], segments=12)
    rig.add_part("wyrm_body", body, "chest", m_basalt, subsurf=1, secondary_bone=("root", 0.35, "Z"))
    for i, (px, pz) in enumerate([(0.24, 2.18), (0.04, 1.96), (-0.14, 1.66), (-0.30, 1.36)]):
        sp = bm_crystal(0.38, 0.09, sides=5)
        rig.add_part(f"ember_spine_{i}", sp, "chest", m_ember, location=(px, 0.0, pz), rotation_deg=(0, -44, 0))
    skull = _bm_box(0.62, 0.36, 0.30)
    rig.add_part("wyrm_head", skull, "head", m_basalt, location=(0.76, 0.0, 2.00), bevel=0.03)
    jaw = _bm_box(0.48, 0.28, 0.14)
    rig.add_part("wyrm_jaw", jaw, "jaw", m_basalt, location=(0.80, 0.0, 1.78))
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        eye = _bm_uv_sphere(0.06, segs=8, rings=6)
        rig.add_part(f"eye_{side}", eye, "head", m_ember, location=(0.86, sy_sign * 0.16, 2.08))
        for fi in range(4):
            f = fi / 3.0
            vane = bm_blade(0.84 - f * 0.12, 0.28, 0.04, curve_x=-0.12)
            rig.add_part(f"ember_wing_{side}_{fi}", vane, f"wing_{side}", m_ember if fi % 2 else m_basalt, location=(-0.14 - f * 0.42, sy_sign * (0.44 + f * 0.68), 1.82 + f * 0.46), rotation_deg=(sy_sign * (42 - f * 16), -40, sy_sign * 48))
    tail = bm_tapered_tube([((-0.34, 0.0, 1.06), 0.24, 0.24), ((-1.38, 0.0, 0.82), 0.07, 0.07)], segments=10)
    rig.add_part("wyrm_tail", tail, "tail_0", m_basalt)
    _add_leg_pair(rig, m_basalt, m_ember, 0.22, 0.36)
    return rig, rig.build_default_actions(), "#ff5218"


def build_fosso_r08(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_fosso_r08", archetype="floating")
    rig.define_bones(_boss_float_bones())
    m_obs = mats.pbr("fr8_obs", "#3c4c6a", "#121826", metallic=0.45, roughness=0.28)
    m_cya = mats.emissive("fr8_cya", "#62f0ff", strength=5.4)
    m_mag = mats.emissive("fr8_mag", "#ff5cf0", strength=5.0)

    # Floating Fractured Prismatic Obelisk
    ob_top = bm_crystal(1.55, 0.46, sides=6)
    rig.add_part("obelisk_top", ob_top, "head", m_obs, location=(0.0, 0.0, 1.72))
    ob_bot = bm_crystal(1.15, 0.42, sides=6)
    rig.add_part("obelisk_bot", ob_bot, "chest", m_obs, location=(0.0, 0.0, 1.62), rotation_deg=(0, 180, 0))
    prism_core = _bm_uv_sphere(0.32, segs=12, rings=10)
    rig.add_part("prism_heart", prism_core, "chest", m_cya, location=(0.0, 0.0, 1.68))

    # 4 Concentric Runic Rings on Halo & Arms
    for ri, (rad, hb, rot_d, use_m) in enumerate([
        (0.95, "halo", (25, 18, 0), m_cya),
        (1.18, "halo", (-25, -18, 45), m_mag),
        (0.72, "arm_L", (55, 12, 20), m_cya),
        (0.72, "arm_R", (-55, 12, -20), m_mag),
    ]):
        ring = bm_gear(rad, rad * 0.84, 0.08, teeth=10)
        rig.add_part(f"runic_ring_{ri}", ring, hb, use_m, location=(0.0, 0.0, 1.68), rotation_deg=rot_d)
    return rig, rig.build_default_actions(), "#62f0ff"


def build_fosso_r09(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_fosso_r09", archetype="floating")
    rig.define_bones(_boss_float_bones())
    m_shroud = mats.pbr("fr9_shroud", "#403064", "#1c142e", metallic=0.12, roughness=0.72, sheen=0.5)
    m_bone = mats.pbr("fr9_bone", "#cfd8ea", "#5c6a84", metallic=0.18, roughness=0.44)
    m_ghost = mats.emissive("fr9_ghost", "#8ce6ff", strength=5.4)

    robe = bm_lathe_profile([(0.12, 0.14, 0.35), (0.48, 0.52, 1.05), (0.42, 0.46, 1.85), (0.34, 0.40, 2.24)], segments=12)
    rig.add_part("king_shroud", robe, "chest", m_shroud, secondary_bone=("root", 0.45, "Z"))
    for ri, rz in enumerate((1.56, 1.76, 1.96)):
        rib = bm_armor_plate(0.42, 0.62 - ri * 0.04, 0.10, curve=0.12)
        rig.add_part(f"king_rib_{ri}", rib, "chest", m_bone, location=(0.16, 0.0, rz))

    skull = _bm_uv_sphere(0.26, segs=12, rings=10)
    rig.add_part("king_skull", skull, "head", m_bone, location=(0.06, 0.0, 2.52))
    for ci in range(5):
        ang = ci * 72.0
        rad = math.radians(ang)
        sp = bm_crystal(0.42, 0.065, sides=4)
        rig.add_part(f"ghost_crown_{ci}", sp, "head", m_ghost, location=(0.06 + math.cos(rad) * 0.20, math.sin(rad) * 0.20, 2.74), rotation_deg=(0, 8, 0))
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        eye = _bm_uv_sphere(0.055, segs=8, rings=6)
        rig.add_part(f"eye_{side}", eye, "head", m_ghost, location=(0.28, sy_sign * 0.10, 2.54))
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.52, 2.10), 0.14, 0.14), ((0.24, sy_sign * 0.78, 1.25), 0.10, 0.10)], segments=8)
        rig.add_part(f"{bname}_arm", arm, bname, m_shroud)
    # Shattered Spectral Greatsword
    blade = bm_blade(1.45, 0.24, 0.05, curve_x=0.06)
    rig.add_part("broken_greatsword", blade, "weapon", m_ghost, location=(0.30, -0.82, 1.24), rotation_deg=(0, 62, 0))
    return rig, rig.build_default_actions(), "#8ce6ff"


def build_fosso_r10(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_fosso_r10", archetype="avian")
    rig.define_bones({
        "root": ((0.0, 0.0, 1.2), (0.0, 0.0, 1.6), None),
        "chest": ((0.0, 0.0, 1.25), (0.14, 0.0, 2.18), "root"),
        "head": ((0.20, 0.0, 2.24), (0.56, 0.0, 2.66), "chest"),
        "jaw": ((0.42, 0.0, 2.46), (0.68, 0.0, 2.42), "head"),
        "wing_L": ((-0.06, 0.34, 2.02), (-0.28, 1.48, 2.74), "chest"),
        "wing_R": ((-0.06, -0.34, 2.02), (-0.28, -1.48, 2.74), "chest"),
        "leg_L": ((0.0, 0.24, 1.22), (0.28, 0.42, 0.62), "root"),
        "leg_R": ((0.0, -0.24, 1.22), (0.64, -0.42, 0.88), "root"),
        "tail_0": ((-0.26, 0.0, 1.28), (-1.18, 0.0, 0.56), "root"),
    })
    m_chitin = mats.pbr("fr10_chit", "#5e307e", "#2b163c", metallic=0.45, roughness=0.32)
    m_abyss = mats.emissive("fr10_aby", "#ff48a8", strength=5.4)

    thorax = bm_tapered_tube([((-0.18, 0.0, 1.30), 0.26, 0.24), ((0.10, 0.0, 1.88), 0.36, 0.34), ((0.22, 0.0, 2.26), 0.20, 0.20)], segments=12)
    rig.add_part("wasp_thorax", thorax, "chest", m_chitin)
    abdo = bm_tapered_tube([((-0.18, 0.0, 1.30), 0.28, 0.28), ((-0.74, 0.0, 0.92), 0.36, 0.34), ((-1.18, 0.0, 0.52), 0.12, 0.12)], segments=12)
    rig.add_part("wasp_abdomen", abdo, "tail_0", m_chitin)
    stinger = bm_blade(0.46, 0.12, 0.06)
    rig.add_part("abyss_stinger", stinger, "tail_0", m_abyss, location=(-1.18, 0.0, 0.52), rotation_deg=(0, -134, 0))
    head = _bm_uv_sphere(0.22, segs=12, rings=10)
    rig.add_part("wasp_head", head, "head", m_chitin, location=(0.32, 0.0, 2.52))
    for sy_sign, bname in [(1, "wing_L"), (-1, "wing_R")]:
        # Dual Upper & Lower Translucent-Style Insect Wings
        w1 = bm_blade(1.38, 0.44, 0.035, curve_x=-0.16)
        rig.add_part(f"upper_wing_{bname}", w1, bname, m_abyss, location=(-0.22, sy_sign * 0.40, 2.12), rotation_deg=(sy_sign * 42, -40, sy_sign * 48))
        w2 = bm_blade(0.98, 0.34, 0.035, curve_x=-0.12)
        rig.add_part(f"lower_wing_{bname}", w2, bname, m_chitin, location=(-0.20, sy_sign * 0.38, 1.86), rotation_deg=(sy_sign * 56, -28, sy_sign * 46))
    # Abyssal Energy Lance
    lance = bm_blade(1.56, 0.20, 0.06)
    rig.add_part("abyss_lance", lance, "leg_R", m_abyss, location=(0.32, -0.44, 1.18), rotation_deg=(0, 82, 0))
    return rig, rig.build_default_actions(), "#ff48a8"


def build_fosso_r11(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_fosso_r11", archetype="biped")
    rig.define_bones(_boss_biped_bones())
    m_volc = mats.pbr("fr11_rock", "#564642", "#221a18", metallic=0.18, roughness=0.72, bump_strength=0.34)
    m_apron = mats.pbr("fr11_apron", "#7c685c", "#342a24", metallic=0.58, roughness=0.40)
    m_magma = mats.emissive("fr11_magma", "#ff7820", strength=5.4)

    torso = bm_lathe_profile([(0.44, 0.56, 0.96), (0.58, 0.78, 1.66), (0.64, 0.86, 2.26), (0.40, 0.52, 2.48)], segments=12)
    rig.add_part("smith_torso", torso, "chest", m_volc, bevel=0.02)
    apron = bm_armor_plate(0.42, 0.68, 0.96, curve=0.10)
    rig.add_part("forge_apron", apron, "chest", m_apron, location=(0.44, 0.0, 1.48), secondary_bone=("root", 0.4, "Z"))
    head = _bm_uv_sphere(0.32, segs=12, rings=10)
    rig.add_part("smith_head", head, "head", m_volc, location=(0.08, 0.0, 2.66))
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        eye = _bm_uv_sphere(0.06, segs=8, rings=6)
        rig.add_part(f"eye_{side}", eye, "head", m_magma, location=(0.34, sy_sign * 0.12, 2.70))
    # Forearm Anvil attached to Arm L
    armL = bm_tapered_tube([((0.0, 0.82, 2.18), 0.24, 0.24), ((0.24, 0.98, 1.24), 0.24, 0.24)], segments=10)
    rig.add_part("arm_L", armL, "arm_L", m_volc)
    anvil = _bm_box(0.68, 0.42, 0.42)
    rig.add_part("forearm_anvil", anvil, "arm_L", m_apron, location=(0.34, 1.02, 1.20), bevel=0.03)
    # Magma Forge Hammer on Arm R
    armR = bm_tapered_tube([((0.0, -0.82, 2.18), 0.24, 0.24), ((0.22, -0.98, 1.24), 0.24, 0.24)], segments=10)
    rig.add_part("arm_R", armR, "arm_R", m_volc)
    haft = bm_tapered_tube([((-0.14, -1.0, 1.22), 0.07, 0.07), ((0.96, -1.0, 1.24), 0.07, 0.07)], segments=8)
    rig.add_part("forge_haft", haft, "weapon", m_apron)
    mhead = _bm_box(0.56, 0.56, 0.84)
    rig.add_part("magma_hammer", mhead, "weapon", m_magma, location=(0.98, -1.0, 1.24), bevel=0.03)
    _add_leg_pair(rig, m_volc, m_apron, 0.24, 0.38)
    return rig, rig.build_default_actions(), "#ff7820"


def build_fosso_r12(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_fosso_r12", archetype="biped")
    rig.define_bones(_boss_biped_bones())
    m_bone = mats.pbr("fr12_bone", "#dcd8c6", "#585244", metallic=0.12, roughness=0.48, bump_strength=0.22)
    m_dark = mats.pbr("fr12_dark", "#3a3430", "#141010", metallic=0.20, roughness=0.65)
    m_necro = mats.emissive("fr12_necro", "#68ffa8", strength=5.4)

    spine = bm_tapered_tube([((0.0, 0.0, 0.92), 0.22, 0.22), ((0.0, 0.0, 2.38), 0.26, 0.26)], segments=10)
    rig.add_part("oss_spine", spine, "chest", m_bone)
    # Exposed Ribcage & Necromantic Green Heart
    heart = _bm_uv_sphere(0.28, segs=12, rings=10)
    rig.add_part("necro_heart", heart, "chest", m_necro, location=(0.18, 0.0, 1.84))
    for ri, rz in enumerate((1.52, 1.76, 2.00)):
        rib = bm_armor_plate(0.56, 0.88 - ri * 0.06, 0.11, curve=0.18)
        rig.add_part(f"giant_rib_{ri}", rib, "chest", m_bone, location=(0.16, 0.0, rz))

    # Bull-Skull Shoulder Guard & Horned Bone Helm
    bull = _bm_box(0.54, 0.52, 0.48)
    rig.add_part("bull_skull_pauldron", bull, "chest", m_bone, location=(0.04, 0.88, 2.28), bevel=0.04)
    for sy_sign in (-1, 1):
        bh = bm_blade(0.64, 0.14, 0.10, curve_x=0.22)
        rig.add_part(f"bull_horn_{sy_sign}", bh, "chest", m_bone, location=(0.14, 0.88 + sy_sign * 0.24, 2.48), rotation_deg=(sy_sign * 26, 18, 0))

    head = _bm_uv_sphere(0.30, segs=12, rings=10)
    rig.add_part("goliath_skull", head, "head", m_bone, location=(0.08, 0.0, 2.64))
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        eye = _bm_uv_sphere(0.065, segs=8, rings=6)
        rig.add_part(f"eye_{side}", eye, "head", m_necro, location=(0.34, sy_sign * 0.11, 2.68))

    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.82, 2.16), 0.20, 0.20), ((0.22, sy_sign * 0.96, 1.18), 0.18, 0.18)], segments=8)
        rig.add_part(f"{bname}_bone", arm, bname, m_bone)
    club = bm_tapered_tube([((-0.12, -0.96, 1.18), 0.08, 0.08), ((0.96, -0.96, 1.24), 0.24, 0.24)], segments=10)
    rig.add_part("bone_maul", club, "weapon", m_bone)
    _add_leg_pair(rig, m_bone, m_dark, 0.24, 0.38)
    return rig, rig.build_default_actions(), "#68ffa8"


def build_fosso_r13(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_fosso_r13", archetype="quadruped")
    rig.define_bones({
        "root": ((0.0, 0.0, 1.05), (0.0, 0.0, 1.45), None),
        "spine": ((-0.46, 0.0, 1.10), (0.54, 0.0, 1.32), "root"),
        "head": ((0.58, 0.0, 1.38), (1.18, 0.0, 1.44), "spine"),
        "jaw": ((0.76, 0.0, 1.22), (1.16, 0.0, 1.16), "head"),
        "leg_FL": ((0.44, 0.44, 1.08), (0.52, 0.48, 0.08), "spine"),
        "leg_FR": ((0.44, -0.44, 1.08), (0.52, -0.48, 0.08), "spine"),
        "leg_BL": ((-0.54, 0.42, 1.04), (-0.58, 0.44, 0.08), "root"),
        "leg_BR": ((-0.54, -0.42, 1.04), (-0.58, -0.44, 0.08), "root"),
        "tail_0": ((-0.68, 0.0, 1.16), (-1.52, 0.0, 1.88), "root"),
    })
    m_lion = mats.pbr("fr13_lion", "#a87c42", "#463014", metallic=0.35, roughness=0.45)
    m_goat = mats.pbr("fr13_goat", "#546684", "#202838", metallic=0.55, roughness=0.35)
    m_pink = mats.emissive("fr13_pink", "#ff5874", strength=5.2)
    m_cyan = mats.emissive("fr13_cyan", "#58d8ff", strength=5.2)

    body = bm_tapered_tube([((-0.66, 0.0, 1.10), 0.36, 0.36), ((0.0, 0.0, 1.22), 0.44, 0.44), ((0.52, 0.0, 1.38), 0.40, 0.42)], segments=14)
    rig.add_part("chimera_body", body, "spine", m_lion, subsurf=1, secondary_bone=("root", 0.35, "X"))
    core = _bm_uv_sphere(0.24, segs=10, rings=8)
    rig.add_part("unstable_reactor", core, "spine", m_pink, location=(0.06, -0.26, 1.28))

    # Head 1: Armored Lion
    lion_h = _bm_box(0.46, 0.38, 0.38)
    rig.add_part("lion_head", lion_h, "head", m_lion, location=(0.86, -0.14, 1.44), bevel=0.03)
    for mi in range(5):
        m_sp = bm_blade(0.32, 0.14, 0.06, curve_x=-0.10)
        rig.add_part(f"lion_mane_{mi}", m_sp, "head", m_pink, location=(0.68, -0.14, 1.62), rotation_deg=((mi - 2) * 24, -36, 0))
    # Head 2: Crystal-Horned Goat Head rising from Left Shoulder
    goat_n = bm_tapered_tube([((0.28, 0.28, 1.42), 0.16, 0.16), ((0.54, 0.36, 1.98), 0.14, 0.14)], segments=10)
    rig.add_part("goat_neck", goat_n, "spine", m_goat)
    for sy_sign in (-1, 1):
        ch = bm_crystal(0.56, 0.08, sides=5)
        rig.add_part(f"crystal_goat_horn_{sy_sign}", ch, "spine", m_cyan, location=(0.52, 0.36 + sy_sign * 0.12, 2.08), rotation_deg=(sy_sign * 20, -24, 0))
    # Head 3: Serpent Tail
    serp = bm_tapered_tube([((-0.66, 0.0, 1.16), 0.14, 0.14), ((-1.14, 0.0, 1.48), 0.11, 0.11), ((-1.48, 0.0, 1.88), 0.14, 0.12)], segments=10)
    rig.add_part("serpent_tail", serp, "tail_0", m_goat)
    s_eye = _bm_uv_sphere(0.06, segs=8, rings=6)
    rig.add_part("serpent_eye", s_eye, "tail_0", m_cyan, location=(-1.52, -0.08, 1.92))
    for bname, px, py in [("leg_FL", 0.44, 0.44), ("leg_FR", 0.44, -0.44), ("leg_BL", -0.54, 0.42), ("leg_BR", -0.54, -0.42)]:
        leg = bm_tapered_tube([((px, py, 1.06), 0.16, 0.16), ((px + 0.08, py, 0.08), 0.14, 0.14)], segments=10)
        rig.add_part(f"{bname}_leg", leg, bname, m_lion)
    return rig, rig.build_default_actions(), "#ff5874"


def build_fosso_r14(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_fosso_r14", archetype="floating")
    rig.define_bones(_boss_float_bones())
    m_void = mats.pbr("fr14_void", "#2a1834", "#0e0814", metallic=0.20, roughness=0.68, bump_strength=0.28)
    m_scar = mats.emissive("fr14_scar", "#e83c92", strength=5.4)

    body = bm_lathe_profile([(0.24, 0.26, 0.45), (0.48, 0.54, 1.34), (0.62, 0.72, 2.08), (0.38, 0.44, 2.46)], segments=14)
    rig.add_part("rift_avatar", body, "chest", m_void, subsurf=1, secondary_bone=("root", 0.4, "Z"))
    # Multiple Glowing Eyes across Chest
    for ei, (ey, ez, r) in enumerate([(0.0, 1.88, 0.16), (-0.28, 2.08, 0.09), (0.28, 2.04, 0.09), (0.0, 2.58, 0.12)]):
        eye = _bm_uv_sphere(r, segs=10, rings=8)
        rig.add_part(f"chest_eye_{ei}", eye, "head" if ei == 3 else "chest", m_scar, location=(0.48, ey, ez))
    # Spatial Rift Halo + Writhing Tentacles
    rift = bm_gear(1.24, 0.94, 0.10, teeth=12)
    rig.add_part("spatial_rift", rift, "halo", m_scar, location=(-0.30, 0.0, 1.98), rotation_deg=(0, 0, 90))
    for ti, ang in enumerate((-115, -55, 55, 115)):
        t = bm_tapered_tube([((0.0, ang * 0.005, 1.68), 0.16, 0.16), ((0.42, math.sin(math.radians(ang)) * 1.15, 1.32), 0.08, 0.08)], segments=8)
        rig.add_part(f"tentacle_{ti}", t, "arm_L" if ang > 0 else "arm_R", m_void)
    return rig, rig.build_default_actions(), "#e83c92"


def build_fosso_r15(mats: MaterialFactory):
    """SUPREME FOSSO BOSS — Malakor, Soberano do Abismo (4 Wings, Crown of Horns, Sovereign Eye, Abyssal Greatsword)."""
    rig = CreatureRig("terro_boss_fosso_r15", archetype="dragon")
    rig.define_bones({
        "root": ((0.0, 0.0, 1.15), (0.0, 0.0, 1.55), None),
        "chest": ((0.0, 0.0, 1.25), (0.10, 0.0, 2.48), "root"),
        "head": ((0.16, 0.0, 2.52), (0.28, 0.0, 3.22), "chest"),
        "jaw": ((0.28, 0.0, 2.66), (0.48, 0.0, 2.60), "head"),
        "wing_L": ((-0.12, 0.44, 2.26), (-0.42, 1.84, 3.12), "chest"),
        "wing_R": ((-0.12, -0.44, 2.26), (-0.42, -1.84, 3.12), "chest"),
        "leg_L": ((0.0, 0.42, 1.18), (0.06, 0.44, 0.08), "root"),
        "leg_R": ((0.0, -0.42, 1.18), (0.06, -0.44, 0.08), "root"),
        "tail_0": ((-0.32, 0.0, 1.16), (-1.45, 0.0, 0.62), "root"),
    })
    m_obs = mats.pbr("mal_obs", "#4a2868", "#140b1e", metallic=0.52, roughness=0.34, bump_strength=0.24)
    m_bone = mats.pbr("mal_bone", "#9884aa", "#3c2a4e", metallic=0.25, roughness=0.45)
    m_crim = mats.emissive("mal_crimson", "#ff2e6a", strength=5.8)

    # Massive Demon-Titan Torso + Pulsing Sovereign Eye in Chest
    torso = bm_lathe_profile([(0.44, 0.52, 1.18), (0.64, 0.84, 1.88), (0.72, 0.96, 2.38), (0.42, 0.56, 2.56)], segments=14)
    rig.add_part("titan_torso", torso, "chest", m_obs, bevel=0.025)
    sov_eye = _bm_uv_sphere(0.28, segs=14, rings=10)
    rig.add_part("sovereign_eye", sov_eye, "chest", m_crim, location=(0.56, 0.0, 2.02))
    ring = bm_gear(0.42, 0.28, 0.12, teeth=10)
    rig.add_part("eye_frame", ring, "chest", m_bone, location=(0.54, 0.0, 2.02), rotation_deg=(0, 0, 90))

    # Horned Crown & Demon Skull
    helm = bm_lathe_profile([(0.28, 0.32, 2.50), (0.34, 0.36, 2.78), (0.22, 0.24, 3.06)], segments=12)
    rig.add_part("demon_helm", helm, "head", m_obs, bevel=0.015)
    for sy_sign, sc in [(1, 1.0), (-1, 0.82)]:  # asymmetrical broken horn!
        horn = bm_blade(0.92 * sc, 0.18, 0.12, curve_x=0.24)
        rig.add_part(f"crown_horn_{sy_sign}", horn, "head", m_bone, location=(0.12, sy_sign * 0.26, 2.94), rotation_deg=(sy_sign * 28, 12, 0))
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        eye = _bm_uv_sphere(0.055, segs=8, rings=6)
        rig.add_part(f"eye_{side}", eye, "head", m_crim, location=(0.36, sy_sign * 0.12, 2.82))

    # 4 Tattered Abyssal Wings with Crimson-Violet Glowing Ribs
    for sy_sign, bname in [(1, "wing_L"), (-1, "wing_R")]:
        for tier, (vz, sc) in enumerate([(2.28, 1.08), (1.78, 0.84)]):
            for fi in range(5):
                f = fi / 4.0
                vane = bm_blade(1.22 * sc, 0.36 * sc, 0.045, curve_x=-0.16)
                rig.add_part(
                    f"{bname}_t{tier}_f{fi}",
                    vane,
                    bname,
                    m_crim if fi == 0 else m_obs,
                    location=(-0.24 - f * 0.62, sy_sign * (0.44 + f * 1.06 * sc), vz + f * 0.68 * sc),
                    rotation_deg=(sy_sign * (44 - f * 20), -44, sy_sign * 48),
                )

    # Colossal Curved Abyssal Greatsword (mounted on leg_R/chest front sweep or chest arm)
    sword_haft = bm_tapered_tube([((0.18, -0.84, 1.24), 0.18, 0.18), ((0.44, -0.96, 1.48), 0.10, 0.10)], segments=10)
    rig.add_part("sword_arm", sword_haft, "chest", m_obs)
    gsword = bm_blade(1.88, 0.32, 0.07, curve_x=0.24)
    rig.add_part("abyssal_greatsword", gsword, "chest", m_crim, location=(0.44, -0.96, 1.46), rotation_deg=(0, 56, 0))

    tail = bm_tapered_tube([((-0.34, 0.0, 1.18), 0.24, 0.24), ((-1.44, 0.0, 0.62), 0.08, 0.08)], segments=10)
    rig.add_part("demon_tail", tail, "tail_0", m_obs)
    _add_leg_pair(rig, m_obs, m_bone, 0.26, 0.40)
    return rig, rig.build_default_actions(), "#ff2e6a"


FOSSO_REGISTRY = {
    "terro_boss_fosso_r02": {"fn": build_fosso_r02, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_fosso_r03": {"fn": build_fosso_r03, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_fosso_r04": {"fn": build_fosso_r04, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_fosso_r05": {"fn": build_fosso_r05, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_fosso_r06": {"fn": build_fosso_r06, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_fosso_r07": {"fn": build_fosso_r07, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_fosso_r08": {"fn": build_fosso_r08, "cell": 128, "floating": True, "palette": 26},
    "terro_boss_fosso_r09": {"fn": build_fosso_r09, "cell": 128, "floating": True, "palette": 26},
    "terro_boss_fosso_r10": {"fn": build_fosso_r10, "cell": 128, "floating": True, "palette": 26},
    "terro_boss_fosso_r11": {"fn": build_fosso_r11, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_fosso_r12": {"fn": build_fosso_r12, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_fosso_r13": {"fn": build_fosso_r13, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_fosso_r14": {"fn": build_fosso_r14, "cell": 128, "floating": True, "palette": 26},
    "terro_boss_fosso_r15": {"fn": build_fosso_r15, "cell": 128, "floating": False, "palette": 26},
}
