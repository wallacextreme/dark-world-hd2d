# TERRO: THE SCAR OF THE WORLD — CHECKLIST DE PROGRESSO

**Branch:** `feature/terro-procedural-expeditions` (base `main` @ `7ac97d5` / `v1.1.0`)  
**Protocolo:** Máximo de **2 etapas por sessão** com Quality Gate validado antes de avançar.  
**Hardware / Driver:** Intel UHD Graphics 630 — Godot `4.4.1` Forward+ (`--rendering-driver d3d12`).

---

## Resumo das Etapas e Quality Gates

| Sessão | Etapa | Título | Status | Gate | Commit |
| :---: | :---: | :--- | :---: | :--- | :--- |
| **Sessão 1** | **0** | Auditoria, Backup Externo, Branch e Baseline QA | ✅ Concluída | **Gate 0 APROVADO** (10/10 gates + métricas) | `27e4f61` |
| **Sessão 1** | **1** | Arquitetura & Contratos de Dados (`scripts/terro/`) | ✅ Concluída | **Gate 1 APROVADO** (`TERRO GATE 1 PASSED WITH 0 ERRORS.`, `--qa-gate=16` exit `0`) | `2d10f7d` |
| **Sessão 2** | **2** | Hub do Santuário de Terro & Integração WorldMap | ✅ Concluída | **Gate 2 APROVADO** (`--qa-gate=17`, `terro_sanctuary.png`, regressão `8/12/16` exit `0`) | Etapa 2 commit |
| **Sessão 2** | **3** | Motor Procedural Híbrido 3D & Kits Modulares | ✅ Concluída | **Gate 3 APROVADO** (`terro_qa_gate3.gd` 300/300 + 200 seeds + fallbacks + `--qa-gate=17`) | Etapa 3 commit |
| **Sessão 3** | **4** | Primeira Região do Fosso (Níveis 1–10 + Chefe R1) | ⏳ Próxima | Gate 4 | — |
| **Sessão 3** | **5** | Primeira Região da Torre (Níveis 1–10 + Bênçãos + Chefe R1) | ⏳ Próxima | Gate 5 | — |
| Sessão 4 | 6 | Integração Aditiva com BattleManager & Modificadores | ⏳ Pendente | Gate 6 | — |
| Sessão 4 | 7 | Progressão Completa 300 Níveis, 30 Chefes & Recompensas | ⏳ Pendente | Gate 7 | — |
| Sessão 5 | 8 | SaveManager v1→v2 Seguro, Atomicidade & Checkpoints | ⏳ Pendente | Gate 8 | — |
| Sessão 5 | 9 | Polimento Visual HD-2D, Áudio & Presets Ultra/Leve | ⏳ Pendente | Gate 9 | — |
| Sessão 6 | 10 | QA Final, Screenshots, Exportação `.exe` & Relatório | ⏳ Pendente | Gate 10 | — |

---

## Detalhamento — Sessão 2 (Concluída)

### ETAPA 2 — Hub do Santuário de Terro (Quality Gate 2 ✅)
- [x] `tools/generate_terro_models.py` — 10 modelos `.glb` esculpidos no Blender `5.3` em `assets/models/terro/` (`terro_portal_fosso`, `terro_portal_torre`, `terro_sanctuary_obelisk`, `terro_floor_dais` com anel metálico sem blowout, + peças modulares Fosso/Torre) e creditados em `ASSETS_CREDITS.md`
- [x] Hooks aditivos em `EventBus.gd`, `GameManager.gd`, `SceneTransition.gd` (`terro_sanctuary`, `terro_fosso`, `terro_torre`, `HD2DPostGradeLayer` preservado em `layer = 0`), `NPC.gd` (Guardiã Veyra + Intendente Kaelen com itens válidos da loja) e `WorldMap.gd` (`terro_sanctuary` com resumo ao vivo de Fosso & Torre)
- [x] `scenes/terro/TerroPortal.gd`, `scenes/terro/TerroStatusObelisk.gd`, `scenes/terro/TerroSanctuary.gd/.tscn` (`UILayer.layer = 14`, `TerroModalLayer.layer = 50`)
- [x] `ui/TerroSanctuaryMenu.gd/.tscn` — painéis independentes Fosso/Torre (maior nível, atual, chefes `X/15`, regiões `X/15`, checkpoint, recompensas, Continuar/Checkpoint/Nova Expedição + Catálogo das 30 Regiões)
- [x] `--qa-gate=17` executado em `--rendering-driver d3d12`: `ExitCode=0`, `0` erros, screenshot real `tools/qa_screenshots/terro_sanctuary.png` inspecionada e aprovada

### ETAPA 3 — Motor Procedural Híbrido 3D (Quality Gate 3 ✅)
- [x] `scripts/terro/TerroGenerator.gd` — geração híbrida determinística (5–9 salas em andares normais, câmara de chefe + selo em múltiplos de 10, rotas secundárias e loops, chaves sempre alcançáveis antes das trancas, fallback determinístico `r_boss`/normal)
- [x] `scenes/terro/TerroRoomModule.gd` — módulos 3D com passo `14.0m`, pisos PBR texturizados sem blowout emissivo, conectores simétricos e parede Sul cutaway `0.44m` para visão HD-2D desobstruída da câmera
- [x] `scenes/terro/TerroExitPortal.gd`, `scenes/terro/TerroFloorScene.gd/.tscn`, `ui/TerroExpeditionHUD.gd/.tscn` (`TerroHUDLayer.layer = 14`, `UILayer.layer = 20`)
- [x] `tools/terro_qa_gate3.gd` — **300/300 andares validados em `219,53 ms` (média `0,732 ms/andar`, `0` fallbacks)** + **200 seeds extras** + **30 fallbacks regionais forçados** -> `TERRO GATE 3 PASSED WITH 0 ERRORS.` (`ExitCode=0`)
- [x] `--qa-gate=17` validando entrada no Fosso Andar 1 e Torre Andar 1 + retirada ao Santuário -> `ExitCode=0`, `terro_fosso_floor_001.png` e `terro_torre_floor_001.png` inspecionadas e aprovadas
- [x] Regressão pós-Sessão 2 (`terro_qa_gate1.gd`, `--qa-gate=8`, `12`, `16` via `d3d12`) -> todos `ExitCode=0`, `0` erros de script; `slot_1.json` restaurado intacto

---

## Próximo Passo — Sessão 3 (Etapas 4 e 5)
Ao iniciar a próxima sessão:
1. **ETAPA 4 — Primeira Região do Fosso (Níveis 1–10):** tornar os 10 primeiros andares do Fosso (*Cavernas do Limiar*) totalmente jogáveis com baús interativos, alavancas/mecanismos de abertura de selo, armadilhas ambientais (*Pressão do Abismo*), eventos, NPC/aventureiro ferido, encontros no mapa, spritesheet `128x128` e mecânica do Guardião do andar 10 (*Vigia da Fenda*) + recompensa exclusiva + desbloqueio da Região 2.
2. **ETAPA 5 — Primeira Região da Torre (Níveis 1–10):** tornar os 10 primeiros andares da Torre (*Portão de Bronze*) totalmente jogáveis com mecanismos celestes/portas com glifos, eventos, altares de **Ressonância Celestial** (UI de escolha de bênçãos em `CanvasLayer.layer >= 10`), spritesheet `128x128` do Guardião do andar 10 (*Colosso de Bronze*) + recompensa exclusiva.
