extends Node3D

var failures: int = 0

func check(ok: bool, label: String) -> void:
	print("PASS " if ok else "FAIL ", label)
	if not ok:
		failures += 1

func _ready() -> void:
	GameManager.reset_for_new_game()
	GameManager.ultra_graphics = false
	Engine.time_scale = 3.0
	var world := preload("res://scenes/world/MainWorld.tscn").instantiate() as MainWorld
	add_child(world)
	for i in range(18):
		await get_tree().process_frame
	var bm := world.battle_manager
	var hud := world.battle_hud
	EventBus.battle_requested.emit()
	for i in range(1200):
		if bm._waiting_for_player_input:
			break
		await get_tree().process_frame
	if not bm._waiting_for_player_input:
		push_error("Battle timed out")
		get_tree().quit(2)
		return
	Engine.time_scale = 1.0
	bm.set_process(false)
	var hero := hud._active_hero
	var enemy := bm.enemies[0]
	hero.boost_points = 3
	enemy.active_weaknesses.assign([hero.hero_data.get_attack_element()])
	enemy.shields = 3
	hud._on_attack_pressed()
	for i in range(4):
		await get_tree().process_frame
	var button: Button = hud._target_buttons_map[enemy]
	check(button.text.contains("3 → 2"), "single hit")
	check(enemy._shader_mat.get_shader_parameter("target_light") == true, "target light")
	var key := InputEventKey.new()
	key.pressed = true
	key.physical_keycode = KEY_E
	hud._unhandled_input(key)
	hud._unhandled_input(key)
	check(button.text.contains("QUEBRA") and hero.selected_boost == 2, "boost forecast")
	check(hero.boost_points == 3 and enemy.shields == 3, "no spending during preview")
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("res://.godot/qa_tactical/preview.png")
	key.physical_keycode = KEY_Q
	hud._unhandled_input(key)
	check(button.text.contains("3 → 1"), "lower boost")
	hud.shield_step = 2
	hud._refresh_forecast()
	check(button.text.contains("QUEBRA"), "Terro blessing")
	enemy.is_broken = true
	hud._refresh_forecast()
	check(button.text.contains("Vulnerável"), "already broken")
	hud._on_submenu_back()
	check(not enemy._shader_mat.get_shader_parameter("target_light"), "clear light")
	enemy.is_broken = false
	enemy.max_hp = 50000
	enemy.current_hp = enemy.max_hp
	hud.shield_step = 1
	hud._on_attack_pressed()
	await get_tree().process_frame
	hud._unhandled_input(key) # Lower the boost to zero before selecting two BP again.
	key.physical_keycode = KEY_E
	hud._unhandled_input(key)
	hud._unhandled_input(key)
	hud._execute_target_selection(enemy)
	check(hero.boost_points == 1 and hero.selected_boost == 0, "spend exactly two BP")
	var action: Dictionary = bm._action_queue.pop_back()
	await bm._execute_action(action)
	check(enemy.is_broken and enemy.shields == 0, "predicted break matches actual attack")
	# Let hit numbers, particles and camera tweens finish before releasing the arena.
	Engine.time_scale = 3.0
	await get_tree().create_timer(4.0).timeout
	Engine.time_scale = 1.0
	hud.end_battle_ui()
	bm._clear_combatants()
	world.queue_free()
	for player in AudioManager.get_children():
		if player is AudioStreamPlayer:
			player.stop()
			player.stream = null
	await get_tree().create_timer(0.25).timeout
	for frame in range(70):
		await get_tree().process_frame
	print("TACTICAL failures=", failures)
	get_tree().quit(failures)
