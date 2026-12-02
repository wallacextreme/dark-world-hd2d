# ENEMY MASTER CATALOG — Dark World HD-2D (Baseline Reconciliado)

## Resumo de Auditoria & Reconciliação
- **Total de `EnemyData` ativos (`.tres` / `BestiaryManager`):** `45` (37 chefes, 8 inimigos comuns)
- **`sprite_key`s de inimigos distintos no baseline (`asset_manifest.json`):** `19` (além de 4 heróis + 2 NPCs = 25 chaves totais no manifesto)
- **Entradas que compartilham spritesheet no baseline:** `35` (26 chefes intermediários de TERRO reutilizam folhas de Campanha/Coliseu/r01 por limitação anterior de pipeline; 100% ganharão modelos Blender e folhas próprias na Onda B/C)

## Tabela Mestra das 45 Criaturas

| # | ID | Nome | Categoria | Chefe / Fases | Arquétipo | `sprite_key` Atual | Frame | Reutilização | Prioridade | Estado |
| :---: | :--- | :--- | :---: | :---: | :--- | :--- | :---: | :--- | :---: | :---: |
| 1 | `arena_b1_behemoth` | Gorgon Behemoth | COLOSSEUM | Chefe F1/F2 | Beast / Armored Obsidian Behemoth | `arena_behemoth` | 128x128 | Compartilhado (4x) | COLOSSEUM_BOSS | PENDING_BASELINE |
| 2 | `arena_b2_flora` | Flora Devoradora | COLOSSEUM | Chefe F1/F2 | Flora / Carnivorous Queen Plant | `arena_flora` | 128x128 | Compartilhado (3x) | COLOSSEUM_BOSS | PENDING_BASELINE |
| 3 | `arena_b3_drake` | Tiranodraco das Cinzas | COLOSSEUM | Chefe F1/F2 | Dragon / Volcanic Ash Wyvern | `arena_drake` | 128x128 | Compartilhado (5x) | COLOSSEUM_BOSS | PENDING_BASELINE |
| 4 | `arena_b4_sandlion` | Leão-Formiga Abissal | COLOSSEUM | Chefe F1/F2 | Insectoid / Armored Sand Antlion | `arena_sandlion` | 128x128 | Compartilhado (4x) | COLOSSEUM_BOSS | PENDING_BASELINE |
| 5 | `arena_b5_leviathan` | Tubarão Abissal Cicatrizado | COLOSSEUM | Chefe F1/F2 | Aquatic / Scarred Abyssal Shark-Serpent | `arena_leviathan` | 128x128 | Compartilhado (5x) | COLOSSEUM_BOSS | PENDING_BASELINE |
| 6 | `arena_b6_phoenix` | Soltravi, A Fênix Eterna | COLOSSEUM | Chefe F1/F2 | Avian / Solar Eternal Phoenix | `arena_phoenix` | 128x128 | Compartilhado (4x) | PILOT | PENDING_BASELINE |
| 7 | `arena_spore` | Esporo Venenoso | COLOSSEUM | Comum | Flora / Toxic Floating Spore | `arena_spore` | 64x64 | Exclusivo | COLOSSEUM_COMMON | PENDING_BASELINE |
| 8 | `arqueiro_imperial` | Arqueiro Imperial | CAMPAIGN | Comum | Humanoid / Imperial Marksman | `arqueiro_imperial` | 64x64 | Exclusivo | CAMPAIGN_COMMON | PENDING_BASELINE |
| 9 | `automato_bronze` | Autômato de Bronze | CAMPAIGN | Comum | Construct / Heavy Bronze Automaton | `automato_bronze` | 64x64 | Exclusivo | CAMPAIGN_COMMON | PENDING_BASELINE |
| 10 | `colosso_magitek` | Colosso Magitek MK-IV | CAMPAIGN | Chefe F1/F2 | Colossus / Heavy Magitek Mech | `colosso_magitek` | 128x128 | Compartilhado (6x) | PILOT | PENDING_BASELINE |
| 11 | `espectro_eter` | Espectro do Éter | CAMPAIGN | Comum | Undead / Spectral Wraith | `espectro_eter` | 64x64 | Exclusivo | CAMPAIGN_COMMON | PENDING_BASELINE |
| 12 | `lobo_magitek` | Lobo Mecânico Magitek | CAMPAIGN | Comum | Beast / Quadruped Magitek Hound | `lobo_magitek` | 64x64 | Exclusivo | PILOT | PENDING_BASELINE |
| 13 | `mago_sombrio` | Mago Sombrio da Bruma | CAMPAIGN | Comum | Humanoid / Shadow Caster | `mago_sombrio` | 64x64 | Exclusivo | CAMPAIGN_COMMON | PENDING_BASELINE |
| 14 | `sentinela_magitek` | Sentinela Magitek | CAMPAIGN | Comum | Humanoid / Magitek Halberdier | `sentinela_magitek` | 64x64 | Exclusivo | CAMPAIGN_COMMON | PENDING_BASELINE |
| 15 | `soldado_imperial` | Soldado Imperial | CAMPAIGN | Comum | Humanoid / Imperial Heavy Infantry | `soldado_imperial` | 64x64 | Exclusivo | CAMPAIGN_COMMON | PENDING_BASELINE |
| 16 | `terro_boss_fosso_r01` | Vigia da Fenda | FOSSO | Chefe F1/F2 | Abyssal Sentinel / Lithophage Guardian | `terro_boss_fosso_r01` | 128x128 | Compartilhado (2x) | PILOT | PENDING_BASELINE |
| 17 | `terro_boss_fosso_r02` | Micélio Soberano | FOSSO | Chefe F1/F2 | Flora / Sovereign Mycelium Patriarch | `arena_flora` | 128x128 | Compartilhado (3x) | TERRO_FOSSO | PENDING_BASELINE |
| 18 | `terro_boss_fosso_r03` | Escavador Ferro-Negro | FOSSO | Chefe F1/F2 | Construct / Iron-Black Drill Juggernaut | `arena_behemoth` | 128x128 | Compartilhado (4x) | TERRO_FOSSO | PENDING_BASELINE |
| 19 | `terro_boss_fosso_r04` | Hidra das Eclusas | FOSSO | Chefe F1/F2 | Aquatic / Multi-Headed Lock Hydra | `arena_leviathan` | 128x128 | Compartilhado (5x) | TERRO_FOSSO | PENDING_BASELINE |
| 20 | `terro_boss_fosso_r05` | Thane Autômato Khazad | FOSSO | Chefe F1/F2 | Construct / Armored Khazad Steam Thane | `colosso_magitek` | 128x128 | Compartilhado (6x) | TERRO_FOSSO | PENDING_BASELINE |
| 21 | `terro_boss_fosso_r06` | Arbórea Ancestral | FOSSO | Chefe F1/F2 | Flora / Ancient Twisted Ent | `arena_flora` | 128x128 | Compartilhado (3x) | TERRO_FOSSO | PENDING_BASELINE |
| 22 | `terro_boss_fosso_r07` | Ignisaur Cinzento | FOSSO | Chefe F1/F2 | Dragon / Ashen Ignisaur Wyrm | `arena_drake` | 128x128 | Compartilhado (5x) | TERRO_FOSSO | PENDING_BASELINE |
| 23 | `terro_boss_fosso_r08` | Monólito Prismático | FOSSO | Chefe F1/F2 | Elemental / Floating Prismatic Monolith | `terro_boss_fosso_r01` | 128x128 | Compartilhado (2x) | TERRO_FOSSO | PENDING_BASELINE |
| 24 | `terro_boss_fosso_r09` | Rei Espectral Vorath | FOSSO | Chefe F1/F2 | Undead / Crowned Spectral King | `arena_leviathan` | 128x128 | Compartilhado (5x) | TERRO_FOSSO | PENDING_BASELINE |
| 25 | `terro_boss_fosso_r10` | Arauto da Fenda | FOSSO | Chefe F1/F2 | Insectoid / Winged Rift Herald | `arena_sandlion` | 128x128 | Compartilhado (4x) | TERRO_FOSSO | PENDING_BASELINE |
| 26 | `terro_boss_fosso_r11` | Ferreiro de Cinzas | FOSSO | Chefe F1/F2 | Humanoid-Colossus / Ashen Molten Forgemaster | `colosso_magitek` | 128x128 | Compartilhado (6x) | TERRO_FOSSO | PENDING_BASELINE |
| 27 | `terro_boss_fosso_r12` | Goliath Ossificado | FOSSO | Chefe F1/F2 | Undead-Giant / Ossified Bone Goliath | `arena_drake` | 128x128 | Compartilhado (5x) | TERRO_FOSSO | PENDING_BASELINE |
| 28 | `terro_boss_fosso_r13` | Núcleo Quimérico | FOSSO | Chefe F1/F2 | Chimera / Fused Magitek Core Beast | `arena_behemoth` | 128x128 | Compartilhado (4x) | TERRO_FOSSO | PENDING_BASELINE |
| 29 | `terro_boss_fosso_r14` | Avatar da Cicatriz | FOSSO | Chefe F1/F2 | Aberration / Living Scar Avatar | `arena_leviathan` | 128x128 | Compartilhado (5x) | TERRO_FOSSO | PENDING_BASELINE |
| 30 | `terro_boss_fosso_r15` | Malakor, Soberano do Abismo | FOSSO | Chefe F1/F2 | Supreme Boss / Malakor, Sovereign of the Abyss | `terro_boss_fosso_r15` | 128x128 | Exclusivo | SUPREME_BOSS | PENDING_BASELINE |
| 31 | `terro_boss_torre_r01` | Colosso de Bronze | TORRE | Chefe F1/F2 | Construct / Living Bronze Bell Colossus | `terro_boss_torre_r01` | 128x128 | Compartilhado (2x) | TERRO_TORRE | PENDING_BASELINE |
| 32 | `terro_boss_torre_r02` | Arconte de Alabastro | TORRE | Chefe F1/F2 | Celestial-Construct / Alabaster Winged Archon | `arena_sandlion` | 128x128 | Compartilhado (4x) | TERRO_TORRE | PENDING_BASELINE |
| 33 | `terro_boss_torre_r03` | Bibliotecário Eterno | TORRE | Chefe F1/F2 | Arcane / Eternal Librarian with Orbiting Tomes | `arena_phoenix` | 128x128 | Compartilhado (4x) | TERRO_TORRE | PENDING_BASELINE |
| 34 | `terro_boss_torre_r04` | Serafim das Flores | TORRE | Chefe F1/F2 | Celestial-Flora / Blossoming Glass Seraph | `colosso_magitek` | 128x128 | Compartilhado (6x) | TERRO_TORRE | PENDING_BASELINE |
| 35 | `terro_boss_torre_r05` | Campeão Forjado nas Estrelas | TORRE | Chefe F1/F2 | Knight / Star-Forged Astral Champion | `arena_behemoth` | 128x128 | Compartilhado (4x) | TERRO_TORRE | PENDING_BASELINE |
| 36 | `terro_boss_torre_r06` | Cronometra Primordial | TORRE | Chefe F1/F2 | Arcane-Construct / Primordial Chronometer | `arena_drake` | 128x128 | Compartilhado (5x) | TERRO_TORRE | PENDING_BASELINE |
| 37 | `terro_boss_torre_r07` | Astrônomo Cego | TORRE | Chefe F1/F2 | Mystic / Blind Astrolabe Astronomer | `terro_boss_torre_r01` | 128x128 | Compartilhado (2x) | TERRO_TORRE | PENDING_BASELINE |
| 38 | `terro_boss_torre_r08` | Grifo Tempestuoso | TORRE | Chefe F1/F2 | Avian-Beast / Storm-Winged Tempest Griffin | `arena_phoenix` | 128x128 | Compartilhado (4x) | TERRO_TORRE | PENDING_BASELINE |
| 39 | `terro_boss_torre_r09` | Querubim Luminar | TORRE | Chefe F1/F2 | Celestial / Radiant Halo Cherub | `colosso_magitek` | 128x128 | Compartilhado (6x) | TERRO_TORRE | PENDING_BASELINE |
| 40 | `terro_boss_torre_r10` | Doppelgänger Rúnico | TORRE | Chefe F1/F2 | Shadow-Construct / Runic Mirror Doppelganger | `arena_drake` | 128x128 | Compartilhado (5x) | TERRO_TORRE | PENDING_BASELINE |
| 41 | `terro_boss_torre_r11` | Arquimago Sintético | TORRE | Chefe F1/F2 | Mage-Construct / Synthetic Prism Archmage | `arena_sandlion` | 128x128 | Compartilhado (4x) | TERRO_TORRE | PENDING_BASELINE |
| 42 | `terro_boss_torre_r12` | Titã da Antigravidade | TORRE | Chefe F1/F2 | Colossus / Antigravity Floating Core Titan | `arena_leviathan` | 128x128 | Compartilhado (5x) | TERRO_TORRE | PENDING_BASELINE |
| 43 | `terro_boss_torre_r13` | Paradoxo Dourado | TORRE | Chefe F1/F2 | Temporal-Avian / Golden Paradox Twin-Wing | `arena_phoenix` | 128x128 | Compartilhado (4x) | TERRO_TORRE | PENDING_BASELINE |
| 44 | `terro_boss_torre_r14` | Regente da Coroa | TORRE | Chefe F1/F2 | Royal-Celestial / Crowned Regent of the Spire | `colosso_magitek` | 128x128 | Compartilhado (6x) | TERRO_TORRE | PENDING_BASELINE |
| 45 | `terro_boss_torre_r15` | Aurelion, Guardião do Ápice | TORRE | Chefe F1/F2 | Supreme Boss / Aurelion, Guardian of the Apex | `terro_boss_torre_r15` | 128x128 | Exclusivo | SUPREME_BOSS | PENDING_BASELINE |
