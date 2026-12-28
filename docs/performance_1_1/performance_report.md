# DARK WORLD — Performance Optimization & Visual Polish 1.1 Report

**Data:** 2026-12-21  
**Engine:** Godot `4.4.1.stable.official` Forward+ | Direct3D 12 (`1280×720` nativo, `scaling_3d_scale = 1.0`, `vsync_mode = 0`)  
**Hardware Medido (Real):** Intel(R) Core(TM) i3-10100 CPU @ 3.60GHz (4C/8T) | **Intel(R) UHD Graphics 630** (driver `30.0.101.1273`, D3D12 `12_0`) | 8 GB RAM (`8,411 MB`)  
**Ferramentas:** Godot CLI D3D12, Python 3.14 / Pillow / NumPy, Blender 5.3.0

> [!IMPORTANT]
> Nenhuma parte do Battle Visual Remaster foi revertida: GLBs do Battle Kit, materiais PBR, decals, `ContactShadow`, `god_ray`, `hd2d_post_grade`, `LatentCutIn`, as 45 spritesheets, o combate ATB Wait e o sistema de saves permanecem intactos. Nenhum `git commit`, `push`, `reset` ou limpeza destrutiva foi executado. A resolução permaneceu **100% nativa (`1280×720`)** tanto no Ultra quanto no Leve (`scaling_3d_scale = 1.0`).

---

## A. Diagnóstico & Isolamento de Gargalos (Gate 1)

**Metodologia:** `tools/qa_perf_benchmark.tscn` em Direct3D 12 real (nunca headless), com `VSYNC_DISABLED`, `RenderingServer.viewport_set_measure_render_time(..., true)`, aquecimento de `30` frames separado da coleta, **`5 × 40 = 200` frames** contínuos para cenários estáticos e **`5 × 18 = 90` frames** por ação (captura de PNG realizada *após* a cronometragem para não poluir o FPS).

**Classificação do Gargalo:** **GPU-bound / Fill-rate-bound & VRAM-bound** no preset Ultra (`GPU render = 101.61 ms` vs `CPU render = 3.71 ms` — 96% do frame na GPU) + **CPU/CanvasItem sync overhead** no `BattleHUD._process()` quando mutava `StyleBoxFlat` e `add_theme_color_override` todo frame.

Isolamento individual em `MainWorld` East Terrace (Ultra, baseline `103.34 ms` / `9.68 FPS` / `1154 DC` / `961.7 MB VRAM`):

| Recurso Desabilitado | Δ Frame ms | Δ GPU ms | Δ CPU ms | Δ Draw Calls | Δ VRAM (MB) | Classificação |
|---|---:|---:|---:|---:|---:|---|
| `no_sdfgi` | **-35.44** | **-34.88** | -0.80 | +1 | **-421.5** | GPU + VRAM (1º maior) |
| `no_ssr` | **-11.81** | **-11.73** | -0.07 | +1 | 0.0 | GPU / Fill-rate |
| `no_dof` | **-8.29** | **-7.94** | -0.06 | +1 | 0.0 | GPU / Fill-rate |
| `no_volfog` | **-6.76** | **-6.22** | -0.41 | +1 | -13.5 | GPU + VRAM |
| `no_dir_shadows` | **-6.70** | **-5.81** | -0.45 | **-299** | 0.0 | GPU + Draw Calls |
| `no_street_lights` | **-6.26** | **-6.00** | -0.78 | **-94** | 0.0 | GPU + Draw Calls |
| `no_glow` | **-5.81** | **-5.27** | +0.18 | 0 | 0.0 | GPU / Fill-rate |
| `no_canal_water` | **-4.28** | **-3.71** | +0.12 | 0 | 0.0 | GPU (`screen_texture` copy fora da tela) |
| `no_ssao` | **-4.11** | **-3.42** | -0.22 | 0 | 0.0 | GPU / Fill-rate |
| `no_post_grade` | **-3.63** | **-3.88** | 0.00 | -1 | 0.0 | GPU (`filter_linear_mipmap` full-screen) |
| `no_omni_shadows` | **-2.73** | **-2.61** | -0.32 | **-93** | 0.0 | GPU + Draw Calls |
| `no_rain_dust` | -1.88 | -0.56 | -0.40 | -1 | 0.0 | Primitivos (BoxMesh 12 tris/gota) |
| `no_combatant_shadows` | -1.23 | -0.85 | -0.19 | -41 | 0.0 | Draw Calls |
| `no_decals` | -1.09 | -1.17 | +0.23 | +1 | 0.0 | Fill-rate leve |
| `no_hud_process` | *stall sync* | **-4.56** | **-1.78** | 0 | 0.0 | CPU / CanvasItem dirty-state |

*Observação de instrumentação:* a métrica histórica `video_mem_mb` foi separada em `video_mem_mb`, `texture_mem_mb`, `buffer_mem_mb` e `static_ram_mb` (nunca confundida com Working Set do processo). No baseline Ultra, `SDFGI` sozinho consumia **`421.5 MB` de VRAM** (`961.7 → 540.2 MB`).

---

## B. Otimizações Aplicadas (Gates 2–9)

1. **Shaders sem perda visual (Gate 3):**
   - `shaders/hd2d_post_grade.gdshader`: `screen_tex` alterado de `filter_linear_mipmap` → `filter_nearest` (elimina geração de pirâmide mipmap `1280×720` todo frame) + `enable_grain` (desligado no Leve).
   - `shaders/realistic_water.gdshader`: `depth_texture` e `screen_texture` alterados de `filter_linear_mipmap` → `filter_linear`.
   - `shaders/wet_cobblestone.gdshader` + `assets/textures/noise_cobble_lut.png`: nova LUT RGB `256×256` tileável substituindo 6 `value_noise` / 24 `hash21` por pixel por **1 único lookup** (`use_noise_lut = true`) + guard `if (enable_ripples && puddle > 0.02)`.
   - `shaders/vfx/vfx_erosion_energy.gdshader`: `fbm` reduzido de 3 para 2 oitavas mantendo silhueta e erosão.
2. **Draw Calls, Batching & Culling (Gate 2):**
   - `tools/build_main_world.gd`: 9 `street_lamp.glb` estáticos agrupados em `MultiMeshInstance3D` (**18 → 2 draw calls**); `cast_shadow = OFF` em `BackdropGround`, `CanalBed`, `CanalWallWest/East`, `CanalWater`, `DistantHouse1/2/3`, `ForegroundRoofLeft/Right`, `ArenaDebris_*`, `RainParticles` e `DustParticles`; `RainParticles` trocado de `BoxMesh` (12 tris/gota) para `QuadMesh` `BILLBOARD_FIXED_Y` (2 tris/gota) com `amount = 480` (Ultra) / `220` (Leve); `distance_fade` em todos os `Decal`s (`22m`).
   - `tools/build_sprint4_scenes.gd`: 13 lajes pretas `CutawayCap*`/`CutawaySkirt*` fundidas em 1 único `MeshInstance3D` (`CutawayMerged`, **13 → 1 draw call**); 10 `magitek_pillar.glb` em `MultiMeshInstance3D` (**30 → 3**); 7 `battle_wall_buttress.glb` em `MultiMeshInstance3D` (**21 → 3**); `cast_shadow = OFF` em `WetRuinsStrip`, `RuinsDebris_*` e `RuinsSteamMotes`; `distance_fade` em todos os 17 `Decal`s (`20m`).
   - `scripts/world/DioramaMaterials.gd`: estendido `apply_recursive()` via `_resolve_material_for_name()` para suportar `MultiMeshInstance3D`.
   - `scripts/battle/BattleVisualDirector.gd`: oculta `VillageGeometry/CanalWater` (fora da tela no Terraço Leste) e `StreetLights` a `> 18m` da arena durante batalha, restaurando tudo em `exit_battle()`.
3. **Iluminação, Sombras & Forward+ Tuning (Gate 4):**
   - `project.godot`: shadow atlases `2048` / qualidade soft shadow `1`, `sdfgi/probe_ray_count=1`, `frames_to_converge=4`, `frames_to_update_lights=2`, `ssao/quality=1`, `volumetric_fog/volume_size=32`, `dof_bokeh_quality=1`.
   - `MainWorld` e `MagitekRuins`: `SHADOW_PARALLEL_2_SPLITS` (Ultra) / `SHADOW_ORTHOGONAL` (Leve), `sdfgi_cascades = 2`, `sdfgi_min_cell_size = 0.35`, `OmniLight3D` em `SHADOW_DUAL_PARABOLOID` + `distance_fade_shadow`.
   - `MainWorld`: `sdfgi_use_occlusion = false` (exterior noturno aberto). `MagitekRuins`: mantido `sdfgi_use_occlusion = true` (masmorra fechada — ver Ledger).
   - `scenes/vfx/VFXController.tscn` e `SpellVFX.gd`: `cast_shadow = 0` em partículas e flipbooks.
4. **VFX Pooling, Memória & CPU Dirty-Checking (Gates 5, 6 e 7):**
   - `scenes/vfx/VFXController.gd`: `const RECIPES`, cache estático de `QuadMesh` + `StandardMaterial3D` para spark/smoke, pool reutilizável (`MAX_POOL_SIZE = 8`, limpo em `BattleManager._exit_tree()`), reutilização de `Animation`/`AnimationLibrary` por instância, e `residual_smoke` desativado no modo Leve.
   - `scenes/battle/CombatantNode.gd`: `_shared_contact_shadow_mat` compartilhado + cache de `row_idx`/`hframes`/`fps`/`_last_applied_frame` no `_process()`.
   - `ui/BattleHUD.gd`: dirty-checking completo em `_update_party_cards()`, `_update_enemy_widgets()` e `_update_boss_bar()`, além de método nomeado `_sort_placed_by_y` (sem alocação de lambda por frame).
   - `scripts/world/FlickerLight.gd`: skip quando invisível + throttle em ~15 Hz (`0.066s`).
5. **Preset Ultra / Leve Real (Gate 9):**
   - `MainWorld.gd` e `MagitekRuins.gd` controlam SDFGI, SSR, SSAO, VolFog, splits de sombra direcional, sombras das OmniLights (`0` no Leve!), densidade de chuva/poeira, ondulações de poça (`enable_ripples`), DOF (`HD2DCamera.set_quality_preset`) e grain (`SceneTransition.set_post_grade_quality`).
6. **Gate 8 — Resolução Interna (`scaling_3d_scale`):**
   - **Não alterado (`1.0` nativo `1280×720`)**: o preset **Leve atingiu `38.42 FPS` mediana / `33.71 FPS` 1% low / `28.02 ms` P95** em resolução nativa, superando a meta de 30 FPS sustentados sem nenhuma redução ou borramento.

---

## C. Comparação Antes × Depois (Direct3D 12, `1280×720`, Intel UHD 630)

| Cenário | FPS Antes | FPS Depois | Ganho | P95 Antes | P95 Depois | 1% Low Depois | Draw Calls | VRAM (MB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **MainWorld Ultra** | 9.78 | **14.31** | **+46.3%** | 109.52 ms | **73.19 ms** | 13.10 FPS | 1151 → **955** (-196) | 961.7 → **628.8** |
| **MainWorld Leve (`F1`)** | 22.80 | **38.42** | **+68.5%** | 47.78 ms | **28.02 ms** | **33.71 FPS** | 1148 → **827** (-321) | 526.7 → **382.4** |
| **Boss Colosso** | 10.42 | **13.39** | **+28.5%** | 100.91 ms | **78.68 ms** | 12.43 FPS | 1105 → **891** (-214) | 1012.2 → **689.0** |
| **Ataque Físico** | 9.75 | **14.14** | **+45.0%** | 109.68 ms | **76.85 ms** | 11.97 FPS | 1151 → **955** (-196) | 961.7 → **628.8** |
| **Magia (Boost Lv.2)** | 9.47 | **13.90** | **+46.8%** | 110.93 ms | **76.11 ms** | 12.03 FPS | 1151 → **955** (-196) | 961.7 → **628.8** |
| **BREAK! Shatter** | 9.51 | **13.88** | **+46.0%** | 114.02 ms | **74.94 ms** | 12.95 FPS | 1178 → **982** (-196) | 961.7 → **628.8** |
| **Limit Break** | 9.49 | **13.95** | **+47.0%** | 111.56 ms | **75.34 ms** | 13.04 FPS | 1151 → **955** (-196) | 961.7 → **628.8** |

*Metas por classe de hardware:*
- **Hardware de entrada (Intel UHD 630 integrada, 8 GB RAM):** **Meta ATINGIDA no preset Leve (`38.42 FPS`, 1% low `33.71 FPS`, P95 `28.02 ms` em `1280×720` nativo).**
- **Hardware intermediário / recomendado (GPU dedicada):** não testado nesta máquina; os cortes de GPU (-34% a -44% ms) e VRAM (-323 a -333 MB) escalam diretamente para placas dedicadas.

### Ledger de Tentativas (Incluindo Revertidas)

| Experimento | Resultado | Veredito | Motivo |
|---|---|---|---|
| `sdfgi_use_occlusion = false` em `MagitekRuins` | `boss_colosso`: `14.04 FPS`, mas `lum_mean` subiu `76.4 → 91.4` e vazou luz azul nas paredes | **Revertido** | Masmorra fechada exige `sdfgi_use_occlusion = true` para preservar cantos escuros (`13.39 FPS`, `lum_mean = 85.5`). |
| `scaling_3d_scale = 0.80` no Leve | Não aplicado | **Desnecessário** | Leve já atingiu `38.42 FPS` em `1280×720` nativo (`1.0`). |

---

## D. Preservação Visual (ANTES × DEPOIS)

### Ultra, Leve e Boss Colosso
![Comparação Performance 1.1](performance_showcase_grid.png)

### Ações de Combate (Físico, Magia, BREAK, Limit Break)
![Grade de Ações Performance 1.1](performance_actions_grid.png)

- **`white_blowout_pct`:** **`0.000%`** em todos os 7 cenários (`main_ultra`, `main_leve`, `boss_colosso`, `physical_attack`, `magic_spell`, `break_shatter`, `limit_break`).
- **`blue_ratio`:** `main_ultra` `0.827 → 0.814`; `main_leve` `0.819 → 0.825`; `boss_colosso` `0.865 → 0.962` (ligeiro bounce frio/âmbar mais brilhante de `sdfgi_cascades = 2`, sem clipping).

---

## E. Regressões & Validações E2E (8/8 Aprovadas — Exit Code `0`)

| Teste | Resultado |
|---|---|
| `res://tools/vfx_aaa_gate1.tscn` | `VFX AAA GATE 1 PASSED WITH 0 ERRORS.` |
| `res://tools/qa_wallace_berserker.tscn` | `[WALLACE QA PASS] party=5 \| skills=6 \| portrait=96x96 \| guts+taunt+shield+lifesteal+cataclysm+limit OK` |
| `--qa-gate=6` | `Vael ICE attack hit Lobo shields: 2 -> 1`, `Final state=EXPLORATION time_scale=1.00 ultra=true` |
| `--qa-gate=10` | Puzzle resolvido, Boss Fase 2 interrompida, derrotado, `Gold 600->1600`, `Coracao=true`, retorno limpo |
| `--qa-gate=14` | `GATE 14 SPRINT 7 AAA VISUAL AUDIT COMPLETE.` |
| `--qa-gate=16` | `EquipmentMenu Mouse OK`, `WorldMap Mouse OK`, `Single Prompt OK`, `Battle Lyra Mouse OK (MP 64->58, Enemy HP 180->116)`, `Clean Battle Return OK` |
| `python tools/verify_sprint7_metrics.py` | **PASS** — `0.00%` blowout em 7/8 cenas (`0.03%` em `sprint7_ruins_aaa.png`); paletas dos 7 bosses OK (`15..27` cores) |
| `qa_battle_remaster_audit.tscn --mode=after` | `main_ultra 14.11 FPS`, `main_leve 36.57 FPS`, `boss_colosso 13.29 FPS`, `0.000%` blowout em todas |

*Aviso menor conhecido:* `vfx_aaa_gate1.tscn` exibiu aviso de `14 resources still in use at exit` porque não executa `BattleManager._exit_tree()` para chamar `VFXController.clear_pool()` (no jogo normal a limpeza ocorre ao sair da batalha/cena).

---

## F. Arquivos Criados & Modificados

- **Novos (Benchmark, LUT e Relatório):** `tools/qa_perf_benchmark.gd`, `tools/qa_perf_benchmark.tscn`, `assets/textures/noise_cobble_lut.png`, `docs/performance_1_1/{metrics_before.json, metrics_after.json, performance_comparison.json, performance_showcase_grid.png, performance_actions_grid.png, perf_cmp_ultra.png, perf_cmp_leve.png, perf_cmp_boss.png, performance_report.md}`.
- **Modificados:** `project.godot`, `autoload/SceneTransition.gd`, `shaders/{hd2d_post_grade, realistic_water, wet_cobblestone, vfx/vfx_erosion_energy}.gdshader`, `scripts/world/{DioramaMaterials, FlickerLight}.gd`, `scripts/battle/BattleVisualDirector.gd`, `scenes/world/{MainWorld, MagitekRuins}.gd`, `scenes/world/{MainWorld, MagitekRuins}.tscn`, `scenes/characters/HD2DCamera.gd`, `scenes/battle/{BattleManager, CombatantNode, SpellVFX}.gd`, `scenes/vfx/VFXController.{gd, tscn}`, `ui/BattleHUD.gd`, `tools/{build_main_world, build_sprint4_scenes}.gd`, `tools/{generate_battle_remaster_textures, build_remaster_comparison}.py`.
- **Preservados intactos:** todos os GLBs do Battle Kit, texturas PBR/decals/VFX, 45 spritesheets, `ui/BattleHUD.tscn`, saves, ATB Wait, e arquivos não rastreados pré-existentes (`resources.zip`, `tools/curate_cc0_packs.py`, `tools/hunt_cc0_packs.py`, `tools/scrape_octopath_ref.py`).

---

## G. Scorecard Final

| Dimensão | Avaliação | Evidência Objetiva |
|---|---|---|
| 1. Desempenho | **Excelente (Leve) / Bom (Ultra)** | Leve `+68.5%` (`38.42 FPS` nativo UHD 630); Ultra `+46.3%` (`14.31 FPS`); Boss `+28.5%` (`13.39 FPS`). |
| 2. Frame pacing | **Excelente** | P95 caiu `47.78 → 28.02 ms` no Leve (`1% low = 33.71 FPS`) e `109.52 → 73.19 ms` no Ultra. |
| 3. Qualidade visual | **Preservada** | `1280×720` nativo, zero borramento, `0.000%` blowout em todos os 7 cenários e `0.03%` nas ruínas Sprint 7. |
| 4. Iluminação | **Preservada** | Contraste quente/frio intacto (`BlueRatio 0.814` Valenfort), `sdfgi_use_occlusion = true` mantido em masmorras fechadas. |
| 5. VFX | **Preservada** | Meshes Blender + partículas + shaders + pooling (`MAX_POOL_SIZE = 8`), zero regressão no `vfx_aaa_gate1`. |
| 6. Estabilidade | **Aprovada** | 8/8 regressões D3D12 com exit code `0` e zero erros de script nos benchmarks. |
| 7. Memória | **Excelente** | VRAM reduzida em **`-332.9 MB`** no Ultra (`961.7 → 628.8 MB`), **`-323.2 MB`** no Boss e **`-144.3 MB`** no Leve. |
| 8. Compatibilidade | **Aprovada** | Godot 4.4.1 Forward+ D3D12 `12_0` verificado em Intel UHD 630 (8 GB RAM). |
| 9. Preset Ultra | **Otimizado** | SDFGI 2 cascatas, SSR 24 passos, shadows 2048 2-splits, god-rays e DOF ativos. |
| 10. Preset Leve | **Destaque** | `38.42 FPS` sustentados (`33.71` 1% low) mantendo PBR, decals, emissivas, braziers e HUD nítido. |
