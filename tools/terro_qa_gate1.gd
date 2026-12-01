extends SceneTree

var _failures: int = 0


func _assert(cond: bool, msg: String) -> void:
	if not cond:
		push_error("TERRO GATE 1 FAIL: " + msg)
		_failures += 1


func _init() -> void:
	print("=== TERRO QUALITY GATE 1 — ARCHITECTURE & DATA CONTRACTS ===")
	_test_catalog_and_regions()
	_test_floor_ids_and_boundaries()
	_test_seed_determinism_and_isolation()
	_test_floor_graph_validation_and_serialization()
	_test_objective_compatibility()
	_test_progress_state_independence_and_persistence()

	if _failures == 0:
		print("TERRO GATE 1 PASSED WITH 0 ERRORS.")
	else:
		print("TERRO GATE 1 FAILED WITH %d ERRORS." % _failures)
	quit(_failures)


func _test_catalog_and_regions() -> void:
	var all_regions: Array[TerroRegionData] = TerroCatalog.get_all_regions()
	_assert(all_regions.size() == 30, "Expected 30 total regions, got %d" % all_regions.size())

	var fosso_regions: Array[TerroRegionData] = TerroCatalog.get_regions_for_structure(TerroTypes.Structure.FOSSO)
	var torre_regions: Array[TerroRegionData] = TerroCatalog.get_regions_for_structure(TerroTypes.Structure.TORRE)
	_assert(fosso_regions.size() == 15, "Expected 15 Fosso regions, got %d" % fosso_regions.size())
	_assert(torre_regions.size() == 15, "Expected 15 Torre regions, got %d" % torre_regions.size())

	var seen_rids: Dictionary = {}
	var seen_boss_ids: Dictionary = {}
	var fosso_kits: Dictionary = {}
	var torre_kits: Dictionary = {}

	for r: TerroRegionData in all_regions:
		var errs: Array[String] = r.validate()
		_assert(errs.is_empty(), "Region '%s' validation errors: %s" % [r.id, ", ".join(errs)])
		_assert(not seen_rids.has(r.id), "Duplicate region id: %s" % r.id)
		seen_rids[r.id] = true
		_assert(not seen_boss_ids.has(r.boss_id), "Duplicate boss id: %s" % r.boss_id)
		seen_boss_ids[r.boss_id] = true
		if r.structure == TerroTypes.Structure.FOSSO:
			fosso_kits[r.kit_id] = true
		else:
			torre_kits[r.kit_id] = true

	_assert(seen_boss_ids.size() == 30, "Expected 30 unique boss IDs")
	_assert(fosso_kits.size() == 5, "Expected 5 distinct Fosso modular kits, got %d" % fosso_kits.size())
	_assert(torre_kits.size() == 5, "Expected 5 distinct Torre modular kits, got %d" % torre_kits.size())

	var f1: TerroRegionData = TerroCatalog.get_region_for_floor(TerroTypes.Structure.FOSSO, 1)
	var f15: TerroRegionData = TerroCatalog.get_region_for_floor(TerroTypes.Structure.FOSSO, 150)
	var t1: TerroRegionData = TerroCatalog.get_region_for_floor(TerroTypes.Structure.TORRE, 1)
	var t15: TerroRegionData = TerroCatalog.get_region_for_floor(TerroTypes.Structure.TORRE, 150)
	_assert(f1 != null and f1.nome == "Cavernas do Limiar", "Fosso R1 mismatch")
	_assert(f15 != null and f15.nome == "Trono do Abismo" and f15.boss_is_supreme, "Fosso R15 mismatch")
	_assert(t1 != null and t1.nome == "Portão de Bronze", "Torre R1 mismatch")
	_assert(t15 != null and t15.nome == "Ápice Eterno" and t15.boss_is_supreme, "Torre R15 mismatch")
	print("[OK] 30 regions (15 Fosso + 15 Torre), 5+5 Blender kits, 30 unique bosses & 2 supreme bosses.")


func _test_floor_ids_and_boundaries() -> void:
	var all_ids: Array[String] = TerroCatalog.get_all_floor_ids()
	_assert(all_ids.size() == 300, "Expected 300 floor IDs, got %d" % all_ids.size())
	var uniq: Dictionary = {}
	for fid: String in all_ids:
		_assert(not uniq.has(fid), "Duplicate floor ID: %s" % fid)
		uniq[fid] = true
		var parsed: Dictionary = TerroTypes.parse_floor_id(fid)
		_assert(bool(parsed.get("valid", false)), "Failed to parse floor ID: %s" % fid)
		_assert(str(parsed.get("floor_id", "")) == fid, "Round-trip floor ID mismatch: %s" % fid)

	var boundaries: Array[int] = [1, 5, 10, 11, 50, 51, 100, 101, 140, 141, 150]
	for b: int in boundaries:
		var expected_r: int = floori(float(b - 1) / 10.0) + 1
		var expected_l: int = ((b - 1) % 10) + 1
		_assert(TerroTypes.floor_to_region_index(b) == expected_r, "Boundary region mismatch at floor %d" % b)
		_assert(TerroTypes.floor_to_local_index(b) == expected_l, "Boundary local mismatch at floor %d" % b)
		for s: TerroTypes.Structure in [TerroTypes.Structure.FOSSO, TerroTypes.Structure.TORRE]:
			var desc: Dictionary = TerroCatalog.get_floor_descriptor(s, b)
			_assert(int(desc["region_index"]) == expected_r, "Descriptor region mismatch at %s:%d" % [TerroTypes.structure_to_id(s), b])
			_assert(bool(desc["is_boss_floor"]) == (b % 10 == 0), "Boss flag mismatch at floor %d" % b)
			_assert(bool(desc["is_checkpoint_floor"]) == (b % 5 == 0), "Checkpoint flag mismatch at floor %d" % b)
			_assert(bool(desc["is_supreme_boss_floor"]) == (b == 150), "Supreme boss flag mismatch at floor %d" % b)
	print("[OK] 300 unique floor IDs + region/local/boss/checkpoint boundaries validated.")


func _test_seed_determinism_and_isolation() -> void:
	# Verify global RNG does not affect TerroSeed derivation.
	seed(123456)
	var before_global: int = randi()
	seed(123456)
	var s_a1: int = TerroSeed.derive_floor_seed(987654321, "exp_1", TerroTypes.Structure.FOSSO, 3, 27, 0)
	var after_global: int = randi()
	_assert(before_global == after_global, "TerroSeed touched global RNG state!")

	var s_a2: int = TerroSeed.derive_floor_seed(987654321, "exp_1", TerroTypes.Structure.FOSSO, 3, 27, 0)
	_assert(s_a1 == s_a2 and s_a1 > 0, "Seed derivation not deterministic")

	# Sample all 300 floors and verify distinct seeds across adjacent floors & structures.
	var seen_seeds: Dictionary = {}
	for s: TerroTypes.Structure in [TerroTypes.Structure.FOSSO, TerroTypes.Structure.TORRE]:
		for f: int in range(1, 151):
			var r_idx: int = TerroTypes.floor_to_region_index(f)
			var fs: int = TerroSeed.derive_floor_seed(55512345, "exp_master", s, r_idx, f, 0)
			var fs_repeat: int = TerroSeed.derive_floor_seed(55512345, "exp_master", s, r_idx, f, 0)
			_assert(fs == fs_repeat, "Seed mismatch on repeat for %d:%d" % [int(s), f])
			_assert(not seen_seeds.has(fs), "Seed collision across 300 floors at %d:%d" % [int(s), f])
			seen_seeds[fs] = true

			var rng1: RandomNumberGenerator = TerroSeed.create_rng(fs)
			var rng2: RandomNumberGenerator = TerroSeed.create_rng(fs_repeat)
			_assert(rng1.randi() == rng2.randi() and rng1.randi() == rng2.randi(), "RNG sequence mismatch")

	var diff_master: int = TerroSeed.derive_floor_seed(55512346, "exp_master", TerroTypes.Structure.FOSSO, 1, 1, 0)
	var diff_attempt: int = TerroSeed.derive_floor_seed(55512345, "exp_master", TerroTypes.Structure.FOSSO, 1, 1, 1)
	_assert(diff_master != int(seen_seeds.keys()[0]), "Different master seed produced identical floor seed")
	_assert(diff_attempt != int(seen_seeds.keys()[0]), "Different attempt produced identical floor seed")
	print("[OK] Seed derivation deterministic, isolated, and collision-free across 300 floor samples.")


func _test_floor_graph_validation_and_serialization() -> void:
	# 1. Valid connected graph with key BEFORE lock.
	var valid_floor: TerroFloorData = TerroFloorData.new()
	valid_floor.floor_id = "fosso_005"
	valid_floor.structure = TerroTypes.Structure.FOSSO
	valid_floor.region_id = "fosso_r01"
	valid_floor.region_index = 1
	valid_floor.floor_num = 5
	valid_floor.local_floor = 5
	valid_floor.master_seed = 777
	valid_floor.floor_seed = TerroSeed.derive_floor_seed(777, "e1", TerroTypes.Structure.FOSSO, 1, 5, 0)
	valid_floor.entrance_room_id = "r_ent"
	valid_floor.exit_room_id = "r_exit"
	valid_floor.main_path_room_ids = ["r_ent", "r_mid", "r_exit"]
	valid_floor.rooms = [
		{"id": "r_ent", "kind": TerroTypes.RoomKind.ENTRANCE, "grid_pos": Vector2i(0, 0), "unlock_keys": []},
		{"id": "r_key", "kind": TerroTypes.RoomKind.MECHANISM, "grid_pos": Vector2i(-1, 0), "unlock_keys": ["lever_a"]},
		{"id": "r_mid", "kind": TerroTypes.RoomKind.MEDIUM, "grid_pos": Vector2i(0, -1), "unlock_keys": []},
		{"id": "r_chest", "kind": TerroTypes.RoomKind.TREASURE, "grid_pos": Vector2i(1, -1), "unlock_keys": []},
		{"id": "r_exit", "kind": TerroTypes.RoomKind.EXIT, "grid_pos": Vector2i(0, -2), "unlock_keys": []},
	]
	valid_floor.edges = [
		{"from": "r_ent", "to": "r_key", "dir": TerroTypes.Direction.WEST, "locked": false, "key_id": ""},
		{"from": "r_ent", "to": "r_mid", "dir": TerroTypes.Direction.NORTH, "locked": false, "key_id": ""},
		{"from": "r_mid", "to": "r_chest", "dir": TerroTypes.Direction.EAST, "locked": false, "key_id": ""},
		{"from": "r_mid", "to": "r_exit", "dir": TerroTypes.Direction.NORTH, "locked": true, "key_id": "lever_a"},
	]
	valid_floor.primary_objective = {"kind": TerroTypes.ObjectiveKind.MECHANISMS, "target_room_id": "r_key"}
	valid_floor.chests = [{"id": "c_01", "room_id": "r_chest", "is_secret": false}]
	var res_ok: Dictionary = valid_floor.validate_graph()
	_assert(bool(res_ok["ok"]), "Valid floor failed graph validation: %s" % str(res_ok["errors"]))
	_assert(int(res_ok["reachable_rooms"]) == 5, "Expected 5 reachable rooms")

	# JSON round-trip test
	var roundtrip: TerroFloorData = TerroFloorData.from_dict(valid_floor.to_dict())
	var res_rt: Dictionary = roundtrip.validate_graph()
	_assert(bool(res_rt["ok"]) and roundtrip.floor_seed == valid_floor.floor_seed, "Round-trip floor invalid")

	# 2. Invalid graph: key placed behind its own lock (impossible softlock!).
	var softlock_floor: TerroFloorData = TerroFloorData.from_dict(valid_floor.to_dict())
	softlock_floor.rooms[1]["unlock_keys"] = []
	softlock_floor.rooms[4]["unlock_keys"] = ["lever_a"]  # Key stuck inside r_exit!
	var res_lock: Dictionary = softlock_floor.validate_graph()
	_assert(not bool(res_lock["ok"]), "Key-behind-own-lock MUST fail validate_graph()")

	# 3. Invalid graph: unreachable chest.
	var broken_floor: TerroFloorData = TerroFloorData.from_dict(valid_floor.to_dict())
	broken_floor.edges.remove_at(2)  # disconnect r_chest
	var res_chest: Dictionary = broken_floor.validate_graph()
	_assert(not bool(res_chest["ok"]), "Disconnected chest room MUST fail validate_graph()")
	print("[OK] Graph BFS validator catches softlocks, key-locks & disconnected targets cleanly.")


func _test_objective_compatibility() -> void:
	_assert(
		TerroCatalog.is_objective_pair_compatible(TerroTypes.ObjectiveKind.MECHANISMS, TerroTypes.ObjectiveKind.HUNT, false),
		"Mechanisms + Hunt should be compatible"
	)
	_assert(
		not TerroCatalog.is_objective_pair_compatible(TerroTypes.ObjectiveKind.HUNT, TerroTypes.ObjectiveKind.HUNT, false),
		"Same primary and secondary objective should be incompatible"
	)
	_assert(
		not TerroCatalog.is_objective_pair_compatible(TerroTypes.ObjectiveKind.EXPLORATION, TerroTypes.ObjectiveKind.REGIONAL_BOSS, false),
		"Non-boss floor must not allow REGIONAL_BOSS secondary"
	)
	var boss_sec: Array[int] = TerroCatalog.get_compatible_secondary_objectives(TerroTypes.ObjectiveKind.REGIONAL_BOSS, true)
	_assert(boss_sec.size() >= 3, "Boss floor should have compatible secondary objectives")
	print("[OK] Objective compatibility rules verified.")


func _test_progress_state_independence_and_persistence() -> void:
	var ps: TerroProgressState = TerroProgressState.new()
	ps.start_expedition(TerroTypes.Structure.FOSSO, 1, 4242, "exp_f1")
	ps.record_floor_cleared(TerroTypes.Structure.FOSSO, 5)
	ps.record_floor_cleared(TerroTypes.Structure.FOSSO, 10)
	var first_boss: bool = ps.record_boss_defeated(TerroTypes.Structure.FOSSO, "terro_boss_fosso_r01", 1)
	var second_boss: bool = ps.record_boss_defeated(TerroTypes.Structure.FOSSO, "terro_boss_fosso_r01", 1)
	var first_rew: bool = ps.claim_first_clear_reward(TerroTypes.Structure.FOSSO, "fosso_r01_clear")
	var second_rew: bool = ps.claim_first_clear_reward(TerroTypes.Structure.FOSSO, "fosso_r01_clear")

	_assert(first_boss and not second_boss, "Boss defeat must report first_clear only once")
	_assert(first_rew and not second_rew, "First-clear reward must be idempotent")

	var f_sum: Dictionary = ps.get_summary(TerroTypes.Structure.FOSSO)
	var t_sum: Dictionary = ps.get_summary(TerroTypes.Structure.TORRE)
	_assert(int(f_sum["highest_floor"]) == 10, "Fosso highest_floor mismatch")
	_assert(int(f_sum["last_checkpoint"]) == 10, "Fosso checkpoint mismatch")
	_assert(int(f_sum["unlocked_regions_count"]) == 2, "Fosso R2 should unlock after R1 boss")
	_assert(int(t_sum["highest_floor"]) == 0, "Torre progress leaked from Fosso!")
	_assert(int(t_sum["unlocked_regions_count"]) == 1 and not bool(t_sum["has_active_expedition"]), "Torre must remain untouched")

	var raw_json: String = JSON.stringify(ps.serialize())
	var parsed: Variant = JSON.parse_string(raw_json)
	var ps2: TerroProgressState = TerroProgressState.new()
	ps2.deserialize(parsed as Dictionary)
	var f_sum2: Dictionary = ps2.get_summary(TerroTypes.Structure.FOSSO)
	_assert(int(f_sum2["highest_floor"]) == 10 and int(f_sum2["unlocked_regions_count"]) == 2, "Deserialized Fosso summary mismatch")

	# Safe v1/empty migration behavior
	ps2.deserialize({})
	_assert(int(ps2.get_summary(TerroTypes.Structure.FOSSO)["unlocked_regions_count"]) == 1, "Empty deserialize must yield safe defaults")
	print("[OK] ProgressState dual-structure independence, idempotency, JSON round-trip & defaults verified.")
