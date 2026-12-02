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
| **Sessão 4** | **7** | Progressão Completa 300 Níveis, 30 Chefes & Recompensas | ✅ Concluída | **Gate 7 APROVADO** (`terro_qa_gate6_7.gd` 300/300 + 30/30 + `--qa-gate=19` screenshots) | `03c8954` |
| **Sessão 5** | **8** | SaveManager v1→v2 Seguro, Atomicidade & Checkpoints | ✅ Concluída | **Gate 8 APROVADO** (`terro_qa_gate8.tscn` + `--qa-gate=20` ret. `0.000m`) | `fb59bb6` |
| **Sessão 5** | **9** | Polimento Visual HD-2D, Áudio & Presets Ultra/Leve | ✅ Concluída | **Gate 9 APROVADO** (`--qa-gate=20` Ultra `87.81ms` vs Leve `30.73ms` + screenshots) | `a286234` |
| **Sessão 6** | **10** | QA Final, Screenshots, Exportação `.exe` & Relatório | ✅ Concluída | **Gate 10 APROVADO** (`18/18` QA suites + métricas + `.exe` v1.2 nos gates `16`/`20`) | HEAD (Etapa 10) |

---

## Detalhamento — Sessão 6 (Concluída — Expansão 100% Finalizada)

### ETAPA 10 — Certificação QA Final, Documentação & Exportação Windows v1.2.0 (Quality Gate 10 ✅)
- [x] `scenes/terro/TerroEnemyNode.gd` — resolução de `EnemyData.sprite_key` antes de consultar `AssetManifest`, zerando os avisos de chave desconhecida (`arena_b3_drake`, `arena_b6_phoenix`) nos 300 andares
- [x] Matriz integral de Quality Gates executada em `--rendering-driver d3d12`: **4/4 suítes headless Terro** (`terro_qa_gate1.gd`, `terro_qa_gate3.gd`, `terro_qa_gate6_7.gd`, `terro_qa_gate8.tscn`) + **14/14 QA Gates visuais** (`--qa-gate=6, 8..20`) + `tools/verify_sprint7_metrics.py` — todos com **Exit 0 e 0 erros** (com `--qa-gate=20` registrando `Ultra=78.47 ms/frame` e `Leve=28.43 ms/frame`)
- [x] `export_presets.cfg` + `builds/DarkWorldHD2D_Windows/LEIA-ME.txt` + `CREDITS.txt` atualizados para `v1.2.0.0` e novo binário exportado (`DarkWorldHD2D.exe`, `111,684,016 bytes` com `.pck` embutido)
- [x] Validação direta do executável exportado `builds\DarkWorldHD2D_Windows\DarkWorldHD2D.exe` nos gates `-- --qa-gate=16` e `-- --qa-gate=20` em `d3d12` com **Exit 0**; `slot_1.json` original restaurado intacto (`3265 bytes`)
- [x] Showcase atualizado em `docs/screenshots/09..12_terro_*.png` + documentação consolidada em `docs/TERRO_FINAL_REPORT.md`, `PROGRESS.md` e `README.md`

---

## Detalhamento — Sessão 5 (Concluída)

### ETAPAS 8 & 9 — Save v1→v2 Atômico, Áudio Dedicado & Polimento HD-2D UHD 630 (Quality Gates 8 e 9 ✅)
- [x] `autoload/SaveManager.gd` — `SAVE_VERSION = 2` com `migrate_save_dict()`, preservação integral de saves legados `v1` (`slot_1.json`), escrita atômica (`.tmp` + `.bak` + recuperação automática em corrupção), persistência de `terro_progress` e `world.terro_runtime`, restauração exata na retomada de andar e limpeza completa em `delete_slot()`
- [x] `ui/SaveLoadMenu.gd` + `autoload/EventBus.gd` + `scenes/terro/TerroFloorScene.gd` — badge `Terro: Fosso X/150 • Torre Y/150` nos slots salvos, sinal `terro_checkpoint_reached` com toast ao alcançar andares múltiplos de 5 e restauração exata da posição do jogador ao recarregar dentro de `TerroFloorScene`
- [x] `tools/generate_terro_music.py` — 3 trilhas WAV 16-bit estéreo em loop (`bgm_terro_sanctuary.wav`, `bgm_terro_fosso.wav`, `bgm_terro_torre.wav`) importadas na engine + crédito atualizado em `ASSETS_CREDITS.md`
- [x] `scripts/terro/TerroCatalog.gd` + `autoload/AudioManager.gd` + `scenes/terro/TerroSanctuary.gd` + `scenes/terro/TerroFloorScene.gd` — remoção de referências quebradas (`bgm_outskirts`), 100% das 30 regiões mapeadas para `.wav` reais, retenção de BGM de área pós-combate em Terro e ambiência sutil `rain_loop` nos biomas úmidos do Fosso
- [x] Polimento HD-2D & Presets UHD 630 (`TerroFloorScene.gd` + `TerroSanctuary.gd`): partículas atmosféricas `CPUParticles3D` por bioma seguindo o jogador, variação de `sun_light` sem blowout (`glow_bloom = 0.05`, `glow_hdr_threshold = 1.15`) e presets **Ultra** (`SDFGI + SSAO + Sombras + MSAA 2X`, `36` partículas) vs **Leve** (`SDFGI/SSAO/Sombras/MSAA off`, `14` partículas)
- [x] `tools/terro_qa_gate8.tscn`: `ExitCode=0`, `0` erros — validou migração do backup real `v1` do usuário, escrita atômica `.bak`, recuperação de corrupção e áudio das 30 regiões
- [x] `--qa-gate=20` (`--rendering-driver d3d12`): `ExitCode=0`, `0` erros — validou `bgm_terro_fosso` + Checkpoint 15, save v2 atômico + reload no Andar 15 com `pos_drift=0.000m`, benchmark UHD 630 (**Ultra `87.81 ms/frame` → Leve `30.73 ms/frame`**) e screenshots `terro_polish_fosso_ultra.png` e `terro_polish_torre_leve.png` inspecionadas
- [x] Regressão pós-Sessão 5 (`terro_qa_gate1.gd`, `terro_qa_gate3.gd`, `terro_qa_gate6_7.gd`, `terro_qa_gate8.tscn`, `--qa-gate=12`, `16`, `17`, `18`, `19`) -> todos `ExitCode=0`, `0` erros; `slot_1.json` original restaurado intacto (`3265 bytes`)

---

**Expansão `TERRO: THE SCAR OF THE WORLD` concluída e certificada.** Consulte [TERRO_FINAL_REPORT.md](TERRO_FINAL_REPORT.md) para a matriz completa de validação.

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
