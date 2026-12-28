extends Node

const MAPS := ["AshPort","AshPort","AshPort","AshPort","MainWorld","MainWorld","OutskirtsRoad"]
const POS := [Vector3(0,.06,1.4),Vector3(.67,.06,-8.31),Vector3(-16.5,.06,-2.13),Vector3(9,.06,1.7),Vector3(34,.06,1.78),Vector3(34,.06,8.2),Vector3(24.17,.06,1.25)]

func _ready() -> void:
	call_deferred("capture")

func capture() -> void:
	var tag := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute("res://tools/qa_screenshots/harbor")
	for i in MAPS.size():
		GameManager.reset_for_new_game()
		GameManager.ultra_graphics = false
		seed(87)
		GameManager.pending_world_pos = POS[i]
		GameManager.has_pending_world_pos = true
		var path := "res://scenes/world/%s.tscn" % MAPS[i]
		print("Loading ",path)
		var world := (load(path) as PackedScene).instantiate()
		add_child(world)
		world.set_quality_preset(false)
		world.player.random_encounters_enabled = false
		for f in 19:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var dest := "res://tools/qa_screenshots/harbor/%s_%d.png" % [tag,i]
		print(dest," ",world.player.global_position," ",get_viewport().get_texture().get_image().save_png(dest))
		world.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	get_tree().quit()

