extends "res://scripts/world/Tideworks.gd"

const PEAK := "res://scenes/world/GlacialPeak.tscn"
const GROTTO := "res://scenes/dungeon/BellGrotto.tscn"

func passage(parent: Node3D, portside: bool) -> void:
	var x := -17.71 if portside else -47.54
	var z := -18.73 if portside else 0.0
	var mark := Marker3D.new()
	mark.name="from_peak"
	mark.position=Vector3(x+3.48,.06,z)
	root.get_parent().get_node("SpawnPoints").add_child(mark)
	door(parent,x,z,PEAK,"from_quay" if portside else "from_vale","Subir ao Pico Glacial")
	put("Vault",x-.64,0,z,.78,PI*.5)
	put("SnowFir",x-1.68,0,z-2.37,.93)
	put("Drift",x-.31,0,z-1.49,.73)
	put("Lantern",x-.39,2.59,z,.71)
	if not portside:
		for j in range(6):
			put("FirRidge",-54,-.72,-8+j*5.1,1.24,PI*.5)
			put("Outcrop",-49.84,-.33,-4.6+j*3.1,1.16,j)
		put("Summits",-60,-2.6,0,1.61,PI*.5).visibility_range_end=51
	put("WildAsh" if portside else "Rowan",x-2.31,0,z+3.72,.66)
	undergrowth(x-.39,z+1.88,x)
	put("Frost",x-.36,0,z+1.16,.54)
	put("Frost",x-.36,0,z-1.16,.58)
	put("Compass",x,.038,z,1.12)
	lamp(x+.12,2.12,z,MOON,2.4,4.69)


func climate(materials: DioramaMaterials, cave: bool) -> void:
	rock = materials.mat_stone_wall
	var rime := ShaderMaterial.new()
	rime.shader=preload("res://shaders/rime.gdshader")
	rime.set_shader_parameter("weather",preload("res://assets/models/vista/Weather.res"))
	rime.set_shader_parameter("underground",cave)
	pavement=rime
	var snow := CPUParticles3D.new()
	var flake := QuadMesh.new()
	flake.size=Vector2(.044,.044)
	var mat := StandardMaterial3D.new()
	mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color=Color("#bee5ff")
	mat.billboard_mode=BaseMaterial3D.BILLBOARD_ENABLED
	flake.material=mat
	snow.mesh=flake
	snow.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	snow.amount=520 if cave else 1450
	snow.lifetime=6
	snow.preprocess=6
	snow.emission_shape=CPUParticles3D.EMISSION_SHAPE_BOX
	snow.emission_box_extents=Vector3(19,1,24) if cave else Vector3(32,1,12)
	snow.position=Vector3(0,7,0)
	snow.direction=Vector3(.26,-1,0)
	snow.spread=21
	snow.gravity=Vector3(.02,-.11,0)
	snow.initial_velocity_min=1.17
	snow.initial_velocity_max=1.81
	snow.scale_amount_min=.36
	snow.scale_amount_max=1.36
	root.get_parent().get_node("Player").add_child(snow)
	snow.local_coords=false
	var sun := root.get_parent().get_node("DirectionalLight3D") as DirectionalLight3D
	sun.directional_shadow_max_distance=45.
	sun.shadow_normal_bias=.62
	sun.shadow_bias=.036
	sun.shadow_blur=1.48


func village_peak(parent: Node3D) -> void:
	slab(0,0,54,16)
	mill_quarter(parent)
	block(0,-6.66,54,.25)
	for j in range(-2,3):
		put("Summits",j*24,-1,-22,1.2).visibility_range_end=66
	for i in 16:
		var x := -29.0+i*3.87
		put("SnowFir",x,-.45,-12+sin(i),1.44+.53*cos(i),i).visibility_range_end=46
		if absf(x)<3.6: continue
		put("Drift",x,0,7.41,.81+.25*cos(i),i*.13)
		put("Fence",x,0,7.82,1.26)
	for s in [-1,1]:
		block(s*26.83,0,.29,16)
		crossing(parent,s*25.53,VILLAGE if s>0 else PORT,"from_peak","Voltar a Valenfort" if s>0 else "Voltar ao Porto de Cinzas")
		var x: float = s*12.
		var inn: bool = s<0
		if inn:
			put("Lodge",x,0,-6.06)
			put("Lantern",x-.94,2.26,-5.49,.74)
		else:
			put("Dome",x,0,-8.25)
			lamp(x+.48,4.1,-5.51,MOON,2.77,5.81)
		door(parent,x,-5.11,"res://scenes/interiors/"+("SnowInn" if inn else "StarHall")+".tscn","spawn_door","Entrar na Hospedaria" if inn else "Entrar no Observatório")
		block(x,-6.14,5.68,.96)
		lamp(x,2.28,-4.35,AMBER,3.45,7.4)
		put("Seal",x,.018,-2.76,1.47)
		put("LogHouse",s*20.43,0,-6.83,.98,-s*.21)
		put("Belfry",s*5.96,0,-8.11,.93)
		put("Pennants",s*16.03,0,-2.66,.89)
		for t in [3.4,8.12,15.84,24.22]:
			put("Rowan" if t==8.12 or (s>0 and t==15.84) else "SnowFir",t*s,0,-5.26,.87+.21*sin(t),s*t)
			undergrowth(t*s,-4.42,t)
			block(t*s,-5.26,.65,.63)
			put("Drift",t*s,0,-4.93,.97)
		for t in [6.89,17.52,22.0]:
			put("Drift",t*s,0,4.91,.81)
			put("Sedge",t*s,0,4.36,.61)
		lamppost(s*9.36,-2.39)
		lamppost(s*19.97,2.68)
		put("Market",s*7.35,0,5.83,.89,PI)
		block(s*7.35,5.83,2.52,1.17)
		lamp(s*7.35,1.86,4.95,AMBER,2.37,6.04)
		put("Frost",s*2.17,0,-5.53,1.16,s)
		put("SnowFir",s*15.31,0,6.77,.79)
		block(s*15.31,6.77,.62,.61)
	for s in [-1,1]:
		put("Parapet",s*4.88,0,5.73,.87)
		put("Drift",s*4.88,.59,5.73,.61)
		put("Cellar",s*9.53,0,5.68,.81,-s*.34)
		block(s*9.53,5.68,1.77,.78)
		put("Flax",s*4.32,0,5.31,.74,s)
		put("Lantern",s*4.32,1.11,5.62,.71)
		lamp(s*4.32,1.43,4.89,AMBER,1.31,4.37)
		for j in range(4):
			put("Sedge",s*(5.28+j*4.72),0,-3.68,.67,j)
			put("LeafFall",s*(4+j*5.11),.014,-1.35,.67,j)
	put("FloodArch",0,0,-6.38)
	put("TideRose",0,.02,0,2.21)
	door(parent,0,-5.65,GROTTO,"threshold","Explorar a Gruta dos Sinos")
	lamp(0,2.63,-5.36,MOON,3.72,6.18)
	shaft(0,-6.12,MOON,.09)
	citizen(parent,2.47,-2.19,"Vigia Ema","O sino do poente responde primeiro. Procure a inscrição na entrada da gruta para descobrir os outros dois.","dialogue",true)
	citizen(parent,-6.76,3.86,"Téo","Siga pela ponte ao sul até o Bairro dos Moinhos. O arco do poente leva às docas e o do nascente, à feira dos artesãos.")
	treasure(parent,21.81,5.59,"glacial_peak","peak_sleigh",140)


func grotto(parent: Node3D) -> void:
	# Two galleries around a deep central crevasse, with an isolated vault to the north.
	citizen(parent,2.88,11.36,"Guarda Oto","Do lado de fora a neve abafa os passos. Aqui um sussurro atravessa a gruta.","dialogue",true)
	slab(0,12,32,8)
	slab(0,-12,32,8)
	slab(0,-20,8,8)
	rail(0,15.98,32,.34)
	rail(0,-23.94,8,.31)
	for s in [-1,1]:
		slab(s*12,0,8,16)
		if s>0: rail(s*15.95,0,.29,32)
		else: root_garden(parent)
		rail(s*8.03,0,.24,16)
		rail(0,s*8.03,16,.24)
		rail(s*10,-15.94,12,.28)
		rail(s*3.94,-20,.29,8)
		for j in range(10):
			var z := j*3.47-15.4
			if s<0 and absf(absf(z)-6)<2.62: continue
			var spire := put("Basalt",s*17.12,-.83,z,1.56+.52*sin(j),j)
			if s<0:
				spire.scale.y=.57
				spire.scale.x=.87
			put("Frost",s*15.26,0,z,.73+.41*cos(j),j)
		for j in range(5):
			put("Frost",s*7.22,-1.3,j*3.29-6.52,.93,j)
			put("Basalt",s*6.33,-3.22,j*3.37-6.93,1.15,j)
		for k in [-1,1]:
			var x: float=s*12
			var z: float=k*12
			put("Seal",x,.02,z,2.63)
			put("Frost",s*14.48,0,z-2.25,.88)
			put("Drift",s*14.31,0,z-1.91,.71)
			put("Pier",s*9.08,0,z-2.81,.93)
			put("Lantern",s*9.08,2.98,z-2.63,.71)
			lamp(s*9.19,2.46,z-1.95,AMBER,2.69,7.73)
			if k<0: treasure(parent,s*13.37,-13.11,"bell_grotto","bell_west" if s<0 else "bell_east",115)
		put("TideRose",s*12,.019,0,2.27)
		put("FloodArch",s*12,0,-3.46,.89).name = "WestArch" if s<0 else "EastArch"
		if s<0:
			put("Chimes",s*12,.17,-3.21,.96)
			put("Freight",-14.26,0,-1.26,.88,.23)
			lamp(-13.15,1.61,-2.02,AMBER,1.69,5.03)
		else:
			put("SeaBloom",10.25,0,-2.13,1.23)
			put("SeaBloom",13.93,0,-2.73,1.32)
			put("Ivy",12.94,3.76,-3.06,.86)
			lamp(12.34,1.74,-2.83,GREEN,1.66,5.46)
		put("Chimes",s*4.41,.09,-15.35,.96)
		put("SeaBloom",s*4.34,0,8.55,.91)
		put("Frost",s*5.61,-2.99,.43,1.78,s)
		shaft(s*5.08,-3.26,MOON,s*.14)
		put("Frost",s*2.91,0,-21.09,1.41,s)
		lamp(s*2.47,1.85,-20.8,MOON,2.88,6.1)
		put("Lancet",s*2.16,0,-23.7,.91)
		for z in [-6.22,6.23]:
			put("Mycelium",s*9.18,0,z,.84)
			lamp(s*9.09,1.67,z,MOON,1.48,6.53)
	for j in range(9):
		put("Basalt",j*4.45-17.8,-1.68,-26,2.24,j)
		put("Frost",j*3.68-14.72,-.46,-18.87 if abs(j-4)>1 else -24.9,1.48,j)
		put("Frost",j*1.73-6.92,-1.61,6.94,.97,j)
	for j in range(6):
		put("Basalt",-6.42+j*2.54,-3.73,-6.41,1.51,j)
		put("Frost",-6.31+j*2.52,-1.91,-5.86,1.26,j)
	masonry(0,-4.5,0,Vector3(92,.44,92),pavement)
	put("Compass",0,.02,11.91,2.53)
	put("Compass",0,.02,-12.03,2.35)
	put("FloodArch",0,0,-16.06,1.06).name="VaultArch"
	for s in [-1,1]:
		rail(s*3.01,-16,2.02,.45)
		put("Lantern",s*1.57,.94,15.39,.82)
		put("Plinth",s*1.57,0,15.39,.88)
		put("Frost",s*5.87,0,8.75,.77)
	lamp(0,2.76,13.77,AMBER,2.26,6.8)
	lamp(0,2.86,-13.98,MOON,2.16,7.31)
	put("Orrery",0,2.29,-23.12,1.42)
	shaft(0,-22.12,MOON,-.14)
	treasure(parent,0,-21.55,"bell_grotto","bell_vault",420)
	door(parent,0,15.02,PEAK,"from_grotto","Sair para o Pico Glacial")
	var hint := preload("res://scenes/dungeon/StoneTablet.tscn").instantiate() as StoneTablet
	hint.inscription="O poente canta primeiro. O sino junto à entrada responde. O nascente dá a última nota. Toque os três nessa ordem para abrir a câmara ao norte."
	hint.position=Vector3(-2.49,0,10.15)
	parent.add_child(hint)

func undergrowth(x: float,z: float,seed_value: float) -> void:
	put("Holly",x,0,z,.62+.18*sin(seed_value),seed_value)
	for j in 3:
		var a := seed_value+j*2.4
		put("FernFan",x+.8*cos(a),0,z+.49*sin(a),.44+.23*cos(3*a),a)


func mill_quarter(parent: Node3D) -> void:
	# A raised walk across the meltwater, opening onto the lower bank.
	for s in [-1,1]:
		block(s*14.5,7.93,25,.25)
		rail(s*1.98,12,.23,8.16)
		rail(s*12,16.07,20,.23)
		if s>0:
			rail(21.93,24,.23,16)
		else:
			rail(-21.93,19.5,.23,7)
			rail(-21.93,29.5,.23,5)
			terrace(parent,false)
		for j in 5:
			var z := 8.17+j*1.91
			put("Plinth",s*1.94,0,z,.54)
			if j%2==0:
				put("Lantern",s*1.94,.63,z,.69)
				lamp(s*1.94,1.24,z,AMBER,1.45,4.73)
	slab(0,12,4,8)
	slab(0,24,44,16)
	rail(0,31.94,44,.24)
	var water := ShaderMaterial.new()
	water.shader=preload("res://shaders/millstream.gdshader")
	water.set_shader_parameter("grain",preload("res://assets/models/vista/Weather.res"))
	masonry(0,-1.38,12,Vector3(68,.18,8),water)
	for j in 15:
		var x := (j-7)*3.25
		if absf(x)>2.5:
			put("Basalt",x,-2.63,8.21,.81+.21*cos(j),j)
			put("Outcrop",x,-1.48,15.71,1.03,j)
		put("Outcrop",x,-.24,32.13,1.2,j)
		if j%2==1: undergrowth(x,30.77,j)
	for s in [-1,1]:
		var m := 1. if s<0 else .81
		put("Mill",s*10.,0,18.64,m)
		put("Lantern",s*2.76,1.03,7.39,.96)
		put("Plinth",s*2.76,0,7.39,.93)
		lamp(s*2.76,1.33,7.33,AMBER,2.42,5.21)
		put("Pennants",s*4.81,0,7.62,.75)
		put("Freight",s*12.61,0,21.12,.76,s*.29)
		put("Flax",s*11.72,0,20.93,.84)
		put("LeafFall",s*5.87,.018,26.49,1.55,s)
		put("Flax",s*3.22,0,29.42,.86)
		undergrowth(s*3.81,29.63,s)
		put("Lantern",s*3.42,.76,29.49,.71)
		put("Plinth",s*3.42,0,29.49,.69)
		lamp(s*3.42,1.4,29.47,AMBER,2.23,5.65)
		put("Sails",s*10.,4.6*m,18.64+2.36*m,m)
		block(s*10.,18.35,4.,4.71)
		lamp(s*10.,2.47,21.53,AMBER,3.27,7.42)
		put("GlassArcade" if s>0 else "WeaverHouse",s*17,0,18.66,1.04)
		block(s*17,18.42,5.91,4.57)
		lamp(s*17,2.18,21.11,GREEN if s>0 else AMBER,2.26,6.42)
		for t in [4.82,13.41,20.73]:
			put("Rowan" if t==4.82 else "WildAsh",s*t,0,18.76,.94+.13*sin(t),t)
			block(s*t,18.76,.97,.92)
			shade(s*t,0,19.46,4.64,3.93)
			undergrowth(s*t,19.65,t)
			put("LeafFall",s*t,.014,21.82,1.57,t)
			put("Parapet",s*t,0,30.51,.83)
		lamppost(s*6.76,22.46)
		put("Cellar",s*8.74,0,29.37,.91,s*.51)
		block(s*8.74,29.37,1.96,.98)
		put("Market",s*14.51,0,29.92,.97,PI)
		block(s*14.51,29.92,2.71,1.32)
		lamp(s*14.51,1.81,28.87,AMBER,2.54,5.44)
		put("Pennants",s*17.15,0,22.17,.91)
		for j in 6:
			if s<0 and j>0: continue
			put("FirRidge",s*25.56,-2.,16+j*3.64,1.16,PI*.5)
	var shops := ["GrainMill","CopperMill","WinterGarden"]
	for i in 3:
		var x := float([-10,10,17][i])
		var shop: String = shops[i]
		var z := float([20.81,20.43,20.66][i])
		put(["RedEntry","BlueEntry","LeafEntry"][i],x,0,z,.91 if i==1 else 1.)
		door(parent,x,21.23,"res://scenes/interiors/"+shop+".tscn","spawn_door",["Entrar no Moinho do Trigo","Entrar no Moinho de Cobre","Entrar na Estufa"][i])
		put("Seal",x,.028,21.97,1.14)
		shade(x,0,20.73,5.7 if i==2 else 4.4,3.47)
		for side in [-1,1]:
			put("Lantern",x+side*.76,1.39,z+.12,.54)
			put("Flax" if i<2 else "FernFan",x+side*1.29,0,z+.12,.58)
		if i==1: put("Spur",x,2.26,20.19,.34)
	put("Enamel",0,.046,25,2.87)
	for sign_side in [-1,1]:
		put("BorderFlowers",sign_side*4.41,0,27.54,.82,sign_side*.53)
		put("FernFan",sign_side*4.92,0,27.35,1.03,sign_side)
	citizen(parent,2.46,23.18,"Moleira Lia","A corrente quente deixa este lado da ponte livre de neve. As raízes daqui chegam até as galerias a oeste da Gruta dos Sinos.")
	treasure(parent,-19.7,28.45,"glacial_peak","mill_yarn",155)
	treasure(parent,19.39,22.36,"glacial_peak","mill_glass",165)


func root_garden(parent: Node3D) -> void:
	# Two distinct links to the western gallery, separated by a ravine.
	rail(-15.95,0,.29,8)
	slab(-30,0,16,24)
	rail(-37.94,-7,.29,10)
	rail(-37.94,7,.29,10)
	terrace(parent,true)
	rail(-22.06,0,.23,8)
	for s in [-1,1]:
		rail(-15.95,s*12,.29,8)
		slab(-19,s*6,6,4)
		rail(-19,s*4,6,.24)
		rail(-19,s*8,6,.24)
		rail(-22.06,s*10,.24,4)
		rail(-30,s*11.95,16,.24)
		put("TideRose",-19,.018,s*6,1.38)
		put("Pier",-21.71,0,s*6-1.77,.81)
		put("Lantern",-21.71,2.58,s*6-1.67,.86)
		lamp(-21.56,2.32,s*6,AMBER,2.13,6.2)
		put("SeaBloom",-16.44,0,s*6-1.69,.91)
		lamp(-16.5,1.71,s*6,GREEN,1.85,5.3)
		if s<0: put("Vault",-30,0,s*11.74,1.14)
		if s<0: put("Chimes",-30,.17,s*11.52,.93)
		put("SeaBloom",-30+s*1.77,0,-9.82,1.18)
		lamp(-30+s*1.75,1.54,-9.31,GREEN,2.42,5.72)
		for j in 5:
			var x := -37+j*3.52
			put("Basalt",x,-1.3,s*13.36,1.89+.51*cos(j) if s<0 else .64,j)
			if j!=2 and s<0:
				put("WildAsh",x,-.35,s*12.83,.81+.16*sin(j),j)
				undergrowth(x,s*10.97,j)
	for j in 8:
		var z := j*3.18-11.2
		if absf(z)<3.8: continue
		put("Basalt",-39.1,-1.1,z,.54 if z>0 else 1.63,j)
		put("Frost",-38.03,-.23,z,.41 if z>0 else .88,j)
		put("Mycelium",-36.96,0,z,.87)
		if j%2==0: lamp(-36.45,1.63,z,GREEN,1.67,5.7)
	shade(-30,0,-2.1,6.33,4.78)
	put("Rowan",-30,0,-3.02,1.29).name="GardenTree"
	block(-30,-3.02,1.21,1.22)
	put("TideRose",-30,.042,1.62,2.13)
	for bank in [-1,1]:
		put("Mycelium",-30+bank*3.82,0,2.91,.68,bank)
		put("SeaBloom",-30+bank*3.13,0,3.34,.77,bank)
	lamp(-30,3.63,-1.33,AMBER,2.39,8.9)
	shaft(-30,-2.93,AMBER,.16)
	for s in [-1,1]:
		undergrowth(-30+s*1.1,-2.81,s)
		put("SeaBloom",-30+s*2.47,0,-3.36,1.28,s)
		put("Lancet",-30+s*3.41,0,-9.63,1.23)
		lamp(-30+s*2.47,1.68,-3.24,GREEN,2.37,5.49)
		put("LeafFall",-30+s*1.32,.015,-.56,1.32,s)
	treasure(parent,-30,-9.26,"bell_grotto","roots_choir",235)
	treasure(parent,-35.36,6,"bell_grotto","roots_spring",178)


func shade(x: float,y: float,z: float,w: float,depth: float) -> void:
	var patch := MeshInstance3D.new()
	var surface := PlaneMesh.new()
	surface.size=Vector2(w,depth)
	var ink := ShaderMaterial.new()
	ink.shader=preload("res://shaders/loft_shadow.gdshader")
	patch.mesh=surface
	patch.material_override=ink
	patch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	patch.position=Vector3(x,y+.014,z)
	root.add_child(patch)


func terrace(parent: Node3D,cave: bool) -> void:
	var start := -38. if cave else -22.
	var z := 0. if cave else 25.
	var h := 1.5
	var x := start-12.
	# A continuous collision surface under twelve shallow treads.
	var slope := block(start-3.,z,sqrt(36.+h*h),4.,true)
	slope.rotation.z=-atan(h/6.)
	slope.position=Vector3(start-3.,h*.5,z)-slope.basis.y*.25
	for j in 12:
		var level := (j+.5)*h/12.
		masonry(start-.25-j*.5,level-1.1,z,Vector3(.502,2.2,4),rock)
		for s in [-1,1]:
			masonry(start-.25-j*.5,level+.12,z+s*1.93,Vector3(.502,.29,.19),rock)
	if not cave:
		for i in 5:
			put("Outcrop",start-i*1.39,-.79,z+2.69,.92,i)
			put("FernFan",start-i*1.39,-.16,z+2.68,.84,i)
	var deck := block(x,z,12,12,true)
	deck.position.y+=h
	masonry(x,h-1.32,z,Vector3(12,2.64,12),pavement)
	for side in [-1,1]:
		block(x-5.94,z+side*4,.23,4)
	arcade_wing(parent,x-26,z,cave)
	for s in [-1,1]:
		block(start-3.,z+s*1.96,6.1,.22)
		block(x+5.94,z+s*4,.22,4.1)
		block(x,z+s*5.96,12,.22)
		masonry(x,h+.16,z+s*5.95,Vector3(12,.32,.22),rock)
		for j in 3:
			var px := start-.22-j*2.76
			var py := (start-px)*.25
			put("Plinth",px,py,z+s*1.88,.68)
			put("Lantern",px,py+.72,z+s*1.88,.74)
			if j==1: lamp(px,py+1.32,z+s*1.88,MOON if cave else AMBER,2.4,5.65)
		put("Lancet" if cave else "Gable",x+s*4.12,h,z-5.35,1.1).cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		put("SeaBloom" if cave else "Holly",x+s*3.39,h,z-3.44,1.13)
		put("Parapet",x+s*3.59,h,z+5.71,1.05)
		lamp(x+s*3.14,h+1.92,z-3.17,GREEN if cave else AMBER,2.46,6.1)
	for j in 6:
		if j<2:
			put("Basalt" if cave else "WildAsh",x-8.62,-.48,z-8+j*2.82,1.21,PI*.5)
		put("Frost" if cave else "WildAsh",x-6+j*2.55,h-.27,z-7.4,1.28,j)
	if cave:
		put("FloodArch",x,h,z-5.81,1.17)
		put("Orrery",x,h+2.56,z-5.28,1.42)
		shaft(x,z-4.41,GREEN,.12)
	else:
		put("Belfry",x,h,z-6.52,1.07)
		put("Pennants",x,h,z-3.61,1.18)
		put("Roofline",x,h-1,z-12,1.31).visibility_range_end=47
		put("Trellis",x-5.13,h,z+4.43,.79,PI*.5)
	shade(x,h,z-4.69,9.1,4.88)
	mist(x,3.48,z-6.39,cave,28.,.38)
	put("Compass",x,h+.021,z,2.42)
	shade(x,h,z-3.32,3.08,2.35)
	var chest := preload("res://scenes/world/TreasureChest.tscn").instantiate() as TreasureChest
	chest.position=Vector3(x,h,z-3.36)
	chest.chest_id="roots_planet" if cave else "mill_belfry"
	chest.region_id="bell_grotto" if cave else "glacial_peak"
	chest.gold_reward=265 if cave else 135
	parent.add_child(chest)
	lamp(x,h+1.72,z-2.89,AMBER,1.34,4.46)

func mist(x: float,y: float,z: float,cave: bool,width: float,density: float) -> void:
	var sheet := MeshInstance3D.new()
	var mesh := QuadMesh.new()
	mesh.size=Vector2(width,7.)
	var mat := ShaderMaterial.new()
	mat.shader=preload("res://shaders/arcade_mist.gdshader")
	mat.set_shader_parameter("weather",preload("res://assets/models/vista/Weather.res"))
	mat.set_shader_parameter("tint",Color("#327886") if cave else Color("#5968a0"))
	mat.set_shader_parameter("thickness",density)
	sheet.mesh=mesh
	sheet.material_override=mat
	sheet.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sheet.position=Vector3(x,y,z)
	root.add_child(sheet)


func high_floor(x: float,z: float,w: float,depth: float) -> void:
	block(x,z,w,depth,true).position.y+=1.5
	masonry(x,.11,z,Vector3(w,2.78,depth),pavement)


func high_chest(parent: Node3D,x: float,z: float,key: String,cave: bool) -> void:
	var box := preload("res://scenes/world/TreasureChest.tscn").instantiate() as TreasureChest
	box.position=Vector3(x,1.5,z)
	box.chest_id=key
	box.region_id="bell_grotto" if cave else "glacial_peak"
	box.gold_reward=330 if cave else 155
	parent.add_child(box)
	shade(x,1.5,z,1.77,1.23)
	lamp(x,3.02,z+.39,AMBER,1.71,4.8)


func arcade_wing(parent: Node3D,x: float,z: float,cave: bool) -> void:
	var h := 1.5
	high_floor(x+16,z,8,4)
	high_floor(x,z,24,16)
	block(x-11.94,z,.23,16)
	block(x,z+7.94,24,.23)
	for s in [-1,1]:
		block(x+11.94,z+s*5,.23,6)
		block(x+16,z+s*1.94,8,.23)
		masonry(x+16,h+.16,z+s*1.94,Vector3(8,.32,.25),rock)
		for j in 3:
			var px := x+12.27+j*3.71
			put("Plinth",px,h,z+s*1.92,.84)
			put("Lantern",px,2.28,z+s*1.92,.87)
			lamp(px,2.82,z+s*1.85,GREEN if cave else AMBER,1.64,4.57)
		put("Pier",x+s*10.96,h,z-4.39,1.06)
		put("Lantern",x+s*10.96,h+3.38,z-4.17,.83)
		put("Parapet",x+s*4.48,h,z+7.63,1.21)
		put("Holly" if not cave else "SeaBloom",x+s*4.23,h,z+6.86,.94)
		shade(x+s*4.44,h,z+6.96,3.51,2.27)
		lamp(x+s*9.93,h+2.3,z-3.68,AMBER,2.34,6.)
		for j in 3:
			put("Outcrop" if not cave else "Basalt",x+13.5+j*2.67,-1.93,z+s*2.4,.81,j)
	put("TideRose" if cave else "Compass",x,h+.026,z,2.57)
	for side in [-1,1]:
		put("LeafFall" if not cave else "Seal",x+side*4.62,h+.017,z-.67,1.14,side*.52)
	mist(x+13,1.7,z-5.86,cave,24.,.32)
	mist(x,4.41,z-9.27,cave,39.,.48)
	for j in 7:
		put("Basalt" if cave else "FirRidge",x-13.92,-1.33,z-10+j*3.13,1.28,PI*.5)
	if cave:
		moon_cloister(parent,x,z)
		return
	block(x,z-7.94,24,.23)
	put("Roofline",x+17,-.9,z-10.28,1.12).visibility_range_end=47.
	for j in 4:
		put("Outcrop",x+12.9+j*2.2,-1.15,z-7.38,1.52,j)
		put("WildAsh",x+12.9+j*2.2,-1.02,z-7.38,.64+.28*cos(j),j)
	put("Pennants",x+16,h,z-1.93,.84)
	for j in 3:
		var px := x+(j-1)*7.23
		put("Dyers" if j==1 else "SilkHall",px,h,z-6.14,1. if j<2 else .94)
		block(px,z-6.13,5.76,3.67)
		put("LeafEntry" if j==1 else "BlueEntry",px,h,z-5.27,.91)
		shade(px,h,z-4.19,7.64,3.79)
		lamp(px,3.84,z-3.48,AMBER if j!=2 else MOON,2.67,6.84)
		for side in [-1,1]:
			put("Flax",px+side*2.18,h,z-3.85,.94,j)
			put("Lantern",px+side*.94,h+1.52,z-4.62,.57)
		put("Roofline",px*1.3-x*.3,h+1.29,z-15.83,1.18,.12).visibility_range_end=56
	for s in [-1,1]:
		put("EmberCrown" if s<0 else "LimeCrown",x+s*3.69,h,z-4.61,.86,s).cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		block(x+s*3.69,z-4.61,.71,.72)
		put("FernFan",x+s*3.79,h,z-3.39,.82)
		put("Market",x+s*7.16,h,z+5.58,.92,PI)
		block(x+s*7.16,z+5.58,2.63,1.3)
		shade(x+s*7.16,h,z+5.5,4.1,2.98)
		lamp(x+s*7.16,3.73,z+4.89,AMBER,2.43,6.31)
		put("Pennants",x+s*7.18,h,z+3.43,1.08)
		put("Belfry",x+s*5.38,h+.53,z-11.8,1.47).visibility_range_end=50
	door(parent,x,z-3.82,"res://scenes/interiors/DyeHouse.tscn","spawn_door","Entrar na Tinturaria de Dália")
	parent.get_child(-1).position.y=h
	put("Seal",x,h+.022,z-3.51,1.09)
	citizen(parent,x+4.15,z-1.84,"Seda","Cada família das Arcadas escolhe uma cor para a festa do degelo.","dialogue",false,h)
	high_chest(parent,x-10,z+4.6,"arcade_silk",false)
	high_chest(parent,x+9.84,z+4.54,"arcade_loom",false)


func moon_cloister(parent: Node3D,x: float,z: float) -> void:
	var h := 1.5
	high_floor(x,z-12,8,8)
	block(x,z-15.94,8,.26)
	for s in [-1,1]:
		block(x+s*8,z-7.94,8,.24)
		block(x+s*3.94,z-12,.24,8)
		block(x+s*2.99,z-7.94,2.04,.63)
		put("MoonGate",x+s*7.61,h,z-6.87,.82)
		put("Aster",x+s*7.61,h+2.48,z-6.68,.72)
		put("Lancet",x+s*2.78,h,z-15.46,1.)
		for j in 4:
			put("Basalt",x+s*(5.72+j*2.35),-.81,z-10.47,1.12 if j==0 else 1.81,j)
			put("Frost",x+s*(4.87+j*2.22),h,z-7.61,.76,j)
		for j in 3:
			put("Mycelium",x+s*(4.47+j*2.93),h,z+5.63,1.18)
		put("SeaBloom",x+s*2.51,h,z-11.67,1.09)
		lamp(x+s*2.53,3.52,z-11.61,GREEN,2.85,6.43)
		put("TideRose",x+s*7.6,h+.025,z+2.77,1.77)
		put("Aster",x+s*7.6,h+.08,z+2.77,.84).rotation.x=-PI*.5
		shade(x+s*7.61,h,z-5.97,6.41,3.3)
		shaft(x+s*7.6,z-4.1,MOON,s*.13)
	put("MoonGate",x,h,z-8.).name="LunarArch"
	put("Aster",x,h+2.76,z-15.28,1.14).set_instance_shader_parameter("wheel",.24)
	put("Sluice",x,h,z-8.,1.14).name="LunarGate"
	block(x,z-8.,4.18,.53).name="LunarLock"
	lamp(x,4.6,z-6.2,MOON,3.19,7.6)
	lamp(x,4.06,z-14.03,AMBER,2.49,6.73)
	for i in 7:
		put("Basalt",x+i*2.41-7.23,-.46,z-19.21,1.89,i)
	var tablet := preload("res://scenes/dungeon/StoneTablet.tscn").instantiate() as StoneTablet
	tablet.inscription="Pise nas duas estrelas ao sul, uma a oeste e outra a leste. Quando ambas brilharem em verde, a grade ao norte vai baixar."
	tablet.position=Vector3(x+2.87,h,z-1.8)
	parent.add_child(tablet)
	high_chest(parent,x,z-13.8,"arcade_moon",true)


