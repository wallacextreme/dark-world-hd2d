class_name TerroPortal
extends Area3D

@export var structure_id: String = "fosso"
@export var prompt_text: String = "[Enter / Clique] Portal do Fosso"
@export var portal_color: Color = Color("#ff3b4e")

@onready var prompt_label: Label3D = get_node_or_null("PromptLabel") as Label3D
@onready var veil_mesh: MeshInstance3D = get_node_or_null("PortalVeil") as MeshInstance3D
@onready var aura_light: OmniLight3D = get_node_or_null("PortalLight") as OmniLight3D

var _t: float = 0.0
var _base_veil_y: float = 1.48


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
	if veil_mesh != null:
		_base_veil_y = veil_mesh.position.y
		var mat: StandardMaterial3D = StandardMaterial3D.new()
		mat.albedo_color = Color(portal_color.r, portal_color.g, portal_color.b, 0.56)
		mat.emission_enabled = true
		mat.emission = portal_color
		mat.emission_energy_multiplier = 2.6
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.roughness = 0.15
		veil_mesh.material_override = mat
	if aura_light != null:
		aura_light.light_color = portal_color
		aura_light.shadow_enabled = false


func _exit_tree() -> void:
	GameManager.unregister_interactable(self)


func _process(delta: float) -> void:
	_t += delta
	if veil_mesh != null:
		veil_mesh.position.y = _base_veil_y + sin(_t * 2.1) * 0.05
		veil_mesh.scale.x = 1.0 + sin(_t * 3.0) * 0.03
	if aura_light != null:
		aura_light.light_energy = 2.2 + sin(_t * 3.4) * 0.35
	if prompt_label != null:
		prompt_label.visible = (
			GameManager.current_state == GameManager.GameState.EXPLORATION
			and not GameManager.popup_open
			and GameManager.active_interactable == self
		)


func interact() -> void:
	AudioManager.play_sfx("ui_confirm")
	EventBus.terro_expedition_menu_requested.emit(structure_id)
