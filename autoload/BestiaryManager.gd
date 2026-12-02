extends Node

const ENEMIES_DIR: String = "res://resources/enemies"

var _catalog: Dictionary = {}
var _catalog_order: Array[String] = []
var _entries: Dictionary = {}


func _ready() -> void:
	_load_catalog()
	reset_defaults()


func _load_catalog() -> void:
	_catalog.clear()
	_catalog_order.clear()
	var dir: DirAccess = DirAccess.open(ENEMIES_DIR)
	if dir == null:
		push_warning("BestiaryManager: unable to open %s" % ENEMIES_DIR)
		return

	var loaded_ids: Array[String] = []
	dir.list_dir_begin()
	var fname: String = dir.get_next()
	while not fname.is_empty():
		if not dir.current_is_dir() and fname.ends_with(".tres"):
			var full_path: String = "%s/%s" % [ENEMIES_DIR, fname]
			var ed: EnemyData = ResourceLoader.load(full_path) as EnemyData
			if ed != null and not ed.id.is_empty():
				_catalog[ed.id] = ed
				loaded_ids.append(ed.id)
		fname = dir.get_next()
	dir.list_dir_end()

	var priority_campaign: Array[String] = [
		"soldado_imperial",
		"arqueiro_imperial",
		"lobo_magitek",
		"automato_bronze",
		"sentinela_magitek",
		"mago_sombrio",
		"espectro_eter",
		"colosso_magitek",
	]
	for cid: String in priority_campaign:
		if _catalog.has(cid) and not _catalog_order.has(cid):
			_catalog_order.append(cid)

	var arena_ids: Array[String] = []
	var fosso_ids: Array[String] = []
	var torre_ids: Array[String] = []
	var extra_ids: Array[String] = []
	for eid: String in loaded_ids:
		if _catalog_order.has(eid):
			continue
		if eid.begins_with("arena_"):
			arena_ids.append(eid)
		elif eid.begins_with("terro_boss_fosso_"):
			fosso_ids.append(eid)
		elif eid.begins_with("terro_boss_torre_"):
			torre_ids.append(eid)
		else:
			extra_ids.append(eid)

	arena_ids.sort()
	fosso_ids.sort()
	torre_ids.sort()
	extra_ids.sort()

	for lst: Array[String] in [arena_ids, fosso_ids, torre_ids, extra_ids]:
		for eid: String in lst:
			_catalog_order.append(eid)


func reset_defaults() -> void:
	_entries.clear()
	for eid: String in _catalog_order:
		_entries[eid] = _make_blank_entry()


func _make_blank_entry() -> Dictionary:
	var blank_weaks: Array[int] = []
	var blank_atks: Array[String] = []
	return {
		"seen": false,
		"defeated_count": 0,
		"revealed_weaknesses": blank_weaks,
		"seen_attacks": blank_atks,
		"phase2_seen": false,
	}


func _ensure_entry(enemy_id: String) -> Dictionary:
	if not _entries.has(enemy_id):
		_entries[enemy_id] = _make_blank_entry()
	return _entries[enemy_id] as Dictionary


func get_enemy_category(enemy_id: String) -> String:
	if enemy_id.begins_with("arena_"):
		return "COLOSSEUM"
	if enemy_id.begins_with("terro_boss_fosso_"):
		return "FOSSO"
	if enemy_id.begins_with("terro_boss_torre_"):
		return "TORRE"
	return "CAMPAIGN"


func get_catalog_ids(filter_key: String = "ALL") -> Array[String]:
	if filter_key == "ALL" or filter_key.is_empty():
		return _catalog_order.duplicate()
	var out: Array[String] = []
	for eid: String in _catalog_order:
		var ed: EnemyData = _catalog.get(eid, null) as EnemyData
		if ed == null:
			continue
		if filter_key == "BOSSES":
			if ed.is_boss:
				out.append(eid)
		elif get_enemy_category(eid) == filter_key:
			out.append(eid)
	return out


func get_enemy_data(enemy_id: String) -> EnemyData:
	return _catalog.get(enemy_id, null) as EnemyData


func get_entry(enemy_id: String) -> Dictionary:
	if not _entries.has(enemy_id):
		return _make_blank_entry()
	return (_entries[enemy_id] as Dictionary).duplicate(true)


func is_discovered(enemy_id: String) -> bool:
	if not _entries.has(enemy_id):
		return false
	return bool((_entries[enemy_id] as Dictionary).get("seen", false))


func get_completion_stats() -> Dictionary:
	var total: int = _catalog_order.size()
	var discovered: int = 0
	var defeated_species: int = 0
	var total_kills: int = 0
	for eid: String in _catalog_order:
		var ent: Dictionary = _entries.get(eid, {}) as Dictionary
		if bool(ent.get("seen", false)):
			discovered += 1
		var kills: int = int(ent.get("defeated_count", 0))
		if kills > 0:
			defeated_species += 1
			total_kills += kills
	return {
		"total": total,
		"discovered": discovered,
		"defeated_species": defeated_species,
		"total_kills": total_kills,
	}


func record_encounter(enemy_id: String) -> bool:
	if enemy_id.is_empty() or not _catalog.has(enemy_id):
		return false
	var ent: Dictionary = _ensure_entry(enemy_id)
	var first_discovery: bool = not bool(ent.get("seen", false))
	ent["seen"] = true
	if EventBus != null:
		EventBus.bestiary_updated.emit(enemy_id)
	return first_discovery


func record_weakness(enemy_id: String, elem: int) -> void:
	if enemy_id.is_empty() or not _catalog.has(enemy_id):
		return
	var ent: Dictionary = _ensure_entry(enemy_id)
	ent["seen"] = true
	var weaks: Array = ent.get("revealed_weaknesses", []) as Array
	if not weaks.has(elem):
		weaks.append(elem)
		ent["revealed_weaknesses"] = weaks
		if EventBus != null:
			EventBus.bestiary_updated.emit(enemy_id)


func record_attack_seen(enemy_id: String, attack_id: String) -> void:
	if enemy_id.is_empty() or attack_id.is_empty() or not _catalog.has(enemy_id):
		return
	var ent: Dictionary = _ensure_entry(enemy_id)
	ent["seen"] = true
	var atks: Array = ent.get("seen_attacks", []) as Array
	if not atks.has(attack_id):
		atks.append(attack_id)
		ent["seen_attacks"] = atks
		if EventBus != null:
			EventBus.bestiary_updated.emit(enemy_id)


func record_phase2_seen(enemy_id: String) -> void:
	if enemy_id.is_empty() or not _catalog.has(enemy_id):
		return
	var ent: Dictionary = _ensure_entry(enemy_id)
	ent["seen"] = true
	if not bool(ent.get("phase2_seen", false)):
		ent["phase2_seen"] = true
		if EventBus != null:
			EventBus.bestiary_updated.emit(enemy_id)


func record_defeat(enemy_id: String) -> void:
	if enemy_id.is_empty() or not _catalog.has(enemy_id):
		return
	var ent: Dictionary = _ensure_entry(enemy_id)
	ent["seen"] = true
	ent["defeated_count"] = int(ent.get("defeated_count", 0)) + 1
	if EventBus != null:
		EventBus.bestiary_updated.emit(enemy_id)


func sync_from_legacy_progress() -> void:
	if GameManager == null:
		return
	if bool(GameManager.defeated_bosses.get("colosso_magitek", false)):
		var col_ent: Dictionary = _ensure_entry("colosso_magitek")
		col_ent["seen"] = true
		col_ent["defeated_count"] = maxi(1, int(col_ent.get("defeated_count", 0)))

	var tier_map: Dictionary = {
		"tier_1": "arena_b1_behemoth",
		"tier_2": "arena_b2_flora",
		"tier_3": "arena_b3_drake",
		"tier_4": "arena_b4_sandlion",
		"tier_5": "arena_b5_leviathan",
		"tier_6": "arena_b6_phoenix",
	}
	for tid: String in tier_map.keys():
		if bool(GameManager.arena_cleared_tiers.get(tid, false)):
			var eid: String = String(tier_map[tid])
			var ent: Dictionary = _ensure_entry(eid)
			ent["seen"] = true
			ent["defeated_count"] = maxi(1, int(ent.get("defeated_count", 0)))
			if tid == "tier_2":
				var sp_ent: Dictionary = _ensure_entry("arena_spore")
				sp_ent["seen"] = true
				sp_ent["defeated_count"] = maxi(1, int(sp_ent.get("defeated_count", 0)))

	if GameManager.terro_progress != null:
		var f_hi: int = int(GameManager.terro_progress.get_summary(TerroTypes.Structure.FOSSO).get("highest_floor", 0))
		var t_hi: int = int(GameManager.terro_progress.get_summary(TerroTypes.Structure.TORRE).get("highest_floor", 0))
		var f_regions: int = mini(15, f_hi / 10)
		var t_regions: int = mini(15, t_hi / 10)
		for r: int in range(1, f_regions + 1):
			var feid: String = "terro_boss_fosso_r%02d" % r
			var fent: Dictionary = _ensure_entry(feid)
			fent["seen"] = true
			fent["defeated_count"] = maxi(1, int(fent.get("defeated_count", 0)))
		for r: int in range(1, t_regions + 1):
			var teid: String = "terro_boss_torre_r%02d" % r
			var tent: Dictionary = _ensure_entry(teid)
			tent["seen"] = true
			tent["defeated_count"] = maxi(1, int(tent.get("defeated_count", 0)))


func serialize() -> Dictionary:
	var out: Dictionary = {}
	for eid: String in _entries.keys():
		var ent: Dictionary = _entries[eid] as Dictionary
		var seen: bool = bool(ent.get("seen", false))
		if not seen and var_has_zero_data(ent):
			continue
		var weaks_copy: Array[int] = []
		for w: Variant in (ent.get("revealed_weaknesses", []) as Array):
			weaks_copy.append(int(w))
		var atks_copy: Array[String] = []
		for a: Variant in (ent.get("seen_attacks", []) as Array):
			atks_copy.append(str(a))
		out[eid] = {
			"seen": seen,
			"defeated_count": int(ent.get("defeated_count", 0)),
			"revealed_weaknesses": weaks_copy,
			"seen_attacks": atks_copy,
			"phase2_seen": bool(ent.get("phase2_seen", false)),
		}
	return out


func var_has_zero_data(ent: Dictionary) -> bool:
	return (
		int(ent.get("defeated_count", 0)) == 0
		and (ent.get("revealed_weaknesses", []) as Array).is_empty()
		and (ent.get("seen_attacks", []) as Array).is_empty()
		and not bool(ent.get("phase2_seen", false))
	)


func deserialize(raw: Dictionary) -> void:
	reset_defaults()
	if raw.is_empty():
		return
	for eid_v: Variant in raw.keys():
		var eid: String = String(eid_v)
		if not _catalog.has(eid):
			continue
		var src_v: Variant = raw[eid_v]
		if not (src_v is Dictionary):
			continue
		var src: Dictionary = src_v as Dictionary
		var weaks: Array[int] = []
		for w: Variant in (src.get("revealed_weaknesses", []) as Array):
			var wi: int = int(w)
			if not weaks.has(wi):
				weaks.append(wi)
		var atks: Array[String] = []
		for a: Variant in (src.get("seen_attacks", []) as Array):
			var astr: String = str(a)
			if not astr.is_empty() and not atks.has(astr):
				atks.append(astr)
		_entries[eid] = {
			"seen": bool(src.get("seen", false)),
			"defeated_count": maxi(0, int(src.get("defeated_count", 0))),
			"revealed_weaknesses": weaks,
			"seen_attacks": atks,
			"phase2_seen": bool(src.get("phase2_seen", false)),
		}


static func element_label(elem: int) -> String:
	match elem:
		EquipmentData.Element.PHYSICAL:
			return "Físico"
		EquipmentData.Element.FIRE:
			return "Fogo"
		EquipmentData.Element.ICE:
			return "Gelo"
		EquipmentData.Element.THUNDER:
			return "Trovão"
	return "Físico"


static func element_color(elem: int) -> Color:
	match elem:
		EquipmentData.Element.PHYSICAL:
			return Color("#e6dcc5")
		EquipmentData.Element.FIRE:
			return Color("#ff7a45")
		EquipmentData.Element.ICE:
			return Color("#6ad8ff")
		EquipmentData.Element.THUNDER:
			return Color("#f5d061")
	return Color("#f5f2e8")
