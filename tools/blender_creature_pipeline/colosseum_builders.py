"""Dedicated Blender 5.3 procedural 3D builders for Lote C2: 6 Colosseum creatures."""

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


def build_arena_spore(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("arena_spore", archetype="floating")
    rig.define_bones({
        "root": ((0.0, 0.0, 0.72), (0.0, 0.0, 1.0), None),
        "chest": ((0.0, 0.0, 0.80), (0.0, 0.0, 1.48), "root"),
        "head": ((0.0, 0.0, 1.48), (0.0, 0.0, 1.92), "chest"),
        "arm_L": ((0.0, 0.34, 0.96), (0.18, 0.56, 0.36), "chest"),
        "arm_R": ((0.0, -0.34, 0.96), (0.18, -0.56, 0.36), "chest"),
        "weapon": ((0.18, -0.56, 0.36), (0.50, -0.56, 0.36), "arm_R"),
        "halo": ((0.0, 0.0, 1.56), (0.0, 0.0, 1.88), "chest"),
    })

    m_cap = mats.pbr("sp_cap", "#58a836", "#234a1c", metallic=0.10, roughness=0.58, bump_strength=0.22)
    m_stalk = mats.pbr("sp_stalk", "#88b87a", "#3a5634", metallic=0.05, roughness=0.68)
    m_acid = mats.emissive("sp_acid", "#d4ff6a", strength=4.8)
    m_toxin = mats.emissive("sp_toxin", "#b664db", strength=4.4)

    stalk = bm_lathe_profile([(0.20, 0.22, 0.60), (0.28, 0.30, 0.94), (0.22, 0.24, 1.38)], segments=12)
    rig.add_part("stalk_core", stalk, "chest", m_stalk, subsurf=1)

    dome = bm_lathe_profile([
        (0.56, 0.60, 1.24), (0.76, 0.80, 1.44), (0.64, 0.66, 1.72), (0.28, 0.28, 1.92)
    ], segments=16)
    rig.add_part("mushroom_cap", dome, "head", m_cap, subsurf=1)

    # Bioluminescent Pustules across asymmetric dome
    for pi, (px, py, pz, r, use_tox) in enumerate([
        (0.42, -0.36, 1.58, 0.11, False), (0.16, 0.44, 1.64, 0.13, True),
        (-0.32, -0.28, 1.66, 0.10, False), (0.48, 0.18, 1.46, 0.09, True),
        (-0.18, 0.38, 1.48, 0.11, False),
    ]):
        p = _bm_uv_sphere(r, segs=8, rings=6)
        rig.add_part(f"pustule_{pi}", p, "head", m_toxin if use_tox else m_acid, location=(px, py, pz))

    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        for ti, tx in enumerate((-0.14, 0.08)):
            tent = bm_tapered_tube([
                ((tx, sy_sign * 0.24, 1.05), 0.08, 0.08),
                ((tx + 0.10, sy_sign * 0.46, 0.66), 0.065, 0.065),
                ((tx + 0.20, sy_sign * 0.56, 0.32), 0.03, 0.03),
            ], segments=8)
            rig.add_part(f"{bname}_tent_{ti}", tent, bname, m_stalk)
            tip = _bm_uv_sphere(0.055, segs=8, rings=6)
            rig.add_part(f"{bname}_bulb_{ti}", tip, bname, m_acid, location=(tx + 0.20, sy_sign * 0.56, 0.32))

    # Floating Poison Spore Motes
    for mi, ang in enumerate((0, 90, 180, 270)):
        rad = math.radians(ang)
        mote = _bm_uv_sphere(0.055, segs=8, rings=6)
        rig.add_part(f"spore_mote_{mi}", mote, "halo", m_toxin if mi % 2 else m_acid, location=(math.cos(rad) * 0.72, math.sin(rad) * 0.72, 1.18))

    actions = rig.build_default_actions()
    return rig, actions, "#d4ff6a"


def build_arena_b1_behemoth(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("arena_b1_behemoth", archetype="quadruped")
    rig.define_bones({
        "root": ((0.0, 0.0, 1.1), (0.0, 0.0, 1.5), None),
        "spine": ((-0.45, 0.0, 1.15), (0.55, 0.0, 1.38), "root"),
        "head": ((0.62, 0.0, 1.48), (1.22, 0.0, 1.46), "spine"),
        "jaw": ((0.76, 0.0, 1.24), (1.18, 0.0, 1.18), "head"),
        "leg_FL": ((0.46, 0.48, 1.12), (0.54, 0.52, 0.08), "spine"),
        "leg_FR": ((0.46, -0.48, 1.12), (0.54, -0.52, 0.08), "spine"),
        "leg_BL": ((-0.58, 0.44, 1.06), (-0.64, 0.46, 0.08), "root"),
        "leg_BR": ((-0.58, -0.44, 1.06), (-0.64, -0.46, 0.08), "root"),
        "tail_0": ((-0.74, 0.0, 1.22), (-1.52, 0.0, 1.56), "root"),
    })

    m_hide = mats.pbr("beh_hide", "#5a485e", "#241c24", metallic=0.20, roughness=0.62, bump_strength=0.28)
    m_plate = mats.pbr("beh_plate", "#3a3442", "#14101a", metallic=0.36, roughness=0.48, bump_strength=0.22)
    m_horn = mats.pbr("beh_horn", "#d93a28", "#681410", metallic=0.25, roughness=0.35)
    m_magma = mats.emissive("beh_magma", "#ff8428", strength=5.0)

    body = bm_tapered_tube([
        ((-0.72, 0.0, 1.14), 0.38, 0.34),
        ((-0.24, 0.0, 1.12), 0.34, 0.32),
        ((0.24, 0.0, 1.32), 0.52, 0.48),
        ((0.58, 0.0, 1.44), 0.46, 0.42),
    ], segments=14)
    rig.add_part("behemoth_body", body, "spine", m_hide, subsurf=1, secondary_bone=("root", 0.35, "X"))

    # Volcanic Obsidian Dorsal Plates & Molten Mane Spines
    for i, (px, pz, sc) in enumerate([(0.44, 1.82, 1.18), (0.14, 1.76, 1.08), (-0.18, 1.62, 0.96), (-0.48, 1.50, 0.84)]):
        plate = bm_armor_plate(0.36 * sc, 0.58 * sc, 0.24 * sc, curve=0.10)
        rig.add_part(f"back_plate_{i}", plate, "spine", m_plate, location=(px, 0.0, pz), rotation_deg=(0, -18, 0))
        mane = bm_blade(0.46 * sc, 0.16, 0.07, curve_x=-0.10)
        rig.add_part(f"mane_spike_{i}", mane, "spine", m_magma if i < 2 else m_horn, location=(px + 0.04, 0.0, pz + 0.08), rotation_deg=(0, -34, 0))

    # Massive Bull-Gorgon Skull + Twin Curved Crimson Horns
    skull = bm_tapered_tube([((0.56, 0.0, 1.46), 0.34, 0.32), ((0.90, 0.0, 1.44), 0.26, 0.24), ((1.18, 0.0, 1.38), 0.18, 0.16)], segments=12)
    rig.add_part("skull", skull, "head", m_plate)
    jaw = bm_tapered_tube([((0.72, 0.0, 1.24), 0.22, 0.18), ((1.12, 0.0, 1.20), 0.15, 0.14)], segments=10)
    rig.add_part("jaw", jaw, "jaw", m_hide)

    for sy_sign, side in [(1, "L"), (-1, "R")]:
        horn = bm_blade(0.88, 0.22, 0.14, curve_x=0.34)
        rig.add_part(f"crimson_horn_{side}", horn, "head", m_horn, location=(0.66, sy_sign * 0.28, 1.62), rotation_deg=(sy_sign * 28, 42, 0))
        eye = _bm_uv_sphere(0.065, segs=8, rings=6)
        rig.add_part(f"eye_{side}", eye, "head", m_magma, location=(0.94, sy_sign * 0.22, 1.50))

    # Muscular Pillar Limbs + Claws
    for bname, p0, p1, p2 in [
        ("leg_FL", (0.44, 0.46, 1.18), (0.48, 0.50, 0.56), (0.58, 0.52, 0.12)),
        ("leg_FR", (0.44, -0.46, 1.18), (0.48, -0.50, 0.56), (0.58, -0.52, 0.12)),
        ("leg_BL", (-0.56, 0.42, 1.12), (-0.68, 0.46, 0.56), (-0.56, 0.46, 0.12)),
        ("leg_BR", (-0.56, -0.42, 1.12), (-0.68, -0.46, 0.56), (-0.56, -0.46, 0.12)),
    ]:
        leg = bm_tapered_tube([(p0, 0.22, 0.20), (p1, 0.16, 0.16), (p2, 0.18, 0.18)], segments=10)
        rig.add_part(f"{bname}_mesh", leg, bname, m_hide)
        for ci, cy in enumerate((-0.07, 0.0, 0.07)):
            cl = bm_blade(0.18, 0.06, 0.04)
            rig.add_part(f"{bname}_claw_{ci}", cl, bname, m_horn, location=(p2[0] + 0.10, p2[1] + cy, 0.06), rotation_deg=(0, 82, 0))

    tail = bm_tapered_tube([((-0.68, 0.0, 1.16), 0.14, 0.14), ((-1.12, 0.0, 1.38), 0.09, 0.09), ((-1.52, 0.0, 1.56), 0.12, 0.12)], segments=10)
    rig.add_part("tail_club", tail, "tail_0", m_plate)
    t_sp = bm_crystal(0.28, 0.12, sides=5)
    rig.add_part("tail_blaze", t_sp, "tail_0", m_magma, location=(-1.52, 0.0, 1.56), rotation_deg=(0, -52, 0))

    actions = rig.build_default_actions()
    return rig, actions, "#ff8428"


def build_arena_b2_flora(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("arena_b2_flora", archetype="biped")
    rig.define_bones({
        "root": ((0.0, 0.0, 0.72), (0.0, 0.0, 1.10), None),
        "chest": ((0.0, 0.0, 0.90), (0.0, 0.0, 2.05), "root"),
        "head": ((0.12, 0.0, 2.05), (0.58, 0.0, 2.48), "chest"),
        "arm_L": ((0.0, 0.48, 1.64), (0.48, 1.05, 1.35), "chest"),
        "arm_R": ((0.0, -0.48, 1.64), (0.48, -1.05, 1.35), "chest"),
        "weapon": ((0.48, -1.05, 1.35), (1.05, -0.95, 1.65), "arm_R"),
        "leg_L": ((0.0, 0.36, 0.72), (0.14, 0.42, 0.06), "root"),
        "leg_R": ((0.0, -0.36, 0.72), (0.14, -0.42, 0.06), "root"),
    })

    m_stem = mats.pbr("fl_stem", "#4c964e", "#204422", metallic=0.08, roughness=0.58, bump_strength=0.22)
    m_petal = mats.pbr("fl_petal", "#c43868", "#58162c", metallic=0.12, roughness=0.45, sheen=0.5)
    m_venom = mats.emissive("fl_venom", "#86ff66", strength=5.0)

    # Root-Bulbs & Entangled Stalk Trunk
    bulb = bm_lathe_profile([(0.68, 0.68, 0.14), (0.56, 0.56, 0.65), (0.34, 0.36, 1.18), (0.28, 0.30, 1.88)], segments=14)
    rig.add_part("stalk_bulb", bulb, "chest", m_stem, subsurf=1, secondary_bone=("root", 0.5, "Z"))

    # Giant Toothed Flytrap Maw Head + Fanged Carnivorous Petals
    for pi in range(6):
        ang = pi * 60.0
        rad = math.radians(ang)
        py = math.cos(rad) * 0.48
        pz = 2.18 + math.sin(rad) * 0.44
        pet = bm_blade(0.76, 0.34, 0.08, curve_x=0.14)
        rig.add_part(f"maw_petal_{pi}", pet, "head", m_petal, location=(0.24, py, pz), rotation_deg=(ang * 0.25, 58, 0))
        fang = bm_crystal(0.24, 0.055, sides=4)
        rig.add_part(f"maw_fang_{pi}", fang, "head", m_venom, location=(0.44, py * 0.65, 2.18 + math.sin(rad) * 0.26), rotation_deg=(0, 82, 0))

    stamen = _bm_uv_sphere(0.24, segs=12, rings=10)
    rig.add_part("venom_core", stamen, "head", m_venom, location=(0.34, 0.0, 2.16))

    # 4 Thorny Whip Vine Tentacles
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        for vi, vz in enumerate((0.0, 0.32)):
            vine = bm_tapered_tube([
                ((0.04, sy_sign * 0.32, 1.54 + vz), 0.12, 0.12),
                ((0.36, sy_sign * 0.86, 1.78 + vz * 0.5), 0.09, 0.09),
                ((0.78, sy_sign * 1.02, 1.24), 0.055, 0.055),
                ((1.06, sy_sign * 0.88, 1.48), 0.03, 0.03),
            ], segments=10)
            rig.add_part(f"{bname}_vine_{vi}", vine, "weapon" if (bname == "arm_R" and vi == 0) else bname, m_stem)
            bud = _bm_uv_sphere(0.08, segs=8, rings=6)
            rig.add_part(f"{bname}_bud_{vi}", bud, "weapon" if (bname == "arm_R" and vi == 0) else bname, m_venom, location=(1.06, sy_sign * 0.88, 1.48))

    # Anchored Creeping Roots
    for sy_sign, bname in [(1, "leg_L"), (-1, "leg_R")]:
        for ri, rx in enumerate((-0.18, 0.24)):
            rt = bm_tapered_tube([((0.0, sy_sign * 0.28, 0.42), 0.14, 0.12), ((rx, sy_sign * 0.48, 0.06), 0.06, 0.06)], segments=8)
            rig.add_part(f"{bname}_root_{ri}", rt, bname, m_stem)

    actions = rig.build_default_actions()
    return rig, actions, "#86ff66"


def build_arena_b3_drake(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("arena_b3_drake", archetype="dragon")
    rig.define_bones({
        "root": ((0.0, 0.0, 1.1), (0.0, 0.0, 1.45), None),
        "chest": ((0.0, 0.0, 1.25), (0.28, 0.0, 2.24), "root"),
        "head": ((0.36, 0.0, 2.34), (0.98, 0.0, 2.66), "chest"),
        "jaw": ((0.64, 0.0, 2.44), (1.06, 0.0, 2.38), "head"),
        "wing_L": ((-0.08, 0.38, 2.10), (-0.38, 1.62, 2.86), "chest"),
        "wing_R": ((-0.08, -0.38, 2.10), (-0.38, -1.62, 2.86), "chest"),
        "leg_L": ((0.0, 0.34, 1.15), (0.14, 0.36, 0.08), "root"),
        "leg_R": ((0.0, -0.34, 1.15), (0.14, -0.36, 0.08), "root"),
        "tail_0": ((-0.28, 0.0, 1.18), (-1.45, 0.0, 0.72), "root"),
    })

    m_scale = mats.pbr("drk_scale", "#546056", "#222a24", metallic=0.28, roughness=0.46, bump_strength=0.25)
    m_wing = mats.pbr("drk_wing", "#7c2e24", "#321010", metallic=0.12, roughness=0.62)
    m_horn = mats.pbr("drk_horn", "#b8aa90", "#4a4236", metallic=0.18, roughness=0.42)
    m_magma = mats.emissive("drk_magma", "#ff6820", strength=5.2)

    body = bm_tapered_tube([
        ((-0.30, 0.0, 1.16), 0.28, 0.26),
        ((0.06, 0.0, 1.62), 0.42, 0.38),
        ((0.26, 0.0, 2.08), 0.34, 0.32),
        ((0.40, 0.0, 2.42), 0.22, 0.20),
    ], segments=14)
    rig.add_part("drake_torso", body, "chest", m_scale, subsurf=1, secondary_bone=("root", 0.35, "Z"))

    # Molten Throat Sac & Dorsal Spine Fins
    throat = _bm_uv_sphere(0.18, segs=10, rings=8)
    rig.add_part("molten_throat", throat, "chest", m_magma, location=(0.46, 0.0, 2.18))
    for i, (px, pz, sc) in enumerate([(0.16, 2.52, 1.0), (-0.04, 2.26, 0.95), (-0.18, 1.92, 0.88), (-0.28, 1.54, 0.78)]):
        sp = bm_blade(0.38 * sc, 0.14, 0.05, curve_x=-0.10)
        rig.add_part(f"neck_crest_{i}", sp, "chest", m_magma if i == 0 else m_horn, location=(px, 0.0, pz), rotation_deg=(0, -48, 0))

    # Horned Dragon Skull & Jaw
    skull = bm_tapered_tube([((0.36, 0.0, 2.48), 0.22, 0.20), ((0.76, 0.0, 2.56), 0.16, 0.15), ((1.06, 0.0, 2.52), 0.10, 0.10)], segments=12)
    rig.add_part("drake_skull", skull, "head", m_scale)
    jaw = bm_tapered_tube([((0.54, 0.0, 2.38), 0.14, 0.13), ((1.02, 0.0, 2.34), 0.08, 0.08)], segments=10)
    rig.add_part("drake_jaw", jaw, "jaw", m_scale)
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        horn = bm_blade(0.62, 0.14, 0.09, curve_x=-0.18)
        rig.add_part(f"drake_horn_{side}", horn, "head", m_horn, location=(0.36, sy_sign * 0.16, 2.66), rotation_deg=(sy_sign * 20, -42, 0))
        eye = _bm_uv_sphere(0.055, segs=8, rings=6)
        rig.add_part(f"eye_{side}", eye, "head", m_magma, location=(0.76, sy_sign * 0.15, 2.58))

    # Membranous Shattered Dragon Wings
    for sy_sign, bname in [(1, "wing_L"), (-1, "wing_R")]:
        spar = bm_tapered_tube([((0.0, sy_sign * 0.34, 2.08), 0.11, 0.10), ((-0.36, sy_sign * 1.48, 2.86), 0.06, 0.06)], segments=8)
        rig.add_part(f"{bname}_spar", spar, bname, m_scale)
        for fi in range(5):
            f = fi / 4.0
            vane = bm_blade(1.12 - f * 0.16, 0.36, 0.04, curve_x=-0.16)
            rig.add_part(f"{bname}_mem_{fi}", vane, bname, m_wing, location=(-0.18 - f * 0.56, sy_sign * (0.44 + f * 0.88), 2.10 + f * 0.66), rotation_deg=(sy_sign * (42 - f * 18), -44, sy_sign * 48))

    # Heavy Dragon Legs & Lance Tail
    for sy_sign, bname in [(1, "leg_L"), (-1, "leg_R")]:
        leg = bm_tapered_tube([((0.0, sy_sign * 0.34, 1.15), 0.22, 0.20), ((-0.08, sy_sign * 0.36, 0.62), 0.15, 0.15), ((0.14, sy_sign * 0.36, 0.10), 0.16, 0.18)], segments=10)
        rig.add_part(f"{bname}_leg", leg, bname, m_scale)
        for ci, cy in enumerate((-0.07, 0.0, 0.07)):
            cl = bm_blade(0.22, 0.06, 0.04)
            rig.add_part(f"{bname}_claw_{ci}", cl, bname, m_horn, location=(0.24, sy_sign * 0.36 + cy, 0.08), rotation_deg=(0, 82, 0))

    tail = bm_tapered_tube([((-0.26, 0.0, 1.18), 0.20, 0.18), ((-0.82, 0.0, 0.88), 0.12, 0.12), ((-1.46, 0.0, 0.72), 0.05, 0.05)], segments=10)
    rig.add_part("drake_tail", tail, "tail_0", m_scale)
    t_spear = bm_blade(0.42, 0.22, 0.05)
    rig.add_part("tail_spear", t_spear, "tail_0", m_horn, location=(-1.44, 0.0, 0.72), rotation_deg=(0, -108, 0))

    actions = rig.build_default_actions()
    return rig, actions, "#ff6820"


def build_arena_b4_sandlion(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("arena_b4_sandlion", archetype="quadruped")
    rig.define_bones({
        "root": ((0.0, 0.0, 0.85), (0.0, 0.0, 1.25), None),
        "spine": ((-0.42, 0.0, 0.90), (0.48, 0.0, 1.06), "root"),
        "head": ((0.52, 0.0, 1.08), (1.10, 0.0, 1.12), "spine"),
        "jaw": ((0.76, 0.0, 0.98), (1.36, 0.0, 0.94), "head"),
        "leg_FL": ((0.42, 0.44, 0.90), (0.58, 0.62, 0.06), "spine"),
        "leg_FR": ((0.42, -0.44, 0.90), (0.58, -0.62, 0.06), "spine"),
        "leg_BL": ((-0.38, 0.44, 0.88), (-0.42, 0.62, 0.06), "root"),
        "leg_BR": ((-0.38, -0.44, 0.88), (-0.42, -0.62, 0.06), "root"),
        "tail_0": ((-0.54, 0.0, 0.98), (-1.38, 0.0, 1.98), "root"),
    })

    m_chitin = mats.pbr("snd_chitin", "#c69644", "#5c3d18", metallic=0.32, roughness=0.35, bump_strength=0.18)
    m_plate = mats.pbr("snd_plate", "#ecd282", "#88662c", metallic=0.40, roughness=0.28)
    m_amber = mats.emissive("snd_amber", "#ffe45a", strength=5.0)

    # Segmented Antlion Thorax + Ringed Abdomen
    thorax = bm_tapered_tube([((-0.44, 0.0, 0.92), 0.36, 0.34), ((0.04, 0.0, 1.04), 0.42, 0.44), ((0.46, 0.0, 1.08), 0.34, 0.36)], segments=12)
    rig.add_part("thorax", thorax, "spine", m_chitin)
    for si, px in enumerate((-0.26, 0.04, 0.32)):
        sh = bm_armor_plate(0.32, 0.72, 0.24, curve=0.14)
        rig.add_part(f"carapace_{si}", sh, "spine", m_plate, location=(px, 0.0, 1.32), rotation_deg=(0, 8, 0))

    # Ringed Scorpion/Antlion Tail curving over back
    abdo = bm_tapered_tube([
        ((-0.42, 0.0, 0.94), 0.30, 0.32),
        ((-0.86, 0.0, 1.18), 0.26, 0.26),
        ((-1.18, 0.0, 1.56), 0.18, 0.18),
        ((-1.26, 0.0, 1.98), 0.10, 0.10),
    ], segments=12)
    rig.add_part("ringed_abdomen", abdo, "tail_0", m_chitin)
    stinger = bm_blade(0.54, 0.14, 0.08, curve_x=0.24)
    rig.add_part("venom_stinger", stinger, "tail_0", m_amber, location=(-1.24, 0.0, 2.00), rotation_deg=(0, 58, 0))

    # Armored Head & Giant Scissor Pincer Mandibles
    head_bm = _bm_box(0.42, 0.48, 0.36)
    rig.add_part("insect_head", head_bm, "head", m_plate, location=(0.72, 0.0, 1.08), bevel=0.03)
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        eye = _bm_uv_sphere(0.085, segs=10, rings=8)
        rig.add_part(f"compound_eye_{side}", eye, "head", m_amber, location=(0.86, sy_sign * 0.22, 1.18))
        pincer = bm_blade(0.74, 0.18, 0.08, curve_x=0.18)
        rig.add_part(f"mandible_{side}", pincer, "jaw", m_chitin, location=(0.88, sy_sign * 0.24, 0.96), rotation_deg=(sy_sign * -24, 84, sy_sign * -18))

    # 6 Insectoid Chitin Legs (middle pair shares spine for full hexapod silhouette)
    for bname, p0, p1, p2 in [
        ("leg_FL", (0.38, 0.38, 0.94), (0.56, 0.78, 0.86), (0.64, 0.62, 0.06)),
        ("leg_FR", (0.38, -0.38, 0.94), (0.56, -0.78, 0.86), (0.64, -0.62, 0.06)),
        ("spine", (0.04, 0.42, 0.94), (0.04, 0.84, 0.86), (0.06, 0.68, 0.06)),
        ("spine", (0.04, -0.42, 0.94), (0.04, -0.84, 0.86), (0.06, -0.68, 0.06)),
        ("leg_BL", (-0.36, 0.38, 0.90), (-0.54, 0.78, 0.86), (-0.48, 0.62, 0.06)),
        ("leg_BR", (-0.36, -0.38, 0.90), (-0.54, -0.78, 0.86), (-0.48, -0.62, 0.06)),
    ]:
        leg = bm_tapered_tube([(p0, 0.10, 0.10), (p1, 0.08, 0.08), (p2, 0.04, 0.04)], segments=8)
        rig.add_part(f"hex_{bname}_{p0[1]:.2f}", leg, bname, m_chitin)

    actions = rig.build_default_actions()
    return rig, actions, "#ffe45a"


def build_arena_b5_leviathan(mats: MaterialFactory) -> Tuple[CreatureRig, dict, str]:
    rig = CreatureRig("arena_b5_leviathan", archetype="floating")
    rig.define_bones({
        "root": ((0.0, 0.0, 1.0), (0.0, 0.0, 1.4), None),
        "chest": ((0.0, 0.0, 1.15), (0.24, 0.0, 2.28), "root"),
        "head": ((0.30, 0.0, 2.34), (0.98, 0.0, 2.52), "chest"),
        "jaw": ((0.56, 0.0, 2.22), (1.02, 0.0, 2.12), "head"),
        "arm_L": ((0.06, 0.44, 1.88), (-0.28, 1.24, 2.26), "chest"),
        "arm_R": ((0.06, -0.44, 1.88), (-0.28, -1.24, 2.26), "chest"),
        "weapon": ((-0.28, -1.24, 2.26), (0.45, -1.24, 2.26), "arm_R"),
        "halo": ((0.0, 0.0, 0.42), (0.0, 0.0, 0.82), "root"),
    })

    m_deep = mats.pbr("lev_deep", "#226888", "#10283c", metallic=0.35, roughness=0.32, coat=0.45)
    m_belly = mats.pbr("lev_belly", "#40e0bc", "#186258", metallic=0.20, roughness=0.38)
    m_scar = mats.emissive("lev_scar", "#ff4f9a", strength=4.8)
    m_aqua = mats.emissive("lev_aqua", "#5af0ff", strength=4.6)

    # Sinuous Coiled Abyssal Serpent Body
    serp = bm_tapered_tube([
        ((-0.68, -0.28, 0.42), 0.18, 0.18),
        ((-0.46, 0.36, 0.72), 0.28, 0.28),
        ((0.0, 0.0, 1.32), 0.40, 0.36),
        ((0.18, 0.0, 1.96), 0.34, 0.32),
        ((0.36, 0.0, 2.38), 0.26, 0.24),
    ], segments=14)
    rig.add_part("abyss_coil", serp, "chest", m_deep, subsurf=1, secondary_bone=("root", 0.45, "Z"))

    # Churning Water Vortex Ring Base
    vortex = bm_gear(1.12, 0.76, 0.16, teeth=14)
    rig.add_part("water_vortex", vortex, "halo", m_aqua, location=(0.0, 0.0, 0.42), rotation_deg=(90, 0, 0))

    # Scarred Torn Dorsal Fin + Glowing Battle Scars
    dorsal = bm_blade(0.95, 0.32, 0.06, curve_x=-0.16)
    rig.add_part("torn_dorsal_fin", dorsal, "chest", m_scar, location=(-0.18, 0.0, 2.12), rotation_deg=(0, -38, 0))
    for si, (px, pz) in enumerate([(0.34, 1.72), (0.28, 1.98)]):
        sc = _bm_box(0.08, 0.44, 0.05)
        rig.add_part(f"battle_scar_{si}", sc, "chest", m_scar, location=(px, -0.14, pz), rotation_deg=(12, 0, -24))

    # Shark-Leviathan Jaw & Teeth
    skull = bm_tapered_tube([((0.32, 0.0, 2.46), 0.26, 0.24), ((0.84, 0.0, 2.52), 0.18, 0.16), ((1.12, 0.0, 2.46), 0.09, 0.09)], segments=12)
    rig.add_part("shark_snout", skull, "head", m_deep)
    jaw = bm_tapered_tube([((0.48, 0.0, 2.22), 0.18, 0.16), ((1.02, 0.0, 2.14), 0.10, 0.10)], segments=10)
    rig.add_part("shark_jaw", jaw, "jaw", m_belly)
    for ti, tx in enumerate((0.68, 0.82, 0.96)):
        for sy_sign in (-0.11, 0.11):
            tooth = bm_crystal(0.11, 0.03, sides=4)
            rig.add_part(f"tooth_{ti}_{sy_sign}", tooth, "head", m_aqua, location=(tx, sy_sign, 2.34), rotation_deg=(0, 170, 0))

    # Pectoral Wing Fins
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        fin = bm_blade(0.98, 0.42, 0.05, curve_x=-0.18)
        rig.add_part(f"pectoral_fin_{bname}", fin, bname, m_belly, location=(0.06, sy_sign * 0.36, 1.88), rotation_deg=(sy_sign * 68, -22, 0))

    actions = rig.build_default_actions()
    return rig, actions, "#40f0c8"


COLOSSEUM_REGISTRY = {
    "arena_spore": {"fn": build_arena_spore, "cell": 64, "floating": True, "palette": 24},
    "arena_b1_behemoth": {"fn": build_arena_b1_behemoth, "cell": 128, "floating": False, "palette": 26},
    "arena_b2_flora": {"fn": build_arena_b2_flora, "cell": 128, "floating": False, "palette": 26},
    "arena_b3_drake": {"fn": build_arena_b3_drake, "cell": 128, "floating": False, "palette": 26},
    "arena_b4_sandlion": {"fn": build_arena_b4_sandlion, "cell": 128, "floating": False, "palette": 26},
    "arena_b5_leviathan": {"fn": build_arena_b5_leviathan, "cell": 128, "floating": True, "palette": 26},
}
