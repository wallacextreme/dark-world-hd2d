extends "res://scenes/world/OutskirtsRoad.gd"

const PUZZLE := "glacier_chord"
var bells: Array[Area3D]=[]
var halos: Array[OmniLight3D]=[]
const MOON_SEAL := "cloister_stars"
var stars: Array[OmniLight3D]=[]
var lit := [false,false]
var lunar_arch: MeshInstance3D
var progress := 0
var lock: StaticBody3D
var grille: MeshInstance3D
var arch: MeshInstance3D
var garden_tree: MeshInstance3D

func _ready() -> void:
	GameManager.current_region_id="bell_grotto"
	_materials=DioramaMaterials.new()
	var d := preload("res://scripts/world/Alpine.gd").new(world_geo)
	d.climate(_materials,true)
	d.grotto(interactables)
	lunar_arch=world_geo.get_node("LunarArch")
	for side in [-1,1]:
		var glow := OmniLight3D.new()
		glow.position=Vector3(-76+side*7.6,3.1,2.77)
		glow.light_color=Color("#ff9d45")
		glow.light_energy=2.87
		glow.omni_range=5.66
		world_geo.add_child(glow)
		stars.append(glow)
	if GameManager.is_puzzle_solved(MOON_SEAL):
		_open_moon(false)
	garden_tree=world_geo.get_node("GardenTree") as MeshInstance3D
	arch=world_geo.get_node("VaultArch") as MeshInstance3D
	lock=d.block(0,-16,4.19,.64)
	grille=d.put("Sluice",0,0,-16,1.09)
	for i in 3:
		var bell := preload("res://scenes/dungeon/FrostBell.tscn").instantiate()
		bell.index=i
		bell.position=Vector3((i-1)*12,0,9.44 if i==1 else -2.33)
		bell.prompt_text="[Enter] Tocar sino "+["do poente","da entrada","do nascente"][i]
		bell.struck.connect(_ring)
		interactables.add_child(bell)
		bells.append(bell)
		d.put("Carillon",bell.position.x,0,bell.position.z)
		d.block(bell.position.x,bell.position.z,1.95,.52)
		var light := OmniLight3D.new()
		light.position=bell.position+Vector3(0,1.93,.81)
		light.omni_range=5.72
		world_geo.add_child(light)
		halos.append(light)
	if GameManager.is_puzzle_solved(PUZZLE):
		progress=3
		_open(false)
	_refresh()
	if GameManager.pending_spawn_id.is_empty():
		GameManager.pending_spawn_id="threshold"
	_place_player_at_spawn()
	player.encounter_step_distance=46
	hd2d_camera.set_follow_target(player)
	debug_overlay.bind_world(self,player)
	var wolf := preload("res://resources/enemies/lobo_magitek.tres")
	var ghost := preload("res://resources/enemies/espectro_eter.tres")
	battle_arena.position=Vector3(0,0,-11.9)
	battle_manager.region_enemies=[wolf,ghost]
	battle_manager.encounter_formations=[[wolf,ghost],[wolf,wolf],[ghost,wolf,ghost]]
	battle_manager.setup_references(self,hd2d_camera,player,battle_arena,battle_hud,ui_layer)
	preload("res://scripts/world/Relief.gd").apply(world_geo)
	set_quality_preset(GameManager.ultra_graphics)
	SceneTransition.set_post_grade_preset("ruins_magitek")
	AudioManager.set_ambience_volume(-33.0)
	AudioManager.play_bgm("bgm_ruins",.9,true)

func _refresh() -> void:
	for i in 3:
		halos[i].light_energy=3.18 if i<progress else 1.68
		halos[i].light_color=Color("#62ffbf") if i<progress else Color("#ffbc65")

func _ring(index: int) -> void:
	if progress==3:
		return
	AudioManager.play_sfx("crystal_heal",[.75,1.,1.5][index])
	if index==progress:
		progress+=1
		if progress==3:
			GameManager.mark_puzzle_solved(PUZZLE)
			_open(true)
			EventBus.notification_requested.emit("Acorde completo","A câmara ao norte está aberta.")
		else:
			EventBus.notification_requested.emit("Gruta dos Sinos","%d de 3 sinos em harmonia." % progress)
	else:
		progress=0
		EventBus.notification_requested.emit("O eco se desfez","Recomece a melodia pelo sino do poente.")
	_refresh()

func _open(animate: bool) -> void:
	lock.queue_free()
	for bell in bells:
		bell.set("solved",true)
	if animate:
		var tw := grille.create_tween()
		tw.tween_property(grille,"position:y",-5.,1.42).set_trans(Tween.TRANS_SINE)
		tw.tween_callback(grille.hide)
	else:
		grille.hide()

func _process(_delta: float) -> void:
	if is_instance_valid(lunar_arch):
		lunar_arch.visible=player.position.z > -8.54
		if player.position.x < -64. and GameManager.current_state==GameManager.GameState.EXPLORATION:
			for i in stars.size():
				var v := stars[i].position-player.position
				if not lit[i] and Vector2(v.x,v.z).length()<1.14:
					lit[i]=true
					stars[i].light_color=Color("#5affbf")
					AudioManager.play_sfx("crystal_heal",1.25 if lit[1-i] else .91)
					if lit[1-i]:
						GameManager.mark_puzzle_solved(MOON_SEAL)
						_open_moon(true)
						EventBus.notification_requested.emit("Santuário da Lua","A grade ao norte está aberta.")
					else:
						EventBus.notification_requested.emit("Santuário da Lua","Uma estrela acesa. Procure a outra ao sul.")
	if is_instance_valid(arch):
		var offset := player.position-garden_tree.position
		garden_tree.transparency=smoothstep(.15,1.96,-offset.z)*(1.-smoothstep(3.3,5.6,absf(offset.x)))
		arch.visible=player.position.z > -17.0
		for node in [world_geo.get_node("EastArch"),world_geo.get_node("WestArch")]:
			node.visible=player.position.z > -4.5


func _open_moon(animate: bool) -> void:
	for i in stars.size():
		lit[i]=true
		stars[i].light_color=Color("#5affbf")
	world_geo.get_node("LunarLock").queue_free()
	var gate := world_geo.get_node("LunarGate") as MeshInstance3D
	if animate:
		var tw := gate.create_tween()
		tw.tween_property(gate,"position:y",-4.,1.22).set_trans(Tween.TRANS_SINE)
		tw.tween_callback(gate.hide)
	else:
		gate.hide()
