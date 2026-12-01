class_name RuinsPuzzleController
extends Node

@export var puzzle_id: String = "ruins_lever_seal"
@export var lever_paths: Array[NodePath] = []
@export var seal_door_path: NodePath
@export var door_blocker_path: NodePath
@export var camera_path: NodePath

var _levers: Array[LeverSwitch] = []
var _gem_mats: Array[StandardMaterial3D] = []
var _leaf_left: Node3D = null
var _leaf_right: Node3D = null
var _door_blocker: StaticBody3D = null
var _camera: HD2DCamera = null
var _current_step: int = 0
var _solved: bool = false


func _ready() -> void:
	_camera = get_node_or_null(camera_path) as HD2DCamera
	_door_blocker = get_node_or_null(door_blocker_path) as StaticBody3D

	var seal_door: Node = get_node_or_null(seal_door_path)
	if seal_door != null:
		_leaf_left = _find_node_partial(seal_door, "DoorLeafLeft") as Node3D
		_leaf_right = _find_node_partial(seal_door, "DoorLeafRight") as Node3D
		for g_idx: int in [1, 2, 3]:
			var gem_mi: MeshInstance3D = _find_node_partial(seal_door, "SealGem%d" % g_idx) as MeshInstance3D
			if gem_mi != null:
				var gmat: StandardMaterial3D = _make_gem_mat(false)
				gem_mi.material_override = gmat
				_gem_mats.append(gmat)

	for lp: NodePath in lever_paths:
		var lev: LeverSwitch = get_node_or_null(lp) as LeverSwitch
		if lev != null:
			_levers.append(lev)
			lev.lever_pulled.connect(_on_lever_pulled)

	if GameManager.is_puzzle_solved(puzzle_id):
		_apply_solved_immediate()


func _on_lever_pulled(lever: LeverSwitch) -> void:
	if _solved:
		return

	if lever.order_index == _current_step + 1:
		_current_step += 1
		if _current_step - 1 < _gem_mats.size():
			_set_gem_lit(_gem_mats[_current_step - 1], true)

		if _current_step >= 3:
			_solve_puzzle()
		else:
			EventBus.notification_requested.emit(
				"Selo %d / 3 Ativado" % _current_step,
				"%s canalizou energia para o portão selado!" % lever.lever_label
			)
	else:
		AudioManager.play_sfx("puzzle_error")
		if _camera != null:
			_camera.add_trauma(0.45)
		_current_step = 0
		for l: LeverSwitch in _levers:
			l.reset_lever()
		for gmat: StandardMaterial3D in _gem_mats:
			_set_gem_lit(gmat, false)
		EventBus.notification_requested.emit(
			"Selo Instável",
			"A energia se desestabilizou! A sequência foi reiniciada."
		)


func _solve_puzzle() -> void:
	_solved = true
	GameManager.mark_puzzle_solved(puzzle_id)
	AudioManager.play_sfx("door_unseal")
	if _camera != null:
		_camera.add_trauma(0.65)
	_disable_blocker()

	var tw: Tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	if _leaf_left != null:
		tw.tween_property(_leaf_left, "position:x", _leaf_left.position.x - 1.65, 1.05)
	if _leaf_right != null:
		tw.tween_property(_leaf_right, "position:x", _leaf_right.position.x + 1.65, 1.05)

	EventBus.notification_requested.emit(
		"Selo Magitek Desfeito!",
		"As três alavancas despertaram o portão antigo! O caminho para o Relicário e o Reator está livre."
	)


func _apply_solved_immediate() -> void:
	_solved = true
	_current_step = 3
	for l: LeverSwitch in _levers:
		l.set_solved_immediate()
	for gmat: StandardMaterial3D in _gem_mats:
		_set_gem_lit(gmat, true)
	if _leaf_left != null:
		_leaf_left.position.x -= 1.65
	if _leaf_right != null:
		_leaf_right.position.x += 1.65
	_disable_blocker()


func _disable_blocker() -> void:
	if _door_blocker != null:
		for c: Node in _door_blocker.get_children():
			if c is CollisionShape3D:
				(c as CollisionShape3D).disabled = true


func _make_gem_mat(lit: bool) -> StandardMaterial3D:
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.roughness = 0.22
	m.emission_enabled = true
	_set_gem_lit(m, lit)
	return m


func _set_gem_lit(m: StandardMaterial3D, lit: bool) -> void:
	m.albedo_color = Color(0.28, 0.94, 1.0) if lit else Color(0.52, 0.12, 0.16)
	m.emission = Color(0.22, 0.88, 1.0) if lit else Color(0.45, 0.08, 0.12)
	m.emission_energy_multiplier = 3.5 if lit else 0.6


func _find_node_partial(root: Node, partial: String) -> Node:
	if partial in root.name:
		return root
	for c: Node in root.get_children():
		var f: Node = _find_node_partial(c, partial)
		if f != null:
			return f
	return null
