class_name TerroCatalog
extends RefCounted

static var _cached: bool = false
static var _regions: Array[TerroRegionData] = []
static var _by_id: Dictionary = {}


static func _ensure_loaded() -> void:
	if _cached:
		return
	_cached = true
	_regions.clear()
	_by_id.clear()
	_build_fosso_regions()
	_build_torre_regions()


static func _add_region(r: TerroRegionData) -> void:
	_regions.append(r)
	_by_id[r.id] = r


static func _make_region(
	structure: TerroTypes.Structure,
	idx: int,
	nome: String,
	subtitulo: String,
	descricao: String,
	kit_id: String,
	pal_pri: Color,
	pal_sec: Color,
	pal_acc: Color,
	fog_col: Color,
	light_preset: String,
	post_preset: String,
	prop_tags: Array[String],
	particle_tag: String,
	bgm_id: String,
	ambience_id: String,
	enemies: Array[String],
	mods: Array[int],
	rooms: Array[int],
	objs: Array[int],
	events: Array[int],
	hazards: Array[String],
	puzzles: Array[String],
	special_tag: String,
	blessing_tags: Array[String],
	boss_name: String,
	boss_title: String
) -> TerroRegionData:
	var r: TerroRegionData = TerroRegionData.new()
	r.id = TerroTypes.make_region_id(structure, idx)
	r.structure = structure
	r.region_index = idx
	r.floor_start = (idx - 1) * TerroTypes.FLOORS_PER_REGION + 1
	r.floor_end = idx * TerroTypes.FLOORS_PER_REGION
	r.nome = nome
	r.subtitulo = subtitulo
	r.descricao = descricao
	r.kit_id = kit_id
	r.palette_primary = pal_pri
	r.palette_secondary = pal_sec
	r.palette_accent = pal_acc
	r.fog_color = fog_col
	r.lighting_preset = light_preset
	r.post_grade_preset = post_preset
	r.prop_tags = prop_tags
	r.particle_tag = particle_tag
	r.bgm_id = bgm_id
	r.ambience_id = ambience_id
	r.boss_bgm_id = "bgm_boss"
	r.enemy_pool_ids = enemies
	r.allowed_modifiers = mods
	r.compatible_rooms = rooms
	r.possible_objectives = objs
	r.possible_events = events
	r.hazard_tags = hazards
	r.puzzle_tags = puzzles
	if structure == TerroTypes.Structure.FOSSO:
		r.abyss_pressure_tag = special_tag
		r.celestial_blessing_tags = []
	else:
		r.abyss_pressure_tag = ""
		r.celestial_blessing_tags = blessing_tags
	r.boss_id = TerroTypes.make_boss_id(structure, idx)
	r.boss_name = boss_name
	r.boss_title = boss_title
	r.boss_is_supreme = (idx == TerroTypes.REGIONS_PER_STRUCTURE)
	r.reward_item_id = "terro_%s_r%02d_relic" % [TerroTypes.structure_to_id(structure), idx]
	r.reward_gold_bonus = 300 + idx * 180 + (1500 if r.boss_is_supreme else 0)
	r.reward_exp_bonus = 240 + idx * 140 + (1200 if r.boss_is_supreme else 0)
	r.recommended_level = 3 + (idx - 1) * 4
	return r


static func _build_fosso_regions() -> void:
	var base_rooms: Array[int] = [
		TerroTypes.RoomKind.ENTRANCE,
		TerroTypes.RoomKind.SMALL,
		TerroTypes.RoomKind.MEDIUM,
		TerroTypes.RoomKind.LARGE,
		TerroTypes.RoomKind.CORRIDOR_STRAIGHT,
		TerroTypes.RoomKind.CORRIDOR_TURN,
		TerroTypes.RoomKind.INTERSECTION,
		TerroTypes.RoomKind.TREASURE,
		TerroTypes.RoomKind.SECRET,
		TerroTypes.RoomKind.MECHANISM,
		TerroTypes.RoomKind.HAZARD,
		TerroTypes.RoomKind.REST,
		TerroTypes.RoomKind.EXIT,
	]
	var specs: Array[Dictionary] = [
		{
			"idx": 1, "nome": "Cavernas do Limiar", "sub": "Níveis 1–10 • O Primeiro Degrau",
			"desc": "Galerias úmidas de calcário e veios de quartzo frio onde a fenda de Terro rasga a terra.",
			"kit": "fosso_kit_cavern", "p1": Color("#2a323f"), "p2": Color("#4b586e"), "acc": Color("#5ad8ff"), "fog": Color("#090d14"),
			"light": "fosso_cavern_cool", "post": "ruins_magitek", "part": "cave_dust_cyan",
			"bgm": "bgm_terro_fosso", "amb": "rain_loop",
			"props": ["stalactite", "quartz_cluster", "broken_cart", "torch_iron"],
			"enemies": ["soldado_imperial", "lobo_magitek", "espectro_eter"],
			"mods": [TerroTypes.EnemyModifier.ARMORED, TerroTypes.EnemyModifier.FRENZIED],
			"objs": [TerroTypes.ObjectiveKind.EXPLORATION, TerroTypes.ObjectiveKind.MECHANISMS, TerroTypes.ObjectiveKind.TREASURE, TerroTypes.ObjectiveKind.HUNT],
			"ev": [TerroTypes.EventKind.MYSTERIOUS_CRYSTAL, TerroTypes.EventKind.WOUNDED_ADVENTURER, TerroTypes.EventKind.HIDDEN_TREASURE, TerroTypes.EventKind.LOST_MERCHANT],
			"haz": ["falling_stalactite", "slick_stone"], "puz": ["pressure_rune_plate", "crystal_beacon"],
			"press": "Umidade Penetrante (-5% VEL em névoa densa)",
			"boss": "Vigia da Fenda", "btitle": "Sentinela Litofágica do Limiar",
		},
		{
			"idx": 2, "nome": "Bosque Fúngico", "sub": "Níveis 11–20 • Esporos Bioluminescentes",
			"desc": "Cogumelos gigantes iluminam desfiladeiros úmidos saturados de micélio tóxico.",
			"kit": "fosso_kit_fungal", "p1": Color("#1d3b38"), "p2": Color("#386a5e"), "acc": Color("#7affb2"), "fog": Color("#071512"),
			"light": "fosso_fungal_biolum", "post": "outskirts", "part": "spore_drift",
			"bgm": "bgm_terro_fosso", "amb": "rain_loop",
			"props": ["giant_shroom", "spore_pod", "mossy_root", "rotten_bridge"],
			"enemies": ["arena_spore", "lobo_magitek", "mago_sombrio"],
			"mods": [TerroTypes.EnemyModifier.CURSED, TerroTypes.EnemyModifier.REGENERATIVE],
			"objs": [TerroTypes.ObjectiveKind.DESTRUCTION, TerroTypes.ObjectiveKind.SURVIVAL, TerroTypes.ObjectiveKind.RESCUE, TerroTypes.ObjectiveKind.EXPLORATION],
			"ev": [TerroTypes.EventKind.HUNTER_MONSTER, TerroTypes.EventKind.MYSTERIOUS_CRYSTAL, TerroTypes.EventKind.CURSED_ROOM, TerroTypes.EventKind.SECRET_PASSAGE],
			"haz": ["toxic_spores", "acid_pool"], "puz": ["spore_vent_valve", "mycelium_seal"],
			"press": "Nuvem de Esporos (veneno em poças fúngicas)",
			"boss": "Micélio Soberano", "btitle": "Patriarca dos Esporos Abissais",
		},
		{
			"idx": 3, "nome": "Minas de Ferro Negro", "sub": "Níveis 21–30 • Trilhos Abandonados",
			"desc": "Escavações industriais esquecidas, vagonetas enferrujadas e caldeiras ainda sob pressão.",
			"kit": "fosso_kit_forge", "p1": Color("#2d2724"), "p2": Color("#5c4a3e"), "acc": Color("#ff9c42"), "fog": Color("#120d0a"),
			"light": "fosso_mine_amber", "post": "ruins_magitek", "part": "coal_embers",
			"bgm": "bgm_ruins", "amb": "rain_loop",
			"props": ["mine_track", "ore_cart", "iron_girder", "steam_vent"],
			"enemies": ["automato_bronze", "soldado_imperial", "arqueiro_imperial"],
			"mods": [TerroTypes.EnemyModifier.ARMORED, TerroTypes.EnemyModifier.IGNITED, TerroTypes.EnemyModifier.PROTECTOR],
			"objs": [TerroTypes.ObjectiveKind.MECHANISMS, TerroTypes.ObjectiveKind.INVESTIGATION, TerroTypes.ObjectiveKind.TREASURE, TerroTypes.ObjectiveKind.EXPLORATION],
			"ev": [TerroTypes.EventKind.LOST_MERCHANT, TerroTypes.EventKind.ENERGY_SOURCE, TerroTypes.EventKind.HIDDEN_TREASURE, TerroTypes.EventKind.RARE_CREATURE],
			"haz": ["steam_jet", "collapsed_rail"], "puz": ["rail_switch", "boiler_pressure"],
			"press": "Fuligem Pesada (risco de jatos térmicos)",
			"boss": "Escavador Ferro-Negro", "btitle": "Colosso Perfurador da Terceira Veia",
		},
		{
			"idx": 4, "nome": "Catacumbas Afogadas", "sub": "Níveis 31–40 • Câmaras Submersas",
			"desc": "Galerias sepulcrais inundadas por rios subterrâneos de águas negras e ecos profundos.",
			"kit": "fosso_kit_crypt", "p1": Color("#182c3b"), "p2": Color("#30536b"), "acc": Color("#63e6ff"), "fog": Color("#061018"),
			"light": "fosso_sunken_blue", "post": "village_night", "part": "water_droplets",
			"bgm": "bgm_ruins", "amb": "rain_loop",
			"props": ["sunken_pillar", "floodgate", "water_canal", "barnacle_urn"],
			"enemies": ["espectro_eter", "arena_b5_leviathan", "mago_sombrio"],
			"mods": [TerroTypes.EnemyModifier.FREEZING, TerroTypes.EnemyModifier.VAMPIRIC],
			"objs": [TerroTypes.ObjectiveKind.MECHANISMS, TerroTypes.ObjectiveKind.SURVIVAL, TerroTypes.ObjectiveKind.RESCUE, TerroTypes.ObjectiveKind.PUZZLE],
			"ev": [TerroTypes.EventKind.WOUNDED_ADVENTURER, TerroTypes.EventKind.REWARD_CHAMBER, TerroTypes.EventKind.NARRATIVE_EVENT, TerroTypes.EventKind.MYSTERIOUS_CRYSTAL],
			"haz": ["freezing_current", "flooded_floor"], "puz": ["sluice_lever", "tidal_glyph"],
			"press": "Pressão Hidrostática (correntes frias drenam MP gradualmente)",
			"boss": "Hidra das Eclusas", "btitle": "Terror Submerso das Catacumbas",
		},
		{
			"idx": 5, "nome": "Cidade Anã Sepultada", "sub": "Níveis 41–50 • Cidadela Sob a Rocha",
			"desc": "Bulevares de basalto esculpido e forjas colossais engolidas por um terremoto ancestral.",
			"kit": "fosso_kit_forge", "p1": Color("#342925"), "p2": Color("#705440"), "acc": Color("#ffc857"), "fog": Color("#130e0b"),
			"light": "fosso_dwarf_gold", "post": "interior_warm", "part": "golden_ash",
			"bgm": "bgm_village", "amb": "rain_loop",
			"props": ["dwarf_monolith", "bronze_gate", "anvil_altar", "stone_arcade"],
			"enemies": ["automato_bronze", "arena_b1_behemoth", "arqueiro_imperial"],
			"mods": [TerroTypes.EnemyModifier.ARMORED, TerroTypes.EnemyModifier.PROTECTOR, TerroTypes.EnemyModifier.FRENZIED],
			"objs": [TerroTypes.ObjectiveKind.INVESTIGATION, TerroTypes.ObjectiveKind.PUZZLE, TerroTypes.ObjectiveKind.TREASURE, TerroTypes.ObjectiveKind.MECHANISMS],
			"ev": [TerroTypes.EventKind.LOST_MERCHANT, TerroTypes.EventKind.NARRATIVE_EVENT, TerroTypes.EventKind.REWARD_CHAMBER, TerroTypes.EventKind.SECRET_PASSAGE],
			"haz": ["crumbling_bridge", "lava_trough"], "puz": ["runic_lock", "pedestal_weight"],
			"press": "Peso da Montanha (armadilhas sísmicas ativadas por tremor)",
			"boss": "Thane Autômato Khazad", "btitle": "Guardião da Cidadela Sepultada",
		},
		{
			"idx": 6, "nome": "Floresta Subterrânea", "sub": "Níveis 51–60 • Raízes do Mundo",
			"desc": "Árvores petrificadas e copas luminescentes sustentam um ecossistema inteiro abaixo da crosta.",
			"kit": "fosso_kit_fungal", "p1": Color("#173326"), "p2": Color("#2d6146"), "acc": Color("#94ff7a"), "fog": Color("#06140c"),
			"light": "fosso_roots_emerald", "post": "outskirts", "part": "pollen_fireflies",
			"bgm": "bgm_terro_fosso", "amb": "rain_loop",
			"props": ["colossal_root", "glow_fern", "vine_arch", "ancient_stump"],
			"enemies": ["arena_b2_flora", "arena_spore", "lobo_magitek"],
			"mods": [TerroTypes.EnemyModifier.REGENERATIVE, TerroTypes.EnemyModifier.PROTECTOR, TerroTypes.EnemyModifier.CURSED],
			"objs": [TerroTypes.ObjectiveKind.HUNT, TerroTypes.ObjectiveKind.RESCUE, TerroTypes.ObjectiveKind.DESTRUCTION, TerroTypes.ObjectiveKind.EXPLORATION],
			"ev": [TerroTypes.EventKind.RARE_CREATURE, TerroTypes.EventKind.HUNTER_MONSTER, TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.WOUNDED_ADVENTURER],
			"haz": ["thorny_briars", "spore_mist"], "puz": ["root_totem", "sun_seed_basin"],
			"press": "Seiva Voraz (vinhas vivas dificultam fuga despreparada)",
			"boss": "Arbórea Ancestral", "btitle": "Mãe das Raízes Subterrâneas",
		},
		{
			"idx": 7, "nome": "Mar de Cinzas", "sub": "Níveis 61–70 • Deserto Vulcânico",
			"desc": "Dunas de cinza negra sobre rios de magma, onde o ar tremula com calor extremo.",
			"kit": "fosso_kit_forge", "p1": Color("#381e1a"), "p2": Color("#753224"), "acc": Color("#ff5e2b"), "fog": Color("#1a0906"),
			"light": "fosso_magma_crimson", "post": "colosseum_sunset", "part": "magma_sparks",
			"bgm": "bgm_colosseum", "amb": "rain_loop",
			"props": ["obsidian_spire", "magma_fissure", "charred_rib", "brazier_giant"],
			"enemies": ["arena_b3_drake", "arena_b4_sandlion", "mago_sombrio"],
			"mods": [TerroTypes.EnemyModifier.IGNITED, TerroTypes.EnemyModifier.FRENZIED, TerroTypes.EnemyModifier.UNSTABLE],
			"objs": [TerroTypes.ObjectiveKind.SURVIVAL, TerroTypes.ObjectiveKind.DESTRUCTION, TerroTypes.ObjectiveKind.HUNT, TerroTypes.ObjectiveKind.EXPLORATION],
			"ev": [TerroTypes.EventKind.ENERGY_SOURCE, TerroTypes.EventKind.HUNTER_MONSTER, TerroTypes.EventKind.CURSED_ROOM, TerroTypes.EventKind.HIDDEN_TREASURE],
			"haz": ["lava_eruption", "ash_storm"], "puz": ["obsidian_mirror", "heat_seal"],
			"press": "Calor Escaldante (fissuras causam queimadura em piso instável)",
			"boss": "Ignisaur Cinzento", "btitle": "Soberano do Mar de Cinzas",
		},
		{
			"idx": 8, "nome": "Veias de Cristal", "sub": "Níveis 71–80 • Ressonância Arcana",
			"desc": "Prismas colossais pulsam energia pura em cavernas que refratam cada feixe de luz.",
			"kit": "fosso_kit_cavern", "p1": Color("#1d2b4f"), "p2": Color("#38569c"), "acc": Color("#78f5ff"), "fog": Color("#070d1f"),
			"light": "fosso_crystal_azure", "post": "ruins_magitek", "part": "arcane_motes",
			"bgm": "bgm_ruins", "amb": "rain_loop",
			"props": ["giant_prism", "ether_conduit", "crystal_bridge", "floating_shard"],
			"enemies": ["espectro_eter", "automato_bronze", "mago_sombrio"],
			"mods": [TerroTypes.EnemyModifier.ARCANE, TerroTypes.EnemyModifier.UNSTABLE, TerroTypes.EnemyModifier.PROTECTOR],
			"objs": [TerroTypes.ObjectiveKind.PUZZLE, TerroTypes.ObjectiveKind.DESTRUCTION, TerroTypes.ObjectiveKind.INVESTIGATION, TerroTypes.ObjectiveKind.TREASURE],
			"ev": [TerroTypes.EventKind.MYSTERIOUS_CRYSTAL, TerroTypes.EventKind.ENERGY_SOURCE, TerroTypes.EventKind.SECRET_PASSAGE, TerroTypes.EventKind.REWARD_CHAMBER],
			"haz": ["arc_discharge", "unstable_crystal"], "puz": ["prism_alignment", "harmonic_chime"],
			"press": "Sobrecarga de Éter (cristais instáveis detonam em área)",
			"boss": "Monólito Prismático", "btitle": "Núcleo Ressonante das Veias",
		},
		{
			"idx": 9, "nome": "Necrópole dos Reis", "sub": "Níveis 81–90 • Panteão Esquecido",
			"desc": "Mausoléus silenciosos guardados por estátuas reais e coroas corroídas pelo tempo.",
			"kit": "fosso_kit_crypt", "p1": Color("#262233"), "p2": Color("#4d4466"), "acc": Color("#d9b36c"), "fog": Color("#0c0a14"),
			"light": "fosso_necro_violet", "post": "village_night", "part": "soul_wisps",
			"bgm": "bgm_ruins", "amb": "rain_loop",
			"props": ["royal_sarcophagus", "king_statue", "tattered_banner", "censer_brass"],
			"enemies": ["espectro_eter", "mago_sombrio", "arena_b1_behemoth"],
			"mods": [TerroTypes.EnemyModifier.CURSED, TerroTypes.EnemyModifier.VAMPIRIC, TerroTypes.EnemyModifier.ARMORED],
			"objs": [TerroTypes.ObjectiveKind.INVESTIGATION, TerroTypes.ObjectiveKind.TREASURE, TerroTypes.ObjectiveKind.PUZZLE, TerroTypes.ObjectiveKind.HUNT],
			"ev": [TerroTypes.EventKind.NARRATIVE_EVENT, TerroTypes.EventKind.CURSED_ROOM, TerroTypes.EventKind.REWARD_CHAMBER, TerroTypes.EventKind.RARE_CREATURE],
			"haz": ["soul_drain_tile", "grave_mist"], "puz": ["royal_sigil_order", "statue_gaze"],
			"press": "Maldicão Régia (nevoeiro fúnebre reduz cura recebida fora de combate)",
			"boss": "Rei Espectral Vorath", "btitle": "Monarca Imortal da Primeira Era",
		},
		{
			"idx": 10, "nome": "Abismo Corrompido", "sub": "Níveis 91–100 • Fenda Distorcida",
			"desc": "A realidade começa a rasgar; carne escura e energia instável deformam a rocha.",
			"kit": "fosso_kit_abyss", "p1": Color("#2a1230"), "p2": Color("#5c1f63"), "acc": Color("#ff3b9a"), "fog": Color("#120514"),
			"light": "fosso_corrupt_magenta", "post": "ruins_magitek", "part": "void_spores",
			"bgm": "bgm_boss", "amb": "rain_loop",
			"props": ["void_tendril", "rift_crystal", "warped_pillar", "corrupt_altar"],
			"enemies": ["mago_sombrio", "espectro_eter", "arena_b4_sandlion"],
			"mods": [TerroTypes.EnemyModifier.CURSED, TerroTypes.EnemyModifier.UNSTABLE, TerroTypes.EnemyModifier.ARCANE, TerroTypes.EnemyModifier.FRENZIED],
			"objs": [TerroTypes.ObjectiveKind.DESTRUCTION, TerroTypes.ObjectiveKind.SURVIVAL, TerroTypes.ObjectiveKind.HUNT, TerroTypes.ObjectiveKind.EXPLORATION],
			"ev": [TerroTypes.EventKind.CURSED_ROOM, TerroTypes.EventKind.HUNTER_MONSTER, TerroTypes.EventKind.MYSTERIOUS_CRYSTAL, TerroTypes.EventKind.ENERGY_SOURCE],
			"haz": ["corruption_mire", "void_rupture"], "puz": ["rift_anchor", "corrupt_core"],
			"press": "Corrupção Abissal (acúmulo de miasma enfraquece defesas sem purificação)",
			"boss": "Arauto da Fenda", "btitle": "Quimera do Abismo Corrompido",
		},
		{
			"idx": 11, "nome": "Forja Sepulcral", "sub": "Níveis 101–110 • Bigorna das Almas",
			"desc": "Fornalhas titânicas fundem ossos ancestrais e aço maldito sob fogo branco.",
			"kit": "fosso_kit_forge", "p1": Color("#2b1c1c"), "p2": Color("#61332c"), "acc": Color("#ff7733"), "fog": Color("#120909"),
			"light": "fosso_sepulchral_forge", "post": "colosseum_sunset", "part": "forge_cinders",
			"bgm": "bgm_colosseum", "amb": "rain_loop",
			"props": ["soul_furnace", "chain_hook", "slag_vat", "molten_channel"],
			"enemies": ["automato_bronze", "arena_b3_drake", "colosso_magitek"],
			"mods": [TerroTypes.EnemyModifier.IGNITED, TerroTypes.EnemyModifier.ARMORED, TerroTypes.EnemyModifier.VAMPIRIC],
			"objs": [TerroTypes.ObjectiveKind.MECHANISMS, TerroTypes.ObjectiveKind.DESTRUCTION, TerroTypes.ObjectiveKind.TREASURE, TerroTypes.ObjectiveKind.HUNT],
			"ev": [TerroTypes.EventKind.LOST_MERCHANT, TerroTypes.EventKind.ENERGY_SOURCE, TerroTypes.EventKind.REWARD_CHAMBER, TerroTypes.EventKind.SECRET_PASSAGE],
			"haz": ["molten_floor", "hammer_trap"], "puz": ["bellows_sync", "crucible_seal"],
			"press": "Brasa Sepulcral (ondas periódicas de calor em corredores de forja)",
			"boss": "Ferreiro de Cinzas", "btitle": "Mestre da Forja Sepulcral",
		},
		{
			"idx": 12, "nome": "Ossuário dos Titãs", "sub": "Níveis 111–120 • Esqueletos Colossais",
			"desc": "Costelas do tamanho de catedrais sustentam pontes sobre precipícios sem fundo.",
			"kit": "fosso_kit_crypt", "p1": Color("#2e2b27"), "p2": Color("#665f54"), "acc": Color("#e8d5a7"), "fog": Color("#100f0d"),
			"light": "fosso_titan_bone", "post": "village_night", "part": "bone_dust",
			"bgm": "bgm_ruins", "amb": "rain_loop",
			"props": ["titan_skull", "rib_arch", "giant_blade_relic", "ossuary_wall"],
			"enemies": ["arena_b1_behemoth", "espectro_eter", "arena_b5_leviathan"],
			"mods": [TerroTypes.EnemyModifier.ARMORED, TerroTypes.EnemyModifier.PROTECTOR, TerroTypes.EnemyModifier.REGENERATIVE],
			"objs": [TerroTypes.ObjectiveKind.INVESTIGATION, TerroTypes.ObjectiveKind.SURVIVAL, TerroTypes.ObjectiveKind.HUNT, TerroTypes.ObjectiveKind.PUZZLE],
			"ev": [TerroTypes.EventKind.NARRATIVE_EVENT, TerroTypes.EventKind.RARE_CREATURE, TerroTypes.EventKind.WOUNDED_ADVENTURER, TerroTypes.EventKind.HIDDEN_TREASURE],
			"haz": ["collapse_rib", "dread_aura"], "puz": ["titan_chord", "bone_pedestal"],
			"press": "Sombra Titânica (inimigos recebem resistência extra sem quebra de escudo)",
			"boss": "Goliath Ossificado", "btitle": "Resto Desperto dos Antigos Titãs",
		},
		{
			"idx": 13, "nome": "Labirinto Vivo", "sub": "Níveis 121–130 • Arquitetura Pulsante",
			"desc": "Corredores orgânicos respiram e se reconfiguram em carne cristalizada e veios pulsantes.",
			"kit": "fosso_kit_abyss", "p1": Color("#381523"), "p2": Color("#70243d"), "acc": Color("#ff5c7c"), "fog": Color("#17060d"),
			"light": "fosso_living_crimson", "post": "interior_warm", "part": "crimson_spores",
			"bgm": "bgm_boss", "amb": "rain_loop",
			"props": ["pulsing_wall", "nerve_conduit", "organic_arch", "chitin_gate"],
			"enemies": ["arena_b2_flora", "arena_b4_sandlion", "mago_sombrio"],
			"mods": [TerroTypes.EnemyModifier.REGENERATIVE, TerroTypes.EnemyModifier.VAMPIRIC, TerroTypes.EnemyModifier.UNSTABLE],
			"objs": [TerroTypes.ObjectiveKind.EXPLORATION, TerroTypes.ObjectiveKind.DESTRUCTION, TerroTypes.ObjectiveKind.PUZZLE, TerroTypes.ObjectiveKind.RESCUE],
			"ev": [TerroTypes.EventKind.SECRET_PASSAGE, TerroTypes.EventKind.HUNTER_MONSTER, TerroTypes.EventKind.CURSED_ROOM, TerroTypes.EventKind.RARE_CREATURE],
			"haz": ["acid_bile", "constrict_tendril"], "puz": ["nerve_nodes", "organic_valve"],
			"press": "Pulso do Labirinto (perseguidores caçam o grupo em corredores vivos)",
			"boss": "Núcleo Quimérico", "btitle": "Cérebro Visceral do Labirinto Vivo",
		},
		{
			"idx": 14, "nome": "Coração da Cicatriz", "sub": "Níveis 131–140 • Origem da Corrupção",
			"desc": "O epicentro onde Terro sangra energia primordial e distorce gravidade e luz.",
			"kit": "fosso_kit_abyss", "p1": Color("#1b0f26"), "p2": Color("#462066"), "acc": Color("#b46cff"), "fog": Color("#090412"),
			"light": "fosso_scar_heart", "post": "ruins_magitek", "part": "scar_fractures",
			"bgm": "bgm_boss", "amb": "rain_loop",
			"props": ["scar_monolith", "black_crystal", "floating_debris", "ritual_ring"],
			"enemies": ["arena_b6_phoenix", "colosso_magitek", "mago_sombrio"],
			"mods": [TerroTypes.EnemyModifier.ARCANE, TerroTypes.EnemyModifier.CURSED, TerroTypes.EnemyModifier.FRENZIED, TerroTypes.EnemyModifier.UNSTABLE],
			"objs": [TerroTypes.ObjectiveKind.DESTRUCTION, TerroTypes.ObjectiveKind.INVESTIGATION, TerroTypes.ObjectiveKind.SURVIVAL, TerroTypes.ObjectiveKind.MECHANISMS],
			"ev": [TerroTypes.EventKind.ENERGY_SOURCE, TerroTypes.EventKind.NARRATIVE_EVENT, TerroTypes.EventKind.MYSTERIOUS_CRYSTAL, TerroTypes.EventKind.CURSED_ROOM],
			"haz": ["scar_shockwave", "void_drain"], "puz": ["heart_seal", "tri_resonance"],
			"press": "Pressão Primordial (todos os perigos intensificados próximos ao núcleo)",
			"boss": "Avatar da Cicatriz", "btitle": "Manifestação Pura do Trauma do Mundo",
		},
		{
			"idx": 15, "nome": "Trono do Abismo", "sub": "Níveis 141–150 • Domínio do Soberano",
			"desc": "Catedral abissal no fundo absoluto do mundo onde aguarda o Soberano Supremo do Fosso.",
			"kit": "fosso_kit_abyss", "p1": Color("#120917"), "p2": Color("#381542"), "acc": Color("#ff3b5c"), "fog": Color("#050208"),
			"light": "fosso_throne_supreme", "post": "ruins_magitek", "part": "abyss_embers",
			"bgm": "bgm_boss", "amb": "rain_loop",
			"props": ["abyss_throne", "obsidian_colonnade", "eternal_brazier", "broken_seal"],
			"enemies": ["arena_b6_phoenix", "arena_b5_leviathan", "colosso_magitek"],
			"mods": [TerroTypes.EnemyModifier.ARMORED, TerroTypes.EnemyModifier.ARCANE, TerroTypes.EnemyModifier.FRENZIED, TerroTypes.EnemyModifier.VAMPIRIC],
			"objs": [TerroTypes.ObjectiveKind.EXPLORATION, TerroTypes.ObjectiveKind.DESTRUCTION, TerroTypes.ObjectiveKind.HUNT, TerroTypes.ObjectiveKind.SURVIVAL],
			"ev": [TerroTypes.EventKind.ENERGY_SOURCE, TerroTypes.EventKind.REWARD_CHAMBER, TerroTypes.EventKind.NARRATIVE_EVENT, TerroTypes.EventKind.HUNTER_MONSTER],
			"haz": ["abyssal_nova", "dark_fissure"], "puz": ["throne_seal", "obsidian_keys"],
			"press": "Soberania do Abismo (pressão máxima até o confronto final no andar 150)",
			"boss": "Malakor, Soberano do Abismo", "btitle": "Chefe Supremo das Profundezas de Terro",
		},
	]
	for sp: Dictionary in specs:
		var r: TerroRegionData = _make_region(
			TerroTypes.Structure.FOSSO,
			int(sp["idx"]),
			str(sp["nome"]),
			str(sp["sub"]),
			str(sp["desc"]),
			str(sp["kit"]),
			sp["p1"] as Color,
			sp["p2"] as Color,
			sp["acc"] as Color,
			sp["fog"] as Color,
			str(sp["light"]),
			str(sp["post"]),
			_to_str_array(sp["props"]),
			str(sp["part"]),
			str(sp["bgm"]),
			str(sp["amb"]),
			_to_str_array(sp["enemies"]),
			_to_int_array(sp["mods"]),
			base_rooms.duplicate(),
			_to_int_array(sp["objs"]),
			_to_int_array(sp["ev"]),
			_to_str_array(sp["haz"]),
			_to_str_array(sp["puz"]),
			str(sp["press"]),
			[],
			str(sp["boss"]),
			str(sp["btitle"])
		)
		_add_region(r)


static func _build_torre_regions() -> void:
	var base_rooms: Array[int] = [
		TerroTypes.RoomKind.ENTRANCE,
		TerroTypes.RoomKind.SMALL,
		TerroTypes.RoomKind.MEDIUM,
		TerroTypes.RoomKind.LARGE,
		TerroTypes.RoomKind.CORRIDOR_STRAIGHT,
		TerroTypes.RoomKind.CORRIDOR_TURN,
		TerroTypes.RoomKind.INTERSECTION,
		TerroTypes.RoomKind.TREASURE,
		TerroTypes.RoomKind.SECRET,
		TerroTypes.RoomKind.MECHANISM,
		TerroTypes.RoomKind.HAZARD,
		TerroTypes.RoomKind.REST,
		TerroTypes.RoomKind.EXIT,
	]
	var specs: Array[Dictionary] = [
		{
			"idx": 1, "nome": "Portão de Bronze", "sub": "Níveis 1–10 • O Vestíbulo Monumental",
			"desc": "Arcos colossais de bronze e pedra polida guardam o início da ascensão impossível.",
			"kit": "torre_kit_marble", "p1": Color("#544533"), "p2": Color("#8c7352"), "acc": Color("#ffd266"), "fog": Color("#14100a"),
			"light": "torre_bronze_warm", "post": "colosseum_sunset", "part": "golden_dust",
			"bgm": "bgm_terro_torre", "amb": "rain_loop",
			"props": ["bronze_pillar", "banner_gold", "sentinel_statue", "brazier_marble"],
			"enemies": ["soldado_imperial", "automato_bronze", "arqueiro_imperial"],
			"mods": [TerroTypes.EnemyModifier.ARMORED, TerroTypes.EnemyModifier.PROTECTOR],
			"objs": [TerroTypes.ObjectiveKind.EXPLORATION, TerroTypes.ObjectiveKind.MECHANISMS, TerroTypes.ObjectiveKind.TREASURE, TerroTypes.ObjectiveKind.PUZZLE],
			"ev": [TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.LOST_MERCHANT, TerroTypes.EventKind.HIDDEN_TREASURE, TerroTypes.EventKind.NARRATIVE_EVENT],
			"haz": ["pendulum_gate", "radiant_floor"], "puz": ["bronze_dial", "glyph_arch"],
			"bless": ["Luz do Vigor (+15% Dano Físico)", "Bastião Dourado (+15% DEF)"],
			"boss": "Colosso de Bronze", "btitle": "Porteiro Ancestral do Primeiro Degrau",
		},
		{
			"idx": 2, "nome": "Salões de Mármore", "sub": "Níveis 11–20 • Galerias Imperiais",
			"desc": "Colunatas alvas banhadas por luz oblíqua e estátuas silenciosas de antigos arcontes.",
			"kit": "torre_kit_marble", "p1": Color("#6e727d"), "p2": Color("#b4bac9"), "acc": Color("#ffe28a"), "fog": Color("#17191f"),
			"light": "torre_marble_day", "post": "colosseum_sunset", "part": "marble_sunbeams",
			"bgm": "bgm_colosseum", "amb": "rain_loop",
			"props": ["marble_column", "archon_statue", "crimson_carpet", "chandelier_tall"],
			"enemies": ["automato_bronze", "arqueiro_imperial", "arena_b1_behemoth"],
			"mods": [TerroTypes.EnemyModifier.PROTECTOR, TerroTypes.EnemyModifier.ARCANE],
			"objs": [TerroTypes.ObjectiveKind.INVESTIGATION, TerroTypes.ObjectiveKind.PUZZLE, TerroTypes.ObjectiveKind.HUNT, TerroTypes.ObjectiveKind.EXPLORATION],
			"ev": [TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.REWARD_CHAMBER, TerroTypes.EventKind.NARRATIVE_EVENT, TerroTypes.EventKind.WOUNDED_ADVENTURER],
			"haz": ["sun_beam_grid", "ward_tile"], "puz": ["mirror_pedestal", "statue_alignment"],
			"bless": ["Foco Arcano (+15% Dano Mágico)", "Sopro Celeste (+4 MP/turno)"],
			"boss": "Arconte de Alabastro", "btitle": "Juiz dos Salões de Mármore",
		},
		{
			"idx": 3, "nome": "Biblioteca Suspensa", "sub": "Níveis 21–30 • Arquivos no Vazio",
			"desc": "Estantes verticais sem fim interligadas por passadiços e tomos flutuantes.",
			"kit": "torre_kit_library", "p1": Color("#3a2b28"), "p2": Color("#755644"), "acc": Color("#7ce8ff"), "fog": Color("#120d12"),
			"light": "torre_library_candle", "post": "interior_warm", "part": "floating_pages",
			"bgm": "bgm_village", "amb": "rain_loop",
			"props": ["tall_bookshelf", "floating_tome", "lectern_brass", "scroll_rack"],
			"enemies": ["mago_sombrio", "espectro_eter", "automato_bronze"],
			"mods": [TerroTypes.EnemyModifier.ARCANE, TerroTypes.EnemyModifier.REGENERATIVE],
			"objs": [TerroTypes.ObjectiveKind.INVESTIGATION, TerroTypes.ObjectiveKind.PUZZLE, TerroTypes.ObjectiveKind.TREASURE, TerroTypes.ObjectiveKind.RESCUE],
			"ev": [TerroTypes.EventKind.NARRATIVE_EVENT, TerroTypes.EventKind.SECRET_PASSAGE, TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.LOST_MERCHANT],
			"haz": ["arcane_glyph_trap", "silence_ward"], "puz": ["tome_sequence", "codex_pedestal"],
			"bless": ["Erudição Astral (+20% EXP & MP+)", "Clarividência (+1 Quebra de Escudo)"],
			"boss": "Bibliotecário Eterno", "btitle": "Guardião dos Tomos Proibidos",
		},
		{
			"idx": 4, "nome": "Jardins Celestes", "sub": "Níveis 31–40 • Flora Estelar",
			"desc": "Terraços abertos onde árvores douradas e fontes puras florescem acima das nuvens baixas.",
			"kit": "torre_kit_skybridge", "p1": Color("#284d46"), "p2": Color("#569682"), "acc": Color("#b8ff9e"), "fog": Color("#0e1f1c"),
			"light": "torre_garden_aurora", "post": "outskirts", "part": "celestial_petals",
			"bgm": "bgm_terro_torre", "amb": "rain_loop",
			"props": ["celestial_tree", "marble_fountain", "glow_blossom", "garden_gazebo"],
			"enemies": ["arena_b2_flora", "arena_spore", "arqueiro_imperial"],
			"mods": [TerroTypes.EnemyModifier.REGENERATIVE, TerroTypes.EnemyModifier.PROTECTOR, TerroTypes.EnemyModifier.FREEZING],
			"objs": [TerroTypes.ObjectiveKind.RESCUE, TerroTypes.ObjectiveKind.EXPLORATION, TerroTypes.ObjectiveKind.TREASURE, TerroTypes.ObjectiveKind.HUNT],
			"ev": [TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.RARE_CREATURE, TerroTypes.EventKind.WOUNDED_ADVENTURER, TerroTypes.EventKind.REWARD_CHAMBER],
			"haz": ["pollen_sleep", "luminous_briar"], "puz": ["fountain_basin", "bloom_switch"],
			"bless": ["Orvalho Vital (Regen 5% HP/turno)", "Brisa Pura (Resistência a Debuffs)"],
			"boss": "Serafim das Flores", "btitle": "Zeladora dos Jardins Celestes",
		},
		{
			"idx": 5, "nome": "Arsenal Astral", "sub": "Níveis 41–50 • Forjaria das Estrelas",
			"desc": "Galerias de armaduras animadas, lâminas rúnicas suspensas e mecanismos de defesa.",
			"kit": "torre_kit_clockwork", "p1": Color("#2d364a"), "p2": Color("#5f7299"), "acc": Color("#ffbd4a"), "fog": Color("#0d111a"),
			"light": "torre_arsenal_steel", "post": "ruins_magitek", "part": "starlight_sparks",
			"bgm": "bgm_colosseum", "amb": "rain_loop",
			"props": ["weapon_rack_gold", "floating_halberd", "armor_stand", "runic_forge"],
			"enemies": ["automato_bronze", "soldado_imperial", "arena_b1_behemoth"],
			"mods": [TerroTypes.EnemyModifier.ARMORED, TerroTypes.EnemyModifier.IGNITED, TerroTypes.EnemyModifier.PROTECTOR],
			"objs": [TerroTypes.ObjectiveKind.MECHANISMS, TerroTypes.ObjectiveKind.HUNT, TerroTypes.ObjectiveKind.TREASURE, TerroTypes.ObjectiveKind.DESTRUCTION],
			"ev": [TerroTypes.EventKind.LOST_MERCHANT, TerroTypes.EventKind.ENERGY_SOURCE, TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.REWARD_CHAMBER],
			"haz": ["blade_turret", "shock_plate"], "puz": ["crest_lock", "sentinel_lever"],
			"bless": ["Afiamento Astral (+20% ATK)", "Impacto Demolidor (+Eficiência de BREAK)"],
			"boss": "Campeão Forjado nas Estrelas", "btitle": "Armadura Soberana do Arsenal",
		},
		{
			"idx": 6, "nome": "Relógios Celestes", "sub": "Níveis 51–60 • Engrenagens do Destino",
			"desc": "Pêndulos monumentais e rodas dentadas douradas que regem o compasso da Torre.",
			"kit": "torre_kit_clockwork", "p1": Color("#473923"), "p2": Color("#997c46"), "acc": Color("#ffe478"), "fog": Color("#141008"),
			"light": "torre_clock_amber", "post": "interior_warm", "part": "clockwork_motes",
			"bgm": "bgm_ruins", "amb": "rain_loop",
			"props": ["giant_gear", "brass_pendulum", "clock_face_floor", "chronos_pillar"],
			"enemies": ["automato_bronze", "colosso_magitek", "espectro_eter"],
			"mods": [TerroTypes.EnemyModifier.ARMORED, TerroTypes.EnemyModifier.UNSTABLE, TerroTypes.EnemyModifier.ARCANE],
			"objs": [TerroTypes.ObjectiveKind.MECHANISMS, TerroTypes.ObjectiveKind.PUZZLE, TerroTypes.ObjectiveKind.SURVIVAL, TerroTypes.ObjectiveKind.EXPLORATION],
			"ev": [TerroTypes.EventKind.ENERGY_SOURCE, TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.SECRET_PASSAGE, TerroTypes.EventKind.HIDDEN_TREASURE],
			"haz": ["gear_crush", "slow_field"], "puz": ["chime_sync", "gear_lock"],
			"bless": ["Aceleração Temporal (+15% VEL)", "Escudo Cronológico (+20% DEF)"],
			"boss": "Cronometra Primordial", "btitle": "Autômato Mestre dos Pêndulos",
		},
		{
			"idx": 7, "nome": "Observatório das Nuvens", "sub": "Níveis 61–70 • Cúpula Estelar",
			"desc": "Cúpulas de vidro e telescópios de latão voltados para constelações impossíveis.",
			"kit": "torre_kit_library", "p1": Color("#1e2b4d"), "p2": Color("#4360a8"), "acc": Color("#9ce8ff"), "fog": Color("#090e1c"),
			"light": "torre_starlight_indigo", "post": "ruins_magitek", "part": "constellation_sparks",
			"bgm": "bgm_ruins", "amb": "rain_loop",
			"props": ["brass_telescope", "orrery_model", "star_map_table", "glass_arch"],
			"enemies": ["mago_sombrio", "espectro_eter", "arena_b3_drake"],
			"mods": [TerroTypes.EnemyModifier.ARCANE, TerroTypes.EnemyModifier.FREEZING, TerroTypes.EnemyModifier.UNSTABLE],
			"objs": [TerroTypes.ObjectiveKind.INVESTIGATION, TerroTypes.ObjectiveKind.PUZZLE, TerroTypes.ObjectiveKind.TREASURE, TerroTypes.ObjectiveKind.EXPLORATION],
			"ev": [TerroTypes.EventKind.MYSTERIOUS_CRYSTAL, TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.NARRATIVE_EVENT, TerroTypes.EventKind.RARE_CREATURE],
			"haz": ["starfall_burn", "frost_breeze"], "puz": ["constellation_align", "lens_focus"],
			"bless": ["Visão Estelar (+20% MAG)", "Manto Polar (+Resistência Fogo/Gelo)"],
			"boss": "Astrônomo Cego", "btitle": "Oráculo do Observatório Celeste",
		},
		{
			"idx": 8, "nome": "Pontes do Vento", "sub": "Níveis 71–80 • Passadiços Aéreos",
			"desc": "Pontes estreitas de pedra branca ligando ilhas flutuantes sob tempestades douradas.",
			"kit": "torre_kit_skybridge", "p1": Color("#38516b"), "p2": Color("#75a2cf"), "acc": Color("#ffffff"), "fog": Color("#121c26"),
			"light": "torre_wind_bright", "post": "colosseum_sunset", "part": "wind_streaks",
			"bgm": "bgm_terro_torre", "amb": "rain_loop",
			"props": ["sky_bridge", "wind_banner", "cloud_railing", "lightning_rod"],
			"enemies": ["arqueiro_imperial", "arena_b3_drake", "arena_b6_phoenix"],
			"mods": [TerroTypes.EnemyModifier.FRENZIED, TerroTypes.EnemyModifier.IGNITED, TerroTypes.EnemyModifier.PROTECTOR],
			"objs": [TerroTypes.ObjectiveKind.EXPLORATION, TerroTypes.ObjectiveKind.SURVIVAL, TerroTypes.ObjectiveKind.RESCUE, TerroTypes.ObjectiveKind.MECHANISMS],
			"ev": [TerroTypes.EventKind.WOUNDED_ADVENTURER, TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.ENERGY_SOURCE, TerroTypes.EventKind.HIDDEN_TREASURE],
			"haz": ["gale_gust", "lightning_arc"], "puz": ["bridge_winch", "wind_vane"],
			"bless": ["Asas do Vendaval (+20% VEL)", "Para-Raios Celeste (+Resistência Raio)"],
			"boss": "Grifo Tempestuoso", "btitle": "Senhor das Pontes do Vento",
		},
		{
			"idx": 9, "nome": "Catedral de Luz", "sub": "Níveis 81–90 • Santuário dos Vitrais",
			"desc": "Vitrais monumentais projetam prismas sagrados sobre naves silenciosas de ouro e mármore.",
			"kit": "torre_kit_celestial", "p1": Color("#5c4e38"), "p2": Color("#b89e72"), "acc": Color("#fff0a8"), "fog": Color("#1c170f"),
			"light": "torre_cathedral_gold", "post": "colosseum_sunset", "part": "holy_rays",
			"bgm": "bgm_colosseum", "amb": "rain_loop",
			"props": ["stained_glass_arch", "holy_altar", "angel_statue", "cathedral_pew"],
			"enemies": ["arena_b6_phoenix", "mago_sombrio", "automato_bronze"],
			"mods": [TerroTypes.EnemyModifier.PROTECTOR, TerroTypes.EnemyModifier.REGENERATIVE, TerroTypes.EnemyModifier.ARCANE],
			"objs": [TerroTypes.ObjectiveKind.INVESTIGATION, TerroTypes.ObjectiveKind.RESCUE, TerroTypes.ObjectiveKind.PUZZLE, TerroTypes.ObjectiveKind.TREASURE],
			"ev": [TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.REWARD_CHAMBER, TerroTypes.EventKind.NARRATIVE_EVENT, TerroTypes.EventKind.LOST_MERCHANT],
			"haz": ["sanctified_beam", "judgment_circle"], "puz": ["choral_bells", "light_refraction"],
			"bless": ["Graça Sagrada (Cura +25% mais forte)", "Pureza (Imune a maldição menor)"],
			"boss": "Querubim Luminar", "btitle": "Paladino Alado da Catedral de Luz",
		},
		{
			"idx": 10, "nome": "Espelho Arcano", "sub": "Níveis 91–100 • Galeria de Reflexos",
			"desc": "Salas espelhadas onde ilusões geométricas duplicam luzes e caminhos ocultos.",
			"kit": "torre_kit_library", "p1": Color("#2a3b47"), "p2": Color("#5d849e"), "acc": Color("#8ffff6"), "fog": Color("#0b1318"),
			"light": "torre_mirror_cyan", "post": "ruins_magitek", "part": "mirror_glints",
			"bgm": "bgm_ruins", "amb": "rain_loop",
			"props": ["tall_mirror", "crystal_floor_tile", "illusion_frame", "prism_beacon"],
			"enemies": ["espectro_eter", "mago_sombrio", "arena_b5_leviathan"],
			"mods": [TerroTypes.EnemyModifier.ARCANE, TerroTypes.EnemyModifier.UNSTABLE, TerroTypes.EnemyModifier.VAMPIRIC],
			"objs": [TerroTypes.ObjectiveKind.PUZZLE, TerroTypes.ObjectiveKind.EXPLORATION, TerroTypes.ObjectiveKind.INVESTIGATION, TerroTypes.ObjectiveKind.HUNT],
			"ev": [TerroTypes.EventKind.SECRET_PASSAGE, TerroTypes.EventKind.MYSTERIOUS_CRYSTAL, TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.CURSED_ROOM],
			"haz": ["mirage_snare", "reflective_blast"], "puz": ["mirror_symmetry", "portal_prism"],
			"bless": ["Reflexo Evasivo (+15% VEL & DEF)", "Amplificador Rúnico (+25% MAG)"],
			"boss": "Doppelgänger Rúnico", "btitle": "Reflexo Soberano do Espelho Arcano",
		},
		{
			"idx": 11, "nome": "Laboratório dos Arcanistas", "sub": "Níveis 101–110 • Câmaras de Alquimia",
			"desc": "Alambiques de cristal, condensadores de éter e protótipos de armas celestiais.",
			"kit": "torre_kit_library", "p1": Color("#282442"), "p2": Color("#564e8f"), "acc": Color("#b48cff"), "fog": Color("#0e0c1a"),
			"light": "torre_lab_ether", "post": "ruins_magitek", "part": "alchemy_bubbles",
			"bgm": "bgm_ruins", "amb": "rain_loop",
			"props": ["ether_vat", "alchemy_table", "tesla_coil", "glass_capsule"],
			"enemies": ["colosso_magitek", "mago_sombrio", "automato_bronze"],
			"mods": [TerroTypes.EnemyModifier.ARCANE, TerroTypes.EnemyModifier.IGNITED, TerroTypes.EnemyModifier.FREEZING, TerroTypes.EnemyModifier.UNSTABLE],
			"objs": [TerroTypes.ObjectiveKind.DESTRUCTION, TerroTypes.ObjectiveKind.MECHANISMS, TerroTypes.ObjectiveKind.INVESTIGATION, TerroTypes.ObjectiveKind.TREASURE],
			"ev": [TerroTypes.EventKind.ENERGY_SOURCE, TerroTypes.EventKind.LOST_MERCHANT, TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.REWARD_CHAMBER],
			"haz": ["alchemical_spill", "coil_arc"], "puz": ["reagent_mix", "circuit_conduit"],
			"bless": ["Elixir Rúnico (+5 MP/turno & +15% MAG)", "Sobrecarga Controlada (+20% Dano Elemental)"],
			"boss": "Arquimago Sintético", "btitle": "Mestre Experimento do 11º Círculo",
		},
		{
			"idx": 12, "nome": "Jardim Invertido", "sub": "Níveis 111–120 • Gravidade Suspensa",
			"desc": "Estátuas invertidas e árvores suspensas no teto criam uma arquitetura desafiadora da física.",
			"kit": "torre_kit_skybridge", "p1": Color("#263d4a"), "p2": Color("#4d7c94"), "acc": Color("#a8ffd8"), "fog": Color("#0a161c"),
			"light": "torre_inverted_teal", "post": "outskirts", "part": "upward_spores",
			"bgm": "bgm_terro_torre", "amb": "rain_loop",
			"props": ["inverted_pillar", "floating_planter", "sky_vine", "levitation_pad"],
			"enemies": ["arena_b2_flora", "arena_b4_sandlion", "espectro_eter"],
			"mods": [TerroTypes.EnemyModifier.REGENERATIVE, TerroTypes.EnemyModifier.UNSTABLE, TerroTypes.EnemyModifier.PROTECTOR],
			"objs": [TerroTypes.ObjectiveKind.EXPLORATION, TerroTypes.ObjectiveKind.PUZZLE, TerroTypes.ObjectiveKind.SURVIVAL, TerroTypes.ObjectiveKind.TREASURE],
			"ev": [TerroTypes.EventKind.SECRET_PASSAGE, TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.RARE_CREATURE, TerroTypes.EventKind.MYSTERIOUS_CRYSTAL],
			"haz": ["gravity_well", "floating_thorn"], "puz": ["gravity_anchor", "inverted_key"],
			"bless": ["Leveza Astral (+25% VEL)", "Raiz Celestial (+Regeneração por andar)"],
			"boss": "Titã da Antigravidade", "btitle": "Colosso Suspenso do Jardim Invertido",
		},
		{
			"idx": 13, "nome": "Salões do Tempo", "sub": "Níveis 121–130 • Ecos Temporais",
			"desc": "Ampulhetas colossais e anéis concêntricos congelam partículas de ouro no ar.",
			"kit": "torre_kit_clockwork", "p1": Color("#38312a"), "p2": Color("#7d6e5a"), "acc": Color("#ffd966"), "fog": Color("#12100d"),
			"light": "torre_time_amber", "post": "interior_warm", "part": "frozen_gold_motes",
			"bgm": "bgm_boss", "amb": "rain_loop",
			"props": ["giant_hourglass", "time_ring", "frozen_statue", "chronos_arch"],
			"enemies": ["colosso_magitek", "arena_b6_phoenix", "mago_sombrio"],
			"mods": [TerroTypes.EnemyModifier.FRENZIED, TerroTypes.EnemyModifier.ARCANE, TerroTypes.EnemyModifier.REGENERATIVE],
			"objs": [TerroTypes.ObjectiveKind.MECHANISMS, TerroTypes.ObjectiveKind.PUZZLE, TerroTypes.ObjectiveKind.HUNT, TerroTypes.ObjectiveKind.SURVIVAL],
			"ev": [TerroTypes.EventKind.NARRATIVE_EVENT, TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.ENERGY_SOURCE, TerroTypes.EventKind.HUNTER_MONSTER],
			"haz": ["time_stasis", "chrono_pulse"], "puz": ["hourglass_flip", "tempo_lock"],
			"bless": ["Fluxo Acelerado (ATB +20%)", "Eco Protetor (-15% Dano Recebido)"],
			"boss": "Paradoxo Dourado", "btitle": "Sentinela Temporal dos Salões",
		},
		{
			"idx": 14, "nome": "Coroa Celestial", "sub": "Níveis 131–140 • Antesala Divina",
			"desc": "Passarelas monumentais de ouro branco acima das tempestades, pulsando luz ancestral.",
			"kit": "torre_kit_celestial", "p1": Color("#544b3c"), "p2": Color("#b3a182"), "acc": Color("#fff7c2"), "fog": Color("#1a1712"),
			"light": "torre_crown_radiant", "post": "colosseum_sunset", "part": "radiant_feathers",
			"bgm": "bgm_boss", "amb": "rain_loop",
			"props": ["crown_arch", "golden_obelisk", "radiant_bridge", "seraph_pillar"],
			"enemies": ["arena_b6_phoenix", "arena_b3_drake", "colosso_magitek"],
			"mods": [TerroTypes.EnemyModifier.PROTECTOR, TerroTypes.EnemyModifier.IGNITED, TerroTypes.EnemyModifier.ARCANE, TerroTypes.EnemyModifier.ARMORED],
			"objs": [TerroTypes.ObjectiveKind.HUNT, TerroTypes.ObjectiveKind.DESTRUCTION, TerroTypes.ObjectiveKind.SURVIVAL, TerroTypes.ObjectiveKind.TREASURE],
			"ev": [TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.REWARD_CHAMBER, TerroTypes.EventKind.ENERGY_SOURCE, TerroTypes.EventKind.RARE_CREATURE],
			"haz": ["solar_pillar", "radiant_ward"], "puz": ["crown_sigils", "sun_gate"],
			"bless": ["Aura da Coroa (+25% ATK & MAG)", "Vontade Inabalável (+100% Limit inicial parcial)"],
			"boss": "Regente da Coroa", "btitle": "Arconte Supremo da Antesala Divina",
		},
		{
			"idx": 15, "nome": "Ápice Eterno", "sub": "Níveis 141–150 • O Limite do Mundo",
			"desc": "O ponto mais alto de Terro acima de todas as nuvens, onde aguarda o Guardião Supremo da Torre.",
			"kit": "torre_kit_celestial", "p1": Color("#424659"), "p2": Color("#a8b2d9"), "acc": Color("#ffe985"), "fog": Color("#121524"),
			"light": "torre_apex_supreme", "post": "colosseum_sunset", "part": "apex_starlight",
			"bgm": "bgm_boss", "amb": "rain_loop",
			"props": ["apex_dais", "celestial_halo", "eternal_stair", "starlight_brazier"],
			"enemies": ["arena_b6_phoenix", "arena_b5_leviathan", "colosso_magitek"],
			"mods": [TerroTypes.EnemyModifier.ARMORED, TerroTypes.EnemyModifier.ARCANE, TerroTypes.EnemyModifier.PROTECTOR, TerroTypes.EnemyModifier.REGENERATIVE],
			"objs": [TerroTypes.ObjectiveKind.EXPLORATION, TerroTypes.ObjectiveKind.MECHANISMS, TerroTypes.ObjectiveKind.HUNT, TerroTypes.ObjectiveKind.INVESTIGATION],
			"ev": [TerroTypes.EventKind.BLESSING_ALTAR, TerroTypes.EventKind.REWARD_CHAMBER, TerroTypes.EventKind.NARRATIVE_EVENT, TerroTypes.EventKind.ENERGY_SOURCE],
			"haz": ["celestial_nova", "gale_ridge"], "puz": ["apex_triad", "eternal_seal"],
			"bless": ["Benção do Ápice (+30% Todos os Atributos na Expedição)"],
			"boss": "Aurelion, Guardião do Ápice", "btitle": "Guardião Supremo da Torre Eterna",
		},
	]
	for sp: Dictionary in specs:
		var r: TerroRegionData = _make_region(
			TerroTypes.Structure.TORRE,
			int(sp["idx"]),
			str(sp["nome"]),
			str(sp["sub"]),
			str(sp["desc"]),
			str(sp["kit"]),
			sp["p1"] as Color,
			sp["p2"] as Color,
			sp["acc"] as Color,
			sp["fog"] as Color,
			str(sp["light"]),
			str(sp["post"]),
			_to_str_array(sp["props"]),
			str(sp["part"]),
			str(sp["bgm"]),
			str(sp["amb"]),
			_to_str_array(sp["enemies"]),
			_to_int_array(sp["mods"]),
			base_rooms.duplicate(),
			_to_int_array(sp["objs"]),
			_to_int_array(sp["ev"]),
			_to_str_array(sp["haz"]),
			_to_str_array(sp["puz"]),
			"",
			_to_str_array(sp["bless"]),
			str(sp["boss"]),
			str(sp["btitle"])
		)
		_add_region(r)


static func _to_str_array(raw: Variant) -> Array[String]:
	var out: Array[String] = []
	if raw is Array:
		for v: Variant in raw as Array:
			out.append(str(v))
	return out


static func _to_int_array(raw: Variant) -> Array[int]:
	var out: Array[int] = []
	if raw is Array:
		for v: Variant in raw as Array:
			out.append(int(v))
	return out


static func get_all_regions() -> Array[TerroRegionData]:
	_ensure_loaded()
	return _regions.duplicate()


static func get_regions_for_structure(structure: TerroTypes.Structure) -> Array[TerroRegionData]:
	_ensure_loaded()
	var out: Array[TerroRegionData] = []
	for r: TerroRegionData in _regions:
		if r.structure == structure:
			out.append(r)
	return out


static func get_region(region_id: String) -> TerroRegionData:
	_ensure_loaded()
	if _by_id.has(region_id):
		return _by_id[region_id] as TerroRegionData
	return null


static func get_region_for_floor(structure: TerroTypes.Structure, floor_num: int) -> TerroRegionData:
	var r_idx: int = TerroTypes.floor_to_region_index(floor_num)
	return get_region(TerroTypes.make_region_id(structure, r_idx))


static func get_floor_descriptor(structure: TerroTypes.Structure, floor_num: int) -> Dictionary:
	var clamped: int = clampi(floor_num, TerroTypes.MIN_FLOOR, TerroTypes.MAX_FLOOR)
	var region: TerroRegionData = get_region_for_floor(structure, clamped)
	var local_idx: int = TerroTypes.floor_to_local_index(clamped)
	var is_boss: bool = TerroTypes.is_boss_floor(clamped)
	var is_supreme: bool = TerroTypes.is_supreme_boss_floor(clamped)
	var is_ckpt: bool = TerroTypes.is_checkpoint_floor(clamped)
	return {
		"floor_id": TerroTypes.make_floor_id(structure, clamped),
		"structure": structure,
		"structure_id": TerroTypes.structure_to_id(structure),
		"floor_num": clamped,
		"region_index": region.region_index if region != null else TerroTypes.floor_to_region_index(clamped),
		"region_id": region.id if region != null else TerroTypes.make_region_id(structure, 1),
		"region_name": region.nome if region != null else "",
		"local_floor": local_idx,
		"is_boss_floor": is_boss,
		"is_supreme_boss_floor": is_supreme,
		"is_checkpoint_floor": is_ckpt,
		"boss_id": region.boss_id if (is_boss and region != null) else "",
		"boss_name": region.boss_name if (is_boss and region != null) else "",
		"kit_id": region.kit_id if region != null else "",
		"recommended_level": (region.recommended_level + (local_idx - 1) / 3) if region != null else 1,
	}


static func get_all_floor_ids() -> Array[String]:
	var ids: Array[String] = []
	for s: TerroTypes.Structure in [TerroTypes.Structure.FOSSO, TerroTypes.Structure.TORRE]:
		for f: int in range(TerroTypes.MIN_FLOOR, TerroTypes.MAX_FLOOR + 1):
			ids.append(TerroTypes.make_floor_id(s, f))
	return ids


static func get_all_boss_ids() -> Array[String]:
	_ensure_loaded()
	var ids: Array[String] = []
	for r: TerroRegionData in _regions:
		ids.append(r.boss_id)
	return ids


static func is_objective_pair_compatible(
	primary: TerroTypes.ObjectiveKind,
	secondary: TerroTypes.ObjectiveKind,
	is_boss_floor: bool = false
) -> bool:
	if primary == secondary:
		return false
	if is_boss_floor and secondary == TerroTypes.ObjectiveKind.REGIONAL_BOSS:
		return false
	if not is_boss_floor and (primary == TerroTypes.ObjectiveKind.REGIONAL_BOSS or secondary == TerroTypes.ObjectiveKind.REGIONAL_BOSS):
		return false
	# Survival floors pair poorly with static Hunt+Rescue bloat, and Hunt shouldn't pair with Hunt.
	if primary == TerroTypes.ObjectiveKind.SURVIVAL and secondary == TerroTypes.ObjectiveKind.PUZZLE:
		return false
	if primary == TerroTypes.ObjectiveKind.PUZZLE and secondary == TerroTypes.ObjectiveKind.SURVIVAL:
		return false
	if primary == TerroTypes.ObjectiveKind.EXPLORATION and secondary == TerroTypes.ObjectiveKind.SURVIVAL:
		return false
	return true


static func get_compatible_secondary_objectives(
	primary: TerroTypes.ObjectiveKind,
	is_boss_floor: bool = false
) -> Array[int]:
	var out: Array[int] = []
	for candidate: int in [
		TerroTypes.ObjectiveKind.TREASURE,
		TerroTypes.ObjectiveKind.HUNT,
		TerroTypes.ObjectiveKind.INVESTIGATION,
		TerroTypes.ObjectiveKind.RESCUE,
		TerroTypes.ObjectiveKind.SURVIVAL,
		TerroTypes.ObjectiveKind.MECHANISMS,
		TerroTypes.ObjectiveKind.DESTRUCTION,
	]:
		if is_objective_pair_compatible(primary, candidate as TerroTypes.ObjectiveKind, is_boss_floor):
			out.append(candidate)
	return out
