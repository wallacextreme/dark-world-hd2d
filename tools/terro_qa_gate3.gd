extends SceneTree

var _failures: int = 0


func _assert(cond: bool, msg: String) -> void:
	if not cond:
		push_error("TERRO GATE 3 FAIL: " + msg)
		_failures += 1


func _init() -> void:
	print("=== TERRO QUALITY GATE 3 — DETERMINISTIC 3D PROCEDURAL GENERATOR STRESS TEST ===")
	_test_global_rng_isolation()
	_test_all_300_floors()
	_test_200_extra_seeds_and_variation()
	_test_forced_fallback_all_30_regions()

	if _failures == 0:
		print("TERRO GATE 3 PASSED WITH 0 ERRORS.")
	else:
		print("TERRO GATE 3 FAILED WITH %d ERRORS." % _failures)
	quit(_failures)


func _verify_floor_invariants(f: TerroFloorData, label: String) -> void:
	var val: Dictionary = f.validate_graph()
	_assert(bool(val.get("ok", false)), "%s failed validate_graph: %s" % [label, str(val.get("errors", []))])
	_assert(int(val.get("reachable_rooms", 0)) == int(val.get("total_rooms", -1)), "%s unreachable rooms present" % label)

	if not TerroTypes.is_boss_floor(f.floor_num) and not f.used_fallback:
		_assert(f.rooms.size() >= 5 and f.rooms.size() <= 9, "%s room count=%d outside 5..9" % [label, f.rooms.size()])

	if TerroTypes.is_boss_floor(f.floor_num):
		var boss_room: Dictionary = f.get_room("r_boss")
		_assert(not boss_room.is_empty() and int(boss_room.get("kind", -1)) == TerroTypes.RoomKind.BOSS_CHAMBER, "%s missing BOSS_CHAMBER" % label)

	# Verify exact geometric grid consistency & symmetric connectors on all edges
	var room_by_id: Dictionary = {}
	var expected_conn: Dictionary = {}
	for r: Dictionary in f.rooms:
		var rid: String = str(r["id"])
		room_by_id[rid] = r
		expected_conn[rid] = {}

	for e: Dictionary in f.edges:
		var a: String = str(e["from"])
		var b: String = str(e["to"])
		var d: int = int(e["dir"])
		var opp: int = int(TerroTypes.opposite_dir(d as TerroTypes.Direction))
		var pa: Vector2i = (room_by_id[a] as Dictionary)["grid_pos"] as Vector2i
		var pb: Vector2i = (room_by_id[b] as Dictionary)["grid_pos"] as Vector2i
		var expected_pb: Vector2i = pa + TerroTypes.dir_to_grid_delta(d as TerroTypes.Direction)
		_assert(pb == expected_pb, "%s edge %s->%s dir=%d grid mismatch %s != %s" % [label, a, b, d, str(pb), str(expected_pb)])
		(expected_conn[a] as Dictionary)[d] = true
		(expected_conn[b] as Dictionary)[opp] = true

	for r: Dictionary in f.rooms:
		var rid: String = str(r["id"])
		var actual_c: Array = r.get("connectors", []) as Array
		var exp_dict: Dictionary = expected_conn[rid] as Dictionary
		_assert(actual_c.size() == exp_dict.size() and actual_c.size() >= 1, "%s room %s connector count mismatch" % [label, rid])
		for cd: Variant in actual_c:
			_assert(exp_dict.has(int(cd)), "%s room %s orphan connector %d" % [label, rid, int(cd)])


func _test_global_rng_isolation() -> void:
	seed(778899)
	var r0: int = randi()
	seed(778899)
	var _f: TerroFloorData = TerroGenerator.generate_floor(TerroTypes.Structure.FOSSO, 4, 102030, "iso_exp")
	var r1: int = randi()
	_assert(r0 == r1, "TerroGenerator touched global RNG!")
	print("[OK] Global RNG untouched during procedural generation.")


func _test_all_300_floors() -> void:
	var t0: int = Time.get_ticks_usec()
	var count: int = 0
	var fallback_count: int = 0
	for st: TerroTypes.Structure in [TerroTypes.Structure.FOSSO, TerroTypes.Structure.TORRE]:
		for fl: int in range(TerroTypes.MIN_FLOOR, TerroTypes.MAX_FLOOR + 1):
			var f1: TerroFloorData = TerroGenerator.generate_floor(st, fl, 20261201, "full_300")
			_verify_floor_invariants(f1, "%s_%03d" % [TerroTypes.structure_to_id(st), fl])
			if f1.used_fallback:
				fallback_count += 1
			count += 1
			if fl % 15 == 1:
				var f2: TerroFloorData = TerroGenerator.generate_floor(st, fl, 20261201, "full_300")
				_assert(JSON.stringify(f1.to_dict()) == JSON.stringify(f2.to_dict()), "Determinism failed on floor %d" % fl)
	var dt_ms: float = float(Time.get_ticks_usec() - t0) / 1000.0
	print("[OK] Generated & validated all %d/300 floors in %.2f ms (avg %.3f ms/floor, fallbacks=%d)." % [
		count, dt_ms, dt_ms / float(maxi(1, count)), fallback_count
	])


func _test_200_extra_seeds_and_variation() -> void:
	var unique_layouts: Dictionary = {}
	var t0: int = Time.get_ticks_usec()
	for idx: int in range(200):
		var st: TerroTypes.Structure = TerroTypes.Structure.FOSSO if (idx % 2 == 0) else TerroTypes.Structure.TORRE
		var fl: int = ((idx * 7) % 149) + 1
		if fl % 10 == 0:
			fl += 1
		var mseed: int = 100000 + idx * 977
		var f: TerroFloorData = TerroGenerator.generate_floor(st, fl, mseed, "stress_%d" % idx)
		_verify_floor_invariants(f, "extra_%d" % idx)
		if idx < 40:
			var sig_f: TerroFloorData = TerroGenerator.generate_floor(TerroTypes.Structure.FOSSO, 3, 500000 + idx, "var_check")
			var sig_parts: Array[String] = []
			for r: Dictionary in sig_f.rooms:
				sig_parts.append("%d:%s" % [int(r["kind"]), str(r["grid_pos"])])
			unique_layouts["|".join(sig_parts)] = true
	var dt_ms: float = float(Time.get_ticks_usec() - t0) / 1000.0
	_assert(unique_layouts.size() >= 10, "Different seeds produced insufficient layout variety (%d unique)" % unique_layouts.size())
	print("[OK] 200 extra seeds validated in %.2f ms (%d distinct Fosso-3 layouts across 40 seeds)." % [dt_ms, unique_layouts.size()])


func _test_forced_fallback_all_30_regions() -> void:
	var checked: int = 0
	for st: TerroTypes.Structure in [TerroTypes.Structure.FOSSO, TerroTypes.Structure.TORRE]:
		for reg_idx: int in range(1, 16):
			var floor_num: int = (reg_idx - 1) * 10 + (10 if reg_idx % 2 == 0 else 5)
			var fb: TerroFloorData = TerroGenerator.generate_floor(st, floor_num, 11111, "fb_test", true)
			_assert(fb.used_fallback, "Expected used_fallback=true")
			_verify_floor_invariants(fb, "fallback_%s_r%02d" % [TerroTypes.structure_to_id(st), reg_idx])
			checked += 1
	print("[OK] Forced fallback layouts verified across all %d/30 regions." % checked)
