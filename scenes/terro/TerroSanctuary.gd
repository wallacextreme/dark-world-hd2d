class_name TerroSanctuary
extends Node3D

@onready var world_env: WorldEnvironment = $WorldEnvironment
@onready var sun_light: DirectionalLight3D = $DirectionalLight3D
@onready var sanctuary_geo: Node3D = $SanctuaryGeometry
@onready var interactables: Node3D = get_node_or_null("Interactables") as Node3D
@onready var player: Player = get_node_or_null("Player") as Player
@onready var hd2d_camera: HD2DCamera = get_node_or_null("HD2DCamera") as HD2DCamera
@onready var ui_layer: CanvasLayer = get_node_or_null("UILayer") as CanvasLayer
@onready var equipment_menu: EquipmentMenu = get_node_or_null("UILayer/EquipmentMenu") as EquipmentMenu
@onready var debug_overlay: DebugOverlay = get_node_or_null("UILayer/DebugOverlay") as DebugOverlay
@onready var sanctuary_menu: TerroSanctuaryMenu = get_node_or_null("TerroModalLayer/TerroSanctuaryMenu") as TerroSanctuaryMenu

var is_ultra_preset: bool = true
var _materials: DioramaMaterials = null
var _ambient_particles: CPUParticles3D = null


func _ready() -> void:
	GameManager.current_region_id = "terro_sanctuary"
	GameManager.terro_progress.sanctuary_visited = true

	_materials = DioramaMaterials.new()
	if sanctuary_geo != null:
		_materials.apply_recursive(sanctuary_geo)
		preload("res://scripts/world/DistrictDetails.gd").new(sanctuary_geo).sanctuary()
	if interactables != null:
		var guides := preload("res://scripts/world/HarborRoutes.gd").new(sanctuary_geo)
		guides.citizen(interactables,4.25,1.27,"Nilo","A Torre parece menor quando a gente sobe em companhia.","dialogue",true)
		guides.citizen(interactables,-4.25,1.27,"Lume","No fundo do Fosso, cada centelha marca o caminho de volta.")
		_materials.apply_recursive(interactables)

	_build_sanctuary_particles()
	_place_player_at_spawn()
	if player != null:
		player.random_encounters_enabled = false
	if hd2d_camera != null and player != null:
		hd2d_camera.set_follow_target(player)
	if debug_overlay != null:
		debug_overlay.bind_world(self, player)

	if not EventBus.terro_expedition_menu_requested.is_connected(_on_menu_requested):
		EventBus.terro_expedition_menu_requested.connect(_on_menu_requested)
	if sanctuary_menu != null:
		if not sanctuary_menu.expedition_launch_requested.is_connected(_on_expedition_launch_requested):
			sanctuary_menu.expedition_launch_requested.connect(_on_expedition_launch_requested)
		if not sanctuary_menu.equipment_requested.is_connected(_on_equipment_requested):
			sanctuary_menu.equipment_requested.connect(_on_equipment_requested)

	preload("res://scripts/world/Relief.gd").apply(sanctuary_geo)
	set_quality_preset(GameManager.ultra_graphics)
	SceneTransition.set_post_grade_preset("terro_sanctuary")
	AudioManager.stop_ambience()
	AudioManager.play_bgm("bgm_terro_sanctuary", 0.9, true)


func _build_sanctuary_particles() -> void:
	if _ambient_particles != null:
		return
	_ambient_particles = CPUParticles3D.new()
	_ambient_particles.name = "SanctuaryMotes"
	_ambient_particles.position = Vector3(0.0, 1.8, 0.0)
	_ambient_particles.amount = 24
	_ambient_particles.lifetime = 3.2
	_ambient_particles.preprocess = 1.2
	_ambient_particles.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_ambient_particles.emission_box_extents = Vector3(8.5, 1.4, 6.5)
	_ambient_particles.direction = Vector3(0.0, 1.0, 0.0)
	_ambient_particles.spread = 35.0
	_ambient_particles.gravity = Vector3(0.0, 0.08, 0.0)
	_ambient_particles.initial_velocity_min = 0.12
	_ambient_particles.initial_velocity_max = 0.34
	var q: QuadMesh = QuadMesh.new()
	q.size = Vector2(0.065, 0.065)
	var pmat: StandardMaterial3D = StandardMaterial3D.new()
	pmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pmat.albedo_color = Color(0.86, 0.94, 1.0, 0.55)
	pmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pmat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	q.material = pmat
	_ambient_particles.mesh = q
	add_child(_ambient_particles)


func _exit_tree() -> void:
	if EventBus.terro_expedition_menu_requested.is_connected(_on_menu_requested):
		EventBus.terro_expedition_menu_requested.disconnect(_on_menu_requested)


func _place_player_at_spawn() -> void:
	if player == null:
		return
	if GameManager.has_pending_world_pos:
		GameManager.has_pending_world_pos = false
		GameManager.pending_spawn_id = ""
		player.global_position = GameManager.pending_world_pos
		return
	var spawn_id: String = GameManager.pending_spawn_id
	GameManager.pending_spawn_id = ""
	if spawn_id.is_empty():
		spawn_id = "spawn_entrance"
	var marker: Marker3D = get_node_or_null("SpawnPoints/%s" % spawn_id) as Marker3D
	if marker == null:
		marker = get_node_or_null("SpawnPoints/spawn_entrance") as Marker3D
	if marker != null:
		player.global_position = marker.global_position


func _on_menu_requested(structure_id: String) -> void:
	if sanctuary_menu != null and GameManager.can_open_menu():
		sanctuary_menu.open_menu(structure_id)


func _on_equipment_requested() -> void:
	if equipment_menu != null and GameManager.can_open_menu():
		equipment_menu.open_menu()


func _on_expedition_launch_requested(structure_int: int, start_floor: int, resume_active: bool) -> void:
	var structure: TerroTypes.Structure = structure_int as TerroTypes.Structure
	if not resume_active or not GameManager.terro_progress.has_active_expedition(structure):
		var mseed: int = TerroSeed.generate_master_seed()
		GameManager.terro_progress.start_expedition(structure, start_floor, mseed)
	GameManager.terro_pending_launch = {
		"structure": structure_int,
		"floor_num": start_floor,
	}
	SceneTransition.transition_to("res://scenes/terro/TerroFloorScene.tscn", "spawn_entrance", 0.28)


func set_quality_preset(ultra: bool) -> void:
	is_ultra_preset = ultra
	GameManager.ultra_graphics = ultra
	if get_viewport() != null:
		get_viewport().msaa_3d = Viewport.MSAA_2X if ultra else Viewport.MSAA_DISABLED
	if _ambient_particles != null:
		_ambient_particles.amount = 24 if ultra else 10
	if world_env == null or world_env.environment == null:
		return
	var env: Environment = world_env.environment
	env.sdfgi_enabled = ultra
	env.ssr_enabled = false
	env.ssao_enabled = ultra
	env.volumetric_fog_enabled = false
	env.glow_enabled = true
	env.glow_bloom = 0.05
	env.glow_hdr_threshold = 1.15
	if sun_light != null:
		sun_light.shadow_enabled = ultra
