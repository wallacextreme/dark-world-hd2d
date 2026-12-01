class_name TerroGenerator
extends RefCounted

const MAX_ATTEMPTS: int = 8
const DIRS: Array[int] = [
	TerroTypes.Direction.NORTH,
	TerroTypes.Direction.EAST,
	TerroTypes.Direction.SOUTH,
	TerroTypes.Direction.WEST,
]


static func generate_floor(
	structure: TerroTypes.Structure,
	floor_num: int,
	master_seed: int,
	expedition_id: String,
	force_fallback: bool = false
) -> TerroFloorData:
	var clamped_floor: int = clampi(floor_num, TerroTypes.MIN_FLOOR, TerroTypes.MAX_FLOOR)
	var region: TerroRegionData = TerroCatalog.get_region_for_floor(structure, clamped_floor)

	if force_fallback:
		var fb: TerroFloorData = _build_fallback_floor(structure, clamped_floor, region, master_seed, expedition_id, 0)
		return fb

	for attempt: int in range(MAX_ATTEMPTS):
		var floor_seed: int = TerroSeed.derive_floor_seed(
			master_seed, expedition_id, structure, region.region_index, clamped_floor, attempt
		)
		var rng: RandomNumberGenerator = TerroSeed.create_rng(floor_seed)
		var candidate: TerroFloorData = null
		if TerroTypes.is_boss_floor(clamped_floor):
			candidate = _try_build_boss_floor(structure, clamped_floor, region, master_seed, expedition_id, floor_seed, attempt, rng)
		else:
			candidate = _try_build_standard_floor(structure, clamped_floor, region, master_seed, expedition_id, floor_seed, attempt, rng)

		if candidate != null:
			_compute_room_connectors(candidate)
			var val: Dictionary = candidate.validate_graph()
			if bool(val.get("ok", false)):
				return candidate

	return _build_fallback_floor(structure, clamped_floor, region, master_seed, expedition_id, MAX_ATTEMPTS)


static func _init_floor_shell(
	structure: TerroTypes.Structure,
	floor_num: int,
	region: TerroRegionData,
	master_seed: int,
	expedition_id: String,
	floor_seed: int,
	attempt: int,
	is_fb: bool
) -> TerroFloorData:
	var f: TerroFloorData = TerroFloorData.new()
	f.floor_id = TerroTypes.make_floor_id(structure, floor_num)
	f.structure = structure
	f.region_id = region.id
	f.region_index = region.region_index
	f.floor_num = floor_num
	f.local_floor = TerroTypes.floor_to_local_index(floor_num)
	f.expedition_id = expedition_id
	f.master_seed = master_seed
	f.floor_seed = floor_seed
	f.generation_attempt = attempt
	f.used_fallback = is_fb
	return f


static func _make_room_dict(rid: String, kind: int, pos: Vector2i, on_main: bool) -> Dictionary:
	return {
		"id": rid,
		"kind": kind,
		"grid_pos": pos,
		"on_main_path": on_main,
		"connectors": [],
		"unlock_keys": [],
		"props_seed": pos.x * 73 + pos.y * 139,
	}


static func _try_build_standard_floor(
	structure: TerroTypes.Structure,
	floor_num: int,
	region: TerroRegionData,
	master_seed: int,
	expedition_id: String,
	floor_seed: int,
	attempt: int,
	rng: RandomNumberGenerator
) -> TerroFloorData:
	var f: TerroFloorData = _init_floor_shell(structure, floor_num, region, master_seed, expedition_id, floor_seed, attempt, false)
	var occupied: Dictionary = {}  # grid_key -> room_id
	var rooms: Array[Dictionary] = []
	var edges: Array[Dictionary] = []

	var main_len: int = rng.randi_range(4, 5)  # Total main path nodes including entrance & exit
	var cur_pos: Vector2i = Vector2i.ZERO
	var ent_id: String = "r_0"
	rooms.append(_make_room_dict(ent_id, TerroTypes.RoomKind.ENTRANCE, cur_pos, true))
	occupied[_gkey(cur_pos)] = ent_id
	f.entrance_room_id = ent_id
	f.main_path_room_ids.append(ent_id)

	var middle_choices: Array[int] = [
		TerroTypes.RoomKind.CORRIDOR_STRAIGHT,
		TerroTypes.RoomKind.SMALL,
		TerroTypes.RoomKind.MEDIUM,
		TerroTypes.RoomKind.INTERSECTION,
		TerroTypes.RoomKind.LARGE,
	]
	if floor_num % 5 == 0:
		middle_choices.append(TerroTypes.RoomKind.REST)

	var prev_id: String = ent_id
	for step: int in range(1, main_len):
		var free_dirs: Array[int] = []
		for d: int in DIRS:
			var np: Vector2i = cur_pos + TerroTypes.dir_to_grid_delta(d as TerroTypes.Direction)
			if not occupied.has(_gkey(np)):
				# Gently bias northward (negative Y) for readable forward cadence
				free_dirs.append(d)
				if d == TerroTypes.Direction.NORTH:
					free_dirs.append(d)
		if free_dirs.is_empty():
			return null

		var chosen_d: int = free_dirs[rng.randi_range(0, free_dirs.size() - 1)]
		var next_pos: Vector2i = cur_pos + TerroTypes.dir_to_grid_delta(chosen_d as TerroTypes.Direction)
		var rid: String = "r_%d" % rooms.size()
		var is_last: bool = (step == main_len - 1)
		var kind: int = TerroTypes.RoomKind.EXIT if is_last else (
			TerroTypes.RoomKind.REST if (step == 1 and floor_num % 5 == 0) else middle_choices[rng.randi_range(0, middle_choices.size() - 1)]
		)
		var rdict: Dictionary = _make_room_dict(rid, kind, next_pos, true)
		rooms.append(rdict)
		occupied[_gkey(next_pos)] = rid
		edges.append({"from": prev_id, "to": rid, "dir": chosen_d, "locked": false, "key_id": "", "one_way": false})
		f.main_path_room_ids.append(rid)
		if is_last:
			f.exit_room_id = rid
		prev_id = rid
		cur_pos = next_pos

	# Pick primary objective & optional compatible secondary objective
	var obj_pool: Array[int] = region.possible_objectives if not region.possible_objectives.is_empty() else [TerroTypes.ObjectiveKind.EXPLORATION]
	var pri_kind: int = obj_pool[rng.randi_range(0, obj_pool.size() - 1)]
	var sec_pool: Array[int] = TerroCatalog.get_compatible_secondary_objectives(pri_kind as TerroTypes.ObjectiveKind, false)
	var has_sec: bool = (not sec_pool.is_empty()) and (rng.randf() < 0.72)
	var sec_kind: int = sec_pool[rng.randi_range(0, sec_pool.size() - 1)] if has_sec else -1

	# Add 2..4 side branches (budget 5..9 rooms total)
	var desired_total: int = clampi(rng.randi_range(5, 9), rooms.size() + 1, 9)
	var branch_kinds: Array[int] = []
	if pri_kind == TerroTypes.ObjectiveKind.MECHANISMS or pri_kind == TerroTypes.ObjectiveKind.PUZZLE or sec_kind == TerroTypes.ObjectiveKind.MECHANISMS:
		branch_kinds.append(TerroTypes.RoomKind.MECHANISM)
	branch_kinds.append(TerroTypes.RoomKind.TREASURE)
	if rng.randf() < 0.55:
		branch_kinds.append(TerroTypes.RoomKind.SECRET)
	if rng.randf() < 0.65:
		branch_kinds.append(TerroTypes.RoomKind.HAZARD)

	var anchor_indices: Array[int] = []
	for i: int in range(rooms.size() - 1):  # Do NOT branch from EXIT room
		anchor_indices.append(i)

	var mech_room_id: String = ""
	var treasure_room_ids: Array[String] = []
	var secret_room_ids: Array[String] = []
	var hazard_room_ids: Array[String] = []

	var bk_idx: int = 0
	var guard: int = 0
	while rooms.size() < desired_total and guard < 24:
		guard += 1
		var anc_idx: int = anchor_indices[rng.randi_range(0, anchor_indices.size() - 1)]
		var anc: Dictionary = rooms[anc_idx]
		var anc_pos: Vector2i = anc["grid_pos"] as Vector2i
		var avail_dirs: Array[int] = []
		for d: int in DIRS:
			var np: Vector2i = anc_pos + TerroTypes.dir_to_grid_delta(d as TerroTypes.Direction)
			if not occupied.has(_gkey(np)):
				avail_dirs.append(d)
		if avail_dirs.is_empty():
			continue
		var bd: int = avail_dirs[rng.randi_range(0, avail_dirs.size() - 1)]
		var bpos: Vector2i = anc_pos + TerroTypes.dir_to_grid_delta(bd as TerroTypes.Direction)
		var bkind: int = branch_kinds[bk_idx] if bk_idx < branch_kinds.size() else [
			TerroTypes.RoomKind.SMALL, TerroTypes.RoomKind.MEDIUM, TerroTypes.RoomKind.TREASURE
		][rng.randi_range(0, 2)]
		bk_idx += 1

		var brid: String = "r_%d" % rooms.size()
		var br: Dictionary = _make_room_dict(brid, bkind, bpos, false)
		rooms.append(br)
		occupied[_gkey(bpos)] = brid
		edges.append({"from": str(anc["id"]), "to": brid, "dir": bd, "locked": false, "key_id": "", "one_way": false})
		anchor_indices.append(rooms.size() - 1)

		if bkind == TerroTypes.RoomKind.MECHANISM and mech_room_id.is_empty():
			mech_room_id = brid
		elif bkind == TerroTypes.RoomKind.TREASURE:
			treasure_room_ids.append(brid)
		elif bkind == TerroTypes.RoomKind.SECRET:
			secret_room_ids.append(brid)
		elif bkind == TerroTypes.RoomKind.HAZARD:
			hazard_room_ids.append(brid)

	# Add up to 1 extra loop edge for alternative exploration route (never involving EXIT)
	for i: int in range(rooms.size()):
		var ra: Dictionary = rooms[i]
		if str(ra["id"]) == f.exit_room_id:
			continue
		var pa: Vector2i = ra["grid_pos"] as Vector2i
		var added_loop: bool = false
		for d: int in DIRS:
			var pb: Vector2i = pa + TerroTypes.dir_to_grid_delta(d as TerroTypes.Direction)
			var k: String = _gkey(pb)
			if occupied.has(k):
				var bid: String = str(occupied[k])
				if bid != f.exit_room_id and not _has_edge_between(edges, str(ra["id"]), bid):
					edges.append({"from": str(ra["id"]), "to": bid, "dir": d, "locked": false, "key_id": "", "one_way": false})
					added_loop = true
					break
		if added_loop:
			break

	# If mechanism room exists and objective uses mechanisms/puzzle, lock EXIT edge with mechanism key
	if not mech_room_id.is_empty() and (pri_kind == TerroTypes.ObjectiveKind.MECHANISMS or pri_kind == TerroTypes.ObjectiveKind.PUZZLE):
		for e_idx: int in range(edges.size()):
			var e: Dictionary = edges[e_idx]
			if str(e["to"]) == f.exit_room_id:
				e["locked"] = true
				e["key_id"] = "terro_seal_key"
				edges[e_idx] = e
				for r_idx: int in range(rooms.size()):
					if str(rooms[r_idx]["id"]) == mech_room_id:
						(rooms[r_idx]["unlock_keys"] as Array).append("terro_seal_key")
						break
				break

	f.rooms = rooms
	f.edges = edges

	var obj_target_room: String = mech_room_id if not mech_room_id.is_empty() else (
		treasure_room_ids[0] if (pri_kind == TerroTypes.ObjectiveKind.TREASURE and not treasure_room_ids.is_empty()) else f.exit_room_id
	)
	f.primary_objective = {
		"id": "obj_pri_%s" % f.floor_id,
		"kind": pri_kind,
		"title": TerroTypes.objective_display_name(pri_kind as TerroTypes.ObjectiveKind),
		"target_room_id": obj_target_room,
		"completed": false,
	}
	if has_sec:
		var sec_room: String = treasure_room_ids[0] if not treasure_room_ids.is_empty() else f.main_path_room_ids[mini(2, f.main_path_room_ids.size() - 1)]
		f.secondary_objectives.append({
			"id": "obj_sec_%s" % f.floor_id,
			"kind": sec_kind,
			"title": TerroTypes.objective_display_name(sec_kind as TerroTypes.ObjectiveKind),
			"target_room_id": sec_room,
			"optional": true,
			"completed": false,
		})

	# Populate chests, events, encounters, hazards, blessings
	for c_i: int in range(treasure_room_ids.size()):
		f.chests.append({
			"id": "%s_ch_%d" % [f.floor_id, c_i],
			"room_id": treasure_room_ids[c_i],
			"is_secret": false,
			"tier": "rare" if floor_num % 5 == 0 else "standard",
		})
	for s_i: int in range(secret_room_ids.size()):
		f.chests.append({
			"id": "%s_sec_ch_%d" % [f.floor_id, s_i],
			"room_id": secret_room_ids[s_i],
			"is_secret": true,
			"tier": "relic",
		})

	var ev_pool: Array[int] = region.possible_events if not region.possible_events.is_empty() else [TerroTypes.EventKind.MYSTERIOUS_CRYSTAL]
	var ev_room: String = f.main_path_room_ids[mini(1, f.main_path_room_ids.size() - 1)]
	var ev_kind: int = TerroTypes.EventKind.BLESSING_ALTAR if (structure == TerroTypes.Structure.TORRE and floor_num % 5 == 0) else ev_pool[rng.randi_range(0, ev_pool.size() - 1)]
	f.events.append({
		"id": "%s_ev_0" % f.floor_id,
		"kind": ev_kind,
		"room_id": ev_room,
		"resolved": false,
	})
	if structure == TerroTypes.Structure.TORRE and (ev_kind == TerroTypes.EventKind.BLESSING_ALTAR or floor_num % 5 == 0):
		var btag: String = region.celestial_blessing_tags[0] if not region.celestial_blessing_tags.is_empty() else "Ressonância Celeste"
		f.blessings.append({
			"id": "%s_blessing" % f.floor_id,
			"room_id": ev_room,
			"label": btag,
		})

	var enc_count: int = 0
	for rdict: Dictionary in rooms:
		var rk: int = int(rdict["kind"])
		if rk in [TerroTypes.RoomKind.ENTRANCE, TerroTypes.RoomKind.EXIT, TerroTypes.RoomKind.REST, TerroTypes.RoomKind.SECRET]:
			continue
		if enc_count >= 3:
			break
		if rng.randf() < 0.60 or enc_count == 0:
			var e_id: String = region.enemy_pool_ids[rng.randi_range(0, region.enemy_pool_ids.size() - 1)] if not region.enemy_pool_ids.is_empty() else "soldado_imperial"
			f.encounters.append({
				"id": "%s_enc_%d" % [f.floor_id, enc_count],
				"room_id": str(rdict["id"]),
				"enemy_ids": [e_id],
				"optional": true,
				"defeated": false,
			})
			enc_count += 1

	for h_rid: String in hazard_room_ids:
		var htag: String = region.hazard_tags[0] if not region.hazard_tags.is_empty() else "rock_hazard"
		f.hazards.append({"room_id": h_rid, "tag": htag})

	return f


static func _try_build_boss_floor(
	structure: TerroTypes.Structure,
	floor_num: int,
	region: TerroRegionData,
	master_seed: int,
	expedition_id: String,
	floor_seed: int,
	attempt: int,
	rng: RandomNumberGenerator
) -> TerroFloorData:
	var f: TerroFloorData = _init_floor_shell(structure, floor_num, region, master_seed, expedition_id, floor_seed, attempt, false)
	var side_dir: int = TerroTypes.Direction.EAST if rng.randf() < 0.5 else TerroTypes.Direction.WEST
	var side_delta: Vector2i = TerroTypes.dir_to_grid_delta(side_dir as TerroTypes.Direction)

	f.rooms = [
		_make_room_dict("r_0", TerroTypes.RoomKind.ENTRANCE, Vector2i(0, 0), true),
		_make_room_dict("r_1", TerroTypes.RoomKind.REST, Vector2i(0, -1), true),
		_make_room_dict("r_2", TerroTypes.RoomKind.INTERSECTION, Vector2i(0, -2), true),
		_make_room_dict("r_side", TerroTypes.RoomKind.TREASURE, Vector2i(0, -2) + side_delta, false),
		_make_room_dict("r_boss", TerroTypes.RoomKind.BOSS_CHAMBER, Vector2i(0, -3), true),
		_make_room_dict("r_exit", TerroTypes.RoomKind.EXIT, Vector2i(0, -4), true),
	]
	(f.rooms[4]["unlock_keys"] as Array).append("boss_seal_key")
	f.edges = [
		{"from": "r_0", "to": "r_1", "dir": TerroTypes.Direction.NORTH, "locked": false, "key_id": "", "one_way": false},
		{"from": "r_1", "to": "r_2", "dir": TerroTypes.Direction.NORTH, "locked": false, "key_id": "", "one_way": false},
		{"from": "r_2", "to": "r_side", "dir": side_dir, "locked": false, "key_id": "", "one_way": false},
		{"from": "r_2", "to": "r_boss", "dir": TerroTypes.Direction.NORTH, "locked": false, "key_id": "", "one_way": false},
		{"from": "r_boss", "to": "r_exit", "dir": TerroTypes.Direction.NORTH, "locked": true, "key_id": "boss_seal_key", "one_way": false},
	]
	f.entrance_room_id = "r_0"
	f.exit_room_id = "r_exit"
	f.main_path_room_ids = ["r_0", "r_1", "r_2", "r_boss", "r_exit"]
	f.primary_objective = {
		"id": "obj_boss_%s" % region.boss_id,
		"kind": TerroTypes.ObjectiveKind.REGIONAL_BOSS,
		"title": "Derrotar Guardião: %s" % region.boss_name,
		"target_room_id": "r_boss",
		"boss_id": region.boss_id,
		"completed": false,
	}
	f.chests.append({
		"id": "%s_boss_prep_ch" % f.floor_id,
		"room_id": "r_side",
		"is_secret": false,
		"tier": "boss_prep",
	})
	f.encounters.append({
		"id": "%s_boss_enc" % f.floor_id,
		"room_id": "r_boss",
		"enemy_ids": [region.boss_id],
		"is_boss": true,
		"optional": false,
		"defeated": false,
	})
	if structure == TerroTypes.Structure.TORRE and not region.celestial_blessing_tags.is_empty():
		f.blessings.append({
			"id": "%s_boss_blessing" % f.floor_id,
			"room_id": "r_1",
			"label": region.celestial_blessing_tags[0],
		})
	return f


static func _build_fallback_floor(
	structure: TerroTypes.Structure,
	floor_num: int,
	region: TerroRegionData,
	master_seed: int,
	expedition_id: String,
	attempt: int
) -> TerroFloorData:
	var floor_seed: int = TerroSeed.derive_floor_seed(
		master_seed, expedition_id, structure, region.region_index, floor_num, attempt
	)
	var f: TerroFloorData = _init_floor_shell(structure, floor_num, region, master_seed, expedition_id, floor_seed, attempt, true)
	var is_boss: bool = TerroTypes.is_boss_floor(floor_num)
	var fb_chamber_id: String = "r_boss" if is_boss else "r_2"
	f.rooms = [
		_make_room_dict("r_0", TerroTypes.RoomKind.ENTRANCE, Vector2i(0, 0), true),
		_make_room_dict("r_1", TerroTypes.RoomKind.REST if is_boss else TerroTypes.RoomKind.MEDIUM, Vector2i(0, -1), true),
		_make_room_dict("r_treasure", TerroTypes.RoomKind.TREASURE, Vector2i(1, -1), false),
		_make_room_dict(fb_chamber_id, TerroTypes.RoomKind.BOSS_CHAMBER if is_boss else TerroTypes.RoomKind.LARGE, Vector2i(0, -2), true),
		_make_room_dict("r_exit", TerroTypes.RoomKind.EXIT, Vector2i(0, -3), true),
	]
	if is_boss:
		(f.rooms[3]["unlock_keys"] as Array).append("boss_seal_key")
	f.edges = [
		{"from": "r_0", "to": "r_1", "dir": TerroTypes.Direction.NORTH, "locked": false, "key_id": "", "one_way": false},
		{"from": "r_1", "to": "r_treasure", "dir": TerroTypes.Direction.EAST, "locked": false, "key_id": "", "one_way": false},
		{"from": "r_1", "to": fb_chamber_id, "dir": TerroTypes.Direction.NORTH, "locked": false, "key_id": "", "one_way": false},
		{"from": fb_chamber_id, "to": "r_exit", "dir": TerroTypes.Direction.NORTH, "locked": is_boss, "key_id": "boss_seal_key" if is_boss else "", "one_way": false},
	]
	f.entrance_room_id = "r_0"
	f.exit_room_id = "r_exit"
	f.main_path_room_ids = ["r_0", "r_1", fb_chamber_id, "r_exit"]
	f.primary_objective = {
		"id": "obj_fb_%s" % f.floor_id,
		"kind": TerroTypes.ObjectiveKind.REGIONAL_BOSS if is_boss else TerroTypes.ObjectiveKind.EXPLORATION,
		"title": ("Derrotar Guardião: %s" % region.boss_name) if is_boss else "Encontrar a Saída do Setor",
		"target_room_id": fb_chamber_id if is_boss else "r_exit",
		"completed": false,
	}
	f.chests.append({"id": "%s_fb_ch" % f.floor_id, "room_id": "r_treasure", "is_secret": false, "tier": "standard"})
	if is_boss:
		f.encounters.append({"id": "%s_fb_boss" % f.floor_id, "room_id": fb_chamber_id, "enemy_ids": [region.boss_id], "is_boss": true, "optional": false, "defeated": false})
	_compute_room_connectors(f)
	return f


static func _compute_room_connectors(f: TerroFloorData) -> void:
	var conn_map: Dictionary = {}
	for r: Dictionary in f.rooms:
		conn_map[str(r["id"])] = {}
	for e: Dictionary in f.edges:
		var a: String = str(e["from"])
		var b: String = str(e["to"])
		var d: int = int(e["dir"])
		var opp: int = int(TerroTypes.opposite_dir(d as TerroTypes.Direction))
		if conn_map.has(a):
			(conn_map[a] as Dictionary)[d] = true
		if conn_map.has(b):
			(conn_map[b] as Dictionary)[opp] = true
	for i: int in range(f.rooms.size()):
		var rid: String = str(f.rooms[i]["id"])
		var dirs_arr: Array[int] = []
		for dk: Variant in (conn_map[rid] as Dictionary).keys():
			dirs_arr.append(int(dk))
		dirs_arr.sort()
		f.rooms[i]["connectors"] = dirs_arr


static func _gkey(p: Vector2i) -> String:
	return "%d,%d" % [p.x, p.y]


static func _has_edge_between(edges: Array[Dictionary], a: String, b: String) -> bool:
	for e: Dictionary in edges:
		var ea: String = str(e["from"])
		var eb: String = str(e["to"])
		if (ea == a and eb == b) or (ea == b and eb == a):
			return true
	return false
