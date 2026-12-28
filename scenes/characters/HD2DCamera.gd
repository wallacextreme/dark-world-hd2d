class_name HD2DCamera
extends Camera3D

@export var target_path: NodePath
@export var follow_offset: Vector3 = Vector3(0.0, 6.0, 11.4)
@export var follow_smooth: float = 7.5
@export var base_rotation_deg: Vector3 = Vector3(-28.5, 0.0, 0.0)
@export var base_fov: float = 31.0
@export var use_bounds: bool = false
@export var bounds_min: Vector3 = Vector3(-100.0, -100.0, -100.0)
@export var bounds_max: Vector3 = Vector3(100.0, 100.0, 100.0)
@export var dof_near_dist: float = 9.2
@export var dof_far_dist: float = 17.5
@export var dof_amount: float = 0.14

var _target: Node3D = null
var _follow_enabled: bool = true
var _anchor_pos: Vector3 = Vector3.ZERO
var _trauma: float = 0.0
var _shake_noise: FastNoiseLite = FastNoiseLite.new()
var _noise_time: float = 0.0

var _classic_offset: Vector3 = Vector3.ZERO
var _classic_rot_deg: Vector3 = Vector3.ZERO
var _classic_fov: float = 31.0
var _classic_dof_near: float = 9.2
var _classic_dof_far: float = 17.5
var _classic_dof_amount: float = 0.14

var _in_battle: bool = false
var _battle_classic_pos: Vector3 = Vector3.ZERO
var _battle_center: Vector3 = Vector3.ZERO
var _battle_classic_fov: float = 34.0
var _mode_tween: Tween = null
var _action_focus_tween: Tween = null
var _target_bias_tween: Tween = null
var _last_bias_pos: Vector3 = Vector3.ZERO
var _bias_active: bool = false


func _ready() -> void:
	_classic_offset = follow_offset
	_classic_rot_deg = base_rotation_deg
	_classic_fov = base_fov
	_classic_dof_near = dof_near_dist
	_classic_dof_far = dof_far_dist
	_classic_dof_amount = dof_amount

	fov = base_fov
	rotation_degrees = base_rotation_deg
	_shake_noise.seed = 42
	_shake_noise.frequency = 18.0
	_setup_dof_attributes()
	preload("res://scripts/world/SpriteLighting.gd").add_fill(self)

	if not target_path.is_empty():
		_target = get_node_or_null(target_path) as Node3D

	EventBus.camera_mode_changed.connect(_on_camera_mode_changed)
	_apply_mode_instant(GameManager.camera_mode)

	if _target != null:
		_anchor_pos = _clamp_pos(_target.global_position + follow_offset)
		global_position = _anchor_pos


func _unhandled_input(event: InputEvent) -> void:
	if GameManager.popup_open:
		return
	var allowed_state: bool = GameManager.current_state == GameManager.GameState.EXPLORATION or GameManager.current_state == GameManager.GameState.BATTLE
	if not allowed_state:
		return
	if event.is_action_pressed("cycle_camera_mode"):
		AudioManager.play_sfx("ui_move")
		GameManager.cycle_camera_mode()
		get_viewport().set_input_as_handled()
	elif GameManager.current_state == GameManager.GameState.EXPLORATION and GameManager.camera_mode == GameManager.CameraMode.ISOMETRIC:
		if event.is_action_pressed("rotate_camera_left"):
			AudioManager.play_sfx("ui_move")
			GameManager.rotate_isometric_camera(-1)
			get_viewport().set_input_as_handled()
		elif event.is_action_pressed("rotate_camera_right"):
			AudioManager.play_sfx("ui_move")
			GameManager.rotate_isometric_camera(1)
			get_viewport().set_input_as_handled()


func _get_exploration_mode_params(mode: GameManager.CameraMode) -> Dictionary:
	match mode:
		GameManager.CameraMode.ISOMETRIC:
			var yaw: float = GameManager.get_isometric_yaw_deg()
			var rad: float = deg_to_rad(yaw)
			var dist_h: float = 11.2 if use_bounds else 13.8
			var h: float = 9.2 if use_bounds else 11.4
			return {
				"offset": Vector3(sin(rad) * dist_h, h, cos(rad) * dist_h),
				"rot": Vector3(-38.0, yaw, 0.0),
				"fov": 25.0,
				"dof_near": 7.5,
				"dof_far": 30.0,
				"dof_amt": 0.06,
			}
		GameManager.CameraMode.TOP_DOWN:
			return {
				"offset": Vector3(0.0, 11.2 if use_bounds else 13.5, 7.0 if use_bounds else 8.4),
				"rot": Vector3(-58.0, 0.0, 0.0),
				"fov": 34.0,
				"dof_near": 6.0,
				"dof_far": 32.0,
				"dof_amt": 0.04,
			}
		_:
			return {
				"offset": _classic_offset,
				"rot": _classic_rot_deg,
				"fov": _classic_fov,
				"dof_near": _classic_dof_near,
				"dof_far": _classic_dof_far,
				"dof_amt": _classic_dof_amount,
			}


func _apply_mode_instant(mode: GameManager.CameraMode) -> void:
	var p: Dictionary = _get_exploration_mode_params(mode)
	follow_offset = p["offset"] as Vector3
	base_rotation_deg = p["rot"] as Vector3
	base_fov = float(p["fov"])
	rotation_degrees = base_rotation_deg
	fov = base_fov
	_apply_dof_values(float(p["dof_near"]), float(p["dof_far"]), float(p["dof_amt"]))


func _on_camera_mode_changed(mode_int: int, _yaw_deg: float) -> void:
	var mode: GameManager.CameraMode = mode_int as GameManager.CameraMode
	if _mode_tween != null and _mode_tween.is_valid():
		_mode_tween.kill()

	if _in_battle:
		_focus_battle(mode)
		var bp: Dictionary = _get_battle_mode_params(mode)
		_anchor_pos = bp["pos"] as Vector3
		_mode_tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		_mode_tween.tween_property(self, "global_position", _anchor_pos, 0.45)
		_mode_tween.tween_property(self, "rotation_degrees", bp["rot"] as Vector3, 0.45)
		_mode_tween.tween_property(self, "fov", float(bp["fov"]), 0.45)
		return

	var p: Dictionary = _get_exploration_mode_params(mode)
	base_rotation_deg = p["rot"] as Vector3
	base_fov = float(p["fov"])
	_apply_dof_values(float(p["dof_near"]), float(p["dof_far"]), float(p["dof_amt"]))
	_mode_tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_mode_tween.tween_property(self, "follow_offset", p["offset"] as Vector3, 0.45)
	_mode_tween.tween_property(self, "rotation_degrees", base_rotation_deg, 0.45)
	_mode_tween.tween_property(self, "fov", base_fov, 0.45)


func _get_battle_mode_params(mode: GameManager.CameraMode) -> Dictionary:
	var b_pos: Vector3 = _battle_classic_pos
	var b_fov: float = _battle_classic_fov
	if mode == GameManager.CameraMode.ISOMETRIC:
		var rad: float = deg_to_rad(GameManager.get_isometric_yaw_deg())
		b_pos = _battle_center + Vector3(sin(rad) * 10.5, 8.2, cos(rad) * 10.5)
		b_fov = 27.0
	elif mode == GameManager.CameraMode.TOP_DOWN:
		b_pos = _battle_center + Vector3(0.0, 11.0, 7.5)
		b_fov = 35.0
	var xf: Transform3D = Transform3D(Basis.IDENTITY, b_pos).looking_at(_battle_center, Vector3.UP)
	return {
		"pos": b_pos,
		"rot": xf.basis.get_euler() * (180.0 / PI),
		"fov": b_fov,
	}


func _clamp_pos(p: Vector3) -> Vector3:
	if not use_bounds or GameManager.camera_mode != GameManager.CameraMode.HD2D_CLASSIC:
		return p
	return Vector3(
		clampf(p.x, bounds_min.x, bounds_max.x),
		clampf(p.y, bounds_min.y, bounds_max.y),
		clampf(p.z, bounds_min.z, bounds_max.z)
	)


func _setup_dof_attributes() -> void:
	var attr: CameraAttributesPractical = CameraAttributesPractical.new()
	var ultra: bool = GameManager.ultra_graphics if GameManager != null else true
	attr.dof_blur_far_enabled = ultra
	attr.dof_blur_far_distance = dof_far_dist
	attr.dof_blur_far_transition = 6.5
	attr.dof_blur_near_enabled = ultra
	attr.dof_blur_near_distance = dof_near_dist
	attr.dof_blur_near_transition = 2.6
	attr.dof_blur_amount = dof_amount
	attributes = attr


func set_quality_preset(ultra: bool) -> void:
	if attributes is CameraAttributesPractical:
		var attr: CameraAttributesPractical = attributes as CameraAttributesPractical
		attr.dof_blur_far_enabled = ultra
		attr.dof_blur_near_enabled = ultra


func _apply_dof_values(near_d: float, far_d: float, amt: float) -> void:
	dof_near_dist = near_d
	dof_far_dist = far_d
	dof_amount = amt
	if attributes is CameraAttributesPractical:
		var attr: CameraAttributesPractical = attributes as CameraAttributesPractical
		attr.dof_blur_near_distance = near_d
		attr.dof_blur_far_distance = far_d
		attr.dof_blur_far_transition = 6.5
		attr.dof_blur_amount = amt


func _physics_process(delta: float) -> void:
	if _follow_enabled and _target != null:
		var desired: Vector3 = _clamp_pos(_target.global_position + follow_offset)
		_anchor_pos = _anchor_pos.lerp(desired, clampf(follow_smooth * delta, 0.0, 1.0))

	var shake_offset: Vector3 = Vector3.ZERO
	if _trauma > 0.001:
		_noise_time += delta * 24.0
		var shake_sq: float = _trauma * _trauma
		shake_offset.x = _shake_noise.get_noise_2d(_noise_time, 1.0) * 0.28 * shake_sq
		shake_offset.y = _shake_noise.get_noise_2d(_noise_time, 17.0) * 0.22 * shake_sq
		_trauma = maxf(0.0, _trauma - delta * 2.2)

	if _follow_enabled:
		global_position = _anchor_pos + shake_offset
	elif _trauma > 0.001:
		global_position = _anchor_pos + shake_offset


func add_trauma(amount: float) -> void:
	_trauma = clampf(_trauma + amount, 0.0, 1.0)


func set_follow_target(node: Node3D) -> void:
	_target = node
	if _target != null:
		_anchor_pos = _clamp_pos(_target.global_position + follow_offset)
		global_position = _anchor_pos


func _focus_battle(mode: GameManager.CameraMode) -> void:
	var attr := attributes as CameraAttributesPractical
	if attr != null:
		var distance := _battle_classic_pos.distance_to(_battle_center)
		attr.dof_blur_far_distance = distance + 1.8 if mode == GameManager.CameraMode.HD2D_CLASSIC else 19.5


func transition_to_battle(cam_pos: Vector3, look_target: Vector3, target_fov: float = 34.0, duration: float = 0.65) -> void:
	_follow_enabled = false
	_in_battle = true
	_battle_classic_pos = cam_pos
	_battle_center = look_target
	_battle_classic_fov = target_fov
	if attributes is CameraAttributesPractical:
		var attr: CameraAttributesPractical = attributes as CameraAttributesPractical
		attr.dof_blur_near_distance = 5.2
		_focus_battle(GameManager.camera_mode)
		attr.dof_blur_far_transition = 4.0
		attr.dof_blur_amount = 0.095
	_bias_active = false
	var bp: Dictionary = _get_battle_mode_params(GameManager.camera_mode)
	_anchor_pos = bp["pos"] as Vector3

	var tw: Tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "global_position", _anchor_pos, duration)
	tw.tween_property(self, "rotation_degrees", bp["rot"] as Vector3, duration)
	tw.tween_property(self, "fov", float(bp["fov"]), duration)
	await tw.finished


func return_to_exploration(duration: float = 0.60) -> void:
	_in_battle = false
	_bias_active = false
	if _target_bias_tween != null and _target_bias_tween.is_valid():
		_target_bias_tween.kill()
		_target_bias_tween = null
	if _action_focus_tween != null and _action_focus_tween.is_valid():
		_action_focus_tween.kill()
		_action_focus_tween = null
	var p: Dictionary = _get_exploration_mode_params(GameManager.camera_mode)
	follow_offset = p["offset"] as Vector3
	base_rotation_deg = p["rot"] as Vector3
	base_fov = float(p["fov"])
	_apply_dof_values(float(p["dof_near"]), float(p["dof_far"]), float(p["dof_amt"]))
	var dest: Vector3 = _clamp_pos(_target.global_position + follow_offset) if _target != null else _anchor_pos
	_anchor_pos = dest
	var tw: Tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(self, "global_position", dest, duration)
	tw.tween_property(self, "rotation_degrees", base_rotation_deg, duration)
	tw.tween_property(self, "fov", base_fov, duration)
	await tw.finished
	_follow_enabled = true


func zoom_to_point(focus_pos: Vector3, duration: float = 0.35) -> void:
	var cam_pos: Vector3 = focus_pos + Vector3(0.0, 2.2, 5.2)
	_anchor_pos = cam_pos
	var target_xform: Transform3D = Transform3D(Basis.IDENTITY, cam_pos).looking_at(focus_pos + Vector3(0.0, 0.7, 0.0), Vector3.UP)
	var target_rot: Vector3 = target_xform.basis.get_euler() * (180.0 / PI)
	var tw: Tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "global_position", cam_pos, duration)
	tw.tween_property(self, "rotation_degrees", target_rot, duration)
	tw.tween_property(self, "fov", 26.0, duration)
	await tw.finished


func trigger_screen_shake(strength: float, duration: float = 0.25) -> void:
	add_trauma(clampf(strength * (0.25 / maxf(duration, 0.12)), 0.1, 0.95))


func set_battle_target_bias(target_pos: Vector3, active: bool) -> void:
	if not _in_battle:
		return
	if _action_focus_tween != null and _action_focus_tween.is_running():
		return
	if active and _bias_active and target_pos.distance_squared_to(_last_bias_pos) < 0.04:
		return
	if not active and not _bias_active:
		return
	_bias_active = active
	_last_bias_pos = target_pos
	if _target_bias_tween != null and _target_bias_tween.is_valid():
		_target_bias_tween.kill()

	var bp: Dictionary = _get_battle_mode_params(GameManager.camera_mode)
	var rest_pos: Vector3 = bp["pos"] as Vector3
	var rest_rot: Vector3 = bp["rot"] as Vector3
	var rest_fov: float = float(bp["fov"])

	var dest_pos: Vector3 = rest_pos
	var dest_rot: Vector3 = rest_rot
	var dest_fov: float = rest_fov
	if active:
		var side: float = clampf((target_pos.x - _battle_center.x) * 0.12, -0.42, 0.42)
		dest_pos = rest_pos + Vector3(side, -0.10, -0.35)
		var look_pt: Vector3 = _battle_center.lerp(target_pos + Vector3(0.0, 0.72, 0.0), 0.18)
		var xf: Transform3D = Transform3D(Basis.IDENTITY, dest_pos).looking_at(look_pt, Vector3.UP)
		dest_rot = xf.basis.get_euler() * (180.0 / PI)
		dest_fov = rest_fov - 1.1

	_anchor_pos = dest_pos
	_target_bias_tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_target_bias_tween.tween_property(self, "global_position", dest_pos, 0.24)
	_target_bias_tween.tween_property(self, "rotation_degrees", dest_rot, 0.24)
	_target_bias_tween.tween_property(self, "fov", dest_fov, 0.24)


func trigger_action_focus(target_pos: Vector3, intensity: float = 1.0, duration: float = 0.55) -> void:
	if not _in_battle:
		return
	if _target_bias_tween != null and _target_bias_tween.is_valid():
		_target_bias_tween.kill()
		_target_bias_tween = null
	_bias_active = false
	if _action_focus_tween != null and _action_focus_tween.is_valid():
		_action_focus_tween.kill()
	var bp: Dictionary = _get_battle_mode_params(GameManager.camera_mode)
	var rest_pos: Vector3 = bp["pos"] as Vector3
	var rest_rot: Vector3 = bp["rot"] as Vector3
	var rest_fov: float = float(bp["fov"])

	var clamped_i: float = clampf(intensity, 0.5, 1.5)
	var orbit_deg: float = (8.0 * clamped_i) * (-1.0 if target_pos.x >= _battle_center.x else 1.0)
	var dir_to_target: Vector3 = (target_pos - rest_pos).normalized()
	var focus_pos: Vector3 = rest_pos + dir_to_target * (1.85 * clamped_i) + Vector3(orbit_deg * 0.08, -0.35 * clamped_i, 0.0)
	var look_pt: Vector3 = _battle_center.lerp(target_pos + Vector3(0.0, 0.75, 0.0), 0.55)
	var xf: Transform3D = Transform3D(Basis.IDENTITY, focus_pos).looking_at(look_pt, Vector3.UP)
	var focus_rot: Vector3 = xf.basis.get_euler() * (180.0 / PI)
	var focus_fov: float = clampf(rest_fov - 4.5 * clamped_i, 23.0, 34.0)

	var in_dur: float = clampf(duration * 0.42, 0.14, 0.28)
	var out_dur: float = clampf(duration * 0.58, 0.22, 0.42)
	_anchor_pos = rest_pos

	_action_focus_tween = create_tween().set_trans(Tween.TRANS_QUINT).set_ease(Tween.EASE_OUT)
	_action_focus_tween.set_parallel(true)
	_action_focus_tween.tween_property(self, "global_position", focus_pos, in_dur)
	_action_focus_tween.tween_property(self, "rotation_degrees", focus_rot, in_dur)
	_action_focus_tween.tween_property(self, "fov", focus_fov, in_dur)
	_action_focus_tween.chain().set_parallel(true)
	_action_focus_tween.tween_property(self, "global_position", rest_pos, out_dur).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	_action_focus_tween.tween_property(self, "rotation_degrees", rest_rot, out_dur).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	_action_focus_tween.tween_property(self, "fov", rest_fov, out_dur).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
