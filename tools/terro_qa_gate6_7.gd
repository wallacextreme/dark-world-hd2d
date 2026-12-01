extends SceneTree

var _failures: int = 0


func _assert(cond: bool, msg: String) -> void:
	if not cond:
		push_error("TERRO GATE 6 & 7 FAIL: " + msg)
		_failures += 1


func _init() -> void:
	print("=== TERRO QUALITY GATE 6 & 7 — 300 FLOORS, 30 BOSSES, 30 RELICS & SCALING ===")
	_test_30_bosses_and_30_relics()
	_test_difficulty_scaling_and_non_mutation()
	_test_kit_assets_and_300_floor_generation()

	if _failures == 0:
		print("TERRO GATE 6 & 7 PASSED WITH 0 ERRORS.")
	else:
		print("TERRO GATE 6 & 7 FAILED WITH %d ERRORS." % _failures)
	quit(_failures)


func _load_manifest() -> Dictionary:
	var txt: String = FileAccess.get_file_as_string("res://assets/asset_manifest.json")
	var parsed: Variant = JSON.parse_string(txt)
	return parsed as Dictionary if parsed is Dictionary else {}


func _test_30_bosses_and_30_relics() -> void:
	var manifest: Dictionary = _load_manifest()
	_assert(not manifest.is_empty(), "asset_manifest.json failed to load")

	var regions: Array[TerroRegionData] = TerroCatalog.get_all_regions()
	_assert(regions.size() == 30, "Expected 30 regions, got %d" % regions.size())

	var seen_item_names: Dictionary = {}
	var seen_slots: Dictionary = {}

	for r: TerroRegionData in regions:
		var b_path: String = "res://resources/enemies/%s.tres" % r.boss_id
		_assert(ResourceLoader.exists(b_path), "Missing boss .tres: %s" % b_path)
		var ed: EnemyData = ResourceLoader.load(b_path) as EnemyData
		_assert(ed != null, "Failed loading boss .tres: %s" % b_path)
		if ed != null:
			_assert(ed.id == r.boss_id, "Boss id mismatch in %s" % b_path)
			_assert(ed.is_boss, "Boss flag false in %s" % b_path)
			_assert(ed.guaranteed_drop == null, "Boss %s must keep guaranteed_drop = null for idempotent rewards" % b_path)
			_assert(manifest.has(ed.sprite_key), "Manifest missing sprite_key '%s' for %s" % [ed.sprite_key, b_path])
			_assert(ed.max_hp >= 1000, "Boss %s max_hp too low: %d" % [b_path, ed.max_hp])
			if r.boss_is_supreme:
				var exp_sp: String = "terro_boss_%s_r15" % TerroTypes.structure_to_id(r.structure)
				_assert(ed.sprite_key == exp_sp, "Supreme boss %s sprite_key mismatch: %s" % [r.boss_id, ed.sprite_key])
				_assert(ed.max_hp >= 7000, "Supreme boss %s HP expected >= 7000, got %d" % [r.boss_id, ed.max_hp])

		var i_path: String = "res://resources/items/%s.tres" % r.reward_item_id
		_assert(ResourceLoader.exists(i_path), "Missing reward item .tres: %s" % i_path)
		var eq: EquipmentData = ResourceLoader.load(i_path) as EquipmentData
		_assert(eq != null, "Failed loading reward item .tres: %s" % i_path)
		if eq != null:
			_assert(eq.id == r.reward_item_id, "Item id mismatch in %s" % i_path)
			_assert(not seen_item_names.has(eq.nome), "Duplicate Terro relic name: %s" % eq.nome)
			seen_item_names[eq.nome] = true
			seen_slots[int(eq.slot)] = true
			_assert(eq.icone != null, "Missing icon on %s" % i_path)

	_assert(seen_item_names.size() == 30, "Expected 30 unique Terro item names, got %d" % seen_item_names.size())
	_assert(seen_slots.size() == 3, "Expected WEAPON/ARMOR/RELIC slot variety across Terro rewards, got %d" % seen_slots.size())
	print("[OK] All 30 Regional/Supreme Boss .tres and 30 unique Relic/Equipment .tres validated.")


func _test_difficulty_scaling_and_non_mutation() -> void:
	var tmpl: EnemyData = ResourceLoader.load("res://resources/enemies/soldado_imperial.tres") as EnemyData
	_assert(tmpl != null, "Failed loading soldado_imperial.tres")
	var orig_hp: int = tmpl.max_hp
	var orig_atk: int = tmpl.ataque
	var orig_nome: String = tmpl.nome

	var prev_hp: float = 0.0
	for st: TerroTypes.Structure in [TerroTypes.Structure.FOSSO, TerroTypes.Structure.TORRE]:
		prev_hp = 0.0
		for fl: int in [1, 10, 50, 100, 150]:
			var sc: Dictionary = TerroDifficulty.get_scaling_factors(st, fl)
			var cur_hp: float = float(sc["hp_mult"])
			_assert(cur_hp > prev_hp, "Non-monotonic scaling at floor %d" % fl)
			_assert(cur_hp <= 7.50, "Unbounded scaling hp_mult=%f at floor %d" % [cur_hp, fl])
			prev_hp = cur_hp

	var scaled_150: EnemyData = TerroDifficulty.build_scaled_enemy(
		"soldado_imperial", TerroTypes.Structure.TORRE, 150,
		[TerroTypes.EnemyModifier.FRENZIED, TerroTypes.EnemyModifier.VAMPIRIC], false, true
	)
	_assert(scaled_150 != tmpl, "build_scaled_enemy must return a fresh duplicate")
	_assert(scaled_150.max_hp > orig_hp * 5, "Floor 150 scaled enemy HP expected much higher than base")
	_assert(tmpl.max_hp == orig_hp and tmpl.ataque == orig_atk and tmpl.nome == orig_nome, "Shared .tres template was mutated!")

	var bonuses: Dictionary = TerroDifficulty.compute_blessing_bonuses([
		{"id": "bl_atk"}, {"id": "bl_atk"}, {"id": "bl_atk"}, {"id": "bl_atk"}, {"id": "bl_atk"},
		{"id": "bl_mag"}, {"id": "bl_def"}, {"id": "bl_break"}, {"id": "bl_break"},
	])
	_assert(is_equal_approx(float(bonuses["atk_mult"]), 1.60), "Blessing atk cap mismatch")
	_assert(int(bonuses["extra_shield_break"]) == 1, "Blessing shield break cap mismatch")
	print("[OK] TerroDifficulty monotonic scaling, blessing caps, and zero-.tres-mutation verified.")


func _test_kit_assets_and_300_floor_generation() -> void:
	for r: TerroRegionData in TerroCatalog.get_all_regions():
		var kit: Dictionary = TerroRoomModule._resolve_kit_profile(r)
		for key: String in ["arch_glb", "pillar_glb", "accent_glb", "side_prop_glb"]:
			var gp: String = str(kit.get(key, ""))
			_assert(FileAccess.file_exists(gp), "Missing kit GLB '%s' for kit '%s'" % [gp, r.kit_id])
		for tkey: String in ["floor_tex", "wall_tex", "inlay_tex"]:
			var tp: String = "res://assets/textures/%s.png" % str(kit.get(tkey, ""))
			_assert(FileAccess.file_exists(tp), "Missing kit texture '%s' for kit '%s'" % [tp, r.kit_id])

	var gen_failures: int = 0
	var boss_floors_checked: int = 0
	for st: TerroTypes.Structure in [TerroTypes.Structure.FOSSO, TerroTypes.Structure.TORRE]:
		for fl: int in range(1, TerroTypes.MAX_FLOOR + 1):
			var fd: TerroFloorData = TerroGenerator.generate_floor(st, fl, 20260401, "gate6_7_test", false)
			var g_res: Dictionary = fd.validate_graph()
			if not bool(g_res.get("ok", false)):
				gen_failures += 1
				push_error("Floor %s:%d invalid: %s" % [TerroTypes.structure_to_id(st), fl, str(g_res.get("error", "unknown"))])
			var reg: TerroRegionData = TerroCatalog.get_region_for_floor(st, fl)
			var is_b: bool = (fl % 10 == 0)
			var e_ids: Array[String] = []
			if is_b:
				e_ids.append(reg.boss_id)
			else:
				e_ids.append(reg.enemy_pool_ids[0])
			var grp: Array[EnemyData] = TerroDifficulty.build_encounter_group(st, fl, fd.floor_seed, e_ids, is_b)
			if grp.is_empty():
				gen_failures += 1
			elif is_b:
				boss_floors_checked += 1
				_assert(grp[0].is_boss and grp[0].id == reg.boss_id, "Boss floor %s:%d group mismatch" % [TerroTypes.structure_to_id(st), fl])

	_assert(gen_failures == 0, "300-floor generation/scaling encountered %d failures" % gen_failures)
	_assert(boss_floors_checked == 30, "Expected 30 boss floors across 300 levels, checked %d" % boss_floors_checked)
	print("[OK] All 10 kit profiles + all 300 floors + 30 boss encounter groups generated & scaled cleanly.")
