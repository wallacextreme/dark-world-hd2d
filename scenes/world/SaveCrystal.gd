class_name SaveCrystal
extends Area3D

@onready var prompt_label: Label3D = get_node_or_null("PromptLabel") as Label3D

var _player_near: bool = false
var _crystal_core: Node3D = null
var _ring_outer: Node3D = null
var _ring_inner: Node3D = null
var _base_y: float = 1.42
var _float_t: float = 0.0


func _ready() -> void:
	_crystal_core = _find_node_partial(self, "SaveCrystalCore") as Node3D
	_ring_outer = _find_node_partial(self, "SaveRingOuter") as Node3D
	_ring_inner = _find_node_partial(self, "SaveRingInner") as Node3D
	if _crystal_core != null:
		_base_y = _crystal_core.position.y
		if _crystal_core is MeshInstance3D:
			var m: StandardMaterial3D = StandardMaterial3D.new()
			m.albedo_color = Color(1.0, 0.85, 0.34)
			m.emission_enabled = true
			m.emission = Color(1.0, 0.72, 0.20)
			m.emission_energy_multiplier = 1.25
			m.roughness = 0.14
			(_crystal_core as MeshInstance3D).material_override = m
	GameManager.register_interactable(self)
	if prompt_label != null:
		prompt_label.text = "[Enter / Clique] Cristal de Salvamento"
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


func _process(delta: float) -> void:
	_float_t += delta
	var y_off: float = sin(_float_t * 2.2) * 0.09
	if _crystal_core != null:
		_crystal_core.rotate_y(delta * 1.2)
		_crystal_core.position.y = _base_y + y_off
	if _ring_outer != null:
		_ring_outer.rotate_y(-delta * 0.9)
		_ring_outer.position.y = _base_y + y_off
	if _ring_inner != null:
		_ring_inner.rotate_y(delta * 1.5)
		_ring_inner.position.y = _base_y + y_off
	if prompt_label != null:
		prompt_label.visible = GameManager.current_state == GameManager.GameState.EXPLORATION and not GameManager.popup_open and GameManager.active_interactable == self


func interact() -> void:
	GameManager.restore_party_full()
	AudioManager.play_sfx("crystal_heal")
	var parent_3d: Node3D = get_parent() as Node3D
	if parent_3d != null:
		SpellVFX.play_buff_shield(parent_3d, [global_position + Vector3(0.0, 1.1, 0.0)])
	EventBus.save_menu_requested.emit("save")


func _find_node_partial(root: Node, partial: String) -> Node:
	if partial in root.name:
		return root
	for c: Node in root.get_children():
		var f: Node = _find_node_partial(c, partial)
		if f != null:
			return f
	return null


func _on_body_entered(body: Node3D) -> void:
	if body is Player:
		_player_near = true


func _on_body_exited(body: Node3D) -> void:
	if body is Player:
		_player_near = false
