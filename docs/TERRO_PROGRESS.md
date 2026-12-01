# TERRO: THE SCAR OF THE WORLD — CHECKLIST DE PROGRESSO

**Branch:** `feature/terro-procedural-expeditions` (base `main` @ `7ac97d5` / `v1.1.0`)  
**Protocolo:** Máximo de **2 etapas por sessão** com Quality Gate validado antes de avançar.  
**Hardware / Driver:** Intel UHD Graphics 630 — Godot `4.4.1` Forward+ (`--rendering-driver d3d12`).

---

## Resumo das Etapas e Quality Gates

| Sessão | Etapa | Título | Status | Gate | Commit |
| :---: | :---: | :--- | :---: | :---: | :--- |
| **Sessão 1** | **0** | Auditoria, Backup Externo, Branch e Baseline QA | ✅ Concluída | **Gate 0 APROVADO** (10/10 gates + métricas) | Checkpoint Fase 0 |
| **Sessão 1** | **1** | Arquitetura & Contratos de Dados (`scripts/terro/`) | 🔄 Em andamento | Gate 1 (`terro_qa_gate1.gd`) | — |
| Sessão 2 | 2 | Hub do Santuário de Terro & Integração WorldMap | ⏳ Pendente | Gate 2 | — |
| Sessão 2 | 3 | Motor Procedural Híbrido 3D & Kits Modulares | ⏳ Pendente | Gate 3 | — |
| Sessão 3 | 4 | Primeira Região do Fosso (Níveis 1–10 + Chefe R1) | ⏳ Pendente | Gate 4 | — |
| Sessão 3 | 5 | Primeira Região da Torre (Níveis 1–10 + Bênçãos + Chefe R1) | ⏳ Pendente | Gate 5 | — |
| Sessão 4 | 6 | Integração Aditiva com BattleManager & Modificadores | ⏳ Pendente | Gate 6 | — |
| Sessão 4 | 7 | Progressão Completa 300 Níveis, 30 Chefes & Recompensas | ⏳ Pendente | Gate 7 | — |
| Sessão 5 | 8 | SaveManager v1→v2 Seguro, Atomicidade & Checkpoints | ⏳ Pendente | Gate 8 | — |
| Sessão 5 | 9 | Polimento Visual HD-2D, Áudio & Presets Ultra/Leve | ⏳ Pendente | Gate 9 | — |
| Sessão 6 | 10 | QA Final, Screenshots, Exportação `.exe` & Relatório | ⏳ Pendente | Gate 10 | — |

---

## Detalhamento — Sessão 1

### ETAPA 0 — Auditoria e Segurança (Quality Gate 0)
- [x] Workspace identificado e versão Godot `4.4.1.stable.official.49a5bc7b6` + Blender `5.3` confirmados
- [x] Arquitetura completa de 17+ arquivos documentada em `docs/TERRO_AUDIT.md`
- [x] Git status limpo em `main` (`7ac97d5`) registrado; branch `feature/terro-procedural-expeditions` criada
- [x] Backup externo criado em `C:\Users\Usu\Documents\Workspace 2026\dark_world_backups\terro_pre_implementation_20261201_160954` (`repo.bundle` + `source_snapshot/` + `user_saves_backup/`)
- [x] Save real (`slot_1.json`) protegido e restaurado após testes de baseline
- [x] Baseline QA completo executado com `--rendering-driver d3d12`: Gates `6, 8, 9, 10, 11, 12, 13, 14, 15, 16` todos exit code `0`, `0` script errors + `verify_sprint7_metrics.py` OK
- [x] Documentos `docs/TERRO_AUDIT.md`, `docs/TERRO_ROLLBACK.md` e `docs/TERRO_PROGRESS.md` criados antes de qualquer alteração de código

### ETAPA 1 — Arquitetura e Contratos de Dados de Terro (Quality Gate 1)
- [ ] `scripts/terro/TerroTypes.gd`
- [ ] `scripts/terro/TerroRegionData.gd`
- [ ] `scripts/terro/TerroCatalog.gd` (30 regiões reais, 15 Fosso + 15 Torre, 300 IDs, 30 chefes, 5+5 kits Blender)
- [ ] `scripts/terro/TerroSeed.gd` (derivação determinística isolada sem RNG global)
- [ ] `scripts/terro/TerroFloorData.gd` (grafo, BFS com validação chave-antes-tranca, JSON round-trip)
- [ ] `scripts/terro/TerroProgressState.gd` (progressões independentes Fosso/Torre, checkpoints, expedição ativa)
- [ ] `docs/TERRO_ARCHITECTURE.md`
- [ ] `tools/terro_qa_gate1.gd` passando com exit code `0`
- [ ] Regressão rápida (`--qa-gate=16`) confirmando 0 erros de parser / 0 classes duplicadas

---

## Próximo Passo ao Final da Sessão 1
Executar **Sessão 2 (Etapas 2 e 3)**: construir `TerroSanctuary.tscn` + UIs (`layer >= 10`) + integração ao `WorldMap.gd`, e implementar o motor procedural 3D modular (`TerroGenerator.gd`, módulos com sockets compatíveis, validação + fallback + kits Blender iniciais).
