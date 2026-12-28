extends Node

const MAPS := ["world/AshPort","world/AshPort","world/AshPort","interiors/PilotHouse","interiors/WeaverHouse","world/MainWorld","world/MainWorld","world/MainWorld","interiors/ClockHouse","interiors/GreenHouse"]
const POS := [Vector3(.67,.06,-8.31),Vector3(-9,.06,-17.44),Vector3(9,.06,-17.44),Vector3(-.47,.06,1.11),Vector3(-.47,.06,1.11),Vector3(-42,.06,.26),Vector3(-30,.06,.26),Vector3(-36,.06,7.98),Vector3(-.47,.06,1.11),Vector3(-.47,.06,1.11)]

func _ready() -> void:
	call_deferred("capture")

func capture() -> void:
	var tag := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute("res://tools/qa_screenshots/lanes")
	for i in MAPS.size():
		GameManager.reset_for_new_game()
		GameManager.ultra_graphics = false
		seed(87)
		GameManager.pending_world_pos = POS[i]
		GameManager.has_pending_world_pos = true
		var path := "res://scenes/%s.tscn" % MAPS[i]
		print("Loading ",path)
		var world := (load(path) as PackedScene).instantiate()
		add_child(world)
		world.set_quality_preset(false)
		world.player.random_encounters_enabled = false
		for f in 19:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var dest := "res://tools/qa_screenshots/lanes/%s_%d.png" % [tag,i]
		print(dest," ",world.player.global_position," ",get_viewport().get_texture().get_image().save_png(dest))
		world.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	get_tree().quit()

