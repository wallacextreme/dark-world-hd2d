class_name DoorPortal
extends Area3D

@export var target_scene: String = ""
@export var target_spawn_id: String = ""
@export var prompt_text: String = "[Enter] Entrar"
@export var opens_world_map: bool = false
@export var trigger_on_walk: bool = false
@export var entry_grace_time: float = 0.9
@export var walk_exit_radius: float = 0.85

@onready var prompt_label: Label3D = $PromptLabel

var _player_near: bool = false
var _player_ref: Node3D = null
var _grace_timer: float = 0.0
var _triggered: bool = false


func _ready() -> void:
	_grace_timer = entry_grace_time
	if prompt_label != null:
		prompt_label.text = prompt_text
		prompt_label.visible = false
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _process(delta: float) -> void:
	if _grace_timer > 0.0:
		_grace_timer = maxf(0.0, _grace_timer - delta)
	if prompt_label != null:
		prompt_label.visible = _player_near and GameManager.can_player_move() and not _triggered
	if trigger_on_walk and not _triggered and _player_near and _player_ref != null and _grace_timer <= 0.0 and GameManager.can_player_move():
		var dist_xz: float = Vector2(
			global_position.x - _player_ref.global_position.x,
			global_position.z - _player_ref.global_position.z
		).length()
		if dist_xz <= walk_exit_radius:
			interact()


func interact() -> void:
	if _triggered:
		return
	AudioManager.play_sfx("ui_confirm")
	if opens_world_map:
		EventBus.world_map_requested.emit()
	elif not target_scene.is_empty():
		_triggered = true
		SceneTransition.transition_to(target_scene, target_spawn_id)


func _on_body_entered(body: Node3D) -> void:
	if body is Player:
		_player_near = true
		_player_ref = body


func _on_body_exited(body: Node3D) -> void:
	if body is Player:
		_player_near = false
		if _player_ref == body:
			_player_ref = null
