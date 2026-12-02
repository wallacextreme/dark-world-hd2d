extends Node

enum Period {
	NIGHT,
	DAWN,
	DAY,
	DUSK,
}

const PERIOD_CYCLE: Array[int] = [Period.NIGHT, Period.DAWN, Period.DAY, Period.DUSK]

var current_period: Period = Period.NIGHT
var auto_cycle_enabled: bool = false
var _auto_timer: float = 0.0
var _transition_tween: Tween = null


func _process(delta: float) -> void:
	if not auto_cycle_enabled:
		return
	if GameManager == null or GameManager.current_state != GameManager.GameState.EXPLORATION:
		return
	_auto_timer += delta
	if _auto_timer >= 45.0:
		_auto_timer = 0.0
		cycle_period()


static func period_label(period: int = -1) -> String:
	match period:
		Period.DAWN:
			return "Amanhecer"
		Period.DAY:
			return "Dia"
		Period.DUSK:
			return "Crepúsculo"
		_:
			return "Noite"


func get_current_label() -> String:
	return period_label(int(current_period))


func cycle_period(instant: bool = false) -> void:
	var idx: int = PERIOD_CYCLE.find(int(current_period))
	var next_idx: int = (idx + 1) % PERIOD_CYCLE.size()
	set_period(PERIOD_CYCLE[next_idx] as Period, instant)


func set_period(period: Period, instant: bool = false) -> void:
	current_period = period
	_auto_timer = 0.0
	var cur: Node = get_tree().current_scene
	var world_target: Node = null
	if cur != null:
		if cur is MainWorld or cur is OutskirtsRoad:
			world_target = cur
		else:
			world_target = cur.get_node_or_null("MainWorld")
			if world_target == null:
				world_target = cur.get_node_or_null("OutskirtsRoad")
	if world_target != null:
		apply_to_scene(world_target, instant)
	if EventBus != null:
		EventBus.time_of_day_changed.emit(int(current_period), get_current_label())


func apply_to_scene(scene: Node, instant: bool = false) -> void:
	if scene == null or not is_instance_valid(scene):
		return
	var cfg: Dictionary = _get_period_config(current_period)
	var dur: float = 0.0 if instant else 0.75

	if _transition_tween != null and _transition_tween.is_valid():
		_transition_tween.kill()
		_transition_tween = null

	var sun: DirectionalLight3D = scene.get_node_or_null("DirectionalLight3D") as DirectionalLight3D
	var world_env: WorldEnvironment = scene.get_node_or_null("WorldEnvironment") as WorldEnvironment
	var street_lights: Node = scene.get_node_or_null("StreetLights")
	var rain: GPUParticles3D = scene.get_node_or_null("RainParticles") as GPUParticles3D
	var mats: Variant = scene.get("_materials")

	var is_outskirts: bool = scene is OutskirtsRoad
	var grade_id: String = str(cfg.get("post_grade", "village_night"))
	if is_outskirts and current_period == Period.NIGHT:
		grade_id = "outskirts"
	if SceneTransition != null:
		SceneTransition.set_post_grade_preset(grade_id)

	if rain != null:
		rain.emitting = bool(cfg.get("rain", true))

	var lamp_e: float = float(cfg.get("lamp_energy", 1.45))
	var win_e: float = float(cfg.get("window_em", 1.35))
	var glass_e: float = float(cfg.get("lamp_glass_em", 2.1))

	if dur <= 0.01:
		if sun != null:
			sun.light_color = cfg["sun_color"] as Color
			sun.light_energy = float(cfg["sun_energy"])
			sun.rotation_degrees = cfg["sun_rot"] as Vector3
		if world_env != null and world_env.environment != null:
			_apply_env_instant(world_env.environment, cfg)
		if street_lights != null:
			for ch: Node in street_lights.get_children():
				if ch is FlickerLight:
					(ch as FlickerLight).base_energy = lamp_e
					(ch as FlickerLight).visible = lamp_e > 0.05
		if mats is DioramaMaterials:
			var dm: DioramaMaterials = mats as DioramaMaterials
			if dm.mat_window_glow != null:
				dm.mat_window_glow.emission_energy_multiplier = win_e
			if dm.mat_lamp_glass != null:
				dm.mat_lamp_glass.emission_energy_multiplier = glass_e
		return

	_transition_tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	if sun != null:
		_transition_tween.tween_property(sun, "light_color", cfg["sun_color"] as Color, dur)
		_transition_tween.tween_property(sun, "light_energy", float(cfg["sun_energy"]), dur)
		_transition_tween.tween_property(sun, "rotation_degrees", cfg["sun_rot"] as Vector3, dur)

	if world_env != null and world_env.environment != null:
		var env: Environment = world_env.environment
		env.tonemap_mode = Environment.TONE_MAPPER_ACES
		env.glow_hdr_threshold = 1.24
		env.glow_intensity = 0.36
		_transition_tween.tween_property(env, "ambient_light_energy", float(cfg["ambient_energy"]), dur)
		_transition_tween.tween_property(env, "volumetric_fog_density", float(cfg["fog_density"]), dur)
		_transition_tween.tween_property(env, "volumetric_fog_albedo", cfg["fog_albedo"] as Color, dur)
		if env.sky != null and env.sky.sky_material is ProceduralSkyMaterial:
			var sky_m: ProceduralSkyMaterial = env.sky.sky_material as ProceduralSkyMaterial
			_transition_tween.tween_property(sky_m, "sky_top_color", cfg["sky_top"] as Color, dur)
			_transition_tween.tween_property(sky_m, "sky_horizon_color", cfg["sky_horizon"] as Color, dur)
			_transition_tween.tween_property(sky_m, "ground_horizon_color", cfg["ground_horizon"] as Color, dur)

	if street_lights != null:
		for ch: Node in street_lights.get_children():
			if ch is FlickerLight:
				var fl: FlickerLight = ch as FlickerLight
				fl.visible = true
				_transition_tween.tween_property(fl, "base_energy", lamp_e, dur)

	if mats is DioramaMaterials:
		var dm: DioramaMaterials = mats as DioramaMaterials
		if dm.mat_window_glow != null:
			_transition_tween.tween_property(dm.mat_window_glow, "emission_energy_multiplier", win_e, dur)
		if dm.mat_lamp_glass != null:
			_transition_tween.tween_property(dm.mat_lamp_glass, "emission_energy_multiplier", glass_e, dur)


func _apply_env_instant(env: Environment, cfg: Dictionary) -> void:
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.glow_hdr_threshold = 1.24
	env.glow_intensity = 0.36
	env.ambient_light_energy = float(cfg["ambient_energy"])
	env.volumetric_fog_density = float(cfg["fog_density"])
	env.volumetric_fog_albedo = cfg["fog_albedo"] as Color
	if env.sky != null and env.sky.sky_material is ProceduralSkyMaterial:
		var sky_m: ProceduralSkyMaterial = env.sky.sky_material as ProceduralSkyMaterial
		sky_m.sky_top_color = cfg["sky_top"] as Color
		sky_m.sky_horizon_color = cfg["sky_horizon"] as Color
		sky_m.ground_horizon_color = cfg["ground_horizon"] as Color


static func _get_period_config(period: Period) -> Dictionary:
	match period:
		Period.DAWN:
			return {
				"sun_rot": Vector3(-24.0, 62.0, 0.0),
				"sun_color": Color("#ffbe88"),
				"sun_energy": 0.74,
				"ambient_energy": 0.40,
				"fog_density": 0.011,
				"fog_albedo": Color(0.76, 0.62, 0.64),
				"sky_top": Color(0.24, 0.30, 0.54),
				"sky_horizon": Color(0.84, 0.60, 0.46),
				"ground_horizon": Color(0.32, 0.25, 0.32),
				"lamp_energy": 0.55,
				"window_em": 0.75,
				"lamp_glass_em": 1.1,
				"rain": false,
				"post_grade": "village_dawn",
			}
		Period.DAY:
			return {
				"sun_rot": Vector3(-56.0, 22.0, 0.0),
				"sun_color": Color("#fff2dc"),
				"sun_energy": 0.88,
				"ambient_energy": 0.50,
				"fog_density": 0.005,
				"fog_albedo": Color(0.68, 0.80, 0.94),
				"sky_top": Color(0.24, 0.48, 0.82),
				"sky_horizon": Color(0.62, 0.78, 0.92),
				"ground_horizon": Color(0.34, 0.42, 0.52),
				"lamp_energy": 0.0,
				"window_em": 0.10,
				"lamp_glass_em": 0.15,
				"rain": false,
				"post_grade": "village_day",
			}
		Period.DUSK:
			return {
				"sun_rot": Vector3(-22.0, -52.0, 0.0),
				"sun_color": Color("#ff9848"),
				"sun_energy": 0.84,
				"ambient_energy": 0.35,
				"fog_density": 0.012,
				"fog_albedo": Color(0.74, 0.44, 0.34),
				"sky_top": Color(0.18, 0.14, 0.34),
				"sky_horizon": Color(0.84, 0.44, 0.24),
				"ground_horizon": Color(0.28, 0.16, 0.20),
				"lamp_energy": 1.25,
				"window_em": 1.25,
				"lamp_glass_em": 1.85,
				"rain": false,
				"post_grade": "village_dusk",
			}
		_:
			return {
				"sun_rot": Vector3(-42.0, 28.0, 0.0),
				"sun_color": Color(0.419608, 0.545098, 0.741176, 1.0),
				"sun_energy": 0.58,
				"ambient_energy": 0.30,
				"fog_density": 0.015,
				"fog_albedo": Color(0.35, 0.46, 0.68),
				"sky_top": Color(0.04, 0.06, 0.14),
				"sky_horizon": Color(0.13, 0.18, 0.30),
				"ground_horizon": Color(0.08, 0.11, 0.19),
				"lamp_energy": 1.45,
				"window_em": 1.35,
				"lamp_glass_em": 2.1,
				"rain": true,
				"post_grade": "village_night",
			}
