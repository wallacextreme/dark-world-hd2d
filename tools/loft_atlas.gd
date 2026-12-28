extends Node

const MAPS := ["world/GlacialPeak","interiors/GrainMill","world/GlacialPeak","interiors/CopperMill","world/GlacialPeak","interiors/WinterGarden","world/GlacialPeak","world/GlacialPeak","dungeon/BellGrotto","dungeon/BellGrotto"]
const POS := [Vector3(-10,.06,25.4),Vector3(-.45,.06,1.21),Vector3(10,.06,25.4),Vector3(-.45,.06,1.21),Vector3(16,.06,24.5),Vector3(-.45,.06,1.21),Vector3(-24, .6,25),Vector3(-34,1.56,25.7),Vector3(-40,.6,0),Vector3(-50,1.56,.71)]
func _ready() -> void:
	call_deferred("capture")

func capture() -> void:
	var tag := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute("res://tools/qa_screenshots/loft")
	var first := 6 if OS.get_cmdline_user_args().has("stairs") else 0
	for i in range(first,MAPS.size()):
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
		var dest := "res://tools/qa_screenshots/loft/%s_%d.png" % [tag,i]
		print(dest," ",world.player.global_position," ",get_viewport().get_texture().get_image().save_png(dest))
		world.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	get_tree().quit()

