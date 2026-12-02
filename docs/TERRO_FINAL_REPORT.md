# TERRO: THE SCAR OF THE WORLD — RELATÓRIO FINAL DE ENTREGA (v1.2.0)

**Branch:** `feature/terro-procedural-expeditions`  
**Base Anterior:** `main` @ `7ac97d5` (`v1.1.0`)  
**Engine & Ambiente:** Godot `4.4.1.stable` (Forward+ / Direct3D 12 em Intel UHD Graphics 630)  
**Regra de Zero Regressão:** **100% cumprida** — campanha principal, Coliseu, UI/Mouse Hotfix v1.1 e save legado `v1` preservados integralmente.

---

## 1. Resumo Executivo & Números da Expansão

- **Estruturas Exploráveis:** **2** megaestruturas independentes (**O Fosso** — 150 níveis de descida; **A Torre** — 150 níveis de ascensão) = **300 níveis procedurais** agrupados em **30 regiões temáticas** (15 Fosso + 15 Torre).
- **Determinismo & Desempenho de Geração:** Seed mixer próprio em `TerroSeed.gd` sem alterar o RNG global; `TerroGenerator.gd` gera e valida via BFS anti-softlock todos os **300 andares** em **~225 ms** médios (`~0.75 ms/andar`, `0` fallbacks em condições normais, além de fallbacks determinísticos validados para todas as 30 regiões).
- **Chefes & Relíquias:**
  - **30 `.tres` de Chefes Regionais** (`terro_boss_fosso_r01..r15` e `terro_boss_torre_r01..r15`), com **4 folhas pixel-art `128x128` (`512x512` + mapas emissivos)** exclusivas para os Guardiões da Região 1 (**Vigia da Fenda**, **Colosso de Bronze**) e os **2 Chefes Supremos do Andar 150** (**Malakor, Soberano do Abismo** e **Aurelion, Guardião do Ápice**).
  - **30 `.tres` exclusivos de Equipamentos/Relíquias** (`terro_fosso_r01..r15_relic`, `terro_torre_r01..r15_relic`), distribuídos entre `WEAPON`, `ARMOR` e `RELIC`, concedidos de forma idempotente no primeiro triunfo regional.
- **Kits Visuais Modulares 3D:** **5 kits do Fosso** (`fosso_kit_cavern`, `fosso_kit_fungal`, `fosso_kit_forge`, `fosso_kit_crypt`, `fosso_kit_abyss`) e **5 kits da Torre** (`torre_kit_marble`, `torre_kit_library`, `torre_kit_skybridge`, `torre_kit_clockwork`, `torre_kit_celestial`), combinando modelos `.glb` criados no Blender 5.3, texturas PBR Sobel, recorte sul (`0.44m` cutaway), partículas `CPUParticles3D` por bioma e pós-processamento HD-2D com UI isolada em `CanvasLayer >= 14`.
- **Combate Escalonado & Modificadores:** `TerroDifficulty.gd` + `BattleManager.start_terro_encounter()` com clonagem `duplicate(true)` sem mutar `.tres`, 10 modificadores (`Blindado`, `Vampírico`, `Arcano`, `Frenético`, `Protetor`, `Amaldiçoado`, `Incendiado`, `Congelante`, `Instável`, `Regenerativo`) e Bênçãos da Ressonância Celestial (`bl_atk`, `bl_mag`, `bl_def`, `bl_break`, `bl_hp`, `bl_mp`).
- **Persistência v1 → v2 & Segurança:** `SaveManager.gd` (`SAVE_VERSION = 2`) com `migrate_save_dict()`, gravação atômica (`.tmp` + `.bak`), recuperação automática de corrupção primária, Checkpoints a cada 5 andares e retomada exata de andar/posição.
- **Trilhas Sonoras & Presets UHD 630:** 3 novas trilhas 16-bit WAV em loop (`bgm_terro_sanctuary.wav`, `bgm_terro_fosso.wav`, `bgm_terro_torre.wav`) + 100% das 30 regiões validadas em disco; preset **Ultra** (`78.47 ms/frame`) vs **Leve** (`28.43 ms/frame`) medidos na Intel UHD Graphics 630.

---

## 2. Matriz Completa de Quality Gates (Todos Exit Code `0` / `0` Erros)

| Suíte | Escopo Validado | Resultado |
| :--- | :--- | :---: |
| `terro_qa_gate1.gd` | Contratos `TerroCatalog` (30 regiões), 300 IDs, determinismo `TerroSeed`, BFS `TerroFloorData` e isolamento `TerroProgressState` | ✅ Exit `0` |
| `terro_qa_gate3.gd` | Estresse 300/300 andares + 200 seeds extras + 30 fallbacks + não-interferência no RNG global | ✅ Exit `0` |
| `terro_qa_gate6_7.gd` | 30 Chefes `.tres`, 30 Relíquias únicas, curvas monotônicas `TerroDifficulty`, zero mutação `.tres`, 10 kits e 300 encontros | ✅ Exit `0` |
| `terro_qa_gate8.tscn` | Migração do backup real `v1` (`slot_1.json`), escrita atômica `.bak`, recuperação de corrupção e 30 áudios BGM | ✅ Exit `0` |
| `--qa-gate=6, 8, 9, 10, 11, 12, 13, 14, 15` | Regressão integral Sprint 1..8 (Vila, Interiores, Ruínas Magitek, Colosso, Câmera, Save/Load, Coliseu, 4 Heróis, Quests) | ✅ `9/9` Exit `0` |
| `--qa-gate=16` | Hotfix v1.1 (UI alto contraste, magias da Lyra, mouse completo, prompt 3D único) | ✅ Exit `0` |
| `--qa-gate=17` | Santuário de Terro, NPCs Veyra/Kaelen, `TerroSanctuaryMenu`, `WorldMap` e primeiros andares Fosso/Torre | ✅ Exit `0` |
| `--qa-gate=18` | Vertical Slices completos Fosso R1 & Torre R1 (Baús, Mecanismos, Altares, *Vigia da Fenda*, *Colosso de Bronze*) | ✅ Exit `0` |
| `--qa-gate=19` | Torre Andar 25 sem regressão no Coliseu + Chefes Supremos Andar 150 (*Malakor Fase 2* e *Aurelion*) + relíquias únicas | ✅ Exit `0` |
| `--qa-gate=20` | Audio `bgm_terro_fosso`, Checkpoint 15, save v2 + reload no andar (`0.000m` desvio) e benchmark Ultra vs Leve UHD 630 | ✅ Exit `0` |
| `verify_sprint7_metrics.py` | Auditoria numérica de exposição (`white_blowout <= 0.12%` em todas as cenas) e paletas curadas de chefes | ✅ Exit `0` |
| **Binário Exportado `DarkWorldHD2D.exe`** | Execução direta do executável Windows v1.2 em `--qa-gate=16` e `--qa-gate=20` | ✅ Exit `0` |

---

## 3. Artefatos de Backup & Rollback

- **Snapshot externo pré-Terro:** `C:\Users\Usu\Documents\Workspace 2026\dark_world_backups\terro_pre_implementation_20261201_160954` (`repo.bundle`, `source_snapshot/`, `user_saves_backup/saves/slot_1.json`).
- **Instruções de reversão:** documentadas em [TERRO_ROLLBACK.md](TERRO_ROLLBACK.md).
- **Executável Windows v1.2.0:** `builds/DarkWorldHD2D_Windows/DarkWorldHD2D.exe` (`111,684,016 bytes`, `.pck` embutido).
