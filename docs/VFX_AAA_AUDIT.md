# VFX AAA HD-2D — AUDITORIA TÉCNICA DO PIPELINE (FASE 0)

**Data:** 2026-12-02  
**Projeto:** Dark World HD-2D (`Godot Engine 4.4.1 Forward+` / `--rendering-driver d3d12`, Blender 5.3)  
**Branch:** `feature/terro-procedural-expeditions`  
**Status da Working Tree na Auditoria:** Sem alterações em arquivos de produção (`docs/.gdignore` e `references/.gdignore` ativos).

---

## 1. Pipeline Atual de VFX, Shaders e Iluminação

### 1.1 `scenes/battle/BattleManager.gd`
- **Comandos de Combate:** `submit_qa_command(action_type, skill_id, target)` e fluxo principal via `BattleHUD.command_selected` executando `attack`, `magic`, `limit`, `defend` e `enemy_attack`.
- **Ciclo de Chefes (Gate 10):** `_perform_boss_turn` incrementa `_boss_turn_counter`, ativa `boss.is_charging_ultimate = true`, emite `EventBus.boss_charging_started` e permite interrupção por **BREAK!** em `_apply_damage_to_enemy` (`ATAQUE INTERROMPIDO! BREAK!`).
- **Hitstop Atual:** `_trigger_break_hitstop()` usa `Engine.time_scale = 0.05` + `get_tree().create_timer(0.15, true, false, true)` restaurando `Engine.time_scale = 1.0`. Não possui *watchdog* global em `_handle_victory` / `_handle_defeat` para `limit` ou hitstops futuros, nem há suporte ainda a **BP (Boost Points)** ou **Poderes Latentes** por herói.
- **Bestiário:** Chamadas diretas para `BestiaryManager.record_encounter`, `record_attack_seen`, `record_weakness`, `record_phase2_seen` e `record_defeat` (incluindo em `_perform_limit_break`), que precisam permanecer intactas para o Gate 21.

### 1.2 `scenes/battle/CombatantNode.gd` & `shaders/sprite_flash.gdshader`
- **Visual do Sprite (`CombatantNode.gd`):** `SpriteMesh` (`MeshInstance3D` com `QuadMesh`, `cast_shadow = SHADOW_CASTING_SETTING_ON`) e `ShaderMaterial` com `sprite_flash.gdshader`.
- **Contrato `sprite_flash.gdshader`:**
  - `render_mode cull_disabled, depth_draw_opaque, shadows_disabled;`
  - Parâmetros existentes preservados: `albedo_tex`, `emissive_tex`, `has_emissive`, `emissive_tint`, `emissive_strength`, `hframes`, `vframes`, `current_frame`, `flip_h`, `full_billboard`, `cell_pixels`, `flash_color`, `flash_amount`, `aura_color`, `aura_intensity`, `broken_tint`, `alpha_scissor`.
  - **Nota Crítica sobre Sombras Dinâmicas:** o quad usa `SHADOW_CASTING_SETTING_ON` e `discard` por `alpha_scissor = 0.5`, permitindo que luzes dinâmicas de combate projetem silhuetas recortadas no piso 3D enquanto `shadows_disabled` evita auto-sombreamento indesejado no sprite. Porém, falta `hit_flash_amount`/`hit_flash_color` separado e parâmetro dedicado `rim_aura_strength`/`rim_aura_color` para **Boost / Poder Latente** sem colidir com `aura_intensity`.
- **Contagem de Assets Existentes (Verificada):**
  - `res://assets/sprites/`: **19** pares `*_sheet_v2.png` + `*_emissive_v2.png` (grades `7x4`).

### 1.3 `scenes/battle/SpellVFX.gd` & `scenes/battle/EnemyVFXLibrary.gd`
- **`SpellVFX.gd`:** 17 métodos estáticos (`play_weapon_slash`, `play_fire`, `play_thunder`, `play_cure`, `play_weakness_sparks`, `play_limit_break`, `play_boss_plasma`, `play_boss_aether_cannon`, `play_ice`, `play_buff_shield`, `play_arcane_storm`, `play_glacial_fury`, `play_meteor`, `play_phoenix_flame`, `play_dagger_rain`, `play_revive`, `play_solar_judgment`). Usa primitivos simples (`BoxMesh`, `SphereMesh`, `GPUParticles3D`, `OmniLight3D` sem sombra dinâmica). **Lacuna:** nenhuma malha Blender 3D de erosão nem escalonamento por **Boost BP**.
- **`EnemyVFXLibrary.gd`:** `PRESETS` com **14** IDs (`fx_claw_rend`..`fx_corrupted_rift`), reproduzindo `telegraph_ring.png` (64x64) + **14** flipbooks `576x96` (6 quadros `96x96`) + `CPUParticles3D` escalado por `GameManager.ultra_graphics` + `OmniLight3D` (`shadow_enabled = false`). Total em `res://assets/vfx/`: **15** arquivos PNG verificados.

### 1.4 `scenes/characters/HD2DCamera.gd`
- Modos suportados via tecla **`C`**: `HD2D_CLASSIC`, `ISOMETRIC` (`Q`/`E` na exploração) e `TOP_DOWN`.
- Métodos de combate: `transition_to_battle`, `return_to_exploration`, `zoom_to_point`, `add_trauma`.
- **Lacuna:** Falta `trigger_action_focus(target_pos, intensity, duration)` (aproximação suave + leve órbita e retorno à câmera atual da arena sem sobrescrever permanentemente `_anchor_pos`) e `trigger_screen_shake(strength, duration)`.

### 1.5 `ui/BattleHUD.gd` & `ui/BestiaryMenu.gd`
- **`BattleHUD.gd`:** Gerencia `CommandPanel` (`BtnAttack`, `BtnMagic`, `BtnLimit`, `BtnDefend`), `PartyCards`, `EnemyOverlay`, `BossBarPanel` e banners (`PhaseBanner`). Ainda não possui indicador de **BP (0..5)** / nível de Boost selecionado (`0..3`) por herói, botões `[+ BP]` / `[- BP]`, nem ícones persistentes de status ativos sobre as barras/cards.
- **`BestiaryMenu.gd`:** Palco 3D isolado (`SubViewport own_world_3d = true`, `UPDATE_DISABLED` quando fechado), atalho `L` / `PauseMenu`, modos `Estúdio: ON/OFF` e preview dos `EnemyAttackData`. Pronto para receber seletor de `Boost: 0..3`, botão `▶ Testar BREAK Shatter` e aba `[Heróis — Poderes Latentes]` na Fase 5.

### 1.6 Pós-Processamento, Iluminação de Mundo & Ciclo Dia/Noite
- **`shaders/hd2d_post_grade.gdshader`:** Montado via `SceneTransition._post_grade_layer` (`layer = 0`), com presets `village_night`, `interior_warm`, `colosseum_sunset`, `ruins_magitek`, `outskirts`, `title`.
- **`shaders/god_ray.gdshader`:** Volumetria leve (`blend_add`, Fresnel + streaks) para fachos solares/mágicos.
- **`scenes/world/MainWorld.gd` & `OutskirtsRoad.gd`:** Mantêm `DirectionalLight3D` (`light_energy = 0.58`, sombra habilitada), `StreetLights` (`FlickerLamp_0..8`), `RainParticles` e `WorldEnvironment` (ACES + glow). A adição de `TimeOfDayManager` mantendo **`NIGHT` como estado inicial padrão** garante **100% de compatibilidade** com as medições existentes de `verify_sprint7_metrics.py` e QA gates `6..21`.
- **Atalhos Atuais (`project.godot`):** `WASD`/Setas, `Esc`/`X`, `I` (Equip), `B`, `K` (Limit), `F1` (Qualidade Ultra/Leve / DebugOverlay), `M` (Mapa), `C` (Câmera), `Q`/`E` (Rotação Isométrica na exploração), `J` (Missões), `Shift` (Líder), `L` (Bestiário).  
  **Atenção de Input:** `Q` e `E` são usados em `HD2DCamera.gd` para rotação isométrica **quando `GameManager.camera_mode == CameraMode.ISOMETRIC`**. Em combate (`GameState.BATTLE`), ajustar Boost com `Q` (diminuir BP) / `E` (aumentar BP) + botões na tela evita qualquer conflito na exploração! E a tecla **`T`** está 100% livre para o Ciclo Dia/Noite (`cycle_time_of_day`).

---

## 2. Matriz de Compatibilidade (Zero Regressão Gates `6..21`)
- Todos os métodos públicos existentes de `SpellVFX.gd`, `EnemyVFXLibrary.gd`, `CombatantNode.gd`, `HD2DCamera.gd`, `BattleManager.gd` e `BattleHUD.gd` serão mantidos com parâmetros padrão opcionais.
- `TimeOfDayManager` inicia em `NIGHT` sem mutar a cena `MainWorld`/`OutskirtsRoad` na carga inicial.
- `boost_level = 0` é o padrão em `BattleManager` quando nenhum input de Boost for acionado.
- Orçamento GPU **Intel UHD Graphics 630**: máximo **1** `OmniLight3D` com `shadow_enabled = true` por vez no modo Ultra e **0** no modo Leve (`F1`), partículas reduzidas em 50% no modo Leve e limite `<= 64` no Ultra.
