extends Node

const MAPS := ["world/MainWorld","interiors/InteriorInn","interiors/InteriorLibrary","interiors/InteriorBlacksmith","world/OutskirtsRoad","world/MagitekRuins","world/ColosseumArena","terro/TerroSanctuary","terro/TerroFloorScene","terro/TerroFloorScene"]

func _ready() -> void:
	call_deferred("capture")

func capture() -> void:
	var tag := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute("res://tools/qa_screenshots/artisan")
	for i in MAPS.size():
		GameManager.reset_for_new_game()
		GameManager.ultra_graphics = false
		seed(87)
		if i >= 8:
			var st := TerroTypes.Structure.TORRE if i == 9 else TerroTypes.Structure.FOSSO
			GameManager.terro_pending_launch = {"structure":st,"floor_num":1}
			GameManager.terro_progress.start_expedition(st,1,54632)
		var path := "res://scenes/%s.tscn" % MAPS[i]
		print("Loading ",path)
		var world := (load(path) as PackedScene).instantiate()
		add_child(world)
		world.set_quality_preset(false)
		world.player.random_encounters_enabled = false
		for f in 19:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var dest := "res://tools/qa_screenshots/artisan/%s_%d.png" % [tag,i]
		print(dest," ",world.player.global_position," ",get_viewport().get_texture().get_image().save_png(dest))
		world.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	get_tree().quit()

