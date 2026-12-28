class_name BattleVisualDirector
extends RefCounted

var _active: bool = false
var _world: Node = null
var _arena: Node3D = null
var _profile: BattleArenaProfile = null
var _world_env: WorldEnvironment = null

var _saved_env: Dictionary = {}
var _hidden_nodes: Array[Node3D] = []
var _mood_tween: Tween = null
var _rim_light: OmniLight3D = null
var _base_key_energy: float = 1.45
var _base_enemy_energy: float = 1.85
var _base_rim_energy: float = 1.0


func enter_battle(
	world: Node,
	arena: Node3D,
	heroes: Array[CombatantNode],
	enemies: Array[CombatantNode],
	region_id: String,
	is_boss: bool = false
) -> void:
	if world == null or arena == null:
		return
	_active = true
	_world = world
	_arena = arena
	_profile = BattleArenaProfile.get_profile_for_region(region_id, is_boss)
	_hidden_nodes.clear()

	# Hide non-battle NPCs and idle BossTrigger so nothing photobombs or duplicates in combat
	var npcs_node: Node3D = world.get_node_or_null("NPCs") as Node3D
	if npcs_node != null and npcs_node.visible:
		npcs_node.visible = false
		_hidden_nodes.append(npcs_node)
	if is_boss:
		var boss_trig: Node3D = world.get_node_or_null("Interactables/BossTrigger") as Node3D
		if boss_trig != null and boss_trig.visible:
			boss_trig.visible = false
			_hidden_nodes.append(boss_trig)

	# Hide off-screen CanalWater & far StreetLights (>18m) during East Terrace battle to cut screen_texture copy & omni passes
	if arena.global_position.x > 14.0:
		var canal_water: Node3D = world.get_node_or_null("VillageGeometry/CanalWater") as Node3D
		if canal_water != null and canal_water.visible:
			canal_water.visible = false
			_hidden_nodes.append(canal_water)
	var street_lights: Node3D = world.get_node_or_null("StreetLights") as Node3D
	if street_lights != null:
		var a_pos: Vector3 = arena.global_position
		for ch: Node in street_lights.get_children():
			if ch is OmniLight3D and (ch as OmniLight3D).visible and not ch.name.begins_with("ArenaBrazierLight"):
				if (ch as OmniLight3D).global_position.distance_to(a_pos) > 18.0:
					(ch as OmniLight3D).visible = false
					_hidden_nodes.append(ch as Node3D)

	# Snapshot WorldEnvironment for clean restoration on battle exit
	_world_env = world.get_node_or_null("WorldEnvironment") as WorldEnvironment
	_saved_env.clear()
	if _world_env != null and _world_env.environment != null:
		var env: Environment = _world_env.environment
		_saved_env = {
			"ambient_light_color": env.ambient_light_color,
			"ambient_light_energy": env.ambient_light_energy,
			"tonemap_exposure": env.tonemap_exposure,
			"glow_intensity": env.glow_intensity,
			"glow_bloom": env.glow_bloom,
			"volumetric_fog_density": env.volumetric_fog_density,
			"fog_density": env.fog_density,
		}
		env.ambient_light_color = _profile.ambient_color
		env.ambient_light_energy = _profile.ambient_energy
		env.tonemap_exposure = _profile.exposure
		env.glow_intensity = _profile.glow_intensity
		env.glow_bloom = _profile.glow_bloom
		env.volumetric_fog_density = float(_saved_env["volumetric_fog_density"]) * _profile.fog_density_mult

	# Apply warm/cool 3-point NON-SHADOWED battle lighting rig
	_setup_battle_lights(heroes, enemies)

	# Configure volumetric god-rays inside arena
	var ultra: bool = GameManager.ultra_graphics if GameManager != null else true
	apply_quality_preset(ultra)

	# Push battle-specific post-grade preset via SceneTransition
	if SceneTransition != null and SceneTransition.has_method("apply_custom_post_grade") and not _profile.post_grade_preset.is_empty():
		SceneTransition.call("apply_custom_post_grade", _profile.post_grade_preset)


func _setup_battle_lights(heroes: Array[CombatantNode], enemies: Array[CombatantNode]) -> void:
	if _arena == null or _profile == null:
		return
	_base_key_energy = _profile.hero_key_energy
	_base_enemy_energy = _profile.enemy_key_energy
	_base_rim_energy = _profile.rim_light_energy

	var key_light: OmniLight3D = _arena.get_node_or_null("ArenaKeyLight") as OmniLight3D
	if key_light == null:
		key_light = OmniLight3D.new()
		key_light.name = "ArenaKeyLight"
		key_light.shadow_enabled = false
		_arena.add_child(key_light)
	key_light.shadow_enabled = false
	key_light.light_color = _profile.hero_key_color
	key_light.light_energy = _base_key_energy
	key_light.omni_range = 13.0
	if not heroes.is_empty():
		var h_avg: Vector3 = Vector3.ZERO
		for h: CombatantNode in heroes:
			h_avg += h.global_position
		h_avg /= float(heroes.size())
		key_light.global_position = h_avg + Vector3(0.6, 2.8, 2.6)
	key_light.visible = true

	var enemy_fill: OmniLight3D = _arena.get_node_or_null("ArenaEnemyFillLight") as OmniLight3D
	if enemy_fill == null:
		enemy_fill = OmniLight3D.new()
		enemy_fill.name = "ArenaEnemyFillLight"
		enemy_fill.shadow_enabled = false
		_arena.add_child(enemy_fill)
	enemy_fill.shadow_enabled = false
	enemy_fill.light_color = _profile.enemy_key_color
	enemy_fill.light_energy = _base_enemy_energy
	enemy_fill.omni_range = 9.5
	if not enemies.is_empty():
		var e_avg: Vector3 = Vector3.ZERO
		for e: CombatantNode in enemies:
			e_avg += e.global_position
		e_avg /= float(enemies.size())
		enemy_fill.global_position = e_avg + Vector3(1.2, 2.4, 2.5)
	enemy_fill.visible = true

	_rim_light = _arena.get_node_or_null("ArenaRimLight") as OmniLight3D
	if _rim_light == null:
		_rim_light = OmniLight3D.new()
		_rim_light.name = "ArenaRimLight"
		_rim_light.shadow_enabled = false
		_arena.add_child(_rim_light)
	_rim_light.shadow_enabled = false
	_rim_light.light_color = _profile.rim_light_color
	_rim_light.light_energy = _base_rim_energy
	_rim_light.omni_range = 14.0
	_rim_light.position = Vector3(0.0, 3.6, -3.2)
	_rim_light.visible = true


func set_limit_break_mood(active: bool, accent_color: Color = Color("#ffcf56")) -> void:
	if not _active or _arena == null or not is_instance_valid(_arena):
		return
	if _mood_tween != null and _mood_tween.is_valid():
		_mood_tween.kill()
	_mood_tween = _arena.create_tween().set_parallel(true)

	var key_light: OmniLight3D = _arena.get_node_or_null("ArenaKeyLight") as OmniLight3D
	var enemy_fill: OmniLight3D = _arena.get_node_or_null("ArenaEnemyFillLight") as OmniLight3D
	if _world_env != null and _world_env.environment != null and _profile != null:
		var env: Environment = _world_env.environment
		var target_amb: float = _profile.ambient_energy * (0.42 if active else 1.0)
		_mood_tween.tween_property(env, "ambient_light_energy", target_amb, 0.22)
	if key_light != null:
		_mood_tween.tween_property(key_light, "light_energy", _base_key_energy * (0.52 if active else 1.0), 0.22)
	if enemy_fill != null:
		_mood_tween.tween_property(enemy_fill, "light_energy", _base_enemy_energy * (0.48 if active else 1.0), 0.22)
	if _rim_light != null and _profile != null:
		_mood_tween.tween_property(_rim_light, "light_color", accent_color if active else _profile.rim_light_color, 0.22)
		_mood_tween.tween_property(_rim_light, "light_energy", _base_rim_energy * (2.1 if active else 1.0), 0.22)


func pulse_break_flash() -> void:
	if not _active or _arena == null or not is_instance_valid(_arena) or _profile == null:
		return
	if _rim_light != null and is_instance_valid(_rim_light):
		var tw: Tween = _arena.create_tween()
		_rim_light.light_color = Color("#88e4ff")
		_rim_light.light_energy = _base_rim_energy * 2.2
		tw.tween_property(_rim_light, "light_energy", _base_rim_energy, 0.34).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(_rim_light, "light_color", _profile.rim_light_color, 0.34)


func apply_quality_preset(ultra: bool) -> void:
	if not _active or _arena == null or not is_instance_valid(_arena) or _profile == null:
		return
	# Strictly keep all arena battle rig lights shadow-free; hide god rays in Leve (F1)
	for child: Node in _arena.get_children():
		if child is MeshInstance3D and child.name.begins_with("BattleGodRay"):
			var ray: MeshInstance3D = child as MeshInstance3D
			ray.visible = ultra
			var smat: ShaderMaterial = ray.material_override as ShaderMaterial
			if smat != null:
				smat.set_shader_parameter("ray_color", _profile.god_ray_color)
				smat.set_shader_parameter("ray_alpha", _profile.god_ray_alpha if ultra else 0.0)
	if _rim_light != null and is_instance_valid(_rim_light):
		_rim_light.shadow_enabled = false
		_rim_light.light_energy = _base_rim_energy if ultra else (_base_rim_energy * 0.72)


func exit_battle() -> void:
	if _mood_tween != null and _mood_tween.is_valid():
		_mood_tween.kill()
		_mood_tween = null

	for n: Node3D in _hidden_nodes:
		if is_instance_valid(n):
			n.visible = true
	_hidden_nodes.clear()

	if _world_env != null and is_instance_valid(_world_env) and _world_env.environment != null and not _saved_env.is_empty():
		var env: Environment = _world_env.environment
		env.ambient_light_color = _saved_env["ambient_light_color"] as Color
		env.ambient_light_energy = float(_saved_env["ambient_light_energy"])
		env.tonemap_exposure = float(_saved_env["tonemap_exposure"])
		env.glow_intensity = float(_saved_env["glow_intensity"])
		env.glow_bloom = float(_saved_env["glow_bloom"])
		env.volumetric_fog_density = float(_saved_env["volumetric_fog_density"])
		env.fog_density = float(_saved_env["fog_density"])
	_saved_env.clear()

	if _arena != null and is_instance_valid(_arena):
		var enemy_fill: OmniLight3D = _arena.get_node_or_null("ArenaEnemyFillLight") as OmniLight3D
		if enemy_fill != null:
			enemy_fill.visible = false
		if _rim_light != null and is_instance_valid(_rim_light):
			_rim_light.visible = false

	if SceneTransition != null and SceneTransition.has_method("restore_post_grade"):
		SceneTransition.call("restore_post_grade")

	_active = false
	_world = null
	_arena = null
	_profile = null
	_world_env = null
	_rim_light = null
