extends "res://scenes/world/OutskirtsRoad.gd"

var north_arch: MeshInstance3D
var gate: MeshInstance3D
var barrier: StaticBody3D
var indicators: Dictionary = {}
var rotors: Dictionary = {}


func _ready() -> void:
	GameManager.current_region_id = "tidal_cistern"
	_materials = DioramaMaterials.new()
	var works := preload("res://scripts/world/Tideworks.gd").new(world_geo)
	works.build(interactables,_materials)
	rotors=works.rotors
	north_arch = works.put("FloodArch",0,0,-6.0)
	gate = works.put("Sluice",0,0,-6.0,1.07)
	barrier = works.block(0,-6,4.14,.52)
	for side in [-1,1]:
		var lever := preload("res://scenes/dungeon/LeverSwitch.tscn").instantiate() as LeverSwitch
		lever.lever_id = "cistern_left" if side<0 else "cistern_right"
		lever.lever_label = "alavanca oeste" if side<0 else "alavanca leste"
		lever.position = Vector3(side*18,0,-1.9)
		lever.lever_pulled.connect(_pulled)
		interactables.add_child(lever)
		var indicator := OmniLight3D.new()
		indicator.position = Vector3(side*2.07,1.93,-4.72)
		indicator.omni_range = 4.51
		indicator.light_energy = 2.66
		world_geo.add_child(indicator)
		indicators[lever.lever_id]=indicator
		indicator.light_color=Color("#ff5336")
		if GameManager.is_puzzle_solved(lever.lever_id):
			lever.set_solved_immediate()
			_start_rotor(lever.lever_id)
	if GameManager.is_puzzle_solved("cistern_gate"):
		gate.hide()
		barrier.queue_free()
	if GameManager.pending_spawn_id!="spawn_ruins" or not GameManager.is_puzzle_solved("cistern_gate"):
		GameManager.pending_spawn_id="spawn_port"
	_place_player_at_spawn()
	player.encounter_step_distance=40
	hd2d_camera.set_follow_target(player)
	debug_overlay.bind_world(self,player)
	var machine := preload("res://resources/enemies/automato_bronze.tres")
	var ghost := preload("res://resources/enemies/espectro_eter.tres")
	battle_manager.region_enemies=[machine,ghost]
	battle_manager.encounter_formations=[[machine,ghost],[ghost,ghost],[machine,machine]]
	battle_manager.setup_references(self,hd2d_camera,player,battle_arena,battle_hud,ui_layer)
	preload("res://scripts/world/Relief.gd").apply(world_geo)
	set_quality_preset(GameManager.ultra_graphics)
	SceneTransition.set_post_grade_preset("ruins_magitek")
	AudioManager.start_ambience("rain_loop")
	AudioManager.set_ambience_volume(-22.0)
	AudioManager.play_bgm("bgm_ruins",.9,true)


func _pulled(lever: LeverSwitch) -> void:
	GameManager.mark_puzzle_solved(lever.lever_id)
	_start_rotor(lever.lever_id)
	if not (GameManager.is_puzzle_solved("cistern_left") and GameManager.is_puzzle_solved("cistern_right")):
		var direction := "leste" if lever.lever_id=="cistern_left" else "oeste"
		EventBus.notification_requested.emit("Cisterna das Marés","Uma roda despertou. Falta a alavanca a "+direction+".")
		return
	GameManager.mark_puzzle_solved("cistern_gate")
	barrier.queue_free()
	var lift := gate.create_tween()
	lift.tween_property(gate,"position:y",-5.0,1.75).set_trans(Tween.TRANS_SINE)
	lift.tween_callback(gate.hide)
	EventBus.notification_requested.emit("Comporta aberta","Volte ao centro e atravesse a ponte norte. A galeria do tesouro leva às Ruínas Magitek.")

func _start_rotor(key: String) -> void:
	indicators[key].light_color=Color("#50ffcc")
	rotors[key].set_instance_shader_parameter("wheel",-.39 if key=="cistern_left" else .39)


func _process(_delta: float) -> void:
	# Remove the foreground arch while the party is on the north bridge.
	if is_instance_valid(north_arch):
		north_arch.visible = player.position.z > -7.0
