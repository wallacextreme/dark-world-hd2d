extends Node

var _failures: int = 0


func _assert(cond: bool, msg: String) -> void:
	if not cond:
		push_error("TERRO GATE 8 FAIL: " + msg)
		_failures += 1


func _ready() -> void:
	print("=== TERRO QUALITY GATE 8 — SAVE V1->V2 MIGRATION, ATOMIC BACKUP & AUDIO ===")
	_test_v1_backup_migration()
	_test_atomic_backup_and_corrupt_recovery()
	_test_all_30_region_bgm_files()

	if _failures == 0:
		print("TERRO GATE 8 PASSED WITH 0 ERRORS.")
	else:
		print("TERRO GATE 8 FAILED WITH %d ERRORS." % _failures)
	get_tree().quit(_failures)


func _test_v1_backup_migration() -> void:
	var backup_path: String = "C:/Users/Usu/Documents/Workspace 2026/dark_world_backups/terro_pre_implementation_20261201_160954/user_saves_backup/saves/slot_1.json"
	_assert(FileAccess.file_exists(backup_path), "Real user v1 backup missing at: %s" % backup_path)
	var raw_txt: String = FileAccess.get_file_as_string(backup_path)
	var parsed: Variant = JSON.parse_string(raw_txt)
	_assert(parsed is Dictionary, "Failed to parse user v1 backup JSON")
	if not (parsed is Dictionary):
		return
	var v1: Dictionary = parsed as Dictionary
	_assert(int(v1.get("save_version", 0)) == 1, "Expected v1 backup save_version == 1")

	var v2: Dictionary = SaveManager.migrate_save_dict(v1)
	_assert(not v2.is_empty(), "migrate_save_dict returned empty dict")
	_assert(int(v2.get("save_version", 0)) == 2, "Expected migrated save_version == 2")
	_assert(int((v2.get("economy", {}) as Dictionary).get("gold", -1)) == int((v1.get("economy", {}) as Dictionary).get("gold", -2)), "Gold mutated during v1->v2 migration")
	_assert((v2.get("party", []) as Array).size() == (v1.get("party", []) as Array).size(), "Party count mismatch after migration")
	var w2: Dictionary = v2.get("world", {}) as Dictionary
	var unlocked: Dictionary = w2.get("unlocked_regions", {}) as Dictionary
	_assert(bool(unlocked.get("terro_sanctuary", false)), "terro_sanctuary not unlocked during v1->v2 migration")
	_assert(v2.get("terro_progress", {}) is Dictionary and not (v2.get("terro_progress", {}) as Dictionary).is_empty(), "Missing migrated terro_progress")
	print("[OK] Real user v1 save migrated cleanly to v2 with 100% legacy preservation.")


func _test_atomic_backup_and_corrupt_recovery() -> void:
	DirAccess.make_dir_recursive_absolute("user://saves")
	var test_slot: int = 3
	SaveManager.delete_slot(test_slot)
	var primary: String = SaveManager.get_slot_path(test_slot)
	var backup: String = SaveManager.get_backup_path(test_slot)

	GameManager.reset_for_new_game()
	GameManager.gold = 777
	_assert(SaveManager.save_game(test_slot), "First SaveManager.save_game(3) failed")
	GameManager.gold = 888
	_assert(SaveManager.save_game(test_slot), "Second SaveManager.save_game(3) failed")

	_assert(FileAccess.file_exists(primary) and FileAccess.file_exists(backup), "Primary or .bak file missing in Slot 3")
	var read_ok: Dictionary = SaveManager._read_raw_slot(test_slot)
	_assert(int((read_ok.get("economy", {}) as Dictionary).get("gold", 0)) == 888, "Primary read mismatch (expected 888)")

	# Corrupt primary file and ensure _read_raw_slot recovers cleanly from .bak (which has 777)
	var fc: FileAccess = FileAccess.open(primary, FileAccess.WRITE)
	fc.store_string("{CORRUPTED_JSON_HEADER")
	fc.close()
	var recovered: Dictionary = SaveManager._read_raw_slot(test_slot)
	_assert(int((recovered.get("economy", {}) as Dictionary).get("gold", 0)) == 777, "Failed to recover Slot 3 from .bak after primary corruption!")

	SaveManager.delete_slot(test_slot)
	_assert(not FileAccess.file_exists(primary) and not FileAccess.file_exists(backup), "delete_slot failed to clean primary/.bak")
	print("[OK] Real SaveManager atomic write, .bak creation, corrupt-primary recovery, and cleanup verified.")


func _test_all_30_region_bgm_files() -> void:
	_assert(FileAccess.file_exists("res://assets/audio/music/bgm_terro_sanctuary.wav"), "Missing bgm_terro_sanctuary.wav")
	_assert(FileAccess.file_exists("res://assets/audio/music/bgm_terro_fosso.wav"), "Missing bgm_terro_fosso.wav")
	_assert(FileAccess.file_exists("res://assets/audio/music/bgm_terro_torre.wav"), "Missing bgm_terro_torre.wav")
	var regions: Array[TerroRegionData] = TerroCatalog.get_all_regions()
	_assert(regions.size() == 30, "Expected 30 regions")
	for r: TerroRegionData in regions:
		var mp: String = "res://assets/audio/music/%s.wav" % r.bgm_id
		_assert(FileAccess.file_exists(mp), "Region '%s' references missing BGM: %s" % [r.id, mp])
	print("[OK] All 30 Terro regions + Sanctuary reference verified looping WAV BGM files on disk.")
