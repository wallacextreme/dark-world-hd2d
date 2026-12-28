extends InteriorScene

func _ready() -> void:
	super._ready()
	var exit := interactables.get_node("DoorExit") as DoorPortal
	exit.target_scene="res://scenes/world/GlacialPeak.tscn"
	exit.target_spawn_id="from_"+str(name)
	exit.prompt_text="[Enter] Voltar ao Bairro dos Moinhos"
	var d := preload("res://scripts/world/Alpine.gd").new(room_geo)
	d.shelter=.16
	d.block(0,-3.57,10,1.2)
	d.treasure(interactables,3.8,2.26,region_id,"loft_"+str(name),105)
	var garden := name=="WinterGarden"
	var copper := name=="CopperMill"
	var hue := Color("#8fffc4") if garden else (Color("#7cd9ff") if copper else Color("#ffae5c"))
	var light := room_geo.get_node("ChandelierLight") as OmniLight3D
	light.shadow_enabled=true
	light.light_color=hue
	light.position=Vector3(-1.3,3.4,.35)
	light.light_energy=1.63
	d.put("Seal",0,.024,1.07,2.13)
	d.shade(-.52,.028,-1.95,4.66,2.71)
	d.lamp(-.42,1.92,-2.28,hue,2.19,5.72)
	if name=="DyeHouse":
		light.light_color=Color("#ffb591")
		d.put("DyeVats",-.22,0,-2.47,1.11)
		d.block(-.22,-2.45,5.62,1.57)
		d.put("Loom",-3.84,0,-2.38,.83,.42)
		d.block(-3.84,-2.38,1.41,1.52)
		d.put("Trellis",3.71,0,-2.86,.86,-.64)
		d.block(3.71,-2.86,1.75,1.12)
		d.put("Pennants",0,.46,-3.52,1.45)
		d.lamp(2.34,2.18,-2.21,Color("#77bcff"),2.21,5.3)
		d.citizen(interactables,1.72,-.66,"Dália","Deixo a lã de molho até o amanhecer. No santuário além da Câmara dos Astros, procure duas estrelas no chão. Acenda as duas para abrir a grade.")
		return
	if garden:
		d.citizen(interactables,1.45,-.85,"Íris","A água do moinho aquece os canteiros. Procure a varanda acima do mercado, no fim da estrada a oeste.")
		d.put("GlassArcade",0,0,-5.02,1.05)
		for s in [-1,1]:
			d.put("Trellis",s*3.39,0,-2.29,.94,-s*.42)
			d.block(s*3.39,-2.29,2.09,.99)
			d.put("Ivy",s*1.62,3.37,-3.11,1.23)
			d.put("Holly",s*4.31,0,3.32,.87)
			d.put("FernFan",s*2.51,0,3.59,.91)
			d.shaft(s*1.2,-2.8,hue,-.21)
		d.put("SeaBloom",-.51,0,-2.18,1.16)
		d.undergrowth(-.91,-2.09,2.)
		d.block(-.71,-2.21,1.58,.79)
		return
	d.put("Boiler" if copper else "Hopper",-.67,0,-2.14,1.11)
	d.block(-.67,-2.12,3.31 if copper else 2.41,1.98)
	for s in [-1,1]:
		d.put("Lancet" if copper else "Beam",s*3.76,0,-3.54,.98)
		d.put("Tools" if copper else "Cellar",s*3.66,0,-2.11,.84,-s*.21)
		d.block(s*3.66,-2.11,1.44,1.14)
		d.put("Banner",s*4.58,3.31,-1.37,1.05,-s*PI*.5)
	if copper:
		d.citizen(interactables,1.73,-.75,"Bento","As pás movem a bomba. O cobre leva o calor da caldeira até a estufa, logo depois deste moinho.")
		d.put("Chimes",2.33,0,-3.47,.77)
		d.put("Candles",-2.78,.02,-1.53,.85)
		d.lamp(-.59,1.,-1.02,Color("#ff762d"),1.56,3.3)
	else:
		d.citizen(interactables,1.65,-.81,"Nara","A pedra de cima gira e a de baixo fica parada. O trigo entra pela moega e sai farinha pela calha.")
		d.put("Freight",2.61,0,-2.63,.89)
		d.put("Flax",2.61,.85,-2.63,.92)
		d.put("Flax",-2.5,0,-1.74,1.16)
	for i in 2:
		var cog := d.put("Spur",-1.68+i*1.77,2.84+i*.25,-3.18,.93 if i==0 else .74)
		cog.set_instance_shader_parameter("wheel",.41 if i==0 else -.515)
		cog.extra_cull_margin=.29

