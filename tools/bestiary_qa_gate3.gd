extends Node

var _failures: int = 0


func _ready() -> void:
	call_deferred("_run")


func _fail(msg: String) -> void:
	_failures += 1
	push_error("[GATE3 FAIL] %s" % msg)
	print("[GATE3 FAIL] %s" % msg)


func _run() -> void:
	# Allow SceneTransition._build_global_menus deferred setup to complete
	for _i: int in range(4):
		await get_tree().process_frame

	if BestiaryManager == null:
		_fail("BestiaryManager autoload missing")
		get_tree().quit(_failures)
		return

	var all_ids: Array[String] = BestiaryManager.get_catalog_ids("ALL")
	var cat_campaign: int = BestiaryManager.get_catalog_ids("CAMPAIGN").size()
	var cat_colosseum: int = BestiaryManager.get_catalog_ids("COLOSSEUM").size()
	var cat_fosso: int = BestiaryManager.get_catalog_ids("FOSSO").size()
	var cat_torre: int = BestiaryManager.get_catalog_ids("TORRE").size()
	if all_ids.size() < 45:
		_fail("Expected >= 45 catalog entries, got %d" % all_ids.size())
	if cat_campaign < 8:
		_fail("Expected >= 8 CAMPAIGN entries, got %d" % cat_campaign)
	if cat_colosseum != 7:
		_fail("Expected 7 COLOSSEUM entries, got %d" % cat_colosseum)
	if cat_fosso != 15:
		_fail("Expected 15 FOSSO entries, got %d" % cat_fosso)
	if cat_torre != 15:
		_fail("Expected 15 TORRE entries, got %d" % cat_torre)
	if all_ids.size() != (cat_campaign + cat_colosseum + cat_fosso + cat_torre):
		_fail("Catalog total %d != sum of categories %d" % [all_ids.size(), cat_campaign + cat_colosseum + cat_fosso + cat_torre])

	# 1. Tracking verification
	BestiaryManager.reset_defaults()
	var first: bool = BestiaryManager.record_encounter("colosso_magitek")
	if not first:
		_fail("First encounter did not return true")
	BestiaryManager.record_weakness("colosso_magitek", int(EquipmentData.Element.THUNDER))
	BestiaryManager.record_attack_seen("colosso_magitek", "colosso_canhao_eter")
	BestiaryManager.record_phase2_seen("colosso_magitek")
	BestiaryManager.record_defeat("colosso_magitek")
	BestiaryManager.record_defeat("colosso_magitek")

	var stats: Dictionary = BestiaryManager.get_completion_stats()
	if int(stats.get("discovered", 0)) != 1 or int(stats.get("total_kills", 0)) != 2:
		_fail("Unexpected completion stats after recording: %s" % str(stats))

	# 2. Save migration + serialize/deserialize roundtrip
	var legacy: Dictionary = {
		"save_version": 1,
		"world": {"unlocked_regions": {}},
		"party": [],
	}
	var migrated: Dictionary = SaveManager.migrate_save_dict(legacy)
	if int(migrated.get("save_version", 0)) != 2 or not (migrated.get("bestiary", null) is Dictionary):
		_fail("Legacy save migration failed to add bestiary dict")

	if not SaveManager.save_game(3):
		_fail("SaveManager.save_game(3) failed")
	else:
		var slot_txt: String = FileAccess.get_file_as_string(SaveManager.get_slot_path(3))
		var parsed: Variant = JSON.parse_string(slot_txt)
		if not (parsed is Dictionary) or not ((parsed as Dictionary).get("bestiary", null) is Dictionary):
			_fail("Slot 3 JSON missing bestiary section")
		else:
			var saved_best: Dictionary = (parsed as Dictionary).get("bestiary", {}) as Dictionary
			BestiaryManager.reset_defaults()
			if BestiaryManager.is_discovered("colosso_magitek"):
				_fail("reset_defaults failed to clear discovered state")
			BestiaryManager.deserialize(saved_best)
			var rest: Dictionary = BestiaryManager.get_entry("colosso_magitek")
			if not bool(rest.get("seen", false)) or int(rest.get("defeated_count", 0)) != 2 or not bool(rest.get("phase2_seen", false)):
				_fail("Bestiary deserialize mismatch: %s" % str(rest))
	SaveManager.delete_slot(3)

	# 3. Live 3D Studio UI verification
	var bm: BestiaryMenu = SceneTransition.get_global_menu("BestiaryMenu") as BestiaryMenu
	if bm == null:
		_fail("BestiaryMenu missing from SceneTransition GlobalMenus")
		get_tree().quit(_failures)
		return

	if bm.get_viewport_update_mode() != SubViewport.UPDATE_DISABLED:
		_fail("SubViewport should start UPDATE_DISABLED when hidden")

	GameManager.set_state(GameManager.GameState.EXPLORATION)
	await bm.open_menu(false)
	if not bm.visible:
		_fail("BestiaryMenu did not become visible on open_menu")
	if bm.get_viewport_update_mode() != SubViewport.UPDATE_ALWAYS:
		_fail("SubViewport should switch to UPDATE_ALWAYS when open")

	bm.set_studio_mode(true)
	bm.select_enemy("colosso_magitek")
	for st_name: String in ["idle", "move", "windup", "attack_phys", "attack_magic", "hit", "death"]:
		bm.set_anim_state(st_name)
		await get_tree().process_frame
	bm.step_manual_frame(1)
	bm.step_manual_frame(1)
	bm.toggle_boss_phase()
	bm.set_anim_state("idle")
	for _j: int in range(4):
		await get_tree().process_frame

	await bm.preview_attack(0)
	await bm.preview_attack(3)
	for _k: int in range(3):
		await get_tree().process_frame

	if not is_equal_approx(Engine.time_scale, 1.0):
		_fail("Engine.time_scale leaked (%f) in BestiaryMenu" % Engine.time_scale)
		Engine.time_scale = 1.0
	if bm.get_vfx_child_count() != 0:
		_fail("Studio VFX stage leaked %d children" % bm.get_vfx_child_count())

	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/qa_screenshots"))
	var img: Image = get_viewport().get_texture().get_image()
	if img != null:
		img.save_png("res://tools/qa_screenshots/bestiary_studio_gate3.png")

	bm.close_menu()
	await get_tree().process_frame
	if bm.visible:
		_fail("BestiaryMenu remained visible after close_menu")
	if bm.get_viewport_update_mode() != SubViewport.UPDATE_DISABLED:
		_fail("SubViewport failed to return to UPDATE_DISABLED on close")
	if GameManager.current_state != GameManager.GameState.EXPLORATION:
		_fail("Expected EXPLORATION state after close, got %s" % GameManager.state_to_string())

	BestiaryManager.reset_defaults()

	if _failures == 0:
		print("BESTIARY GATE 3 PASSED WITH 0 ERRORS. (%d catalog, Save v2 roundtrip, Live 3D Studio & VFX preview verified)" % all_ids.size())
	else:
		print("BESTIARY GATE 3 FAILED WITH %d ERRORS." % _failures)
	get_tree().quit(_failures)
