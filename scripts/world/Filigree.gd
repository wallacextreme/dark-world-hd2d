extends "res://scripts/world/HarborRoutes.gd"

# Broken pools of reflected window and lantern light on the horizontal paving.
func gleam(x: float,y: float,z: float,width: float,length_z: float) -> void:
	var patch := MeshInstance3D.new()
	var mesh := PlaneMesh.new()
	mesh.size=Vector2(width,length_z)
	var mat := ShaderMaterial.new()
	mat.shader=preload("res://shaders/paving_glint.gdshader")
	mat.set_shader_parameter("weather",preload("res://assets/models/vista/Weather.res"))
	patch.mesh=mesh
	patch.material_override=mat
	patch.position=Vector3(x,y+.016,z)
	patch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	patch.visibility_range_end=31.
	root.add_child(patch)


func stall(x: float,z: float,scale_factor: float,yaw: float) -> void:
	put("Counter",x,0,z,scale_factor,yaw).translate_object_local(Vector3(0,0,.53))
	var trim := put("Valance",x,1.92*scale_factor,z,scale_factor,yaw)
	trim.translate_object_local(Vector3(0,0,1.01))
	gleam(x,0,z+2.42,2.27,4.82)


# Each map keeps its own shader overrides. Other maps retain the base material.
func bounce(area: int) -> void:
	var overrides := {}
	var focus: Vector3=[Vector3(-60,1.5,25),Vector3(-.8,0,-.6),Vector3.ZERO][area]
	for node in root.get_children():
		if not node is MeshInstance3D: continue
		var delta: Vector3=node.position-focus
		if absf(delta.x)>16.5 or absf(delta.z)>10.: continue
		var mat := node.material_override as ShaderMaterial
		if mat==null or mat.shader!=grove_material.shader: continue
		if not overrides.has(mat):
			var copy := mat.duplicate() as ShaderMaterial
			copy.set_shader_parameter("bounced",preload("res://assets/models/vesper/Bounce.res"))
			copy.set_shader_parameter("relief",preload("res://assets/models/patina/Noise.res"))
			copy.set_shader_parameter("bounce_area",area)
			overrides[mat]=copy
		node.material_override=overrides[mat]


func arcade() -> void:
	cobbles(-60,1.5,25,24,16,0)
	put("Enamel",-60,1.561,25,2.63)
	put("ScarletDoor",-60,1.51,20.76,.99)
	for side in [-1,1]:
		put("MakerSign",-60+side*2.4,3.13,21.34,.81,side*.16)
		put("LampStandard",-60+side*3.4,1.5,28.43,1.08).scale=Vector3(.81,1.08,.81)
		flame(-60+side*3.4,5.8,28.43,.58,3.12)
		flame(-60+side*1.13,3.22,21.1,.41,.77)
		bed(-60+side*3.69,1.5,20.98,.76,.18*side)
		bed(-60+side*5.08,1.5,29.43,1.03,-.21*side)
		bed(-60+side*4.07,1.5,30.31,.83,side*.54)
		gleam(-60+side*3.41,1.5,26.72,2.85,6.63)
		gleam(-60+side*6.42,1.5,24.81,2.61,6.47)
	for j in 3:
		var x := -60.+(j-1)*7.23
		var m := .94 if j==2 else 1.
		put("IndigoSlate" if j==1 else "ClaySlate",x,1.5,18.86,m)
		put("ApothecaryBay",x,1.5,18.86+1.89*m,m)
		if j!=1:
			for offset in [-2.1,0.,2.1]:
				put("Skylight",x+offset*m,1.5+4.89*m,18.86+1.84*m,.94*m)
		else:
			for side in [-1,1]:
				put("Wisteria",x+side*2.57,4.32,21.12,.52,side*.33)
		for bay in [-1.98,-.66,.66,1.98]:
			put("Casement",x+bay*m,1.5+2.89*m,18.86+2.19*m,m)
		put("Fanlights",x,1.5,18.86+2.06*m,m)
		put("Festoon",x,1.5+4.51*m,18.86+2.13*m,m)
		lamp(x,5.37,21.86,AMBER,1.14,5.25)
		for k in [-1,1]:
			put("Ivy",x+k*2.56*m,1.5+3.06*m,18.86+2.14*m,.51,k*.28)
			if j==1:
				put("Urn",x+k*1.18,1.5,21.05,.78)
				put("Herbs",x+k*1.18,1.5,21.05,.88)
				gleam(x+k*1.1,1.5,22.18,2.26,4.09)
	for s in [-1,1]:
		put("Urn",-60+s*4.92,1.5,21.15,.74)
		put("Brocade",-60+s*5.81,1.5,20.94,.96,-s*.21)
		put("Lantern",-60+s*5.09,3.43,20.96,.67)
		lamp(-60+s*5.46,3.51,21.52,AMBER,2.46,5.1)
		gleam(-60+s*5.37,1.5,23.62,2.86,6.43)
		gleam(-60+s*3.42,1.5,28.31,3.3,5.1)
		put("FernFan",-60+s*3.39,1.5,20.97,.71,s)
		put("Holly",-60+s*3.88,1.5,20.71,.68,s)
		put("LeafFall",-60+s*3.64,1.526,22.18,1.53,s)
	bounce(0)


func plaza() -> void:
	put("Pediment",-.8,4.64,-5.24,.84)
	put("GuildPortal",-.8,0,-5.29,.91)
	for s in [-1,1]:
		put("MakerSign",-.8+s*5.24,1.35,-2.7,.72,s*.23)
		put("Climber",-.8+s*3.03,0,-4.43,.98)
		put("Wisteria",-.8+s*6.8,3.86,-5.13,.93,s*.4)
		put("ReedBank",-.8+s*5.93,0,5.59,.89,s*.31)
		put("BorderFlowers",-.8+s*2.74,0,-4.18,.65,.27*s)
		put("Viaduct",-.8+s*10.26,.34,-12.63,.97,s*.09).visibility_range_end=52.
		put("OldQuay",-.8+s*12.78,-2.,-21.44,1.05,s*.15).visibility_range_end=57.
	haze(-.8,2.74,-10.9,39.,.4)
	cobbles(-.8,0,-.54,18.1,11.72,1)
	put("Damascene",-.8,.044,-.6,4.46)
	for side in [-1,1]:
		var u: float=-.8+side*3.06
		flame(u,2.57,-4.24,.46,2.49)
		bed(u+side*.69,0,-3.51,.8,side*.23)
		bed(-.8+side*4.9,0,4.89,1.04,side*.56)
		bed(-.8+side*6.1,0,5.07,1.17,-side*.22)
		put("Valance",-.8+side*1.28,2.89,-4.71,.87)
		gleam(-.8+side*4.56,0,1.35,3.32,6.67)
		gleam(-.8+side*1.64,0,3.58,2.12,3.26)
	flame(4.38,1.67,-2.47,.41,1.53)
	flame(-7.17,1.54,-2.79,.4,1.57)
	put("Lilies",-.8,0,-.6)
	stall(-7.17,-3.71,.88,.31)
	stall(4.38,-3.42,1.,-.23)
	for s in [-1,1]:
		var x: float=-.8+s*3.03
		var arbor := put("RoseArch",x,0,-4.63,.98)
		if s<0: arbor.rotation.y=PI
		lamp(x,2.91,-3.42,AMBER,1.94,4.83)
		gleam(x,0,-2.12,2.48,4.66)
		put("Holly",x+s*.85,0,-4.2,.66,s)
		put("FernFan",x+s*.62,0,-4.01,.7,s)
		put("Lantern",x,2.53,-4.51,.66)
		put("LeafFall",x, .026,-2.61,1.15,s)
	gleam(2.46,0,2.02,2.15,4.9)
	gleam(-5.26,0,2.31,2.7,5.74)
	lamp(-.81,1.57,.87,Color("#ffbd6d"),1.09,3.86)
	bounce(1)


func waterfront() -> void:
	for s in [-1,1]:
		put("OldQuay",s*10.2,.29,-34.24,1.32,s*.05).visibility_range_end=66.
		for i in 3:
			put("QuayVault",s*(4.21+i*4.4),-.68,-12.93,.98).visibility_range_end=46.
		for j in 4:
			put("ReedBank",s*(2.53+2.75*j),.09,5.09,.51+.14*cos(j),.08*s)
		put("Hawser",s*7.4,.13,-4.48,.78)
		put("Wisteria",s*10.24,1.78,-2.72,.44,s*.28)
		put("Holly",s*7.59,0,-4.23,.75,s)
		put("FernFan",s*7.08,0,-3.45,.63,s)
		put("Trellis",s*11.51,0,-4.63,.75,s*.44)
		gleam(s*9.14,0,-.97,2.6,5.83)
		lamp(s*5.11,2.93,-3.02,Color("#ffb35a"),2.39,5.97)
	haze(0,2.2,-28.6,69.,.38)
	cobbles(0,0,0,46,10,2)
	put("Enamel",0,.058,0,2.31)
	for i in range(-8,9):
		put("SeaWall",i*2.545,.01,5.06)
	haze(0,2.46,-19.,58.,.22)
	haze(0,1.18,-13.7,52.,.34)
	haze(0,4.46,-23.,67.,.26)
	for k in range(-4,5):
		put("Hawser",k*2.54,0,5.19,1.04)
		put("Seine",k*2.57,-.036,-12.81,.98)
		if k!=0:
			put("Plinth",k*2.57,0,-13.21,.74)
			flame(k*2.57,.86,-13.2,.39,1.24)
	for side in [-1,1]:
		put("Boss",side*4.21,3.57,-3.47,.82)
		put("Boss",side*7.03,3.91,-3.47,.78)
		for j in 3:
			var pier_z := -5.19-j*3.74
			flame(side*1.96,.74,pier_z,.37,1.56)
			gleam(side*1.43,0,pier_z,1.23,3.71)
		put("Tackle",side*4.21,.014,-3.72,.99)
		put("Catch",side*5.73,0,-2.98,.99)
		put("Catch",side*10.78,0,-2.86,1.13)
		flame(side*4.21,2.38,-3.48,.49,4.07)
		flame(side*8.27,1.62,-2.48,.49,3.91)
		flame(side*10.13,1.68,-2.58,.42,2.62)
		put("Gable",side*12.17,-.63,-26.2,1.9).visibility_range_end=55.
		put("Belfry",side*7.09,-.42,-29.12,1.54).visibility_range_end=56.
		for k in 4:
			bed(side*(1.96+k*2.7),.05,4.87,.77,.16*cos(k))
		for j in 3:
			var u: float=side*(1.29+7.74*j)
			flame(u,1.14,4.93,.41,1.08)
			gleam(u,0,3.78,2.49,3.96)
		gleam(side*8.25,0,-.04,3.12,6.01)
		gleam(side*4.02,0,.78,2.85,5.81)
		gleam(side*1.92,0,-2.26,2.61,4.39)
	for s in [-1,1]:
		stall(s*9.15,-3.48,.93,s*.14)
		put("Coil",s*4.02,0,-3.05,.89)
		put("Coil",s*7.61,0,-3.25,.75)
		put("Seine",s*5.14,1.22,-3.17,.83,s*.08)
		put("Lantern",s*4.43,2.02,-3.22,.83)
		lamp(s*4.44,2.2,-2.76,AMBER,2.33,5.51)
		gleam(s*4.48,0,-1.09,2.77,4.7)
		gleam(s*2.52,0,-.45,2.53,6.68)
		put("Rigging",s*8.11,-.62,-11.93,1.28,s*.22).visibility_range_end=45
		put("Rigging",s*17.72,-.62,-13.26,1.64,-s*.41).visibility_range_end=45
	for j in range(-8,9):
		put("Seine",j*2.58,.69,5.11,1.01)
	for j in range(-2,3):
		gleam(j*7.74+1.29,0,4.1,2.23,2.04)
	bounce(2)


func cobbles(x: float,y: float,z: float,w: float,d: float,theme: int) -> void:
	var patch := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size=Vector2(w,d)
	var mat := ShaderMaterial.new()
	mat.shader=preload("res://shaders/gilded_paving.gdshader")
	mat.set_shader_parameter("weather",preload("res://assets/models/vista/Weather.res"))
	mat.set_shader_parameter("relief",preload("res://assets/models/patina/Noise.res"))
	mat.set_shader_parameter("shade_atlas",preload("res://assets/models/patina/Shadow.res"))
	mat.set_shader_parameter("district",theme)
	mat.set_shader_parameter("bounced",preload("res://assets/models/vesper/Bounce.res"))
	patch.mesh=plane
	patch.position=Vector3(x,y+.006,z)
	patch.material_override=mat
	patch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(patch)


func flame(x: float,y: float,z: float,size: float,power: float) -> void:
	put("GasLamp",x,y,z,size)
	var glow := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size=Vector2.ONE*size*3.76
	var halo := ShaderMaterial.new()
	halo.shader=preload("res://shaders/lantern_halo.gdshader")
	glow.mesh=quad
	glow.material_override=halo
	glow.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	glow.position=Vector3(x,y,z+size*.38)
	glow.visibility_range_end=32.
	root.add_child(glow)
	lamp(x,y-.19,z+.33,Color("#ffad58"),power,6.35)


func bed(x: float,y: float,z: float,scale_factor: float,angle: float) -> void:
	var m := put("BorderFlowers",x,y,z,scale_factor,angle)
	m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	m.set_instance_shader_parameter("shelter",.53)



func haze(x: float,y: float,z: float,w: float,density: float) -> void:
	var panel := MeshInstance3D.new()
	var mesh := QuadMesh.new()
	mesh.size=Vector2(w,6.36)
	var mat := ShaderMaterial.new()
	mat.shader=preload("res://shaders/arcade_mist.gdshader")
	mat.set_shader_parameter("weather",preload("res://assets/models/vista/Weather.res"))
	mat.set_shader_parameter("tint",Color("#617bb0"))
	mat.set_shader_parameter("thickness",density)
	panel.mesh=mesh
	panel.material_override=mat
	panel.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	panel.position=Vector3(x,y,z)
	root.add_child(panel)
