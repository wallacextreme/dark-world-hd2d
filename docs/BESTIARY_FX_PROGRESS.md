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
| **Sessão 2** | **2** | Motor de Ataques (`EnemyAttackData`), Folhas `7x4` e Biblioteca de 14 VFX em 4 Camadas | ✅ Concluída | **Gate 2 APROVADO** (`bestiary_qa_gate2.tscn` 0 erros + Regressão `--qa-gate=6,10,13,15,16,19,20` OK) | `0452f20` |
| **Sessão 3** | **3** | Estúdio & Bestiário Interativo 3D Ao Vivo (`BestiaryMenu.tscn` + `BestiaryManager`) | ✅ Concluída | **Gate 3 APROVADO** (`bestiary_qa_gate3.tscn` 0 erros + Regressão `--qa-gate=10,16,20` OK + screenshot verificado) | `cb08775` |
| **Sessão 4** | **4** | QA Visual Completo (`--qa-gate=21`), Auditoria Numérica & Regressão Total | ✅ Concluída | **Gate 4 APROVADO** (`verify_bestiary_fx_audit.py` + `verify_sprint7_metrics.py` + Gates `2,3,6,10,13,15,16,19,20,21` OK) | HEAD (Sessão 4) |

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

## Detalhamento — Sessão 3 (Concluída — Fase 3)

### FASE 3.1 — `BestiaryManager` & Save v2
- [x] Registrados autoload `BestiaryManager` (`autoload/BestiaryManager.gd`), sinais `bestiary_menu_requested`/`bestiary_updated` (`autoload/EventBus.gd`) e atalho `toggle_bestiary` (`L`) em `project.godot`.
- [x] Implementado catálogo de 45 criaturas com categorias (`Campanha=8`, `Coliseu=7`, `Fosso=15`, `Torre=15`), rastreamento persistente (encontros, abates, fraquezas descobertas, ataques observados, Fase 2) e sincronização retroativa (`sync_from_legacy_progress`) para saves existentes.
- [x] Integrados `SaveManager.gd` (`migrate_save_dict`, `save_game`, `load_game`), `GameManager.reset_for_new_game()` e ganchos em tempo real no `BattleManager.gd`.

### FASE 3.2 — `BestiaryMenu.tscn` & Estúdio 3D Ao Vivo
- [x] Construídos `ui/BestiaryMenu.gd` e `ui/BestiaryMenu.tscn` em `GlobalMenus` (`CanvasLayer layer = 90`, paleta `#f5f2e8` / foco `#f5d061`, navegação mouse + teclado + botão no `PauseMenu`).
- [x] Palco 3D isolado via `SubViewport` (`own_world_3d = true`, `UPDATE_DISABLED` quando fechado e `UPDATE_ALWAYS` aberto) com pedestal, iluminação HD-2D, `CombatantNode` ao vivo, troca de poses `7x4`, avanço quadro-a-quadro, alternância Fase 1/2, Zoom, `Estúdio: ON/OFF` e botão **`▶ Testar`** com `EnemyVFXLibrary`.

### FASE 3.3 — Quality Gate 3 & Regressão
- [x] `tools/bestiary_qa_gate3.tscn` aprovado (`BESTIARY GATE 3 PASSED WITH 0 ERRORS.`) validando catálogo 45/45, migração/roundtrip Save v2, todas as 7 poses, Fase 2, preview VFX sem vazamento e screenshot `tools/qa_screenshots/bestiary_studio_gate3.png` inspecionado visualmente.
- [x] Suíte `--qa-gate=10, 16, 20` aprovada com código `0` e save original `slot_1.json` restaurado.

---

## Detalhamento — Sessão 4 (Concluída — Fase 4)

### FASE 4.1 — `--qa-gate=21` & Inspeção Visual E2E
- [x] Implementado `_run_qa_gate_21()` em `autoload/SceneTransition.gd` e registrado `"--qa-gate=21"` em `scenes/ui/TitleScreen.gd`.
- [x] Corrigido registro de abate em `_perform_limit_break()` no `BattleManager.gd` (`BestiaryManager.record_defeat`), detectado pelo `--qa-gate=21`.
- [x] Validados combate real com banners/ataques individuais e VFX em 4 camadas, abertura pelo `PauseMenu`, dossiê mascarado/descoberto, showcase ao vivo da Fênix, Malakor e Aurelion (Fase 1/2 + preview VFX sem vazamentos) e *round-trip* completo de Save/Load v2 (`save_game` -> `reset_defaults` -> `load_game`).
- [x] Inspecionadas todas as 5 screenshots geradas (`gate21_live_battle_v2.png`, `gate21_bestiary_discovered.png`, `gate21_studio_phoenix.png`, `gate21_studio_malakor.png`, `gate21_studio_aurelion.png`).

### FASE 4.2 — Auditoria Numérica, Licenças & Regressão Total
- [x] Criado e executado `tools/verify_bestiary_fx_audit.py`: `0` erros verificando `references/.gdignore`, `docs/.gdignore`, créditos em `ASSETS_CREDITS.md`, `45/45` `.tres`, `19` pares `*_sheet_v2.png`/`*_emissive_v2.png` com 7 linhas não vazias e `14` flipbooks VFX `576x96` + `telegraph_ring.png`.
- [x] Suíte final completa executada após a última edição sob `--rendering-driver d3d12`: `verify_bestiary_fx_audit.py`, `verify_sprint7_metrics.py`, `bestiary_qa_gate2.tscn`, `bestiary_qa_gate3.tscn` e `--qa-gate=6, 10, 13, 15, 16, 19, 20, 21` — **100% aprovados com código de saída `0`**.
- [x] Save original do usuário `slot_1.json` (`3265 bytes`) restaurado intacto no `%APPDATA%`.

---

## Status Final da Iniciativa
**TODAS AS 4 FASES (0..4) CONCLUÍDAS E VALIDADAS COM ZERO REGRESSÕES.**
