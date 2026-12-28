extends "res://scripts/world/HarborRoutes.gd"

const CISTERN := "res://scenes/dungeon/Cistern.tscn"
const RUINS := "res://scenes/world/MagitekRuins.tscn"
const GREEN := Color("#4befcd")
var rock: Material
var pavement: Material
var rotors: Dictionary = {}


func door(parent: Node3D, x: float, z: float, path: String, spawn: String, title: String) -> void:
	var portal := preload("res://scenes/world/DoorPortal.tscn").instantiate() as DoorPortal
	portal.position = Vector3(x,0,z)
	portal.target_scene = path
	portal.target_spawn_id = spawn
	portal.prompt_text = "[Enter] "+title
	parent.add_child(portal)


func entrance(parent: Node3D, portside: bool) -> void:
	var x := 0.0 if portside else 6.92
	var z := -22.93 if portside else 15.2
	var yaw := 0.0 if portside else -PI*.5
	var mark := Marker3D.new()
	mark.name = "from_cistern"
	mark.position = Vector3(0,.06,-19.82) if portside else Vector3(4.13,.06,15.2)
	root.get_parent().get_node("SpawnPoints").add_child(mark)
	door(parent,x,z,CISTERN,"spawn_port" if portside else "spawn_ruins","Descer à Cisterna das Marés")
	put("FloodArch",x,0,z,.71,yaw).visibility_range_end = 54
	put("TideRose",x-.7 if not portside else x,.046,z+1.18 if portside else z,.92)
	lamp(x-.82 if not portside else x,1.54,z+1.05 if portside else z,GREEN,2.31,5.64)
	shaft(x,z+.28,GREEN,.07)


func masonry(x: float, y: float, z: float, size: Vector3, material: Material) -> void:
	var mi := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size
	mi.mesh = box
	mi.material_override = material
	mi.position = Vector3(x,y,z)
	root.add_child(mi)


func slab(x: float,z: float,w: float,d: float) -> void:
	block(x,z,w,d,true)
	masonry(x,-.49,z,Vector3(w,.98,d),pavement)


func rail(x: float,z: float,w: float,d: float) -> void:
	block(x,z,w,d)
	masonry(x,.14,z,Vector3(w,.28,d),rock)


func chamber(x: float,z: float) -> void:
	slab(x,z,12,12)
	for s in [-1,1]:
		for k in [-1,1]:
			rail(x+s*5.93,z+k*4.0,.24,4.12)
			rail(x+k*4.0,z+s*5.93,4.12,.24)
			put("Basalt",x+s*5.21,-.28,z+k*4.68,.74 if k>0 else 1.28,s*.73)
			put("SeaBloom",x+s*4.47,0,z+k*4.27,.88,s)
		if x!=0 or z!=0:
			if x==0 or signf(x)==s:
				rail(x+s*5.93,z,.24,4.01)
			if z==0 or signf(z)==s:
				rail(x,z+s*5.93,4.01,.24)
		put("Pier",x+s*4.43,0,z-3.48,.99)
		put("Ivy",x+s*4.27,2.61,z-3.19,.71)
		put("Lantern",x+s*4.43,3.07,z-3.24,.81)
		lamp(x+s*4.17,2.81,z-2.72,AMBER,1.89,6.22)
		put("Mycelium",x+s*4.73,0,z+2.95,.73,s)
		border(x+s*3.4,.014,z,7.05,.4,Color("#31616e"),PI/2,.57)
		if z<=0:
			put("Aqueduct",x+s*4.51,-.73,z-7.3,1.09)
	if x == 0 and z == 0:
		put("Seal",x,.017,z,2.88)
		put("TideRose",x,.039,z,2.08)
	elif z < 0:
		put("Compass",x,.028,z,3.38)
	elif z > 0:
		for s in [-1,1]:
			border(s*1.49,.023,z,10.86,.48,Color("#228079"),PI/2,.63)
		put("TideRose",x,.029,z,1.16)
	elif x < 0:
		put("Seal",x,.023,z,2.38)
		for s in [-1,1]:
			put("Tools",x+s*3.23,.62,-4.09,.98)
			put("Freight",x+s*2.93,0,-3.22,.87,.23)
			put("Freight",x+s*3.74,0,-3.18,.68,-.13)
			put("Candles",x+s*2.91,.88,-3.19,.65)
			put("Parapet",x+s*3.39,0,4.78,.87)
			lamp(x+s*2.75,1.14,2.46,AMBER,1.65,5.3)
		put("Derrick",x-4.96,0,-5.26,.91)
	else:
		for s in [-1,1]:
			for j in range(4):
				put("SeaBloom",x+s*(2.21+j*.48),0,-3.29+sin(j)*.42,.78+.26*j,j)
				put("Bracken",x+s*(2.36+j*.48),0,3.81+.32*sin(j),.92,j)
			put("Mycelium",x+s*2.64,0,3.42,.81,s)
			lamp(x+s*2.51,1.45,2.37,GREEN,1.62,5.63)
			put("Ivy",x+s*1.62,4.13,-3.92,.96)
		put("TideRose",x,.021,z,2.16)
		put("LeafFall",x,.036,z+1.65,.9)
		lamp(x,1.68,-.42,GREEN,1.52,5.24)
	lamp(x,3.57,z,MOON,1.92,8.76)


func build(parent: Node3D, materials: DioramaMaterials) -> void:
	rock=materials.mat_stone_wall
	pavement=materials.mat_ruins_floor
	var water := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size=Vector2(124,124)
	var tide := ShaderMaterial.new()
	tide.shader=preload("res://shaders/harbor_water.gdshader")
	tide.set_shader_parameter("subterranean",true)
	tide.set_shader_parameter("weather",preload("res://assets/models/vista/Weather.res"))
	water.mesh=plane
	water.position.y=-.74
	water.material_override=tide
	water.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(water)
	for i in range(-5,6):
		put("Aqueduct",i*5.09,-.83,-26.2,1.2)
		for s in [-1,1]:
			put("Basalt",s*26.32,-.8,i*4.37,1.83,s*.81)
	for s in [-1,1]:
		slab(s*9,0,6,4)
		slab(0,s*9,4,6)
		for j in [-1,1]:
			rail(s*9,j*1.94,6.15,.24)
			rail(j*1.94,s*9,.24,6.15)
			put("SeaBloom",s*9,-.76,j*2.37,.91)
			put("SeaBloom",j*2.37,-.76,s*9,.96)
		border(s*9,.012,0,6.38,.34,Color("#735125"))
		border(0,.012,s*9,6.38,.34,Color("#735125"),PI/2)
		lamp(s*9,1.9,0,GREEN,1.68,5.9)
		lamp(0,1.9,s*9,GREEN,1.68,5.9)
		chamber(s*18,0)
		chamber(0,s*18)
		put("FloodArch",s*18,0,-4.59)
		var rotor := put("Turbine",s*18,2.09,-4.62,1.17)
		rotor.set_instance_shader_parameter("wheel",0.0)
		rotors["cistern_left" if s<0 else "cistern_right"]=rotor
		if s<0:
			put("Chimes",s*21.67,0,-5.32,.78)
		for k in range(3):
			put("Basalt",s*(8.1+k*2.83),-.85,10.34+sin(k),1.51+k*.23,s)
			put("Outcrop",s*(8.32+k*2.83),-.89,10.93+sin(k),1.41,k)
			put("SeaBloom",s*(7.97+k*2.83),-.84,11.37+sin(k),1.22,k)
			put("Basalt",s*(10.1+k*2.27),-.88,-15.1+k*1.97,1.73,s)
		put("Lancet",s*3.41,.17,-23.43,1.18)
		put("Urn",s*2.34,0,-21.81,.87)
		put("Herbs",s*2.34,0,-21.81,.88)
		lamp(s*3.24,2.18,-21.62,Color("#ffab4f"),2.91,6.0)
		shaft(s*18,-3.69,AMBER if s<0 else GREEN,s*.24)
		lamp(s*18,2.74,-3.25,AMBER if s<0 else GREEN,3.65,6.31)
		treasure(parent,s*21.77,2.66,"tidal_cistern","cistern_west" if s<0 else "cistern_east",125)
		put("Chimes",s*3.66,0,-22.69,.84)
		put("FloodArch",s*4.56,0,13.62,.91)
		put("Turbine",s*4.56,1.82,13.61,.76)
	citizen(parent,2.86,17.14,"Mergulhadora Salma","Passei trinta anos conhecendo os canais daqui pelo tato.")
	chamber(0,0)
	put("FloodArch",0,0,-23.45)
	put("Orrery",0,2.87,-23.65,1.04)
	shaft(0,-22.42,GREEN,.03)
	treasure(parent,-3.48,-19.88,"tidal_cistern","cistern_treasury",340)
	door(parent,0,-22.75,RUINS,"from_cistern","Seguir para as Ruínas Magitek")
	door(parent,0,22.6,PORT,"from_cistern","Voltar ao Porto de Cinzas")
	put("Compass",0,.021,22.56,1.21)
	for s in [-1,1]:
		put("Lantern",s*1.48,.74,23.39,.87)
		put("Plinth",s*1.48,0,23.39,.63)
	lamp(0,1.7,22.5,AMBER,1.77,5.61)
	var tablet := preload("res://scenes/dungeon/StoneTablet.tscn").instantiate() as StoneTablet
	tablet.inscription="As rodas das duas galerias movem a comporta. Puxe uma alavanca a oeste e outra a leste. Quando as duas luzes acenderem, siga ao norte."
	tablet.position=Vector3(1.92,0,16.53)
	parent.add_child(tablet)
