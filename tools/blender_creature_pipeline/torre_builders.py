"""Dedicated Blender 5.3 procedural 3D builders for Lote C4: terro_boss_torre_r01..r15 (15 unique bosses)."""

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
from fosso_builders import _add_leg_pair, _boss_biped_bones, _boss_float_bones
from pilot_builders import _bm_box, _bm_cone, _bm_uv_sphere


def build_torre_r01(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r01", archetype="biped")
    rig.define_bones(_boss_biped_bones())
    m_bronze = mats.pbr("tr1_brz", "#e8be4e", "#765218", metallic=0.65, roughness=0.30)
    m_slate = mats.pbr("tr1_slt", "#56647a", "#222834", metallic=0.58, roughness=0.38)
    m_sky = mats.emissive("tr1_sky", "#6eeeff", strength=5.2)

    bell = bm_lathe_profile([(0.64, 0.68, 0.88), (0.58, 0.62, 1.48), (0.52, 0.56, 2.16), (0.34, 0.36, 2.46)], segments=14)
    rig.add_part("bell_cuirass", bell, "chest", m_bronze, bevel=0.02)
    rune = _bm_uv_sphere(0.22, segs=12, rings=10)
    rig.add_part("bell_core", rune, "chest", m_sky, location=(0.50, 0.0, 1.82))
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        dome = _bm_uv_sphere(0.42, segs=12, rings=10)
        rig.add_part(f"dome_pauldron_{side}", dome, "chest", m_bronze, location=(0.0, sy_sign * 0.82, 2.24))
    helm = bm_lathe_profile([(0.28, 0.30, 2.42), (0.32, 0.34, 2.74), (0.14, 0.14, 3.02)], segments=12)
    rig.add_part("bell_helm", helm, "head", m_slate)
    vis = _bm_box(0.12, 0.36, 0.07)
    rig.add_part("visor", vis, "head", m_sky, location=(0.28, 0.0, 2.72))
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.82, 2.14), 0.22, 0.22), ((0.20, sy_sign * 0.96, 1.18), 0.20, 0.20)], segments=10)
        rig.add_part(f"{bname}_mesh", arm, bname, m_slate)
    haft = bm_tapered_tube([((-0.18, -0.96, 0.42), 0.065, 0.065), ((0.88, -0.96, 2.38), 0.065, 0.065)], segments=8)
    rig.add_part("halberd_haft", haft, "weapon", m_slate)
    hblade = bm_blade(0.76, 0.44, 0.06, curve_x=0.10)
    rig.add_part("ceremonial_halberd", hblade, "weapon", m_bronze, location=(0.82, -0.96, 2.28), rotation_deg=(0, 38, 0))
    _add_leg_pair(rig, m_slate, m_bronze, 0.26, 0.38)
    return rig, rig.build_default_actions(), "#6eeeff"


def build_torre_r02(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r02", archetype="floating")
    rig.define_bones(_boss_float_bones())
    m_ivory = mats.pbr("tr2_ivr", "#e2e6f0", "#7c849c", metallic=0.18, roughness=0.28, coat=0.35)
    m_gold = mats.pbr("tr2_gld", "#e8be4e", "#765418", metallic=0.64, roughness=0.28)
    m_cyan = mats.emissive("tr2_cyn", "#6eeeff", strength=5.4)

    torso = bm_lathe_profile([(0.20, 0.22, 0.48), (0.38, 0.42, 1.46), (0.48, 0.58, 2.18), (0.28, 0.34, 2.46)], segments=14)
    rig.add_part("marble_torso", torso, "chest", m_ivory, bevel=0.02)
    helm = bm_lathe_profile([(0.24, 0.26, 2.44), (0.28, 0.30, 2.74), (0.14, 0.14, 3.04)], segments=12)
    rig.add_part("marble_helm", helm, "head", m_ivory)
    slit = _bm_box(0.10, 0.34, 0.05)
    rig.add_part("visor_slit", slit, "head", m_cyan, location=(0.24, 0.0, 2.74))
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.62, 2.12), 0.16, 0.16), ((0.22, sy_sign * 0.84, 1.18), 0.14, 0.14)], segments=10)
        rig.add_part(f"{bname}_marble", arm, bname, m_ivory)
    # 2 Geometric Floating Blade-Wings
    for sy_sign in (-1, 1):
        for bi in range(4):
            bl = bm_blade(1.16 - bi * 0.14, 0.26, 0.04)
            rig.add_part(f"blade_wing_{sy_sign}_{bi}", bl, "halo", m_gold if bi == 0 else m_ivory, location=(-0.34 - bi * 0.16, sy_sign * (0.44 + bi * 0.28), 2.12 + bi * 0.22), rotation_deg=(sy_sign * (42 - bi * 8), -36, sy_sign * 48))
    sword = bm_blade(1.38, 0.18, 0.05)
    rig.add_part("archon_sword", sword, "weapon", m_cyan, location=(0.30, -0.84, 1.18), rotation_deg=(0, 68, 0))
    return rig, rig.build_default_actions(), "#6eeeff"


def build_torre_r03(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r03", archetype="floating")
    rig.define_bones(_boss_float_bones())
    m_robe = mats.pbr("tr3_robe", "#364676", "#18203c", metallic=0.16, roughness=0.68, sheen=0.45)
    m_gold = mats.pbr("tr3_gld", "#e0bc62", "#684c18", metallic=0.62, roughness=0.30)
    m_arc = mats.emissive("tr3_arc", "#ffe484", strength=5.2)

    robe = bm_lathe_profile([(0.28, 0.30, 0.42), (0.46, 0.48, 1.18), (0.42, 0.46, 1.98), (0.30, 0.34, 2.38)], segments=14)
    rig.add_part("sage_robe", robe, "chest", m_robe, secondary_bone=("root", 0.4, "Z"))
    hood = bm_lathe_profile([(0.26, 0.28, 2.34), (0.32, 0.34, 2.66), (0.12, 0.12, 2.98)], segments=12)
    rig.add_part("sage_hood", hood, "head", m_robe)
    beard = bm_blade(0.68, 0.26, 0.06)
    rig.add_part("luminous_beard", beard, "head", m_arc, location=(0.24, 0.0, 2.52), rotation_deg=(0, 168, 0))
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.48, 2.02), 0.15, 0.15), ((0.24, sy_sign * 0.72, 1.24), 0.14, 0.14)], segments=8)
        rig.add_part(f"{bname}_sleeve", arm, bname, m_robe)
    # Chandelier Staff
    staff = bm_tapered_tube([((0.26, -0.76, 0.56), 0.055, 0.055), ((0.36, -0.76, 2.56), 0.06, 0.06)], segments=8)
    rig.add_part("sage_staff", staff, "weapon", m_gold)
    lamp = _bm_uv_sphere(0.18, segs=10, rings=8)
    rig.add_part("lantern_top", lamp, "weapon", m_arc, location=(0.36, -0.76, 2.68))
    # 4 Orbiting Open Magic Tomes on Halo
    for ti, ang in enumerate((35, 145, 215, 325)):
        rad = math.radians(ang)
        py = math.cos(rad) * 1.12
        pz = 2.06 + math.sin(rad) * 0.84
        tome = _bm_box(0.28, 0.38, 0.08)
        rig.add_part(f"orbit_tome_{ti}", tome, "halo", m_gold, location=(-0.18, py, pz), rotation_deg=(24, 34, 0))
        page = _bm_box(0.22, 0.32, 0.10)
        rig.add_part(f"tome_pages_{ti}", page, "halo", m_arc, location=(-0.16, py, pz), rotation_deg=(24, 34, 0))
    return rig, rig.build_default_actions(), "#ffe484"


def build_torre_r04(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r04", archetype="avian")
    rig.define_bones({
        "root": ((0.0, 0.0, 1.1), (0.0, 0.0, 1.5), None),
        "chest": ((0.0, 0.0, 1.22), (0.08, 0.0, 2.18), "root"),
        "head": ((0.12, 0.0, 2.24), (0.18, 0.0, 2.78), "chest"),
        "jaw": ((0.22, 0.0, 2.48), (0.34, 0.0, 2.44), "head"),
        "wing_L": ((-0.08, 0.36, 2.02), (-0.28, 1.48, 2.74), "chest"),
        "wing_R": ((-0.08, -0.36, 2.02), (-0.28, -1.48, 2.74), "chest"),
        "leg_L": ((0.0, 0.22, 1.20), (0.04, 0.24, 0.42), "root"),
        "leg_R": ((0.0, -0.22, 1.20), (0.48, -0.36, 1.48), "root"),
        "tail_0": ((-0.16, 0.0, 1.18), (-0.42, 0.0, 0.38), "root"),
    })
    m_gold = mats.pbr("tr4_root", "#e6c05a", "#6e521c", metallic=0.45, roughness=0.38)
    m_rose = mats.emissive("tr4_rose", "#f080a8", strength=4.8)
    m_gold_em = mats.emissive("tr4_gld", "#ffe484", strength=5.0)

    dress = bm_lathe_profile([(0.56, 0.56, 0.42), (0.34, 0.34, 1.18), (0.28, 0.32, 1.88), (0.32, 0.36, 2.24)], segments=14)
    rig.add_part("flower_dress", dress, "chest", m_gold, subsurf=1, secondary_bone=("root", 0.4, "Z"))
    head = _bm_uv_sphere(0.24, segs=12, rings=10)
    rig.add_part("seraph_head", head, "head", m_gold_em, location=(0.12, 0.0, 2.52))
    # 4 Petal Wings
    for sy_sign, bname in [(1, "wing_L"), (-1, "wing_R")]:
        for ti, (pz, sc, mat_p) in enumerate([(2.12, 1.14, m_rose), (1.68, 0.90, m_gold_em)]):
            pet = bm_blade(1.26 * sc, 0.50 * sc, 0.045, curve_x=-0.16)
            rig.add_part(f"petal_{bname}_{ti}", pet, bname, mat_p, location=(-0.20, sy_sign * 0.44, pz), rotation_deg=(sy_sign * (42 - ti * 12), -36, sy_sign * 48))
    scepter = bm_tapered_tube([((0.28, -0.46, 0.82), 0.045, 0.045), ((0.48, -0.46, 2.56), 0.05, 0.05)], segments=8)
    rig.add_part("flower_scepter", scepter, "leg_R", m_gold)
    blossom = _bm_uv_sphere(0.20, segs=10, rings=8)
    rig.add_part("scepter_blossom", blossom, "leg_R", m_rose, location=(0.48, -0.46, 2.66))
    return rig, rig.build_default_actions(), "#f080a8"


def build_torre_r05(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r05", archetype="biped")
    rig.define_bones(_boss_biped_bones())
    m_cobalt = mats.pbr("tr5_cob", "#567ac8", "#203060", metallic=0.64, roughness=0.28)
    m_silver = mats.pbr("tr5_sil", "#dce6fa", "#687aa2", metallic=0.62, roughness=0.24)
    m_star = mats.emissive("tr5_star", "#76e2ff", strength=5.6)

    torso = bm_lathe_profile([(0.34, 0.44, 1.18), (0.48, 0.64, 1.78), (0.54, 0.72, 2.26), (0.34, 0.42, 2.46)], segments=14)
    rig.add_part("astral_cuirass", torso, "chest", m_cobalt, bevel=0.02)
    cape = bm_armor_plate(0.14, 0.88, 1.75, curve=0.16, taper_top=0.62)
    rig.add_part("star_mantle", cape, "chest", m_cobalt, location=(-0.44, 0.0, 1.38), rotation_deg=(0, -14, 0), secondary_bone=("root", 0.35, "Z"))
    for sy_sign, side in [(1, "L"), (-1, "R")]:
        sh = bm_blade(0.68, 0.24, 0.08, curve_x=-0.10)
        rig.add_part(f"pauldron_{side}", sh, "chest", m_silver, location=(-0.02, sy_sign * 0.72, 2.26), rotation_deg=(sy_sign * 38, -16, 0))
    helm = bm_lathe_profile([(0.24, 0.26, 2.42), (0.28, 0.30, 2.74), (0.12, 0.12, 3.04)], segments=12)
    rig.add_part("knight_helm", helm, "head", m_silver)
    vis = _bm_box(0.12, 0.32, 0.06)
    rig.add_part("visor", vis, "head", m_star, location=(0.24, 0.0, 2.72))
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.76, 2.16), 0.18, 0.18), ((0.20, sy_sign * 0.90, 1.20), 0.16, 0.16)], segments=10)
        rig.add_part(f"{bname}_mesh", arm, bname, m_cobalt)
    # Colossal Starlight Greatsword
    blade = bm_blade(2.05, 0.34, 0.06)
    rig.add_part("starlight_greatsword", blade, "weapon", m_star, location=(0.30, -0.92, 1.22), rotation_deg=(0, 52, 0))
    _add_leg_pair(rig, m_cobalt, m_silver, 0.22, 0.34)
    return rig, rig.build_default_actions(), "#76e2ff"


def build_torre_r06(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r06", archetype="floating")
    rig.define_bones(_boss_float_bones())
    m_brass = mats.pbr("tr6_brs", "#d4a442", "#5e4414", metallic=0.65, roughness=0.30)
    m_turq = mats.emissive("tr6_trq", "#5ae8ff", strength=5.4)

    core = _bm_uv_sphere(0.42, segs=14, rings=12)
    rig.add_part("chrono_core", core, "chest", m_turq, location=(0.0, 0.0, 1.68))
    # 3 Concentric Toothed Brass Armillary Clockwork Rings
    for ri, (rad, teeth, hb, rot_d) in enumerate([(0.72, 12, "chest", (12, 0, 90)), (1.02, 14, "halo", (35, 18, 25)), (1.28, 16, "halo", (-35, -18, 65))]):
        ring = bm_gear(rad, rad * 0.86, 0.10, teeth=teeth)
        rig.add_part(f"armillary_{ri}", ring, hb, m_brass, location=(0.0, 0.0, 1.68), rotation_deg=rot_d)
    # Sword-Shaped Clock Hands
    h1 = bm_blade(1.18, 0.22, 0.05)
    rig.add_part("clock_sword_minute", h1, "weapon", m_turq, location=(0.24, -0.68, 1.56), rotation_deg=(0, 44, 0))
    h2 = bm_blade(0.84, 0.18, 0.05)
    rig.add_part("clock_sword_hour", h2, "arm_L", m_brass, location=(0.22, 0.68, 1.56), rotation_deg=(0, -38, 0))
    return rig, rig.build_default_actions(), "#5ae8ff"


def build_torre_r07(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r07", archetype="biped")
    rig.define_bones(_boss_biped_bones())
    m_navy = mats.pbr("tr7_navy", "#324478", "#161e3c", metallic=0.14, roughness=0.66, sheen=0.4)
    m_gold = mats.pbr("tr7_gld", "#e0b648", "#684e18", metallic=0.64, roughness=0.30)
    m_star = mats.emissive("tr7_star", "#ffe87a", strength=5.4)

    robe = bm_lathe_profile([(0.44, 0.46, 0.12), (0.36, 0.38, 1.22), (0.34, 0.38, 2.08), (0.24, 0.28, 2.38)], segments=14)
    rig.add_part("oracle_robe", robe, "chest", m_navy, secondary_bone=("root", 0.45, "Z"))
    head = _bm_uv_sphere(0.24, segs=12, rings=10)
    rig.add_part("oracle_head", head, "head", m_navy, location=(0.04, 0.0, 2.58))
    blindfold = _bm_box(0.28, 0.34, 0.12)
    rig.add_part("golden_blindfold", blindfold, "head", m_gold, location=(0.12, 0.0, 2.60))
    # Floating Spinning Bronze Astrolabe & Glowing Stars Above Head
    astro = bm_gear(0.76, 0.60, 0.08, teeth=10)
    rig.add_part("astrolabe_ring", astro, "head", m_gold, location=(0.0, 0.0, 3.28), rotation_deg=(24, 0, 90))
    for si, (px, py, pz) in enumerate([(0.32, 0.28, 3.38), (-0.28, -0.32, 3.24), (0.0, 0.0, 3.28)]):
        st = _bm_uv_sphere(0.11 if si == 2 else 0.075, segs=8, rings=6)
        rig.add_part(f"star_{si}", st, "head", m_star, location=(px, py, pz))
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.44, 2.12), 0.14, 0.14), ((0.22, sy_sign * 0.68, 1.32), 0.12, 0.12)], segments=8)
        rig.add_part(f"{bname}_robe", arm, bname, m_navy)
    _add_leg_pair(rig, m_navy, m_gold, 0.18, 0.26)
    return rig, rig.build_default_actions(), "#ffe87a"


def build_torre_r08(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r08", archetype="avian")
    rig.define_bones({
        "root": ((0.0, 0.0, 1.15), (0.0, 0.0, 1.55), None),
        "chest": ((0.0, 0.0, 1.25), (0.28, 0.0, 2.12), "root"),
        "head": ((0.36, 0.0, 2.18), (0.88, 0.0, 2.48), "chest"),
        "jaw": ((0.64, 0.0, 2.28), (0.94, 0.0, 2.22), "head"),
        "wing_L": ((0.04, 0.36, 1.98), (-0.24, 1.62, 2.76), "chest"),
        "wing_R": ((0.04, -0.36, 1.98), (-0.24, -1.62, 2.76), "chest"),
        "leg_L": ((0.26, 0.32, 1.18), (0.36, 0.34, 0.12), "root"),
        "leg_R": ((-0.36, -0.30, 1.12), (-0.42, -0.32, 0.12), "root"),
        "tail_0": ((-0.48, 0.0, 1.24), (-1.42, 0.0, 1.58), "root"),
    })
    m_storm = mats.pbr("tr8_stm", "#3d6498", "#182844", metallic=0.25, roughness=0.40, sheen=0.4)
    m_gold = mats.pbr("tr8_beak", "#e8be4e", "#765418", metallic=0.60, roughness=0.30)
    m_bolt = mats.emissive("tr8_bolt", "#76f0ff", strength=5.4)

    body = bm_tapered_tube([((-0.52, 0.0, 1.18), 0.32, 0.30), ((0.0, 0.0, 1.44), 0.40, 0.36), ((0.34, 0.0, 1.98), 0.32, 0.28)], segments=14)
    rig.add_part("griffin_body", body, "chest", m_storm, subsurf=1, secondary_bone=("root", 0.35, "Z"))
    for i, pz in enumerate((2.16, 1.96, 1.74)):
        mane = bm_blade(0.46, 0.16, 0.05, curve_x=-0.12)
        rig.add_part(f"electric_mane_{i}", mane, "chest", m_bolt, location=(0.14 - i * 0.10, 0.0, pz), rotation_deg=(0, -48, 0))
    head = bm_tapered_tube([((0.36, 0.0, 2.18), 0.22, 0.20), ((0.72, 0.0, 2.38), 0.16, 0.15)], segments=10)
    rig.add_part("eagle_head", head, "head", m_storm)
    beak = bm_blade(0.38, 0.12, 0.09, curve_x=-0.12)
    rig.add_part("beak", beak, "head", m_gold, location=(0.74, 0.0, 2.34), rotation_deg=(0, 92, 0))
    for sy_sign, bname in [(1, "wing_L"), (-1, "wing_R")]:
        for fi in range(6):
            f = fi / 5.0
            feath = bm_blade(1.14 - f * 0.16, 0.26, 0.045, curve_x=-0.14)
            rig.add_part(f"storm_feath_{bname}_{fi}", feath, bname, m_bolt if fi >= 4 else m_storm, location=(-0.16 - f * 0.48, sy_sign * (0.42 + f * 0.98), 2.02 + f * 0.58), rotation_deg=(sy_sign * (42 - f * 18), -40, sy_sign * 48))
    tail = bm_tapered_tube([((-0.48, 0.0, 1.24), 0.10, 0.10), ((-1.38, 0.0, 1.56), 0.05, 0.05)], segments=8)
    rig.add_part("lightning_tail", tail, "tail_0", m_bolt)
    _add_leg_pair(rig, m_storm, m_gold, 0.18, 0.30)
    return rig, rig.build_default_actions(), "#76f0ff"


def build_torre_r09(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r09", archetype="floating")
    rig.define_bones(_boss_float_bones())
    m_gold = mats.pbr("tr9_gld", "#f0c858", "#765418", metallic=0.65, roughness=0.25)
    m_lum = mats.emissive("tr9_lum", "#fff09c", strength=5.6)

    bust = bm_lathe_profile([(0.24, 0.28, 1.28), (0.42, 0.48, 1.88), (0.28, 0.32, 2.34)], segments=12)
    rig.add_part("cherub_bust", bust, "chest", m_gold)
    head = _bm_uv_sphere(0.24, segs=12, rings=10)
    rig.add_part("cherub_head", head, "head", m_lum, location=(0.04, 0.0, 2.52))
    # Two Concentric Flaming Ophanim Wheels
    for ri, (rad, rot_d) in enumerate([(1.05, (28, 0, 90)), (1.32, (-28, 20, 90))]):
        wh = bm_gear(rad, rad * 0.84, 0.10, teeth=14)
        rig.add_part(f"ophanim_wheel_{ri}", wh, "halo", m_gold if ri == 0 else m_lum, location=(-0.12, 0.0, 1.86), rotation_deg=rot_d)
    # 4 Crossed X-Wings
    for sy_sign in (-1, 1):
        for sz_sign in (-1, 1):
            w = bm_blade(1.18, 0.34, 0.04, curve_x=-0.12)
            rig.add_part(f"x_wing_{sy_sign}_{sz_sign}", w, "arm_L" if sy_sign > 0 else "arm_R", m_lum, location=(-0.22, sy_sign * 0.42, 1.92), rotation_deg=(sy_sign * (36 if sz_sign > 0 else 112), -34, sy_sign * 48))
    return rig, rig.build_default_actions(), "#fff09c"


def build_torre_r10(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r10", archetype="biped")
    rig.define_bones(_boss_biped_bones())
    m_glass = mats.pbr("tr10_gls", "#323c5e", "#14182a", metallic=0.65, roughness=0.14, coat=0.6)
    m_rune = mats.emissive("tr10_rn", "#9a68ff", strength=5.6)

    torso = bm_lathe_profile([(0.28, 0.38, 1.18), (0.42, 0.56, 1.86), (0.46, 0.62, 2.28), (0.28, 0.34, 2.48)], segments=8)
    rig.add_part("mirror_torso", torso, "chest", m_glass, smooth=False)
    for si, (px, py, pz) in enumerate([(-0.18, 0.58, 2.38), (0.14, -0.58, 2.32), (0.0, 0.0, 2.86)]):
        sh = bm_crystal(0.56, 0.12, sides=4)
        rig.add_part(f"shard_{si}", sh, "head" if si == 2 else "chest", m_rune, location=(px, py, pz))
    head = _bm_uv_sphere(0.24, segs=8, rings=6)
    rig.add_part("mirror_head", head, "head", m_glass, location=(0.06, 0.0, 2.66), smooth=False)
    # Twin Runic Blades (left & right arms)
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.64, 2.16), 0.16, 0.16), ((0.24, sy_sign * 0.82, 1.22), 0.14, 0.14)], segments=8)
        rig.add_part(f"{bname}_glass", arm, bname, m_glass, smooth=False)
        blade = bm_blade(1.28, 0.20, 0.05)
        rig.add_part(f"twin_blade_{bname}", blade, "weapon" if bname == "arm_R" else bname, m_rune, location=(0.28, sy_sign * 0.84, 1.20), rotation_deg=(0, 68, 0))
    _add_leg_pair(rig, m_glass, m_rune, 0.20, 0.32)
    return rig, rig.build_default_actions(), "#9a68ff"


def build_torre_r11(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r11", archetype="floating")
    rig.define_bones(_boss_float_bones())
    m_alloy = mats.pbr("tr11_al", "#7688aa", "#2a344c", metallic=0.62, roughness=0.28)
    m_fire = mats.emissive("tr11_fire", "#ff7840", strength=5.2)
    m_ice = mats.emissive("tr11_ice", "#62d8ff", strength=5.2)
    m_volt = mats.emissive("tr11_volt", "#d4ff68", strength=5.2)

    body = bm_lathe_profile([(0.14, 0.16, 0.48), (0.36, 0.42, 1.38), (0.46, 0.54, 2.12), (0.28, 0.32, 2.42)], segments=12)
    rig.add_part("synth_mage", body, "chest", m_alloy, bevel=0.02)
    head = _bm_uv_sphere(0.24, segs=12, rings=10)
    rig.add_part("mage_head", head, "head", m_alloy, location=(0.06, 0.0, 2.64))
    # Prism Glass Crown
    for ci in range(5):
        ang = ci * 72.0
        rad = math.radians(ang)
        cr = bm_crystal(0.46, 0.075, sides=4)
        rig.add_part(f"prism_crown_{ci}", cr, "head", m_ice, location=(0.06 + math.cos(rad) * 0.18, math.sin(rad) * 0.18, 2.80))
    # 4 Slender Arms Channeling 3 Elemental Orbs
    for ai, (sy, pz, mat_e, bname) in enumerate([
        (0.88, 2.18, m_fire, "arm_L"), (0.76, 1.56, m_volt, "arm_L"),
        (-0.88, 2.18, m_ice, "arm_R"), (-0.76, 1.56, m_fire, "weapon"),
    ]):
        arm = bm_tapered_tube([((0.0, sy * 0.55, pz), 0.10, 0.10), ((0.46, sy, pz - 0.14), 0.08, 0.08)], segments=8)
        rig.add_part(f"synth_arm_{ai}", arm, bname, m_alloy)
        orb = _bm_uv_sphere(0.18, segs=10, rings=8)
        rig.add_part(f"element_orb_{ai}", orb, bname, mat_e, location=(0.56, sy, pz - 0.14))
    return rig, rig.build_default_actions(), "#62d8ff"


def build_torre_r12(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r12", archetype="floating")
    rig.define_bones(_boss_float_bones())
    m_basalt = mats.pbr("tr12_bas", "#485060", "#1a1e26", metallic=0.35, roughness=0.60, bump_strength=0.28)
    m_gold = mats.pbr("tr12_gld", "#d8aa48", "#624814", metallic=0.64, roughness=0.28)
    m_grav = mats.emissive("tr12_grav", "#58c8ff", strength=5.6)

    # Disconnected Floating Basalt + Gold Titan Segments Held by Antigravity Cores
    pelvis = _bm_box(0.56, 0.72, 0.42)
    rig.add_part("float_pelvis", pelvis, "root", m_basalt, location=(0.0, 0.0, 0.88), bevel=0.03)
    grav1 = _bm_uv_sphere(0.24, segs=10, rings=8)
    rig.add_part("grav_core_mid", grav1, "chest", m_grav, location=(0.0, 0.0, 1.38))
    chest = _bm_box(0.86, 1.12, 0.76)
    rig.add_part("float_chest", chest, "chest", m_basalt, location=(0.0, 0.0, 2.02), bevel=0.04)
    head = _bm_box(0.44, 0.48, 0.54)
    rig.add_part("float_head", head, "head", m_gold, location=(0.08, 0.0, 2.86), bevel=0.03)
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        sh = _bm_box(0.52, 0.56, 0.56)
        rig.add_part(f"float_pauldron_{bname}", sh, "chest", m_gold, location=(0.0, sy_sign * 1.06, 2.24), bevel=0.03)
        fist = _bm_box(0.56, 0.56, 0.68)
        rig.add_part(f"float_fist_{bname}", fist, "weapon" if bname == "arm_R" else bname, m_basalt, location=(0.24, sy_sign * 1.12, 1.18), bevel=0.04)
        orb = _bm_uv_sphere(0.18, segs=10, rings=8)
        rig.add_part(f"grav_joint_{bname}", orb, bname, m_grav, location=(0.12, sy_sign * 1.08, 1.72))
    return rig, rig.build_default_actions(), "#58c8ff"


def build_torre_r13(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r13", archetype="avian")
    rig.define_bones({
        "root": ((0.0, 0.0, 1.1), (0.0, 0.0, 1.5), None),
        "chest": ((0.0, 0.0, 1.25), (0.14, 0.0, 2.18), "root"),
        "head": ((0.24, 0.0, 2.26), (0.64, 0.0, 2.74), "chest"),
        "jaw": ((0.44, 0.0, 2.50), (0.72, 0.0, 2.44), "head"),
        "wing_L": ((0.0, 0.36, 1.98), (-0.28, 1.66, 2.74), "chest"),
        "wing_R": ((0.0, -0.36, 1.98), (-0.28, -1.66, 2.74), "chest"),
        "leg_L": ((0.22, 0.28, 1.18), (0.28, 0.30, 0.14), "root"),
        "leg_R": ((-0.26, -0.28, 1.18), (-0.30, -0.30, 0.14), "root"),
        "tail_0": ((-0.36, 0.0, 1.26), (-1.08, 0.0, 2.18), "root"),
    })
    m_gold = mats.pbr("tr13_gld", "#e8be4e", "#765418", metallic=0.65, roughness=0.22)
    m_plat = mats.pbr("tr13_plt", "#eef4ff", "#8898b8", metallic=0.60, roughness=0.22)
    m_sun = mats.emissive("tr13_sun", "#ffe27a", strength=5.4)
    m_moon = mats.emissive("tr13_moon", "#76e2ff", strength=5.4)

    body = bm_lathe_profile([(0.34, 0.44, 1.22), (0.48, 0.58, 1.88), (0.34, 0.42, 2.34)], segments=14)
    rig.add_part("sphinx_body", body, "chest", m_gold)
    # Sun Face (Front) + Moon Face (Elevated/Left)
    h_sun = _bm_uv_sphere(0.28, segs=12, rings=10)
    rig.add_part("sun_face", h_sun, "head", m_sun, location=(0.36, -0.14, 2.56))
    h_moon = _bm_uv_sphere(0.26, segs=12, rings=10)
    rig.add_part("moon_face", h_moon, "head", m_moon, location=(0.14, 0.24, 2.74))
    # Symmetrical Crystal Wing Fan
    for sy_sign, bname in [(1, "wing_L"), (-1, "wing_R")]:
        for fi in range(6):
            f = fi / 5.0
            feath = bm_blade(1.28 - f * 0.12, 0.26, 0.045)
            rig.add_part(f"paradox_wing_{bname}_{fi}", feath, bname, m_plat if fi % 2 else m_gold, location=(-0.18 - f * 0.46, sy_sign * (0.42 + f * 1.02), 2.02 + f * 0.60), rotation_deg=(sy_sign * (42 - f * 18), -40, sy_sign * 48))
    _add_leg_pair(rig, m_gold, m_plat, 0.20, 0.28)
    return rig, rig.build_default_actions(), "#ffe27a"


def build_torre_r14(mats: MaterialFactory):
    rig = CreatureRig("terro_boss_torre_r14", archetype="biped")
    rig.define_bones(_boss_biped_bones())
    m_crim = mats.pbr("tr14_crm", "#962838", "#3e1018", metallic=0.22, roughness=0.58, sheen=0.45)
    m_gold = mats.pbr("tr14_gld", "#ffd468", "#765418", metallic=0.65, roughness=0.26)
    m_throne = mats.pbr("tr14_thr", "#484e68", "#1a1e2e", metallic=0.55, roughness=0.38)
    m_lum = mats.emissive("tr14_lum", "#ffd468", strength=5.0)

    # Shattered Floating Royal Throne Frame behind King
    throne_back = bm_armor_plate(0.22, 1.38, 2.25, curve=0.14)
    rig.add_part("imperial_throne_back", throne_back, "chest", m_throne, location=(-0.54, 0.0, 2.12), bevel=0.03)
    torso = bm_lathe_profile([(0.34, 0.42, 1.16), (0.46, 0.56, 1.88), (0.48, 0.62, 2.28), (0.30, 0.36, 2.48)], segments=12)
    rig.add_part("regent_armor", torso, "chest", m_crim, bevel=0.02)
    helm = bm_lathe_profile([(0.24, 0.26, 2.44), (0.28, 0.30, 2.74), (0.16, 0.18, 2.98)], segments=12)
    rig.add_part("regent_helm", helm, "head", m_gold)
    for ci in range(5):
        ang = ci * 72.0
        sp = bm_crystal(0.38, 0.055, sides=4)
        rig.add_part(f"crown_point_{ci}", sp, "head", m_lum, location=(math.cos(math.radians(ang)) * 0.22, math.sin(math.radians(ang)) * 0.22, 2.94))
    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.66, 2.16), 0.18, 0.18), ((0.24, sy_sign * 0.84, 1.24), 0.16, 0.16)], segments=10)
        rig.add_part(f"{bname}_arm", arm, bname, m_crim)
    scepter = bm_tapered_tube([((0.28, -0.88, 0.24), 0.055, 0.055), ((0.44, -0.88, 2.76), 0.06, 0.06)], segments=8)
    rig.add_part("royal_scepter", scepter, "weapon", m_gold)
    gem = _bm_uv_sphere(0.18, segs=10, rings=8)
    rig.add_part("scepter_orb", gem, "weapon", m_lum, location=(0.44, -0.88, 2.88))
    _add_leg_pair(rig, m_throne, m_gold, 0.20, 0.32)
    return rig, rig.build_default_actions(), "#ffd468"


def build_torre_r15(mats: MaterialFactory):
    """SUPREME TORRE BOSS — Aurelion, Guardião do Ápice (6 Crystalline Wings, Double Armillary Halo, Colossal Sunlance)."""
    rig = CreatureRig("terro_boss_torre_r15", archetype="seraph")
    rig.define_bones({
        "root": ((0.0, 0.0, 1.15), (0.0, 0.0, 1.55), None),
        "chest": ((0.0, 0.0, 1.25), (0.06, 0.0, 2.48), "root"),
        "head": ((0.08, 0.0, 2.52), (0.14, 0.0, 3.16), "chest"),
        "arm_L": ((0.0, 0.82, 2.28), (0.24, 1.02, 1.24), "chest"),
        "arm_R": ((0.0, -0.82, 2.28), (0.24, -1.02, 1.24), "chest"),
        "weapon": ((0.24, -1.02, 1.24), (1.16, -1.02, 1.88), "arm_R"),
        "halo": ((-0.36, 0.0, 2.42), (-0.36, 0.0, 3.08), "chest"),
    })
    m_plat = mats.pbr("aur_plat", "#f4f7ff", "#8c9ec0", metallic=0.60, roughness=0.22, coat=0.45)
    m_gold = mats.pbr("aur_gold", "#ffe27a", "#8a621c", metallic=0.65, roughness=0.24)
    m_dia = mats.emissive("aur_diamond", "#6eeeff", strength=5.8)
    m_light = mats.emissive("aur_light", "#fff6ba", strength=5.2)

    torso = bm_lathe_profile([(0.34, 0.42, 0.72), (0.48, 0.62, 1.58), (0.64, 0.82, 2.34), (0.36, 0.46, 2.54)], segments=16)
    rig.add_part("seraph_plate", torso, "chest", m_plat, bevel=0.025)
    heart = _bm_uv_sphere(0.24, segs=12, rings=10)
    rig.add_part("diamond_heart", heart, "chest", m_dia, location=(0.56, 0.0, 2.02))
    ring_c = bm_gear(0.36, 0.24, 0.10, teeth=10)
    rig.add_part("chest_crest", ring_c, "chest", m_gold, location=(0.54, 0.0, 2.02), rotation_deg=(0, 0, 90))

    # Sacred Seraph Helmet & Double Golden Armillary Halo Behind Head
    helm = bm_lathe_profile([(0.24, 0.28, 2.50), (0.28, 0.32, 2.82), (0.14, 0.14, 3.16)], segments=12)
    rig.add_part("seraph_helm", helm, "head", m_gold)
    visor = _bm_box(0.12, 0.34, 0.06)
    rig.add_part("visor", visor, "head", m_dia, location=(0.26, 0.0, 2.80))
    for hi, (rad, teeth, rot_d) in enumerate([(1.06, 12, (16, 0, 90)), (1.42, 16, (-16, 22, 90))]):
        halo = bm_gear(rad, rad * 0.88, 0.09, teeth=teeth)
        rig.add_part(f"armillary_halo_{hi}", halo, "halo", m_gold if hi == 0 else m_light, location=(-0.38, 0.0, 2.74), rotation_deg=rot_d)

    # 6 Wings of Crystalline Light (3 tiers Left & 3 tiers Right)
    for sy_sign in (-1, 1):
        for tier, (pz, ang_z, sc, mat_w) in enumerate([(2.46, 48, 1.15, m_light), (1.98, 72, 1.0, m_dia), (1.48, 102, 0.84, m_gold)]):
            for fi in range(4):
                f = fi / 3.0
                feath = bm_blade(1.24 * sc, 0.44 * sc, 0.05, curve_x=-0.14)
                rig.add_part(
                    f"seraph_wing_{sy_sign}_t{tier}_f{fi}",
                    feath,
                    "halo",
                    mat_w,
                    location=(-0.36 - f * 0.34, sy_sign * (0.44 + f * 0.84 * sc), pz + f * 0.38),
                    rotation_deg=(sy_sign * (ang_z - 22), -28, sy_sign * 42),
                )

    for sy_sign, bname in [(1, "arm_L"), (-1, "arm_R")]:
        arm = bm_tapered_tube([((0.0, sy_sign * 0.78, 2.22), 0.20, 0.20), ((0.24, sy_sign * 0.98, 1.24), 0.18, 0.18)], segments=10)
        rig.add_part(f"{bname}_armor", arm, bname, m_plat)

    # Colossal Sunlance
    haft = bm_tapered_tube([((-0.44, -1.00, 0.56), 0.06, 0.06), ((0.96, -1.00, 1.78), 0.07, 0.07)], segments=8)
    rig.add_part("sunlance_shaft", haft, "weapon", m_gold)
    spear = bm_blade(1.12, 0.28, 0.07)
    rig.add_part("sunlance_tip", spear, "weapon", m_dia, location=(0.94, -1.00, 1.76), rotation_deg=(0, 50, 0))
    return rig, rig.build_default_actions(), "#6eeeff"


TORRE_REGISTRY = {
    "terro_boss_torre_r01": {"fn": build_torre_r01, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_torre_r02": {"fn": build_torre_r02, "cell": 128, "floating": True, "palette": 26},
    "terro_boss_torre_r03": {"fn": build_torre_r03, "cell": 128, "floating": True, "palette": 26},
    "terro_boss_torre_r04": {"fn": build_torre_r04, "cell": 128, "floating": True, "palette": 26},
    "terro_boss_torre_r05": {"fn": build_torre_r05, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_torre_r06": {"fn": build_torre_r06, "cell": 128, "floating": True, "palette": 26},
    "terro_boss_torre_r07": {"fn": build_torre_r07, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_torre_r08": {"fn": build_torre_r08, "cell": 128, "floating": True, "palette": 26},
    "terro_boss_torre_r09": {"fn": build_torre_r09, "cell": 128, "floating": True, "palette": 26},
    "terro_boss_torre_r10": {"fn": build_torre_r10, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_torre_r11": {"fn": build_torre_r11, "cell": 128, "floating": True, "palette": 26},
    "terro_boss_torre_r12": {"fn": build_torre_r12, "cell": 128, "floating": True, "palette": 26},
    "terro_boss_torre_r13": {"fn": build_torre_r13, "cell": 128, "floating": True, "palette": 26},
    "terro_boss_torre_r14": {"fn": build_torre_r14, "cell": 128, "floating": False, "palette": 26},
    "terro_boss_torre_r15": {"fn": build_torre_r15, "cell": 128, "floating": True, "palette": 26},
}
