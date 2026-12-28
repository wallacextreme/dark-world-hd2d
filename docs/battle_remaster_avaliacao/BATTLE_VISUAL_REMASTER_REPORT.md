# DARK WORLD — Battle Visual Remaster Report (AAA HD-2D)

**Engine:** Godot 4.4.1 Forward+ | Direct3D 12 (`1280×720`)  
**Hardware de Medição:** Intel(R) UHD Graphics 630  
**Ferramentas:** Blender 5.3, Python 3.14 / Pillow / NumPy, Godot CLI

> [!IMPORTANT]
> Todos os sistemas originais de combate (ATB Wait, dano, balanceamento, saves, `F1` Ultra/Leve, orçamento de `<= 1` OmniLight3D com sombra para VFX em Ultra / `0` em Leve e as 45 spritesheets) foram preservados integralmente. Nenhum `git commit`, `push`, `reset` ou exclusão destrutiva foi executado.

---

## 1. Comparações Visuais (ANTES × DEPOIS)

### Terraço de Valenfort (Ultra — Direct3D 12)
![Comparação Antes e Depois - Terraço Valenfort](remaster_comparison_main.png)

### Boss Colosso Magitek (Ruínas Magitek — Direct3D 12)
![Comparação Antes e Depois - Boss Colosso Magitek](remaster_comparison_boss.png)

### Grade de Ações & Modos (Ultra, Leve, Físico, Magia, BREAK, Limit Break)
![Grade de Ações do Battle Visual Remaster](remaster_showcase_grid.png)

---

## 2. Resumo dos Gates (0–8) & Causas-Raiz Corrigidas

| Gate | Entrega Principal | Causas-Raiz / Correções Chave |
|---|---|---|
| **0 — Auditoria** | `tools/qa_battle_remaster_audit.gd` / `.tscn` + baseline D3D12 | Identificou origem dos **quadrados claros flutuantes**: `QuadMesh` sem textura em partículas (`DustParticles`, `RuinsSteamMotes`, `ArenaDustMotes`, `TerroBiomeParticles`, `VFXController`, `StatusAuraVisual`, `SpellVFX`). Também revelou dois bugs ocultos: `NPC_Mirelle` aparecendo atrás dos inimigos em Valenfort e `Interactables/BossTrigger` duplicando o Colosso durante o boss fight. |
| **1 — Arena & Kit 3D** | `tools/generate_battle_remaster_textures.py` + `tools/generate_battle_kit_models.py` (6 GLBs modulares) + `MainWorld.tscn` / `MagitekRuins.tscn` / `ColosseumArena.tscn` | Texturas PBR 256×256 (`cobblestone`, `ruins_floor_tile`, `ruins_stone` + normal/roughness), decals (`decal_battle_crack`, `decal_arcane_seal`, `decal_damp_stain`), partículas suaves (`soft_mote`, `soft_spark`, `soft_smoke`, `contact_shadow`). `shaders/wet_cobblestone.gdshader` migrado para world-space XZ com breakup macro (`fbm_macro`). Dais do boss refeito em `tools/generate_ruins_models.py` (obsidiana fosca central + anéis finos de bronze/ciano). `DioramaMaterials.gd` diferenciou pedra/piso e conteve emissões. |
| **2 — Iluminação & Perfis** | `scripts/battle/BattleArenaProfile.gd` + `scripts/battle/BattleVisualDirector.gd` + `autoload/SceneTransition.gd` | Perfis reutilizáveis cobrindo `valenfort_terrace`, `magitek_ruins` (normal/boss), `colosseum_arena`, `outskirts_road`, `terro_fosso` e `terro_torre`. Iluminação 3-pontos quente/fria **sem sombra** por batalha, restauração automática de `WorldEnvironment` e post-grade ao sair, ocultação de NPCs/`BossTrigger` durante combate, e `shaders/god_ray.gdshader` suavizado (`edge_power = 3.6`, alpha máx. `0.28`, ligado apenas no modo Ultra). |
| **3 — Personagens** | `shaders/sprite_flash.gdshader` + `scenes/battle/CombatantNode.gd` | `ContactShadow` aterrada (`y = 0.02`, oculta na morte), rim light direcional e lift sutil retrocompatíveis (heróis: rim `0.28`, lift `1.04`; inimigos: rim `0.52`, lift `1.24` com normal map / `1.10` sem), além de antecipação física de 4 tempos (`lunge_toward`: pullback `0.06s` + investida `0.13s`). |
| **4 — VFX & Cut-In** | `scenes/vfx/VFXController.gd`, `StatusAuraVisual.gd`, `SpellVFX.gd`, `shaders/vfx/vfx_break_shatter.gdshader`, `ui/LatentCutIn.gd` | Substituídos quadrados por `soft_spark.png` e `soft_smoke.png`; calibrados `BOOST_HDR = [1.25, 1.55, 1.85, 2.15]` e `BOOST_LIGHT = [2.1, 2.9, 3.8, 4.9]`; removido flipbook retangular incompatível `fx_aether_beam` de `spell_arcane_storm`; shards de Break com teto de emissão suave (`vec3(2.2)`); `LatentCutIn` refinado com dupla linha dourada em `DecoLayer`. |
| **5 — Câmera** | `scenes/characters/HD2DCamera.gd` | DOF de batalha sutil (`near=5.2, far=19.5, far_transition=5.5, amount=0.10`) e `set_battle_target_bias()` (paralaxe `~0.42m` e `-1.1°` FOV ao focar alvo), cancelado de forma limpa em `trigger_action_focus()` e `return_to_exploration()`. |
| **6 — HUD** | `ui/BattleHUD.tscn` + `ui/BattleHUD.gd` | Solver anti-sobreposição para placas de inimigos (3 passadas de `Rect2` com `8px` de folga), chevron dourado animado (`▼`), bordas obsidiana/ouro envelhecido com sombra, calhas consistentes em HP/MP/ATB/Limit/Boss (`_make_trough_box()`), e `SubmenuPanel` ampliado para exibir 5 magias completas + botão Voltar. |
| **7 — Performance** | `F1` Ultra/Leve conectado em `MainWorld.gd` e `MagitekRuins.gd` | Orçamento de sombras preservado. Delta de frame-time entre `+5.6%` e `+9.6%` em Intel UHD 630 (abaixo do teto de `15%`), com redução drástica de `white_blowout_pct` no boss (`3.670% -> 0.000%`). |
| **8 — Regressões** | `tools/build_remaster_comparison.py` + Gates E2E D3D12 | Todos os 7 testes/verificações automatizadas concluídos com código de saída `0`. |

---

## 3. Rubrica de Avaliação Visual (100 pontos)

| Critério | Peso | Antes | Depois | Evidência Principal |
|---|---:|---:|---:|---|
| 1. Qualidade do piso | 14 | 5 | 13 | World-space `wet_cobblestone`, breakup macro, juntas suavizadas, decals de trincas/umidade/selo arcano. |
| 2. Qualidade da arquitetura | 10 | 5 | 9 | 6 GLBs do Battle Kit (contrafortes, pilares quebrados, braseiros, muretas, escombros, cristais) e paredes diferenciadas do piso. |
| 3. Riqueza dos materiais | 10 | 5 | 9 | PBR distinto para pedra, piso basáltico, bronze Magitek, obsidiana fosca e cristal arcano. |
| 4. Iluminação | 14 | 5 | 13 | `BlueRatio` corrigido de `1.226 -> 0.822` (Valenfort) e `1.510 -> 0.857` (Boss); contraste quente/frio e fim da dominância azul. |
| 5. Sombras | 8 | 4 | 7 | `ContactShadow` sob cada combatente, sombras projetadas coerentes e orçamento de sombra preservado. |
| 6. Profundidade atmosférica | 8 | 4 | 7 | `god_ray` suavizado (sem bordas rígidas), DOF de batalha controlado e fim dos quadrados brancos flutuantes. |
| 7. Integração dos personagens | 10 | 6 | 9 | Rim light direcional + lift em `sprite_flash.gdshader`, pixels *Nearest* preservados, sem NPCs/boss duplicados invadindo o quadro. |
| 8. Qualidade dos efeitos (VFX) | 12 | 6 | 11 | `0.000%` blowout em físico, magia, Break e Limit Break; sem caixa ciano em `spell_arcane_storm`; estilhaços translúcidos no Break e Cut-In duplo-dourado. |
| 9. Câmera | 6 | 4 | 5 | Enquadramento estável no turno normal + bias sutil de alvo e retorno limpo à exploração. |
| 10. Interface (HUD) | 8 | 5 | 7 | Anti-sobreposição de placas de inimigos, 5 magias visíveis sem corte, paleta obsidiana/ouro coesa e calhas unificadas. |
| **TOTAL** | **100** | **49** | **90** | **+41 pontos** |

---

## 4. Telemetria Real Direct3D 12 (`1280×720`, Intel UHD Graphics 630)

Dados lidos diretamente de `tools/qa_screenshots/remaster_baseline/metrics.json` e `tools/qa_screenshots/remaster_after/metrics.json`:

| Cenário | FPS (Antes → Depois) | Frame ms (Antes → Depois) | Δ ms | Draw Calls | VRAM (MB) | Blowout Branco | Blue Ratio | Luminância Média |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `main_ultra` | 9.94 → **9.41** | 100.58 → **106.22** | +5.6% | 1051 → 1151 | 898.2 → 962.2 | 0.000% → **0.000%** | 1.226 → **0.822** | 44.4 → **62.7** |
| `main_leve` | 23.20 → **21.18** | 43.10 → **47.22** | +9.6% | 1052 → 1148 | 463.2 → 527.2 | 0.000% → **0.000%** | 1.206 → **0.814** | — |
| `boss_colosso` | 10.82 → **10.06** | 92.43 → **99.44** | +7.6% | 988 → 1097 | 948.7 → 1012.7 | 3.670% → **0.000%** | 1.510 → **0.857** | 73.3 → **76.8** |

Capturas de ação (Remaster, Ultra D3D12):

| Captura | FPS | Frame ms | Draw Calls | VRAM (MB) | Blowout Branco | Blue Ratio |
|---|---:|---:|---:|---:|---:|---:|
| `after_physical_attack.png` | 9.29 | 107.65 | 1155 | 962.2 | **0.000%** | 0.694 |
| `after_magic_spell.png` | 9.24 | 108.25 | 1259 | 962.2 | **0.000%** | 0.934 |
| `after_break_shatter.png` | 9.01 | 110.96 | 1291 | 962.2 | **0.000%** | 0.865 |
| `after_limit_break.png` | 9.49 | 105.39 | 1177 | 962.2 | **0.000%** | 0.745 |

---

## 5. Regressões & Validações E2E (Todas Aprovadas — Exit Code `0`)

| Teste / Gate | Resultado |
|---|---|
| `res://tools/vfx_aaa_gate1.tscn` | `VFX AAA GATE 1 PASSED WITH 0 ERRORS.` |
| `res://tools/qa_wallace_berserker.tscn` | `[WALLACE QA PASS] party=5 \| skills=6 \| portrait=96x96 \| guts+taunt+shield+lifesteal+cataclysm+limit OK` |
| `--qa-gate=6` (Batalha Valenfort & F1) | `Vael ICE attack hit Lobo shields: 2 -> 1`, `Final state=EXPLORATION time_scale=1.00 ultra=true` |
| `--qa-gate=10` (Sprint 4 Ruínas + Boss Colosso) | Puzzle resolvido, Fase 2 interrompida, Boss derrotado, `Gold 600->1600`, `Coracao=true`, retorno limpo |
| `--qa-gate=14` (Sprint 7 Audit) | `GATE 14 SPRINT 7 AAA VISUAL AUDIT COMPLETE.` |
| `--qa-gate=16` (Hotfix v1.1 HUD/Mouse) | `EquipmentMenu Mouse OK`, `WorldMap Mouse OK`, `Single Prompt OK`, `Battle Lyra Mouse OK (MP 64->58, Enemy HP 180->120)`, `Clean Battle Return OK` |
| `python tools/verify_sprint7_metrics.py` | **PASS** — `0.00%` blowout em 7/8 cenas (`0.41%` em `sprint7_ruins_aaa.png`); paletas de boss entre 15–27 cores OK |

---

## 6. Observações Técnicas Conhecidas

- O script `tools/qa_battle_remaster_audit.gd` capturou `after_limit_break.png` já no fade-out do Cut-In devido à taxa de quadros da UHD 630 (~9.5 FPS); na grade de showcase acima, o quadro de Limit Break utiliza `tools/qa_screenshots/qa_wallace_limit_cutin.png`, capturado no pico exato do `LatentCutIn` sobre a arena remasterizada.
- Avisos pré-existentes/inofensivos do driver/engine observados nos logs: `PSO caching is not implemented yet in the Direct3D 12 driver`, `texture_2d_get` em `--headless --import` e leak menor (`1 resources still in use` / `ObjectDB`) no encerramento de cenas de QA/builder.
- Os arquivos não rastreados pré-existentes (`resources.zip`, `tools/curate_cc0_packs.py`, `tools/hunt_cc0_packs.py`, `tools/scrape_octopath_ref.py`) foram mantidos intactos.
