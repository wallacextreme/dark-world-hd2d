extends InteriorScene

func _ready() -> void:
	preload("res://scripts/world/ShopStreets.gd").new(room_geo).inside(interactables,str(name),region_id)
	super._ready()
	# Give the rooms distinct wall finishes without modifying shared resources.
	var palette := {"PilotHouse":"789fc9","WeaverHouse":"c18caa","GreenHouse":"779888","ClockHouse":"b18970"}
	for side in ["Back","Left","Right"]:
		var wall := room_geo.get_node("Brick%sWall/Brick%sWallMesh" % [side,side]) as MeshInstance3D
		var surface := wall.material_override.duplicate() as StandardMaterial3D
		surface.albedo_color = Color(palette.get(str(name),"ffffff"))
		wall.material_override = surface
