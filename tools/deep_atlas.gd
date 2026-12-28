extends Node

const MAPS := ["world/AshPort","dungeon/Cistern","dungeon/Cistern","dungeon/Cistern","dungeon/Cistern","dungeon/Cistern","world/MagitekRuins","terro/TerroFloorScene","terro/TerroFloorScene","dungeon/Cistern"]
const POS := [Vector3(0,.06,-18),Vector3(0,.06,19.4),Vector3(0,.06,.8),Vector3(-18,.06,1.32),Vector3(18,.06,1.32),Vector3(0,.06,-17.15),Vector3(0,.06,15.2)]

func _ready() -> void:
	call_deferred("capture")

func capture() -> void:
	var tag := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute("res://tools/qa_screenshots/deep")
	for i in MAPS.size():
		GameManager.reset_for_new_game()
		GameManager.ultra_graphics = false
		seed(87)
		if i==9:
			GameManager.mark_puzzle_solved("cistern_gate")
			GameManager.pending_world_pos=Vector3(0,.06,-10)
			GameManager.has_pending_world_pos=true
		if i<7:
			GameManager.pending_world_pos=POS[i]
			GameManager.has_pending_world_pos=true
			if i in [5,6]:
				for key in ["cistern_gate","cistern_left","cistern_right"]:
					GameManager.mark_puzzle_solved(key)
		if i in [7,8]:
			var st := TerroTypes.Structure.TORRE if i == 8 else TerroTypes.Structure.FOSSO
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
		var dest := "res://tools/qa_screenshots/deep/%s_%d.png" % [tag,i]
		print(dest," ",world.player.global_position," ",get_viewport().get_texture().get_image().save_png(dest))
		world.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	get_tree().quit()

