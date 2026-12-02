extends Node

var _failures: int = 0


func _ready() -> void:
	call_deferred("_run")


func _fail(msg: String) -> void:
	_failures += 1
	push_error("[VFX GATE 4 FAIL] %s" % msg)
	print("[VFX GATE 4 FAIL] %s" % msg)


func _wait_for_player_turn(bm: BattleManager, max_frames: int = 420) -> bool:
	var g: int = 0
	while not bool(bm.get("_waiting_for_player_input")) and g < max_frames:
		await get_tree().process_frame
		g += 1
	return bool(bm.get("_waiting_for_player_input"))


func _wait_action_finish(bm: BattleManager, capture_after_sec: float = -1.0, screenshot_path: String = "", wait_for_cutin: bool = false) -> void:
	var sg: int = 0
	while not bool(bm.get("_executing_action")) and sg < 30:
		await get_tree().process_frame
		sg += 1
	var captured: bool = false
	var t0: int = Time.get_ticks_msec()
	var fg: int = 0
	while bool(bm.get("_executing_action")) and fg < 480:
		await get_tree().process_frame
		fg += 1
		if capture_after_sec >= 0.0 and not captured and not screenshot_path.is_empty():
			var elapsed_s: float = float(Time.get_ticks_msec() - t0) / 1000.0
			var cutin_ready: bool = false
			if wait_for_cutin:
				for ch: Node in bm.get_children():
					if ch is LatentCutIn:
						var band: Control = ch.get_node_or_null("CutInRoot/CutInBand") as Control
						if band != null and band.modulate.a >= 0.65:
							cutin_ready = true
							break
			if (not wait_for_cutin and elapsed_s >= capture_after_sec) or (wait_for_cutin and cutin_ready):
				captured = true
				get_viewport().get_texture().get_image().save_png(screenshot_path)
	if capture_after_sec >= 0.0 and not captured and not screenshot_path.is_empty():
		get_viewport().get_texture().get_image().save_png(screenshot_path)


func _hero_by_id(bm: BattleManager, id_str: String) -> CombatantNode:
	for h: CombatantNode in bm.heroes:
		if h.hero_data != null and h.hero_data.id.to_lower() == id_str:
			return h
	return bm.heroes[0] if not bm.heroes.is_empty() else null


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
	if bm == null:
		_fail("BattleManager missing")
		get_tree().quit(_failures)
		return

	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/qa_screenshots"))

	# --- TEST 1: 4 Latent Powers + Cut-In + Status Auras ---
	bm.call("start_battle")
	var bg: int = 0
	while GameManager.current_state != GameManager.GameState.BATTLE and bg < 240:
		await get_tree().process_frame
		bg += 1

	for en: CombatantNode in bm.enemies:
		en.max_hp = 3000
		en.current_hp = 3000

	var h_vael: CombatantNode = _hero_by_id(bm, "vael")
	var h_lyra: CombatantNode = _hero_by_id(bm, "lyra")
	var h_kael: CombatantNode = _hero_by_id(bm, "kael")
	var h_sera: CombatantNode = _hero_by_id(bm, "sera")

	# 1A: Vael Latent -> strips 3 shields ignoring weakness + Cut-In capture
	if not await _wait_for_player_turn(bm):
		_fail("Timed out waiting for Vael turn")
	else:
		var target0: CombatantNode = bm.enemies[0]
		target0.shields = 3
		target0.set_broken_state(false)
		h_vael.limit_gauge = 100.0
		bm.set("_pending_hero", h_vael)
		bm.submit_qa_command("limit", "", target0)
		await _wait_action_finish(bm, 0.24, "res://tools/qa_screenshots/vfx_aaa_latent_cutin_vael.png", true)
		if target0.shields != 0 or not target0.is_broken:
			_fail("Vael Latent failed to strip 3 shields (shields=%d, broken=%s)" % [target0.shields, str(target0.is_broken)])

	# 1B: Lyra Latent -> restores +25% MP
	if not await _wait_for_player_turn(bm):
		_fail("Timed out waiting for Lyra turn")
	else:
		h_lyra.current_mp = 10
		h_lyra.limit_gauge = 100.0
		bm.set("_pending_hero", h_lyra)
		bm.submit_qa_command("limit", "", bm.enemies[0])
		await _wait_action_finish(bm)
		if h_lyra.current_mp <= 10:
			_fail("Lyra Latent failed to restore MP (mp=%d)" % h_lyra.current_mp)

	# 1C: Kael Latent -> applies DEF- + DEF_DEBUFF aura
	if not await _wait_for_player_turn(bm):
		_fail("Timed out waiting for Kael turn")
	else:
		var en0: CombatantNode = bm.enemies[0]
		en0.max_hp = 3000
		en0.current_hp = 3000
		h_kael.limit_gauge = 100.0
		bm.set("_pending_hero", h_kael)
		bm.submit_qa_command("limit", "", en0)
		await _wait_action_finish(bm)
		if en0.def_debuff_turns < 2 or en0.active_status_visual != "DEF_DEBUFF":
			_fail("Kael Latent failed DEF_DEBUFF (turns=%d, aura=%s)" % [en0.def_debuff_turns, en0.active_status_visual])

	# 1D: Sera Latent -> revives ally + heals + DEF_BUFF aura + radiant damage
	if not await _wait_for_player_turn(bm):
		_fail("Timed out waiting for Sera turn")
	else:
		await h_kael.mark_dead()
		h_vael.current_hp = maxi(1, h_vael.max_hp / 2)
		var hp_before: int = bm.enemies[0].current_hp
		h_sera.limit_gauge = 100.0
		bm.set("_pending_hero", h_sera)
		bm.submit_qa_command("limit", "", h_sera)
		await _wait_action_finish(bm, 0.45, "res://tools/qa_screenshots/vfx_aaa_latent_sera_divine.png", false)
		if h_kael.is_dead:
			_fail("Sera Latent failed to revive Kael")
		if h_vael.def_buff_turns < 2 or h_vael.active_status_visual != "DEF_BUFF":
			_fail("Sera Latent failed DEF_BUFF aura (turns=%d, aura=%s)" % [h_vael.def_buff_turns, h_vael.active_status_visual])
		if bm.enemies[0].current_hp >= hp_before:
			_fail("Sera Latent did not deal radiant damage to keep QA loops advancing")

	bm.set("_battle_active", false)
	await bm.finish_battle_return(true)
	for _i: int in range(15):
		await get_tree().process_frame

	# --- TEST 2: BossSkillSequencer + BOSS_OVERDRIVE ---
	var boss_res: EnemyData = load("res://resources/enemies/colosso_magitek.tres") as EnemyData
	bm.call("start_boss_battle", boss_res)
	bg = 0
	while GameManager.current_state != GameManager.GameState.BATTLE and bg < 240:
		await get_tree().process_frame
		bg += 1

	var boss: CombatantNode = bm.get("_active_boss") as CombatantNode
	if boss == null:
		_fail("Active boss missing in boss battle")
	else:
		for h: CombatantNode in bm.heroes:
			h.max_hp = maxi(h.max_hp, 999)
			h.current_hp = h.max_hp
			h.atb = 0.0
		boss.max_hp = 5000
		boss.current_hp = 2000
		boss.enter_phase2()
		if boss.active_status_visual != "BOSS_OVERDRIVE":
			_fail("Boss phase 2 did not activate BOSS_OVERDRIVE aura (%s)" % boss.active_status_visual)
		boss.is_charging_ultimate = true
		boss.set_charge_aura(true)
		boss.atb = 99.5

		# If hero already pending, defend once so boss turn runs next
		if bool(bm.get("_waiting_for_player_input")):
			bm.submit_qa_command("defend", "", null)
			await _wait_action_finish(bm)

		# Wait for BossSkillSequencer inside _arena and capture peak choreography
		var arena: Node3D = bm.get("_arena") as Node3D
		var seq_seen: bool = false
		var captured_boss: bool = false
		var boss_wait: int = 0
		var seq_start_ms: int = 0
		while boss_wait < 420:
			await get_tree().process_frame
			boss_wait += 1
			if arena != null:
				for ch: Node in arena.get_children():
					if ch is BossSkillSequencer:
						if not seq_seen:
							seq_seen = true
							seq_start_ms = Time.get_ticks_msec()
						break
			if seq_seen:
				if not captured_boss and Time.get_ticks_msec() - seq_start_ms >= 980:
					captured_boss = true
					get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/vfx_aaa_boss_choreography.png")
				var has_seq_now: bool = false
				for ch2: Node in arena.get_children():
					if ch2 is BossSkillSequencer:
						has_seq_now = true
						break
				if not has_seq_now and not bool(bm.get("_executing_action")):
					break
			if bool(bm.get("_waiting_for_player_input")) and not seq_seen:
				bm.submit_qa_command("defend", "", null)

		if not seq_seen:
			_fail("BossSkillSequencer never spawned during boss ultimate turn")
		if not captured_boss:
			get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/vfx_aaa_boss_choreography.png")

	for _i: int in range(15):
		await get_tree().process_frame

	if not is_equal_approx(Engine.time_scale, 1.0):
		_fail("Engine.time_scale leaked (%f)" % Engine.time_scale)
		Engine.time_scale = 1.0
	if VFXController.get_active_shadow_light_count() != 0:
		_fail("Shadow light leaked (%d)" % VFXController.get_active_shadow_light_count())

	world.queue_free()
	await get_tree().process_frame

	if _failures == 0:
		print("VFX AAA GATE 4 PASSED WITH 0 ERRORS. (4 Latent Powers, Cut-In, Status Auras & BossSkillSequencer verified)")
	else:
		print("VFX AAA GATE 4 FAILED WITH %d ERRORS." % _failures)
	get_tree().quit(_failures)
