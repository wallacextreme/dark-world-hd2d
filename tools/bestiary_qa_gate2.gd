extends Node

var _failures: int = 0


func _ready() -> void:
	call_deferred("_run")


func _fail(msg: String) -> void:
	_failures += 1
	push_error("[GATE2 FAIL] %s" % msg)
	print("[GATE2 FAIL] %s" % msg)


func _run() -> void:
	var preset_ids: Array[String] = EnemyVFXLibrary.get_all_preset_ids()
	if preset_ids.size() < 14:
		_fail("Expected >= 14 EnemyVFXLibrary presets, got %d" % preset_ids.size())

	if not ResourceLoader.exists(EnemyVFXLibrary.TELEGRAPH_RING_PATH):
		_fail("Missing telegraph ring texture: %s" % EnemyVFXLibrary.TELEGRAPH_RING_PATH)
	for pid: String in preset_ids:
		var fx_path: String = "res://assets/vfx/%s.png" % pid
		if not ResourceLoader.exists(fx_path):
			_fail("Missing flipbook texture: %s" % fx_path)

	var dir: DirAccess = DirAccess.open("res://resources/enemies")
	if dir == null:
		_fail("Cannot open res://resources/enemies")
		get_tree().quit(_failures)
		return

	var tres_files: Array[String] = []
	dir.list_dir_begin()
	var fname: String = dir.get_next()
	while fname != "":
		if not dir.current_is_dir() and fname.ends_with(".tres"):
			tres_files.append(fname)
		fname = dir.get_next()
	dir.list_dir_end()
	tres_files.sort()

	if tres_files.size() < 45:
		_fail("Expected >= 45 EnemyData .tres resources, found %d" % tres_files.size())

	for tf: String in tres_files:
		var path: String = "res://resources/enemies/%s" % tf
		var ed: EnemyData = ResourceLoader.load(path) as EnemyData
		if ed == null:
			_fail("Failed to load EnemyData: %s" % path)
			continue
		var min_attacks: int = 4 if ed.is_boss else 2
		if ed.enemy_attacks.size() < min_attacks:
			_fail("%s has %d attacks (expected >= %d)" % [ed.id, ed.enemy_attacks.size(), min_attacks])
		for atk: EnemyAttackData in ed.enemy_attacks:
			if atk == null:
				_fail("%s contains null EnemyAttackData" % ed.id)
				continue
			if atk.id.is_empty() or atk.nome.is_empty():
				_fail("%s has attack with empty id/nome" % ed.id)
			if not preset_ids.has(atk.vfx_id):
				_fail("%s attack '%s' has unknown vfx_id '%s'" % [ed.id, atk.id, atk.vfx_id])
			if atk.anim_state != "attack_phys" and atk.anim_state != "attack_magic":
				_fail("%s attack '%s' invalid anim_state '%s'" % [ed.id, atk.id, atk.anim_state])
			if atk.power_multiplier <= 0.0:
				_fail("%s attack '%s' invalid power_multiplier %f" % [ed.id, atk.id, atk.power_multiplier])
		if ed.lore_entry.strip_edges().is_empty():
			_fail("%s missing lore_entry" % ed.id)
		if ed.habitat_region.strip_edges().is_empty():
			_fail("%s missing habitat_region" % ed.id)
		if not AssetManifest.has_entry(ed.sprite_key):
			_fail("%s sprite_key '%s' missing in AssetManifest" % [ed.id, ed.sprite_key])
		else:
			var entry: Dictionary = AssetManifest.get_entry(ed.sprite_key)
			if int(entry.get("vframes", 0)) != 7 or int(entry.get("hframes", 0)) != 4:
				_fail("%s manifest entry '%s' not 7x4 (%dx%d)" % [ed.id, ed.sprite_key, int(entry.get("hframes", 0)), int(entry.get("vframes", 0))])
			if not ResourceLoader.exists(str(entry.get("path", ""))):
				_fail("%s missing v2 sheet '%s'" % [ed.id, str(entry.get("path", ""))])
			if not ResourceLoader.exists(str(entry.get("emissive_path", ""))):
				_fail("%s missing v2 emissive '%s'" % [ed.id, str(entry.get("emissive_path", ""))])

	var vfx_parent: Node3D = Node3D.new()
	vfx_parent.name = "Gate2VFXArena"
	add_child(vfx_parent)

	var prev_ultra: bool = GameManager.ultra_graphics if GameManager != null else true
	if GameManager != null:
		GameManager.ultra_graphics = true

	var origins: Vector3 = Vector3(-2.5, 0.0, 0.0)
	var single_target: Array[Vector3] = [Vector3(2.5, 0.0, 0.0)]
	var multi_targets: Array[Vector3] = [Vector3(2.2, 0.0, -0.8), Vector3(2.6, 0.0, 0.2), Vector3(2.1, 0.0, 1.0)]

	for idx: int in range(preset_ids.size()):
		var pid: String = preset_ids[idx]
		var t_list: Array[Vector3] = multi_targets if (idx % 2 == 1) else single_target
		var pmult: float = 1.8 if pid == "fx_aether_beam" else 1.15
		await EnemyVFXLibrary.play_preset(vfx_parent, pid, origins, t_list, null, "", pmult)
		await get_tree().process_frame
		await get_tree().process_frame
		if not is_equal_approx(Engine.time_scale, 1.0):
			_fail("Engine.time_scale leaked (%f) after preset %s" % [Engine.time_scale, pid])
			Engine.time_scale = 1.0
		if vfx_parent.get_child_count() != 0:
			_fail("VFX nodes leaked (%d children) after preset %s" % [vfx_parent.get_child_count(), pid])

	if GameManager != null:
		GameManager.ultra_graphics = false
	for pid: String in ["fx_claw_rend", "fx_magma_breath", "fx_abyss_tidal", "fx_corrupted_rift"]:
		await EnemyVFXLibrary.play_preset(vfx_parent, pid, origins, multi_targets, null, "", 1.7)
		await get_tree().process_frame
		await get_tree().process_frame
		if not is_equal_approx(Engine.time_scale, 1.0):
			_fail("Engine.time_scale leaked (%f) in low graphics preset %s" % [Engine.time_scale, pid])
			Engine.time_scale = 1.0
		if vfx_parent.get_child_count() != 0:
			_fail("VFX nodes leaked (%d children) in low graphics preset %s" % [vfx_parent.get_child_count(), pid])

	if GameManager != null:
		GameManager.ultra_graphics = prev_ultra

	if _failures == 0:
		print("BESTIARY GATE 2 PASSED WITH 0 ERRORS. (%d EnemyData, 7x4 sheets, %d VFX presets ultra+low verified)" % [tres_files.size(), preset_ids.size()])
	else:
		print("BESTIARY GATE 2 FAILED WITH %d ERRORS." % _failures)
	get_tree().quit(_failures)
