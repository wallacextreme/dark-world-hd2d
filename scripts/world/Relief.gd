extends RefCounted

const MAPS := preload("res://scripts/world/ReliefMaps.gd").MAPS
const FINISH := preload("res://assets/models/patina/Noise.res")
const GROVE := preload("res://shaders/grove.gdshader")

static func apply(geo: Node3D, doors := {}, accented := false, tower := false) -> void:
	var room := geo.name.begins_with("Room_")
	var key := "room" if room else str(geo.get_parent().name)
	if not room and not MAPS.has(key): return
	preload("res://scripts/world/Understory.gd").new(geo).dress(key,tower,accented)
	preload("res://scripts/world/Lumen.gd").new(geo).place(key,tower,accented)
	var inside := geo.name=="RoomGeometry"
	var warm := inside or tower or key in ["ColosseumArena","OutskirtsRoad"]
	var mat := ShaderMaterial.new()
	mat.shader=preload("res://shaders/relief_floor.gdshader")
	mat.set_shader_parameter("finish",FINISH)
	var profiles := preload("res://scripts/world/Understory.gd").ROOMS
	if profiles.has(key):
		var profile: Array=profiles[key]
		mat.set_shader_parameter("wash",Color(profile[3]))
		mat.set_shader_parameter("source",Vector2(profile[4],-2.47))
	mat.set_shader_parameter("wood",key in ["InteriorInn","SnowInn","GrainMill","PilotHouse","WeaverHouse"])
	mat.set_shader_parameter("damp",key in ["Cistern","BellGrotto","MagitekRuins","WinterGarden","GreenHouse","GlacialPeak"] or (room and not tower))
	mat.set_shader_parameter("tint",Vector3(1,.52,.21) if warm else Vector3(.18,.65,1.))
	mat.set_shader_parameter("indoor",float(inside))
	mat.set_shader_parameter("sand",float(key=="ColosseumArena"))
	if room:
		var p := geo.position
		var span: float = geo.ROOM_SPAN
		mat.set_shader_parameter("bounds",Vector4(p.x-span*.5,p.z-span*.5,span,span))
		mat.set_shader_parameter("procedural",true)
		mat.set_shader_parameter("accents",float(accented))
		var opening := Vector4.ZERO
		var directions := [TerroTypes.Direction.NORTH,TerroTypes.Direction.EAST,TerroTypes.Direction.SOUTH,TerroTypes.Direction.WEST]
		for i in 4: opening[i]=float(doors.has(directions[i]))
		mat.set_shader_parameter("openings",opening)
	else:
		mat.set_shader_parameter("bounds",MAPS[key][0])
		mat.set_shader_parameter("visibility_map",MAPS[key][1])
	var copies := {}
	for child in geo.find_children("*","MeshInstance3D",true,false):
		var obj := child as MeshInstance3D
		if not obj.mesh: continue
		var transform_local := obj.transform
		var parent := obj.get_parent()
		while parent!=geo and parent is Node3D:
			transform_local=parent.transform*transform_local
			parent=parent.get_parent()
		var box := transform_local*obj.get_aabb()
		if key=="GlacialPeak" and box.get_center().x < -37.: continue
		var base := obj.material_override as ShaderMaterial
		if base and base.shader==GROVE:
			if not copies.has(base):
				var copy := base.duplicate() as ShaderMaterial
				copy.set_shader_parameter("relief",FINISH)
				copy.set_shader_parameter("weathered",true)
				copies[base]=copy
			obj.material_override=copies[base]
		if absf(box.end.y)>.039 or minf(box.size.x,box.size.z)<.8: continue
		if obj.material_overlay or str(obj.name).contains("Skirt"): continue
		if obj.name=="SanctuaryDais_Stone" or obj.mesh is BoxMesh or obj.mesh is PlaneMesh or obj.mesh is CylinderMesh:
			obj.material_overlay=mat

