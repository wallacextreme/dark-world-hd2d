class_name TerroFloorData
extends Resource

@export var floor_id: String = ""
@export var structure: TerroTypes.Structure = TerroTypes.Structure.FOSSO
@export var region_id: String = ""
@export var region_index: int = 1
@export var floor_num: int = 1
@export var local_floor: int = 1
@export var expedition_id: String = ""
@export var master_seed: int = 1
@export var floor_seed: int = 1
@export var generation_attempt: int = 0
@export var used_fallback: bool = false

@export var entrance_room_id: String = ""
@export var exit_room_id: String = ""
@export var main_path_room_ids: Array[String] = []

@export var rooms: Array[Dictionary] = []
@export var edges: Array[Dictionary] = []
@export var primary_objective: Dictionary = {}
@export var secondary_objectives: Array[Dictionary] = []
@export var events: Array[Dictionary] = []
@export var chests: Array[Dictionary] = []
@export var encounters: Array[Dictionary] = []
@export var hazards: Array[Dictionary] = []
@export var blessings: Array[Dictionary] = []


func get_room(room_id: String) -> Dictionary:
	for r: Dictionary in rooms:
		if str(r.get("id", "")) == room_id:
			return r
	return {}


func has_room(room_id: String) -> bool:
	return not get_room(room_id).is_empty()


func validate_graph() -> Dictionary:
	var errors: Array[String] = []
	if floor_id.is_empty():
		errors.append("floor_id is empty")
	if not TerroTypes.is_valid_floor(floor_num):
		errors.append("invalid floor_num=%d" % floor_num)
	if rooms.is_empty():
		errors.append("rooms list is empty")
		return {"ok": false, "errors": errors, "reachable_rooms": 0, "total_rooms": 0}

	var room_map: Dictionary = {}
	var grid_map: Dictionary = {}
	for r: Dictionary in rooms:
		var rid: String = str(r.get("id", ""))
		if rid.is_empty():
			errors.append("room with empty id")
			continue
		if room_map.has(rid):
			errors.append("duplicate room id '%s'" % rid)
			continue
		room_map[rid] = r
		var gp: Variant = r.get("grid_pos", Vector2i.ZERO)
		var g_key: String = "%d,%d" % [int(gp.x), int(gp.y)] if gp is Vector2i else str(gp)
		if grid_map.has(g_key):
			errors.append("duplicate grid_pos %s between '%s' and '%s'" % [g_key, str(grid_map[g_key]), rid])
		else:
			grid_map[g_key] = rid

	if entrance_room_id.is_empty() or not room_map.has(entrance_room_id):
		errors.append("invalid entrance_room_id '%s'" % entrance_room_id)
	if exit_room_id.is_empty() or not room_map.has(exit_room_id):
		errors.append("invalid exit_room_id '%s'" % exit_room_id)

	var adj: Dictionary = {}
	for rid: String in room_map.keys():
		adj[rid] = []
	for e: Dictionary in edges:
		var a: String = str(e.get("from", ""))
		var b: String = str(e.get("to", ""))
		if not room_map.has(a) or not room_map.has(b):
			errors.append("edge references missing room '%s' -> '%s'" % [a, b])
			continue
		var locked: bool = bool(e.get("locked", false))
		var key_id: String = str(e.get("key_id", ""))
		if locked and key_id.is_empty():
			errors.append("locked edge '%s'->'%s' has empty key_id" % [a, b])
		(adj[a] as Array).append({"to": b, "locked": locked, "key_id": key_id})
		if not bool(e.get("one_way", false)):
			(adj[b] as Array).append({"to": a, "locked": locked, "key_id": key_id})

	# BFS respecting keys: collect keys in reachable rooms, re-expand until fixed point.
	var visited: Dictionary = {}
	var held_keys: Dictionary = {}
	if room_map.has(entrance_room_id):
		visited[entrance_room_id] = true
		var progressed: bool = true
		while progressed:
			progressed = false
			var queue: Array[String] = []
			for vr: String in visited.keys():
				queue.append(vr)
				var rdata: Dictionary = room_map[vr] as Dictionary
				for k_var: Variant in (rdata.get("unlock_keys", []) as Array):
					var ks: String = str(k_var)
					if not ks.is_empty() and not held_keys.has(ks):
						held_keys[ks] = true
						progressed = true
			var q_idx: int = 0
			while q_idx < queue.size():
				var cur: String = queue[q_idx]
				q_idx += 1
				for nb: Dictionary in (adj.get(cur, []) as Array):
					var nxt: String = str(nb["to"])
					if visited.has(nxt):
						continue
					var is_locked: bool = bool(nb["locked"])
					var req_key: String = str(nb["key_id"])
					if is_locked and not held_keys.has(req_key):
						continue
					visited[nxt] = true
					queue.append(nxt)
					progressed = true
					var nrdata: Dictionary = room_map[nxt] as Dictionary
					for k_var: Variant in (nrdata.get("unlock_keys", []) as Array):
						var ks: String = str(k_var)
						if not ks.is_empty() and not held_keys.has(ks):
							held_keys[ks] = true

	if room_map.has(exit_room_id) and not visited.has(exit_room_id):
		errors.append("exit_room_id '%s' is not reachable from entrance '%s'" % [exit_room_id, entrance_room_id])

	if not main_path_room_ids.is_empty():
		if main_path_room_ids[0] != entrance_room_id:
			errors.append("main_path_room_ids must begin at entrance")
		if main_path_room_ids[main_path_room_ids.size() - 1] != exit_room_id:
			errors.append("main_path_room_ids must end at exit")
		for mrid: String in main_path_room_ids:
			if not visited.has(mrid):
				errors.append("main_path room '%s' is unreachable" % mrid)

	var pri_room: String = str(primary_objective.get("target_room_id", ""))
	if not pri_room.is_empty() and not visited.has(pri_room):
		errors.append("primary objective room '%s' is unreachable" % pri_room)
	for tr_var: Variant in (primary_objective.get("target_room_ids", []) as Array):
		var tr: String = str(tr_var)
		if not visited.has(tr):
			errors.append("primary objective room '%s' is unreachable" % tr)

	for ch: Dictionary in chests:
		var crid: String = str(ch.get("room_id", ""))
		if crid.is_empty() or not room_map.has(crid):
			errors.append("chest '%s' references missing room '%s'" % [str(ch.get("id", "")), crid])
		elif not bool(ch.get("is_secret", false)) and not visited.has(crid):
			errors.append("non-secret chest '%s' in unreachable room '%s'" % [str(ch.get("id", "")), crid])

	return {
		"ok": errors.is_empty(),
		"errors": errors,
		"reachable_rooms": visited.size(),
		"total_rooms": room_map.size(),
	}


func to_dict() -> Dictionary:
	var rooms_out: Array[Dictionary] = []
	for r: Dictionary in rooms:
		var rc: Dictionary = r.duplicate(true)
		var gp: Variant = rc.get("grid_pos", Vector2i.ZERO)
		if gp is Vector2i:
			var v: Vector2i = gp as Vector2i
			rc["grid_pos"] = [v.x, v.y]
		rooms_out.append(rc)
	return {
		"floor_id": floor_id,
		"structure": int(structure),
		"region_id": region_id,
		"region_index": region_index,
		"floor_num": floor_num,
		"local_floor": local_floor,
		"expedition_id": expedition_id,
		"master_seed": master_seed,
		"floor_seed": floor_seed,
		"generation_attempt": generation_attempt,
		"used_fallback": used_fallback,
		"entrance_room_id": entrance_room_id,
		"exit_room_id": exit_room_id,
		"main_path_room_ids": main_path_room_ids.duplicate(),
		"rooms": rooms_out,
		"edges": edges.duplicate(true),
		"primary_objective": primary_objective.duplicate(true),
		"secondary_objectives": secondary_objectives.duplicate(true),
		"events": events.duplicate(true),
		"chests": chests.duplicate(true),
		"encounters": encounters.duplicate(true),
		"hazards": hazards.duplicate(true),
		"blessings": blessings.duplicate(true),
	}


static func from_dict(d: Dictionary) -> TerroFloorData:
	var f: TerroFloorData = TerroFloorData.new()
	f.floor_id = str(d.get("floor_id", ""))
	f.structure = int(d.get("structure", 0)) as TerroTypes.Structure
	f.region_id = str(d.get("region_id", ""))
	f.region_index = int(d.get("region_index", 1))
	f.floor_num = int(d.get("floor_num", 1))
	f.local_floor = int(d.get("local_floor", 1))
	f.expedition_id = str(d.get("expedition_id", ""))
	f.master_seed = int(d.get("master_seed", 1))
	f.floor_seed = int(d.get("floor_seed", 1))
	f.generation_attempt = int(d.get("generation_attempt", 0))
	f.used_fallback = bool(d.get("used_fallback", false))
	f.entrance_room_id = str(d.get("entrance_room_id", ""))
	f.exit_room_id = str(d.get("exit_room_id", ""))
	for mp: Variant in (d.get("main_path_room_ids", []) as Array):
		f.main_path_room_ids.append(str(mp))
	for r_var: Variant in (d.get("rooms", []) as Array):
		if r_var is Dictionary:
			var r: Dictionary = (r_var as Dictionary).duplicate(true)
			var gp: Variant = r.get("grid_pos", [0, 0])
			if gp is Array and (gp as Array).size() >= 2:
				var ga: Array = gp as Array
				r["grid_pos"] = Vector2i(int(ga[0]), int(ga[1]))
			f.rooms.append(r)
	for arr_name: String in ["edges", "secondary_objectives", "events", "chests", "encounters", "hazards", "blessings"]:
		var dst: Array[Dictionary] = f.get(arr_name) as Array[Dictionary]
		for item: Variant in (d.get(arr_name, []) as Array):
			if item is Dictionary:
				dst.append((item as Dictionary).duplicate(true))
	if d.get("primary_objective", {}) is Dictionary:
		f.primary_objective = (d.get("primary_objective", {}) as Dictionary).duplicate(true)
	return f
