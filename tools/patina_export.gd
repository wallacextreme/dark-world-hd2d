extends Node
# Export static triangles in the actual world layout. Blender uses the same
# numeric coordinates as Godot here: the ray tests are independent of up axis.
func _ready() -> void:
	call_deferred("run")

func run() -> void:
	var maps := ["GlacialPeak","MainWorld","AshPort"]
	var centers := [Vector3(-60,1.5,25),Vector3(-.8,0,-.6),Vector3.ZERO]
	for i in 3:
		seed(87)
		GameManager.reset_for_new_game()
		GameManager.ultra_graphics=false
		var world := (load("res://scenes/world/"+maps[i]+".tscn") as PackedScene).instantiate()
		add_child(world)
		var geo := world.get_node("VillageGeometry" if i==1 else "WorldGeometry")
		var file := FileAccess.open("res://tools/patina%d.bin"%i,FileAccess.WRITE)
		var bounds := AABB(centers[i]-Vector3(16,0,11),Vector3(32,10,22))
		for child in geo.find_children("*","MeshInstance3D",true,false):
			var obj := child as MeshInstance3D
			if not obj.is_visible_in_tree() or not obj.mesh: continue
			if obj.mesh is QuadMesh or obj.mesh is PlaneMesh: continue
			if str(obj.name).begins_with("Cutter") or str(obj.name).begins_with("Jet"): continue
			var box := obj.global_transform * obj.get_aabb()
			if box.end.y < centers[i].y+.105 or not bounds.intersects(box): continue
			var transform_local := obj.global_transform
			transform_local.origin-=centers[i]
			var triangles := transform_local * obj.mesh.get_faces()
			file.store_buffer(triangles.to_byte_array())
		print("Static triangles ",maps[i]," ",file.get_length()/36)
		file.close()
		world.queue_free()
		await get_tree().process_frame
	get_tree().quit()
