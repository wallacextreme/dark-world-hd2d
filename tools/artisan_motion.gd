extends Node

func _ready() -> void:
	call_deferred("record")

func frame(i: int) -> void:
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	image.resize(960,540,Image.INTERPOLATE_LANCZOS)
	image.save_png("res://tools/artisan_frames/%03d.png" % i)

func record() -> void:
	GameManager.reset_for_new_game()
	GameManager.ultra_graphics = false
	DirAccess.make_dir_recursive_absolute("res://tools/artisan_frames")
	seed(87)
	var world := preload("res://scenes/world/OutskirtsRoad.tscn").instantiate() as OutskirtsRoad
	add_child(world)
	world.player.random_encounters_enabled = false
	for i in 10:
		await get_tree().process_frame
	print("Start ", world.player.position)
	for i in 72:
		if i == 28:
			Input.action_press("move_right")
		if i == 55:
			Input.action_release("move_right")
		await frame(i)
		if i >= 32 and i < 54:
			for member in [world.player] + world.player._followers:
				assert(member.sprite.frame >= 4 and member.sprite.frame < 12)
	print("Walk ",world.player.position)
	seed(45)
	EventBus.battle_requested.emit()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for i in 10:
		await get_tree().process_frame
	var bm := world.battle_manager
	bm.set_process(false)
	bm._action_queue.clear()
	bm._ready_hero_queue.clear()
	world.battle_hud.hide_command_menus()
	print("Party ",bm.heroes.size()," enemies ",bm.enemies.size())
	for i in range(72,116):
		if i == 83:
			bm._perform_hero_attack(bm.heroes[0],bm.enemies[0],1)
		await frame(i)
	print("Capture complete")
	get_tree().quit()

