class_name TerroDifficulty
extends RefCounted


static func get_scaling_factors(structure: TerroTypes.Structure, floor_num: int) -> Dictionary:
	var f: int = clampi(floor_num, TerroTypes.MIN_FLOOR, TerroTypes.MAX_FLOOR)
	var t: float = clampf(float(f - 1) / float(TerroTypes.MAX_FLOOR - 1), 0.0, 1.0)
	var is_fosso: bool = (structure == TerroTypes.Structure.FOSSO)
	var is_torre: bool = (structure == TerroTypes.Structure.TORRE)

	var hp_mult: float = clampf(0.90 + t * 5.80 + (0.04 if is_fosso else 0.0), 0.85, 7.50)
	var atk_mult: float = clampf(0.85 + t * 2.55 + (0.04 if is_torre else 0.0), 0.80, 3.80)
	var def_mult: float = clampf(0.85 + t * 1.55 + (0.04 if is_fosso else 0.0), 0.80, 2.60)
	var spd_mult: float = clampf(0.95 + t * 0.50 + (0.03 if is_torre else 0.0), 0.90, 1.55)
	var reward_mult: float = clampf(1.0 + t * 3.20, 1.0, 4.50)
	var extra_shields: int = clampi(floori(float(f) / 40.0), 0, 3)

	return {
		"floor_num": f,
		"hp_mult": hp_mult,
		"atk_mult": atk_mult,
		"def_mult": def_mult,
		"spd_mult": spd_mult,
		"reward_mult": reward_mult,
		"extra_shields": extra_shields,
	}


static func modifier_name(mod_id: int) -> String:
	match mod_id:
		TerroTypes.EnemyModifier.ARMORED:
			return "Blindado"
		TerroTypes.EnemyModifier.VAMPIRIC:
			return "Vampírico"
		TerroTypes.EnemyModifier.ARCANE:
			return "Arcano"
		TerroTypes.EnemyModifier.FRENZIED:
			return "Frenético"
		TerroTypes.EnemyModifier.PROTECTOR:
			return "Protetor"
		TerroTypes.EnemyModifier.CURSED:
			return "Amaldiçoado"
		TerroTypes.EnemyModifier.IGNITED:
			return "Incendiado"
		TerroTypes.EnemyModifier.FREEZING:
			return "Congelante"
		TerroTypes.EnemyModifier.UNSTABLE:
			return "Instável"
		TerroTypes.EnemyModifier.REGENERATIVE:
			return "Regenerativo"
		_:
			return "Corrompido"


static func roll_modifiers(
	structure: TerroTypes.Structure,
	floor_num: int,
	seed_val: int,
	is_boss: bool
) -> Array[int]:
	var out: Array[int] = []
	var region: TerroRegionData = TerroCatalog.get_region_for_floor(structure, floor_num)
	var pool: Array[int] = []
	if region != null and not region.allowed_modifiers.is_empty():
		for m: int in region.allowed_modifiers:
			pool.append(m)
	else:
		pool = [TerroTypes.EnemyModifier.ARMORED, TerroTypes.EnemyModifier.FRENZIED]

	var rng: RandomNumberGenerator = TerroSeed.create_rng(seed_val)
	var desired: int = 0
	if is_boss:
		desired = 2 if floor_num >= 80 else 1
	elif floor_num >= 60:
		desired = 2 if rng.randf() < 0.45 else 1
	elif floor_num >= 10:
		desired = 1 if rng.randf() < 0.65 else 0
	else:
		desired = 1 if rng.randf() < 0.30 else 0

	var bag: Array[int] = pool.duplicate()
	while out.size() < desired and not bag.is_empty():
		var idx: int = rng.randi_range(0, bag.size() - 1)
		var picked: int = bag[idx]
		bag.remove_at(idx)
		if not out.has(picked):
			out.append(picked)
	return out


static func _load_enemy_template(base_id: String) -> EnemyData:
	var candidates: Array[String] = [
		"res://resources/enemies/%s.tres" % base_id,
		"res://resources/enemies/soldado_imperial.tres",
	]
	for p: String in candidates:
		if ResourceLoader.exists(p):
			var res: EnemyData = ResourceLoader.load(p, "EnemyData", ResourceLoader.CACHE_MODE_REUSE) as EnemyData
			if res != null:
				return res
	return null


static func build_scaled_enemy(
	base_id: String,
	structure: TerroTypes.Structure,
	floor_num: int,
	modifiers: Array[int],
	is_boss: bool = false,
	is_elite: bool = false
) -> EnemyData:
	var tmpl: EnemyData = _load_enemy_template(base_id)
	var inst: EnemyData
	if tmpl != null:
		inst = tmpl.duplicate(true) as EnemyData
	else:
		inst = EnemyData.new()
		inst.id = base_id
		inst.nome = base_id.capitalize()

	var f: Dictionary = get_scaling_factors(structure, floor_num)
	var hp_mult: float = float(f["hp_mult"])
	var atk_mult: float = float(f["atk_mult"])
	var def_mult: float = float(f["def_mult"])
	var spd_mult: float = float(f["spd_mult"])
	var rew_mult: float = float(f["reward_mult"])
	var shields_bonus: int = int(f["extra_shields"])

	if is_elite and not is_boss:
		hp_mult *= 1.28
		atk_mult *= 1.12
		rew_mult *= 1.35

	var mod_copy: Array[int] = modifiers.duplicate()
	var mod_hp: float = 1.0
	var mod_atk: float = 1.0
	var mod_mag: float = 1.0
	var mod_def: float = 1.0
	var mod_spd: float = 1.0
	var mod_shields: int = 0
	for m: int in mod_copy:
		match m:
			TerroTypes.EnemyModifier.ARMORED:
				mod_def *= 1.25
				mod_shields += 1
			TerroTypes.EnemyModifier.ARCANE:
				mod_mag *= 1.20
			TerroTypes.EnemyModifier.FRENZIED:
				mod_atk *= 1.18
				mod_spd *= 1.15
			TerroTypes.EnemyModifier.PROTECTOR:
				mod_hp *= 1.18
				mod_def *= 1.15
			TerroTypes.EnemyModifier.UNSTABLE:
				mod_atk *= 1.14
				mod_mag *= 1.14

	# Boss .tres already carry regional base stats; apply tempered scaling so Floor 10..150 stays exciting and fair.
	if is_boss or inst.is_boss:
		var region_idx: int = TerroTypes.floor_to_region_index(floor_num)
		var boss_step: float = 1.0 + float(maxi(0, region_idx - 1)) * 0.025
		inst.max_hp = maxi(80, int(round(float(inst.max_hp) * boss_step * mod_hp)))
		inst.ataque = maxi(10, int(round(float(inst.ataque) * boss_step * mod_atk)))
		inst.magia = maxi(10, int(round(float(inst.magia) * boss_step * mod_mag)))
		inst.defesa = maxi(4, int(round(float(inst.defesa) * minf(boss_step, 1.35) * mod_def)))
		inst.velocidade = clampi(int(round(float(inst.velocidade) * minf(spd_mult, 1.45) * mod_spd)), 8, 28)
		inst.max_shields = clampi(inst.max_shields + mod_shields + (1 if region_idx >= 10 else 0), 2, 10)
		inst.exp_reward = maxi(40, int(round(float(inst.exp_reward) * (1.0 + float(region_idx) * 0.05))))
		inst.gold_reward = maxi(40, int(round(float(inst.gold_reward) * (1.0 + float(region_idx) * 0.05))))
	else:
		inst.max_hp = maxi(45, int(round(float(inst.max_hp) * hp_mult * mod_hp)))
		inst.ataque = maxi(8, int(round(float(inst.ataque) * atk_mult * mod_atk)))
		inst.magia = maxi(8, int(round(float(inst.magia) * atk_mult * mod_mag)))
		inst.defesa = maxi(3, int(round(float(inst.defesa) * def_mult * mod_def)))
		inst.velocidade = clampi(int(round(float(inst.velocidade) * spd_mult * mod_spd)), 6, 26)
		inst.max_shields = clampi(inst.max_shields + shields_bonus + mod_shields, 1, 7)
		inst.exp_reward = maxi(15, int(round(float(inst.exp_reward) * rew_mult)))
		inst.gold_reward = maxi(12, int(round(float(inst.gold_reward) * rew_mult)))

	if is_elite and not is_boss and not ("[Elite]" in inst.nome):
		inst.nome = "%s [Elite]" % inst.nome

	inst.set_meta("terro_modifiers", mod_copy)
	inst.set_meta("terro_floor", floor_num)
	inst.set_meta("terro_structure", int(structure))
	inst.set_meta("terro_elite", is_elite)
	return inst


static func build_encounter_group(
	structure: TerroTypes.Structure,
	floor_num: int,
	enc_seed: int,
	enemy_ids: Array[String],
	is_boss: bool
) -> Array[EnemyData]:
	var result: Array[EnemyData] = []
	var region: TerroRegionData = TerroCatalog.get_region_for_floor(structure, floor_num)

	if is_boss:
		var b_id: String = enemy_ids[0] if not enemy_ids.is_empty() else (region.boss_id if region != null else "terro_boss_fosso_r01")
		var b_mods: Array[int] = roll_modifiers(structure, floor_num, enc_seed, true)
		var b_enemy: EnemyData = build_scaled_enemy(b_id, structure, floor_num, b_mods, true, false)
		b_enemy.is_boss = true
		if b_enemy.guaranteed_drop != null:
			b_enemy.guaranteed_drop = null  # Regional Terro boss rewards are claimed idempotently by TerroFloorScene.
		result.append(b_enemy)
		return result

	var ids: Array[String] = enemy_ids.duplicate()
	if ids.is_empty():
		if region != null and not region.enemy_pool_ids.is_empty():
			ids.append(region.enemy_pool_ids[0])
		else:
			ids.append("soldado_imperial")

	var rng: RandomNumberGenerator = TerroSeed.create_rng(enc_seed)
	var max_enemies: int = mini(3, ids.size())
	if max_enemies < 2 and floor_num >= 12 and region != null and not region.enemy_pool_ids.is_empty():
		ids.append(region.enemy_pool_ids[rng.randi_range(0, region.enemy_pool_ids.size() - 1)])
		max_enemies = ids.size()

	for i: int in range(maxi(1, mini(3, ids.size()))):
		var sub_seed: int = TerroSeed.derive_sub_seed(enc_seed, "mob_%d" % i)
		var mods: Array[int] = roll_modifiers(structure, floor_num, sub_seed, false)
		var is_elite: bool = (i == 0 and floor_num >= 15 and rng.randf() < 0.25)
		result.append(build_scaled_enemy(ids[i], structure, floor_num, mods, false, is_elite))
	return result


static func compute_blessing_bonuses(blessings: Array) -> Dictionary:
	var atk_mult: float = 1.0
	var mag_mult: float = 1.0
	var def_mult: float = 1.0
	var extra_break: int = 0

	for b_var: Variant in blessings:
		if not (b_var is Dictionary):
			continue
		var bid: String = str((b_var as Dictionary).get("id", ""))
		match bid:
			"bl_atk":
				atk_mult += 0.15
			"bl_mag":
				mag_mult += 0.15
			"bl_def":
				def_mult += 0.15
			"bl_break":
				extra_break = 1

	return {
		"atk_mult": minf(atk_mult, 1.60),
		"mag_mult": minf(mag_mult, 1.60),
		"def_mult": minf(def_mult, 1.60),
		"extra_shield_break": mini(extra_break, 1),
	}
