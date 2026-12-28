class_name Player
extends CharacterBody3D

@export var move_speed: float = 4.6
@export var acceleration: float = 18.0
@export var encounter_step_distance: float = 24.0

@onready var sprite: Sprite3D = $Sprite3D
@onready var interact_area: Area3D = $InteractArea

const FOLLOWER_SCENE: PackedScene = preload("res://scenes/characters/PartyFollower.tscn")
const TRAIL_MAX_POINTS: int = 200
const FOLLOWER_SPACING: float = 1.05

var _manifest_entry: Dictionary = {}
var _active_sprite_key: String = "vael"
var _motion := preload("res://scripts/world/ActorMotion.gd").new()
var _is_walking: bool = false
var _steps_accum: float = 0.0
var _encounter_cooldown: float = 4.0
var random_encounters_enabled: bool = true
var _trail: Array[Vector3] = []
var _followers: Array[Node3D] = []


func _ready() -> void:
	preload("res://scripts/world/SpriteLighting.gd").ground_sprite(sprite)
	var leader: CharacterData = GameManager.get_active_leader()
	_active_sprite_key = leader.sprite_key if leader != null else "vael"
	_setup_sprite()
	EventBus.camera_mode_changed.connect(_on_camera_mode_changed)
	EventBus.leader_changed.connect(_on_leader_changed)
	_apply_billboard_mode(GameManager.camera_mode)
	call_deferred("_init_trail_and_followers")


func _on_camera_mode_changed(mode_int: int, _yaw_deg: float) -> void:
	_apply_billboard_mode(mode_int as GameManager.CameraMode)


func _apply_billboard_mode(mode: GameManager.CameraMode) -> void:
	if sprite == null:
		return
	var fh: float = float(_manifest_entry.get("frame_h", 64))
	if mode == GameManager.CameraMode.TOP_DOWN:
		sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		sprite.offset = Vector2(0.0, fh * 0.44)
	else:
		sprite.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		sprite.offset = Vector2(0.0, fh * 0.5)


func _setup_sprite() -> void:
	_manifest_entry = AssetManifest.get_entry(_active_sprite_key)
	_motion.setup_field(sprite, _active_sprite_key, _manifest_entry)
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.shaded = true
	sprite.double_sided = true
	sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	sprite.alpha_scissor_threshold = 0.5
	sprite.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	sprite.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	sprite.pixel_size = 0.030 * preload("res://scripts/world/SpriteLighting.gd").field_scale(self)
	sprite.offset = Vector2(0.0, float(_manifest_entry.get("frame_h", 64)) * 0.5)
	sprite.frame = 0


func _physics_process(delta: float) -> void:
	if _encounter_cooldown > 0.0:
		_encounter_cooldown = maxf(0.0, _encounter_cooldown - delta)

	if not is_on_floor():
		velocity.y -= 18.0 * delta

	var input_vec: Vector2 = Vector2.ZERO
	if GameManager.can_player_move():
		input_vec = Input.get_vector("move_left", "move_right", "move_up", "move_down")

	var move_dir: Vector3 = Vector3(input_vec.x, 0.0, input_vec.y)
	var active_cam: Camera3D = get_viewport().get_camera_3d()
	if active_cam != null and input_vec.length_squared() > 0.001:
		var cam_right: Vector3 = active_cam.global_transform.basis.x
		cam_right.y = 0.0
		cam_right = cam_right.normalized() if cam_right.length_squared() > 0.001 else Vector3.RIGHT
		var cam_forward: Vector3 = -active_cam.global_transform.basis.z
		cam_forward.y = 0.0
		cam_forward = cam_forward.normalized() if cam_forward.length_squared() > 0.001 else Vector3.FORWARD
		move_dir = (cam_right * input_vec.x + cam_forward * (-input_vec.y)).normalized() * minf(1.0, input_vec.length())

	var target_vel: Vector3 = move_dir * move_speed
	velocity.x = lerpf(velocity.x, target_vel.x, clampf(acceleration * delta, 0.0, 1.0))
	velocity.z = lerpf(velocity.z, target_vel.z, clampf(acceleration * delta, 0.0, 1.0))

	var prev_pos: Vector3 = global_position
	move_and_slide()

	var travel := Vector2(global_position.x-prev_pos.x,global_position.z-prev_pos.z).length()
	var planar_speed := travel / maxf(delta,0.0001)
	_is_walking = planar_speed > (0.22 if _is_walking else 0.38) and GameManager.can_player_move()
	if absf(input_vec.x) > 0.05:
		sprite.flip_h = input_vec.x < 0.0

	_update_animation(delta, travel)
	_update_trail_and_followers(delta)
	GameManager.update_active_interactable(global_position, 2.30)

	if random_encounters_enabled and _is_walking and _encounter_cooldown <= 0.0:
		var moved: float = Vector2(global_position.x - prev_pos.x, global_position.z - prev_pos.z).length()
		_steps_accum += moved
		if _steps_accum >= encounter_step_distance:
			_steps_accum = 0.0
			_encounter_cooldown = 12.0
			EventBus.battle_requested.emit()


func _unhandled_input(event: InputEvent) -> void:
	if not GameManager.can_player_move():
		return
	if event.is_action_pressed("cycle_party_leader") or (event is InputEventKey and (event as InputEventKey).pressed and not (event as InputEventKey).echo and (event as InputEventKey).keycode == KEY_TAB):
		var new_leader: CharacterData = GameManager.cycle_party_leader()
		if new_leader != null:
			AudioManager.play_sfx("ui_move")
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("ui_accept"):
		var target: Node3D = GameManager.update_active_interactable(global_position, 2.30)
		if target == null:
			target = _get_nearest_interactable()
		if target != null:
			_trigger_interactable(target)
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_LEFT:
			var target: Node3D = GameManager.update_active_interactable(global_position, 2.30)
			if target != null and _is_screen_point_over_interactable(mb.position, target):
				_trigger_interactable(target)
				get_viewport().set_input_as_handled()


func _trigger_interactable(target: Node3D) -> void:
	if target == null or not is_instance_valid(target):
		return
	if target.has_method("interact_dialogue"):
		target.call("interact_dialogue")
	elif target.has_method("interact"):
		target.call("interact")


func get_interactable_screen_center(target: Node3D) -> Vector2:
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam == null or target == null or not is_instance_valid(target):
		return Vector2.ZERO
	var world_pt: Vector3 = target.global_position + Vector3(0.0, 1.15, 0.0)
	if cam.is_position_behind(world_pt):
		return Vector2.ZERO
	return cam.unproject_position(world_pt)


func _is_screen_point_over_interactable(screen_pos: Vector2, target: Node3D) -> bool:
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam == null or target == null or not is_instance_valid(target):
		return false
	var base_w: Vector3 = target.global_position
	var top_w: Vector3 = target.global_position + Vector3(0.0, 2.15, 0.0)
	if cam.is_position_behind(base_w) and cam.is_position_behind(top_w):
		return false
	var base_sp: Vector2 = cam.unproject_position(base_w)
	var top_sp: Vector2 = cam.unproject_position(top_w)
	var min_y: float = minf(top_sp.y, base_sp.y) - 36.0
	var max_y: float = maxf(top_sp.y, base_sp.y) + 28.0
	var cx: float = (base_sp.x + top_sp.x) * 0.5
	var hit_rect: Rect2 = Rect2(cx - 95.0, min_y, 190.0, maxf(96.0, max_y - min_y))
	return hit_rect.has_point(screen_pos)


func _party_gap() -> float:
	return .72 if get_parent() is InteriorScene else FOLLOWER_SPACING


func _init_trail_and_followers() -> void:
	if GameManager.title_preview_mode or not is_inside_tree():
		return
	var scene_root: Node = get_parent()
	if scene_root == null:
		return
	reset_trail_positions()
	if _followers.is_empty():
		var count_needed: int = maxi(0, GameManager.party.size() - 1)
		for i: int in range(count_needed):
			var fl: Node3D = FOLLOWER_SCENE.instantiate() as Node3D
			fl.name = "PartyFollower_%d" % i
			fl.position = _sample_trail_at_distance(_party_gap() * float(i + 1))
			scene_root.add_child.call_deferred(fl)
			_followers.append(fl)
	_refresh_follower_characters()


func reset_trail_positions() -> void:
	_trail.clear()
	# At the west door, form the line inside the room.
	if GameManager.current_region_id in ["glacial_peak","bell_grotto"] and not get_parent() is InteriorScene:
		var step := Vector3(.18 if global_position.x < 0 else -.18,0,0)
		var underground := GameManager.current_region_id == "bell_grotto"
		var stair_x := -38. if underground else -22.
		var stair_z := 0. if underground else 25.
		if global_position.x < stair_x and absf(global_position.z-stair_z)<2.:
			for i in 28:
				var sample_pos := global_position + Vector3(.18*i,0,0)
				sample_pos.y = clampf((stair_x-sample_pos.x)*.25,0.,1.5)-.02
				_trail.append(sample_pos)
			return
		if underground:
			if absf(global_position.z)<9:
				step = Vector3(0,0,.18)
			elif global_position.z < -15:
				step = Vector3(0,0,.18)
		for i in 28:
			_trail.append(global_position+step*i)
		return
	if GameManager.current_region_id == "ash_port" and not get_parent() is InteriorScene:
		# Reload pier saves in single file. Stay inside the rail even at the west gate.
		var offset := Vector3(.18 if global_position.x < -17.0 else -.18,0,0)
		if global_position.z <= -13.0:
			offset = Vector3(.18 if global_position.x < -12.0 else -.18,0,0)
		elif global_position.z < -4.5:
			offset = Vector3(0,0,.18)
		for i in 28:
			_trail.append(global_position+offset*i)
		return
	var dx := 0.18 if get_parent() is InteriorScene and global_position.x < 0.0 else -0.18
	for i: int in range(28):
		_trail.append(global_position + Vector3(dx * float(i), 0.0, 0.04 * float(i)))


func _on_leader_changed(_leader_id: String, sprite_key: String) -> void:
	_active_sprite_key = sprite_key
	_setup_sprite()
	_apply_billboard_mode(GameManager.camera_mode)
	_refresh_follower_characters()


func _refresh_follower_characters() -> void:
	if GameManager.party.is_empty():
		return
	var leader_idx: int = clampi(GameManager.active_leader_index, 0, GameManager.party.size() - 1)
	var fi: int = 0
	for offset: int in range(1, GameManager.party.size()):
		if fi >= _followers.size():
			break
		var hero_idx: int = (leader_idx + offset) % GameManager.party.size()
		_followers[fi].call("set_character", GameManager.party[hero_idx])
		fi += 1


func _update_trail_and_followers(delta: float) -> void:
	if _trail.is_empty():
		_trail.append(global_position)
	else:
		var head: Vector3 = _trail[0]
		var moved_sq: float = Vector2(global_position.x - head.x, global_position.z - head.z).length_squared()
		if moved_sq >= 0.0036:
			_trail.push_front(global_position)
			if _trail.size() > TRAIL_MAX_POINTS:
				_trail.resize(TRAIL_MAX_POINTS)

	for i: int in range(_followers.size()):
		var fl: Node3D = _followers[i]
		if not is_instance_valid(fl):
			continue
		var target_pt: Vector3 = _sample_trail_at_distance(_party_gap() * float(i + 1))
		if GameManager.current_region_id not in ["glacial_peak","bell_grotto"]:
			target_pt.y = global_position.y
		fl.call("follow_target", target_pt, delta, sprite.flip_h)


func _sample_trail_at_distance(target_dist: float) -> Vector3:
	if _trail.is_empty():
		return global_position
	var accum: float = 0.0
	for i: int in range(_trail.size() - 1):
		var a: Vector3 = _trail[i]
		var b: Vector3 = _trail[i + 1]
		var seg: float = Vector2(b.x - a.x, b.z - a.z).length()
		if accum + seg >= target_dist and seg > 0.0001:
			var frac: float = (target_dist - accum) / seg
			return a.lerp(b, frac)
		accum += seg
	return _trail[_trail.size() - 1]


func _get_nearest_interactable() -> Node3D:
	if interact_area == null:
		return null
	var best: Node3D = null
	var best_d: float = INF
	for body: Node3D in interact_area.get_overlapping_bodies():
		if body is NPC:
			var d: float = global_position.distance_squared_to(body.global_position)
			if d < best_d:
				best_d = d
				best = body
	for area: Area3D in interact_area.get_overlapping_areas():
		if area.has_method("interact"):
			var d: float = global_position.distance_squared_to(area.global_position)
			if d < best_d:
				best_d = d
				best = area
	return best


func _update_animation(delta: float, travelled: float) -> void:
	var rows: Dictionary = _manifest_entry.get("rows", {"idle": 0, "walk": 1})
	var row_idx: int = int(rows.get("walk" if _is_walking else "idle", 0))
	var col := _motion.advance(delta, _is_walking, travelled, sprite.hframes)
	sprite.frame = row_idx * sprite.hframes + col


func reset_step_counter() -> void:
	_steps_accum = 0.0
	_encounter_cooldown = 8.0
