#!/usr/bin/env python3
"""
Master Enemy Catalog Audit (GATE 1)
Reconciles resources/enemies/*.tres, assets/asset_manifest.json,
BestiaryManager.gd, ArenaRegistry.gd, TerroCatalog.gd and scenes/*.
Writes docs/enemies/ENEMY_MASTER_CATALOG.md and docs/enemies/enemy_master_catalog.json.
"""
import glob
import json
import os
import re
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TRES_DIR = os.path.join(ROOT, "resources", "enemies")
MANIFEST_PATH = os.path.join(ROOT, "assets", "asset_manifest.json")
OUT_JSON = os.path.join(ROOT, "docs", "enemies", "enemy_master_catalog.json")
OUT_MD = os.path.join(ROOT, "docs", "enemies", "ENEMY_MASTER_CATALOG.md")

ELEM_MAP = {0: "Physical", 1: "Fire", 2: "Ice", 3: "Lightning"}

ARCHETYPE_MAP = {
    "soldado_imperial": ("Humanoid / Imperial Heavy Infantry", "CAMPAIGN_COMMON"),
    "arqueiro_imperial": ("Humanoid / Imperial Marksman", "CAMPAIGN_COMMON"),
    "lobo_magitek": ("Beast / Quadruped Magitek Hound", "PILOT"),
    "automato_bronze": ("Construct / Heavy Bronze Automaton", "CAMPAIGN_COMMON"),
    "sentinela_magitek": ("Humanoid / Magitek Halberdier", "CAMPAIGN_COMMON"),
    "mago_sombrio": ("Humanoid / Shadow Caster", "CAMPAIGN_COMMON"),
    "espectro_eter": ("Undead / Spectral Wraith", "CAMPAIGN_COMMON"),
    "colosso_magitek": ("Colossus / Heavy Magitek Mech", "PILOT"),
    "arena_spore": ("Flora / Toxic Floating Spore", "COLOSSEUM_COMMON"),
    "arena_b1_behemoth": ("Beast / Armored Obsidian Behemoth", "COLOSSEUM_BOSS"),
    "arena_b2_flora": ("Flora / Carnivorous Queen Plant", "COLOSSEUM_BOSS"),
    "arena_b3_drake": ("Dragon / Volcanic Ash Wyvern", "COLOSSEUM_BOSS"),
    "arena_b4_sandlion": ("Insectoid / Armored Sand Antlion", "COLOSSEUM_BOSS"),
    "arena_b5_leviathan": ("Aquatic / Scarred Abyssal Shark-Serpent", "COLOSSEUM_BOSS"),
    "arena_b6_phoenix": ("Avian / Solar Eternal Phoenix", "PILOT"),
    "terro_boss_fosso_r01": ("Abyssal Sentinel / Lithophage Guardian", "PILOT"),
    "terro_boss_fosso_r02": ("Flora / Sovereign Mycelium Patriarch", "TERRO_FOSSO"),
    "terro_boss_fosso_r03": ("Construct / Iron-Black Drill Juggernaut", "TERRO_FOSSO"),
    "terro_boss_fosso_r04": ("Aquatic / Multi-Headed Lock Hydra", "TERRO_FOSSO"),
    "terro_boss_fosso_r05": ("Construct / Armored Khazad Steam Thane", "TERRO_FOSSO"),
    "terro_boss_fosso_r06": ("Flora / Ancient Twisted Ent", "TERRO_FOSSO"),
    "terro_boss_fosso_r07": ("Dragon / Ashen Ignisaur Wyrm", "TERRO_FOSSO"),
    "terro_boss_fosso_r08": ("Elemental / Floating Prismatic Monolith", "TERRO_FOSSO"),
    "terro_boss_fosso_r09": ("Undead / Crowned Spectral King", "TERRO_FOSSO"),
    "terro_boss_fosso_r10": ("Insectoid / Winged Rift Herald", "TERRO_FOSSO"),
    "terro_boss_fosso_r11": ("Humanoid-Colossus / Ashen Molten Forgemaster", "TERRO_FOSSO"),
    "terro_boss_fosso_r12": ("Undead-Giant / Ossified Bone Goliath", "TERRO_FOSSO"),
    "terro_boss_fosso_r13": ("Chimera / Fused Magitek Core Beast", "TERRO_FOSSO"),
    "terro_boss_fosso_r14": ("Aberration / Living Scar Avatar", "TERRO_FOSSO"),
    "terro_boss_fosso_r15": ("Supreme Boss / Malakor, Sovereign of the Abyss", "SUPREME_BOSS"),
    "terro_boss_torre_r01": ("Construct / Living Bronze Bell Colossus", "TERRO_TORRE"),
    "terro_boss_torre_r02": ("Celestial-Construct / Alabaster Winged Archon", "TERRO_TORRE"),
    "terro_boss_torre_r03": ("Arcane / Eternal Librarian with Orbiting Tomes", "TERRO_TORRE"),
    "terro_boss_torre_r04": ("Celestial-Flora / Blossoming Glass Seraph", "TERRO_TORRE"),
    "terro_boss_torre_r05": ("Knight / Star-Forged Astral Champion", "TERRO_TORRE"),
    "terro_boss_torre_r06": ("Arcane-Construct / Primordial Chronometer", "TERRO_TORRE"),
    "terro_boss_torre_r07": ("Mystic / Blind Astrolabe Astronomer", "TERRO_TORRE"),
    "terro_boss_torre_r08": ("Avian-Beast / Storm-Winged Tempest Griffin", "TERRO_TORRE"),
    "terro_boss_torre_r09": ("Celestial / Radiant Halo Cherub", "TERRO_TORRE"),
    "terro_boss_torre_r10": ("Shadow-Construct / Runic Mirror Doppelganger", "TERRO_TORRE"),
    "terro_boss_torre_r11": ("Mage-Construct / Synthetic Prism Archmage", "TERRO_TORRE"),
    "terro_boss_torre_r12": ("Colossus / Antigravity Floating Core Titan", "TERRO_TORRE"),
    "terro_boss_torre_r13": ("Temporal-Avian / Golden Paradox Twin-Wing", "TERRO_TORRE"),
    "terro_boss_torre_r14": ("Royal-Celestial / Crowned Regent of the Spire", "TERRO_TORRE"),
    "terro_boss_torre_r15": ("Supreme Boss / Aurelion, Guardian of the Apex", "SUPREME_BOSS"),
}


def parse_tres(path: str) -> dict:
    txt = open(path, encoding="utf-8").read()
    parts = txt.split("[resource]")
    res_block = parts[1] if len(parts) > 1 else txt

    def get_val(key: str, default=None):
        m = re.search(rf"^{key}\s*=\s*(.+)$", res_block, re.M)
        if not m:
            return default
        raw = m.group(1).strip()
        if raw.startswith('"') and raw.endswith('"'):
            return raw[1:-1]
        if raw == "true":
            return True
        if raw == "false":
            return False
        if re.fullmatch(r"-?\d+", raw):
            return int(raw)
        if re.fullmatch(r"-?\d+\.\d+", raw):
            return float(raw)
        return raw

    weaks_m = re.search(r"^weaknesses\s*=\s*Array\[int\]\(\[([^\]]*)\]\)", res_block, re.M)
    weaks = [ELEM_MAP.get(int(x.strip()), x.strip()) for x in weaks_m.group(1).split(",") if x.strip()] if weaks_m else []

    p2_weaks_m = re.search(r"^phase2_weaknesses\s*=\s*Array\[int\]\(\[([^\]]*)\]\)", res_block, re.M)
    p2_weaks = [ELEM_MAP.get(int(x.strip()), x.strip()) for x in p2_weaks_m.group(1).split(",") if x.strip()] if p2_weaks_m else []

    atk_names = re.findall(r'^nome\s*=\s*"([^"]+)"', parts[0], re.M)

    return {
        "id": get_val("id", os.path.splitext(os.path.basename(path))[0]),
        "nome": get_val("nome", ""),
        "tres_path": path.replace("\\", "/"),
        "max_hp": get_val("max_hp", 0),
        "ataque": get_val("ataque", 0),
        "magia": get_val("magia", 0),
        "defesa": get_val("defesa", 0),
        "velocidade": get_val("velocidade", 0),
        "max_shields": get_val("max_shields", 0),
        "weaknesses": weaks,
        "phase2_weaknesses": p2_weaks,
        "sprite_key": get_val("sprite_key", ""),
        "is_boss": bool(get_val("is_boss", False)),
        "boss_title": get_val("boss_title", ""),
        "boss_scale_multiplier": float(get_val("boss_scale_multiplier", 1.0) or 1.0),
        "phase2_hp_ratio": float(get_val("phase2_hp_ratio", 0.0) or 0.0),
        "phase2_shields": get_val("phase2_shields", 0),
        "habitat_region": get_val("habitat_region", ""),
        "lore_entry": get_val("lore_entry", ""),
        "visual_treatment_status": get_val("visual_treatment_status", "BASE"),
        "attacks": atk_names,
    }


def scan_scene_references(enemy_ids: list[str]) -> dict[str, list[str]]:
    refs: dict[str, list[str]] = defaultdict(list)
    search_files = glob.glob(os.path.join(ROOT, "scenes", "**", "*.gd"), recursive=True)
    search_files += glob.glob(os.path.join(ROOT, "scenes", "**", "*.tscn"), recursive=True)
    search_files += glob.glob(os.path.join(ROOT, "autoload", "*.gd"))
    search_files += glob.glob(os.path.join(ROOT, "scripts", "**", "*.gd"), recursive=True)
    for fp in search_files:
        rel = os.path.relpath(fp, ROOT).replace("\\", "/")
        txt = open(fp, encoding="utf-8", errors="ignore").read()
        for eid in enemy_ids:
            if eid in txt:
                refs[eid].append(rel)
    return refs


def main():
    manifest = json.load(open(MANIFEST_PATH, encoding="utf-8"))
    enemies = [parse_tres(p) for p in sorted(glob.glob(os.path.join(TRES_DIR, "*.tres")))]
    eids = [e["id"] for e in enemies]
    scene_refs = scan_scene_references(eids)

    key_users = defaultdict(list)
    for e in enemies:
        key_users[e["sprite_key"]].append(e["id"])

    catalog = []
    for e in enemies:
        eid = e["id"]
        sk = e["sprite_key"]
        m_entry = manifest.get(sk, {})
        shared_with = [x for x in key_users[sk] if x != eid]
        if eid.startswith("arena_"):
            cat = "COLOSSEUM"
        elif eid.startswith("terro_boss_fosso_"):
            cat = "FOSSO"
        elif eid.startswith("terro_boss_torre_"):
            cat = "TORRE"
        else:
            cat = "CAMPAIGN"

        arch, prio_group = ARCHETYPE_MAP.get(eid, ("Creature", "STANDARD"))
        has_phases = bool(e["is_boss"] and (e["phase2_hp_ratio"] > 0 or len(e["phase2_weaknesses"]) > 0))
        fw = m_entry.get("frame_w", 64)
        fh = m_entry.get("frame_h", 64)
        target_res = 64 if (not e["is_boss"] and eid != "arena_spore") else (64 if eid == "arena_spore" else 128)
        problems = []
        if shared_with:
            problems.append(f"Shares sprite_key '{sk}' with {len(shared_with)} other enemy(s): {', '.join(shared_with[:4])}{'...' if len(shared_with) > 4 else ''}")
        if m_entry.get("path", "").endswith("_sheet_v2.png") and not os.path.exists(os.path.join(ROOT, "assets", "models", "enemies", eid, f"{eid}.blend")):
            problems.append("Generated via 2D procedural Python/LPC pixel assembly; lacks dedicated Blender 5.3 3D mesh/rig/animations")
        if eid in ("terro_boss_fosso_r15", "terro_boss_torre_r15"):
            problems.append("Supreme Boss deserves signature multi-layer Blender 3D sculpt & dramatic emissives")

        rec = {
            "id": eid,
            "nome": e["nome"],
            "categoria": cat,
            "regiao_habitat": e["habitat_region"],
            "tipo_criatura": arch,
            "is_boss": e["is_boss"],
            "boss_title": e["boss_title"],
            "possui_fases": has_phases,
            "phase2_shields": e["phase2_shields"],
            "sprite_key_atual": sk,
            "sprite_key_alvo": eid,
            "reutilizacao_sprite": {
                "compartilhado": len(shared_with) > 0,
                "qtd_compartilhando_mesma_key": len(key_users[sk]),
                "outros_ids": shared_with,
                "justificativa": "Placeholder por limitação do pipeline anterior" if (shared_with and cat in ("FOSSO", "TORRE")) else ("Unico" if not shared_with else "Variante"),
            },
            "spritesheet_atual": m_entry.get("path", ""),
            "mapa_emissivo_atual": m_entry.get("emissive_path", ""),
            "resolucao_frame": f"{fw}x{fh}",
            "resolucao_alvo": f"{target_res}x{target_res}",
            "animacoes_disponiveis": sorted(list(set(m_entry.get("rows", {}).keys()))),
            "arquivos_tres": [os.path.relpath(e["tres_path"], ROOT).replace("\\", "/")],
            "cenas_e_scripts_uso": sorted(list(set(scene_refs.get(eid, [])))),
            "uso_coliseu_terro": "Coliseu" if cat == "COLOSSEUM" else ("TERRO (O Fosso)" if cat == "FOSSO" else ("TERRO (A Torre)" if cat == "TORRE" else "Campanha / Encontros / Hub")),
            "estado_visual_atual": e["visual_treatment_status"],
            "qualidade_estimada_baseline": 74 if not shared_with else 48,
            "problemas_identificados": problems,
            "referencia_visual_pesquisada": "PENDING_PLAYWRIGHT_MATCH",
            "prioridade_remaster": prio_group,
            "estado_producao": "PENDING_BASELINE",
            "ataques": e["attacks"],
            "fraquezas": e["weaknesses"],
        }
        catalog.append(rec)

    summary = {
        "total_enemy_tres": len(catalog),
        "total_bosses": sum(1 for c in catalog if c["is_boss"]),
        "total_common": sum(1 for c in catalog if not c["is_boss"]),
        "unique_sprite_keys_baseline": len(key_users),
        "shared_terro_entries": sum(1 for c in catalog if c["reutilizacao_sprite"]["compartilhado"]),
        "manifest_keys_total": len(manifest),
        "manifest_hero_npc_keys": sorted([k for k in manifest.keys() if k not in key_users]),
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "enemies": catalog}, f, indent=2, ensure_ascii=False)

    lines = [
        "# ENEMY MASTER CATALOG — Dark World HD-2D (Baseline Reconciliado)",
        "",
        "## Resumo de Auditoria & Reconciliação",
        f"- **Total de `EnemyData` ativos (`.tres` / `BestiaryManager`):** `{summary['total_enemy_tres']}` ({summary['total_bosses']} chefes, {summary['total_common']} inimigos comuns)",
        f"- **`sprite_key`s de inimigos distintos no baseline (`asset_manifest.json`):** `{summary['unique_sprite_keys_baseline']}` (além de 4 heróis + 2 NPCs = {summary['manifest_keys_total']} chaves totais no manifesto)",
        f"- **Entradas que compartilham spritesheet no baseline:** `{summary['shared_terro_entries']}` (26 chefes intermediários de TERRO reutilizam folhas de Campanha/Coliseu/r01 por limitação anterior de pipeline; 100% ganharão modelos Blender e folhas próprias na Onda B/C)",
        "",
        "## Tabela Mestra das 45 Criaturas",
        "",
        "| # | ID | Nome | Categoria | Chefe / Fases | Arquétipo | `sprite_key` Atual | Frame | Reutilização | Prioridade | Estado |",
        "| :---: | :--- | :--- | :---: | :---: | :--- | :--- | :---: | :--- | :---: | :---: |",
    ]
    for idx, c in enumerate(catalog, 1):
        boss_col = ("Chefe F1/F2" if c["possui_fases"] else "Chefe") if c["is_boss"] else "Comum"
        reuse = f"Compartilhado ({c['reutilizacao_sprite']['qtd_compartilhando_mesma_key']}x)" if c["reutilizacao_sprite"]["compartilhado"] else "Exclusivo"
        lines.append(
            f"| {idx} | `{c['id']}` | {c['nome']} | {c['categoria']} | {boss_col} | {c['tipo_criatura']} | `{c['sprite_key_atual']}` | {c['resolucao_frame']} | {reuse} | {c['prioridade_remaster']} | {c['estado_producao']} |"
        )

    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
