# TERRO: THE SCAR OF THE WORLD — FASE ZERO AUDIT

**Data da Auditoria:** 2026-12-01  
**Workspace:** `c:\Users\Usu\Documents\Workspace 2026\Dark World`  
**Branch Base:** `main` @ `7ac97d5` (`v1.1.0`)  
**Branch de Trabalho:** `feature/terro-procedural-expeditions`  
**Backup Externo:** `C:\Users\Usu\Documents\Workspace 2026\dark_world_backups\terro_pre_implementation_20261201_160954`  

---

## 1. Ambiente & Ferramentas Confirmadas

| Item | Versão / Caminho Real | Observação |
| :--- | :--- | :--- |
| **Godot Engine** | `4.4.1.stable.official.49a5bc7b6` (`tools/godot/Godot_v4.4.1-stable_win64_console.exe`) | Forward+, `rendering_device/driver.windows="d3d12"`, GPU Intel UHD Graphics 630 |
| **Comando de Execução** | `tools/godot/Godot_v4.4.1-stable_win64_console.exe --rendering-driver d3d12 --path .` | Uso obrigatório de D3D12 neste hardware |
| **Blender** | `5.3` (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`) | Para kits modulares 3D (5 Fosso + 5 Torre) em Etapas 3–5 e 9 |
| **Assets & Ignorados** | `docs/.gdignore` ativo | Protege `docs/` contra importação indevida no `.pck` |
| **Saves Reais do Usuário** | `%APPDATA%\Godot\app_userdata\Dark World HD-2D\saves\slot_1.json` (`3265 bytes`) | Protegido e copiado para `user_saves_backup/` |

---

## 2. Mapa Real da Arquitetura Local (Fonte da Verdade)

### 2.1 `project.godot` e Autoloads (6 Singletons)
- Cena inicial: `res://scenes/ui/TitleScreen.tscn`
- Resolução base: `1280x720`, stretch `canvas_items` / `expand`, `default_texture_filter=0` (pixel-art nearest).
- Autoloads:
  1. `EventBus` (`autoload/EventBus.gd`): barramento de sinais tipados (`battle_requested`, `battle_finished`, `equipment_changed`, `notification_requested`, `state_changed`, `world_map_requested`, `boss_defeated`, `camera_mode_changed`, `arena_match_started`, `arena_match_won`, etc.).
  2. `GameManager` (`autoload/GameManager.gd`): enum `GameState` (`TITLE, EXPLORATION, DIALOGUE, MENU, PAUSE, BATTLE_TRANSITION, BATTLE, VICTORY, DEFEAT, SHOP, WORLD_MAP, SCENE_TRANSITION`), `CameraMode` (`HD2D_CLASSIC, ISOMETRIC, TOP_DOWN`), `party: Array[CharacterData]` (4 heróis: Vael, Lyra, Kael, Sera), `inventory`, `party_hp/mp`, `gold`, `unlocked_regions`, `solved_puzzles`, `defeated_bosses`, `arena_cleared_tiers`, `ultra_graphics`, sistema de `active_interactable` com raio `2.30`.
  3. `AudioManager` (`autoload/AudioManager.gd`): 8 players SFX (`SFX_POOL_SIZE`), `AmbiencePlayer` (`rain_loop`), crossfade duplo `BGMPlayerA`/`BGMPlayerB`, buses `Master`, `BGM`, `SFX`, persistência `user://settings.cfg`.
  4. `SaveManager` (`autoload/SaveManager.gd`): `SAVE_VERSION = 1`, `MAX_SLOTS = 3` (`user://saves/slot_1..3.json`). **Contrato crítico:** `_read_raw_slot()` atualmente rejeita estritamente `int(d.get("save_version", 0)) != SAVE_VERSION`.
  5. `QuestManager` (`autoload/QuestManager.gd`): `q_main_ruins` + 3 secundárias, escuta `EventBus` para atualizar objetivos automaticamente.
  6. `SceneTransition` (`autoload/SceneTransition.gd`): `CanvasLayer` (`layer = 100`), `FadeRect` (`mouse_filter = IGNORE`), `GlobalMenus` (`layer = 90`), `DialogueLayer` (`layer = 80`), `QuestTrackerLayer` (`layer = 12`), `HD2DPostGradeLayer` (**`layer = 0`**, oculto em menus tela cheia), mais o executor dos QA Gates `--qa-gate=8..16`.

### 2.2 Sistema de Combate (`BattleManager.gd`, `CombatantNode.gd`, `BattleHUD.gd`)
- **`BattleManager.gd`**:
  - Gerencia ATB Wait, `_action_queue`, `_ready_hero_queue`, fraquezas, escudos, BREAK (`Engine.time_scale = 0.05` hitstop por `0.15s` com restauração em `_exit_tree()`, `_handle_victory()`, `_handle_defeat()` e `finish_battle_return()`), Limit Break, fases de chefe e drops.
  - Fluxos existentes: `start_battle()`, `start_boss_battle(custom_boss = null)`, `start_arena_match(tier_data)`.
  - `_spawn_combatants()` posiciona 4 heróis via `HeroSlot0..3` (com fallback escalonado) e inimigos via `EnemySlot0..2`, adicionando `ArenaEnemyFillLight` (`shadow_enabled = false`) dinamicamente.
  - `_handle_victory()` trata `_is_arena_battle` separadamente do fluxo padrão; no caso de `_is_boss_battle` comum (linha 952), a string de notificação atualmente cita hardcoded `"O Colosso Magitek MK-IV foi destruído!"` (deverá ser generalizada aditivamente na Etapa 6 usando o nome real do chefe).
- **`CombatantNode.gd`**:
  - `setup_hero(data, start_pos)` e `setup_enemy(data, start_pos)` com `SpriteMesh` + `sprite_flash.gdshader`, `active_weaknesses`, `def_buff_turns`, `atk_buff_turns`, `def_debuff_turns`.
- **`BattleHUD.gd`**:
  - Máquina de estados `MenuState { NONE, MAIN, MAGIC, TARGET }`, lista de magias dentro de `ScrollContainer` (`SubmenuScroll`), alvo 3D clicável e cards flutuantes de inimigos.
- **Resources Existentes:**
  - `characters/`: 4 (`vael`, `lyra`, `kael`, `sera`).
  - `enemies/`: 15 (`soldado_imperial`, `lobo_magitek`, `arqueiro_imperial`, `automato_bronze`, `espectro_eter`, `mago_sombrio`, `colosso_magitek`, + 6 chefes do Coliseu + `arena_spore` etc.).
  - `items/`: 25 `EquipmentData`.
  - `spells/`: 15 `SpellData`.

### 2.3 Exploração, Câmera, Mundo e Persistência UI
- **`Player.gd`**: movimentação relativa à câmera, trilha circular `TRAIL_MAX_POINTS = 200` com 3 `PartyFollower` (`FOLLOWER_SPACING = 1.05`), troca de líder com `Tab`, clique esquerdo 3D no `active_interactable` próximo, `random_encounters_enabled` por passos (`encounter_step_distance = 24.0`).
- **`HD2DCamera.gd`**: modos `HD2D_CLASSIC`, `ISOMETRIC` (passos de 90° em `Q`/`E`) e `TOP_DOWN`, DOF prático configurável e `transition_to_battle()` / `return_to_exploration()`.
- **`MainWorld.gd`, `OutskirtsRoad.gd`, `MagitekRuins.gd`, `ColosseumArena.gd`**: aplicam `DioramaMaterials.new().apply_recursive(...)`, posicionam player em `SpawnPoints/<spawn_id>` (ou `GameManager.pending_world_pos`), configuram `battle_manager` e presets `set_quality_preset(ultra)` + `SceneTransition.set_post_grade_preset(...)`.
- **`WorldMap.gd`**: array constante `REGIONS` com pins normalizados (`pin_norm`).
- **`SaveLoadMenu.gd`**: exibe os 3 slots do `SaveManager` com resumo da party, região, ouro, tempo de jogo e chefes.
- **`AssetManifest.gd` & `DioramaMaterials.gd`**: carregamento centralizado de spritesheets via `res://assets/asset_manifest.json` e materiais PBR triplanares / custom shaders (`shaders/*.gdshader`).

---

## 3. Baseline QA Verificado (Pré-Implementação)

Todos os 10 gates existentes executados em sequência com `--rendering-driver d3d12`:

| QA Gate | Escopo | Exit Code | Tempo | Script Errors | Evidência |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `--qa-gate=6` | Sprint 1/2 Vila & Batalha base | `0` | `22.3s` | `0` | `GATE 6 COMPLETE.` |
| `--qa-gate=8` | Sprint 3 Interiores, Loja, Equip, Mapa | `0` | `33.4s` | `0` | `GATE 8 SPRINT 3 E2E COMPLETE.` |
| `--qa-gate=9` | Sprint 3.5 Áudio & Transições | `0` | `15.2s` | `0` | `GATE 9 SPRINT 3.5 COMPLETE.` |
| `--qa-gate=10` | Sprint 4 Estrada, Ruínas, Puzzle, Colosso | `0` | `54.4s` | `0` | `GATE 10 SPRINT 4 E2E COMPLETE.` |
| `--qa-gate=11` | Sprint 5 Câmeras C/Q/E & Pós-Processamento | `0` | `69.5s` | `0` | `GATE 11 SPRINT 5 E2E COMPLETE.` |
| `--qa-gate=12` | Sprint 6 Title, 3 Slots Save/Load, Pausa | `0` | `53.4s` | `0` | `GATE 12 SPRINT 6 E2E COMPLETE.` |
| `--qa-gate=13` | Coliseu dos Campeões (6 Tiers) | `0` | `189.6s` | `0` | `GATE 13 COLOSSEUM ARENA E2E COMPLETE.` |
| `--qa-gate=14` | Sprint 7 Auditoria Visual AAA (Ultra/Leve) | `0` | `106.9s` | `0` | `GATE 14 SPRINT 7 AAA VISUAL AUDIT COMPLETE.` |
| `--qa-gate=15` | Sprint 8 4 Heróis, Seguidores, Quests, REVIVE | `0` | `43.4s` | `0` | `GATE 15 SPRINT 8 COMPLETE.` |
| `--qa-gate=16` | Hotfix v1.1 Alto Contraste, Lyra, Mouse, Prompt 3D | `0` | `45.4s` | `0` | `GATE 16 HOTFIX V1.1 COMPLETE.` |
| `verify_sprint7_metrics.py` | White-blowout < 2% + Paleta Bosses | `0` | — | `0` | 8 screenshots + 7 bosses `[OK]` |

**Falhas preexistentes:** Nenhuma (`0` falhas nos 10 gates e na auditoria numérica).

---

## 4. Riscos Identificados e Contratos de Integração para Terro

1. **Separação Estrita de Combate (`BattleManager.gd`):** Terro **nunca** deve chamar `start_arena_match()`. Na Etapa 6 será adicionada API aditiva `start_terro_encounter(...)` mantendo `_is_arena_battle = false`, além de generalizar o título/texto da notificação de chefe para não exibir `"Colosso Magitek MK-IV"` em chefes de Terro.
2. **Não Mutação de `.tres` de Inimigos (`TerroDifficulty`):** Ao escalonar atributos de `EnemyData` por andar/região/modificador (Etapas 6–7), usar obrigatoriamente `duplicate(true)` em runtime para preservar os recursos compartilhados do mundo principal e do Coliseu.
3. **Camada de UI (`HD2DPostGradeLayer`):** Todas as UIs novas de Terro devem residir em `CanvasLayer` com `layer >= 10` (`14` para HUD de expedição, `50` para telas modais do Santuário/Bênçãos/Checkpoint) e seguir o `hd2d_theme.tres` (alto contraste grafite/marfim/dourado).
4. **Migração Segura de Saves (`SaveManager.gd`):** O formato atual é `SAVE_VERSION = 1` e rejeita versões diferentes. Na Etapa 8, migrar explicitamente v1 → v2 preservando party/inventário/quests/coliseu e adicionando `world.terro_progress`, com backup pré-escrita e escrita atômica via arquivo temporário.
5. **Proteção de Classes e Escaneamento Godot:** Nunca copiar `.gd`/`.tscn`/`.tres` dentro de `res://` sem `.gdignore`. O backup fica estritamente fora do workspace.
6. **Hardware Alvo (Intel UHD 630):** Kits modulares em 3D (5 kits Fosso + 5 kits Torre no Blender) instanciando apenas o andar atual, respeitando preset Leve/Ultra (`F1`) e evitando excesso de `OmniLight3D` com sombra.
