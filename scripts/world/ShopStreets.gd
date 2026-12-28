extends "res://scripts/world/HarborRoutes.gd"

const SHOPS := {
	"ClockHouse": ["Relojoaria", -42.0, -4.78, "Baltasar", "Cada relógio marca uma hora diferente. Só o do centro acompanha o sino da praça."],
	"GreenHouse": ["Botica", -30.0, -4.78, "Flor", "A hortelã do jardim cresce melhor na sombra da torre. Deixei uma reserva junto à parede leste."],
	"PilotHouse": ["Casa de Mapas", -9.0, -23.7, "Dália", "A estrela no chão aponta o norte. Tracei a rota dos bancos de areia com tinta vermelha para os pilotos."],
	"WeaverHouse": ["Tecelagem", 9.0, -23.7, "Simão", "Faço as velas listradas dos barcos do cais. Cada família de pescadores escolhe a cor da sua faixa."],
}


func storefront(parent: Node3D, key: String) -> void:
	var data: Array = SHOPS[key]
	var x: float = data[1]
	var z: float = data[2]
	put(key,x,0,z).visibility_range_end = 53
	var gate := preload("res://scenes/world/DoorPortal.tscn").instantiate() as DoorPortal
	gate.name = "Enter"+key
	gate.position = Vector3(x,0,z+.82)
	gate.target_scene = "res://scenes/interiors/"+key+".tscn"
	gate.target_spawn_id = "spawn_door"
	gate.prompt_text = "[Enter] Entrar na "+str(data[0])
	parent.add_child(gate)
	var back := Marker3D.new()
	back.name = "from_"+key
	back.position = Vector3(x,.06,z+2.12)
	root.get_parent().get_node("SpawnPoints").add_child(back)
	block(x,z-.36,5.44,1.48)
	for side in [-1,1]:
		put("Lantern",x+side*.92,2.06,z+.52,.58)
		put("Bracken",x+side*2.27,0,z+.52,.73,side)
	put("Ivy",x+1.97,3.33,z+.42,.59)
	lamp(x,2.06,z+1.26,AMBER,2.34,5.92)
	if z < -10.0:
		lamp(x,3.12,z+2.05,Color("#ffd699"),3.28,7.9)
		put("LeafFall",x-1.71,.013,z+2.14,.83)
		put("Urn",x+3.11,0,z+.75,.98)
		put("Herbs",x+3.11,0,z+.75,1.14)
	border(x,.025,z+1.36,2.16,.62,Color("#833440"))


func west(parent: Node3D) -> void:
	storefront(parent,"ClockHouse")
	storefront(parent,"GreenHouse")
	for x in [-48,-36,-24]:
		put("Roofline",x,-.28,-15.72,.95).visibility_range_end = 53
	put("Belfry",-36,0,-7.69,1.13)
	put("Vault",-36,0,-4.66,1.25)
	put("Gable",-47.18,0,-5.97,1.05,.31)
	put("Gable",-25.57,0,-6.49,.96,-.16)
	put("Pennants",-36,0,-2.56,1.06)
	border(-36,.019,.81,24.86,.35,Color("#47596a"))
	border(-36,.019,8.6,24.86,.35,Color("#47596a"))
	put("Seal",-36,.024,4.76,2.83)
	put("Compass",-36,.041,4.76,1.94)
	for s in [-1,1]:
		var x: float = -36+s*5.98
		border(x,.019,4.72,7.36,.39,Color("#71492f"),PI/2)
		lamppost(x-s*2.21,2.55)
		lamppost(x+s*2.66,7.13)
		put("Elm",x+s*3.79,0,4.69,.49 if s<0 else .91,s)
		block(x+s*3.79,4.69,.74,.74)
		put("Parapet",x+s*2.61,0,11.12,.85)
		put("Ivy",x+s*2.61,.69,10.94,.61,PI)
		put("Outcrop",x+s*3.61,0,6.37,.72)
		put("Sedge",x+s*3.12,0,6.76,.92)
		put("LeafFall",x-s*2.24,.018,7.85,1.14,s*.41)
		put("Market",x,0,11.88,.84,PI)
		block(x,11.86,2.39,1.38)
		lamp(x,1.83,10.89,AMBER,2.58,6.64)
		for k in range(3):
			var px: float = -36+s*(3.01+k*.71)
			put("Urn",px,0,4.88,.74)
			put("Herbs",px,0,4.88,.93)
			put("Bracken",px,0,5.39,.81,k)
		block(-36+s*3.73,4.93,2.08,.81)
		put("LeafFall",x,.021,1.47,.96,s)
	for j in range(10):
		put("Parapet",-48.0+j*2.5,0,12.8,.99)
		put("Flax",-47.7+j*2.5,0,12.36,.73,j)
	for i in range(7):
		put("Fence",-48.81,0,-3.8+2.53*i,.93,PI*.5)
		put("Sedge",-48.21,0,-3.5+2.53*i,.8,i)
	lamp(-36,2.81,4.33,MOON,2.8,8.52)
	citizen(parent,-32.32,1.87,"Ivo","Até os vendedores de flores notaram o silêncio do carrilhão.")
	citizen(parent,-37.68,2.71,"Íris","A rua de cima passa pela relojoaria e pela botica. A alameda de baixo leva às bancas do jardim.")


func north(parent: Node3D, stone: Material) -> void:
	# Span the final 0.1 m of the centre jetty. Keep both side piers closed.
	var ground := block(0,-18.39,38,11.02,true)
	var slab := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = Vector3(38,.5,11.02)
	slab.mesh = mesh
	slab.material_override = stone
	ground.add_child(slab)
	block(0,-23.82,38,.34)
	storefront(parent,"PilotHouse")
	storefront(parent,"WeaverHouse")
	for s in [-1,1]:
		block(s*18.94,-18.38,.29,11.04)
		block(s*10.41,-13.04,17.23,.29)
		put("Gable",s*14.63,0,-25.16,1.28,-s*.15).visibility_range_end = 49.0
		put("Gable",s*3.56,0,-25.26,1.06,s*.07).visibility_range_end = 49.0
		put("Vault",s*3.06,0,-23.56,.81)
		put("Ivy",s*3.56,2.36,-23.12,.65)
		put("Lantern",s*3.12,2.54,-23.06,.64)
		put("LeafFall",s*3.61,.022,-16.4,1.29,s*.26)
		for k in range(4):
			put("Bracken",s*(16.71+.27*k),0,-14.13-k*1.55,.84+k*.13,k)
			put("Parapet",s*18.63,0,-14.32-k*2.42,.89,PI*.5)
		put("Cellar",s*5.22,0,-22.96,.74)
		block(s*5.22,-22.96,1.59,.73)
		put("Freight",s*5.6,0,-14.02,.76,.26)
		block(s*5.6,-14.02,.75,.76)
		put("Plinth",s*1.83,0,-22.84,.88)
		put("Lantern",s*1.83,1.08,-22.84,.91)
		lamp(s*1.83,1.42,-22.44,AMBER,2.02,5.5)
		put("Derrick",s*17.17,0,-22.03,.82,PI if s>0 else 0.)
		block(s*17.17,-22.03,1.58,.91)
		put("Cellar",s*14.93,0,-22.14,.86)
		block(s*14.93,-22.14,1.88,.9)
		lamppost(s*2.54,-14.16)
		lamppost(s*12.83,-20.71)
		border(s*10.3,.015,-14.81,16.84,.38,Color("#326878"))
		border(s*9,.015,-18.68,6.98,.32,Color("#325569"),PI/2)
		for k in 7:
			var x: float = s*(3.14+k*2.45)
			put("Fence",x,0,-13.1,.86)
			put("Sedge",x,0,-13.58,.59,k)
		for j in 3:
			put("Freight",s*(14.2+j*.91),0,-16.8,.88,j*.22)
			put("Flax",s*(14.2+j*.94),0,-17.42,.76,j)
		block(s*15.12,-16.81,2.81,1.16)
		put("LeafFall",s*6.31,.017,-19.8,.78,s)
		lamp(s*8.1,2.68,-16.44,MOON,2.84,7.38)
	put("Belfry",0,0,-25.76,1.07).visibility_range_end=51.0
	put("Seal",0,.018,-18.44,2.65)
	put("Compass",0,.034,-18.44,2.09)
	lamp(0,3,-20.65,AMBER,2.75,7.22)
	citizen(parent,-4.31,-19.51,"Rute","Minha irmã conhece esse canal desde que tínhamos idade para remar.")
	citizen(parent,2.91,-20.88,"Nara","A oeste ficam os mapas de Dália. Simão trabalha no tear a leste, debaixo do toldo cor de vinho.")


func inside(parent: Node3D, key: String, region: String) -> void:
	shelter = .08
	var info: Array = SHOPS[key]
	var portside := region=="ash_port"
	var exit_gate := parent.get_node("DoorExit") as DoorPortal
	exit_gate.target_scene = PORT if portside else VILLAGE
	exit_gate.target_spawn_id = "from_"+key
	exit_gate.prompt_text = "[Enter] Voltar à Rua das Velas" if portside else "[Enter] Voltar à Rua dos Ofícios"
	citizen(parent,1.95,-.94,info[3],info[4])
	treasure(parent,3.87,2.23,region,"cabinet_"+key,65)
	var tint := Color("#6faed8") if portside else AMBER
	for s in [-1,1]:
		put("Beam",s*4.88,0,-2.63,.97)
		put("Lantern",s*3.62,2.7,-3.1,.72)
		lamp(s*3.32,2.08,-2.12,tint,1.96,5.16)
		put("Bracken",s*4.36,0,3.6,.71)
		border(s*3.14,.017,.22,6.68,.34,Color("#31537f") if portside else Color("#783537"),PI*.5)
	border(0,.017,3.69,6.63,.31,Color("#694635"))
	block(0,-3.61,9.87,1.03)
	match key:
		"ClockHouse":
			put("Tools",4.84,.77,-1.46,.98,-PI*.5)
			put("Laurel",-2.91,2.63,-3.77,.61)
			put("Clocks",0,0,-3.36,1.16)
			put("Tools",-2.97,.51,-3.14,1.06)
			put("Folio",3.26,0,-3.61,.91)
			instrument(-2.62,-1.85,.94)
			block(-2.62,-1.85,1.14,1.14)
			put("Seal",0,.026,1.28,1.76)
			lamp(0,2.43,-1.89,AMBER,1.22,4.21)
		"GreenHouse":
			for side in [-1,1]:
				put("Ivy",side*4.96,3.15,-1.62,1.22,-side*PI*.5)
				put("Bracken",side*4.35,0,-1.49,.89)
			put("Remedies",-.59,0,-1.74,1.15)
			block(-.59,-1.74,3.48,1.21)
			put("Oculus",-.38,2.48,-3.8,.94)
			for j in 6:
				var x := j*1.6-4
				put("Urn",x,0,-3.21,.89)
				put("Herbs",x,0,-3.21,1.13)
				put("Ivy",x,3.29,-3.5,.76,j*.19)
			put("Mycelium",4.18,0,-1.86,.85)
			lamp(-.5,1.94,-2.42,Color("#72ffc7"),2.17,4.86)
			shaft(-.52,-2.62,Color("#a4ffe4"),.32)
		"PilotHouse":
			put("Freight",-4.16,0,-1.79,1.04,.12)
			put("Candles",-4.14,1.04,-1.79,.71)
			block(-4.16,-1.79,1.04,1.04)
			put("Banner",4.73,2.85,-1.16,1.33,-PI*.5)
			put("Chart",0,0,-1.95,1.08)
			block(0,-1.95,3.22,1.16)
			put("Cutter",0,1.44,-3.52,.45)
			put("Compass",0,.024,1.44,1.82)
			for side in [-1,1]:
				put("Folio",side*3.38,0,-3.44,1.04)
			lamp(0,2.82,-2.84,MOON,1.74,4.53)
		"WeaverHouse":
			put("Banner",4.66,2.95,-.76,1.41,-PI*.5)
			put("Banner",4.65,2.95,1.07,1.24,-PI*.5)
			put("Cellar",-3.34,0,-2.55,.75)
			block(-3.34,-2.55,1.66,.81)
			put("Loom",-.84,0,-2.46,1.19)
			block(-.84,-2.46,3.14,1.58)
			put("Lancet",2.56,0,-3.64,.97)
			put("Pennants",0,0,-3.37,.89)
			for j in range(4):
				put("Freight",3.47+.79*(j%2),.79*(j/2),-1.75,.79,.06*j)
			block(3.86,-1.75,1.62,.91)
			put("Banner",-3.52,3.12,-3.28,1.62)
			lamp(-.72,2.18,-1.59,Color("#ff9174"),1.9,4.61)
