extends Node

const MAPS := ["world/OutskirtsRoad","world/MagitekRuins","world/ColosseumArena","terro/TerroSanctuary","dungeon/Cistern","dungeon/BellGrotto","world/GlacialPeak","interiors/InteriorInn","interiors/InteriorLibrary","interiors/InteriorBlacksmith","interiors/CopperMill","interiors/GrainMill","interiors/GreenHouse","interiors/DyeHouse","interiors/ClockHouse","interiors/PilotHouse","interiors/SnowInn","interiors/StarHall","interiors/WeaverHouse","interiors/WinterGarden","terro/TerroFloorScene","terro/TerroFloorScene"]

func _ready() -> void:
	call_deferred("capture")

func capture() -> void:
	var tag := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute("res://tools/qa_screenshots/lumen")
	for i in MAPS.size():
		if OS.get_cmdline_user_args().size()>1 and not str(i) in OS.get_cmdline_user_args(): continue
		GameManager.reset_for_new_game()
		GameManager.ultra_graphics = false
		seed(87)
		if i >= 20:
			var st := TerroTypes.Structure.TORRE if i == 21 else TerroTypes.Structure.FOSSO
			GameManager.terro_pending_launch = {"structure":st,"floor_num":1}
			GameManager.terro_progress.start_expedition(st,1,54632)
		if i in [4,5,6]:
			GameManager.pending_world_pos=[Vector3(0,.06,.8),Vector3(-30,.06,2),Vector3(0,.06,25.2)][i-4]
			GameManager.has_pending_world_pos=true
		var path := "res://scenes/%s.tscn" % MAPS[i]
		print("Loading ",path)
		var world := (load(path) as PackedScene).instantiate()
		add_child(world)
		world.set_quality_preset(false)
		world.player.random_encounters_enabled = false
		if tag=="test":
			await get_tree().process_frame
			await get_tree().process_frame
			var actors := 0
			for actor in world.find_children("*","Sprite3D",true,false):
				if actor.get_parent() is Player or actor.get_parent() is PartyFollower or actor.get_parent() is NPC:
					actors+=1
					var expected := .62 if world is InteriorScene else 1.
					assert(is_equal_approx(actor.pixel_size,.03*expected))
					assert(is_equal_approx(actor.get_parent().get_node("ContactShadow").scale.x,expected))
			print("SCALE ",i," ",actors)
			var floors := 0
			var props := 0
			for mesh in world.find_children("*","MeshInstance3D",true,false):
				if mesh.material_overlay and mesh.material_overlay is ShaderMaterial and mesh.material_overlay.shader==preload("res://shaders/relief_floor.gdshader"):
					floors+=1
				var mat := mesh.material_override as ShaderMaterial
				if mat and mat.shader==preload("res://shaders/grove.gdshader") and mat.get_shader_parameter("weathered")==true:
					props+=1
			print("CHECK ",i," ",world.name," floors=",floors," props=",props)
			if floors==0 or props==0: push_error("Materials missing "+str(world.name))
			world.set_quality_preset(true)
			await get_tree().process_frame
			world.queue_free()
			await get_tree().process_frame
			continue
		for f in 6:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var dest := "res://tools/qa_screenshots/lumen/%s_%d.png" % [tag,i]
		print(dest," ",world.player.global_position," ",get_viewport().get_texture().get_image().save_png(dest))
		world.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	AudioManager.quit_game()

