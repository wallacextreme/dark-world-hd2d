extends SceneTree

func _initialize() -> void:
	var rooms := 0
	var pieces := 0
	var floors := 0
	for st: TerroTypes.Structure in [TerroTypes.Structure.FOSSO, TerroTypes.Structure.TORRE]:
		for fl in range(1,151):
			var f := TerroGenerator.generate_floor(st,fl,54632,"atlas")
			var region := TerroCatalog.get_region_for_floor(st,fl)
			assert(f.validate_graph().get("ok",false))
			for data: Dictionary in f.rooms:
				var node := Node3D.new()
				var north: bool = data["connectors"].has(TerroTypes.Direction.NORTH)
				preload("res://scripts/world/DistrictDetails.gd").new(node).room(region,data["kind"],data["grid_pos"],north)
				assert(node.get_child_count() >= 4)
				for item in node.get_children():
					if item is MeshInstance3D:
						assert(item.mesh != null)
						var bounds: AABB = item.transform * item.get_aabb()
						# No upright ornament may span the open north doorway.
						if north and bounds.end.y > 0.1 and bounds.position.z < -4.25:
							assert(bounds.position.x >= 1.6 or bounds.end.x <= -1.6)
						if bounds.end.y > .1:
							if data["connectors"].has(TerroTypes.Direction.SOUTH) and bounds.end.z > 4.25:
								assert(bounds.position.x >= 1.6 or bounds.end.x <= -1.6)
							if data["connectors"].has(TerroTypes.Direction.WEST) and bounds.position.x < -4.25:
								assert(bounds.position.z >= 1.6 or bounds.end.z <= -1.6)
							if data["connectors"].has(TerroTypes.Direction.EAST) and bounds.end.x > 4.25:
								assert(bounds.position.z >= 1.6 or bounds.end.z <= -1.6)
						pieces += 1
				rooms += 1
				node.free()
			floors += 1
	print("PASS floors ",floors," rooms ",rooms," pieces ",pieces)
	quit()
