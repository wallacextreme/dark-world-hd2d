class_name MainWorld
extends Node3D

@onready var world_env: WorldEnvironment = $WorldEnvironment
@onready var sun_light: DirectionalLight3D = $DirectionalLight3D
@onready var village_geo: Node3D = $VillageGeometry
@onready var interactables: Node3D = get_node_or_null("Interactables") as Node3D
@onready var street_lights: Node3D = $StreetLights
@onready var rain_particles: GPUParticles3D = $RainParticles
@onready var dust_particles: GPUParticles3D = $DustParticles
@onready var battle_arena: Node3D = $BattleArena
@onready var player: Player = get_node_or_null("Player") as Player
@onready var hd2d_camera: HD2DCamera = get_node_or_null("HD2DCamera") as HD2DCamera
@onready var ui_layer: CanvasLayer = get_node_or_null("UILayer") as CanvasLayer
@onready var battle_hud: BattleHUD = get_node_or_null("UILayer/BattleHUD") as BattleHUD
@onready var battle_manager: BattleManager = get_node_or_null("BattleManager") as BattleManager
@onready var equipment_menu: EquipmentMenu = get_node_or_null("UILayer/EquipmentMenu") as EquipmentMenu
@onready var notification_popup: NotificationPopup = get_node_or_null("UILayer/NotificationPopup") as NotificationPopup
@onready var debug_overlay: DebugOverlay = get_node_or_null("UILayer/DebugOverlay") as DebugOverlay

@export var preview_only: bool = false

var is_ultra_preset: bool = true
var _materials: DioramaMaterials = null


func _ready() -> void:
	_materials = DioramaMaterials.new()
	if village_geo != null:
		_materials.apply_recursive(village_geo)
		preload("res://scripts/world/DistrictDetails.gd").new(village_geo).village()
		preload("res://scripts/world/PlazaDetails.gd").decorate(village_geo, street_lights)
		preload("res://scripts/world/Filigree.gd").new(village_geo).plaza()
		preload("res://scripts/world/HarborRoutes.gd").new(village_geo).fair(interactables)
		preload("res://scripts/world/ShopStreets.gd").new(village_geo).west(interactables)
		preload("res://scripts/world/Alpine.gd").new(village_geo).passage(interactables,false)
	if interactables != null:
		_materials.apply_recursive(interactables)

	var is_preview: bool = preview_only or GameManager.title_preview_mode
	if is_preview:
		if player != null:
			player.visible = false
			player.set_physics_process(false)
			player.set_process(false)
			player.set_process_unhandled_input(false)
			player.set("random_encounters_enabled", false)
		if hd2d_camera != null:
			hd2d_camera.current = false
			hd2d_camera.set_process(false)
			hd2d_camera.set_process_unhandled_input(false)
		if ui_layer != null:
			ui_layer.visible = false
		if battle_manager != null:
			battle_manager.set_process(false)
			battle_manager.set_process_unhandled_input(false)
		set_quality_preset(GameManager.ultra_graphics)
		return

	GameManager.current_region_id = "valenfort_village"
	_place_player_at_spawn()
	if hd2d_camera != null and player != null:
		hd2d_camera.set_follow_target(player)
	if debug_overlay != null:
		debug_overlay.bind_world(self, player)
	if battle_manager != null:
		var soldado: EnemyData = load("res://resources/enemies/soldado_imperial.tres") as EnemyData
		var lobo: EnemyData = load("res://resources/enemies/lobo_magitek.tres") as EnemyData
		var arqueiro: EnemyData = load("res://resources/enemies/arqueiro_imperial.tres") as EnemyData
		var f0: Array[EnemyData] = [soldado, lobo, arqueiro]
		var f1: Array[EnemyData] = [arqueiro, soldado]
		battle_manager.encounter_formations = [f0, f1]
		battle_manager.setup_references(self, hd2d_camera, player, battle_arena, battle_hud, ui_layer)

	set_quality_preset(GameManager.ultra_graphics)
	SceneTransition.set_post_grade_preset("village_night")
	if TimeOfDayManager != null and TimeOfDayManager.current_period != TimeOfDayManager.Period.NIGHT:
		TimeOfDayManager.apply_to_scene(self, true)
	var audio: Node = get_node_or_null("/root/AudioManager")
	if audio != null:
		audio.call("start_ambience", "rain_loop")
		audio.call("set_ambience_volume", -12.0)
		audio.call("play_bgm", "bgm_village", 0.9, true)

	var qa_gate: int = _get_qa_gate_arg()
	if qa_gate == 2:
		call_deferred("_run_qa_gate_2")
	elif qa_gate == 3:
		call_deferred("_run_qa_gate_3")
	elif qa_gate == 4:
		call_deferred("_run_qa_gate_4")
	elif qa_gate == 5:
		call_deferred("_run_qa_gate_5")
	elif qa_gate == 6:
		call_deferred("_run_qa_gate_6")
	elif qa_gate == 7:
		call_deferred("_run_qa_gate_sprint2")


func _unhandled_input(event: InputEvent) -> void:
	if preview_only or GameManager.title_preview_mode or GameManager.popup_open:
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
		spawn_id = "spawn_default"
	var marker: Marker3D = get_node_or_null("SpawnPoints/%s" % spawn_id) as Marker3D
	if marker == null:
		marker = get_node_or_null("SpawnPoints/spawn_default") as Marker3D
	if marker != null:
		player.global_position = marker.global_position


func _get_qa_gate_arg() -> int:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--qa-gate="):
			return int(arg.replace("--qa-gate=", ""))
	return 0


func set_quality_preset(ultra: bool) -> void:
	is_ultra_preset = ultra
	GameManager.ultra_graphics = ultra
	if world_env != null and world_env.environment != null:
		var env: Environment = world_env.environment
		env.sdfgi_enabled = ultra
		env.ssr_enabled = ultra
		env.ssao_enabled = ultra
		env.volumetric_fog_enabled = ultra
		env.glow_enabled = true
	if sun_light != null:
		sun_light.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if ultra else DirectionalLight3D.SHADOW_ORTHOGONAL
		sun_light.directional_shadow_max_distance = 32.0 if ultra else 24.0
	if street_lights != null:
		for lamp_name: String in ["FlickerLamp_1", "FlickerLamp_2", "FlickerLamp_5"]:
			var omni: OmniLight3D = street_lights.get_node_or_null(lamp_name) as OmniLight3D
			if omni != null:
				omni.shadow_enabled = ultra
	if rain_particles != null:
		rain_particles.amount = 480 if ultra else 220
	if dust_particles != null:
		dust_particles.amount = 96 if ultra else 48
	if village_geo != null:
		for slab_path: String in ["CobblestoneWestPlaza/CobblestoneWestPlazaMesh", "CobblestoneEastCanal/CobblestoneEastCanalMesh"]:
			var mi: MeshInstance3D = village_geo.get_node_or_null(slab_path) as MeshInstance3D
			if mi != null and mi.material_override is ShaderMaterial:
				(mi.material_override as ShaderMaterial).set_shader_parameter("enable_ripples", ultra)
	if hd2d_camera != null and hd2d_camera.has_method("set_quality_preset"):
		hd2d_camera.call("set_quality_preset", ultra)
	if SceneTransition != null and SceneTransition.has_method("set_post_grade_quality"):
		SceneTransition.call("set_post_grade_quality", ultra)
	if battle_manager != null and battle_manager.has_method("apply_battle_quality_preset"):
		battle_manager.call("apply_battle_quality_preset", ultra)


func set_moonlight_dim(dimmed: bool) -> void:
	if sun_light == null:
		return
	var target_energy: float = 0.15 if dimmed else 0.58
	var tw: Tween = create_tween()
	tw.tween_property(sun_light, "light_energy", target_energy, 0.25)


func _run_qa_gate_2() -> void:
	for _i: int in range(25):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/gate2_village.png")
	print("GATE 2 RENDER COMPLETE.")
	_clean_quit(0)


func _run_qa_gate_3() -> void:
	if player != null:
		player.random_encounters_enabled = false
	for _i: int in range(20):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/gate3_exploration.png")
	if equipment_menu != null:
		equipment_menu.open_menu()
	for _i: int in range(4):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/gate3_equipment_menu.png")
	if equipment_menu != null:
		equipment_menu.close_menu()
	print("GATE 3 COMPLETE.")
	_clean_quit(0)


func _run_qa_gate_4() -> void:
	if player != null:
		player.random_encounters_enabled = false
	for _i: int in range(15):
		await get_tree().process_frame
	EventBus.battle_requested.emit()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	while not battle_manager._waiting_for_player_input:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/gate4_battle_core.png")
	print("GATE 4 COMPLETE.")
	_clean_quit(0)


func _run_qa_gate_5() -> void:
	if player != null:
		player.random_encounters_enabled = false
	for _i: int in range(15):
		await get_tree().process_frame
	EventBus.battle_requested.emit()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	while not battle_manager._waiting_for_player_input:
		await get_tree().process_frame
	battle_manager.fill_all_limits_qa()
	battle_manager.submit_qa_command("limit", "limit_break", battle_manager.enemies[0])
	for _i: int in range(12):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/gate5_limit_break.png")
	print("GATE 5 COMPLETE.")
	_clean_quit(0)


func _run_qa_gate_6() -> void:
	if player != null:
		player.random_encounters_enabled = false
	for _i: int in range(15):
		await get_tree().process_frame

	if equipment_menu != null:
		equipment_menu.open_menu()
	var ice_sword: EquipmentData = load("res://resources/items/espada_gelo.tres") as EquipmentData
	GameManager.equip_item("vael", ice_sword)
	if equipment_menu != null:
		equipment_menu.close_menu()
	await get_tree().process_frame

	EventBus.battle_requested.emit()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	var vael_node: CombatantNode = battle_manager.heroes[0]
	var lobo: CombatantNode = battle_manager.enemies[1]
	while battle_manager._pending_hero != vael_node:
		if battle_manager._waiting_for_player_input:
			battle_manager.submit_qa_command("defend")
		await get_tree().process_frame
	var prev_shields: int = lobo.shields
	battle_manager.submit_qa_command("attack", "", lobo)
	await get_tree().process_frame
	while battle_manager._executing_action or not battle_manager._action_queue.is_empty():
		await get_tree().process_frame
	print("[QA E2E] Vael ICE attack hit Lobo shields: %d -> %d (elem=%s)" % [
		prev_shields, lobo.shields, EquipmentData.element_to_name(vael_node.hero_data.get_attack_element())
	])

	set_quality_preset(false)
	await get_tree().process_frame
	set_quality_preset(true)
	await get_tree().process_frame

	var guard_t: int = 0
	while GameManager.current_state == GameManager.GameState.BATTLE and guard_t < 500:
		if battle_manager._waiting_for_player_input:
			battle_manager.fill_all_limits_qa()
			battle_manager.submit_qa_command("limit", "limit_break", lobo)
		await get_tree().process_frame
		guard_t += 1
	if notification_popup != null and notification_popup.visible:
		notification_popup.close_popup()
	while GameManager.current_state != GameManager.GameState.EXPLORATION:
		await get_tree().process_frame
	for _i: int in range(6):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/gate6_final.png")
	print("[QA E2E] Final state=%s time_scale=%.2f ultra=%s" % [
		GameManager.state_to_string(), Engine.time_scale, str(is_ultra_preset)
	])
	print("GATE 6 COMPLETE.")
	_clean_quit(0)


func _run_qa_gate_sprint2() -> void:
	if player != null:
		player.random_encounters_enabled = false
	for _i: int in range(25):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint2_village.png")
	EventBus.battle_requested.emit()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	while not battle_manager._waiting_for_player_input:
		await get_tree().process_frame
	battle_manager.fill_all_limits_qa()
	for _i: int in range(8):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/sprint2_battle_limit.png")
	print("SPRINT 2 VISUAL GATE COMPLETE.")
	_clean_quit(0)


func _clean_quit(code: int) -> void:
	_materials = null
	get_tree().quit(code)
