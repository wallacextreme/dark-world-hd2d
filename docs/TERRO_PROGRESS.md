# TERRO: THE SCAR OF THE WORLD — CHECKLIST DE PROGRESSO

**Branch:** `feature/terro-procedural-expeditions` (base `main` @ `7ac97d5` / `v1.1.0`)  
**Protocolo:** Máximo de **2 etapas por sessão** com Quality Gate validado antes de avançar.  
**Hardware / Driver:** Intel UHD Graphics 630 — Godot `4.4.1` Forward+ (`--rendering-driver d3d12`).

---

## Resumo das Etapas e Quality Gates

| Sessão | Etapa | Título | Status | Gate | Commit |
| :---: | :---: | :--- | :---: | :--- | :--- |
| **Sessão 1** | **0** | Auditoria, Backup Externo, Branch e Baseline QA | ✅ Concluída | **Gate 0 APROVADO** (10/10 gates + métricas) | `27e4f61` |
| **Sessão 1** | **1** | Arquitetura & Contratos de Dados (`scripts/terro/`) | ✅ Concluída | **Gate 1 APROVADO** (`TERRO GATE 1 PASSED WITH 0 ERRORS.`) | `2d10f7d` |
| **Sessão 2** | **2** | Hub do Santuário de Terro & Integração WorldMap | ✅ Concluída | **Gate 2 APROVADO** (`--qa-gate=17`, `terro_sanctuary.png`) | `ae1fe43` |
| **Sessão 2** | **3** | Motor Procedural Híbrido 3D & Kits Modulares | ✅ Concluída | **Gate 3 APROVADO** (`terro_qa_gate3.gd` 300/300 + 200 seeds + `--qa-gate=17`) | `294e33c` |
| **Sessão 3** | **4** | Primeira Região do Fosso (Níveis 1–10 + Chefe R1) | ✅ Concluída | **Gate 4 APROVADO** (`--qa-gate=18`, `terro_fosso_floor_005.png`, `terro_fosso_boss_010.png`) | `349b95a` |
| **Sessão 3** | **5** | Primeira Região da Torre (Níveis 1–10 + Bênçãos + Chefe R1) | ✅ Concluída | **Gate 5 APROVADO** (`--qa-gate=18`, `terro_torre_floor_005.png`, `terro_torre_boss_010.png`) | `02a6de4` |
| **Sessão 4** | **6** | Integração Aditiva com BattleManager & Modificadores | ✅ Concluída | **Gate 6 APROVADO** (`terro_qa_gate6_7.gd` + `--qa-gate=19`) | `0ec3776` |
| **Sessão 4** | **7** | Progressão Completa 300 Níveis, 30 Chefes & Recompensas | ✅ Concluída | **Gate 7 APROVADO** (`terro_qa_gate6_7.gd` 300/300 + 30/30 + `--qa-gate=19` screenshots) | HEAD (Etapa 7) |
| **Sessão 5** | **8** | SaveManager v1→v2 Seguro, Atomicidade & Checkpoints | ⏳ Próxima | Gate 8 | — |
| **Sessão 5** | **9** | Polimento Visual HD-2D, Áudio & Presets Ultra/Leve | ⏳ Pendente | Gate 9 | — |
| Sessão 6 | 10 | QA Final, Screenshots, Exportação `.exe` & Relatório | ⏳ Pendente | Gate 10 | — |

---

## Detalhamento — Sessão 4 (Concluída)

### ETAPAS 6 & 7 — Combate Escalonado, 300 Níveis, 30 Chefes, 30 Relíquias & 10 Kits Visuais (Quality Gates 6 e 7 ✅)
- [x] `scripts/terro/TerroDifficulty.gd` — curva monotônica e limitada para andares `1..150`, rolagem determinística de modificadores via `TerroSeed`, clonagem segura via `EnemyData.duplicate(true)` (sem mutação de `.tres`), formação de grupos de encontro e agregação de bênçãos (`bl_atk`, `bl_mag`, `bl_def`, `bl_break`)
- [x] `scenes/battle/BattleManager.gd` + `scenes/terro/TerroFloorScene.gd` — API aditiva `start_terro_encounter(enemy_list, context)` mantendo `_is_arena_battle = false`; aplicação em combate dos modificadores (`REGENERATIVE`, `FRENZIED`, `VAMPIRIC`, `CURSED`, `ARMORED`, `ARCANE`, `PROTECTOR`, `UNSTABLE`) e bônus de bênçãos, além de retorno seguro ao Santuário / Retry isolado na derrota
- [x] `tools/generate_terro_bosses.py` — spritesheets `128x128` (`512x512` + emissivos) dos **2 Chefes Supremos do Andar 150**: **Malakor, Soberano do Abismo** (`terro_boss_fosso_r15`) e **Aurelion, Guardião do Ápice** (`terro_boss_torre_r15`), 6 ícones extras de armas/armaduras/relíquias (total 8) e atualização de `assets/asset_manifest.json` + `ASSETS_CREDITS.md`
- [x] `tools/build_terro_300_resources.gd` (`--build=terro_resources` via `BuilderRunner.gd`) — geração dos **30 `.tres` de Chefes** (`terro_boss_fosso_r01..r15`, `terro_boss_torre_r01..r15`, com `guaranteed_drop = null`) e **30 `.tres` exclusivos de Equipamentos/Relíquias** (`terro_fosso_r01..r15_relic`, `terro_torre_r01..r15_relic`, rotacionando `WEAPON`/`ARMOR`/`RELIC`)
- [x] `scenes/terro/TerroRoomModule.gd` — `_resolve_kit_profile()` cobrindo todos os **5 kits modulares do Fosso + 5 kits modulares da Torre** com variação real de texturas PBR, arcos, pilares e props decorativos fora dos corredores
- [x] `tools/terro_qa_gate6_7.gd`: `ExitCode=0`, `0` erros (`TERRO GATE 6 & 7 PASSED WITH 0 ERRORS.`) validando 30 chefes, 30 relíquias únicas, não-mutação de `.tres`, 10 kits visuais e todos os 300 andares (`150 Fosso + 150 Torre`)
- [x] `--qa-gate=19` (`--rendering-driver d3d12`): `ExitCode=0`, `0` erros — validou Torre Andar 25 com bênçãos e patrulha escalonada sem alterar contagem do Coliseu, **Malakor Fase 2** no Andar 150 do Fosso (`tools/qa_screenshots/terro_boss_phase2.png`) + *Coroa de Malakor*, e **Aurelion** no Andar 150 da Torre (`tools/qa_screenshots/terro_torre_supreme_150.png`) + *Coroa de Aurelion*
- [x] Regressão pós-Sessão 4 (`terro_qa_gate1.gd`, `terro_qa_gate3.gd`, `--qa-gate=10`, `16`, `18`) -> todos `ExitCode=0`, `0` erros; `slot_1.json` intacto

---

## Próximo Passo — Sessão 5 (Etapas 8 e 9)
Ao iniciar a próxima sessão:
1. **ETAPA 8 — SaveManager v1→v2 Seguro, Atomicidade & Checkpoints:** adicionar migração explícita e retrocompatível `version 1 -> 2` no `SaveManager.gd` persistindo `terro_progress` com escrita atômica (`.tmp` + backup `.bak`), restauração segura ao carregar saves legados `v1` (como `slot_1.json`), e fluxo completo de retomada via Checkpoint a cada 5 andares.
2. **ETAPA 9 — Polimento Visual HD-2D, Áudio & Presets Ultra/Leve:** revisar iluminação, névoa/partículas por bioma nas regiões, BGM/SFX dedicados no Santuário/Fosso/Torre e benchmark/otimização dos presets Ultra e Leve na Intel UHD 630 (`--rendering-driver d3d12`).

---

## Detalhamento — Sessão 3 (Concluída)

### ETAPAS 4 & 5 — Fosso R1 (Níveis 1–10) & Torre R1 (Níveis 1–10) (Quality Gates 4 e 5 ✅)
- [x] `tools/generate_terro_bosses.py` — spritesheets pixel-art `128x128` (`512x512` + mapas emissivos) de **Vigia da Fenda** (`terro_boss_fosso_r01`) e **Colosso de Bronze** (`terro_boss_torre_r01`), ícones `16x16` e registro em `assets/asset_manifest.json` + `ASSETS_CREDITS.md`
- [x] Resources `.tres` exclusivos: `resources/items/terro_fosso_r01_relic.tres` (*Núcleo do Limiar*), `resources/items/terro_torre_r01_relic.tres` (*Selo do Portão de Bronze*), `resources/enemies/terro_boss_fosso_r01.tres` e `resources/enemies/terro_boss_torre_r01.tres`
- [x] Interagíveis modulares 3D em `scenes/terro/`: `TerroMechanism.gd` (alavancas/cristais que destravam selos reais da saída), `TerroChest.gd` (baús padrão/secretos persistidos), `TerroHazardZone.gd` (perigo telegrafado *Pressão do Abismo* do Fosso), `TerroEventNode.gd` (altares, aventureiro ferido, mercador perdido, inscrições, fontes) e `TerroEnemyNode.gd` (encontros e chefes regionais no mapa 3D)
- [x] `ui/TerroBlessingMenu.gd/.tscn` — seletor da *Ressonância Celestial* da Torre em `TerroModalLayer` (`layer = 50`, acima do pós-processamento) + `FlavorLabel` em `TerroExpeditionHUD` (`layer = 14`)
- [x] `BattleArena` em `TerroFloorScene.tscn` com piso texturizado PBR, pilares e luz ambiente dedicada; ajuste aditivo em `BattleManager.gd` para exibir o nome real de chefes de Terro na notificação de vitória preservando o Colosso Magitek intacto
- [x] `--qa-gate=18` (`--rendering-driver d3d12`): `ExitCode=0`, `0` erros — validou andares 1–10 Fosso & Torre, baú (`600 -> 790 G`), *Vigia da Fenda* + desbloqueio `fosso_r02` + *Núcleo do Limiar*, *Altar Celeste* no andar 5 da Torre + *Colosso de Bronze* + desbloqueio `torre_r02` + *Selo do Portão de Bronze*; 4 screenshots reais inspecionadas e aprovadas
- [x] Regressão pós-Sessão 3 (`terro_qa_gate1.gd`, `terro_qa_gate3.gd`, `--qa-gate=10` Colosso, `16`, `17`) -> todos `ExitCode=0`, `0` script errors; `slot_1.json` restaurado intacto

---
