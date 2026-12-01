extends SceneTree


func _init() -> void:
	# 1. 12 Equipamentos (5 Armas, 4 Armaduras, 3 Relíquias)
	# Equipados inicialmente (4): lamina_runica, cota_magitek, cajado_voltaico, anel_hermes
	# Inventário inicial (3): espada_gelo, manto_arcano, amuleto_brasa
	# À venda no Ferreiro (4): lanca_tempestuosa, espada_longa_magitek, couraca_imperial, amuleto_brasa
	# Baús raros (2): capa_bruma, broche_guardiao
	var lamina: EquipmentData = _make_item(
		"lamina_runica", "Lâmina Rúnica",
		"Espada Magitek forjada com runas ígneas. Concede elemento Fogo aos ataques.",
		EquipmentData.Slot.WEAPON, 14, 4, 0, 0, EquipmentData.Element.FIRE, 220,
		"res://assets/icons/icon_sword.png"
	)
	_make_item(
		"espada_gelo", "Espada de Gelo",
		"Lâmina glacial temperada em cavernas do norte. Concede elemento Gelo aos ataques.",
		EquipmentData.Slot.WEAPON, 12, 6, 0, 2, EquipmentData.Element.ICE, 240,
		"res://assets/icons/icon_ice_sword.png"
	)
	var cajado: EquipmentData = _make_item(
		"cajado_voltaico", "Cajado Voltaico",
		"Cajado rúnico carregado com éter elétrico. Concede elemento Raio aos ataques.",
		EquipmentData.Slot.WEAPON, 6, 18, 0, 0, EquipmentData.Element.THUNDER, 260,
		"res://assets/icons/icon_staff.png"
	)
	_make_item(
		"lanca_tempestuosa", "Lança Tempestuosa",
		"Alabarda de aço tempestuoso forjada por Borin. Canaliza elemento Raio.",
		EquipmentData.Slot.WEAPON, 18, 8, 0, 4, EquipmentData.Element.THUNDER, 320,
		"res://assets/icons/icon_spear.png"
	)
	_make_item(
		"espada_longa_magitek", "Espada Longa Magitek",
		"Montante pesado de liga Magitek pura com alto impacto físico e guarda reforçada.",
		EquipmentData.Slot.WEAPON, 22, 0, 2, 0, EquipmentData.Element.PHYSICAL, 360,
		"res://assets/icons/icon_greatsword.png"
	)

	var cota: EquipmentData = _make_item(
		"cota_magitek", "Cota Magitek",
		"Armadura leve reforçada com placas de mitril e circuitos protetores.",
		EquipmentData.Slot.ARMOR, 0, 0, 12, 4, EquipmentData.Element.PHYSICAL, 200,
		"res://assets/icons/icon_armor.png"
	)
	_make_item(
		"manto_arcano", "Manto Arcano",
		"Veste tecida com fios rúnicos que amplia o poder mágico e a defesa.",
		EquipmentData.Slot.ARMOR, 0, 12, 8, 2, EquipmentData.Element.PHYSICAL, 220,
		"res://assets/icons/icon_cloak.png"
	)
	_make_item(
		"couraca_imperial", "Couraça Imperial",
		"Armadura pesada de aço forjado imperial. Defesa massiva com leve peso extra.",
		EquipmentData.Slot.ARMOR, 0, 0, 20, -2, EquipmentData.Element.PHYSICAL, 280,
		"res://assets/icons/icon_cuirass.png"
	)
	_make_item(
		"capa_bruma", "Capa da Bruma",
		"Capa encantada leve como névoa noturna. Concede grande agilidade e esquiva.",
		EquipmentData.Slot.ARMOR, 0, 0, 10, 10, EquipmentData.Element.PHYSICAL, 300,
		"res://assets/icons/icon_mist_cloak.png"
	)

	var anel: EquipmentData = _make_item(
		"anel_hermes", "Anel de Hermes",
		"Relíquia ancestral que acelera os reflexos e canaliza energia arcana.",
		EquipmentData.Slot.RELIC, 0, 5, 0, 10, EquipmentData.Element.PHYSICAL, 220,
		"res://assets/icons/icon_relic.png"
	)
	_make_item(
		"amuleto_brasa", "Amuleto da Brasa",
		"Talismã incandescente que potencializa ataque físico e poder mágico ígneo.",
		EquipmentData.Slot.RELIC, 8, 8, 0, 0, EquipmentData.Element.FIRE, 240,
		"res://assets/icons/icon_ember_amulet.png"
	)
	_make_item(
		"broche_guardiao", "Broche do Guardião",
		"Insígnia antiga dos protetores de Valenfort. Fortalece defesa e ataque.",
		EquipmentData.Slot.RELIC, 6, 0, 14, 0, EquipmentData.Element.PHYSICAL, 320,
		"res://assets/icons/icon_guardian_brooch.png"
	)
	_make_item(
		"lamina_eclipse", "Lâmina do Eclipse",
		"Espada lendária forjada no auge do império antigo. Canaliza chamas solares.",
		EquipmentData.Slot.WEAPON, 30, 12, 0, 6, EquipmentData.Element.FIRE, 900,
		"res://assets/icons/icon_eclipse_blade.png"
	)
	var coracao_colosso: EquipmentData = _make_item(
		"coracao_colosso", "Coração do Colosso",
		"Núcleo cristalino pulsante arrancado do Colosso Magitek MK-IV. Amplifica todos os atributos.",
		EquipmentData.Slot.RELIC, 14, 14, 14, 8, EquipmentData.Element.PHYSICAL, 1200,
		"res://assets/icons/icon_colossus_core.png"
	)

	# 6 Recompensas Exclusivas do Coliseu dos Campeões
	_make_item(
		"machado_gladiador", "Machado do Gladiador",
		"Machado pesado da arena de Valenfort. Eleva drasticamente o poder físico e a guarda.",
		EquipmentData.Slot.WEAPON, 24, 0, 6, 0, EquipmentData.Element.PHYSICAL, 600,
		"res://assets/icons/icon_arena_axe.png"
	)
	_make_item(
		"manto_espinhos", "Manto de Espinhos Rúnicos",
		"Veste tecida com vinhas encantadas da Flora Devoradora.",
		EquipmentData.Slot.ARMOR, 0, 16, 18, 5, EquipmentData.Element.PHYSICAL, 750,
		"res://assets/icons/icon_thorn_cloak.png"
	)
	_make_item(
		"cajado_draconico", "Cajado Dracônico",
		"Cetro antigo que canaliza gelo glacial para perfurar escamas dracônicas.",
		EquipmentData.Slot.WEAPON, 12, 34, 0, 6, EquipmentData.Element.ICE, 1100,
		"res://assets/icons/icon_dragon_staff.png"
	)
	_make_item(
		"presa_deserto", "Presa do Deserto",
		"Relíquia elétrica do Leão-Formiga Abissal que acelera ataques e imbuí elemento Raio.",
		EquipmentData.Slot.RELIC, 16, 0, 0, 12, EquipmentData.Element.THUNDER, 1300,
		"res://assets/icons/icon_desert_fang.png"
	)
	_make_item(
		"couraca_campeao", "Couraça do Campeão",
		"Armadura dourada forjada para lendas invictas do Coliseu.",
		EquipmentData.Slot.ARMOR, 10, 10, 30, 0, EquipmentData.Element.PHYSICAL, 1600,
		"res://assets/icons/icon_champion_cuirass.png"
	)
	_make_item(
		"selo_campeao", "Selo do Campeão",
		"Relíquia Suprema de Soltravi. Eleva ataque, magia, defesa e velocidade em nível lendário.",
		EquipmentData.Slot.RELIC, 24, 24, 22, 14, EquipmentData.Element.FIRE, 3000,
		"res://assets/icons/icon_champion_seal.png"
	)

	# 5 Novos Equipamentos Sprint 8 (Kael, Sera & Recompensa da Quest Principal)
	var adagas_sombrias: EquipmentData = _make_item(
		"adagas_sombrias", "Adagas Sombrias",
		"Par de lâminas gêmeas balanceadas para golpes rápidos de Kael.",
		EquipmentData.Slot.WEAPON, 13, 0, 0, 8, EquipmentData.Element.PHYSICAL, 240,
		"res://assets/icons/icon_shadow_daggers.png"
	)
	var tunic_patrulheiro: EquipmentData = _make_item(
		"tunic_patrulheiro", "Túnica do Patrulheiro",
		"Veste leve de couro escuro que amplia agilidade e mobilidade.",
		EquipmentData.Slot.ARMOR, 0, 0, 9, 6, EquipmentData.Element.PHYSICAL, 220,
		"res://assets/icons/icon_ranger_tunic.png"
	)
	var maca_solar: EquipmentData = _make_item(
		"maca_solar", "Maça Solar",
		"Maça consagrada da ordem solar. Canaliza Fogo e amplifica magia sagrada.",
		EquipmentData.Slot.WEAPON, 10, 14, 0, 0, EquipmentData.Element.FIRE, 260,
		"res://assets/icons/icon_solar_mace.png"
	)
	var vestes_solares: EquipmentData = _make_item(
		"vestes_solares", "Vestes Solares",
		"Manto clerical entrelaçado com fios dourados de proteção mágica.",
		EquipmentData.Slot.ARMOR, 0, 6, 13, 0, EquipmentData.Element.PHYSICAL, 250,
		"res://assets/icons/icon_solar_vestments.png"
	)
	_make_item(
		"amuleto_erudito", "Amuleto do Erudito",
		"Relíquia antiga entregue por Orin após decifrar os segredos das Ruínas Magitek.",
		EquipmentData.Slot.RELIC, 0, 12, 12, 6, EquipmentData.Element.PHYSICAL, 450,
		"res://assets/icons/icon_scholar_amulet.png"
	)

	# 2. 4 Heróis (Vael, Lyra, Kael, Sera) com Level Up & Magias Iniciais
	var vael: CharacterData = CharacterData.new()
	vael.id = "vael"
	vael.nome = "Vael"
	vael.classe = "Cavaleiro Magitek"
	vael.level = 1
	vael.current_exp = 0
	vael.max_hp = 240
	vael.max_mp = 36
	vael.ataque_base = 22
	vael.magia_base = 14
	vael.defesa_base = 16
	vael.velocidade_base = 20
	vael.hp_growth = 28
	vael.mp_growth = 5
	vael.atk_growth = 4
	vael.mag_growth = 2
	vael.def_growth = 3
	vael.vel_growth = 2
	vael.learned_spell_ids = ["fire", "corte_flamejante"]
	vael.sprite_key = "vael"
	vael.arma_equipada = lamina
	vael.armadura_equipada = cota
	ResourceSaver.save(vael, "res://resources/characters/vael.tres")

	var lyra: CharacterData = CharacterData.new()
	lyra.id = "lyra"
	lyra.nome = "Lyra"
	lyra.classe = "Maga Rúnica"
	lyra.level = 1
	lyra.current_exp = 0
	lyra.max_hp = 185
	lyra.max_mp = 64
	lyra.ataque_base = 12
	lyra.magia_base = 26
	lyra.defesa_base = 12
	lyra.velocidade_base = 24
	lyra.hp_growth = 18
	lyra.mp_growth = 10
	lyra.atk_growth = 2
	lyra.mag_growth = 5
	lyra.def_growth = 2
	lyra.vel_growth = 3
	lyra.learned_spell_ids = ["fire", "thunder", "blizzard", "cure"]
	lyra.sprite_key = "lyra"
	lyra.arma_equipada = cajado
	lyra.reliquia_equipada = anel
	ResourceSaver.save(lyra, "res://resources/characters/lyra.tres")

	var kael: CharacterData = CharacterData.new()
	kael.id = "kael"
	kael.nome = "Kael"
	kael.classe = "Patrulheiro das Sombras"
	kael.level = 1
	kael.current_exp = 0
	kael.max_hp = 195
	kael.max_mp = 44
	kael.ataque_base = 26
	kael.magia_base = 16
	kael.defesa_base = 16
	kael.velocidade_base = 36
	kael.hp_growth = 22
	kael.mp_growth = 6
	kael.atk_growth = 4
	kael.mag_growth = 2
	kael.def_growth = 2
	kael.vel_growth = 4
	kael.learned_spell_ids = ["chuva_adagas"]
	kael.sprite_key = "kael"
	kael.arma_equipada = adagas_sombrias
	kael.armadura_equipada = tunic_patrulheiro
	ResourceSaver.save(kael, "res://resources/characters/kael.tres")

	var sera: CharacterData = CharacterData.new()
	sera.id = "sera"
	sera.nome = "Sera"
	sera.classe = "Paladina Solar"
	sera.level = 1
	sera.current_exp = 0
	sera.max_hp = 225
	sera.max_mp = 72
	sera.ataque_base = 18
	sera.magia_base = 30
	sera.defesa_base = 24
	sera.velocidade_base = 22
	sera.hp_growth = 25
	sera.mp_growth = 9
	sera.atk_growth = 2
	sera.mag_growth = 4
	sera.def_growth = 3
	sera.vel_growth = 2
	sera.learned_spell_ids = ["cure", "ressurreicao"]
	sera.sprite_key = "sera"
	sera.arma_equipada = maca_solar
	sera.armadura_equipada = vestes_solares
	ResourceSaver.save(sera, "res://resources/characters/sera.tres")

	# 3. Inimigos
	var soldado: EnemyData = EnemyData.new()
	soldado.id = "soldado_imperial"
	soldado.nome = "Soldado Imperial"
	soldado.max_hp = 180
	soldado.ataque = 25
	soldado.magia = 12
	soldado.defesa = 14
	soldado.velocidade = 17
	soldado.max_shields = 3
	soldado.weaknesses = [EquipmentData.Element.FIRE, EquipmentData.Element.THUNDER]
	soldado.sprite_key = "soldado_imperial"
	soldado.exp_reward = 55
	ResourceSaver.save(soldado, "res://resources/enemies/soldado_imperial.tres")

	var lobo: EnemyData = EnemyData.new()
	lobo.id = "lobo_magitek"
	lobo.nome = "Lobo Mecânico Magitek"
	lobo.max_hp = 150
	lobo.ataque = 23
	lobo.magia = 16
	lobo.defesa = 12
	lobo.velocidade = 22
	lobo.max_shields = 2
	lobo.weaknesses = [EquipmentData.Element.THUNDER, EquipmentData.Element.ICE]
	lobo.sprite_key = "lobo_magitek"
	lobo.exp_reward = 65
	ResourceSaver.save(lobo, "res://resources/enemies/lobo_magitek.tres")

	var sentinela: EnemyData = EnemyData.new()
	sentinela.id = "sentinela_magitek"
	sentinela.nome = "Sentinela Magitek"
	sentinela.max_hp = 230
	sentinela.ataque = 30
	sentinela.magia = 18
	sentinela.defesa = 16
	sentinela.velocidade = 20
	sentinela.max_shields = 3
	sentinela.weaknesses = [EquipmentData.Element.THUNDER, EquipmentData.Element.ICE]
	sentinela.sprite_key = "soldado_imperial"
	sentinela.exp_reward = 90
	ResourceSaver.save(sentinela, "res://resources/enemies/sentinela_magitek.tres")

	var colosso: EnemyData = EnemyData.new()
	colosso.id = "colosso_magitek"
	colosso.nome = "Colosso Magitek MK-IV"
	colosso.boss_title = "Guardião do Reator Antigo"
	colosso.is_boss = true
	colosso.boss_scale_multiplier = 2.6
	colosso.max_hp = 920
	colosso.ataque = 38
	colosso.magia = 36
	colosso.defesa = 22
	colosso.velocidade = 26
	colosso.max_shields = 6
	colosso.weaknesses = [EquipmentData.Element.THUNDER, EquipmentData.Element.ICE, EquipmentData.Element.FIRE]
	colosso.phase2_hp_ratio = 0.5
	colosso.phase2_shields = 8
	colosso.phase2_weaknesses = [EquipmentData.Element.ICE, EquipmentData.Element.THUNDER, EquipmentData.Element.PHYSICAL]
	colosso.sprite_key = "colosso_magitek"
	colosso.exp_reward = 500
	colosso.gold_reward = 1000
	colosso.guaranteed_drop = coracao_colosso
	ResourceSaver.save(colosso, "res://resources/enemies/colosso_magitek.tres")

	# 4 Novos Inimigos (Sprint 5)
	_make_enemy("arqueiro_imperial", "Arqueiro Imperial", 145, 26, 10, 12, 34, 2, [EquipmentData.Element.FIRE, EquipmentData.Element.ICE], 95, 90)
	_make_enemy("mago_sombrio", "Mago Sombrio da Bruma", 170, 14, 34, 14, 24, 3, [EquipmentData.Element.PHYSICAL, EquipmentData.Element.THUNDER], 135, 130)
	_make_enemy("automato_bronze", "Autômato de Bronze", 260, 34, 14, 26, 16, 4, [EquipmentData.Element.THUNDER, EquipmentData.Element.FIRE], 180, 175)
	_make_enemy("espectro_eter", "Espectro do Éter", 190, 16, 38, 15, 28, 3, [EquipmentData.Element.FIRE, EquipmentData.Element.ICE], 165, 155)

	# 7 Inimigos/Chefes do Coliseu (Expansão Arena)
	_make_enemy("arena_spore", "Esporo Venenoso", 220, 18, 28, 12, 24, 3, [EquipmentData.Element.FIRE, EquipmentData.Element.ICE], 80, 60)
	_make_arena_boss(
		"arena_b1_behemoth", "Gorgon Behemoth", "Besta Blindada das Galerias",
		750, 34, 20, 18, 24, 6, [EquipmentData.Element.ICE, EquipmentData.Element.THUNDER],
		8, [EquipmentData.Element.ICE, EquipmentData.Element.THUNDER, EquipmentData.Element.FIRE],
		2.4, "arena_behemoth", 250, 450, 0,
		"GORGON BEHEMOTH ENFURECIDO — FASE 2!", "⚠ CARREGANDO INVESTIDA SÍSMICA — QUEBRE OS ESCUDOS! ⚠",
		Color(1.0, 0.35, 0.25, 1.0)
	)
	_make_arena_boss(
		"arena_b2_flora", "Flora Devoradora", "Rainha Carnívora",
		980, 28, 38, 20, 26, 8, [EquipmentData.Element.FIRE, EquipmentData.Element.ICE, EquipmentData.Element.PHYSICAL],
		10, [EquipmentData.Element.FIRE, EquipmentData.Element.ICE, EquipmentData.Element.THUNDER],
		2.5, "arena_flora", 380, 650, 0,
		"FLORA EM FLORESCIMENTO — FASE 2!", "⚠ CARREGANDO PÓLEN TÓXICO — QUEBRE OS ESCUDOS! ⚠",
		Color(0.75, 1.0, 0.35, 1.0)
	)
	_make_arena_boss(
		"arena_b3_drake", "Tiranodraco das Cinzas", "Soberano Alado de Magma",
		1350, 44, 40, 24, 29, 10, [EquipmentData.Element.ICE, EquipmentData.Element.THUNDER],
		12, [EquipmentData.Element.ICE, EquipmentData.Element.PHYSICAL],
		2.7, "arena_drake", 520, 900, 0,
		"FÚRIA DRACÔNICA — FASE 2!", "⚠ CARREGANDO SOPRO VULCÂNICO — QUEBRE OS ESCUDOS! ⚠",
		Color(1.0, 0.65, 0.20, 1.0)
	)
	_make_arena_boss(
		"arena_b4_sandlion", "Leão-Formiga Abissal", "Predador Couraçado das Dunas",
		1750, 48, 34, 28, 31, 12, [EquipmentData.Element.FIRE, EquipmentData.Element.ICE, EquipmentData.Element.PHYSICAL],
		14, [EquipmentData.Element.THUNDER, EquipmentData.Element.ICE],
		2.7, "arena_sandlion", 680, 1200, 0,
		"TEMPESTADE ABISSAL — FASE 2!", "⚠ CARREGANDO TERREMOTO ABISSAL — QUEBRE OS ESCUDOS! ⚠",
		Color(0.45, 1.0, 0.90, 1.0)
	)
	_make_arena_boss(
		"arena_b5_leviathan", "Tubarão Abissal Cicatrizado", "Terror dos Mares Profundos",
		2200, 54, 46, 30, 34, 14, [EquipmentData.Element.THUNDER, EquipmentData.Element.FIRE],
		16, [EquipmentData.Element.THUNDER, EquipmentData.Element.PHYSICAL],
		2.85, "arena_leviathan", 880, 1600, 0,
		"MARÉ SANGUÍNEA — FASE 2!", "⚠ CARREGANDO VORAGEM ABISSAL — QUEBRE OS ESCUDOS! ⚠",
		Color(0.32, 0.88, 1.0, 1.0)
	)
	_make_arena_boss(
		"arena_b6_phoenix", "Soltravi, A Fênix Eterna", "Campeã Solar Imortal",
		2900, 58, 60, 32, 38, 16, [EquipmentData.Element.ICE, EquipmentData.Element.THUNDER],
		18, [EquipmentData.Element.ICE, EquipmentData.Element.THUNDER, EquipmentData.Element.PHYSICAL],
		3.0, "arena_phoenix", 1500, 3000, 400,
		"RENASCIMENTO SOLAR — FASE 2 (+400 HP)!", "⚠ CARREGANDO SUPERNOVA SOLAR — QUEBRE OS ESCUDOS! ⚠",
		Color(1.0, 0.65, 0.20, 1.0)
	)

	# 4. 10 Magias Data-Driven (Sprint 5)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://resources/spells"))
	_make_spell("fire", "Fogo", "Lança uma esfera flamejante em um inimigo.", 6, 1.45, EquipmentData.Element.FIRE, SpellData.Category.DAMAGE, SpellData.TargetScope.SINGLE_ENEMY, 1, 1, ["vael", "lyra"], "fire", "magic_fire")
	_make_spell("thunder", "Trovão", "Invoca um raio vertical de alta voltagem.", 8, 1.60, EquipmentData.Element.THUNDER, SpellData.Category.DAMAGE, SpellData.TargetScope.SINGLE_ENEMY, 1, 1, ["lyra"], "thunder", "magic_thunder")
	_make_spell("blizzard", "Nevasca", "Ergue estacas glaciais sob o alvo.", 7, 1.50, EquipmentData.Element.ICE, SpellData.Category.DAMAGE, SpellData.TargetScope.SINGLE_ENEMY, 1, 1, ["lyra"], "ice", "magic_ice")
	_make_spell("corte_flamejante", "Corte Flamejante", "Golpe duplo imbuído em chamas que quebra 2 escudos de Fogo.", 7, 0.95, EquipmentData.Element.FIRE, SpellData.Category.DAMAGE, SpellData.TargetScope.SINGLE_ENEMY, 2, 1, ["vael"], "fire_slash", "magic_fire")
	_make_spell("cure", "Cura", "Restaura HP de toda a party com luz vital.", 7, 2.1, EquipmentData.Element.PHYSICAL, SpellData.Category.HEAL, SpellData.TargetScope.ALL_ALLIES, 1, 1, ["lyra"], "cure", "magic_heal")
	_make_spell("cura_total", "Cura em Área", "Pilares esmeralda curam profundamente todos os aliados.", 13, 3.0, EquipmentData.Element.PHYSICAL, SpellData.Category.HEAL, SpellData.TargetScope.ALL_ALLIES, 1, 2, ["lyra"], "cure", "magic_heal")
	_make_spell("escudo_runico", "Escudo Rúnico", "Envolve toda a party com +35% DEF por 3 turnos.", 9, 1.35, EquipmentData.Element.PHYSICAL, SpellData.Category.BUFF_DEF, SpellData.TargetScope.ALL_ALLIES, 1, 2, ["vael"], "buff_shield", "magic_buff")
	_make_spell("tempestade_arcana", "Tempestade Arcana", "Múltiplos raios atingem todos os inimigos 2 vezes.", 16, 1.15, EquipmentData.Element.THUNDER, SpellData.Category.DAMAGE, SpellData.TargetScope.ALL_ENEMIES, 2, 3, ["lyra"], "arcane_storm", "magic_thunder")
	_make_spell("furia_glacial", "Fúria Glacial", "Explosão de cristais de gelo sobre toda a formação inimiga.", 15, 1.85, EquipmentData.Element.ICE, SpellData.Category.DAMAGE, SpellData.TargetScope.ALL_ENEMIES, 1, 3, ["vael"], "glacial_fury", "magic_ice")
	_make_spell("meteoro_runico", "Meteoro Rúnico", "Invoca um meteoro solar massivo sobre todos os inimigos.", 22, 2.40, EquipmentData.Element.FIRE, SpellData.Category.DAMAGE, SpellData.TargetScope.ALL_ENEMIES, 1, 4, ["lyra"], "meteor", "magic_meteor")
	_make_spell("chama_fenix", "Chama da Fênix", "Explosão solar (2.8x Fogo AoE) que cura 35% do HP de toda a party!", 26, 2.80, EquipmentData.Element.FIRE, SpellData.Category.DAMAGE, SpellData.TargetScope.ALL_ENEMIES, 1, 99, ["vael", "lyra"], "phoenix_flame", "phoenix_cry")
	_make_spell("chuva_adagas", "Chuva de Adagas", "Arremessa 3 adagas ágeis em sequência sobre um inimigo (3 hits Físicos).", 8, 0.72, EquipmentData.Element.PHYSICAL, SpellData.Category.DAMAGE, SpellData.TargetScope.SINGLE_ENEMY, 3, 1, ["kael"], "dagger_rain", "hit_weakness")
	_make_spell("quebra_armadura", "Golpe Sombrio", "Corte glacial duplo (2 hits Gelo) que reduz a DEF do alvo por 3 turnos.", 10, 0.90, EquipmentData.Element.ICE, SpellData.Category.DAMAGE, SpellData.TargetScope.SINGLE_ENEMY, 2, 2, ["kael"], "ice", "magic_ice", 3)
	_make_spell("ressurreicao", "Ressurreição", "Luz sagrada revive um aliado caído com 50% de HP (ou cura 40% se vivo).", 14, 0.50, EquipmentData.Element.FIRE, SpellData.Category.REVIVE, SpellData.TargetScope.SINGLE_ALLY, 1, 1, ["sera"], "revive", "crystal_heal")
	_make_spell("julgamento_solar", "Julgamento Solar", "Colunas de luz e trovão atingem toda a formação inimiga (2.1x Raio AoE).", 18, 2.10, EquipmentData.Element.THUNDER, SpellData.Category.DAMAGE, SpellData.TargetScope.ALL_ENEMIES, 1, 3, ["sera"], "solar_judgment", "magic_thunder")

	print("[OK] Saved 25 .tres items, 15 spells, 4 characters, and 15 enemies.")
	quit(0)


func _make_arena_boss(
	id: String, nome: String, title: String,
	hp: int, atk: int, mag: int, def_v: int, vel: int,
	sh1: int, w1: Array[EquipmentData.Element],
	sh2: int, w2: Array[EquipmentData.Element],
	scale_mult: float, spr_key: String, exp_r: int, gold_r: int,
	p2_heal: int, p2_banner: String, ult_txt: String, em1: Color
) -> void:
	var en: EnemyData = EnemyData.new()
	en.id = id
	en.nome = nome
	en.boss_title = title
	en.is_boss = true
	en.boss_scale_multiplier = scale_mult
	en.max_hp = hp
	en.ataque = atk
	en.magia = mag
	en.defesa = def_v
	en.velocidade = vel
	en.max_shields = sh1
	en.weaknesses = w1
	en.phase2_hp_ratio = 0.5
	en.phase2_shields = sh2
	en.phase2_weaknesses = w2
	en.phase2_heal_amount = p2_heal
	en.phase2_banner_text = p2_banner
	en.ultimate_charge_text = ult_txt
	en.emissive_phase1_color = em1
	en.sprite_key = spr_key
	en.exp_reward = exp_r
	en.gold_reward = gold_r
	ResourceSaver.save(en, "res://resources/enemies/%s.tres" % id)


func _make_enemy(id: String, nome: String, hp: int, atk: int, mag: int, def_v: int, vel: int, sh: int, weak: Array[EquipmentData.Element], exp_r: int, gold_r: int) -> void:
	var en: EnemyData = EnemyData.new()
	en.id = id
	en.nome = nome
	en.max_hp = hp
	en.ataque = atk
	en.magia = mag
	en.defesa = def_v
	en.velocidade = vel
	en.max_shields = sh
	en.weaknesses = weak
	en.sprite_key = id
	en.exp_reward = exp_r
	en.gold_reward = gold_r
	ResourceSaver.save(en, "res://resources/enemies/%s.tres" % id)


func _make_spell(
	id: String, nome: String, desc: String, mp: int, pwr: float,
	elem: EquipmentData.Element, cat: SpellData.Category, scope: SpellData.TargetScope,
	hits: int, unlock_lv: int, heroes: Array[String], vfx: String, sfx: String,
	debuff_def_turns: int = 0
) -> void:
	var sp: SpellData = SpellData.new()
	sp.id = id
	sp.nome = nome
	sp.descricao = desc
	sp.mp_cost = mp
	sp.power_multiplier = pwr
	sp.element = elem
	sp.category = cat
	sp.target_scope = scope
	sp.hit_count = hits
	sp.debuff_def_turns = debuff_def_turns
	sp.unlock_level = unlock_lv
	sp.allowed_heroes = heroes
	sp.vfx_key = vfx
	sp.sfx_name = sfx
	ResourceSaver.save(sp, "res://resources/spells/%s.tres" % id)


func _make_item(
	id: String,
	nome: String,
	desc: String,
	slot: EquipmentData.Slot,
	atk: int,
	mag: int,
	def: int,
	vel: int,
	elem: EquipmentData.Element,
	price: int,
	icon_path: String
) -> EquipmentData:
	var item: EquipmentData = EquipmentData.new()
	item.id = id
	item.nome = nome
	item.descricao = desc
	item.slot = slot
	item.bonus_ataque = atk
	item.bonus_magia = mag
	item.bonus_defesa = def
	item.bonus_velocidade = vel
	item.elemento_ataque = elem
	item.price = price
	if ResourceLoader.exists(icon_path):
		item.icone = load(icon_path) as Texture2D
	var save_path: String = "res://resources/items/%s.tres" % id
	ResourceSaver.save(item, save_path)
	return load(save_path) as EquipmentData
