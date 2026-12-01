class_name TerroExitPortal
extends Area3D

signal triggered

@export var prompt_text: String = "[Enter / Clique] Avançar para o Próximo Andar"

@onready var prompt_label: Label3D = get_node_or_null("PromptLabel") as Label3D
@onready var orb_mesh: MeshInstance3D = get_node_or_null("OrbMesh") as MeshInstance3D

var _t: float = 0.0
var _used: bool = false


func _ready() -> void:
	GameManager.register_interactable(self)
	if prompt_label != null:
		prompt_label.text = prompt_text
		prompt_label.pixel_size = 0.0085
		prompt_label.font_size = 24
		prompt_label.outline_size = 6
		prompt_label.no_depth_test = true
		prompt_label.render_priority = 10
		prompt_label.visible = false


func _exit_tree() -> void:
	GameManager.unregister_interactable(self)


func is_interactable_available() -> bool:
	return not _used


func set_portal_style(col: Color, txt: String) -> void:
	prompt_text = txt
	if prompt_label != null:
		prompt_label.text = txt
	if orb_mesh != null:
		var m: StandardMaterial3D = StandardMaterial3D.new()
		m.albedo_color = Color(col.r, col.g, col.b, 0.85)
		m.emission_enabled = true
		m.emission = col
		m.emission_energy_multiplier = 2.8
		orb_mesh.material_override = m


func _process(delta: float) -> void:
	_t += delta
	if orb_mesh != null:
		orb_mesh.rotate_y(delta * 1.4)
		orb_mesh.position.y = 1.45 + sin(_t * 2.5) * 0.10
	if prompt_label != null:
		prompt_label.visible = (
			not _used
			and GameManager.current_state == GameManager.GameState.EXPLORATION
			and not GameManager.popup_open
			and GameManager.active_interactable == self
		)


func interact() -> void:
	if _used:
		return
	_used = true
	AudioManager.play_sfx("ui_confirm")
	triggered.emit()
