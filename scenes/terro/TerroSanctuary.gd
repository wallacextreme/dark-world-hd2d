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


func _ready() -> void:
	GameManager.current_region_id = "terro_sanctuary"
	GameManager.terro_progress.sanctuary_visited = true

	_materials = DioramaMaterials.new()
	if sanctuary_geo != null:
		_materials.apply_recursive(sanctuary_geo)
	if interactables != null:
		_materials.apply_recursive(interactables)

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

	set_quality_preset(GameManager.ultra_graphics)
	SceneTransition.set_post_grade_preset("terro_sanctuary")
	AudioManager.stop_ambience()
	AudioManager.play_bgm("bgm_ruins", 0.9, true)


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
	if world_env == null or world_env.environment == null:
		return
	var env: Environment = world_env.environment
	env.sdfgi_enabled = ultra
	env.ssr_enabled = false
	env.ssao_enabled = ultra
	env.volumetric_fog_enabled = false
	env.glow_enabled = true
	if sun_light != null:
		sun_light.shadow_enabled = ultra
