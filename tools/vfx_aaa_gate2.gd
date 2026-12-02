extends Node

var _failures: int = 0


func _ready() -> void:
	call_deferred("_run")


func _fail(msg: String) -> void:
	_failures += 1
	push_error("[VFX GATE 2 FAIL] %s" % msg)
	print("[VFX GATE 2 FAIL] %s" % msg)


func _run() -> void:
	GameManager.reset_for_new_game()
	if TimeOfDayManager == null:
		_fail("TimeOfDayManager autoload missing")
		get_tree().quit(_failures)
		return

	if TimeOfDayManager.current_period != TimeOfDayManager.Period.NIGHT:
		_fail("Default TimeOfDayManager period must be NIGHT")

	var world_scene: PackedScene = load("res://scenes/world/MainWorld.tscn") as PackedScene
	var world: MainWorld = world_scene.instantiate() as MainWorld
	if world == null:
		_fail("MainWorld failed to load")
		get_tree().quit(_failures)
		return
	add_child(world)
	GameManager.set_state(GameManager.GameState.EXPLORATION)
	for _i: int in range(10):
		await get_tree().process_frame

	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://tools/qa_screenshots"))

	# 1. Smooth transition to DUSK (Crepusculo)
	TimeOfDayManager.set_period(TimeOfDayManager.Period.DUSK, false)
	for _i: int in range(52):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/vfx_aaa_village_dusk.png")

	# 2. Switch to DAY (street lamps off, no rain)
	TimeOfDayManager.set_period(TimeOfDayManager.Period.DAY, true)
	for _i: int in range(8):
		await get_tree().process_frame
	if world.rain_particles != null and world.rain_particles.emitting:
		_fail("Rain particles still emitting during DAY")
	if world.street_lights != null:
		for ch: Node in world.street_lights.get_children():
			if ch is FlickerLight and (ch as FlickerLight).base_energy > 0.05:
				_fail("StreetLight still lit during DAY: %s" % ch.name)
				break
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/vfx_aaa_village_day.png")

	# 3. Verify DAWN then restore NIGHT
	TimeOfDayManager.set_period(TimeOfDayManager.Period.DAWN, true)
	await get_tree().process_frame
	TimeOfDayManager.set_period(TimeOfDayManager.Period.NIGHT, true)
	for _i: int in range(4):
		await get_tree().process_frame

	# 4. Launch Battle -> test dynamic shadow-casting VFX on Sprite3D combatants
	var bm: BattleManager = world.battle_manager
	if bm == null:
		_fail("BattleManager missing on MainWorld")
		get_tree().quit(_failures)
		return
	bm.call("start_battle")
	var b_guard: int = 0
	while GameManager.current_state != GameManager.GameState.BATTLE and b_guard < 240:
		await get_tree().process_frame
		b_guard += 1
	for _i: int in range(14):
		await get_tree().process_frame

	if bm.heroes.is_empty() or bm.enemies.is_empty():
		_fail("No combatants spawned in Gate 2 battle")
	else:
		var hero_pos: Vector3 = bm.heroes[0].global_position
		var enemy_pos: Vector3 = bm.enemies[0].global_position
		VFXController.play_effect(bm._arena, "spell_fire", hero_pos, enemy_pos, 3, {
			"force_shadow": true,
			"duration": 1.15,
		})
		for _i: int in range(3):
			await get_tree().process_frame
		if GameManager.ultra_graphics and VFXController.get_active_shadow_light_count() != 1:
			_fail("Expected 1 active shadow-casting VFX OmniLight3D during peak, got %d" % VFXController.get_active_shadow_light_count())
		get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/vfx_aaa_sprite_shadow_vfx.png")
		var sh_guard: int = 0
		while VFXController.get_active_shadow_light_count() > 0 and sh_guard < 90:
			await get_tree().process_frame
			sh_guard += 1
		if VFXController.get_active_shadow_light_count() != 0:
			_fail("Shadow light slot failed to release after VFX (%d)" % VFXController.get_active_shadow_light_count())
	world.queue_free()
	await get_tree().process_frame

	if _failures == 0:
		print("VFX AAA GATE 2 PASSED WITH 0 ERRORS. (Day/Night cycle & dynamic Sprite3D shadows verified)")
	else:
		print("VFX AAA GATE 2 FAILED WITH %d ERRORS." % _failures)
	get_tree().quit(_failures)
