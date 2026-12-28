class_name PartyFollower
extends Node3D

@onready var sprite: Sprite3D = $Sprite3D

var character_id: String = ""
var sprite_key: String = "lyra"

var _manifest_entry: Dictionary = {}
var _motion := preload("res://scripts/world/ActorMotion.gd").new()
var _is_walking: bool = false


func _ready() -> void:
	preload("res://scripts/world/SpriteLighting.gd").ground_sprite(sprite)
	set_sprite_key(sprite_key)
	EventBus.camera_mode_changed.connect(_on_camera_mode_changed)
	EventBus.state_changed.connect(_on_state_changed)
	_apply_billboard_mode(GameManager.camera_mode)
	_refresh_visibility()


func set_character(char_data: CharacterData) -> void:
	if char_data == null:
		visible = false
		return
	character_id = char_data.id
	set_sprite_key(char_data.sprite_key)
	_refresh_visibility()


func set_sprite_key(key: String) -> void:
	sprite_key = key
	if sprite == null:
		return
	_manifest_entry = AssetManifest.get_entry(sprite_key)
	_motion.setup_field(sprite, sprite_key, _manifest_entry)
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.shaded = true
	sprite.double_sided = true
	sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	sprite.alpha_scissor_threshold = 0.5
	sprite.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	sprite.pixel_size = 0.030 * preload("res://scripts/world/SpriteLighting.gd").field_scale(self)
	_apply_billboard_mode(GameManager.camera_mode)
	sprite.frame = 0


func follow_target(target_pos: Vector3, delta: float, leader_flip_h: bool = false) -> void:
	if not visible or not is_inside_tree():
		return
	var dx: float = target_pos.x - global_position.x
	var dz: float = target_pos.z - global_position.z
	var dist_sq: float = dx * dx + dz * dz
	_is_walking = dist_sq > (0.0012 if _is_walking else 0.0036)
	var t: float = 1.0 - exp(-10.94 * delta)
	global_position = global_position.lerp(target_pos, t)
	if sprite != null:
		var cam := get_viewport().get_camera_3d()
		var horizontal := Vector3(dx,0,dz).dot(cam.global_basis.x) if cam != null else dx
		if absf(horizontal) > 0.04:
			sprite.flip_h = horizontal < 0.0
		elif not _is_walking:
			sprite.flip_h = leader_flip_h
	_update_animation(delta, sqrt(dist_sq) * t)


func _update_animation(delta: float, travelled: float) -> void:
	if sprite == null:
		return
	var rows: Dictionary = _manifest_entry.get("rows", {"idle": 0, "walk": 1})
	var row_idx: int = int(rows.get("walk" if _is_walking else "idle", 0))
	var col := _motion.advance(delta, _is_walking, travelled, sprite.hframes)
	sprite.frame = row_idx * sprite.hframes + col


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


func _on_state_changed(_new_state: int) -> void:
	_refresh_visibility()


func _refresh_visibility() -> void:
	var st: GameManager.GameState = GameManager.current_state
	var in_battle: bool = st in [
		GameManager.GameState.BATTLE_TRANSITION,
		GameManager.GameState.BATTLE,
		GameManager.GameState.VICTORY,
		GameManager.GameState.DEFEAT,
		GameManager.GameState.TITLE,
	]
	visible = not in_battle and not GameManager.title_preview_mode
