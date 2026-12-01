class_name TerroMechanism
extends Area3D

signal activated(mechanism_id: String, unlock_key: String)

var mechanism_id: String = ""
var unlock_key: String = ""
var label_text: String = "Ativar Mecanismo"

var _activated: bool = false
var _prompt_label: Label3D = null
var _crystal_mat: StandardMaterial3D = null
var _crystal_mesh: MeshInstance3D = null


func setup(p_id: String, p_key: String, is_torre: bool, already_active: bool = false) -> void:
	mechanism_id = p_id
	unlock_key = p_key
	_activated = already_active
	name = "TerroMech_%s" % p_id
	label_text = "Ativar Cristal Celeste" if is_torre else "Puxar Alavanca do Selo"

	var cs: CollisionShape3D = CollisionShape3D.new()
	var shp: BoxShape3D = BoxShape3D.new()
	shp.size = Vector3(1.8, 2.0, 1.8)
	cs.shape = shp
	cs.position = Vector3(0.0, 1.0, 0.0)
	add_child(cs)

	var model_path: String = "res://assets/models/ruins/magitek_lever.glb"
	if ResourceLoader.exists(model_path):
		var inst: Node3D = (load(model_path) as PackedScene).instantiate() as Node3D
		add_child(inst)

	# Glowing beacon crystal on top
	_crystal_mesh = MeshInstance3D.new()
	var pm: PrismMesh = PrismMesh.new()
	pm.size = Vector3(0.42, 0.62, 0.42)
	_crystal_mesh.mesh = pm
	_crystal_mesh.position = Vector3(0.0, 1.38, 0.0)
	_crystal_mat = StandardMaterial3D.new()
	_crystal_mat.emission_enabled = true
	_crystal_mat.emission_energy_multiplier = 2.4
	_crystal_mat.roughness = 0.2
	_crystal_mesh.material_override = _crystal_mat
	add_child(_crystal_mesh)
	_refresh_visual()

	_prompt_label = Label3D.new()
	_prompt_label.text = "[Enter / Clique] %s" % label_text
	_prompt_label.position = Vector3(0.0, 2.15, 0.0)
	_prompt_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_prompt_label.pixel_size = 0.0085
	_prompt_label.font_size = 24
	_prompt_label.outline_size = 6
	_prompt_label.no_depth_test = true
	_prompt_label.render_priority = 10
	_prompt_label.modulate = Color("#fff4cf")
	_prompt_label.visible = false
	add_child(_prompt_label)


func _ready() -> void:
	GameManager.register_interactable(self)


func _exit_tree() -> void:
	GameManager.unregister_interactable(self)


func is_interactable_available() -> bool:
	return not _activated


func _process(delta: float) -> void:
	if _crystal_mesh != null:
		_crystal_mesh.rotate_y(delta * (2.0 if _activated else 0.9))
	if _prompt_label != null:
		_prompt_label.visible = (
			not _activated
			and GameManager.current_state == GameManager.GameState.EXPLORATION
			and not GameManager.popup_open
			and GameManager.active_interactable == self
		)


func _refresh_visual() -> void:
	if _crystal_mat == null:
		return
	var col: Color = Color("#5cff8f") if _activated else Color("#ff7048")
	_crystal_mat.albedo_color = col
	_crystal_mat.emission = col


func interact() -> void:
	if _activated:
		return
	_activated = true
	_refresh_visual()
	if _prompt_label != null:
		_prompt_label.visible = false
	AudioManager.play_sfx("lever_pull")
	activated.emit(mechanism_id, unlock_key)
