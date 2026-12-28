extends Node3D

const MAIN_WORLD_SCENE: PackedScene = preload("res://scenes/world/MainWorld.tscn")
const RUINS_SCENE: PackedScene = preload("res://scenes/world/MagitekRuins.tscn")

var _mode: String = "baseline"


func _ready() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--mode="):
			_mode = arg.replace("--mode=", "").strip_edges().to_lower()
	call_deferred("_run_audit")


func _measure_and_save(out_path: String, sample_frames: int = 30, warmup_frames: int = 6) -> Dictionary:
	# Warm up frames so shaders/lighting/shadows settle
	for _w: int in range(warmup_frames):
		await get_tree().process_frame

	var frame_times_ms: Array[float] = []
	var prev_us: int = Time.get_ticks_usec()
	for _i: int in range(sample_frames):
		await get_tree().process_frame
		var now_us: int = Time.get_ticks_usec()
		frame_times_ms.append(float(now_us - prev_us) / 1000.0)
		prev_us = now_us

	var sum_ms: float = 0.0
	for ms: float in frame_times_ms:
		sum_ms += ms
	var avg_ms: float = sum_ms / maxf(1.0, float(frame_times_ms.size()))
	var avg_fps: float = 1000.0 / maxf(0.001, avg_ms)

	var draw_calls: int = int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	var vram_bytes: int = int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED))
	var vram_mb: float = float(vram_bytes) / (1024.0 * 1024.0)

	var vp_img: Image = get_viewport().get_texture().get_image()
	vp_img.save_png(ProjectSettings.globalize_path(out_path))

	var w: int = vp_img.get_width()
	var h: int = vp_img.get_height()
	var step: int = 2
	var sampled: int = 0
	var blown: int = 0
	var sum_r: float = 0.0
	var sum_g: float = 0.0
	var sum_b: float = 0.0
	for py: int in range(0, h, step):
		for px: int in range(0, w, step):
			sampled += 1
			var c: Color = vp_img.get_pixel(px, py)
			sum_r += c.r
			sum_g += c.g
			sum_b += c.b
			if c.r > (250.0 / 255.0) and c.g > (250.0 / 255.0) and c.b > (250.0 / 255.0):
				blown += 1

	var denom: float = float(maxi(1, sampled))
	var blow_pct: float = (float(blown) / denom) * 100.0
	var mr: float = (sum_r / denom) * 255.0
	var mg: float = (sum_g / denom) * 255.0
	var mb: float = (sum_b / denom) * 255.0
	var blue_ratio: float = mb / maxf(1.0, (mr + mg) * 0.5)

	return {
		"file": out_path.get_file(),
		"width": w,
		"height": h,
		"avg_fps": snappedf(avg_fps, 0.01),
		"avg_frame_ms": snappedf(avg_ms, 0.01),
		"draw_calls": draw_calls,
		"vram_mb": snappedf(vram_mb, 0.1),
		"white_blowout_pct": snappedf(blow_pct, 0.001),
		"mean_r": snappedf(mr, 0.1),
		"mean_g": snappedf(mg, 0.1),
		"mean_b": snappedf(mb, 0.1),
		"blue_ratio": snappedf(blue_ratio, 0.001),
	}


func _wait_for_battle_ready(bm: BattleManager) -> void:
	var g: int = 0
	while GameManager.current_state != GameManager.GameState.BATTLE and g < 360:
		await get_tree().process_frame
		g += 1
	var g2: int = 0
	while not bm._waiting_for_player_input and g2 < 360:
		await get_tree().process_frame
		g2 += 1
	# Let camera and idle animations settle
	for _i: int in range(10):
		await get_tree().process_frame


func _run_audit() -> void:
	var out_dir: String = "res://tools/qa_screenshots/remaster_%s" % _mode
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out_dir))

	GameManager.reset_for_new_game()
	GameManager.ultra_graphics = true

	var results: Dictionary = {
		"mode": _mode,
		"renderer": str(RenderingServer.get_current_rendering_method()),
		"adapter": str(RenderingServer.get_video_adapter_name()),
		"captures": {},
	}
	var caps: Dictionary = results["captures"] as Dictionary

	# --- 1. MainWorld Valenfort Battle ---
	var world: MainWorld = MAIN_WORLD_SCENE.instantiate() as MainWorld
	add_child(world)
	for _i: int in range(18):
		await get_tree().process_frame
	if world.player != null:
		world.player.random_encounters_enabled = false

	var bm: BattleManager = world.battle_manager
	var hud: BattleHUD = world.battle_hud

	EventBus.battle_requested.emit()
	await _wait_for_battle_ready(bm)

	# Pause ATB gently during static reference capture so state is deterministic
	bm.set_process(false)
	var prefix: String = "baseline" if _mode == "baseline" else "after"

	world.set_quality_preset(true)
	caps["main_ultra"] = await _measure_and_save("%s/%s_main_ultra.png" % [out_dir, prefix], 30)
	print("[AUDIT:%s] main_ultra: %s" % [_mode, str(caps["main_ultra"])])

	world.set_quality_preset(false)
	caps["main_leve"] = await _measure_and_save("%s/%s_main_leve.png" % [out_dir, prefix], 30)
	print("[AUDIT:%s] main_leve: %s" % [_mode, str(caps["main_leve"])])

	world.set_quality_preset(true)
	for _i: int in range(6):
		await get_tree().process_frame

	if _mode == "after":
		# Extra action captures on MainWorld arena
		var vael: CombatantNode = bm.heroes[0]
		var lyra: CombatantNode = bm.heroes[1] if bm.heroes.size() > 1 else bm.heroes[0]
		var soldado: CombatantNode = bm.enemies[0]
		var lobo: CombatantNode = bm.enemies[1] if bm.enemies.size() > 1 else bm.enemies[0]

		# Physical attack mid-slash (capture right when slash VFX mesh is active)
		if soldado != null and not soldado.is_dead:
			soldado.max_hp = 2000
			soldado.current_hp = 2000
			VFXController.play_effect(world.battle_arena, "spell_slash", vael.get_center_world_pos(), soldado.get_center_world_pos(), 2, {
				"color": Color("#ffba4a"),
				"play_sfx": false,
				"duration": 0.95,
			})
			vael.play_anim("attack")
			vael.global_position = vael.home_position.lerp(soldado.home_position, 0.28)
			for _f: int in range(2):
				await get_tree().process_frame
			caps["physical_attack"] = await _measure_and_save("%s/after_physical_attack.png" % out_dir, 2, 0)
			print("[AUDIT:after] physical_attack: %s" % str(caps["physical_attack"]))
			vael.global_position = vael.home_position
			vael.play_anim("idle")
			for _f: int in range(10):
				await get_tree().process_frame

		# Elemental Magic spell (Boost Lv.2 Fire/Thunder storm mid-impact)
		if lobo != null and not lobo.is_dead:
			lobo.max_hp = 2000
			lobo.current_hp = 2000
			lyra.play_anim("cast")
			VFXController.play_effect(world.battle_arena, "spell_arcane_storm", lyra.get_center_world_pos(), lobo.get_center_world_pos(), 2, {
				"play_sfx": false,
				"force_shadow": true,
				"duration": 1.10,
			})
			for _f: int in range(2):
				await get_tree().process_frame
			caps["magic_spell"] = await _measure_and_save("%s/after_magic_spell.png" % out_dir, 2, 0)
			print("[AUDIT:after] magic_spell: %s" % str(caps["magic_spell"]))
			lyra.play_anim("idle")
			for _f: int in range(12):
				await get_tree().process_frame

		# BREAK shatter capture (deterministic peak frame)
		var brk_target: CombatantNode = bm.enemies[0]
		if brk_target != null and not brk_target.is_dead:
			brk_target.shields = 0
			brk_target.set_broken_state(true)
			var brk_pos: Vector3 = brk_target.get_center_world_pos()
			if bm._visual_director != null:
				bm._visual_director.pulse_break_flash()
			VFXController.play_effect(world.battle_arena, "break_shatter", brk_pos, brk_pos, 2, {
				"play_sfx": false,
				"force_shadow": true,
				"duration": 1.10,
			})
			if hud != null:
				hud.show_phase_banner("BREAK!", Color("#5ad8ff"))
			for _f: int in range(2):
				await get_tree().process_frame
			caps["break_shatter"] = await _measure_and_save("%s/after_break_shatter.png" % out_dir, 2, 0)
			print("[AUDIT:after] break_shatter: %s" % str(caps["break_shatter"]))
			for _f: int in range(12):
				await get_tree().process_frame

		# Limit Break Cut-In & dramatic mood capture (deterministic peak frame)
		vael.set_rim_aura(2.4, Color("#ff6a3a"))
		if bm._visual_director != null:
			bm._visual_director.set_limit_break_mood(true, Color("#ff6a3a"))
		var cutin_sc: PackedScene = load("res://ui/LatentCutIn.tscn") as PackedScene
		var cutin_node: LatentCutIn = cutin_sc.instantiate() as LatentCutIn
		bm.add_child(cutin_node)
		cutin_node.play_cutin("vael", vael.combatant_name, "LÂMINAS DA FENDA SOMBRIA", Color("#ff6a3a"))
		for _f: int in range(3):
			await get_tree().process_frame
		if is_instance_valid(cutin_node) and cutin_node._band != null:
			print("[AUDIT:after] CutIn state: alpha=%.2f pos=%s vis=%s" % [cutin_node._band.modulate.a, str(cutin_node._band.position), str(cutin_node._band.visible)])
		else:
			print("[AUDIT:after] CutIn already freed before capture!")
		caps["limit_break"] = await _measure_and_save("%s/after_limit_break.png" % out_dir, 1, 0)
		print("[AUDIT:after] limit_break: %s" % str(caps["limit_break"]))
		vael.set_rim_aura(0.0)
		if bm._visual_director != null:
			bm._visual_director.set_limit_break_mood(false, Color("#ff6a3a"))
		for _f: int in range(10):
			await get_tree().process_frame

	# Clean exit from MainWorld battle before loading MagitekRuins
	bm._clear_combatants()
	if bm._hud != null:
		bm._hud.end_battle_ui()
	bm._battle_active = false
	Engine.time_scale = 1.0
	world.queue_free()
	for _i: int in range(8):
		await get_tree().process_frame

	# --- 2. MagitekRuins Boss Battle (Colosso Magitek MK-IV) ---
	GameManager.reset_for_new_game()
	GameManager.ultra_graphics = true
	GameManager.set_state(GameManager.GameState.EXPLORATION)

	var ruins: MagitekRuins = RUINS_SCENE.instantiate() as MagitekRuins
	add_child(ruins)
	for _i: int in range(18):
		await get_tree().process_frame
	if ruins.player != null:
		ruins.player.random_encounters_enabled = false

	var rbm: BattleManager = ruins.battle_manager
	rbm.start_boss_battle()
	await _wait_for_battle_ready(rbm)
	rbm.set_process(false)
	ruins.set_quality_preset(true)
	for _i: int in range(8):
		await get_tree().process_frame

	caps["boss_colosso"] = await _measure_and_save("%s/%s_boss_colosso.png" % [out_dir, prefix], 20)
	print("[AUDIT:%s] boss_colosso: %s" % [_mode, str(caps["boss_colosso"])])

	var f: FileAccess = FileAccess.open(ProjectSettings.globalize_path("%s/metrics.json" % out_dir), FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(results, "  ") + "\n")
		f.close()

	Engine.time_scale = 1.0
	rbm._clear_combatants()
	if rbm._hud != null:
		rbm._hud.end_battle_ui()
	ruins.queue_free()
	print("[AUDIT:%s] COMPLETE -> %s/metrics.json" % [_mode, out_dir])
	get_tree().quit(0)
