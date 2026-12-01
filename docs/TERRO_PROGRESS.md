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
| **Sessão 3** | **4** | Primeira Região do Fosso (Níveis 1–10 + Chefe R1) | ✅ Concluída | **Gate 4 APROVADO** (`--qa-gate=18`, `terro_fosso_floor_005.png`, `terro_fosso_boss_010.png`) | Etapa 4 commit |
| **Sessão 3** | **5** | Primeira Região da Torre (Níveis 1–10 + Bênçãos + Chefe R1) | ✅ Concluída | **Gate 5 APROVADO** (`--qa-gate=18`, `terro_torre_floor_005.png`, `terro_torre_boss_010.png`) | Etapa 5 commit |
| **Sessão 4** | **6** | Integração Aditiva com BattleManager & Modificadores | ⏳ Próxima | Gate 6 | — |
| **Sessão 4** | **7** | Progressão Completa 300 Níveis, 30 Chefes & Recompensas | ⏳ Pendente | Gate 7 | — |
| Sessão 5 | 8 | SaveManager v1→v2 Seguro, Atomicidade & Checkpoints | ⏳ Pendente | Gate 8 | — |
| Sessão 5 | 9 | Polimento Visual HD-2D, Áudio & Presets Ultra/Leve | ⏳ Pendente | Gate 9 | — |
| Sessão 6 | 10 | QA Final, Screenshots, Exportação `.exe` & Relatório | ⏳ Pendente | Gate 10 | — |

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

## Próximo Passo — Sessão 4 (Etapas 6 e 7)
Ao iniciar a próxima sessão:
1. **ETAPA 6 — Combate Avançado & Dificuldade (`TerroDifficulty.gd` + `BattleManager.gd`):** criar `TerroDifficulty.gd` escalonando inimigos com cópias `duplicate(true)` (sem mutar `.tres`), implementar os 10 modificadores (`Blindado`, `Vampírico`, `Arcano`, `Frenético`, `Protetor`, `Amaldiçoado`, `Incendiado`, `Congelante`, `Instável`, `Regenerativo`), aplicar efeitos ativos de *Bênçãos Celestes* em combate e adicionar API explícita `start_terro_encounter()` com contexto de retorno e combate zero-duplicação.
2. **ETAPA 7 — Progressão Completa dos 300 Níveis & 30 Chefes:** gerar spritesheets `128x128` dos **2 Chefes Supremos (andar 150: Malakor & Aurelion)**, gerar os `.tres` completos dos 30 chefes regionais + recompensas/relíquias regionais + 5 kits visuais temáticos por estrutura, garantindo que todos os 300 andares sejam progressivamente desafiadores e jogáveis de ponta a ponta.
