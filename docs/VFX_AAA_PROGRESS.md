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
| **Sessão 1** | **2** | Sombras Dinâmicas dos `Sprite3D` & Ciclo Dia/Noite (`T` + `TimeOfDayManager`) | ✅ Concluída | **Gate 2 APROVADO** (`vfx_aaa_gate2.tscn` + Dusk `0.0%` / Day `0.436%` blowout + Regressão `--qa-gate=6,10,16,21` OK) | HEAD (Fase 2) |
| **Sessão 2** | **3** | Sistema Boost (`BP`), Câmera Cinematográfica & `BREAK` Shatter + Hitstop | ⏳ Próxima | Gate 3 | — |
| **Sessão 2** | **4** | Poderes Latentes (`4` Heróis + Cut-In), Auras de Status & `BossSkillSequencer` | ⏳ Próxima | Gate 4 | — |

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

## Próximo Passo — Sessão 2 (Fases 3 e 4)
1. **FASE 3:** Sistema de **Boost BP (0..5 acumulados, 0..3 gastos via `Q`/`E` + botões no `BattleHUD`)**, câmera cinematográfica dinâmica em `HD2DCamera.gd` (`trigger_action_focus`, `trigger_screen_shake`) e **BREAK Shatter 3D** (`vfx_break_shards.glb`) + **Hitstop seguro** (`Engine.time_scale` com *watchdog*). Aproveitar ajuste fino de transparência/erosão inicial no `vfx_nova_dome` em Boost Lv.3 para evitar núcleo branco excessivo no impacto.
2. **FASE 4:** Upgrade em `sprite_flash.gdshader` (`hit_flash_*`, `rim_aura_*`), os **4 Poderes Latentes** com Cut-In em `CanvasLayer (layer = 25)`, `StatusAuraVisual.gd` e `BossSkillSequencer.tscn` via `AnimationPlayer` + Call Method Track.
| **Sessão 3** | **5** | Estúdio 3D do Bestiário como Laboratório VFX Triple-A | ⏳ Pendente | Gate 5 | — |
| **Sessão 3** | **6** | QA Visual AAA (`--qa-gate=22`), Regressão Total (`6..22`) & Reexportação `.EXE` | ⏳ Pendente | Gate 6 | — |
