extends SceneTree

func _initialize() -> void:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err := doc.append_from_file("res://tools/Understory.glb", state)
	if err != OK:
		quit(1)
		return
	var root_node := doc.generate_scene(state)
	DirAccess.make_dir_recursive_absolute("res://assets/models/understory")
	for node in root_node.find_children("*", "MeshInstance3D", true, false):
		var mesh: ArrayMesh = node.mesh
		var arrays := mesh.surface_get_arrays(0)
		print(node.name, " ", arrays[Mesh.ARRAY_COLOR][0], " ", arrays[Mesh.ARRAY_TEX_UV][0])
		mesh.surface_set_material(0, null)
		var path := "res://assets/models/understory/%s.res" % node.name
		if ResourceSaver.save(mesh, path, ResourceSaver.FLAG_COMPRESS) != OK:
			quit(1)
			return
	root_node.free()
	quit()







