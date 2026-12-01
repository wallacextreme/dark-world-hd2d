class_name TerroStatusObelisk
extends Area3D

@onready var prompt_label: Label3D = get_node_or_null("PromptLabel") as Label3D
@onready var crown_light: OmniLight3D = get_node_or_null("ObeliskLight") as OmniLight3D

var _t: float = 0.0


func _ready() -> void:
	GameManager.register_interactable(self)
	if prompt_label != null:
		prompt_label.text = "[Enter / Clique] Registro de Terro (30 Regiões)"
		prompt_label.pixel_size = 0.0085
		prompt_label.font_size = 24
		prompt_label.outline_size = 6
		prompt_label.no_depth_test = true
		prompt_label.render_priority = 10
		prompt_label.visible = false
	if crown_light != null:
		crown_light.shadow_enabled = false


func _exit_tree() -> void:
	GameManager.unregister_interactable(self)


func _process(delta: float) -> void:
	_t += delta
	if crown_light != null:
		crown_light.light_energy = 1.85 + sin(_t * 2.6) * 0.25
	if prompt_label != null:
		prompt_label.visible = (
			GameManager.current_state == GameManager.GameState.EXPLORATION
			and not GameManager.popup_open
			and GameManager.active_interactable == self
		)


func interact() -> void:
	AudioManager.play_sfx("ui_confirm")
	EventBus.terro_expedition_menu_requested.emit("overview")
