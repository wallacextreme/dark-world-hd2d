class_name HealingCrystal
extends Area3D

@onready var prompt_label: Label3D = get_node_or_null("PromptLabel") as Label3D

var _player_near: bool = false
var _crystal_core: Node3D = null
var _base_y: float = 1.48
var _float_t: float = 0.0


func _ready() -> void:
	_crystal_core = _find_node_partial(self, "CrystalCore") as Node3D
	if _crystal_core != null:
		_base_y = _crystal_core.position.y
		if _crystal_core is MeshInstance3D:
			var m: StandardMaterial3D = StandardMaterial3D.new()
			m.albedo_color = Color(0.28, 0.92, 1.0)
			m.emission_enabled = true
			m.emission = Color(0.24, 0.88, 1.0)
			m.emission_energy_multiplier = 3.2
			m.roughness = 0.15
			(_crystal_core as MeshInstance3D).material_override = m
	GameManager.register_interactable(self)
	if prompt_label != null:
		prompt_label.text = "[Enter / Clique] Restaurar Energia"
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
	if _crystal_core != null:
		_crystal_core.rotate_y(delta * 1.35)
		_crystal_core.position.y = _base_y + sin(_float_t * 2.4) * 0.10
	if prompt_label != null:
		prompt_label.visible = GameManager.current_state == GameManager.GameState.EXPLORATION and not GameManager.popup_open and GameManager.active_interactable == self


func interact() -> void:
	GameManager.restore_party_full()
	AudioManager.play_sfx("crystal_heal")
	var parent_3d: Node3D = get_parent() as Node3D
	if parent_3d != null:
		SpellVFX.play_cure(parent_3d, [global_position + Vector3(0.0, 1.1, 0.0)])
	EventBus.notification_requested.emit(
		"Cristal de Restauração",
		"Energia restaurada! A party recuperou todo HP e MP."
	)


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
