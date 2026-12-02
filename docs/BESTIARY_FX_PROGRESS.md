# BESTIARY STUDIO, ANIMATION SHEETS & HD-2D FX — PROGRESSO

**Projeto:** Dark World HD-2D (`Godot 4.4.1 Forward+` / `--rendering-driver d3d12` em Intel UHD Graphics 630)  
**Protocolo de Sessão:** Máximo de **2 fases por sessão**, validando o Quality Gate correspondente antes de avançar.  
**Regra de Isolamento:** Todo material visual externo/referência fica em `references/hd2d_visual_vault/` sob `references/.gdignore`. Assets de produção em `res://assets/` são 100% originais ou CC0/OGA-BY/CC-BY devidamente creditados.

---

## Resumo das Fases

| Sessão | Fase | Título | Status | Gate | Commit |
| :---: | :---: | :--- | :---: | :--- | :--- |
| **Sessão 1** | **0** | Auditoria do Inventário de Inimigos, Chefes, Folhas e VFX | ✅ Concluída | **Gate 0 APROVADO** (`docs/BESTIARY_FX_AUDIT.md`, `.gdignore` ativos, 0 arquivos de produção alterados) | `042b24b` |
| **Sessão 1** | **1** | Cofre Visual Playwright (`scrape_hd2d_visual_vault.py`) + Bíblia Visual & Blueprints (`analyze_visual_vault.py`) | ✅ Concluída | **Gate 1 APROVADO** (`45/45` blueprints, `14` VFX presets, `18` packs OGA CC0/OGA-BY/CC-BY, 3 contact sheets) | `042b24b` |
| **Sessão 2** | **2** | Motor de Ataques (`EnemyAttackData`), Folhas `7x4` e Biblioteca de 14 VFX em 4 Camadas | ✅ Concluída | **Gate 2 APROVADO** (`bestiary_qa_gate2.tscn` 0 erros + Regressão `--qa-gate=6,10,13,15,16,19,20` OK) | HEAD (Sessão 2) |
| **Sessão 3** | **3** | Estúdio & Bestiário Interativo 3D Ao Vivo (`BestiaryMenu.tscn` + `BestiaryManager`) | ⏳ Próxima | Gate 3 | — |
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

## Detalhamento — Sessão 2 (Concluída — Fase 2)

### FASE 2.1 — Motor de Ataques Individuais (`EnemyAttackData`)
- [x] Criado `scripts/data/EnemyAttackData.gd` (`Resource` com `id`, `nome`, `descricao`, `element`, `target_scope`, `power_multiplier`, `hit_count`, `anim_state`, `vfx_id`, `sfx_id`, `is_telegraphed`, `telegraph_banner`, `status_effect`, `weight`, `phase_requirement`).
- [x] Estendido `scripts/data/EnemyData.gd` com `enemy_attacks`, `lore_entry`, `habitat_region` e `visual_treatment_status`.
- [x] Criado `tools/populate_enemy_attacks.gd` (registrado em `tools/BuilderRunner.gd` como `--build=enemy_attacks`) populando `45 / 45` `.tres` em `res://resources/enemies/` (comuns >= 2 ataques, chefes >= 4 ataques).

### FASE 2.2 — Folhas `7x4` & `CombatantNode.gd`
- [x] Criado `tools/build_enemy_sheets_v2.py`, gerando todas as **19** folhas `*_sheet_v2.png` + máscaras `*_emissive_v2.png` com 7 linhas (`idle`, `move`, `windup`, `attack_phys`, `attack_magic`, `hit`, `death` com dissolução Bayer 4x4), distinção visual de `sentinela_magitek` e prévia inspecionada em `tools/qa_screenshots/bestiary_v2_sheets_preview.png`.
- [x] Atualizado `assets/asset_manifest.json` para `7x4` e atualizado `scenes/battle/CombatantNode.gd` com `play_state()`, `set_manual_frame()`, `get_manifest_entry()` e execução da linha `death` em `mark_dead()` / `play_boss_collapse()`.

### FASE 2.3 — Biblioteca de 14 VFX & `BattleManager.gd`
- [x] Criado `tools/generate_enemy_vfx_flipbooks.py`, gerando `assets/vfx/telegraph_ring.png` + `14` flipbooks pixel-art `576x96` (`6` quadros `96x96` cada) devidamente creditados em `ASSETS_CREDITS.md` (`CC0 1.0`).
- [x] Implementado `scenes/battle/EnemyVFXLibrary.gd` com os `14` presets em 4 camadas (Decal XZ + Flipbook `NEAREST` + `CPUParticles3D` escalado para UHD 630 + `OmniLight3D` + trauma + hit-stop seguro).
- [x] Integrado `EnemyAttackData` e `EnemyVFXLibrary` em `scenes/battle/BattleManager.gd` (`_perform_enemy_attack` e `_perform_boss_turn`), preservando interrupção por `BREAK!` no `Colosso Magitek MK-IV`.
- [x] **Quality Gate 2 & Regressão:** `tools/bestiary_qa_gate2.tscn` aprovado (`BESTIARY GATE 2 PASSED WITH 0 ERRORS.`) e suíte completa `--qa-gate=6, 10, 13, 15, 16, 19, 20` aprovada com código `0`.

---

## Próximo Passo — Sessão 3 (Fase 3)
Ao iniciar a Sessão 3:
1. **FASE 3.1 (`BestiaryManager`):** Criar o rastreamento persistente de bestiário no Save v2 (avistamentos, derrotas, fraquezas descobertas, ataques observados) com suporte retroativo a saves antigos e hook no `BattleManager.gd`.
2. **FASE 3.2 (`BestiaryMenu.tscn` & Estúdio 3D Ao Vivo):** Construir a interface HD-2D de alto contraste (`CanvasLayer layer >= 10`, paleta `#f5f2e8` / foco `#f5d061`, navegação mouse + teclado), viewport 3D ao vivo com iluminação, troca de pose `7x4`, alternância Fase 1/2, preview interativo dos `EnemyAttackData` com `EnemyVFXLibrary` e entrada via Menu de Pausa / Camp / NPC Erudito.
3. **FASE 3.3 (Quality Gate 3):** Validar descoberta em combate, persistência Save/Load v2 e preview ao vivo de todos os presets no estúdio.
