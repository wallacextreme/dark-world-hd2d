# ENEMY VISUAL CHANGELOG — DARK WORLD HD-2D REMASTER v3.0

**Branch:** `feature/enemy-art-remaster-v3` (base: `main @ 42ee7a7`)  
**Pipeline:** Blender 5.3.0 (`--gpu-backend opengl`, EEVEE dual-pass) + Python 3.14 Pixel Art Baker + Godot 4.4.1 Forward+ (`d3d12`)  
**Criaturas Remasterizadas:** **45 / 45 (100% — Zero clones ou recolors)**

---

## 1. Comparativo Antes -> Depois

| Métrica | Estado Original (Baseline) | Após Remaster v3.0 |
| --- | --- | --- |
| Total de `EnemyData` `.tres` | 45 | 45 (`REMASTERED_3D`) |
| `sprite_key`s únicos de inimigos | 19 (35 registros compartilhando 9 chaves) | **45 únicos (`1:1` por criatura)** |
| Chefes de TERRO compartilhando arte | 26 / 30 (`86.7%`) | **0 / 30 (`0%`)** |
| Origem da arte de inimigos | Composições 2D planas / overlays geométricos em windup/attack | **45 modelos 3D articulados (`.blend` + `.glb`) com `Armature` e 7 `Action`s 3D** |
| Mapas emissivos | Parcialmente sincronizados | **45 mapas pixel-locked** ao canal alfa interno (0 px vazando) |
| Paleta por criatura | Variável / não-padronizada | Curada `20–38` cores com contorno escuro de `1px` hue-shifted e dithering Bayer `4×4` interno |
| Inspeção no Bestiário 3D (`N`) | Apenas Sprite HD-2D | **Alternância `[Sprite HD-2D | Modelo 3D]` (GLB turntable sob demanda) + `[Emissivo: Normal | Destaque]`** |

---

## 2. Histórico de Ondas Executadas

### Onda A — Auditoria, Cofre Visual Playwright & Bancada Comparativa (`88dbbb2`)
- **GATE 0:** Backup completo de `asset_manifest.json`, 38 PNGs v2 e 45 `.tres` fora do repositório (`dark_world_backups/enemy_remaster_baseline/`), `BASELINE_HASHES.json` (SHA-256) e verificação das 11 suítes base.
- **GATE 1:** Catálogo mestre reconciliado (`docs/enemies/ENEMY_MASTER_CATALOG.md` + `.json`), captura Playwright de **24 referências reais** em *Octopath Traveler II* e *Final Fantasy Resonance* (`references/enemy_visual_research/` sob `.gdignore`), Bíblia de Direção de Arte 45/45 (`docs/enemies/ART_DIRECTION_BIBLE.md`), Scorecard 45/45 e bancada comparativa HTML/Playwright (`tools/enemy_art_workbench/index.html`).

### Onda B — Pipeline Blender 5.3 + 4 Criaturas Piloto (`d5a9b06`)
- Construção de `tools/blender_creature_pipeline/blender_core.py`, `pixel_art_baker.py` (GATE 3 automático), `pilot_builders.py`, `run_pipeline.py` e `tools/integrate_remastered_batch.py`.
- Modelagem, rigging, animação `7×4` e validação completa dos 4 pilotos:
  1. **`lobo_magitek`** (`64×64`, quadrúpede biomecânico, espinha voltaica e bobinas de flanco).
  2. **`colosso_magitek`** (`128×128`, colosso MK-IV com caldeiras assimétricas, reator de éter e martelo-pistão).
  3. **`terro_boss_fosso_r01`** (`128×128`, sentinela de obsidiana fraturada com 4 obeliscos flutuantes orbitando).
  4. **`arena_b6_phoenix`** (`128×128`, Soltravi com asas em camadas sobrepostas, bico dourado, crista e cauda em 3 fitas).
- Resolvido bloqueio de auto-scan da Godot sobre `.blend`: matrizes `.blend` isoladas em `assets/models/enemies_blend/` (`.gdignore`), mantendo todos os `.glb` e spritesheets ativos em `res://assets/`.

### Onda C — Produção em Escala (41 Criaturas Restantes em 4 Lotes)
- **Lote C1 (`5f73083`, 6 Comuns de Campanha `64×64`):** `soldado_imperial`, `arqueiro_imperial`, `automato_bronze`, `sentinela_magitek`, `mago_sombrio`, `espectro_eter`.
- **Lote C2 (`4b3a290`, 6 do Coliseu):** `arena_spore` (`64×64`), `arena_b1_behemoth`, `arena_b2_flora`, `arena_b3_drake`, `arena_b4_sandlion`, `arena_b5_leviathan` (`128×128`).
- **Lote C3 (14 Chefes do Fosso `r02..r15`, `128×128`):** Geometria e silhueta próprias para todos os guardiões (`Micélio Soberano`, `Escavador Ferro-Negro`, `Hidra das Eclusas` tricéfala, `Thane Autômato Khazad`, `Arbórea Ancestral`, `Ignisaur Cinzento`, `Monólito Prismático`, `Rei Espectral Vorath`, `Arauto da Fenda`, `Ferreiro de Cinzas`, `Goliath Ossificado`, `Núcleo Quimérico`, `Avatar da Cicatriz`) culminando no chefe supremo **Malakor, Soberano do Abismo (`r15`)** com 4 asas, Olho Soberano e lâmina abissal.
- **Lote C4 (15 Chefes da Torre `r01..r15`, `128×128`):** Geometria exclusiva para todos (`Colosso de Bronze`, `Arconte de Alabastro`, `Bibliotecário Eterno` com 4 tomos orbitantes, `Serafim das Flores`, `Campeão Forjado nas Estrelas`, `Cronometra Primordial` com 3 anéis armilares dentados, `Astrônomo Cego`, `Grifo Tempestuoso`, `Querubim Luminar`, `Doppelgänger Rúnico`, `Arquimago Sintético` com 3 esferas elementais, `Titã da Antigravidade`, `Paradoxo Dourado`, `Regente da Coroa`) culminando em **Aurelion, Guardião do Ápice (`r15`)** com 6 asas cristalinas, auréola armilar dupla e lança-sol.

### Onda D — Inspeção 3D no Bestiário, QA Total & Fechamento
- `ui/BestiaryMenu.gd`: barra adicional discreta com `Vista: Sprite HD-2D / Modelo 3D` (turntable do `.glb` sob demanda com `queue_free()` ao fechar/trocar) e `Emissivo: Normal / Destaque`, mantendo `UPDATE_DISABLED` ao fechar e 0 filhos residuais no palco VFX.
- Validação completa em bancada Playwright (`45/45` sem erros), regressão D3D12 completa e verificação do save do usuário.
