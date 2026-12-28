# Dark World HD-2D

## Retomar o desenvolvimento

Este ponto de continuação fica na branch `feature/enemy-art-remaster-v3`. Use Git, Godot 4.4.1 e o renderizador Forward+. Para editar os modelos originais, use o Blender. As cenas do jogo já incluem os recursos preparados.

```sh
git clone --branch feature/enemy-art-remaster-v3 https://github.com/wallacextreme/dark-world-hd2d.git
cd dark-world-hd2d
```

Importe o arquivo `project.godot` da raiz pelo gerenciador de projetos do Godot. Aguarde o fim da importação e pressione F5. O editor recria o cache local. Os saves pessoais e os executáveis ficam fora do repositório. Antes de trocar de computador, envie seus próximos commits para essa mesma branch. No outro computador, rode `git pull --ff-only` com a branch aberta.

[Guia das caçadas](docs/Guilda_de_Caca.md) · [Testes de estratégias](docs/Estrategias_Guilda.md) · [Missões dos moradores](docs/Missoes_dos_moradores.md)

## Histórico da demonstração

[![Godot Engine](https://img.shields.io/badge/Godot-4.4.1%20Forward%2B-478CBF?logo=godotengine&logoColor=white)](https://godotengine.org/)
[![Blender](https://img.shields.io/badge/Blender-5.3%20Diorama%203D-E87D0D?logo=blender&logoColor=white)](https://www.blender.org/)
[![License: Open Assets](https://img.shields.io/badge/Assets-CC0%20%2F%20CC--BY--SA%20%2F%20OGA--BY-2EA44F)](#cr%C3%A9ditos--licen%C3%A7as-de-assets)
[![QA Gates](https://img.shields.io/badge/QA%20Gates-22%20Gates%20Passing-brightgreen)](#como-auditar--rodar-os-testes-automatizados-ai--qa)

Vertical Slice **JRPG HD-2D** desenvolvido do zero em **Godot 4.4.1 (Forward+)**, combinando sprites pixel art billboarded em dioramas 3D com iluminação volumétrica, *tilt-shift* Depth of Field, shaders customizados, **VFX 3D Blender + Shaders de Erosão/Estilhaço**, combate tático ATB com **Boost (`BP`)**, **Fraquezas / BREAK / 4 Poderes Latentes com Cut-In**, **Bestiário & Laboratório VFX 3D (`N`)**, **Ciclo Dia/Noite (`T`)** e a expansão procedural **TERRO: THE SCAR OF THE WORLD** (**300 níveis** divididos entre **O Fosso** e **A Torre**).

> **[Download da Demo Jogável para Windows (.exe Standalone — v1.3.0)](https://github.com/wallacextreme/dark-world-hd2d/releases/latest)**
> *(Pacote portátil com `.pck` embutido — basta extrair o `.zip` e executar `DarkWorldHD2D.exe`, sem necessidade de instalar a Godot.)*

---

## Showcase Visual

| Tela Título Diorama Ao Vivo | Vila de Valenfort (Chiaroscuro HD-2D) |
| :---: | :---: |
| ![Tela Título](docs/screenshots/01_title_screen.png) | ![Vila de Valenfort](docs/screenshots/02_valenfort_village.png) |

| Interiores Cutaway & Porta 3D | Party de 4 Heróis com Seguidores |
| :---: | :---: |
| ![Biblioteca](docs/screenshots/03_interior_library.png) | ![Seguidores](docs/screenshots/04_party_followers.png) |

| Diálogos com Retratos 96x96 | Combate ATB Wait / Break / Limit Break |
| :---: | :---: |
| ![Diálogos](docs/screenshots/05_dialogue_portraits.png) | ![Combate 4 Heróis](docs/screenshots/06_battle_4heroes.png) |

| Chefe Multi-Fase (Ruínas Magitek) | Coliseu dos Campeões (6 Tiers) |
| :---: | :---: |
| ![Colosso Magitek](docs/screenshots/07_boss_colosso.png) | ![Coliseu Fênix](docs/screenshots/08_colosseum_phoenix.png) |

| Santuário de Terro (Hub Procedural) | O Fosso — Bioma & Partículas HD-2D |
| :---: | :---: |
| ![Santuário de Terro](docs/screenshots/09_terro_sanctuary.png) | ![Fosso Bioma](docs/screenshots/10_terro_fosso_biome.png) |

| A Torre — Checkpoints & Bênçãos | Chefe Supremo Andar 150 (Malakor) |
| :---: | :---: |
| ![Torre Checkpoint](docs/screenshots/11_terro_torre_checkpoint.png) | ![Malakor Andar 150](docs/screenshots/12_terro_supreme_boss.png) |

| VFX 3D Boost Lv.3 (Blender + HDR) | BREAK Shatter 3D & Hitstop |
| :---: | :---: |
| ![VFX Boost Lv.3](docs/screenshots/13_vfx_boost_lv3_spell.png) | ![BREAK Shatter 3D](docs/screenshots/14_vfx_break_shatter.png) |

| Poderes Latentes com Cut-In (4 Heróis) | Coreografia de Chefe & Auras de Status |
| :---: | :---: |
| ![Cut-In Poder Latente](docs/screenshots/15_vfx_latent_cutin_vael.png) | ![Boss Sequencer](docs/screenshots/16_vfx_boss_choreography.png) |

| Ciclo Dia/Noite em Valenfort (`T`) | Bestiário 3D & Laboratório VFX (`N`) |
| :---: | :---: |
| ![Valenfort Dia](docs/screenshots/17_vfx_village_day.png) | ![Laboratório VFX 3D](docs/screenshots/18_vfx_bestiary_lab.png) |

---

## Principais Sistemas Implementados

- **Renderização & Pipeline HD-2D (`shaders/` + `DioramaMaterials.gd`):**
  - Pós-processamento global (`hd2d_post_grade.gdshader`) com *split-toning* frio/quente, curva S, vinheta nos 4 cantos e presets por bioma.
  - Feixes de luz volumétricos (`god_ray.gdshader`), folhagem *alpha-scissor* animada pelo vento (`wind_foliage.gdshader`), água com refração/espuma (`realistic_water.gdshader`), poças de chuva (`wet_cobblestone.gdshader`) e contorno dourado pulsante para *Limit Break* (`sprite_flash.gdshader` com `shadows_disabled` preservando sombra projetada).
  - Mapeamento PBR triplanar em *world-space* + `Decal`s de Oclusão Ambiental e desgaste em pedra/madeira/areia.
  - **Preset de Desempenho em Tempo Real (`F1`):** Alterna entre **Ultra** e **Leve** (calibrado e testado em **Intel UHD Graphics 630** via Direct3D 12).
  - **Ciclo Dia/Noite & Câmera Cinemática (`TimeOfDayManager.gd`, `HD2DCamera.gd`):**
    - Alternância dinâmica **`[T]`** (ou no Menu de Opções) entre **Noite, Alvorada, Dia e Crepúsculo** em Valenfort e Estrada do Crepúsculo, ajustando luzes, janelas emissivas e preset do `HD2DPostGradeLayer`.
    - Foco e *screen-shake* cinematográficos em golpes e `BREAK!`, além de **3 modos de câmera persistentes (`C`)**: *HD-2D Clássico*, *Isométrico Tático* (`Q`/`E` em `90°` na exploração) e *Top-Down*.
  - **VFX AAA 3D, Boost BP, Poderes Latentes & Bestiário (`VFXController.gd`, `BestiaryMenu.gd`):**
    - **10 malhas `.glb`** geradas no Blender 5.3 + **4 shaders** (`vfx_erosion_energy`, `vfx_slash_arc`, `vfx_break_shatter`, `vfx_status_aura`), sombras dinâmicas dos `Sprite3D` recortadas por alpha (máx. `1 OmniLight3D` com sombra no Ultra; `0` no Leve `F1`).
    - Sistema de **Boost `BP` (`0..5`, `Q`/`E`/`R`)** escalando multi-hits e magias, **4 Poderes Latentes exclusivos com Cut-In (`LatentCutIn`)**, auras 3D de status (`StatusAuraVisual`), `BossSkillSequencer` e **Bestiário & Laboratório VFX 3D (`N`)** com 45 criaturas (`7x4`) + aba `Heróis`.
  - **Exploração & Expansão TERRO (`MainWorld.gd`, `TerroGenerator.gd`):**
    - Party completa de **4 heróis jogáveis** (**Vael**, **Lyra**, **Kael** e **Sera**) andando em formação por trilha na exploração, com troca de líder visível em tempo real via **`Tab`**.
    - 4 regiões principais navegáveis pelo **Mapa-Múndi (`M`)** + expansão **TERRO: THE SCAR OF THE WORLD** com **Santuário de Terro**, **O Fosso (150 níveis de descida)** e **A Torre (150 níveis de ascensão)** em 30 regiões, 10 kits visuais 3D modulares, checkpoints a cada 5 andares e **30 Chefes Regionais + 2 Chefes Supremos 128x128** com relíquias exclusivas.
- **Combate ATB Modo Wait, Fraquezas & Progressão (`BattleManager.gd`, `CombatantNode.gd`, `SpellVFX.gd`):**
  - Barra ATB em tempo real que pausa durante submenus de escolha (*Wait Mode*).
  - Escudos elementais, interrupção de golpes telegrafados (`BREAK!`, `2x` de dano), barra de **Limit Break**, buffs/debuffs (`DEF+`, `ATK+`, quebra de defesa), `REVIVE`, **25 equipamentos** (`.tres`), **15 magias** com VFX 3D dedicados e **15 inimigos/chefes**.
- **Diálogos, Quests, Save/Load & Trilha 16-Bit:**
  - `DialogueBox` com retratos pixel art `96x96`, texto *typewriter* com BBCode e ramificações contextuais nos NPCs.
  - `QuestManager` com missão principal + 3 secundárias, marcadores `!`/`?` nos NPCs, HUD rastreador persistente e **Diário de Missões (`J`)**.
  - `SaveManager` v2 com **3 slots JSON** e gravação atômica (`.tmp` + `.bak`), migração retrocompatível `v1 -> v2`, **Cristais de Salvamento 3D**, menu de pausa (`Esc`) e **Tela Título** com diorama ao vivo.
  - **11 trilhas musicais stereo 16-bit em loop contínuo** (incluindo temas dedicados de Terro em crossfade nos buses `Master` / `BGM` / `SFX`) e **27 efeitos sonoros** gerados proceduralmente via Python.

---

## Controles na Demo

| Tecla | Ação |
| :--- | :--- |
| Clique Esquerdo | Confirmar / Avançar diálogo / Interagir com NPC, Porta, Baú próximo / Clicar direto no alvo 3D em batalha |
| Clique Direito | Voltar / Cancelar / Fechar menu |
| `W A S D` / `Setas` | Movimentar a party / Navegar nos menus |
| `Enter` / `Espaço` / `Z` | Interagir (NPCs, Baús, Alavancas, Cristais, Portas) / Confirmar |
| `Esc` / `X` | Cancelar / Fechar menus / Menu de Pausa |
| `Tab` | Alternar líder visível na exploração (Vael, Lyra, Kael, Sera) |
| `I` | Menu de Equipamentos, Status, EXP e Magias |
| `J` | Diário de Missões (Quests) |
| `M` | Mapa-Múndi HD-2D (Viagem Rápida) |
| `C` / `Q` / `E` | Alternar Câmera (`HD-2D` / `Isométrica` / `Top-Down`) e rotacionar `90°` (Exploração) / Boost `BP` (Batalha) |
| `R` | Incrementar Boost `BP` em Batalha (`0..3`) |
| `T` | Alternar Ciclo Dia/Noite (`Noite`, `Alvorada`, `Dia`, `Crepúsculo`) |
| `N` | Abrir Bestiário & Laboratório VFX 3D |
| `F1` | Overlay de FPS/Diagnóstico & Preset **Ultra / Leve** |
| `B` / `K` | Iniciar batalha na área / Encher barra de Limit Break (debug) |

---

## Arquitetura do Repositório

Consulte a documentação técnica completa para leitura e auditoria:
- [`ARCHITECTURE.md`](ARCHITECTURE.md) — Mapa detalhado de Autoloads, cena raiz, shaders, dados `.tres`, UI e exportação.
- [`PROGRESS.md`](PROGRESS.md) — Histórico incremental completo do Etapa 0 ao Sprint 8, decisões técnicas e bugs corrigidos.
- [`ASSETS_CREDITS.md`](ASSETS_CREDITS.md) — Origem, geradores e licenças de todos os spritesheets, modelos `.glb`, texturas e áudios.

```text
Dark World/
├── autoload/         # Singletons globais (EventBus, GameManager, QuestManager, AudioManager, SaveManager, SceneTransition)
├── scenes/           # Cenas 3D (TitleScreen, MainWorld, OutskirtsRoad, MagitekRuins, ColosseumArena, Interiors, Battle, Characters)
├── scripts/          # Resources tipados (CharacterData, EnemyData, EquipmentData, SpellData, ArenaRegistry) & DioramaMaterials
├── shaders/          # Shaders GLSL Godot 4 (hd2d_post_grade, god_ray, wind_foliage, wet_cobblestone, realistic_water, sprite_flash, vignette)
├── ui/               # HUDs e menus temáticos (BattleHUD, DialogueBox, QuestJournal, EquipmentMenu, ShopMenu, WorldMap, SaveLoadMenu, OptionsMenu)
├── resources/        # Instâncias .tres (4 heróis, 25 equipamentos, 15 magias, 15 inimigos)
├── assets/           # Spritesheets, modelos .glb (Blender 5.3), texturas PBR Sobel + decals, ícones 16x16 e áudios WAV 16-bit
├── tools/            # Scripts Python/GDScript geradores de assets, construtores de cenas (BuilderRunner) e auditorias
└── docs/screenshots/ # Capturas de validação dos Sprints 4–8
```

---

## Como Auditar / Rodar os Testes Automatizados (AI & QA)

Todo o projeto possui **construtor programático de cenas** e **suíte ponta a ponta de regressão (`--qa-gate`)** em [`autoload/SceneTransition.gd`](autoload/SceneTransition.gd). Com o **Godot 4.4.1** instalado no `PATH` (ou apontando para o executável):

```powershell
# Executar o jogo diretamente pela engine
godot --path .

# Rodar a suíte E2E do Sprint 8 (party 4 heróis, seguidores, diálogo, quests, combate REVIVE, Save/Load)
godot --path . -- --qa-gate=15

# Hotfix v1.1 (UI alto contraste, magias da Lyra, mouse completo, prompt 3D único)
godot --path . -- --qa-gate=16

# Expansão TERRO (Santuário, Fosso/Torre 300 andares, Chefes Supremos 150, Save v2, UHD 630)
godot --path . --headless -s res://tools/terro_qa_gate1.gd
godot --path . --headless -s res://tools/terro_qa_gate3.gd
godot --path . --headless -s res://tools/terro_qa_gate6_7.gd
godot --path . --headless res://tools/terro_qa_gate8.tscn
foreach ($g in 17,18,19,20) { godot --path . -- --qa-gate=$g }

# Bestiário 3D, VFX AAA, Boost BP, Poderes Latentes e regressão completa (6, 8..22)
foreach ($g in 6,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22) {
    godot --rendering-driver d3d12 --path . -- --qa-gate=$g
    if ($LASTEXITCODE -ne 0) { throw "QA Gate $g falhou!" }
}

# Auditoria numérica de exposição / white blowout das capturas
python tools/verify_sprint7_metrics.py
```

*Nota:* Em ambientes headless ou sem suporte nativo a Vulkan, utilize `--rendering-driver d3d12` no Windows.

---

## Créditos & Licenças de Assets

- **Engine & Ferramentas:** Godot Engine `4.4.1` (MIT), Blender `5.3` (GPL), Python `3.14` (`Pillow`, `NumPy`, `Wave`, `Playwright`).
- **Spritesheets LPC & OpenGameArt:** Detalhamento completo por camada e autores em [`ASSETS_CREDITS.md`](ASSETS_CREDITS.md) e [`tools/downloads/`](tools/downloads/) (`CC-BY-SA 3.0`, `CC-BY 3.0`, `OGA-BY 3.0`, `GPL 3.0`).
- **Código-fonte, shaders, modelos `.glb`, texturas PBR, retratos, chefes e áudio procedural:** Originais do projeto (`CC0 1.0` / Open-Source).
