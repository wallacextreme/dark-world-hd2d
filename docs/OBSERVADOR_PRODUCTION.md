# OBSERVADOR ABISSAL (BOSS 001) — DOSSIÊ DE PRODUÇÃO & HOMOLOGAÇÃO (`v5.1`)

Produzido e homologado em **03/12/2026** como projeto-piloto inaugural da **DARK WORLD BOSS FACTORY** (`tentacled_creature`).

---

## 1. Matriz de Realidade Arquitetural (v5.1 §1)

| # | Funcionalidade | Arquivo / Símbolo Real | Estado | Ação Executada |
|---|---|---|---|---|
| 1 | Blender Studio Template | `assets/3d/templates/hd2d_enemy_studio.blend` | **PRESENTE** | Reutilizado integralmente (`EEVEE` 1-sample + 3 AOVs) |
| 2 | Kit Procedural Blender | `tools/enemy_art_workbench/hd2d_rig_kit.py` | **PRESENTE** | Reutilizado sem duplicação |
| 3 | Empacotador 3-Pass | `tools/enemy_art_workbench/render_and_pixelize.py` | **PARCIAL** | Ampliado retrocompatível com `--boss-config`, normalização unitária + fundo neutro `(128,128,255)` |
| 4 | Verificador Bancada | `tools/verify_enemy_workbench.py` | **PARCIAL** | Atualizado para contagem dinâmica lida de `enemy_master_catalog.json` |
| 5 | Carregador Normal Map | `AssetManifest.load_normal_texture()` (`AssetManifest.gd`) | **PRESENTE** | Validado com 3 passes sincronizados (e confirmado que `pixel_size` do manifest não é lido em runtime) |
| 6 | Shader Normal Map | `shaders/sprite_flash.gdshader` (`has_normal_map`, `normal_tex`) | **PRESENTE** | Validado visualmente nos painéis A/B/C/D D3D12 |
| 7 | CombatantNode Normal | `scenes/battle/CombatantNode.gd` (`_configure_visual`) | **PRESENTE** | Validado com escala `ps = 0.0335 * (boss_scale_multiplier / 2.6)` |
| 8 | Estúdio 3D Bestiário | `ui/BestiaryMenu.gd` (`_view_mode_3d`, `_btn_view_3d`) | **PARCIAL** | Adicionada barra `Auto / Frente / Costas / Esq / Dir` sem alterar sprite preview |
| 9 | Carregador GLB Inimigo | `ui/BestiaryMenu.gd` (`assets/models/enemies/%s/%s.glb`) | **PRESENTE** | Exportado `observador.glb` PBR com materiais Principled + Emission |
| 10 | Presets EnemyVFXLibrary | `scenes/battle/EnemyVFXLibrary.gd` (`PRESETS`) | **PRESENTE** | Adicionados `fx_ocular_beam` e `fx_antimagic_cone` |
| 11 | Receitas VFXController | `scenes/vfx/VFXController.gd` (`_get_recipe`) | **PRESENTE** | Sincronizados `fx_ocular_beam` e `fx_antimagic_cone` (orçamento `<= 1` shadow light) |
| 12 | Sequenciador Ultimate | `scenes/battle/BossSkillSequencer.gd` (`play_ultimate`) | **PRESENTE** | Validado ao vivo com `observador_ult` e retorno `shadow_lights = 0` |

---

## 2. Sonda Blender 5.3 & Orientação do Normal Map (v5.1 §2, §6)
- **Flag `--gpu-backend opengl`:** suportada e obrigatória em modo background.
- **Sonda Esfera (`tools/enemy_art_workbench/probe_blender53_normal.py`):**
  - `items=['albedo', 'emissive', 'normal']`, `aovs=['HD2D_Emissive', 'HD2D_Normal']`, `fcurves=6` (`CONSTANT`), `glb_bytes=23680`.
  - Polaridade Camera-Space medida: `nx_left = -0.552`, `nx_right = +0.557`, `ny_top = +0.548`, `ny_bot = -0.557`, `nz_center = +0.983`, `mean_vec_len = 1.000`.
- **Validação A/B/C/D na Godot 4.4.1 D3D12 (`tools/qa_screenshots/observador_normal_abcd.png`):**
  - **(A) Sem Normal Map vs (B) Normal Map ON (`0.85`):** `mean_diff_A_vs_B = 17.35` — luz direcional à direita esculpe nitidamente o hemisfério direito do corpo e tentáculos.
  - **(B) Luz Direita vs (C) Luz Azul à Esquerda:** `mean_diff_B_vs_C = 35.16` — flanco esquerdo acende sob luz fria sem inversão de relevo nem perda de paleta.
  - **(D) Iluminação Real da Arena:** contraste preservado com relevo tridimensional nas placas, esclera e presas.

---

## 3. Tabela de Calibração: Colosso Magitek vs Observador Abissal (v5.1 §4)

Evidência visual: `tools/qa_screenshots/observador_calibration_vs_colosso.png`

| Métrica | Colosso Magitek (`colosso_magitek`) | Observador Abissal (`observador`) |
|---|---|---|
| Célula / Folha | `128×128` (`512×896`) | `128×128` (`512×896`) |
| Blender `ortho_scale` | `6.4m` (`0.05 m/px`) | `6.4m` (`0.05 m/px`) |
| `boss_scale_multiplier` | `2.60` | `2.65` |
| `QuadMesh` físico na Arena | `4.288m × 4.288m` | `4.370m × 4.370m` |
| Relação ao chão (`Y=0`) | Apoiado (`Z=0`) | Flutuante (`+1.1m` levitação idle; colapso `Z->0` na Linha 6) |
| Margens / Clipping | `0` cortes | `0` cortes nos 10 tentáculos |
| Estouro branco ACES D3D12 | `0.36%` (`< 2.5%`) | **`0.09%`** (`< 2.5%`) |

---

## 4. Métricas Auditadas das 3 Folhas & Integridade do Save

- **Albedo (`observador_sheet_v2.png`):** `512×896`, **`43` cores únicas** (`<= 64`), **`0` pixels translúcidos**, **`0` pixels `#000000` puros**, contorno 1px abissal `#221226`.
- **Emissive (`observador_emissive_v2.png`):** `512×896`, cobertura **`4.28%`**, `silhouette_aligned = true`, brilho concentrado no olho central, 10 olhos secundários e flares de ataque, extinguindo no frame 28 (`death`).
- **Normal (`observador_normal_v2.png`):** `512×896`, **`100.0%` vetores unitários válidos**, fundo neutro `(128,128,255)`, `alpha_aligned = true`, importação linear sem compressão (`compress/mode=0`, `process/fix_alpha_border=false`, `detect_3d/compress_to=0`).
- **Modelo 3D Runtime (`observador.glb`):** `498.804` bytes, PBR `Principled BSDF` + emissivo ocular, testado nos ângulos `Frente / Costas / Esq / Dir` no `BestiaryMenu`.
- **Save do Usuário (`OS.get_user_data_dir()/saves/slot_1.json`):** `3265` bytes, SHA-256 inalterado (`8aa1a558f577197effb67483af4ff7f78244866f874e39c9545ca12eb448bc46`).
