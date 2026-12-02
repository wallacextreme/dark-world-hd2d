# FASE 0 — AUDITORIA COMPLETA DE INIMIGOS, CHEFES, FOLHAS E VFX

**Data da Auditoria:** 2026-12-02  
**Escopo:** `res://resources/enemies/*.tres` (`45` recursos), `res://assets/asset_manifest.json`, `CombatantNode.gd`, `SpellVFX.gd`, `BattleManager.gd`, `shaders/sprite_flash.gdshader` e `references/`.  
**Isolamento Verificado:** `references/.gdignore` (`0 B`, ativo) e `docs/.gdignore` (ativo). Zero arquivos de produção modificados nesta etapa.

---

## 1. Resumo Executivo dos Gaps

| Métrica | Situação Atual | Contrato Alvo (Fases 2–4) |
| :--- | :--- | :--- |
| **Total de `EnemyData` `.tres`** | **45** (`8` comuns, `1` chefe de campanha, `6` chefes do Coliseu, `30` chefes de Terro) | **45/45** com `enemy_attacks`, `lore_entry`, `habitat_region` e `visual_treatment_status` |
| **Contrato de Animação (`7x4`)** | **0/45** atendem às 7 linhas (`4` a `6` estados apenas; `colosso_magitek` possui só `4` linhas) | **7x4** (`idle`, `move`, `windup`, `attack_phys`, `attack_magic`, `hit`, `death`) com emissão sincronizada |
| **Máscaras Emissivas** | **5/8** comuns sem máscara emissiva (`arqueiro`, `automato`, `mago`, `sentinela`, `soldado`) | Máscara emissiva sincronizada em todas as folhas `*_emissive_v2.png` |
| **Reuso de Sprites em Chefes Terro** | `26/30` chefes regionais de Terro compartilham chaves visuais do Coliseu/Campanha (`arena_*`, `colosso_magitek`, `r01`) | Paletas curadas por região + folhas `7x4` dedicadas por arquétipo/tier |
| **Ataques Individuais em Batalha** | Apenas **`2/45`** (`mago_sombrio` e `espectro_eter`) têm ataques próprios; **`43/45`** usam investida física ou padrão genérico de chefe | Mínimo **2 ataques exclusivos** por inimigo comum e **4 ataques exclusivos** por chefe |
| **VFX de Batalha (`SpellVFX.gd`)** | Primitivas 3D (`BoxMesh`/`CylinderMesh` + `GPUParticles3D` simples) | **14 presets** em 4 camadas (Decal/Telegraph + Flipbook `Sprite3D` `NEAREST` + Partículas + `OmniLight3D`) |
| **Bestiário Interativo (`N`)** | Inexistente | Palco 3D HD-2D ao vivo, player quadro a quadro (`7x4`), grade da folha e laboratório `[▶ Testar Ataque + FX]` |

---

## 2. Inventário Completo dos 45 Inimigos & Chefes

### 2.1 Inimigos Comuns (`8`)

| ID (`EnemyData`) | Nome | Região / Uso | HP | `sprite_key` | Folha Atual | Emissivo | Linhas / Estados | Ataques Atuais (`BattleManager.gd`) |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- | :--- |
| `lobo_magitek` | Lobo Mecânico Magitek | Valenfort / Outskirts / Terro | 150 | `lobo_magitek` | `64x64` (`5x4`) | ✅ | `idle, walk, attack, cast, hit` (5) | Genérico (investida física) |
| `soldado_imperial` | Soldado Imperial | Valenfort / Outskirts / Terro | 180 | `soldado_imperial` | `64x64` (`5x4`) | ❌ | `idle, walk, attack, cast, hit` (5) | Genérico (investida física) |
| `sentinela_magitek` | Sentinela Magitek | Outskirts / Terro | 230 | `soldado_imperial` | `64x64` (`5x4`) | ❌ | `idle, walk, attack, cast, hit` (5) | Genérico (compartilha sprite de `soldado_imperial`) |
| `arqueiro_imperial` | Arqueiro Imperial | Outskirts / Ruínas / Terro | 145 | `arqueiro_imperial` | `64x64` (`5x4`) | ❌ | `idle, walk, attack, cast, hit` (5) | Genérico (sem animação/FX de flecha dedicado) |
| `mago_sombrio` | Mago Sombrio da Bruma | Outskirts / Ruínas / Terro | 170 | `mago_sombrio` | `64x64` (`5x4`) | ❌ | `idle, walk, attack, cast, hit` (5) | Parcial (`play_fire` / `play_ice` hardcoded por ID) |
| `automato_bronze` | Autômato de Bronze | Ruínas / Coliseu / Terro | 260 | `automato_bronze` | `64x64` (`5x4`) | ❌ | `idle, walk, attack, cast, hit` (5) | Genérico (investida física) |
| `espectro_eter` | Espectro do Éter | Ruínas / Terro | 190 | `espectro_eter` | `64x64` (`5x4`) | ✅ | `idle, walk, attack, cast, hit` (5) | Parcial (`play_boss_plasma` + dreno MP hardcoded) |
| `arena_spore` | Esporo Venenoso | Coliseu T2 / Terro Fosso | 220 | `arena_spore` | `64x64` (`4x4`) | ✅ | `idle, walk, attack, cast, charge, hit` (6 mapeadas em 4 linhas) | Genérico (investida física) |

### 2.2 Chefe da Campanha (`1`) & Chefes do Coliseu (`6`)

| ID (`EnemyData`) | Nome | Região / Tier | HP | `sprite_key` | Folha Atual | Emissivo | Linhas / Estados | Ataques Atuais |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- | :--- |
| `colosso_magitek` | Colosso Magitek MK-IV | Ruínas Magitek (Chefe Campanha) | 920 | `colosso_magitek` | `128x128` (`4x4`) | ✅ | `idle, attack, charge, hit` (**4**) | Genérico de Chefe (Melee / Plasma / Aether Cannon) |
| `arena_b1_behemoth` | Gorgon Behemoth | Coliseu Tier 1 | 750 | `arena_behemoth` | `128x128` (`4x4`) | ✅ | `idle, walk, attack, cast, charge, hit` | Genérico de Chefe |
| `arena_b2_flora` | Flora Devoradora | Coliseu Tier 2 | 980 | `arena_flora` | `128x128` (`4x4`) | ✅ | `idle, walk, attack, cast, charge, hit` | Genérico de Chefe |
| `arena_b3_drake` | Tiranodraco das Cinzas | Coliseu Tier 3 | 1350 | `arena_drake` | `128x128` (`4x4`) | ✅ | `idle, walk, attack, cast, charge, hit` | Genérico de Chefe |
| `arena_b4_sandlion` | Leão-Formiga Abissal | Coliseu Tier 4 | 1750 | `arena_sandlion` | `128x128` (`4x4`) | ✅ | `idle, walk, attack, cast, charge, hit` | Genérico de Chefe |
| `arena_b5_leviathan` | Tubarão Abissal Cicatrizado | Coliseu Tier 5 | 2200 | `arena_leviathan` | `128x128` (`4x4`) | ✅ | `idle, walk, attack, cast, charge, hit` | Genérico de Chefe |
| `arena_b6_phoenix` | Soltravi, A Fênix Eterna | Coliseu Tier 6 | 2900 | `arena_phoenix` | `128x128` (`4x4`) | ✅ | `idle, walk, attack, cast, charge, hit` | Genérico de Chefe |

### 2.3 Chefes de TERRO — O Fosso (`15`) e A Torre (`15`)

Todos os 30 chefes abaixo utilizam folhas `128x128` (`4x4` + emissivo) e compartilham atualmente o mesmo turno genérico `_perform_boss_turn()` em `BattleManager.gd`:

| ID (`EnemyData`) | Nome | Estrutura / Andar | HP | `sprite_key` Atual |
| :--- | :--- | :--- | :---: | :--- |
| `terro_boss_fosso_r01` | Vigia da Fenda | Fosso R1 (Andar 10) | 1050 | `terro_boss_fosso_r01` (exclusivo) |
| `terro_boss_fosso_r02` | Micélio Soberano | Fosso R2 (Andar 20) | 1390 | `arena_flora` (reuso) |
| `terro_boss_fosso_r03` | Escavador Ferro-Negro | Fosso R3 (Andar 30) | 1730 | `arena_behemoth` (reuso) |
| `terro_boss_fosso_r04` | Hidra das Eclusas | Fosso R4 (Andar 40) | 2070 | `arena_leviathan` (reuso) |
| `terro_boss_fosso_r05` | Thane Autômato Khazad | Fosso R5 (Andar 50) | 2410 | `colosso_magitek` (reuso) |
| `terro_boss_fosso_r06` | Arbórea Ancestral | Fosso R6 (Andar 60) | 2750 | `arena_flora` (reuso) |
| `terro_boss_fosso_r07` | Ignisaur Cinzento | Fosso R7 (Andar 70) | 3090 | `arena_drake` (reuso) |
| `terro_boss_fosso_r08` | Monólito Prismático | Fosso R8 (Andar 80) | 3430 | `terro_boss_fosso_r01` (reuso) |
| `terro_boss_fosso_r09` | Rei Espectral Vorath | Fosso R9 (Andar 90) | 3770 | `arena_leviathan` (reuso) |
| `terro_boss_fosso_r10` | Arauto da Fenda | Fosso R10 (Andar 100) | 4110 | `arena_sandlion` (reuso) |
| `terro_boss_fosso_r11` | Ferreiro de Cinzas | Fosso R11 (Andar 110) | 4450 | `colosso_magitek` (reuso) |
| `terro_boss_fosso_r12` | Goliath Ossificado | Fosso R12 (Andar 120) | 4790 | `arena_drake` (reuso) |
| `terro_boss_fosso_r13` | Núcleo Quimérico | Fosso R13 (Andar 130) | 5130 | `arena_behemoth` (reuso) |
| `terro_boss_fosso_r14` | Avatar da Cicatriz | Fosso R14 (Andar 140) | 5470 | `arena_leviathan` (reuso) |
| `terro_boss_fosso_r15` | **Malakor, Soberano do Abismo** | **Fosso R15 (Supremo 150)** | 7610 | `terro_boss_fosso_r15` (exclusivo) |
| `terro_boss_torre_r01` | Colosso de Bronze | Torre R1 (Andar 10) | 1050 | `terro_boss_torre_r01` (exclusivo) |
| `terro_boss_torre_r02` | Arconte de Alabastro | Torre R2 (Andar 20) | 1390 | `arena_sandlion` (reuso) |
| `terro_boss_torre_r03` | Bibliotecário Eterno | Torre R3 (Andar 30) | 1730 | `arena_phoenix` (reuso) |
| `terro_boss_torre_r04` | Serafim das Flores | Torre R4 (Andar 40) | 2070 | `colosso_magitek` (reuso) |
| `terro_boss_torre_r05` | Campeão Forjado nas Estrelas | Torre R5 (Andar 50) | 2410 | `arena_behemoth` (reuso) |
| `terro_boss_torre_r06` | Cronometra Primordial | Torre R6 (Andar 60) | 2750 | `arena_drake` (reuso) |
| `terro_boss_torre_r07` | Astrônomo Cego | Torre R7 (Andar 70) | 3090 | `terro_boss_torre_r01` (reuso) |
| `terro_boss_torre_r08` | Grifo Tempestuoso | Torre R8 (Andar 80) | 3430 | `arena_phoenix` (reuso) |
| `terro_boss_torre_r09` | Querubim Luminar | Torre R9 (Andar 90) | 3770 | `colosso_magitek` (reuso) |
| `terro_boss_torre_r10` | Doppelgänger Rúnico | Torre R10 (Andar 100) | 4110 | `arena_drake` (reuso) |
| `terro_boss_torre_r11` | Arquimago Sintético | Torre R11 (Andar 110) | 4450 | `arena_sandlion` (reuso) |
| `terro_boss_torre_r12` | Titã da Antigravidade | Torre R12 (Andar 120) | 4790 | `arena_leviathan` (reuso) |
| `terro_boss_torre_r13` | Paradoxo Dourado | Torre R13 (Andar 130) | 5130 | `arena_phoenix` (reuso) |
| `terro_boss_torre_r14` | Regente da Coroa | Torre R14 (Andar 140) | 5470 | `colosso_magitek` (reuso) |
| `terro_boss_torre_r15` | **Aurelion, Guardião do Ápice** | **Torre R15 (Supremo 150)** | 7610 | `terro_boss_torre_r15` (exclusivo) |

---

## 3. Pipeline Atual de Animação & Shader (`CombatantNode.gd` / `sprite_flash.gdshader`)

- **`sprite_flash.gdshader`:** suporta `hframes`, `vframes`, `current_frame` linear (`row * hframes + col`), `emissive_tex` com `emissive_tint` e `emissive_strength`, `aura_color`/`aura_intensity`, `broken_tint`, `flash_color`/`flash_amount` e `shadows_disabled` + `alpha_scissor`.
- **`CombatantNode.gd`:** reproduz `play_anim(state)` procurando a linha em `_manifest_entry["rows"]`, fazendo fallback para `0` se ausente. Ainda **não** possui estados `move`, `windup`, `attack_phys`, `attack_magic`, `death` padronizados nem sincronia de animação `death` (atualmente apenas esmaga `sprite_mesh.scale.y = 0.05` ou executa `play_boss_collapse()`).
- **`SpellVFX.gd`:** `621` linhas com funções estáticas 3D (`play_weapon_slash`, `play_fire`, `play_thunder`, `play_ice`, `play_boss_plasma`, `play_boss_aether_cannon`, etc.), porém sem flipbooks pixel art `Sprite3D` + decal/telegraph no solo.

---

## 4. Referências Existentes em `references/`

- `references/.gdignore` (`0 bytes`) presente e ativo.
- `references/OCTOPATHTRAVELER/`: 30 arquivos `.jpg` contendo screenshots em alta resolução de *Octopath Traveler* e *Octopath Traveler II* (combate, vilas noturnas, exploração e chefes).
- `references/octopath_ref/raw_cache.json` (`11,924 bytes`): cache parcial contendo apenas a página `Inventor` extraída em teste anterior (categorias do Fandom retornaram gate Cloudflare `__cf_chl_rt_tk`).
