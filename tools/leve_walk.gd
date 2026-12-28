extends Node

func _ready() -> void:
	call_deferred("record")

func record() -> void:
	GameManager.reset_for_new_game()
	seed(42)
	var world := preload("res://scenes/world/MainWorld.tscn").instantiate()
	add_child(world)
	world.set_quality_preset(false)
	world.player.random_encounters_enabled = false
	DirAccess.make_dir_recursive_absolute("res://tools/leve_frames")
	for i in 8:
		print("Warmup ", i)
		await get_tree().process_frame
	var origin: Vector3 = world.player.global_position
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/leveqa_vila.png")
	print("Start ",world.player.global_position)
	for i in 60:
		if i % 10 == 0:
			print("Frame ",i)
		if i == 10:
			Input.action_press("move_right")
		if i == 20:
			Input.action_release("move_right")
			Input.action_press("move_up")
		if i == 36:
			Input.action_release("move_up")
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var frame := get_viewport().get_texture().get_image()
		frame.resize(960,540,Image.INTERPOLATE_LANCZOS)
		frame.save_png("res://tools/leve_frames/%03d.png" % i)
	print("End ",world.player.global_position)
	world.player.global_position = origin
	seed(45)
	EventBus.battle_requested.emit()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for i in 35:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/leveqa_combate.png")
	world.set_quality_preset(false)
	for i in 6:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/leveqa_leve.png")
	world.queue_free()
	await get_tree().process_frame
	await get_tree().process_frame
	get_tree().quit()

