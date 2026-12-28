class_name ColosseumArena
extends Node3D

@onready var world_env: WorldEnvironment = $WorldEnvironment
@onready var main_spot_l: DirectionalLight3D = $SunLight
@onready var arena_geo: Node3D = $ArenaGeometry
@onready var interactables: Node3D = get_node_or_null("Interactables") as Node3D
@onready var battle_arena: Node3D = $BattleArena
@onready var player: Player = get_node_or_null("Player") as Player
@onready var hd2d_camera: HD2DCamera = get_node_or_null("HD2DCamera") as HD2DCamera
@onready var ui_layer: CanvasLayer = get_node_or_null("UILayer") as CanvasLayer
@onready var battle_hud: BattleHUD = get_node_or_null("UILayer/BattleHUD") as BattleHUD
@onready var battle_manager: BattleManager = get_node_or_null("BattleManager") as BattleManager
@onready var debug_overlay: DebugOverlay = get_node_or_null("UILayer/DebugOverlay") as DebugOverlay
@onready var colosseum_menu: Control = get_node_or_null("UILayer/ColosseumMenu") as Control
@onready var arena_crowd: ArenaCrowd = get_node_or_null("ArenaCrowd") as ArenaCrowd
@onready var arena_key_light: OmniLight3D = get_node_or_null("ArenaMainLight") as OmniLight3D

var is_ultra_preset: bool = true
var _materials: DioramaMaterials = null
var _default_ambient: Color = Color(0.24, 0.21, 0.19)


func _ready() -> void:
	GameManager.current_region_id = "colosseum_arena"
	if world_env != null and world_env.environment != null:
		_default_ambient = world_env.environment.ambient_light_color

	_materials = DioramaMaterials.new()
	if arena_geo != null:
		_materials.apply_recursive(arena_geo)
		preload("res://scripts/world/DistrictDetails.gd").new(arena_geo).arena()
	if interactables != null:
		_materials.apply_recursive(interactables)

	_place_player_at_spawn()
	if player != null:
		player.random_encounters_enabled = false
	if hd2d_camera != null and player != null:
		hd2d_camera.set_follow_target(player)
	if debug_overlay != null:
		debug_overlay.bind_world(self, player)

	if battle_manager != null:
		battle_manager.setup_references(self, hd2d_camera, player, battle_arena, battle_hud, ui_layer)

	if colosseum_menu != null:
		colosseum_menu.connect("match_confirmed", _on_match_confirmed)
	if not EventBus.colosseum_menu_requested.is_connected(open_colosseum_menu):
		EventBus.colosseum_menu_requested.connect(open_colosseum_menu)

	preload("res://scripts/world/Relief.gd").apply(arena_geo)
	set_quality_preset(GameManager.ultra_graphics)
	SceneTransition.set_post_grade_preset("colosseum_sunset")
	AudioManager.stop_ambience()
	AudioManager.play_bgm("bgm_colosseum", 0.9, true)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("debug_start_battle"):
		if GameManager.can_open_menu() and colosseum_menu != null and not colosseum_menu.visible:
			open_colosseum_menu()
			get_viewport().set_input_as_handled()


func open_colosseum_menu() -> void:
	if colosseum_menu != null and GameManager.can_open_menu():
		colosseum_menu.call("open_menu")


func _on_match_confirmed(tier_data: Dictionary) -> void:
	if battle_manager != null:
		battle_manager.call("start_arena_match", tier_data)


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


func set_moonlight_dim(dimmed: bool) -> void:
	if main_spot_l == null:
		return
	var target_e: float = 0.45 if dimmed else 1.05
	var tw: Tween = create_tween()
	tw.tween_property(main_spot_l, "light_energy", target_e, 0.25)


func set_boss_overload_lighting(active: bool) -> void:
	var tw: Tween = create_tween().set_parallel(true)
	if arena_key_light != null:
		var target_col: Color = Color("#ff5b2e") if active else Color("#ffd494")
		var target_en: float = 2.1 if active else 1.15
		tw.tween_property(arena_key_light, "light_color", target_col, 0.45)
		tw.tween_property(arena_key_light, "light_energy", target_en, 0.45)
	if world_env != null and world_env.environment != null:
		var target_amb: Color = Color(0.32, 0.14, 0.10) if active else _default_ambient
		tw.tween_property(world_env.environment, "ambient_light_color", target_amb, 0.45)
