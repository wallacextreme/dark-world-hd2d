# DARK WORLD HD-2D — TEMPLATE DE ENCOMENDA DE NOVO CHEFE (`BOSS 002+`)

Preencha esta ficha ao solicitar um novo chefe a um agente de IA utilizando a infraestrutura já homologada em [BOSS_ASSET_PIPELINE.md](BOSS_ASSET_PIPELINE.md).

---

## 1. Identificação & Arquétipo
- **ID técnico (snake_case):** `{boss_id}`
- **Nome em jogo:** `{Nome do Chefe}`
- **Título do Chefe (`boss_title`):** `{Subtítulo Épico}`
- **Região / Bioma (`habitat_region`):** `{Abismo | Castelo Imperial | Torre | Fosso | Coliseu | Floresta | Caverna | Ruinas Magitek}`
- **Perfil de Rig (`boss_rig_profiles.py`):** `{tentacled_creature | humanoid_colossus | quadruped_beast | winged_archon | serpentine_leviathan | segmented_horror | titan_construct}`

## 2. Direção Visual & Anatomia Original
- **Imagem de Referência (uso apenas inspiracional, nunca sobrescrever):** `references/{boss_id}_ref.jpg`
- **Silhueta & Anatomia Obrigatória:** descreva corpo, membros, cabeça/olhos, armas ou apêndices (ex.: número exato de tentáculos, asas, cabeças).
- **Paleta de 4 Bandas + Rim Light + Emissivo:**
  - Deep Shadow: `#...`
  - Mid Shadow: `#...`
  - Base Color: `#...`
  - Highlight: `#...`
  - Emissive Focal: `#...` (apenas órgãos energéticos/olhos/runas; máximo ~5–18% da silhueta).
- **Regra Texel (`128×128` @ `0.05 m/px`):** confirmar que nenhum apêndice crítico tem raio `< 0.13m` e nenhum olho funcional tem diâmetro `< 0.30m`.

## 3. Coreografia das 7 Linhas (`7×4` Stepped `CONSTANT`)
- `0 - idle`: postura base de flutuação/guarda + detalhe orgânico (piscadas, brasas, asas).
- `1 - move`: avanço ou levitação direcional.
- `2 - windup`: telegrafia visual clara (carga emissiva / postura / armas convergindo).
- `3 - attack_phys`: antecipação → golpe físico → recuperação.
- `4 - attack_magic`: conjuração → disparo energético focal → recuo.
- `5 - hit`: recuo e contração de impacto.
- `6 - death`: colapso ancorado no solo (`Z >= 0`) e extinção de brilho emissivo no quadro 28.

## 4. Integração Combat / Bestiário / VFX (Não-Destrutiva)
- **Inserção em encontros?** `[ ] Apenas Bestiário & Arena QA (padrão)` / `[ ] Sim (especificar cena/região)`
- **Escala inicial (`boss_scale_multiplier`):** `2.6` (calibrar visualmente frente a `colosso_magitek` e `vael`).
- **4 Ataques (`EnemyAttackData`):**
  1. Físico (`attack_phys`) — `vfx_id`: `{existente ou novo}`
  2. Mágico (`attack_magic`) — `vfx_id`: `{existente ou novo}`
  3. Fase 2 (`phase_requirement = 2`) — `vfx_id`: `{existente ou novo}`
  4. Ultimate Telegrafado (`is_telegraphed = true`) — `BossSkillSequencer`

## 5. Comando de Inicialização para o Agente
> *"Siga integralmente `docs/BOSS_ASSET_PIPELINE.md`, `tools/enemy_art_workbench/hd2d_rig_kit.py`, `tools/enemy_art_workbench/render_and_pixelize.py` e `tools/enemy_art_workbench/validate_boss_assets.py`. Crie `assets/3d/enemies/{boss_id}/boss_spec.json` e `tools/enemy_art_workbench/build_{boss_id}_boss.py`, valide os Gates 0..8 com evidências na Godot Forward+ D3D12 (comparação contra `colosso_magitek`, Normal Map A/B/C/D, Bestiário 2D+3D e regressão com contagem dinâmica + SHA-256 intacto do save)."*
