extends Node

const MAPS := ["world/GlacialPeak","world/GlacialPeak","interiors/SnowInn","world/GlacialPeak","interiors/StarHall","dungeon/BellGrotto","dungeon/BellGrotto","dungeon/BellGrotto","world/MainWorld","world/AshPort"]
const POS := [Vector3(0,.06,1.64),Vector3(-12,.06,.17),Vector3(-.45,.06,1.21),Vector3(12,.06,.22),Vector3(-.45,.06,1.21),Vector3(.32,.06,12.26),Vector3(-12,.06,1.81),Vector3(0,.06,-12.15),Vector3(-45.6,.06,1.47),Vector3(-15.21,.06,-17.66)]

func _ready() -> void:
	call_deferred("capture")

func capture() -> void:
	var tag := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute("res://tools/qa_screenshots/alpine")
	for i in MAPS.size():
		GameManager.reset_for_new_game()
		GameManager.ultra_graphics = false
		seed(87)
		GameManager.pending_world_pos=POS[i]
		GameManager.has_pending_world_pos=true
		var path := "res://scenes/%s.tscn" % MAPS[i]
		print("Loading ",path)
		var world := (load(path) as PackedScene).instantiate()
		add_child(world)
		world.set_quality_preset(false)
		world.player.random_encounters_enabled = false
		for f in 19:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var dest := "res://tools/qa_screenshots/alpine/%s_%d.png" % [tag,i]
		print(dest," ",world.player.global_position," ",get_viewport().get_texture().get_image().save_png(dest))
		world.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	get_tree().quit()

