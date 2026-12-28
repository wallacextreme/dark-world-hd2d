class_name MagitekRuins
extends Node3D

@onready var world_env: WorldEnvironment = $WorldEnvironment
@onready var sun_light: DirectionalLight3D = $DirectionalLight3D
@onready var world_geo: Node3D = $WorldGeometry
@onready var interactables: Node3D = get_node_or_null("Interactables") as Node3D
@onready var battle_arena: Node3D = $BattleArena
@onready var boss_arena: Node3D = $BossArena
@onready var reactor_boss_light: OmniLight3D = get_node_or_null("WorldGeometry/ReactorBossLight") as OmniLight3D
@onready var player: Player = get_node_or_null("Player") as Player
@onready var hd2d_camera: HD2DCamera = get_node_or_null("HD2DCamera") as HD2DCamera
@onready var ui_layer: CanvasLayer = get_node_or_null("UILayer") as CanvasLayer
@onready var battle_hud: BattleHUD = get_node_or_null("UILayer/BattleHUD") as BattleHUD
@onready var battle_manager: BattleManager = get_node_or_null("BattleManager") as BattleManager
@onready var debug_overlay: DebugOverlay = get_node_or_null("UILayer/DebugOverlay") as DebugOverlay

var is_ultra_preset: bool = true
var _materials: DioramaMaterials = null
var _default_ambient: Color = Color(0.14, 0.18, 0.28)


func _ready() -> void:
	GameManager.current_region_id = "magitek_ruins"
	if world_env != null and world_env.environment != null:
		_default_ambient = world_env.environment.ambient_light_color

	_materials = DioramaMaterials.new()
	if world_geo != null:
		_materials.apply_recursive(world_geo)
		preload("res://scripts/world/DistrictDetails.gd").new(world_geo).ruins()
		if GameManager.is_puzzle_solved("cistern_gate"):
			preload("res://scripts/world/Tideworks.gd").new(world_geo).entrance(interactables,false)
	if interactables != null:
		preload("res://scripts/world/HarborRoutes.gd").new(world_geo).citizen(interactables,-2.78,13.47,"Mecânica Zila","Antes de tudo isso, as máquinas traziam água para a cidade.")
		_materials.apply_recursive(interactables)

	_place_player_at_spawn()
	if hd2d_camera != null and player != null:
		hd2d_camera.set_follow_target(player)
	if debug_overlay != null:
		debug_overlay.bind_world(self, player)

	if battle_manager != null:
		var automato: EnemyData = load("res://resources/enemies/automato_bronze.tres") as EnemyData
		var espectro: EnemyData = load("res://resources/enemies/espectro_eter.tres") as EnemyData
		var mago: EnemyData = load("res://resources/enemies/mago_sombrio.tres") as EnemyData
		battle_manager.region_enemies = [automato, espectro]
		battle_manager.encounter_formations = [
			[automato, espectro, mago],
			[automato, mago],
		]
		battle_manager.setup_references(self, hd2d_camera, player, battle_arena, battle_hud, ui_layer)
		var colosso: EnemyData = load("res://resources/enemies/colosso_magitek.tres") as EnemyData
		battle_manager.set_boss_arena(boss_arena, colosso)

	preload("res://scripts/world/Relief.gd").apply(world_geo)
	set_quality_preset(GameManager.ultra_graphics)
	SceneTransition.set_post_grade_preset("ruins_magitek")
	AudioManager.start_ambience("rain_loop")
	AudioManager.set_ambience_volume(-26.0)
	AudioManager.play_bgm("bgm_ruins", 0.9, true)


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
	if world_env != null and world_env.environment != null:
		var env: Environment = world_env.environment
		env.sdfgi_enabled = ultra
		env.ssr_enabled = ultra
		env.ssao_enabled = ultra
		env.volumetric_fog_enabled = false
		env.glow_enabled = true
	if sun_light != null:
		sun_light.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if ultra else DirectionalLight3D.SHADOW_ORTHOGONAL
		sun_light.directional_shadow_max_distance = 30.0 if ultra else 22.0
	if world_geo != null:
		for l_name: String in ["GalleryKeyLight", "ReactorBossLight"]:
			var omni: OmniLight3D = world_geo.get_node_or_null(l_name) as OmniLight3D
			if omni != null:
				omni.shadow_enabled = ultra
		var wet_strip: MeshInstance3D = world_geo.get_node_or_null("WetRuinsStrip") as MeshInstance3D
		if wet_strip != null and wet_strip.material_override is ShaderMaterial:
			(wet_strip.material_override as ShaderMaterial).set_shader_parameter("enable_ripples", ultra)
	var motes: GPUParticles3D = get_node_or_null("RuinsSteamMotes") as GPUParticles3D
	if motes != null:
		motes.amount = 65 if ultra else 32
	if hd2d_camera != null and hd2d_camera.has_method("set_quality_preset"):
		hd2d_camera.call("set_quality_preset", ultra)
	if SceneTransition != null and SceneTransition.has_method("set_post_grade_quality"):
		SceneTransition.call("set_post_grade_quality", ultra)
	if battle_manager != null and battle_manager.has_method("apply_battle_quality_preset"):
		battle_manager.call("apply_battle_quality_preset", ultra)


func set_moonlight_dim(dimmed: bool) -> void:
	if sun_light == null:
		return
	var target_energy: float = 0.14 if dimmed else 0.42
	var tw: Tween = create_tween()
	tw.tween_property(sun_light, "light_energy", target_energy, 0.25)


func set_boss_overload_lighting(active: bool) -> void:
	var tw: Tween = create_tween().set_parallel(true)
	if reactor_boss_light != null:
		var target_col: Color = Color("#ff3b2f") if active else Color("#3cb8ff")
		var target_en: float = 4.2 if active else 2.2
		tw.tween_property(reactor_boss_light, "light_color", target_col, 0.45)
		tw.tween_property(reactor_boss_light, "light_energy", target_en, 0.45)
	if world_env != null and world_env.environment != null:
		var target_amb: Color = Color(0.28, 0.10, 0.12) if active else _default_ambient
		tw.tween_property(world_env.environment, "ambient_light_color", target_amb, 0.45)
