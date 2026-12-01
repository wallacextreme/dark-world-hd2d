class_name DebugOverlay
extends Control

@onready var info_label: Label = $Panel/Margin/VBox/InfoLabel
@onready var preset_button: Button = $Panel/Margin/VBox/PresetButton

var _player: Node3D = null
var _world: Node = null


func _ready() -> void:
	visible = false
	if preset_button != null:
		preset_button.pressed.connect(_on_preset_pressed)
		preset_button.mouse_entered.connect(func() -> void:
			preset_button.grab_focus()
		)


func bind_world(world: Node, player: Node3D) -> void:
	_world = world
	_player = player
	_update_button_text()


func _process(_delta: float) -> void:
	if not visible or info_label == null:
		return
	var fps: int = int(Engine.get_frames_per_second())
	var state_str: String = GameManager.state_to_string()
	var pos_str: String = "0.0, 0.0, 0.0"
	if _player != null:
		var p: Vector3 = _player.global_position
		pos_str = "%.2f, %.2f, %.2f" % [p.x, p.y, p.z]
	info_label.text = "FPS: %d\nEstado: %s\nCâmera: %s\nPosição: (%s)\ntime_scale: %.2f" % [
		fps, state_str, GameManager.camera_mode_label(), pos_str, Engine.time_scale
	]


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("debug_toggle_overlay"):
		toggle_overlay()
		get_viewport().set_input_as_handled()


func toggle_overlay() -> void:
	visible = not visible
	AudioManager.play_sfx("ui_move")
	_update_button_text()


func _on_preset_pressed() -> void:
	if _world == null:
		return
	var cur: bool = bool(_world.get("is_ultra_preset"))
	_world.call("set_quality_preset", not cur)
	AudioManager.play_sfx("ui_confirm")
	_update_button_text()


func _update_button_text() -> void:
	if preset_button == null or _world == null:
		return
	var cur: bool = bool(_world.get("is_ultra_preset"))
	var mode_str: String = "Ultra [SDFGI+SSR+VolFog]" if cur else "Leve [Ambient+Glow]"
	preset_button.text = "Qualidade: %s" % mode_str
