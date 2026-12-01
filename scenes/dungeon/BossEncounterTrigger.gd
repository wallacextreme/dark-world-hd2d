class_name BossEncounterTrigger
extends Area3D

@export var boss_id: String = "colosso_magitek"
@export var battle_manager_path: NodePath

@onready var sprite_mesh: MeshInstance3D = get_node_or_null("SpriteMesh") as MeshInstance3D
@onready var prompt_label: Label3D = get_node_or_null("PromptLabel") as Label3D

var _player_near: bool = false
var _player_ref: Node3D = null
var _triggered: bool = false
var _grace_timer: float = 1.0
var _shader_mat: ShaderMaterial = null
var _manifest_entry: Dictionary = {}
var _anim_timer: float = 0.0
var _anim_frame: int = 0


func _ready() -> void:
	EventBus.boss_defeated.connect(_on_boss_defeated)
	EventBus.battle_finished.connect(_on_battle_finished)
	if GameManager.is_boss_defeated(boss_id):
		_hide_permanent()
		return

	_setup_boss_visual()
	GameManager.register_interactable(self)
	if prompt_label != null:
		prompt_label.text = "[Enter / Clique] Enfrentar Colosso Magitek"
		prompt_label.pixel_size = 0.0085
		prompt_label.font_size = 24
		prompt_label.outline_size = 6
		prompt_label.no_depth_test = true
		prompt_label.render_priority = 10
		prompt_label.visible = false
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _exit_tree() -> void:
	GameManager.unregister_interactable(self)


func is_interactable_available() -> bool:
	return not _triggered and not GameManager.is_boss_defeated(boss_id)


func _setup_boss_visual() -> void:
	if sprite_mesh == null:
		return
	_manifest_entry = AssetManifest.get_entry(boss_id)
	var fw: float = float(_manifest_entry.get("frame_w", 128))
	var fh: float = float(_manifest_entry.get("frame_h", 128))
	var ps: float = 0.0335
	var q: QuadMesh = QuadMesh.new()
	q.size = Vector2(fw * ps, fh * ps)
	sprite_mesh.mesh = q
	sprite_mesh.position = Vector3(0.0, q.size.y * 0.5 + 0.22, 0.0)
	sprite_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON

	_shader_mat = ShaderMaterial.new()
	_shader_mat.shader = load("res://shaders/sprite_flash.gdshader") as Shader
	_shader_mat.set_shader_parameter("albedo_tex", AssetManifest.load_sprite_texture(boss_id))
	var em_tex: Texture2D = AssetManifest.load_emissive_texture(boss_id)
	_shader_mat.set_shader_parameter("has_emissive", em_tex != null)
	if em_tex != null:
		_shader_mat.set_shader_parameter("emissive_tex", em_tex)
	_shader_mat.set_shader_parameter("emissive_tint", Color(0.32, 0.92, 1.0, 1.0))
	_shader_mat.set_shader_parameter("hframes", int(_manifest_entry.get("hframes", 4)))
	_shader_mat.set_shader_parameter("vframes", int(_manifest_entry.get("vframes", 4)))
	_shader_mat.set_shader_parameter("cell_pixels", fw)
	_shader_mat.set_shader_parameter("flip_h", false)
	_shader_mat.set_shader_parameter("current_frame", 0)
	sprite_mesh.material_override = _shader_mat


func _process(delta: float) -> void:
	if GameManager.is_boss_defeated(boss_id):
		return
	if _grace_timer > 0.0:
		_grace_timer = maxf(0.0, _grace_timer - delta)
	if _shader_mat != null and sprite_mesh.visible:
		var hf: int = maxi(int(_manifest_entry.get("hframes", 4)), 1)
		_anim_timer += delta * 3.5
		if _anim_timer >= 1.0:
			_anim_timer -= 1.0
			_anim_frame = (_anim_frame + 1) % hf
		_shader_mat.set_shader_parameter("current_frame", _anim_frame)
	if prompt_label != null:
		prompt_label.visible = GameManager.current_state == GameManager.GameState.EXPLORATION and not GameManager.popup_open and not _triggered and GameManager.active_interactable == self
	if not _triggered and _player_near and _player_ref != null and _grace_timer <= 0.0 and GameManager.can_player_move():
		var dist_xz: float = Vector2(
			global_position.x - _player_ref.global_position.x,
			global_position.z - _player_ref.global_position.z
		).length()
		if dist_xz <= 2.2:
			interact()


func interact() -> void:
	if _triggered or GameManager.is_boss_defeated(boss_id):
		return
	var bm: Node = get_node_or_null(battle_manager_path)
	if bm == null:
		return
	_triggered = true
	if sprite_mesh != null:
		sprite_mesh.visible = false
	if prompt_label != null:
		prompt_label.visible = false
	bm.call("start_boss_battle")


func _on_boss_defeated(defeated_id: String) -> void:
	if defeated_id == boss_id:
		_hide_permanent()


func _on_battle_finished(victory: bool) -> void:
	if GameManager.is_boss_defeated(boss_id):
		_hide_permanent()
	elif not victory and _triggered:
		_triggered = false
		_grace_timer = 1.5
		if sprite_mesh != null:
			sprite_mesh.visible = true


func _hide_permanent() -> void:
	_triggered = true
	visible = false
	monitoring = false
	if sprite_mesh != null:
		sprite_mesh.visible = false


func _on_body_entered(body: Node3D) -> void:
	if body is Player:
		_player_near = true
		_player_ref = body


func _on_body_exited(body: Node3D) -> void:
	if body is Player:
		_player_near = false
		if _player_ref == body:
			_player_ref = null
