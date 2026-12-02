# BESTIARY STUDIO, ANIMATION SHEETS & HD-2D FX — PROGRESSO

**Projeto:** Dark World HD-2D (`Godot 4.4.1 Forward+` / `--rendering-driver d3d12` em Intel UHD Graphics 630)  
**Protocolo de Sessão:** Máximo de **2 fases por sessão**, validando o Quality Gate correspondente antes de avançar.  
**Regra de Isolamento:** Todo material visual externo/referência fica em `references/hd2d_visual_vault/` sob `references/.gdignore`. Assets de produção em `res://assets/` são 100% originais ou CC0/OGA-BY/CC-BY devidamente creditados.

---

## Resumo das Fases

| Sessão | Fase | Título | Status | Gate | Commit |
| :---: | :---: | :--- | :---: | :--- | :--- |
| **Sessão 1** | **0** | Auditoria do Inventário de Inimigos, Chefes, Folhas e VFX | ✅ Concluída | **Gate 0 APROVADO** (`docs/BESTIARY_FX_AUDIT.md`, `.gdignore` ativos, 0 arquivos de produção alterados) | HEAD (Sessão 1) |
| **Sessão 1** | **1** | Cofre Visual Playwright (`scrape_hd2d_visual_vault.py`) + Bíblia Visual & Blueprints (`analyze_visual_vault.py`) | ✅ Concluída | **Gate 1 APROVADO** (`45/45` blueprints, `14` VFX presets, `18` packs OGA CC0/OGA-BY/CC-BY, 3 contact sheets) | HEAD (Sessão 1) |
| **Sessão 2** | **2** | Motor de Ataques (`EnemyAttackData`), Folhas `7x4` e Biblioteca de 14 VFX em 4 Camadas | ⏳ Próxima | Gate 2 | — |
| **Sessão 3** | **3** | Estúdio & Bestiário Interativo 3D Ao Vivo (`BestiaryMenu.tscn` + `BestiaryManager`) | ⏳ Pendente | Gate 3 | — |
| **Sessão 4** | **4** | QA Visual Completo (`--qa-gate=21`), Auditoria Numérica & Regressão Total | ⏳ Pendente | Gate 4 | — |

---

## Detalhamento — Sessão 1 (Concluída — Fases 0 e 1)

### FASE 0 — Auditoria do Inventário (`docs/BESTIARY_FX_AUDIT.md`)
- [x] Inventário integral dos **45 `EnemyData` `.tres`** (`8` comuns, `1` chefe de campanha `colosso_magitek`, `6` chefes do Coliseu, `30` chefes de Terro), manifesto `asset_manifest.json`, `CombatantNode.gd`, `SpellVFX.gd` e `sprite_flash.gdshader`.
- [x] Mapeados os gaps: `45/45` sem folha `7x4` completa, `5/8` comuns sem máscara emissiva e `43/45` usando ataques genéricos.
- [x] Isolamento garantido via `references/.gdignore` e `docs/.gdignore`.

### FASE 1 — Cofre Visual Playwright, Bíblia Visual & Blueprints (`references/hd2d_visual_vault/`)
- [x] `tools/scrape_hd2d_visual_vault.py` — coletou **12** screenshots únicos em alta resolução de OT1/OT2 (`study/local_ot/`), imagem oficial de combate `1438x810` (`steam_ot2_04_frame.png`), e **18 packs (45 PNGs)** de licença aberta verificada no OpenGameArt (`CC0`, `OGA-BY`, `CC-BY 3.0/4.0`) registrados em `open_vfx_licenses.json` (incluindo explosões, slash VFX, raios, brilhos de gelo, fumaça e monstros). URLs bloqueadas por Cloudflare (`vulkk.com`) foram ignoradas imediatamente sem tentativa de contorno e registradas no `CONTACT_SHEET_INDEX.md`.
- [x] `tools/analyze_visual_vault.py` — gerou `VISUAL_BIBLE.md` (luminância média, sombras P10, picos emissivos P99, contraste e 8 arquétipos de paleta de 20 cores + emissão Fase 1/2), `enemy_blueprints.json` (`45/45` inimigos/chefes com contrato `7x4` e ataques exclusivos nos 14 presets VFX) e 3 contact sheets (`vault_monsters_grid.png`, `vault_lighting_grid.png`, `vault_open_vfx_grid.png`) inspecionadas visualmente.

---

## Próximo Passo — Sessão 2 (Fase 2)
Ao iniciar a Sessão 2:
1. **FASE 2.1:** Criar `scripts/data/EnemyAttackData.gd`, estender `EnemyData.gd` (`enemy_attacks`, `lore_entry`, `habitat_region`, `visual_treatment_status`) e popular todos os 45 `.tres` a partir do `enemy_blueprints.json`.
2. **FASE 2.2:** Criar `tools/build_enemy_sheets_v2.py` para gerar folhas completas `7x4` (`idle`, `move`, `windup`, `attack_phys`, `attack_magic`, `hit`, `death`) + máscaras emissivas sincronizadas e atualizar `CombatantNode.gd`.
3. **FASE 2.3:** Implementar `scenes/battle/EnemyVFXLibrary.gd` com os 14 presets em 4 camadas (Decal/Telegraph + Flipbook pixel art `NEAREST` + Partículas UHD 630 + `OmniLight3D`) e integrar no `BattleManager.gd`, fechando o **Quality Gate 2**.
