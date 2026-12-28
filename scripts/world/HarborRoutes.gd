extends "res://scripts/world/DistrictDetails.gd"

const PORT := "res://scenes/world/AshPort.tscn"
const VILLAGE := "res://scenes/world/MainWorld.tscn"
const ROAD := "res://scenes/world/OutskirtsRoad.tscn"
const AMBER := Color("#ffb361")
const MOON := Color("#82caff")


func block(x: float, z: float, w: float, d: float, floor_slab := false) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(w,.5 if floor_slab else 3.2,d)
	var col := CollisionShape3D.new()
	col.shape = shape
	body.position = Vector3(x,-.25 if floor_slab else 1.51,z)
	body.add_child(col)
	root.add_child(body)
	return body


func crossing(parent: Node3D, x: float, target: String, arrival: String, label: String) -> void:
	var gate := preload("res://scenes/world/DoorPortal.tscn").instantiate() as DoorPortal
	gate.name = "Passagem_" + arrival + target.get_file().get_basename()
	gate.position = Vector3(x,0,0)
	gate.target_scene = target
	gate.target_spawn_id = arrival
	gate.prompt_text = "[Enter] " + label
	parent.add_child(gate)
	var side := -1 if x < 0 else 1
	put("Vault",x+side*.68,0,0,1.05,-side*PI*.5)
	put("Ivy",x+side*.56,3.24,.56,.78,-side*PI*.5)
	put("Wayside",x,0,-2.44,.89)
	lamp(x,2.46,-1.23,AMBER,2.32,5.9)


func citizen(parent: Node3D, x: float, z: float, who: String, phrase: String, role := "dialogue", guard := false, elevation := 0.) -> void:
	var npc := preload("res://scenes/characters/NPC.tscn").instantiate() as NPC
	npc.resident_id = "resident_" + who.to_snake_case()
	npc.npc_name = who
	npc.dialogue_text = phrase
	npc.position = Vector3(x,elevation,z)
	npc.interaction_type = role
	npc.sprite_key = "npc_guard" if guard else "npc_villager"
	npc.flip_sprite = x > 0
	parent.add_child(npc)


func treasure(parent: Node3D, x: float, z: float, region: String, key: String, coins: int) -> void:
	var chest := preload("res://scenes/world/TreasureChest.tscn").instantiate() as TreasureChest
	chest.position = Vector3(x,0,z)
	chest.chest_id = key
	chest.region_id = region
	chest.gold_reward = coins
	parent.add_child(chest)
	lamp(x,1.6,z+.52,AMBER,.93,3.7)


func lamppost(x: float, z: float) -> void:
	var pole := preload("res://assets/models/street_lamp.glb").instantiate() as Node3D
	pole.position = Vector3(x,0,z)
	root.add_child(pole)
	var halo := MeshInstance3D.new()
	var card := QuadMesh.new()
	card.size = Vector2(2.1,2.1)
	var glow := ShaderMaterial.new()
	glow.shader = preload("res://shaders/lantern_halo.gdshader")
	card.material = glow
	halo.mesh = card
	halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	halo.position = Vector3(.55,2.75,0)
	pole.add_child(halo)
	lamp(x+.55,2.75,z,AMBER,2.31,6.3)
	block(x,z,.28,.28)


func fair(parent: Node3D) -> void:
	citizen(parent,4.42,1.36,"Mestra Mara","A guilda paga pela derrota de cada alvo marcado. Volte aqui para receber sua promoção.","dialogue",true)

	crossing(parent,44.65,PORT,"spawn_fair","Viajar ao Porto de Cinzas")
	citizen(parent,34.32,-1.65,"Mira","Quando chove, o cheiro de papel molhado me lembra a antiga estalagem.")
	citizen(parent,29.8,-1.62,"Lina","Sente o cheiro de canela? A primeira carga chegou antes do amanhecer. Siga as bandeiras para leste e você chega ao porto.")
	citizen(parent,41.9,2.25,"Guarda Dário","O arco ao lado leva às docas. Se preferir ficar, há um jardim atrás da feira.","dialogue",true)
	treasure(parent,36.8,9.41,"valenfort_village","fair_garden",110)
	for x in [30.2,38.0]:
		put("Pennants",x,0,-1.05)
		border(x,.023,2.33,7.8,.47,Color("#873433"))
		put("Roofline",x,-.5,-14.5,.92).visibility_range_end = 50
		lamp(x,3,-1.85,AMBER,2.58,7.1)
	for x in [28.67,33.33,38.5,42.41]:
		put("Belfry" if x==33.33 else "Gable",x,0,-6.8,.88+.17*sin(x),.18*sin(x))
		put("Market",x,0,-3.77,.86,.15*cos(x))
		block(x,-4.5,2.45,2.61)
		put("Herbs",x-1.55,0,-3.37,.68)
		put("Freight",x+1.48,0,-3.46,.68,.39)
	put("Vault",35.9,0,-5.38,1.16)
	put("Ivy",36.46,3.42,-5.01,.98)
	put("Lantern",35.82,3.32,-4.93,.89)
	lamppost(31.78,4.92)
	lamppost(36.62,4.92)
	put("Seal",34.2,.021,6.85,3.24)
	put("Compass",34.2,.036,6.85,2.48)
	for side in [-1,1]:
		var x: float = 34.2+side*4.13
		put("Elm",x,0,7.59,1.08)
		block(x,7.59,.82,.85)
		put("Urn",x,0,5.02)
		lamp(x,2.61,6.29,MOON,2.41,7.16)
		for i in 5:
			put("Bracken",x+side*(i*.87),0,7.38+sin(i),.93,i)
			put("Flax",x+side*(i*.85),0,9.55,.9,i)
	for i in 8:
		put("Ivy",27.82+2.5*i,.76,12.47,.59,PI)
		put("Parapet",27.82+2.5*i,0,12.89,.95)
		put("Sedge",28.24+2.5*i,0,12.41,.81,i)
	lamp(34.5,2.64,7.4,AMBER,1.44,6.8)


func post(parent: Node3D) -> void:
	crossing(parent,33.67,PORT,"spawn_post","Seguir para o Porto de Cinzas")
	citizen(parent,24.52,-1.57,"Vigia Celso","As luzes azuis marcam a estrada das docas. O velho guindaste ainda ergue caixas para o comboio.","dialogue",true)
	treasure(parent,20.5,4.53,"outskirts_road","road_convoy",140)
	for i in 5:
		var x := 18.7+3.61*i
		put("FirRidge",x,-.5,-10.28,.76+.13*sin(i))
		put("Outcrop",x,0,5.69,.96,i)
		put("Flax",x,0,3.57,.81,.53*i)
		put("Sedge",x+.81,0,-2.83,1.13,i)
		put("LeafFall",x,.049,1.39,.87,i)
	for x in [20.21,27.72,31.56]:
		put("Pier",x,0,-3.87,.93)
		put("Lantern",x,2.83,-3.47,.78)
		block(x,-3.87,.7,.73)
		lamp(x,2.51,-2.56,MOON,2.81,7.62)
	lamppost(26.39,-2.87)
	for i in range(8):
		var edge := 18.22+i*2.28
		put("Bracken",edge,0,4.69+.55*sin(i),.99,edge)
		put("Fence",edge,0,6.28,.72,.09*cos(i))
		put("Flax",edge+.4,0,4.28,.91,edge*.41)
		if i%3 == 1:
			lamp(edge,2.01,4.58,MOON,1.63,5.74)
	put("Derrick",22.18,0,-4.54,1.07)
	block(22.18,-4.54,1.85,1.16)
	put("Gable",29.82,0,-6.85,1.08)
	put("Cellar",29.52,0,-3.49,.87)
	block(29.52,-3.49,1.9,.82)
	put("Pennants",24.03,0,-2.64)
	lamp(23,2,-3.4,AMBER,1.92,5.7)
	for side in [-1,1]:
		border(26.1,.046,2.02*side,17.8,.28,Color("#414736"),0,.9)


func port(parent: Node3D, stone: Material) -> void:
	var ground := block(0,0,46,10,true)
	var paving := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(46,.5,10)
	paving.mesh = box
	paving.material_override = stone
	ground.add_child(paving)
	var sea := MeshInstance3D.new()
	var surface := PlaneMesh.new()
	surface.size = Vector2(146,114)
	var tide := ShaderMaterial.new()
	tide.shader = preload("res://shaders/harbor_water.gdshader")
	tide.set_shader_parameter("weather",preload("res://assets/models/vista/Weather.res"))
	sea.mesh = surface
	sea.position.y = -.61
	sea.material_override = tide
	sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(sea)
	block(0,5,46,.28)
	for side in [-1,1]:
		block(23*side,0,.28,10)
		block(7*side,-5,10.33,.25)
		block(19.4*side,-5,7.2,.25)
		put("Beacon",side*19.62,-.68,-8.19,1.06).visibility_range_end = 49.0
		lamp(side*19.62,4.71,-7.48,AMBER,3.48,8.1)
		put("Cellar",side*11.36,0,-3.7,.89,side*.48)
		block(side*11.36,-3.7,1.93,.98)
		put("Bracken",side*16.24,0,-4.56,.89,side)
		put("Urn",side*7.39,0,-3.87,.84)
		put("Herbs",side*7.39,0,-3.87,.98)
		put("Freight",side*17.84,0,-4.02,.63,.4)
		put("Freight",side*17.11,.86,-4.07,.55,-.32)
		put("Basalt",side*19.62,-1.84,-8.24,1.37).visibility_range_end = 49.0
		put("Gable",side*23.93,0,-3.35,1.18,-side*.84)
		put("Belfry",side*15.22,0,-27.48,1.28).visibility_range_end = 49.0
		for i in 3:
			put("Roofline",side*(6+12*i),-.8,-32+i,.93).visibility_range_end = 53
		for x in [5.08,10.35,17.1]:
			put("Freight",side*x,0,-4.09,.85,x)
			block(side*x,-4.09,.97,.97)
			put("Sedge",side*x,0,4.44,.54,x)
		put("Market",side*9.15,0,-3.48,.93,side*.14)
		block(side*9.15,-3.48,2.54,1.27)
		lamp(side*9.15,1.94,-2.59,AMBER,2.48,5.65)
		put("Derrick",side*4.21,0,-3.79,.94,PI if side<0 else 0.0)
		block(side*4.21,-3.79,1.86,1.09)
		border(side*11.35,.017,2.54,22.63,.51,Color("#236171"))
		lamp(side*16,2.4,.23,MOON,2.5,7.8)
	for x in [-14,0,14]:
		put("Jetty",x,0,-8.93)
		block(x,-8.93,4.12,7.93,true)
		for side in [-1,1]:
			block(x+side*1.96,-8.95,.23,8.1)
		if x != 0:
			block(x,-12.78,4.1,.28)
		var boat := put("Cutter",x+5.47,-.46,-10.98,1.02,-.83)
		boat.visibility_range_end = 45.0
		boat.set_instance_shader_parameter("afloat",true)
		lamp(x,2.4,-8.22,AMBER,2.17,7.18)
		lamp(x+4.34,2.39,-9.19,MOON,3.18,7.18)
		lamp(x,2.7,-2.47,AMBER,2.12,6.31)
	for i in range(18):
		put("Fence",i*2.58-21.93,0,4.93,.87)
		if i%3==0:
			put("Lantern",i*2.58-21.93,.95,4.82,.62)
			lamp(i*2.58-21.93,1.55,4.02,AMBER,1.37,4.8)
	put("Compass",0,.02,0,2.26)
	for side in [-1,1]:
		put("Pennants",side*8.85,0,-3.29,.95)
		lamppost(side*2.57,-3.49)
		lamppost(side*16.53,-2.32)
		put("Parapet",side*16.94,0,-4.9,1.18)
		put("Ivy",side*16.83,.78,-4.48,.54)
		put("LeafFall",side*1.91,.017,-2.89,.62,side)
		for pos in [Vector3(side*24.63,-.42,-3.21)]:
			var base := MeshInstance3D.new()
			var footing := BoxMesh.new()
			footing.size = Vector3(3.44,.81,5.01)
			base.mesh = footing
			base.position = pos
			base.material_override = stone
			root.add_child(base)
	for x in [-18,-11,-5,4,12,18]:
		put("LeafFall",x,.019,1.7,.79,x)
		put("Freight",x,0,4.21,.7,x)
		put("Bracken",x+.72,0,4.35,.74,x)
		block(x,4.21,.72,.72)
	crossing(parent,-21.47,VILLAGE,"spawn_port","Feira de Valenfort")
	crossing(parent,21.47,ROAD,"spawn_port","Estrada do Crepúsculo")
	citizen(parent,-2.86,-1.82,"Capitã Iara","O vento mudou. Mandei amarrar os barcos nos três píeres. Tem carga esquecida na ponta dos dois de fora.","dialogue",true)
	citizen(parent,8.7,-1.73,"Nélio","Deixei água quente e roupa seca para vocês.","inn")
	citizen(parent,-9.4,-1.76,"Olívia","Seguimos o brilho do farol mesmo na neblina. A feira de Valenfort fica pelo arco a oeste.")
	treasure(parent,-14,-11.61,"ash_port","ash_west",100)
	treasure(parent,14,-11.61,"ash_port","ash_east",120)
