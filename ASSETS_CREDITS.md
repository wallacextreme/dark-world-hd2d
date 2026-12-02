# ASSETS CREDITS (Open-Source / CC0 / CC-BY / OGA-BY)

## Spritesheets Pixel Art Reais
- **Vael, Lyra, Kael, Sera, Mercador Alden, Guarda Mirelle, Soldado Imperial, Arqueiro Imperial, Mago Sombrio, Autômato de Bronze, Espectro do Éter:** Gerados via [Universal LPC Spritesheet Character Generator](https://liberatedpixelcup.github.io/Universal-LPC-Spritesheet-Character-Generator/) — Autores diversos do projeto Liberated Pixel Cup (licenças `CC-BY-SA 3.0` / `GPL 3.0` / `OGA-BY` / `CC0`). Detalhes completos por camada salvos em `tools/downloads/lpc_*_credits.txt`.
- **Lobo Mecânico Magitek (`wolfsheet5.png`):** [OpenGameArt — LPC Wolf Animation](https://opengameart.org/content/lpc-wolf-animation) — Autores: `William.Thompsonj` & `Stephen "Redshrike" Challener` | Licença: `CC-BY 3.0` / `OGA-BY 3.0`.
- **Colosso Magitek MK-IV & 7 Chefes/Inimigos do Coliseu (`CC0 1.0`):** Spritesheets e retratos pixel art originais gerados via `tools/generate_boss_sprite.py` e `tools/generate_arena_bosses.py`.
- **Guardiões de Terro Região 1 & Chefes Supremos Andar 150 (`Vigia da Fenda`, `Colosso de Bronze`, `Malakor, Soberano do Abismo`, `Aurelion, Guardião do Ápice`) & Relíquias (`CC0 1.0`):** Spritesheets `128x128` (`512x512` + mapas emissivos) e ícones `16x16` originais gerados via `tools/generate_terro_bosses.py`.
- **Folhas Completas de Animação `7x4` (`*_sheet_v2.png` + `*_emissive_v2.png`) & 14 Flipbooks VFX em `res://assets/vfx/` (`CC0 1.0`):** Gerados via `tools/build_enemy_sheets_v2.py` e `tools/generate_enemy_vfx_flipbooks.py`.
- **Retratos de Personagens (`res://assets/ui/portraits/`, `CC0 1.0`):** 10 retratos 96x96 em pixel art gerados via `tools/generate_portraits.py`.

## Modelos 3D Diorama, Texturas PBR, Ícones, Música & SFX (`CC0 1.0`)
- **Modelos 3D Arquitetônicos (`res://assets/models/*.glb`, `interiors/*.glb`, `ruins/*.glb`, `colosseum/*.glb`, `terro/*.glb`):** Modelados no Blender 5.3 via `tools/generate_world_models.py`, `tools/generate_interior_models.py`, `tools/generate_ruins_models.py`, `tools/generate_save_crystal.py`, `tools/generate_colosseum_models.py` e `tools/generate_terro_models.py`.
- **Malhas 3D de VFX (`res://assets/models/vfx/*.glb`, `CC0 1.0`):** 10 malhas procedurais UV-mapeadas modeladas no Blender 5.3 via `tools/generate_vfx_meshes.py`.
- **Texturas Pixel Art + Mapas PBR Sobel & Decals (`res://assets/textures/`):** Gerados via `tools/process_assets.py` e `tools/upgrade_hd2d_textures.py`.
- **Ícones `16x16` (`res://assets/icons/`) & Áudios 16-bit WAV (`res://assets/audio/`):** Gerados via `tools/process_assets.py`, `tools/generate_music.py`, `tools/generate_terro_music.py` (`bgm_terro_sanctuary.wav`, `bgm_terro_fosso.wav`, `bgm_terro_torre.wav`) e `tools/generate_vfx_sfx.py` (`boost_charge_1..3.wav`, `break_shatter_aaa.wav`).
