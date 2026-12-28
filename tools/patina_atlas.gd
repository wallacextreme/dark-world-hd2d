extends Node

const MAPS := ["world/GlacialPeak","world/MainWorld","world/AshPort","world/AshPort"]
const POS := [Vector3(-60,1.56,25),Vector3(-.8,.06,2.8),Vector3(0,.06,1.4),Vector3(0,.06,-10.22)]
func _ready() -> void:
	call_deferred("capture")

func capture() -> void:
	var tag := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute("res://tools/qa_screenshots/patina")
	var first := 2 if OS.get_cmdline_user_args().has("port") else 0
	for i in range(first,MAPS.size()):
		if OS.get_cmdline_user_args().has("plaza") and i!=1: continue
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
		var dest := "res://tools/qa_screenshots/patina/%s_%d.png" % [tag,i]
		print(dest," ",world.player.global_position," ",get_viewport().get_texture().get_image().save_png(dest))
		world.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	get_tree().quit()

