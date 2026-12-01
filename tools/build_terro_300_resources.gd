@tool
extends Node

# Generates all 30 Terro Regional/Supreme Boss .tres and 30 Exclusive Equipment/Relic .tres resources.
# Invoked via BuilderRunner --build=terro_resources


static func build() -> void:
	var regions: Array[TerroRegionData] = TerroCatalog.get_all_regions()
	var fosso_sprites: Array[String] = [
		"terro_boss_fosso_r01", # r01
		"arena_flora",          # r02 Bosque Fungico
		"arena_behemoth",       # r03 Minas de Ferro Negro
		"arena_leviathan",      # r04 Catacumbas Afogadas
		"colosso_magitek",      # r05 Cidade Ana Sepultada
		"arena_flora",          # r06 Floresta Subterranea
		"arena_drake",          # r07 Rio de Magma Frio
		"terro_boss_fosso_r01", # r08 Salao dos Ecos
		"arena_leviathan",      # r09 Abismo Cristalino
		"arena_sandlion",       # r10 Ossario Titanico
		"colosso_magitek",      # r11 Forja Esqueletica
		"arena_drake",          # r12 Fenda Temporal
		"arena_behemoth",       # r13 Camara do Vazio
		"arena_leviathan",      # r14 Nucleo do Mundo
		"terro_boss_fosso_r15", # r15 Malakor, Soberano do Abismo
	]
	var torre_sprites: Array[String] = [
		"terro_boss_torre_r01", # r01
		"arena_sandlion",       # r02 Jardins Suspensos
		"arena_phoenix",        # r03 Biblioteca Infinita
		"colosso_magitek",      # r04 Oficina dos Engenheiros
		"arena_behemoth",       # r05 Galeria dos Ventos
		"arena_drake",          # r06 Santuario da Alvorada
		"terro_boss_torre_r01", # r07 Espelho do Ceu
		"arena_phoenix",        # r08 Observatorio Estelar
		"colosso_magitek",      # r09 Arsenal Celestial
		"arena_drake",          # r10 Cidade Dourada
		"arena_sandlion",       # r11 Camara das Runas
		"arena_leviathan",      # r12 Templo do Horizonte
		"arena_phoenix",        # r13 Trono das Nuvens
		"colosso_magitek",      # r14 Pinaculo da Tempestade
		"terro_boss_torre_r15", # r15 Aurelion, Guardiao do Apice
	]

	var fosso_item_names: Array[String] = [
		"Núcleo do Limiar", "Esporo da Vigília", "Picareta Ferro-Negro", "Escama das Eclusas", "Manto de Khazad",
		"Semente Raiz-Funda", "Lâmina Basáltica", "Diapasão dos Ecos", "Prisma Abissal", "Égide Ossária",
		"Martelo da Forja Muda", "Ampulheta da Fenda", "Anel do Vazio", "Placa Tectônica", "Coroa de Malakor",
	]
	var torre_item_names: Array[String] = [
		"Selo do Portão Solar", "Broche dos Jardins", "Grimório Infinito", "Sabre Engenheiro", "Cota dos Ventos",
		"Insígnia da Alvorada", "Lente do Espelho", "Astrolábio Estelar", "Alabarda Celestial", "Peitoral Dourado",
		"Selo das Runas", "Talismã do Horizonte", "Manto das Nuvens", "Lança da Tempestade", "Coroa de Aurelion",
	]

	var boss_count: int = 0
	var item_count: int = 0

	for r: TerroRegionData in regions:
		var idx: int = r.region_index
		var is_torre: bool = (r.structure == TerroTypes.Structure.TORRE)
		var arr_i: int = clampi(idx - 1, 0, 14)

		# 1. Build Boss EnemyData .tres
		var ed: EnemyData = EnemyData.new()
		ed.id = r.boss_id
		ed.nome = r.boss_name
		ed.boss_title = r.boss_title
		ed.is_boss = true
		ed.max_hp = 1050 + (idx - 1) * 340 + (1800 if r.boss_is_supreme else 0)
		ed.ataque = 34 + (idx - 1) * 5 + (18 if r.boss_is_supreme else 0)
		ed.magia = 30 + (idx - 1) * 5 + (20 if r.boss_is_supreme else 0)
		ed.defesa = 18 + (idx - 1) * 3 + (12 if r.boss_is_supreme else 0)
		ed.velocidade = clampi(20 + floori(float(idx) * 0.6), 18, 32)
		ed.max_shields = clampi(5 + floori(float(idx) / 3.0), 5, 10)
		ed.sprite_key = torre_sprites[arr_i] if is_torre else fosso_sprites[arr_i]
		ed.boss_scale_multiplier = 3.1 if r.boss_is_supreme else (2.6 + float(idx) * 0.025)
		ed.phase2_hp_ratio = 0.50 if not r.boss_is_supreme else 0.55
		ed.phase2_shields = ed.max_shields + 3
		ed.phase2_heal_amount = int(round(float(ed.max_hp) * 0.12)) if r.boss_is_supreme else (150 if idx >= 10 else 0)
		ed.emissive_phase1_color = r.palette_accent
		ed.exp_reward = r.reward_exp_bonus
		ed.gold_reward = r.reward_gold_bonus
		ed.guaranteed_drop = null  # Granted idempotently on first clear by TerroFloorScene.

		var w_cycle: int = idx % 4
		var p1_w: Array[int] = [((w_cycle + 1) % 4), ((w_cycle + 2) % 4), ((w_cycle + 3) % 4)]
		var p2_w: Array[int] = [(w_cycle % 4), ((w_cycle + 1) % 4), ((w_cycle + 3) % 4)]
		ed.weaknesses.clear()
		for w: int in p1_w:
			ed.weaknesses.append(w as EquipmentData.Element)
		ed.phase2_weaknesses.clear()
		for w2: int in p2_w:
			ed.phase2_weaknesses.append(w2 as EquipmentData.Element)

		if r.boss_is_supreme:
			ed.phase2_banner_text = "SOBERANIA SUPREMA — FASE FINAL!" if not is_torre else "ASCENSÃO RADIANTE — FASE FINAL!"
			ed.ultimate_charge_text = "⚠ COLAPSO DO ABISMO IMINENTE — QUEBRE OS ESCUDOS! ⚠" if not is_torre else "⚠ JULGAMENTO DO ÁPICE IMINENTE — QUEBRE OS ESCUDOS! ⚠"
		else:
			ed.phase2_banner_text = "%s — FASE 2!" % r.nome.to_upper()
			ed.ultimate_charge_text = "⚠ %s CARREGANDO GOLPE DEVASTADOR! ⚠" % r.boss_name.to_upper()

		var boss_path: String = "res://resources/enemies/%s.tres" % r.boss_id
		var err_b: Error = ResourceSaver.save(ed, boss_path)
		if err_b == OK:
			boss_count += 1
		else:
			push_error("Failed saving Terro boss .tres: %s (%d)" % [boss_path, err_b])

		# 2. Build Exclusive Equipment / Relic .tres
		var eq: EquipmentData = EquipmentData.new()
		eq.id = r.reward_item_id
		eq.nome = torre_item_names[arr_i] if is_torre else fosso_item_names[arr_i]
		var floor_mark: int = r.floor_end
		eq.descricao = "%s — Conquistada ao derrotar %s (Andar %d de %s)." % [
			eq.nome, r.boss_name, floor_mark, TerroTypes.structure_display_name(r.structure)
		]

		# Rotate WEAPON / ARMOR / RELIC (keeping r01 & r15 explicitly RELIC for lore clarity).
		var slot_val: EquipmentData.Slot = EquipmentData.Slot.RELIC
		if idx != 1 and idx != 15:
			if idx % 3 == 0:
				slot_val = EquipmentData.Slot.WEAPON
			elif idx % 3 == 2:
				slot_val = EquipmentData.Slot.ARMOR
		eq.slot = slot_val

		var tier_scale: int = idx * 2 + (14 if r.boss_is_supreme else 0)
		match slot_val:
			EquipmentData.Slot.WEAPON:
				eq.bonus_ataque = 10 + tier_scale
				eq.bonus_magia = 6 + int(round(float(tier_scale) * 0.7))
				eq.bonus_defesa = 2 + int(floor(float(idx) * 0.4))
				eq.bonus_velocidade = 4 + int(floor(float(idx) * 0.5))
			EquipmentData.Slot.ARMOR:
				eq.bonus_ataque = 3 + int(floor(float(idx) * 0.5))
				eq.bonus_magia = 4 + int(floor(float(idx) * 0.5))
				eq.bonus_defesa = 12 + tier_scale
				eq.bonus_velocidade = 3 + int(floor(float(idx) * 0.4))
			_:
				eq.bonus_ataque = 8 + int(round(float(tier_scale) * 0.85))
				eq.bonus_magia = 8 + int(round(float(tier_scale) * 0.85))
				eq.bonus_defesa = 8 + int(round(float(tier_scale) * 0.75))
				eq.bonus_velocidade = 6 + int(round(float(idx) * 0.7))

		eq.elemento_ataque = ((idx % 4) as EquipmentData.Element)
		eq.price = 1000 + idx * 420 + (4500 if r.boss_is_supreme else 0)

		var icon_path: String
		if r.boss_is_supreme:
			icon_path = "res://assets/icons/icon_terro_%s_r15.png" % TerroTypes.structure_to_id(r.structure)
		elif slot_val == EquipmentData.Slot.WEAPON:
			icon_path = "res://assets/icons/icon_terro_%s_weapon.png" % TerroTypes.structure_to_id(r.structure)
		elif slot_val == EquipmentData.Slot.ARMOR:
			icon_path = "res://assets/icons/icon_terro_%s_armor.png" % TerroTypes.structure_to_id(r.structure)
		else:
			icon_path = "res://assets/icons/icon_terro_%s_r01.png" % TerroTypes.structure_to_id(r.structure)
		if ResourceLoader.exists(icon_path):
			eq.icone = load(icon_path) as Texture2D

		var item_path: String = "res://resources/items/%s.tres" % r.reward_item_id
		var err_i: Error = ResourceSaver.save(eq, item_path)
		if err_i == OK:
			item_count += 1
		else:
			push_error("Failed saving Terro item .tres: %s (%d)" % [item_path, err_i])

	print("[Terro300Resources] Generated %d Boss .tres and %d Equipment/Relic .tres cleanly." % [boss_count, item_count])
