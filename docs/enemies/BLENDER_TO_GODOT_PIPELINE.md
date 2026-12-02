# BLENDER TO GODOT PIPELINE — Enemy Art Remaster v3.0

Pipeline técnico oficial de produção de criaturas para **Dark World HD-2D** (`Blender 5.3.0` + `Python 3.14` + `Godot 4.4.1 Forward+`).

---

## 1. Visão Geral do Fluxo

1. **Planejamento & Direção de Arte:** Ficha em `docs/enemies/ART_DIRECTION_BIBLE.md` + referências reais em `references/enemy_visual_research/SOURCE_MANIFEST.json`.
2. **Modelagem Procedural Orgânica/Mecânica em Blender 5.3 (`tools/blender_creature_pipeline/blender_core.py`):**
   - Backend obrigatório no hardware Intel UHD Graphics 630: `--background --gpu-backend opengl` com motor `BLENDER_EEVEE`.
   - Topologia construída com `bmesh` + modificadores `SUBSURF`, `BEVEL`, `SOLIDIFY`, reamostragem limpa e **UV Smart Project** organizado por peça.
   - Materiais PBR individuais por família (escama orgânica, quitina, bronze oxidado, pedra obsídiana rachada, cristal translúcido emissivo, osso envelhecido, liga magitek escovada, tecidos/espectro).
   - **Armature & Skinning:** Esqueleto com hierarquia anatômica (`root`, `pelvis`, `spine`, `chest`, `head`, `jaw/visor`, `arm_L/R`, `leg_L/R`, `wing_L/R`, `tail_0..2`, `weapon/pincer`), pesos limpos por bone/envelope.
   - **7 Actions (`7×4 = 28` quadros):**
     - `idle` (row 0, 4 quadros: respiração/hover/pulso emissivo)
     - `move` (row 1, 4 quadros: ciclo de passada/voo/levitação)
     - `windup` (row 2, 4 quadros: recolhimento/antecipação/sobrecarga)
     - `attack_phys` (row 3, 4 quadros: estocada/patada/golpe pesado com peso e recuperação)
     - `attack_magic` (row 4, 4 quadros: canalização arcana + pico emissivo)
     - `hit` (row 5, 4 quadros: recuo de impacto e compressão)
     - `death` (row 6, 4 quadros: colapso/desintegração/queda ao solo)
3. **Exportação 3D & Render Ortográfico Dual-Pass (`assets/models/enemies/<id>/`):**
   - Salva `<id>.blend` completo com rig e ações.
   - Exporta `<id>.glb` otimizado (`export_apply=True`, vértices limpos, PBR compatível com Godot 4.4.1) para inspeção opcional sob demanda no Estúdio 3D do Bestiário.
   - Renderiza em câmera ortográfica fixa (`Z=0` sempre apoiado no mesmo plano do chão, escala consistente em todos os 28 quadros, resolução 4× supersampling: `256×256` para comuns `64px` e `512×512` para chefes `128px`) dois passes idênticos:
     - **Beauty RGBA:** iluminação HD-2D 3-pontos (Key quente `#ffd9a6`, Rim frio `#6ac4ff`, Fill suave `#8898c0`), fundo `film_transparent = True`.
     - **Emission Mask RGBA:** força materiais não-emissivos para preto e renderiza apenas olhos, núcleos, runas, fendas de magma e cristais luminosos.
4. **Pixel Art HD-2D Baker (`tools/blender_creature_pipeline/pixel_art_baker.py`):**
   - Recorte nítido (*alpha-scissor* sem halo cinza) + silhueta consistente apoiada na linha de base inferior.
   - Downsampling *cluster-preserving* para `64×64` ou `128×128`, seguido de contorno pixel-perfect de `1px` em tom escurecido da cor adjacente (`#0a0c12` nas bordas externas).
   - Quantização controlada para paleta curada de `20–32` cores por criatura + *Bayer 4×4* sutil apenas em gradientes internos.
   - Alinhamento pixel a pixel do mapa emissivo (`*_emissive_v2.png`) mascarado pelo canal alfa do `*_sheet_v2.png` (zero contorno deslocado!).
   - Validação automática **GATE 3** antes da gravação final (dimensões `256×448` ou `512×896`, ausência de quadros vazios, diferença entre quadros no mesmo estado, linha de base estável, transparência correta e zero vazamento de emissivo fora do corpo).
5. **Integração Godot 4.4.1 (`assets/asset_manifest.json` + `resources/enemies/*.tres`):**
   - Cada uma das 45 criaturas possui `sprite_key` único apontando para `res://assets/sprites/<id>_sheet_v2.png` e `res://assets/sprites/<id>_emissive_v2.png`, preservando os aliases `walk`, `attack` e `cast`.
   - Execução obrigatória de `--headless --import --path .` + validação visual na bancada Playwright + suítes `--qa-gate=6..22` sob Direct3D 12.
