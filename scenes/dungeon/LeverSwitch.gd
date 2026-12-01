class_name LeverSwitch
extends Area3D

signal lever_pulled(lever: LeverSwitch)

@export var lever_id: String = ""
@export var lever_label: String = "Alavanca"
@export var order_index: int = 1
@export var conduit_paths: Array[NodePath] = []

@onready var prompt_label: Label3D = get_node_or_null("PromptLabel") as Label3D

var _activated: bool = false
var _player_near: bool = false
var _handle: Node3D = null
var _crystal_mat: StandardMaterial3D = null
var _conduit_mats: Array[StandardMaterial3D] = []


func _ready() -> void:
	_handle = _find_node_partial(self, "LeverHandle") as Node3D
	if _handle != null:
		_handle.rotation_degrees.x = -42.0

	var crystal_mi: MeshInstance3D = _find_node_partial(self, "LeverCrystal") as MeshInstance3D
	if crystal_mi != null:
		_crystal_mat = _make_indicator_mat(false)
		crystal_mi.material_override = _crystal_mat

	for p: NodePath in conduit_paths:
		var cnode: Node = get_node_or_null(p)
		if cnode != null:
			_collect_conduit_glows(cnode)

	GameManager.register_interactable(self)
	if prompt_label != null:
		prompt_label.text = "[Enter / Clique] Puxar %s" % lever_label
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
	return not _activated


func _process(_delta: float) -> void:
	if prompt_label != null:
		prompt_label.visible = GameManager.current_state == GameManager.GameState.EXPLORATION and not GameManager.popup_open and not _activated and GameManager.active_interactable == self


func interact() -> void:
	if _activated:
		return
	_activated = true
	if prompt_label != null:
		prompt_label.visible = false
	AudioManager.play_sfx("lever_pull")

	if _handle != null:
		var tw: Tween = create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(_handle, "rotation_degrees:x", 42.0, 0.28)

	_set_lit(true)
	lever_pulled.emit(self)


func reset_lever() -> void:
	_activated = false
	if _handle != null:
		var tw: Tween = create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(_handle, "rotation_degrees:x", -42.0, 0.25)
	_set_lit(false)


func set_solved_immediate() -> void:
	_activated = true
	if _handle != null:
		_handle.rotation_degrees.x = 42.0
	_set_lit(true)


func _set_lit(lit: bool) -> void:
	var col: Color = Color(0.24, 0.92, 1.0) if lit else Color(0.55, 0.12, 0.14)
	var em_col: Color = Color(0.20, 0.88, 1.0) if lit else Color(0.42, 0.08, 0.10)
	var energy: float = 3.2 if lit else 0.5
	if _crystal_mat != null:
		_crystal_mat.albedo_color = col
		_crystal_mat.emission = em_col
		_crystal_mat.emission_energy_multiplier = energy
	for mat: StandardMaterial3D in _conduit_mats:
		mat.albedo_color = col if lit else Color(0.16, 0.24, 0.30)
		mat.emission = em_col if lit else Color(0.08, 0.18, 0.24)
		mat.emission_energy_multiplier = 2.8 if lit else 0.35


func _make_indicator_mat(lit: bool) -> StandardMaterial3D:
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.albedo_color = Color(0.24, 0.92, 1.0) if lit else Color(0.55, 0.12, 0.14)
	m.emission_enabled = true
	m.emission = Color(0.20, 0.88, 1.0) if lit else Color(0.42, 0.08, 0.10)
	m.emission_energy_multiplier = 3.2 if lit else 0.5
	m.roughness = 0.24
	return m


func _collect_conduit_glows(node: Node) -> void:
	if node is MeshInstance3D and "conduit_glow" in node.name.to_lower():
		var m: StandardMaterial3D = StandardMaterial3D.new()
		m.albedo_color = Color(0.16, 0.24, 0.30)
		m.emission_enabled = true
		m.emission = Color(0.08, 0.18, 0.24)
		m.emission_energy_multiplier = 0.35
		m.roughness = 0.30
		(node as MeshInstance3D).material_override = m
		_conduit_mats.append(m)
	for c: Node in node.get_children():
		_collect_conduit_glows(c)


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
