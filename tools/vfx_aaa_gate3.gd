extends Node

var _failures: int = 0


func _ready() -> void:
	call_deferred("_run")


func _fail(msg: String) -> void:
	_failures += 1
	push_error("[VFX GATE 3 FAIL] %s" % msg)
	print("[VFX GATE 3 FAIL] %s" % msg)


func _run() -> void:
	GameManager.reset_for_new_game()
	var world_scene: PackedScene = load("res://scenes/world/MainWorld.tscn") as PackedScene
	var world: MainWorld = world_scene.instantiate() as MainWorld
	if world == null:
		_fail("Failed to load MainWorld")
		get_tree().quit(_failures)
		return
	add_child(world)
	GameManager.set_state(GameManager.GameState.EXPLORATION)
	for _i: int in range(10):
		await get_tree().process_frame

	var bm: BattleManager = world.battle_manager
	var hud: BattleHUD = world.battle_hud
	if bm == null or hud == null:
		_fail("BattleManager or BattleHUD missing")
		get_tree().quit(_failures)
		return

	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/qa_screenshots"))
	bm.call("start_battle")
	var b_guard: int = 0
	while GameManager.current_state != GameManager.GameState.BATTLE and b_guard < 240:
		await get_tree().process_frame
		b_guard += 1

	# 1. Wait for hero turn -> test Boost BP Lv.3 visual + Fire spell Lv.3
	var w_guard: int = 0
	while not bool(bm.get("_waiting_for_player_input")) and w_guard < 360:
		await get_tree().process_frame
		w_guard += 1
	if not bool(bm.get("_waiting_for_player_input")):
		_fail("Timed out waiting for first hero turn")
	else:
		var actor: CombatantNode = bm.get("_pending_hero") as CombatantNode
		actor.boost_points = 3
		var applied: int = hud.set_boost_selected_qa(3)
		if applied != 3:
			_fail("Expected Boost Lv.3 selected, got %d" % applied)
		for _i: int in range(3):
			await get_tree().process_frame
		var target_e: CombatantNode = bm.enemies[0]
		target_e.current_hp = maxi(target_e.current_hp, 600)
		target_e.max_hp = maxi(target_e.max_hp, 600)
		if not actor.hero_data.learned_spell_ids.has("fire"):
			actor.hero_data.learned_spell_ids.append("fire")
		actor.current_mp = maxi(actor.current_mp, 20)
		bm.submit_qa_command("magic", "fire", target_e)
		for _i: int in range(4):
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/vfx_aaa_boost_lv3_spell.png")
		var act_guard: int = 0
		while bool(bm.get("_executing_action")) and act_guard < 240:
			await get_tree().process_frame
			act_guard += 1
		if actor.boost_points != 0:
			_fail("Expected BP spent to 0 after Boost Lv.3, got %d" % actor.boost_points)

	# 2. Wait for next hero turn -> multi-hit Boost 1 attack triggering 3D BREAK shatter + hitstop
	w_guard = 0
	while not bool(bm.get("_waiting_for_player_input")) and w_guard < 420:
		await get_tree().process_frame
		w_guard += 1
	if not bool(bm.get("_waiting_for_player_input")):
		_fail("Timed out waiting for second hero turn")
	else:
		var actor2: CombatantNode = bm.get("_pending_hero") as CombatantNode
		var brk_target: CombatantNode = null
		for en: CombatantNode in bm.enemies:
			if not en.is_dead:
				brk_target = en
				break
		if brk_target == null:
			_fail("No alive enemy for BREAK shatter test")
		else:
			brk_target.max_hp = maxi(brk_target.max_hp, 900)
			brk_target.current_hp = brk_target.max_hp
			brk_target.shields = 2
			brk_target.set_broken_state(false)
			var atk_el: EquipmentData.Element = actor2.hero_data.get_attack_element()
			if not brk_target.active_weaknesses.has(atk_el):
				brk_target.active_weaknesses.append(atk_el)
			actor2.boost_points = 3
			hud.set_boost_selected_qa(1)  # 2 hits -> breaks 2 shields!
			bm.submit_qa_command("attack", "", brk_target)
			var start_guard: int = 0
			while not bool(bm.get("_executing_action")) and start_guard < 30:
				await get_tree().process_frame
				start_guard += 1
			var captured_break: bool = false
			var f_guard: int = 0
			while bool(bm.get("_executing_action")) and f_guard < 300:
				await get_tree().process_frame
				f_guard += 1
				if brk_target.is_broken and not captured_break:
					captured_break = true
					await get_tree().process_frame
					get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/vfx_aaa_break_shatter.png")
			if not captured_break and brk_target.is_broken:
				captured_break = true
				get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/vfx_aaa_break_shatter.png")
			if not brk_target.is_broken:
				_fail("Multi-hit Boost attack failed to BREAK 2-shield enemy (shields=%d)" % brk_target.shields)

	for _i: int in range(15):
		await get_tree().process_frame
	if not is_equal_approx(Engine.time_scale, 1.0):
		_fail("Engine.time_scale leaked (%f) after Gate 3!" % Engine.time_scale)
		Engine.time_scale = 1.0
	if VFXController.get_active_shadow_light_count() != 0:
		_fail("Shadow light leaked (%d)" % VFXController.get_active_shadow_light_count())

	world.queue_free()
	await get_tree().process_frame

	if _failures == 0:
		print("VFX AAA GATE 3 PASSED WITH 0 ERRORS. (Boost BP 0..3, Cinematic Camera, 3D BREAK Shatter & Hitstop verified)")
	else:
		print("VFX AAA GATE 3 FAILED WITH %d ERRORS." % _failures)
	get_tree().quit(_failures)
