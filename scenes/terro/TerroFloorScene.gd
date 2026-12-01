class_name TerroFloorScene
extends Node3D

@onready var world_env: WorldEnvironment = $WorldEnvironment
@onready var sun_light: DirectionalLight3D = $DirectionalLight3D
@onready var generated_floor: Node3D = $GeneratedFloor
@onready var interactables: Node3D = $Interactables
@onready var player: Player = $Player
@onready var hd2d_camera: HD2DCamera = $HD2DCamera
@onready var ui_layer: CanvasLayer = $UILayer
@onready var hud_layer: CanvasLayer = $TerroHUDLayer
@onready var expedition_hud: TerroExpeditionHUD = $TerroHUDLayer/TerroExpeditionHUD
@onready var debug_overlay: DebugOverlay = get_node_or_null("UILayer/DebugOverlay") as DebugOverlay
@onready var battle_arena: Node3D = $BattleArena
@onready var battle_manager: BattleManager = get_node_or_null("BattleManager") as BattleManager
@onready var battle_hud: BattleHUD = get_node_or_null("UILayer/BattleHUD") as BattleHUD

var is_ultra_preset: bool = true
var active_floor_data: TerroFloorData = null
var active_region: TerroRegionData = null
var room_modules: Dictionary = {}
var _mat_cache: Dictionary = {}
var _transitioning: bool = false


func _ready() -> void:
	_build_active_floor()


func _build_active_floor() -> void:
	var structure: TerroTypes.Structure = TerroTypes.Structure.FOSSO
	var floor_num: int = 1
	if not GameManager.terro_pending_launch.is_empty():
		structure = int(GameManager.terro_pending_launch.get("structure", 0)) as TerroTypes.Structure
		floor_num = int(GameManager.terro_pending_launch.get("floor_num", 1))
	elif GameManager.terro_progress.has_active_expedition(TerroTypes.Structure.TORRE):
		structure = TerroTypes.Structure.TORRE
		floor_num = int(GameManager.terro_progress.get_summary(structure)["current_floor"])
	elif GameManager.terro_progress.has_active_expedition(TerroTypes.Structure.FOSSO):
		structure = TerroTypes.Structure.FOSSO
		floor_num = int(GameManager.terro_progress.get_summary(structure)["current_floor"])

	if not GameManager.terro_progress.has_active_expedition(structure):
		GameManager.terro_progress.start_expedition(structure, floor_num, TerroSeed.generate_master_seed())

	var tr: Dictionary = GameManager.terro_progress.get_track(structure)
	var exp_dict: Dictionary = tr.get("active_expedition", {}) as Dictionary
	var mseed: int = int(exp_dict.get("master_seed", 123456))
	var eid: String = str(exp_dict.get("expedition_id", "exp_default"))
	exp_dict["floor_num"] = floor_num

	active_region = TerroCatalog.get_region_for_floor(structure, floor_num)
	active_floor_data = TerroGenerator.generate_floor(structure, floor_num, mseed, eid, false)
	exp_dict["floor_seed"] = active_floor_data.floor_seed

	GameManager.current_region_id = "terro_torre" if structure == TerroTypes.Structure.TORRE else "terro_fosso"
	_apply_region_atmosphere()
	_instantiate_rooms()
	_place_player_at_entrance()

	if hd2d_camera != null and player != null:
		hd2d_camera.set_follow_target(player)
	if debug_overlay != null:
		debug_overlay.bind_world(self, player)
	if battle_manager != null and battle_hud != null:
		battle_manager.setup_references(self, hd2d_camera, player, battle_arena, battle_hud, ui_layer)
	if expedition_hud != null:
		expedition_hud.update_floor_info(active_floor_data, active_region)
		if not expedition_hud.retreat_requested.is_connected(_on_retreat_requested):
			expedition_hud.retreat_requested.connect(_on_retreat_requested)

	set_quality_preset(GameManager.ultra_graphics)
	SceneTransition.set_post_grade_preset("terro_torre" if structure == TerroTypes.Structure.TORRE else "terro_fosso")
	if active_region != null:
		AudioManager.stop_ambience()
		AudioManager.play_bgm(active_region.bgm_id, 0.85, true)
	EventBus.terro_floor_entered.emit(TerroTypes.structure_to_id(structure), floor_num, active_floor_data.floor_seed)


func _apply_region_atmosphere() -> void:
	if active_region == null or world_env == null or world_env.environment == null:
		return
	var env: Environment = world_env.environment
	var is_torre: bool = active_region.structure == TerroTypes.Structure.TORRE
	env.background_color = active_region.fog_color
	env.fog_light_color = active_region.fog_color.lerp(active_region.palette_accent, 0.14)
	env.fog_density = 0.008 if is_torre else 0.013
	env.ambient_light_color = active_region.palette_secondary.lerp(Color.WHITE, 0.22 if is_torre else 0.12)
	env.ambient_light_energy = 0.54 if is_torre else 0.40
	if sun_light != null:
		sun_light.light_color = Color("#fff0d4") if is_torre else Color("#b8ccff")
		sun_light.light_energy = 0.62 if is_torre else 0.46


func _instantiate_rooms() -> void:
	for c: Node in generated_floor.get_children():
		c.queue_free()
	for c: Node in interactables.get_children():
		c.queue_free()
	room_modules.clear()
	_mat_cache.clear()

	# Index locked edges per room & direction
	var locked_by_room: Dictionary = {}
	for e: Dictionary in active_floor_data.edges:
		if bool(e.get("locked", false)):
			var a: String = str(e["from"])
			var b: String = str(e["to"])
			var d: int = int(e["dir"])
			var opp: int = int(TerroTypes.opposite_dir(d as TerroTypes.Direction))
			var k_id: String = str(e.get("key_id", ""))
			if not locked_by_room.has(a):
				locked_by_room[a] = {}
			if not locked_by_room.has(b):
				locked_by_room[b] = {}
			(locked_by_room[a] as Dictionary)[d] = k_id
			(locked_by_room[b] as Dictionary)[opp] = k_id

	for rdict: Dictionary in active_floor_data.rooms:
		var rid: String = str(rdict["id"])
		var mod: TerroRoomModule = TerroRoomModule.new()
		generated_floor.add_child(mod)
		var lmap: Dictionary = locked_by_room.get(rid, {}) as Dictionary
		mod.build_from_data(rdict, active_region, lmap, _mat_cache)
		room_modules[rid] = mod

	# Spawn Exit Portal in exit_room_id
	var exit_mod: TerroRoomModule = room_modules.get(active_floor_data.exit_room_id) as TerroRoomModule
	if exit_mod != null:
		_spawn_exit_portal(exit_mod.global_position + Vector3(0.0, 0.0, -0.5))


func _spawn_exit_portal(world_pos: Vector3) -> void:
	var ep: TerroExitPortal = TerroExitPortal.new()
	ep.name = "TerroExitPortal"
	ep.position = world_pos

	var orb: MeshInstance3D = MeshInstance3D.new()
	orb.name = "OrbMesh"
	var sm: SphereMesh = SphereMesh.new()
	sm.radius = 0.55
	sm.height = 1.25
	orb.mesh = sm
	orb.position = Vector3(0.0, 1.45, 0.0)
	ep.add_child(orb)

	var col: CollisionShape3D = CollisionShape3D.new()
	col.name = "InteractCol"
	var shp: BoxShape3D = BoxShape3D.new()
	shp.size = Vector3(2.2, 2.2, 2.2)
	col.shape = shp
	col.position = Vector3(0.0, 1.1, 0.0)
	ep.add_child(col)

	var lbl: Label3D = Label3D.new()
	lbl.name = "PromptLabel"
	lbl.position = Vector3(0.0, 2.55, 0.0)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.modulate = Color("#fff4cf")
	lbl.visible = false
	ep.add_child(lbl)

	interactables.add_child(ep)
	var is_torre: bool = active_floor_data.structure == TerroTypes.Structure.TORRE
	var next_floor: int = active_floor_data.floor_num + 1
	var p_txt: String = "[Enter / Clique] Retornar ao Santuário (Andar 150 Concluído)" if next_floor > TerroTypes.MAX_FLOOR else "[Enter / Clique] Avançar para Andar %d" % next_floor
	ep.set_portal_style(Color("#7ce8ff") if is_torre else Color("#ff5b6e"), p_txt)
	ep.triggered.connect(_on_exit_portal_triggered)


func _place_player_at_entrance() -> void:
	if player == null:
		return
	player.random_encounters_enabled = false
	var ent_mod: TerroRoomModule = room_modules.get(active_floor_data.entrance_room_id) as TerroRoomModule
	if ent_mod != null:
		player.global_position = ent_mod.get_player_spawn_pos()


func _on_exit_portal_triggered() -> void:
	if _transitioning or active_floor_data == null:
		return
	_transitioning = true
	var st: TerroTypes.Structure = active_floor_data.structure
	GameManager.terro_progress.record_floor_cleared(st, active_floor_data.floor_num)
	EventBus.terro_floor_cleared.emit(TerroTypes.structure_to_id(st), active_floor_data.floor_num)
	if active_floor_data.floor_num >= TerroTypes.MAX_FLOOR:
		_on_retreat_requested()
		return
	GameManager.terro_pending_launch = {
		"structure": int(st),
		"floor_num": active_floor_data.floor_num + 1,
	}
	SceneTransition.transition_to("res://scenes/terro/TerroFloorScene.tscn", "spawn_entrance", 0.25)


func _on_retreat_requested() -> void:
	if active_floor_data != null:
		EventBus.terro_expedition_retreated.emit(TerroTypes.structure_to_id(active_floor_data.structure))
	GameManager.terro_pending_launch.clear()
	SceneTransition.transition_to("res://scenes/terro/TerroSanctuary.tscn", "spawn_entrance", 0.28)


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
