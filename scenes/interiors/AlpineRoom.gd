extends InteriorScene

func _ready() -> void:
	super._ready()
	var inn := name=="SnowInn"
	var entry := interactables.get_node("DoorExit") as DoorPortal
	entry.target_scene="res://scenes/world/GlacialPeak.tscn"
	entry.target_spawn_id="from_lodge" if inn else "from_stars"
	entry.prompt_text="[Enter] Sair para a vila"
	var d := preload("res://scripts/world/HarborRoutes.gd").new(room_geo)
	d.block(0,-3.62,10,1.2)
	d.treasure(interactables,3.8,2.27,region_id,"inn_linen" if inn else "astral_cache",85)
	d.put("Seal",0,.025,.81,2.39)
	if inn:
		d.citizen(interactables,1.68,-1.13,"Alba","Há camas quentes junto à lareira para o seu grupo.","inn")
		d.put("Bunks",-2.93,0,-3.03,1.12)
		d.put("Bunks",3.11,0,-3.03,1.04)
		var hearth := preload("res://assets/models/interiors/stone_fireplace.glb").instantiate() as Node3D
		hearth.position=Vector3(0,0,-3.63)
		room_geo.add_child(hearth)
		_materials.apply_recursive(hearth)
		d.put("Candles",-1.51,.04,-2.19,.96)
		d.put("Banner",4.62,3.04,.53,1.25,-PI/2)
		d.put("Banner",-4.62,3.04,-1.74,1.25,PI/2)
		d.put("Cellar",4.41,0,-1.13,.78,-PI/2)
		d.block(4.41,-1.13,.84,1.59)
		d.put("Laurel",0,2.96,-3.09,.53)
		d.lamp(0,1.17,-2.24,Color("#ff8e3e"),1.78,7.02)
		d.lamp(-3.18,2.17,-1.38,Color("#ffba78"),1.18,4.65)
	else:
		d.citizen(interactables,1.67,-.97,"Élio","Comece pelo sino do oeste, volte ao da entrada e termine a leste. A porta ao norte guarda a nossa luneta antiga.")
		d.put("Refractor",-.72,0,-1.87,1.1)
		d.put("Candles",3.79,0,-1.32,.89)
		d.block(-.68,-1.77,3.19,1.15)
		d.put("Orrery",0,2.61,-3.44,1.33)
		d.put("Compass",0,.046,.81,1.93)
		for s in [-1,1]:
			d.put("Folio",s*3.77,0,-3.44,1.02)
			d.put("Lancet",s*1.99,0,-3.74,.94)
			d.lamp(s*2.5,2.42,-2.05,Color("#87cafa"),2.11,6)
		d.shaft(-.6,-2.82,Color("#8dddff"),-.24)
