"""Visual Bible, Curated Archetype Palettes, Contact Sheets & 45-Enemy Blueprint Generator.

Reads ONLY from references/hd2d_visual_vault/ and resources/enemies/*.tres (read-only),
and writes all analysis & design outputs strictly inside references/hd2d_visual_vault/.
Zero Godot production files are touched.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
REFS_DIR = ROOT / "references"
VAULT_DIR = REFS_DIR / "hd2d_visual_vault"
STUDY_LOCAL_DIR = VAULT_DIR / "study" / "local_ot"
STUDY_WEB_DIR = VAULT_DIR / "study" / "web"
OPEN_VFX_DIR = VAULT_DIR / "open_vfx"
SHEETS_DIR = VAULT_DIR / "contact_sheets"
CACHE_PATH = VAULT_DIR / "vault_cache.json"
LICENSES_PATH = VAULT_DIR / "open_vfx_licenses.json"
ENEMIES_DIR = ROOT / "resources" / "enemies"

VALID_VFX_PRESETS = (
    "fx_claw_rend",
    "fx_heavy_slam",
    "fx_arrow_volley",
    "fx_magma_breath",
    "fx_glacial_spikes",
    "fx_volt_chain",
    "fx_venom_spores",
    "fx_abyss_tidal",
    "fx_solar_nova",
    "fx_aether_beam",
    "fx_shadow_curse",
    "fx_sand_vortex",
    "fx_celestial_judgment",
    "fx_corrupted_rift",
)

ELEM_NAMES = {0: "PHYSICAL", 1: "FIRE", 2: "ICE", 3: "THUNDER"}

# 8 HD-2D Visual Archetypes with 20 curated ramp colors + Phase 1/2 emissive peaks
ARCHETYPES: dict[str, dict[str, Any]] = {
    "bio_cyan": {
        "label": "Fera Bioluminescente Ciano",
        "emissive_p1": "#4fe8ff",
        "emissive_p2": "#ff5478",
        "palette": [
            "#0b0e18", "#161d30", "#24304c", "#35486e", "#4d6796",
            "#1c3d4d", "#24647a", "#3096b5", "#4fe8ff", "#bafaff",
            "#464b5c", "#6c738a", "#98a1ba", "#c8d0e4", "#eff4ff",
            "#3a1828", "#7c2842", "#c83c5c", "#ff6884", "#ffd2dc",
        ],
    },
    "volcanic_behemoth": {
        "label": "Behemoth Vulcânico",
        "emissive_p1": "#ff7828",
        "emissive_p2": "#ff3222",
        "palette": [
            "#120b0c", "#261618", "#3f2222", "#5c322c", "#7d4536",
            "#332c2b", "#544844", "#7a6962", "#a69288", "#d4c2b6",
            "#7a1e10", "#b83214", "#e85418", "#ff8428", "#ffd466",
            "#4e3d28", "#886a42", "#c29c5c", "#e8cb86", "#fff2c2",
        ],
    },
    "abyss_aquatic": {
        "label": "Abissal Aquático",
        "emissive_p1": "#40f0c8",
        "emissive_p2": "#ff4f9a",
        "palette": [
            "#07121c", "#0f2436", "#183b54", "#245778", "#36789e",
            "#103634", "#1b5e56", "#2a9688", "#40f0c8", "#b4ffeb",
            "#2a3344", "#4b5972", "#7486a4", "#a5b7d2", "#dce8f6",
            "#4a1632", "#8e245c", "#d63b86", "#ff6eb4", "#ffd4ea",
        ],
    },
    "toxic_flora": {
        "label": "Flora Tóxica & Micélio",
        "emissive_p1": "#86ff66",
        "emissive_p2": "#d45cff",
        "palette": [
            "#0a140e", "#14291b", "#20442a", "#30663d", "#488e56",
            "#2b4c18", "#467a22", "#68b030", "#9ae848", "#d6ff9c",
            "#2d1c38", "#502c66", "#7e40a0", "#b664db", "#ebc4ff",
            "#4c3624", "#7a5838", "#ab7c4e", "#d6a874", "#f8dcb4",
        ],
    },
    "celestial_gold": {
        "label": "Guardião Dourado / Celestial",
        "emissive_p1": "#6eeeff",
        "emissive_p2": "#ffe87a",
        "palette": [
            "#18120c", "#342614", "#5c421c", "#8c6524", "#c49434",
            "#e8be4e", "#ffe27a", "#fff7c8", "#3a3d4c", "#6c7288",
            "#a4acc2", "#d8deee", "#f8faff", "#14385c", "#22649a",
            "#3ca4e0", "#6eeeff", "#ccfaff", "#8a2b2b", "#d94c3c",
        ],
    },
    "arcane_specter": {
        "label": "Espectro Arcano",
        "emissive_p1": "#76d8ff",
        "emissive_p2": "#e066ff",
        "palette": [
            "#0a0818", "#161230", "#282052", "#3e327a", "#5c4ca8",
            "#182e4e", "#244e7e", "#387cb8", "#62c0f6", "#bceeff",
            "#3c184c", "#682682", "#9c3ec0", "#d46cff", "#f6c8ff",
            "#3b3f52", "#686e88", "#9ca4be", "#cfd6eb", "#f4f7ff",
        ],
    },
    "magitek_automaton": {
        "label": "Autômato Magitek",
        "emissive_p1": "#4be0ff",
        "emissive_p2": "#ff3c38",
        "palette": [
            "#111218", "#242630", "#3e4250", "#5e6478", "#848ca2",
            "#382816", "#644622", "#986a32", "#c89448", "#f0c678",
            "#103a4e", "#1c6684", "#2ca2c8", "#4be0ff", "#b8f6ff",
            "#5a1214", "#9e1c20", "#de3234", "#ff685c", "#ffccc4",
        ],
    },
    "void_sovereign": {
        "label": "Soberano do Vazio & Abismo",
        "emissive_p1": "#ff3c9c",
        "emissive_p2": "#ff2848",
        "palette": [
            "#08050d", "#150c22", "#28163e", "#402262", "#5e348c",
            "#381028", "#6c1846", "#a82468", "#e83c92", "#ffa8d4",
            "#34303e", "#5a5468", "#888098", "#bab2ca", "#e8e2f2",
            "#5a0e18", "#9e1628", "#de283e", "#ff6474", "#ffd0d4",
        ],
    },
}


def compute_image_metrics(path: Path) -> dict[str, Any]:
    with Image.open(path) as im:
        rgb = np.asarray(im.convert("RGB"), dtype=np.float32)
    lum = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]
    mean_lum = float(np.mean(lum))
    p10 = float(np.percentile(lum, 10))
    p50 = float(np.percentile(lum, 50))
    p99 = float(np.percentile(lum, 99))
    contrast = p99 / max(p10, 4.0)
    # Extract 6 representative dominant colors via coarse k-bin quantization
    q = (rgb.reshape(-1, 3) // 24).astype(np.int32) * 24 + 12
    vals, counts = np.unique(q, axis=0, return_counts=True)
    order = np.argsort(-counts)[:6]
    dom_hex = ["#{:02x}{:02x}{:02x}".format(int(v[0]), int(v[1]), int(v[2])) for v in vals[order]]
    return {
        "file": path.name,
        "width": int(rgb.shape[1]),
        "height": int(rgb.shape[0]),
        "mean_lum": round(mean_lum, 1),
        "p10_dark": round(p10, 1),
        "p50_mid": round(p50, 1),
        "p99_emissive": round(p99, 1),
        "contrast_ratio": round(contrast, 2),
        "dominant_hex": dom_hex,
    }


def parse_enemy_tres(path: Path) -> dict[str, Any]:
    txt = path.read_text(encoding="utf-8")

    def g(key: str, default: str = "") -> str:
        m = re.search(rf"^{key}\s*=\s*(.+)$", txt, re.M)
        return m.group(1).strip().strip('"') if m else default

    w_m = re.search(r"^weaknesses\s*=\s*Array\[int\]\(\[([^\]]*)\]\)", txt, re.M)
    w_list = [int(x.strip()) for x in w_m.group(1).split(",") if x.strip().isdigit()] if w_m else [0]
    p2_m = re.search(r"^phase2_weaknesses\s*=\s*Array\[int\]\(\[([^\]]*)\]\)", txt, re.M)
    p2_list = [int(x.strip()) for x in p2_m.group(1).split(",") if x.strip().isdigit()] if p2_m else list(w_list)

    return {
        "id": g("id", path.stem),
        "nome": g("nome", path.stem),
        "boss_title": g("boss_title", ""),
        "is_boss": g("is_boss", "false").lower() == "true",
        "max_hp": int(g("max_hp", "150")),
        "ataque": int(g("ataque", "20")),
        "magia": int(g("magia", "15")),
        "defesa": int(g("defesa", "10")),
        "velocidade": int(g("velocidade", "15")),
        "max_shields": int(g("max_shields", "3")),
        "sprite_key": g("sprite_key", path.stem),
        "weaknesses": w_list,
        "phase2_weaknesses": p2_list,
        "exp_reward": int(g("exp_reward", "30")),
        "gold_reward": int(g("gold_reward", "25")),
    }


def infer_tier_and_archetype(e: dict[str, Any]) -> tuple[str, str, str, str]:
    """Return (tier, visual_archetype, target_resolution, habitat_region)."""
    eid = e["id"]
    sk = e["sprite_key"]
    nome_l = (e["nome"] + " " + e["boss_title"]).lower()

    if eid in ("terro_boss_fosso_r15", "terro_boss_torre_r15"):
        tier = "supreme_boss"
        res = "160x160"
    elif eid.startswith("terro_boss_"):
        tier = "regional_boss"
        res = "128x128"
    elif eid.startswith("arena_b"):
        tier = "colosseum_boss"
        res = "128x128"
    elif eid == "colosso_magitek":
        tier = "regional_boss"
        res = "128x128"
    else:
        tier = "common"
        res = "64x64"

    # Archetype selection based on thematic identity
    if eid == "terro_boss_fosso_r15":
        arch = "void_sovereign"
    elif eid == "terro_boss_torre_r15":
        arch = "celestial_gold"
    elif any(k in nome_l for k in ("micélio", "flora", "arbórea", "esporo", "serafim das flores")) or sk in ("arena_flora", "arena_spore"):
        arch = "toxic_flora"
    elif any(k in nome_l for k in ("fênix", "soltravi", "querubim", "alvorada", "dourado", "coroa", "arconte", "bibliotecário", "astrônomo", "bronze", "celest", "regente")) or sk in ("arena_phoenix", "terro_boss_torre_r01"):
        arch = "celestial_gold"
    elif any(k in nome_l for k in ("hidra", "tubarão", "leviathan", "eclusas", "antigravidade")) or sk == "arena_leviathan":
        arch = "abyss_aquatic"
    elif any(k in nome_l for k in ("fenda", "vigia", "prismático", "lobo")) or sk in ("terro_boss_fosso_r01", "lobo_magitek"):
        arch = "bio_cyan"
    elif any(k in nome_l for k in ("espectro", "mago", "doppelgänger", "sintético", "vazio", "cicatriz", "arauto")) or sk in ("espectro_eter", "mago_sombrio"):
        arch = "arcane_specter" if "torre" in eid or sk in ("espectro_eter", "mago_sombrio") else "void_sovereign"
    elif any(k in nome_l for k in ("colosso", "autômato", "ferro", "ferreiro", "thane", "escavador", "campeão", "soldado", "sentinela", "arqueiro", "cronometra")) or sk in ("colosso_magitek", "automato_bronze", "soldado_imperial", "arqueiro_imperial"):
        arch = "magitek_automaton"
    else:
        arch = "volcanic_behemoth"

    if eid.startswith("terro_boss_fosso_"):
        reg = f"O Fosso — Região {int(eid.split('_r')[-1])}"
    elif eid.startswith("terro_boss_torre_"):
        reg = f"A Torre — Região {int(eid.split('_r')[-1])}"
    elif eid.startswith("arena_b"):
        reg = "Coliseu dos Campeões"
    elif eid == "colosso_magitek":
        reg = "Ruínas Magitek"
    elif eid == "arena_spore":
        reg = "Coliseu / O Fosso (Bosque Fúngico)"
    else:
        reg = "Valenfort / Estrada do Crepúsculo / Ruínas"

    return tier, arch, res, reg


def make_attack(
    atk_id: str,
    nome: str,
    elem: int,
    scope: str,
    mult: float,
    hits: int,
    anim_state: str,
    vfx: str,
    sfx: str,
    telegraph: str = "",
    status: str = "NONE",
    weight: float = 1.0,
    phase: int = 0,
    desc: str = "",
) -> dict[str, Any]:
    assert vfx in VALID_VFX_PRESETS, f"Unknown VFX preset: {vfx}"
    return {
        "attack_id": atk_id,
        "nome": nome,
        "descricao": desc or f"{nome} ({ELEM_NAMES.get(elem, 'PHYSICAL')}, {scope}).",
        "element": elem,
        "target_scope": scope,
        "power_multiplier": mult,
        "hit_count": hits,
        "anim_state": anim_state,
        "vfx_preset_id": vfx,
        "sfx_id": sfx,
        "is_telegraphed": bool(telegraph),
        "telegraph_text": telegraph,
        "status_effect": status,
        "weight": weight,
        "phase_requirement": phase,
    }


def build_signature_attacks(e: dict[str, Any], tier: str, arch: str) -> list[dict[str, Any]]:
    eid = e["id"]
    nome = e["nome"]
    p_elem = e["weaknesses"][0] if e["weaknesses"] else 0

    if eid == "lobo_magitek":
        return [
            make_attack("lobo_mordida", "Mordida Voltaica", 3, "SINGLE_ALLY", 1.15, 1, "attack_phys", "fx_claw_rend", "hit_normal", desc="Salto com presas energizadas causando corte elétrico."),
            make_attack("lobo_descarga", "Uivo de Sobrecarga", 3, "ALL_ALLIES", 0.78, 1, "attack_magic", "fx_volt_chain", "magic_thunder", desc="Descarrega faíscas ciano em cadeia contra toda a party."),
        ]
    if eid == "soldado_imperial":
        return [
            make_attack("sol_talho", "Talho de Alabarda", 0, "SINGLE_ALLY", 1.12, 1, "attack_phys", "fx_claw_rend", "hit_normal", desc="Corte disciplinado de infantaria imperial."),
            make_attack("sol_postura", "Impacto de Escudo", 0, "SINGLE_ALLY", 1.05, 1, "attack_phys", "fx_heavy_slam", "hit_weakness", status="DEF_DOWN", desc="Golpe contundente que abala a defesa do alvo."),
        ]
    if eid == "sentinela_magitek":
        return [
            make_attack("sent_lanca", "Estocada Rúnica", 0, "SINGLE_ALLY", 1.22, 1, "attack_phys", "fx_heavy_slam", "hit_normal", desc="Investida blindada com alabarda pesada."),
            make_attack("sent_pulso", "Pulso de Contenção", 3, "SINGLE_ALLY", 1.15, 1, "attack_magic", "fx_aether_beam", "magic_thunder", status="ATK_DOWN", desc="Dispara feixe de éter que reduz a força do alvo."),
        ]
    if eid == "arqueiro_imperial":
        return [
            make_attack("arq_tiro", "Disparo Perfurante", 0, "SINGLE_ALLY", 1.18, 1, "attack_phys", "fx_arrow_volley", "hit_normal", desc="Flecha veloz mirando pontos vitais."),
            make_attack("arq_chuva", "Saraivada Imperial", 0, "ALL_ALLIES", 0.72, 2, "attack_phys", "fx_arrow_volley", "hit_weakness", desc="Lança duas ondas de flechas sobre todo o grupo."),
        ]
    if eid == "mago_sombrio":
        return [
            make_attack("mago_brasas", "Chama da Bruma", 1, "SINGLE_ALLY", 1.20, 1, "attack_magic", "fx_magma_breath", "magic_fire", status="BURN", desc="Projétil ígneo envolto em névoa sombria."),
            make_attack("mago_geada", "Lança Glacial", 2, "SINGLE_ALLY", 1.20, 1, "attack_magic", "fx_glacial_spikes", "magic_ice", desc="Estacas de gelo emergem sob o herói."),
            make_attack("mago_maldicao", "Selo da Penumbra", 2, "ALL_ALLIES", 0.80, 1, "attack_magic", "fx_shadow_curse", "magic_buff", status="MP_DRAIN", desc="Invoca runas roxas que drenam 4 MP do grupo."),
        ]
    if eid == "automato_bronze":
        return [
            make_attack("auto_martelo", "Esmagamento Hidráulico", 0, "SINGLE_ALLY", 1.28, 1, "attack_phys", "fx_heavy_slam", "hit_normal", desc="Golpe sísmico de pistão que racha o solo."),
            make_attack("auto_vapor", "Descarga de Vapor Ígneo", 1, "ALL_ALLIES", 0.82, 1, "attack_magic", "fx_magma_breath", "magic_fire", desc="Libera jato térmico pressurizado em área."),
        ]
    if eid == "espectro_eter":
        return [
            make_attack("esp_sifao", "Sifão de Éter", 3, "ALL_ALLIES", 0.78, 1, "attack_magic", "fx_aether_beam", "magic_thunder", status="MP_DRAIN", desc="Drena energia mágica de todos os heróis."),
            make_attack("esp_toque", "Maldicão Translúcida", 2, "SINGLE_ALLY", 1.15, 1, "attack_magic", "fx_shadow_curse", "magic_ice", desc="Toque espectral congelante que ignora parte da guarda."),
        ]
    if eid == "arena_spore":
        return [
            make_attack("spore_nuvem", "Nuvem de Esporos", 2, "ALL_ALLIES", 0.78, 1, "attack_magic", "fx_venom_spores", "magic_buff", status="POISON", desc="Espalha micélio tóxico sobre a party."),
            make_attack("spore_chicote", "Raiz Ácida", 0, "SINGLE_ALLY", 1.12, 1, "attack_phys", "fx_claw_rend", "hit_normal", desc="Chicotada biológica com seiva corrosiva."),
        ]

    # Bosses (4 signature attacks each: 1 physical signature, 1 elemental AoE, 1 utility/debuff, 1 telegraphed ultimate)
    arch_map = {
        "volcanic_behemoth": ("fx_heavy_slam", "fx_magma_breath", "fx_claw_rend", "fx_magma_breath", 1, "magic_fire", "BURN"),
        "toxic_flora": ("fx_claw_rend", "fx_venom_spores", "fx_shadow_curse", "fx_venom_spores", 2, "magic_buff", "POISON"),
        "abyss_aquatic": ("fx_claw_rend", "fx_abyss_tidal", "fx_glacial_spikes", "fx_abyss_tidal", 2, "magic_ice", "ATK_DOWN"),
        "bio_cyan": ("fx_claw_rend", "fx_volt_chain", "fx_aether_beam", "fx_corrupted_rift", 3, "magic_thunder", "DEF_DOWN"),
        "celestial_gold": ("fx_heavy_slam", "fx_solar_nova", "fx_celestial_judgment", "fx_celestial_judgment", 1, "phoenix_cry", "REGEN"),
        "arcane_specter": ("fx_aether_beam", "fx_glacial_spikes", "fx_shadow_curse", "fx_celestial_judgment", 3, "magic_meteor", "MP_DRAIN"),
        "magitek_automaton": ("fx_heavy_slam", "fx_aether_beam", "fx_magma_breath", "fx_aether_beam", 3, "boss_ultimate", "DEF_DOWN"),
        "void_sovereign": ("fx_claw_rend", "fx_shadow_curse", "fx_corrupted_rift", "fx_corrupted_rift", 1, "boss_ultimate", "BURN"),
    }
    vfx_phys, vfx_aoe, vfx_tech, vfx_ult, elem_a, sfx_m, st_eff = arch_map.get(
        arch, ("fx_heavy_slam", "fx_aether_beam", "fx_shadow_curse", "fx_corrupted_rift", 3, "boss_ultimate", "NONE")
    )

    if eid == "arena_b4_sandlion":
        vfx_aoe = "fx_sand_vortex"
        vfx_ult = "fx_sand_vortex"

    short_title = nome.split(",")[0].strip()
    is_supreme = (tier == "supreme_boss")
    ult_mult = 1.95 if is_supreme else 1.72

    return [
        make_attack(
            f"{eid}_atk1",
            f"Golpe Soberano de {short_title}",
            0,
            "SINGLE_ALLY",
            1.28,
            1,
            "attack_phys",
            vfx_phys,
            "hit_normal",
            weight=1.4,
            desc=f"Investida física devastadora de {nome} contra um herói.",
        ),
        make_attack(
            f"{eid}_atk2",
            f"Maré Elemental — {short_title}",
            elem_a,
            "ALL_ALLIES",
            0.94,
            1,
            "attack_magic",
            vfx_aoe,
            sfx_m,
            status=st_eff,
            weight=1.2,
            desc=f"Técnica em área que atinge toda a party com impacto elemental ({st_eff}).",
        ),
        make_attack(
            f"{eid}_atk3",
            f"Ruptura Tática de {short_title}",
            p_elem,
            "SINGLE_ALLY",
            1.35,
            2,
            "attack_magic",
            vfx_tech,
            "hit_weakness",
            status="DEF_DOWN",
            weight=1.0,
            phase=1,
            desc=f"Sequência dupla focada para quebrar a guarda do alvo.",
        ),
        make_attack(
            f"{eid}_ult",
            f"Juízo Final: {short_title}",
            elem_a,
            "ALL_ALLIES",
            ult_mult,
            1,
            "attack_magic",
            vfx_ult,
            "boss_ultimate",
            telegraph=f"⚠ {nome.upper()} PREPARA SEU GOLPE SUPREMO — QUEBRE OS ESCUDOS! ⚠",
            weight=1.0,
            phase=0,
            desc=f"Golpe supremo telegrafado de {nome}. Interrompível via BREAK!",
        ),
    ]


def build_contact_grid(items: list[tuple[str, Path]], out_path: Path, title: str, cols: int = 3, cell_w: int = 380, cell_h: int = 230) -> None:
    if not items:
        im = Image.new("RGB", (640, 180), (18, 20, 28))
        d = ImageDraw.Draw(im)
        d.text((24, 70), f"{title} — (0 images available)", fill=(235, 228, 210))
        im.save(out_path)
        return

    rows = max(1, (len(items) + cols - 1) // cols)
    pad = 16
    hdr_h = 46
    w = pad + cols * (cell_w + pad)
    h = hdr_h + pad + rows * (cell_h + pad)
    canvas = Image.new("RGB", (w, h), (16, 18, 26))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    draw.text((pad, 14), f"{title} ({len(items)} items)", fill=(245, 208, 97), font=font)

    for idx, (caption, img_path) in enumerate(items):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * (cell_w + pad)
        y0 = hdr_h + pad + r * (cell_h + pad)
        draw.rectangle([x0, y0, x0 + cell_w, y0 + cell_h], fill=(24, 27, 38), outline=(140, 134, 118))
        try:
            with Image.open(img_path) as im:
                src = im.convert("RGBA")
                max_iw = cell_w - 12
                max_ih = cell_h - 34
                scale = min(max_iw / max(src.width, 1), max_ih / max(src.height, 1))
                nw = max(1, int(src.width * scale))
                nh = max(1, int(src.height * scale))
                resample = Image.NEAREST if (src.width <= 256 and src.height <= 256) else Image.LANCZOS
                resized = src.resize((nw, nh), resample)
                px = x0 + (cell_w - nw) // 2
                py = y0 + 6 + (max_ih - nh) // 2
                bg_tile = Image.new("RGBA", (nw, nh), (20, 22, 32, 255))
                bg_tile.alpha_composite(resized)
                canvas.paste(bg_tile.convert("RGB"), (px, py))
        except Exception:
            draw.text((x0 + 12, y0 + 24), "Failed load", fill=(255, 110, 110), font=font)
        draw.text((x0 + 8, y0 + cell_h - 20), caption[:56], fill=(242, 238, 226), font=font)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG")


def main() -> int:
    SHEETS_DIR.mkdir(parents=True, exist_ok=True)
    cache = json.loads(CACHE_PATH.read_text(encoding="utf-8")) if CACHE_PATH.exists() else {}
    oga_list = json.loads(LICENSES_PATH.read_text(encoding="utf-8")) if LICENSES_PATH.exists() else []

    study_imgs = sorted(list(STUDY_LOCAL_DIR.glob("*.png")) + list(STUDY_WEB_DIR.glob("*.png")))
    metrics_list = [compute_image_metrics(p) for p in study_imgs]

    avg_lum = round(sum(m["mean_lum"] for m in metrics_list) / max(len(metrics_list), 1), 1)
    avg_p10 = round(sum(m["p10_dark"] for m in metrics_list) / max(len(metrics_list), 1), 1)
    avg_p99 = round(sum(m["p99_emissive"] for m in metrics_list) / max(len(metrics_list), 1), 1)
    avg_ctr = round(sum(m["contrast_ratio"] for m in metrics_list) / max(len(metrics_list), 1), 2)

    # 1. Generate VISUAL_BIBLE.md
    vb_lines = [
        "# VISUAL BIBLE & HD-2D VFX SPECIFICATION — DARK WORLD HD-2D",
        "",
        f"**Imagens de Estudo Analisadas:** {len(metrics_list)} (`references/hd2d_visual_vault/study/`)",
        f"**Luminância Média Global:** `{avg_lum}` | **Sombra Piso (P10):** `{avg_p10}` | **Pico Emissivo (P99):** `{avg_p99}` | **Razão de Contraste Média:** `{avg_ctr}x`",
        "",
        "## 1. Métricas de Iluminação & Contraste Claro/Escuro (Extraídas do Cofre)",
        "",
        "| Amostra | Dimensão | Luminância Média | Sombra (P10) | Pico Emissivo (P99) | Contraste P99/P10 |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for m in metrics_list[:20]:
        vb_lines.append(
            f"| `{m['file']}` | {m['width']}x{m['height']} | {m['mean_lum']} | {m['p10_dark']} | {m['p99_emissive']} | {m['contrast_ratio']}x |"
        )
    vb_lines.extend([
        "",
        "## 2. Proporções de Escala Chefe vs. Herói",
        "- **Heróis (`64x64`, `pixel_size = 0.031`):** altura aparente `~1.98m`.",
        "- **Inimigos Comuns (`64x64`, `pixel_size = 0.034..0.035`):** altura `~2.18m..2.24m` (`1.1x` herói).",
        "- **Chefes Regionais / Coliseu (`128x128`, `boss_scale_multiplier = 2.6..2.8`):** altura `~4.29m..4.62m` (`2.2x–2.35x` herói).",
        "- **Chefes Supremos (`160x160`, `boss_scale_multiplier = 3.1`):** silhueta imponente (`~5.1m+`, `2.6x` herói) com aura de carga carmesim/dourada.",
        "",
        "## 3. Arquétipos Visuais & Paletas Curadas (18–20 Cores + Emissão Fase 1 / Fase 2)",
        "",
    ])
    for ak, aval in ARCHETYPES.items():
        vb_lines.append(f"### `{ak}` — {aval['label']}")
        vb_lines.append(f"- **Emissivo Fase 1:** `{aval['emissive_p1']}` | **Emissivo Fase 2:** `{aval['emissive_p2']}`")
        vb_lines.append(f"- **Paleta Hex (20 cores):** `{'`, `'.join(aval['palette'])}`")
        vb_lines.append("")

    vb_lines.extend([
        "## 4. Arquitetura Padrão de VFX HD-2D em 4 Camadas (`EnemyVFXLibrary`)",
        "1. **Camada 1 — Telegraph / Carga:** Decal circular emissivo no chão sob o(s) alvo(s) + clarão branco/colorido no atacante (`windup`, linha 2) + som de aviso.",
        "2. **Camada 2 — Projétil / Golpe Flipbook:** Quadro pixel art (`64x64`–`128x128`, `TEXTURE_FILTER_NEAREST`, shader aditivo/cutout sem anti-aliasing) avançando para o alvo.",
        "3. **Camada 3 — Impacto:** Flash no herói + `GPUParticles3D` escalonado pelo preset Ultra/Leve (`F1`) + `OmniLight3D` curta refletindo nos ladrilhos/poças.",
        "4. **Camada 4 — Pós-Efeito:** Camera trauma proporcional ao multiplicador + hit-stop seguro (`get_tree().create_timer(..., true, false, true)`) + fumaça/brasas residuais.",
        "",
    ])
    (VAULT_DIR / "VISUAL_BIBLE.md").write_text("\n".join(vb_lines), encoding="utf-8")

    # 2. Generate enemy_blueprints.json for ALL 45 EnemyData .tres
    blueprints: list[dict[str, Any]] = []
    for p in sorted(ENEMIES_DIR.glob("*.tres")):
        e = parse_enemy_tres(p)
        tier, arch, res, habitat = infer_tier_and_archetype(e)
        arch_spec = ARCHETYPES[arch]
        attacks = build_signature_attacks(e, tier, arch)
        blueprints.append({
            "enemy_id": e["id"],
            "nome": e["nome"],
            "tier": tier,
            "habitat_region": habitat,
            "visual_archetype": arch,
            "target_resolution": res,
            "curated_palette_hex": arch_spec["palette"],
            "emissive_hex_phase1": arch_spec["emissive_p1"],
            "emissive_hex_phase2": arch_spec["emissive_p2"],
            "animation_contract": {
                "grid": "7x4",
                "states": [
                    {"row": 0, "name": "idle", "frame_count": 4, "fps": 6},
                    {"row": 1, "name": "move", "frame_count": 4, "fps": 8},
                    {"row": 2, "name": "windup", "frame_count": 4, "fps": 7},
                    {"row": 3, "name": "attack_phys", "frame_count": 4, "fps": 10},
                    {"row": 4, "name": "attack_magic", "frame_count": 4, "fps": 9},
                    {"row": 5, "name": "hit", "frame_count": 4, "fps": 8},
                    {"row": 6, "name": "death", "frame_count": 4, "fps": 6},
                ],
            },
            "signature_attacks": attacks,
        })

    (VAULT_DIR / "enemy_blueprints.json").write_text(
        json.dumps(
            {
                "total_enemies": len(blueprints),
                "vfx_presets": list(VALID_VFX_PRESETS),
                "blueprints": blueprints,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    # 3. Render 3 Contact Sheets
    web_items = []
    for img_p in sorted(STUDY_WEB_DIR.glob("*.png")):
        web_items.append((img_p.stem, img_p))
    local_items = [(img_p.stem, img_p) for img_p in sorted(STUDY_LOCAL_DIR.glob("*.png"))]

    oga_monster_items: list[tuple[str, Path]] = []
    for rec in oga_list:
        cat_t = str(rec.get("category_tag", "")).lower()
        t_l = str(rec.get("title", "")).lower()
        if "monster" in cat_t or "golem" in t_l or "dragon" in t_l or "wolf" in t_l:
            for rel in rec.get("local_files", [])[:1]:
                fp = VAULT_DIR / rel
                if fp.exists():
                    oga_monster_items.append((f"[{rec['license']}] {rec['title'][:34]}", fp))

    ot_combat_stems = ("bundle_4", "steam_ot2_04", "ot2_1", "ot2_5", "ot_2", "ot_5", "bundle_5", "bundle_6")
    ot_monsters = [it for it in (web_items + local_items) if any(s in it[0].lower() for s in ot_combat_stems)]
    monster_items = (ot_monsters + oga_monster_items)[:9]
    build_contact_grid(monster_items, SHEETS_DIR / "vault_monsters_grid.png", "HD-2D Vault - Monster & Boss Combat Study", cols=3)

    lighting_items = [it for it in (local_items + web_items) if "bundle_1" in it[0] or "bundle_2" in it[0] or "bundle_3" in it[0] or "ot2_" in it[0] or "ot_" in it[0] or "steam_ot2_04" in it[0]][:9]
    build_contact_grid(lighting_items, SHEETS_DIR / "vault_lighting_grid.png", "HD-2D Vault - Chiaroscuro, Rim Glow & Spell Contrast", cols=3)

    oga_items: list[tuple[str, Path]] = []
    for rec in oga_list:
        for rel in rec.get("local_files", [])[:1]:
            fp = VAULT_DIR / rel
            if fp.exists():
                oga_items.append((f"[{rec['license']}] {rec['title'][:36]}", fp))
    build_contact_grid(oga_items[:12], SHEETS_DIR / "vault_open_vfx_grid.png", "Open-License VFX & Sprites (CC0 / OGA-BY / CC-BY)", cols=3, cell_w=380, cell_h=240)

    # 4. Write CONTACT_SHEET_INDEX.md
    blocked_urls = cache.get("blocked_urls", [])
    idx_lines = [
        "# CONTACT SHEET INDEX — HD-2D VISUAL VAULT",
        "",
        "1. `contact_sheets/vault_monsters_grid.png` — Estudo de silhuetas, escala chefe vs herói e composição de combate.",
        "2. `contact_sheets/vault_lighting_grid.png` — Estudo de iluminação chiaroscuro, sombras P10 e picos emissivos P99.",
        "3. `contact_sheets/vault_open_vfx_grid.png` — Catálogo de packs de licença aberta verificada (`open_vfx_licenses.json`).",
        "",
        "## Resumo de Fontes Coletadas",
        f"- **Local OT1/OT2 Deduplicadas (`study/local_ot/`):** {len(list(STUDY_LOCAL_DIR.glob('*.png')))} PNGs",
        f"- **Web Editoriais (`study/web/`):** {len(list(STUDY_WEB_DIR.glob('*.png')))} PNGs (`>= 800px`)",
        f"- **OpenGameArt Verificados (`open_vfx/`):** {len(oga_list)} packs com licença aberta (`CC0`/`OGA-BY`/`CC-BY`)",
        "",
        "## URLs Bloqueadas por Anti-Bot / Cloudflare (Não Contornadas)",
    ]
    if blocked_urls:
        for bu in blocked_urls:
            idx_lines.append(f"- `{bu}` — bloqueada por verificação anti-bot (`just a moment` / Cloudflare); ignorada imediatamente conforme diretriz.")
    else:
        idx_lines.append("- Nenhuma.")

    idx_lines.extend(["", "## Licenças OpenGameArt Verificadas (`open_vfx_licenses.json`)", ""])
    for rec in oga_list:
        idx_lines.append(f"- **{rec['title']}** — `{rec['license']}` por *{rec['author']}* ({rec['url']})")

    (VAULT_DIR / "CONTACT_SHEET_INDEX.md").write_text("\n".join(idx_lines), encoding="utf-8")
    print(f"[ANALYZER] VISUAL_BIBLE.md, enemy_blueprints.json ({len(blueprints)} enemies) & 3 contact sheets generated cleanly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
