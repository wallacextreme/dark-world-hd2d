class_name OutskirtsRoad
extends Node3D

@onready var world_env: WorldEnvironment = $WorldEnvironment
@onready var sun_light: DirectionalLight3D = $DirectionalLight3D
@onready var world_geo: Node3D = $WorldGeometry
@onready var interactables: Node3D = get_node_or_null("Interactables") as Node3D
@onready var battle_arena: Node3D = $BattleArena
@onready var player: Player = get_node_or_null("Player") as Player
@onready var hd2d_camera: HD2DCamera = get_node_or_null("HD2DCamera") as HD2DCamera
@onready var ui_layer: CanvasLayer = get_node_or_null("UILayer") as CanvasLayer
@onready var battle_hud: BattleHUD = get_node_or_null("UILayer/BattleHUD") as BattleHUD
@onready var battle_manager: BattleManager = get_node_or_null("BattleManager") as BattleManager
@onready var debug_overlay: DebugOverlay = get_node_or_null("UILayer/DebugOverlay") as DebugOverlay

var is_ultra_preset: bool = true
var _materials: DioramaMaterials = null


func _ready() -> void:
	GameManager.current_region_id = "outskirts_road"
	_materials = DioramaMaterials.new()
	if world_geo != null:
		_materials.apply_recursive(world_geo)
		preload("res://scripts/world/DistrictDetails.gd").new(world_geo).road()
		preload("res://scripts/world/HarborRoutes.gd").new(world_geo).post(interactables)
	if interactables != null:
		_materials.apply_recursive(interactables)

	_place_player_at_spawn()
	if hd2d_camera != null and player != null:
		hd2d_camera.set_follow_target(player)
	if debug_overlay != null:
		debug_overlay.bind_world(self, player)

	if battle_manager != null:
		var sentinela: EnemyData = load("res://resources/enemies/sentinela_magitek.tres") as EnemyData
		var lobo: EnemyData = load("res://resources/enemies/lobo_magitek.tres") as EnemyData
		var arqueiro: EnemyData = load("res://resources/enemies/arqueiro_imperial.tres") as EnemyData
		var mago: EnemyData = load("res://resources/enemies/mago_sombrio.tres") as EnemyData
		var espectro: EnemyData = load("res://resources/enemies/espectro_eter.tres") as EnemyData
		battle_manager.region_enemies = [sentinela, lobo]
		battle_manager.encounter_formations = [
			[sentinela, mago, arqueiro],
			[mago, espectro, lobo],
		]
		battle_manager.setup_references(self, hd2d_camera, player, battle_arena, battle_hud, ui_layer)

	preload("res://scripts/world/Relief.gd").apply(world_geo)
	set_quality_preset(GameManager.ultra_graphics)
	SceneTransition.set_post_grade_preset("outskirts")
	if TimeOfDayManager != null and TimeOfDayManager.current_period != TimeOfDayManager.Period.NIGHT:
		TimeOfDayManager.apply_to_scene(self, true)
	AudioManager.start_ambience("rain_loop")
	AudioManager.set_ambience_volume(-12.0)
	AudioManager.play_bgm("bgm_village", 0.9, true)


func _unhandled_input(event: InputEvent) -> void:
	if GameManager.popup_open:
		return
	if GameManager.current_state == GameManager.GameState.EXPLORATION and event.is_action_pressed("cycle_time_of_day"):
		if TimeOfDayManager != null:
			AudioManager.play_sfx("ui_move")
			TimeOfDayManager.cycle_period(false)
			get_viewport().set_input_as_handled()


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
		spawn_id = "spawn_from_village"
	var marker: Marker3D = get_node_or_null("SpawnPoints/%s" % spawn_id) as Marker3D
	if marker != null:
		player.global_position = marker.global_position


func set_quality_preset(ultra: bool) -> void:
	is_ultra_preset = ultra
	GameManager.ultra_graphics = ultra
	if world_env == null or world_env.environment == null:
		return
	var env: Environment = world_env.environment
	env.sdfgi_enabled = ultra
	env.ssr_enabled = ultra
	env.ssao_enabled = ultra
	env.volumetric_fog_enabled = ultra
	env.glow_enabled = true


func set_moonlight_dim(dimmed: bool) -> void:
	if sun_light == null:
		return
	var target_energy: float = 0.15 if dimmed else 0.62
	var tw: Tween = create_tween()
	tw.tween_property(sun_light, "light_energy", target_energy, 0.25)
