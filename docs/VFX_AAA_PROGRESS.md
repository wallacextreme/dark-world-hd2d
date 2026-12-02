# VFX AAA HD-2D (BLENDER 3D, BOOST BP, CÂMERA & PODERES LATENTES) — PROGRESSO

**Projeto:** Dark World HD-2D (`Godot Engine 4.4.1 Forward+` / `--rendering-driver d3d12`, Blender 5.3)  
**Hardware Alvo:** Intel UHD Graphics 630 (Preset `F1` Ultra / Leve, `< 2.5%` white-blowout fora do flash de impacto)  
**Protocolo de Sessões:** Sessão 1 = Fases 0, 1 e 2 | Sessão 2 = Fases 3 e 4 | Sessão 3 = Fases 5 e 6  

---

## Quadro Geral das Fases

| Sessão | Fase | Título | Status | Gate | Commit |
| :---: | :---: | :--- | :---: | :--- | :--- |
| **Sessão 1** | **0** | Auditoria Técnica (`docs/VFX_AAA_AUDIT.md`) | ✅ Concluída | **Gate 0 APROVADO** (0 arquivos de produção alterados) | `644eafa` |
| **Sessão 1** | **1** | Malhas 3D Blender (`10 .glb`), Shaders VFX (`4`) & `VFXController.tscn` | ✅ Concluída | **Gate 1 APROVADO** (`vfx_aaa_gate1.tscn` + `bestiary_qa_gate2.tscn` OK) | `da335ca` |
| **Sessão 1** | **2** | Sombras Dinâmicas dos `Sprite3D` & Ciclo Dia/Noite (`T` + `TimeOfDayManager`) | ✅ Concluída | **Gate 2 APROVADO** (`vfx_aaa_gate2.tscn` + Dusk `0.0%` / Day `0.436%` blowout + Regressão `--qa-gate=6,10,16,21` OK) | `90ebf37` |
| **Sessão 2** | **3** | Sistema Boost (`BP`), Câmera Cinematográfica & `BREAK` Shatter + Hitstop | ✅ Concluída | **Gate 3 APROVADO** (`vfx_aaa_gate3.tscn`: Boost Lv.3, BREAK 2 escudos, Hitstop 0 leaks) | `f6fab14` |
| **Sessão 2** | **4** | Poderes Latentes (`4` Heróis + Cut-In), Auras de Status & `BossSkillSequencer` | ✅ Concluída | **Gate 4 APROVADO** (`vfx_aaa_gate4.tscn` + Regressão `--qa-gate=6,10,13,15,16,19,21` OK) | `64d9030` |
| **Sessão 3** | **5** | Estúdio 3D do Bestiário como Laboratório VFX Triple-A | ✅ Concluída | **Gate 5 APROVADO** (`--qa-gate=21` OK sob D3D12) | `4feed9b` |
| **Sessão 3** | **6** | QA Visual AAA (`--qa-gate=22`), Regressão Total (`6..22`) & Reexportação `.EXE` | ✅ Concluída | **Gate 6 APROVADO** (`--qa-gate=6, 8..22` 16/16 OK + `.exe` v1.3.0.0) | HEAD (Fase 6) |

---

## Detalhamento — Sessão 1 (Concluída — Fases 0, 1 e 2)

### FASE 0 — Auditoria Técnica (`docs/VFX_AAA_AUDIT.md`)
- [x] Mapeamento completo de `BattleManager.gd`, `CombatantNode.gd`, `SpellVFX.gd`, `EnemyVFXLibrary.gd`, `HD2DCamera.gd`, `BattleHUD.gd`, `sprite_flash.gdshader`, `hd2d_post_grade.gdshader`, `god_ray.gdshader`, `AudioManager.gd`, `GameManager.gd`, `BestiaryMenu.gd`, `MainWorld.gd`, `OutskirtsRoad.gd`, 15 PNGs em `res://assets/vfx/` e 19 pares `7x4`.

### FASE 1 — Blender 5.3 + Shaders + `VFXController` (`da335ca`)
- [x] Criado `tools/generate_vfx_meshes.py` e exportadas **10 malhas `.glb`** UV-mapeadas (0..1) no **Blender 5.3** para `res://assets/models/vfx/` (`vfx_energy_pillar`, `vfx_slash_arc`, `vfx_shockwave_ring`, `vfx_nova_dome`, `vfx_ice_cluster`, `vfx_vortex_cone`, `vfx_rune_disc`, `vfx_beam_cylinder`, `vfx_break_shards`, `vfx_aura_shell`), creditadas em `ASSETS_CREDITS.md` (`CC0 1.0`).
- [x] Criados 4 shaders em `res://shaders/vfx/`: `vfx_erosion_energy.gdshader`, `vfx_slash_arc.gdshader`, `vfx_break_shatter.gdshader`, `vfx_status_aura.gdshader`.
- [x] Construídos `scenes/vfx/VFXController.tscn` + `VFXController.gd` com escalonamento `boost_level = 0..3`, limite de partículas `<= 64` no Ultra / `-50%` no modo Leve (`F1`) e orçamento rígido de no máximo **1 `OmniLight3D` dinâmica com `shadow_enabled = true`** simultânea.
- [x] Integrado em `SpellVFX.gd` e `EnemyVFXLibrary.gd` sem quebra de APIs; validado via `tools/vfx_aaa_gate1.tscn` e `tools/bestiary_qa_gate2.tscn` (`0` erros).

### FASE 2 — Sombras Dinâmicas dos `Sprite3D` & Ciclo Dia/Noite
- [x] Criado autoload `autoload/TimeOfDayManager.gd` com 4 períodos (`NIGHT` padrão preservando 100% os QA gates antigos, `DAWN`, `DAY`, `DUSK`), atalho **`T`** (`cycle_time_of_day` em `MainWorld.gd` e `OutskirtsRoad.gd`), integração com `FlickerLight.gd`, brilho de janelas (`DioramaMaterials`), `RainParticles`, presets `village_dawn/day/dusk` em `SceneTransition.gd` + badge top-right e seletor em `OptionsMenu.tscn/.gd`.
- [x] Validado `tools/vfx_aaa_gate2.tscn` sob `--rendering-driver d3d12`: sombras recortadas por alpha dos `Sprite3D` confirmadas em combate (`vfx_aaa_sprite_shadow_vfx.png`) e transições `DUSK` (`0.0%` blowout em `vfx_aaa_village_dusk.png`) e `DAY` (`0.436%` blowout em `vfx_aaa_village_day.png`).
- [x] Suíte de regressão `--qa-gate=6, 10, 16, 21` aprovada com `exit 0`; save `slot_1.json` (`3265 bytes`) restaurado intacto.

---

## Detalhamento — Sessão 2 (Concluída — Fases 3 e 4)

### FASE 3 — Boost BP (`0..3`), Câmera Cinematográfica & `BREAK` Shatter 3D
- [x] Gerados SFX originais em `assets/audio/` (`boost_charge_1..3.wav`, `break_shatter_aaa.wav`) via `tools/generate_vfx_sfx.py` com crédito `CC0 1.0` em `ASSETS_CREDITS.md`.
- [x] Ajustado `VFXController.gd` (`BOOST_HDR`, `erosion_progress >= 0.14`, opacidade controlada `<= 0.72`) para evitar núcleo branco estourado em Boost Lv.3.
- [x] Implementado Boost `BP` em `CombatantNode.gd`, `BattleHUD.tscn/.gd` (`- BP [Q]` / `+ BP [E]` + teclas `Q`/`E`/`R`, rótulo `Atacar [xN]`, pips `BP ◆◆◆○○` e tags `[DEF+]/[ATK+]/[QUEIM]/[VEN]/[REG]`) e `BattleManager.gd` (multi-hit `1+boost`, escalonamento mágico/cura/buff e `VFXController`).
- [x] Restrita rotação isométrica `Q`/`E` em `HD2DCamera.gd` apenas para `EXPLORATION`; adicionados `trigger_action_focus()` e `trigger_screen_shake()`.
- [x] Adicionado shatter 3D `break_shatter` + *hitstop* com *watchdog* de segurança em `BattleManager.gd` e guardião de cena em `EnemyVFXLibrary.gd`.
- [x] Validado `tools/vfx_aaa_gate3.tscn` sob `--rendering-driver d3d12`: **0 erros**, `vfx_aaa_boost_lv3_spell.png` e `vfx_aaa_break_shatter.png` inspecionados visualmente, `Engine.time_scale == 1.0` e `0` luzes/nós vazados.

### FASE 4 — Poderes Latentes + Cut-In, Auras de Status & `BossSkillSequencer`
- [x] Upgrade em `shaders/sprite_flash.gdshader` com uniforms `hit_flash_color`, `hit_flash_amount`, `rim_aura_color` e `rim_aura_strength` (sem afetar silhuetas do Bestiário) + método `set_rim_aura()` e `refresh_status_visuals()` em `scenes/battle/CombatantNode.gd`.
- [x] Criados `ui/LatentCutIn.tscn` + `ui/LatentCutIn.gd` em `CanvasLayer (layer = 25, mouse_filter = IGNORE)` com retrato pixel art (`NEAREST`) e implementados os **4 Poderes Latentes** em `scenes/battle/BattleManager.gd`: **Vael** (*Lâminas da Fenda Sombria*, quebra 3 escudos ignorando fraqueza), **Lyra** (*Convergência Arcana*, +25% MP), **Kael** (*Instinto das Sombras*, `DEF -25%`), **Sera** (*Égide da Aurora Divina*, cura/revive + `DEF+` + dano radiante `2.2x`).
- [x] Criado `scenes/vfx/StatusAuraVisual.gd` (`vfx_rune_disc.glb` + partículas leves respeitando preset `F1`), ticks de `BURN`/`POISON`/`REGEN` e badges em `ui/BattleHUD.gd` (`[DEF+]`, `[ATK+]`, `[DEF-]`, `[QUEIM]`, `[VEN]`, `[REG]`).
- [x] Criados `scenes/battle/BossSkillSequencer.tscn` + `scenes/battle/BossSkillSequencer.gd` com `AnimationPlayer` + Call Method Track (`0.00s..1.65s`) integrado a `BattleManager._perform_boss_turn()` preservando interrupção por `BREAK!`.
- [x] Validado `tools/vfx_aaa_gate4.tscn` sob `--rendering-driver d3d12` (**0 erros**, `vfx_aaa_latent_cutin_vael.png`, `vfx_aaa_latent_sera_divine.png` e `vfx_aaa_boss_choreography.png` inspecionados visualmente) e suíte completa de regressão `--qa-gate=6, 10, 13, 15, 16, 19, 21` aprovada com `exit 0`; save `slot_1.json` (`3265 bytes`) restaurado.

---

## Detalhamento — Sessão 3 (Concluída — Fases 5 e 6)

### FASE 5 — Laboratório VFX Triple-A no Estúdio 3D do Bestiário (`ui/BestiaryMenu.gd`)
- [x] Adicionada aba **`Heróis`** (`HEROES`) com os 4 heróis (`vael`, `lyra`, `kael`, `sera`), preview 3D voltado para o marcador de alvo, magias características e disparo direto dos **4 Poderes Latentes** + `LatentCutIn` (`layer = 95`).
- [x] Adicionada linha de controles VFX ao palco: seletor **`Boost: [0] [1] [2] [3]`**, botão **`▶ BREAK Shatter`** (`preview_break_shatter()`) e seletor cíclico **`Aura: ...`** (`cycle_studio_status_aura()`), além de sombras dinâmicas habilitadas na luz direcional do estúdio (`shadow_enabled = true`).
- [x] Compatibilidade integral com o Bestiário clássico verificada via `--qa-gate=21` sob Direct3D 12 (`exit 0`, `GATE 21 BESTIARY STUDIO & VFX E2E COMPLETE.`).

### FASE 6 — QA Visual AAA (`--qa-gate=22`), Regressão (`6..22`) & Reexportação `.EXE`
- [x] Implementado `--qa-gate=22` em `TitleScreen.gd` e `SceneTransition.gd` validando Ciclo Dia/Noite, Boost Lv.3 Ultra vs Leve (`F1`), BREAK Shatter 3D + Hitstop, Poderes Latentes + Cut-In, `BossSkillSequencer` (`Colosso Magitek MK-IV`), Laboratório VFX 3D do Bestiário, zero nós órfãos e saída segura para `user://qa_screenshots/` quando executado em build standalone.
- [x] Auditoria visual e numérica das capturas `vfx_aaa_*.png` (`1280x720`): white-blowout entre `0.000%` e `0.472%` (`< 2.5%`); Benchmark Intel UHD 630 durante VFX pesado Lv.3: **Ultra = `5.6 FPS (179.59 ms/frame)`** vs **Leve (`F1`) = `21.9 FPS (45.59 ms/frame)`** (sem sombras dinâmicas no Leve).
- [x] Regressão integral aprovada sob `--rendering-driver d3d12`: todos os **16 gates (`--qa-gate=6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22`)** encerraram com `exit 0`.
- [x] Atualizados `PROGRESS.md`, `ARCHITECTURE.md`, `export_presets.cfg` (`1.3.0.0`) e `builds/DarkWorldHD2D_Windows/LEIA-ME.txt`, reexportado `builds/DarkWorldHD2D_Windows/DarkWorldHD2D.exe` e restaurado `slot_1.json` (`3265 bytes`).
