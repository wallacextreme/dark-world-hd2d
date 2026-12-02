# ARCHITECTURE — HD-2D RPG Vertical Slice (Godot 4.4)

## Autoloads & Áudio (`res://autoload/`, `res://default_bus_layout.tres`)
- `EventBus.gd` — Sinais globais tipados (incluindo `camera_mode_changed`, `character_leveled_up`, `save_menu_requested`, `options_menu_requested`, `pause_menu_requested`, `global_menu_closed`, `arena_match_started`, `arena_match_won`, `colosseum_menu_requested`, `bestiary_menu_requested`, `time_of_day_changed`, `leader_changed`, `chest_opened`, `item_bought`, `dialogue_finished`, `quest_updated`, `quest_completed`).
- `TimeOfDayManager.gd` — Ciclo dinâmico Dia/Noite (`NIGHT` padrão, `DAWN`, `DAY`, `DUSK`) em Valenfort e Estrada do Crepúsculo (`[T]` ou Menu Opções), ajustando luzes, emissões de janelas e `HD2DPostGradeLayer`.
- `GameManager.gd` — Máquina de estados (`TITLE`, `EXPLORATION`, `DIALOGUE`, `MENU..PAUSE`, `SCENE_TRANSITION`), persistência de party de 4 heróis (`vael`, `lyra`, `kael`, `sera`) com `active_leader_index` e troca por `Tab`, inventário, `spells_db` (`15` magias), `CameraMode`, `playtime_seconds`, `arena_cleared_tiers`, `arena_claimed_rewards`, `arena_rank_title`, `opened_chests`, `unlocked_regions`, `solved_puzzles`, `defeated_bosses` e `ultra_graphics`.
- `QuestManager.gd` — Máquina de estados de missões (`AVAILABLE`, `ACTIVE`, `READY_TO_TURN_IN`, `COMPLETED`), `4` quests (`q_main_ruins`, `q_side_forja`, `q_side_chests`, `q_side_colosseum`), objetivos dinâmicos por evento e serialização para `SaveManager`.
- `AudioManager.gd` — 3 buses (`Master`, `BGM`, `SFX` via `default_bus_layout.tres`), 2 players BGM com crossfade + `LOOP_FORWARD` (`8` trilhas em `assets/audio/music/`), 8 players SFX (`27` `.wav` em `assets/audio/`, incluindo `ui_talk` e `quest_complete`), `rain_loop.wav` e persistência em `user://settings.cfg`.
- `SaveManager.gd` — Serialização JSON versionada (`save_version=1`) em 3 slots (`user://saves/slot_1..3.json`), incluindo progresso do Coliseu, missões de `QuestManager` e retrocompatibilidade para saves com party de 2 heróis.
- `SceneTransition.gd` — `CanvasLayer` (`layer=100`) com fade-to-black, `CameraToast`, `QuestToast`, camada `HD2DPostGradeLayer` (`layer=0`), `DialogueLayer`, `QuestTrackerLayer`, camada `GlobalMenus` (`layer=90`: `SaveLoadMenu`, `OptionsMenu`, `PauseMenu`, `QuestJournal`, `BestiaryMenu`), e suíte E2E (`--qa-gate=8..22`).

## Scripts, Dados & Shaders (`res://scripts/` & `res://shaders/`)
- `scripts/data/`: `EquipmentData.gd` (`25` `.tres`), `CharacterData.gd` (EXP/Level Up + magias), `EnemyData.gd` (`15` `.tres`), `SpellData.gd` (`15` `.tres`, incluindo `Category.REVIVE` e `debuff_def_turns`), `ArenaRegistry.gd` (`6` Tiers progressivos).
- `scripts/utils/AssetManifest.gd` — Leitor de `res://assets/asset_manifest.json` (`4` heróis, NPCs e `5` inimigos LPC reais, `lobo_magitek`, `colosso_magitek` + `7` sprites pixel art do Coliseu).
- `scripts/world/`: `DioramaMaterials.gd` (mapeamento PBR world-space triplanar + decals/materiais de interiores/Vila/Ruínas/Coliseu), `FlickerLight.gd`, `DoorPortal.gd`, `TreasureChest.gd`, `SaveCrystal.gd`, `ArenaCrowd.gd`.
- `scenes/dungeon/`: `LeverSwitch.gd`, `RuinsPuzzleController.gd`, `HealingCrystal.gd`, `StoneTablet.gd`, `SpinGear.gd`, `BossEncounterTrigger.gd`.
- `shaders/`: `wet_cobblestone.gdshader`, `realistic_water.gdshader`, `wind_foliage.gdshader` (alpha-scissor), `sprite_flash.gdshader` (`shadows_disabled`, `hit_flash_*`, `rim_aura_*`), `vignette.gdshader`, `hd2d_post_grade.gdshader`, `god_ray.gdshader`, e `shaders/vfx/` (`vfx_erosion_energy`, `vfx_slash_arc`, `vfx_break_shatter`, `vfx_status_aura`).
- `scenes/vfx/`: `VFXController.tscn/.gd` (10 malhas Blender 3D em `assets/models/vfx/*.glb`, orçamento <= 1 luz dinâmica com sombra no Ultra e 0 no Leve `F1`) e `StatusAuraVisual.gd`.

## Cenas Principais (`res://scenes/` & `res://ui/`) & Exportação
- `scenes/ui/TitleScreen.tscn` (`TitleScreen.gd`, `main_scene`) — Diorama ao vivo de Valenfort com bypass para `--qa-gate=6/8..22`.
- `scenes/world/MainWorld.tscn` (`MainWorld.gd`) — **Vila de Valenfort**, com `SaveCrystal`, árvores alpha-scissor, poças localizadas e `Decal`s de AO/musgo.
- `scenes/world/OutskirtsRoad.tscn` (`OutskirtsRoad.gd`) — **Estrada do Crepúsculo**.
- `scenes/world/MagitekRuins.tscn` (`MagitekRuins.gd`) — **Ruínas Magitek** (`Colosso Magitek MK-IV`) com decals de desgaste e exposição calibrada.
- `scenes/world/ColosseumArena.tscn` (`ColosseumArena.gd`) — **Coliseu dos Campeões** (areia periódica golden-ochre, 9 `.glb` com `colosseum_exit_arch.glb` e parapeito `1.65m`, plateia em degraus `ArenaCrowd`, god-rays `god_ray.gdshader`, decals).
- `scenes/interiors/` (`InteriorScene.gd`): `InteriorInn.tscn`, `InteriorBlacksmith.tscn`, `InteriorLibrary.tscn`.
- `scenes/characters/`: `Player.tscn` (líder dinâmico + trilha de seguidores), `PartyFollower.tscn`, `NPC.tscn` (árvores de diálogo + marcadores `!`/`?`), `HD2DCamera.gd`.
- `scenes/battle/`: `BattleManager.gd` (4 heróis, Boost `BP 0..3`, 4 Poderes Latentes + Cut-In, `start_arena_match`, `start_terro_encounter`, `REVIVE`, debuff de DEF, Renascimento Solar), `BossSkillSequencer.tscn/.gd`, `CombatantNode.tscn`, `FloatingDamage.tscn`, `EnemyVFXLibrary.gd`, `SpellVFX.gd`.
- `ui/`: `BattleHUD.tscn` (4 cards + Boost BP `-/+` + badges de status + `BtnReturnLobby`), `LatentCutIn.tscn/.gd` (`layer=25`), `BestiaryMenu.gd` (`N` — Bestiário & Laboratório VFX 3D com aba `Heróis`), `ColosseumMenu.tscn`, `DialogueBox.tscn` (retratos `96x96` em `assets/ui/portraits/`), `QuestJournal.tscn` (`J`), `QuestTrackerHUD.tscn`, `EquipmentMenu.tscn` (`I`), `ShopMenu.tscn`, `WorldMap.tscn` (`M`), `SaveLoadMenu.tscn`, `OptionsMenu.tscn`, `PauseMenu.tscn` (`Esc`), `NotificationPopup.tscn`, `DebugOverlay.tscn` (`F1`), `hd2d_theme.tres`.
- `export_presets.cfg` & `builds/DarkWorldHD2D_Windows/` — Preset Windows Desktop (`embed_pck=true`, `app_icon.png`), `DarkWorldHD2D.exe`, `LEIA-ME.txt` e `CREDITS.txt`.
