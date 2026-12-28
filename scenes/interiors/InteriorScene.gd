class_name InteriorScene
extends Node3D

@export var region_id: String = "valenfort_village"

@onready var world_env: WorldEnvironment = $WorldEnvironment
@onready var room_geo: Node3D = $RoomGeometry
@onready var interactables: Node3D = get_node_or_null("Interactables") as Node3D
@onready var player: Player = get_node_or_null("Player") as Player
@onready var hd2d_camera: HD2DCamera = get_node_or_null("HD2DCamera") as HD2DCamera
@onready var debug_overlay: DebugOverlay = get_node_or_null("UILayer/DebugOverlay") as DebugOverlay

var is_ultra_preset: bool = true
var _materials: DioramaMaterials = null


func _ready() -> void:
	GameManager.current_region_id = region_id
	_materials = DioramaMaterials.new()
	if room_geo != null:
		_materials.apply_recursive(room_geo)
		preload("res://scripts/world/DistrictDetails.gd").new(room_geo).interior(str(name))
	if interactables != null:
		_materials.apply_recursive(interactables)

	_place_player_at_spawn()
	if player != null:
		player.random_encounters_enabled = false
	if hd2d_camera != null and player != null:
		hd2d_camera.set_follow_target(player)
	if debug_overlay != null:
		debug_overlay.bind_world(self, player)

	preload("res://scripts/world/Relief.gd").apply.call_deferred(room_geo)
	set_quality_preset(GameManager.ultra_graphics)
	SceneTransition.set_post_grade_preset("interior_warm")
	AudioManager.start_ambience("rain_loop")
	AudioManager.set_ambience_volume(-28.0)
	AudioManager.play_bgm("bgm_interior", 0.9, true)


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
		spawn_id = "spawn_door"
	var marker: Marker3D = get_node_or_null("SpawnPoints/%s" % spawn_id) as Marker3D
	if marker == null:
		marker = get_node_or_null("SpawnPoints/spawn_door") as Marker3D
	if marker != null:
		player.global_position = marker.global_position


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
