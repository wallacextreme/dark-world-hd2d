# DARK WORLD HD-2D — BOSS FACTORY PIPELINE (`v5.1`)

Pipeline oficial, determinístico e reutilizável para produção de chefes originais em **Blender 5.3 (3-Pass AOV + PBR `.glb`) → HD-2D Pixel Art → Godot Engine 4.4.1 (Forward+ D3D12)**.

---

## 1. Arquitetura em Duas Camadas

### Camada Universal (Reutilizável por 100% dos Chefes)
Localizada em `tools/enemy_art_workbench/` e `assets/3d/templates/`:
- **Estúdio Padrão:** `assets/3d/templates/hd2d_enemy_studio.blend` (`BLENDER_EEVEE`, `taa_render_samples=1`, `use_raytracing=False`, `filter_size=0.01`, `film_transparent=True`, `Standard/None`, 3 AOVs sincronizados `albedo`, `HD2D_Emissive`, `HD2D_Normal`).
- **Kit Procedural Blender:** `tools/enemy_art_workbench/hd2d_rig_kit.py` (`open_studio_template`, `make_toon_mat`, construtores `BMesh`, `set_constant_keyframes`, `save_and_export`).
- **Perfis de Rig:** `tools/enemy_art_workbench/boss_rig_profiles.py` (`tentacled_creature` homologado; contratos prontos para `humanoid_colossus`, `quadruped_beast`, `winged_archon`, `serpentine_leviathan`, `segmented_horror`, `titan_construct`).
- **Empacotador 3-Pass:** `tools/enemy_art_workbench/render_and_pixelize.py` (aceita `--boss-config <boss_spec.json>` ou catálogo mestre).
- **Validador Automático:** `tools/enemy_art_workbench/validate_boss_assets.py`.
- **QA D3D12 na Arena:** `tools/qa_arena_capture.tscn` (`--rendering-driver d3d12`).

### Camada Específica por Chefe
- `assets/3d/enemies/{id}/boss_spec.json` — Especificação declarativa.
- `tools/enemy_art_workbench/build_{id}_boss.py` — Geometria autoral, materiais `HD2D_ToonShader`, animações `CONSTANT` (`1..28`) e turnaround Gate 1.
- `assets/3d/enemies/{id}/{id}.blend` — Fonte editável (ignorada pela Godot via `assets/3d/.gdignore`).
- `assets/models/enemies/{id}/{id}.glb` — Modelo 3D PBR para o **Modo 3D** do Bestiário.
- `assets/sprites/{id}_{sheet,emissive,normal}_v2.png` — Folhas `512×896` (`7×4` de `128×128`).
- `resources/enemies/{id}.tres` — `EnemyData` + `EnemyAttackData`.

---

## 2. Leis Técnicas Obrigatórias

### 2.1 Lei de Densidade Texel (`128×128`)
- Com câmera ortográfica de chefe (`ortho_scale = 6.4m`, `texel = 0.05 m/px`), **`1 pixel = 5 cm`**.
- **Espessura mínima:** membros/pedúnculos `>= 0.13m–0.18m` de raio (`3–5 px`), olhos secundários `>= 0.30m` de diâmetro (`>= 6 px`), presas/detalhes críticos `>= 0.10m`.
- **Zero clipping:** mantenha margem segura nas bordas dos `6.4m × 6.4m`, inclusive durante `attack_phys` / `attack_magic`.
- **Morte ancorada:** na Linha 6 (`death`, frames `25..28`), o chefe deve assentar sobre `Z >= 0` sem atravessar o piso.

### 2.2 Convenções Críticas da API do Blender 5.3
- Execute com: `"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --gpu-backend opengl --python-exit-code 1 --python ...`
- Compositor usa `scene.compositing_node_group` e `CompositorNodeOutputFile` (`fo.format.media_type = 'IMAGE'` antes de `file_format = 'PNG'`, e `fo.file_output_items`).
- Actions usam hierarquia em camadas (`act.layers[].strips[].channelbags[].fcurves`), todas travadas em interpolação **`CONSTANT`**.
- **Eixo de bone vertical:** no Blender, `+Y local = +Z global`! Rotações de guinada horizontal (*yaw*) em bones verticais usam `rot=(0, angle, 0)`; achatamentos verticais usam `scale=(expand, Z_squash, expand)`.
- **GLB PBR:** o `.blend` deve preservar `HD2D_ToonShader` para o AOV pipeline; a conversão `Principled BSDF` ocorre apenas em memória antes de `export_scene.gltf`.

### 2.3 Contrato de Texturas 3-Pass e Métricas Separadas
- **Albedo (`_sheet_v2.png`):** `512×896`, `<= 64` cores globais (sem dithering fervente), alpha binário (`< 140 → 0`, `>= 140 → 255`), contorno externo 1px matizado com zero `#000000` puro.
- **Emissive (`_emissive_v2.png`):** `512×896`, alinhado à silhueta, regiões não emissivas em preto transparente permitidas.
- **Normal (`_normal_v2.png`):** `512×896`, Camera-Space decodificado linearmente, vetores unitários normalizados dentro da silhueta, fundo fora da silhueta em neutro **`(128, 128, 255)`**, e `.import` da Godot sem compressão destrutiva (`compress/mode=0`, `mipmaps/generate=false`).

### 2.4 Contrato Godot Engine 4.4.1 (`Forward+ D3D12`)
- Contrato único `7×4`: `0=idle`, `1=move`, `2=windup`, `3=attack_phys`, `4=attack_magic`, `5=hit`, `6=death`.
- `CombatantNode.gd` escala chefes por `ps = 0.0335 * (boss_scale_multiplier / 2.6)` (`asset_manifest.json` não controla `pixel_size`).
- Orçamento de luz: `VFXController.get_active_shadow_light_count() <= 1`; estouro branco ACES `< 2.5%`.
- Todos os presets usados em `EnemyAttackData.vfx_id` devem existir simultaneamente em `EnemyVFXLibrary.PRESETS` e `VFXController._get_recipe` + flipbook `assets/vfx/{id}.png` (`576×96`).

---

## 3. Comandos Padrão de Execução & Homologação

```powershell
# 1. Construir .blend, turnaround Gate 1 e .glb PBR
"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --gpu-backend opengl --python-exit-code 1 `
  --python "tools/enemy_art_workbench/build_{id}_boss.py"

# 2. Renderizar 28x3 AOVs e empacotar 3 spritesheets HD-2D
"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b "assets/3d/enemies/{id}/{id}.blend" `
  --gpu-backend opengl --python-exit-code 1 `
  --python "tools/enemy_art_workbench/render_and_pixelize.py" -- --enemy-id {id} --boss-config "assets/3d/enemies/{id}/boss_spec.json"

# 3. Validar pacote Boss Factory
python tools/enemy_art_workbench/validate_boss_assets.py --boss-config "assets/3d/enemies/{id}/boss_spec.json"

# 4. Importar e validar na Godot Forward+ D3D12
"tools/godot/Godot_v4.4.1-stable_win64_console.exe" --headless --path . --import
"tools/godot/Godot_v4.4.1-stable_win64_console.exe" --rendering-driver d3d12 --path . "res://tools/qa_arena_capture.tscn" -- --enemy-id {id}
"tools/godot/Godot_v4.4.1-stable_win64_console.exe" --rendering-driver d3d12 --path . "res://tools/vfx_aaa_gate1.tscn"
"tools/godot/Godot_v4.4.1-stable_win64_console.exe" --rendering-driver d3d12 --path . "res://tools/bestiary_qa_gate2.tscn"
"tools/godot/Godot_v4.4.1-stable_win64_console.exe" --rendering-driver d3d12 --path . "res://tools/bestiary_qa_gate3.tscn"
```
