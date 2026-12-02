# TERRO: THE SCAR OF THE WORLD — ARQUITETURA TÉCNICA

**Versão de Arquitetura:** Etapas 1–3 (`scripts/terro/`, `scenes/terro/`, `ui/Terro*.tscn`)  
**Motor Alvo:** Godot `4.4.1` Forward+ (`--rendering-driver d3d12` na Intel UHD Graphics 630)  
**Regra de Ouro:** Expansão 100% aditiva e nativa ao **Dark World HD-2D**, sem alterar ou duplicar os sistemas base de combate, mundo ou persistência existentes.

---

## 1. Estrutura de Arquivos (Etapas 1–3 e Roadmap)

```text
scripts/terro/
├── TerroTypes.gd          # Enums (Structure, RoomKind, ObjectiveKind, EventKind, EnemyModifier, Direction) & matemática 1..150
├── TerroRegionData.gd     # Resource tipado de região (identidade visual, kit 3D, áudio, inimigos, perigos/bênçãos, chefe)
├── TerroSeed.gd           # Derivação determinística isolada (mix split-62bit sem uso do RNG global)
├── TerroCatalog.gd        # Registro completo das 30 regiões (15 Fosso + 15 Torre), 300 andares e compatibilidade de objetivos
├── TerroFloorData.gd      # Contrato do grafo de salas, validação BFS com chave-antes-tranca e serialização JSON
├── TerroProgressState.gd  # Estado persistente independente para Fosso e Torre (recordes, checkpoints, expedição ativa)
└── TerroGenerator.gd      # Gerador procedural híbrido determinístico 3D (5..9 salas, caminhos alternativos, chefe % 10, fallback)

scenes/terro/
├── TerroSanctuary.tscn/.gd     # Hub 3D HD-2D de Terro (Portal Vermelho, Portal Azul/Dourado, Obelisco, Veyra, Kaelen, Cristais)
├── TerroPortal.gd              # Portal interativo para O Fosso / A Torre com prompt único e brilho animado
├── TerroStatusObelisk.gd       # Obelisco de consulta global das 30 regiões e recordes
├── TerroRoomModule.gd          # Módulo 3D reutilizável (piso PBR, colisão, cutaway Sul 0.44m, portas/arcos simétricos, selos)
├── TerroExitPortal.gd          # Portal de avanço ao próximo andar / retorno ao Santuário
├── TerroMechanism.gd           # Alavancas / cristais que destravam selos da saída (Etapa 4/5)
├── TerroChest.gd               # Baús padrão e secretos com persistência por expedição
├── TerroHazardZone.gd          # Perigos telegrafados (Pressão do Abismo no Fosso)
├── TerroEventNode.gd           # Eventos procedurais (Altar de Bênçãos, Mercador Perdido, Aventureiro Ferido, Inscrições, Fontes)
├── TerroEnemyNode.gd           # Encontros patrulha e Guardiões Regionais no mapa 3D
└── TerroFloorScene.tscn/.gd    # Cena executora do andar procedural ativo (atmosfera regional, BattleArena, HUD layer=14)

ui/
├── TerroSanctuaryMenu.tscn/.gd # Modal de seleção Fosso/Torre, checkpoints e catálogo das 30 regiões (CanvasLayer layer=50)
├── TerroExpeditionHUD.tscn/.gd # HUD de expedição (estrutura, região, andar, objetivo, pressão/bênçãos, retirada em layer=14)
└── TerroBlessingMenu.tscn/.gd  # Seletor da Ressonância Celestial na Torre em CanvasLayer layer=50

assets/models/terro/            # 10 modelos .glb originais esculpidos no Blender 5.3 (tools/generate_terro_models.py)

tools/
├── build_terro_sanctuary.gd    # Construtor programático de TerroSanctuaryMenu & TerroSanctuary (--build=terro_sanctuary)
├── build_terro_floor_scene.gd  # Construtor programático de TerroExpeditionHUD & TerroFloorScene (--build=terro_floor)
├── terro_qa_gate1.gd           # Suíte headless automatizada de validação da Etapa 1
└── terro_qa_gate3.gd           # Stress test procedural headless de 500+ seeds / 300 andares da Etapa 3
```

---

## 2. Fórmulas Centrais de Progressão (300 Níveis)

- **Estruturas independentes:** `TerroTypes.Structure.FOSSO` e `TerroTypes.Structure.TORRE`
- **Intervalo válido:** `1 .. 150` por estrutura (`300` IDs exclusivos: `fosso_001`..`fosso_150`, `torre_001`..`torre_150`)
- **Região:** `floori((floor_num - 1) / 10) + 1` (`1 .. 15`)
- **Nível interno na região:** `((floor_num - 1) % 10) + 1` (`1 .. 10`)
- **Chefe regional:** `floor_num % 10 == 0` (`30` chefes únicos: `terro_boss_fosso_r01`..`terro_boss_torre_r15`)
- **Chefes supremos:** `floor_num == 150` (*Malakor, Soberano do Abismo* e *Aurelion, Guardião do Ápice*)
- **Checkpoints:** `floor_num % 5 == 0` (5, 10, 15, ..., 150)

---

## 3. Kits Modulares 3D (Blender 5.3 + Pipeline HD-2D)

Para manter estética Triple-A HD-2D sem gargalo de memória/draw calls na **Intel UHD 630**:

### O Fosso (5 Kits Modulares + Variações por Região)
1. `fosso_kit_cavern` — Cavernas do Limiar (R1), Veias de Cristal (R8)
2. `fosso_kit_fungal` — Bosque Fúngico (R2), Floresta Subterrânea (R6)
3. `fosso_kit_forge` — Minas de Ferro Negro (R3), Cidade Anã Sepultada (R5), Mar de Cinzas (R7), Forja Sepulcral (R11)
4. `fosso_kit_crypt` — Catacumbas Afogadas (R4), Necrópole dos Reis (R9), Ossuário dos Titãs (R12)
5. `fosso_kit_abyss` — Abismo Corrompido (R10), Labirinto Vivo (R13), Coração da Cicatriz (R14), Trono do Abismo (R15)

### A Torre (5 Kits Modulares + Variações por Região)
1. `torre_kit_marble` — Portão de Bronze (R1), Salões de Mármore (R2)
2. `torre_kit_library` — Biblioteca Suspensa (R3), Observatório das Nuvens (R7), Espelho Arcano (R10), Laboratório dos Arcanistas (R11)
3. `torre_kit_clockwork` — Arsenal Astral (R5), Relógios Celestes (R6), Salões do Tempo (R13)
4. `torre_kit_skybridge` — Jardins Celestes (R4), Pontes do Vento (R8), Jardim Invertido (R12)
5. `torre_kit_celestial` — Catedral de Luz (R9), Coroa Celestial (R14), Ápice Eterno (R15)

---

## 4. Contrato de UI & Pós-Processamento (`HD2DPostGradeLayer`)

`SceneTransition.gd` mantém `_post_grade_layer` estritamente em `CanvasLayer.layer = 0`. Portanto, **toda nova UI de Terro** (HUD de expedição, painel do Santuário, seletor de bênçãos da Torre, checkpoint e resumo de andar) deve ser montada em `CanvasLayer` com `layer >= 10` (`14` para HUD contínuo, `50` para menus modais) utilizando `res://ui/hd2d_theme.tres`.

---

## 5. Estratégia de Seeds & Validação de Grafo (`TerroSeed` + `TerroFloorData`)

- `TerroSeed.derive_floor_seed(master_seed, expedition_id, structure, region_idx, floor_num, attempt)` produz seeds determinísticas de 62 bits positivos com mixer próprio, **sem tocar** no estado global de `randi()`/`seed()`.
- `TerroFloorData.validate_graph()` executa BFS a partir de `entrance_room_id` coletando `unlock_keys` presentes em salas já alcançadas antes de liberar arestas `locked = true`, impedindo geração de chaves atrás de suas próprias portas ou saídas/objetivos/baús inalcançáveis.

---

## 6. Roadmap de Integração (Etapas 2–10)

- **Etapa 2:** `TerroSanctuary.tscn` (Hub 3D + portais Fosso/Torre + NPCs + Cristal + Painel Status + `WorldMap.gd`).
- **Etapa 3:** `TerroGenerator.gd` + módulos 3D com conectores compatíveis + `Scene` instanciador + fallback determinístico.
- **Etapas 4 & 5:** Slices verticais jogáveis completos de Fosso R1 (níveis 1–10 + Guardião) e Torre R1 (níveis 1–10 + Bênçãos + Guardião).
- **Etapa 6 (Concluída):** `TerroDifficulty.gd` calcula curvas monotônicas (`hp_mult <= 7.50`, `atk_mult <= 3.80`, `def_mult <= 2.60`, `spd_mult <= 1.55`), sorteia modificadores determinísticos por região via `TerroSeed` e clona `EnemyData` via `duplicate(true)` com metadados `terro_modifiers`. `BattleManager.start_terro_encounter(enemy_list, context)` aplica bênçãos ativas e modificadores de combate (`REGENERATIVE`, `FRENZIED`, `VAMPIRIC`, `CURSED`, `ARMORED`, `ARCANE`, `PROTECTOR`, `UNSTABLE`) preservando `_is_arena_battle = false` e a campanha principal intactos.
- **Etapa 7 (Concluída):** `tools/generate_terro_bosses.py` gera os Chefes Supremos `128x128` do andar 150 (`terro_boss_fosso_r15` *Malakor* e `terro_boss_torre_r15` *Aurelion*), `tools/build_terro_300_resources.gd` gera os 30 `.tres` de chefes (`guaranteed_drop = null` para idempotência no `TerroFloorScene`) e 30 equipamentos/relíquias únicos (`WEAPON`/`ARMOR`/`RELIC`), e `TerroRoomModule._resolve_kit_profile()` varia texturas PBR + `.glb` nos 5+5 kits modulares para os 300 andares.
- **Etapa 8 (Concluída):** `SaveManager.gd` (`SAVE_VERSION = 2`) executa `migrate_save_dict()` para upgrades seguros `v1 -> v2`, gravação atômica (`.tmp` + `.bak` + recuperação automática em falha de leitura), persistência de `terro_progress` + `world.terro_runtime` e retomada exata no andar em `TerroFloorScene.gd`.
- **Etapa 9 (Concluída):** 3 trilhas WAV em loop dedicadas via `tools/generate_terro_music.py` (`bgm_terro_sanctuary`, `bgm_terro_fosso`, `bgm_terro_torre`), 100% das 30 regiões em `TerroCatalog` com áudios válidos em disco, partículas atmosféricas `CPUParticles3D` por bioma e presets **Ultra** vs **Leve** otimizados na Intel UHD 630 (`87.81 -> 30.73 ms/frame`).
- **Etapa 10 (Concluída):** Resolução de `sprite_key` em `TerroEnemyNode.gd`, matriz completa de **18 suítes QA + métricas (`Exit 0`)**, documentação final (`TERRO_FINAL_REPORT.md`, `PROGRESS.md`, `README.md`) e pacote standalone Windows `v1.2.0.0` exportado e validado diretamente nos gates `--qa-gate=16` e `--qa-gate=20`.
