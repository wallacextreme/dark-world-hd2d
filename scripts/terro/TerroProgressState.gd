class_name TerroProgressState
extends RefCounted

const DATA_VERSION: int = 1

var data_version: int = DATA_VERSION
var sanctuary_visited: bool = false
var fosso: Dictionary = {}
var torre: Dictionary = {}


func _init() -> void:
	reset_defaults()


static func _make_empty_track(structure: TerroTypes.Structure) -> Dictionary:
	var first_region: String = TerroTypes.make_region_id(structure, 1)
	return {
		"structure_id": TerroTypes.structure_to_id(structure),
		"highest_floor": 0,
		"current_floor": 0,
		"last_checkpoint": 1,
		"completed_floors": {},
		"defeated_bosses": {},
		"unlocked_regions": {first_region: true},
		"claimed_rewards": {},
		"discovered_relics": {},
		"secrets_found": {},
		"active_expedition": {},
	}


func reset_defaults() -> void:
	data_version = DATA_VERSION
	sanctuary_visited = false
	fosso = _make_empty_track(TerroTypes.Structure.FOSSO)
	torre = _make_empty_track(TerroTypes.Structure.TORRE)


func get_track(structure: TerroTypes.Structure) -> Dictionary:
	return torre if structure == TerroTypes.Structure.TORRE else fosso


func has_active_expedition(structure: TerroTypes.Structure) -> bool:
	var tr: Dictionary = get_track(structure)
	var exp_dict: Variant = tr.get("active_expedition", {})
	return (exp_dict is Dictionary) and bool((exp_dict as Dictionary).get("active", false))


func start_expedition(
	structure: TerroTypes.Structure,
	start_floor: int,
	master_seed: int,
	expedition_id: String = ""
) -> Dictionary:
	var clamped_floor: int = clampi(start_floor, TerroTypes.MIN_FLOOR, TerroTypes.MAX_FLOOR)
	var tr: Dictionary = get_track(structure)
	var eid: String = expedition_id if not expedition_id.is_empty() else ("%s_%d_%d" % [TerroTypes.structure_to_id(structure), clamped_floor, master_seed])
	var r_idx: int = TerroTypes.floor_to_region_index(clamped_floor)
	var floor_seed: int = TerroSeed.derive_floor_seed(master_seed, eid, structure, r_idx, clamped_floor, 0)
	var exp_data: Dictionary = {
		"active": true,
		"expedition_id": eid,
		"structure_id": TerroTypes.structure_to_id(structure),
		"master_seed": master_seed,
		"floor_num": clamped_floor,
		"floor_seed": floor_seed,
		"active_blessings": [],
		"discovered_rooms": {},
		"opened_chests": {},
		"resolved_events": {},
		"defeated_encounters": {},
		"completed_objectives": {},
		"player_room_id": "",
		"player_pos": [0.0, 0.0, 0.0],
	}
	tr["current_floor"] = clamped_floor
	tr["active_expedition"] = exp_data
	return exp_data


func record_floor_cleared(structure: TerroTypes.Structure, floor_num: int) -> void:
	if not TerroTypes.is_valid_floor(floor_num):
		return
	var tr: Dictionary = get_track(structure)
	var fid: String = TerroTypes.make_floor_id(structure, floor_num)
	(tr["completed_floors"] as Dictionary)[fid] = true
	tr["highest_floor"] = maxi(int(tr.get("highest_floor", 0)), floor_num)
	if TerroTypes.is_checkpoint_floor(floor_num):
		tr["last_checkpoint"] = maxi(int(tr.get("last_checkpoint", 1)), floor_num)


func record_boss_defeated(structure: TerroTypes.Structure, boss_id: String, region_idx: int) -> bool:
	if boss_id.is_empty():
		return false
	var tr: Dictionary = get_track(structure)
	var bosses: Dictionary = tr["defeated_bosses"] as Dictionary
	var first_clear: bool = not bool(bosses.get(boss_id, false))
	bosses[boss_id] = true
	var next_region: int = region_idx + 1
	if next_region <= TerroTypes.REGIONS_PER_STRUCTURE:
		var next_rid: String = TerroTypes.make_region_id(structure, next_region)
		(tr["unlocked_regions"] as Dictionary)[next_rid] = true
	return first_clear


func claim_first_clear_reward(structure: TerroTypes.Structure, reward_key: String) -> bool:
	if reward_key.is_empty():
		return false
	var tr: Dictionary = get_track(structure)
	var claimed: Dictionary = tr["claimed_rewards"] as Dictionary
	if bool(claimed.get(reward_key, false)):
		return false
	claimed[reward_key] = true
	return true


func retreat_to_sanctuary(structure: TerroTypes.Structure, keep_expedition: bool) -> void:
	var tr: Dictionary = get_track(structure)
	if not keep_expedition:
		tr["active_expedition"] = {}
		tr["current_floor"] = 0


func get_summary(structure: TerroTypes.Structure) -> Dictionary:
	var tr: Dictionary = get_track(structure)
	var exp_dict: Dictionary = tr.get("active_expedition", {}) as Dictionary
	return {
		"structure_id": TerroTypes.structure_to_id(structure),
		"highest_floor": int(tr.get("highest_floor", 0)),
		"current_floor": int(exp_dict.get("floor_num", int(tr.get("current_floor", 0)))) if has_active_expedition(structure) else 0,
		"last_checkpoint": int(tr.get("last_checkpoint", 1)),
		"bosses_defeated_count": (tr.get("defeated_bosses", {}) as Dictionary).size(),
		"unlocked_regions_count": (tr.get("unlocked_regions", {}) as Dictionary).size(),
		"claimed_rewards_count": (tr.get("claimed_rewards", {}) as Dictionary).size(),
		"has_active_expedition": has_active_expedition(structure),
	}


func serialize() -> Dictionary:
	return {
		"data_version": DATA_VERSION,
		"sanctuary_visited": sanctuary_visited,
		"fosso": fosso.duplicate(true),
		"torre": torre.duplicate(true),
	}


func deserialize(raw: Dictionary) -> void:
	reset_defaults()
	if raw.is_empty():
		return
	data_version = int(raw.get("data_version", DATA_VERSION))
	sanctuary_visited = bool(raw.get("sanctuary_visited", false))
	if raw.get("fosso", {}) is Dictionary:
		fosso = _merge_track(TerroTypes.Structure.FOSSO, raw.get("fosso", {}) as Dictionary)
	if raw.get("torre", {}) is Dictionary:
		torre = _merge_track(TerroTypes.Structure.TORRE, raw.get("torre", {}) as Dictionary)


func _merge_track(structure: TerroTypes.Structure, src: Dictionary) -> Dictionary:
	var dst: Dictionary = _make_empty_track(structure)
	dst["highest_floor"] = clampi(int(src.get("highest_floor", 0)), 0, TerroTypes.MAX_FLOOR)
	dst["current_floor"] = clampi(int(src.get("current_floor", 0)), 0, TerroTypes.MAX_FLOOR)
	dst["last_checkpoint"] = clampi(int(src.get("last_checkpoint", 1)), 1, TerroTypes.MAX_FLOOR)
	for dict_key: String in ["completed_floors", "defeated_bosses", "unlocked_regions", "claimed_rewards", "discovered_relics", "secrets_found"]:
		if src.get(dict_key, {}) is Dictionary:
			var merged: Dictionary = (dst[dict_key] as Dictionary).duplicate(true)
			for k: Variant in (src[dict_key] as Dictionary).keys():
				merged[str(k)] = (src[dict_key] as Dictionary)[k]
			dst[dict_key] = merged
	if src.get("active_expedition", {}) is Dictionary:
		dst["active_expedition"] = (src.get("active_expedition", {}) as Dictionary).duplicate(true)
	return dst
