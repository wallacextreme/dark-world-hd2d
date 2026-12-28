extends Node

const MAPS := ["world/OutskirtsRoad","world/MagitekRuins","world/ColosseumArena","terro/TerroSanctuary","dungeon/Cistern","dungeon/BellGrotto","world/GlacialPeak","interiors/InteriorInn","interiors/InteriorLibrary","interiors/InteriorBlacksmith","interiors/CopperMill","interiors/GrainMill","interiors/GreenHouse","interiors/DyeHouse","interiors/ClockHouse","interiors/PilotHouse","interiors/SnowInn","interiors/StarHall","interiors/WeaverHouse","interiors/WinterGarden","terro/TerroFloorScene","terro/TerroFloorScene"]

func _ready() -> void:
	call_deferred("capture")

func capture() -> void:
	var tag := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute("res://tools/qa_screenshots/relief")
	for i in MAPS.size():
		if OS.get_cmdline_user_args().has("sanctuary") and i!=3: continue
		if tag not in ["test","export"] and i not in [0,1,2,3,4,5,6,7,8,9,11,12,20,21]: continue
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
		if tag=="export":
			if i<20: export_geometry(world)
			world.queue_free()
			await get_tree().process_frame
			continue
		if tag=="test":
			await get_tree().process_frame
			await get_tree().process_frame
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
		var dest := "res://tools/qa_screenshots/relief/%s_%d.png" % [tag,i]
		print(dest," ",world.player.global_position," ",get_viewport().get_texture().get_image().save_png(dest))
		world.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	AudioManager.quit_game()

func export_geometry(world: Node) -> void:
	var geo := world.find_child("*Geometry",true,false)
	var path := "res://tools/relief_data/"+str(world.name)
	var file := FileAccess.open(path+".bin",FileAccess.WRITE)
	for obj in geo.find_children("*","MeshInstance3D",true,false):
		if not obj.is_visible_in_tree() or not obj.mesh or obj.mesh is QuadMesh or obj.mesh is PlaneMesh: continue
		var box: AABB = obj.global_transform*obj.get_aabb()
		if box.end.y<.11 or box.position.y>7 or box.end.x < -39: continue
		var faces: PackedVector3Array = obj.global_transform*obj.mesh.get_faces()
		file.store_buffer(faces.to_byte_array())
	print(world.name," ",geo.name," ",file.get_length()/36)
	file.close()
	file=FileAccess.open(path+".txt",FileAccess.WRITE)
	for light in geo.find_children("*","OmniLight3D",true,false):
		if light.global_position.y>.35 and light.light_energy>.25:
			var p: Vector3=light.global_position
			file.store_line("%f %f %f %f"%[p.x,p.y,p.z,light.omni_range])
	file.close()
