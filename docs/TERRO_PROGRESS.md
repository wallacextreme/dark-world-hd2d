# TERRO: THE SCAR OF THE WORLD — CHECKLIST DE PROGRESSO

**Branch:** `feature/terro-procedural-expeditions` (base `main` @ `7ac97d5` / `v1.1.0`)  
**Protocolo:** Máximo de **2 etapas por sessão** com Quality Gate validado antes de avançar.  
**Hardware / Driver:** Intel UHD Graphics 630 — Godot `4.4.1` Forward+ (`--rendering-driver d3d12`).

---

## Resumo das Etapas e Quality Gates

| Sessão | Etapa | Título | Status | Gate | Commit |
| :---: | :---: | :--- | :---: | :---: | :--- |
| **Sessão 1** | **0** | Auditoria, Backup Externo, Branch e Baseline QA | ✅ Concluída | **Gate 0 APROVADO** (10/10 gates + métricas) | `27e4f61` |
| **Sessão 1** | **1** | Arquitetura & Contratos de Dados (`scripts/terro/`) | ✅ Concluída | **Gate 1 APROVADO** (`TERRO GATE 1 PASSED WITH 0 ERRORS.`, `--qa-gate=16` exit `0`) | Etapa 1 commit |
| **Sessão 2** | **2** | Hub do Santuário de Terro & Integração WorldMap | ⏳ Próxima | Gate 2 | — |
| **Sessão 2** | **3** | Motor Procedural Híbrido 3D & Kits Modulares | ⏳ Próxima | Gate 3 | — |
| Sessão 3 | 4 | Primeira Região do Fosso (Níveis 1–10 + Chefe R1) | ⏳ Pendente | Gate 4 | — |
| Sessão 3 | 5 | Primeira Região da Torre (Níveis 1–10 + Bênçãos + Chefe R1) | ⏳ Pendente | Gate 5 | — |
| Sessão 4 | 6 | Integração Aditiva com BattleManager & Modificadores | ⏳ Pendente | Gate 6 | — |
| Sessão 4 | 7 | Progressão Completa 300 Níveis, 30 Chefes & Recompensas | ⏳ Pendente | Gate 7 | — |
| Sessão 5 | 8 | SaveManager v1→v2 Seguro, Atomicidade & Checkpoints | ⏳ Pendente | Gate 8 | — |
| Sessão 5 | 9 | Polimento Visual HD-2D, Áudio & Presets Ultra/Leve | ⏳ Pendente | Gate 9 | — |
| Sessão 6 | 10 | QA Final, Screenshots, Exportação `.exe` & Relatório | ⏳ Pendente | Gate 10 | — |

---

## Detalhamento — Sessão 1 (Concluída)

### ETAPA 0 — Auditoria e Segurança (Quality Gate 0 ✅)
- [x] Workspace identificado e versão Godot `4.4.1.stable.official.49a5bc7b6` + Blender `5.3` confirmados
- [x] Arquitetura completa de 17+ arquivos documentada em `docs/TERRO_AUDIT.md`
- [x] Git status limpo em `main` (`7ac97d5`) registrado; branch `feature/terro-procedural-expeditions` criada
- [x] Backup externo criado em `C:\Users\Usu\Documents\Workspace 2026\dark_world_backups\terro_pre_implementation_20261201_160954` (`repo.bundle` 51,3 MB + `source_snapshot/` + `user_saves_backup/`)
- [x] Save real (`slot_1.json`) protegido e restaurado após testes de baseline (`3265` bytes)
- [x] Baseline QA completo executado com `--rendering-driver d3d12`: Gates `6, 8, 9, 10, 11, 12, 13, 14, 15, 16` todos exit code `0`, `0` script errors + `verify_sprint7_metrics.py` OK
- [x] Documentos `docs/TERRO_AUDIT.md`, `docs/TERRO_ROLLBACK.md` e `docs/TERRO_PROGRESS.md` commitados (`27e4f61`) antes de qualquer código

### ETAPA 1 — Arquitetura e Contratos de Dados de Terro (Quality Gate 1 ✅)
- [x] `scripts/terro/TerroTypes.gd` — Enums (`Structure`, `RoomKind`, `ObjectiveKind`, `EventKind`, `EnemyModifier`, `Direction`) e matemática centralizada `1..150`
- [x] `scripts/terro/TerroRegionData.gd` — Resource tipado de região com validação (`validate()`)
- [x] `scripts/terro/TerroSeed.gd` — Derivação determinística split-62bit sem alterar RNG global
- [x] `scripts/terro/TerroCatalog.gd` — 30 regiões reais completas (15 Fosso + 15 Torre), 5+5 kits modulares Blender, 300 IDs de andar, 30 chefes únicos, 2 chefes supremos (andar 150) e matriz de compatibilidade de objetivos
- [x] `scripts/terro/TerroFloorData.gd` — Contrato de grafo, BFS com validação chave-antes-tranca e round-trip JSON
- [x] `scripts/terro/TerroProgressState.gd` — Progressão independente Fosso/Torre, checkpoints a cada 5 andares, desbloqueio regional e reivindicação idempotente de recompensas
- [x] `docs/TERRO_ARCHITECTURE.md` criado
- [x] `tools/terro_qa_gate1.gd` executado após atualização do class cache (`--headless --editor --quit`) -> **`TERRO GATE 1 PASSED WITH 0 ERRORS.` (`ExitCode=0`)**
- [x] Regressão pós-Etapa 1 (`--qa-gate=16` com `--rendering-driver d3d12`) -> **`GATE 16 HOTFIX V1.1 COMPLETE.` (`ExitCode=0`)**

---

## Próximo Passo — Sessão 2 (Etapas 2 e 3)
Ao iniciar a próxima sessão:
1. **ETAPA 2 — Hub do Santuário (`TerroSanctuary.tscn`):** construir cena 3D HD-2D do Santuário de Terro, Portal Vermelho (Fosso), Portal Azul/Dourado (Torre), NPC historiador + NPC de recompensas, Cristal de Salvamento/Recuperação, UI de Status/Expedição em `CanvasLayer` com `layer >= 10` (acima de `HD2DPostGradeLayer`), integração ao `WorldMap.gd` + acesso em `MainWorld`/`OutskirtsRoad` e validar Gate 2.
2. **ETAPA 3 — Motor Procedural 3D:** implementar `TerroGenerator.gd` e módulos 3D com conectores/sockets validados (sem portas para paredes ou softlocks), gerar layouts determinísticos a partir de `TerroSeed`, validar centenas de seeds nos 300 andares com fallback determinístico e validar Gate 3.
