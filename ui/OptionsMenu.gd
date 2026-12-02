class_name OptionsMenu
extends Control

signal menu_closed

@onready var master_slider: HSlider = $CenterPanel/Margin/VBox/MasterRow/MasterSlider
@onready var master_val_label: Label = $CenterPanel/Margin/VBox/MasterRow/MasterValue
@onready var bgm_slider: HSlider = $CenterPanel/Margin/VBox/BGMRow/BGMSlider
@onready var bgm_val_label: Label = $CenterPanel/Margin/VBox/BGMRow/BGMValue
@onready var sfx_slider: HSlider = $CenterPanel/Margin/VBox/SFXRow/SFXSlider
@onready var sfx_val_label: Label = $CenterPanel/Margin/VBox/SFXRow/SFXValue
@onready var btn_quality: Button = $CenterPanel/Margin/VBox/QualityRow/BtnQuality
@onready var btn_camera: Button = $CenterPanel/Margin/VBox/CameraRow/BtnCamera
@onready var btn_time_of_day: Button = get_node_or_null("CenterPanel/Margin/VBox/TimeOfDayRow/BtnTimeOfDay") as Button
@onready var btn_back: Button = $CenterPanel/Margin/VBox/BtnBack

var _restore_state: GameManager.GameState = GameManager.GameState.EXPLORATION
var _syncing: bool = false


func _ready() -> void:
	visible = false
	process_mode = Node.PROCESS_MODE_ALWAYS
	if master_slider != null:
		master_slider.value_changed.connect(_on_master_changed)
	if bgm_slider != null:
		bgm_slider.value_changed.connect(_on_bgm_changed)
	if sfx_slider != null:
		sfx_slider.value_changed.connect(_on_sfx_changed)
	if btn_quality != null:
		btn_quality.pressed.connect(_on_quality_pressed)
		btn_quality.mouse_entered.connect(func() -> void:
			btn_quality.grab_focus()
		)
	if btn_camera != null:
		btn_camera.pressed.connect(_on_camera_pressed)
		btn_camera.mouse_entered.connect(func() -> void:
			btn_camera.grab_focus()
		)
	if btn_time_of_day != null:
		btn_time_of_day.pressed.connect(_on_time_of_day_pressed)
		btn_time_of_day.mouse_entered.connect(func() -> void:
			btn_time_of_day.grab_focus()
		)
	if btn_back != null:
		btn_back.pressed.connect(close_menu)
		btn_back.mouse_entered.connect(func() -> void:
			btn_back.grab_focus()
		)


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		return
	if event.is_action_pressed("ui_cancel"):
		close_menu()
		get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	if visible and event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_RIGHT:
			close_menu()
			get_viewport().set_input_as_handled()


func open_menu() -> void:
	if GameManager.current_state != GameManager.GameState.MENU:
		_restore_state = GameManager.current_state
	GameManager.set_state(GameManager.GameState.MENU)
	_sync_from_state()
	AudioManager.play_sfx("ui_confirm")
	visible = true
	await get_tree().process_frame
	if master_slider != null:
		master_slider.grab_focus()


func close_menu() -> void:
	if not visible:
		return
	AudioManager.save_settings()
	AudioManager.play_sfx("ui_cancel")
	visible = false
	if _restore_state == GameManager.GameState.MENU:
		_restore_state = GameManager.GameState.EXPLORATION
	GameManager.set_state(_restore_state)
	menu_closed.emit()
	EventBus.global_menu_closed.emit()


func _sync_from_state() -> void:
	_syncing = true
	var m: float = AudioManager.get_bus_volume("Master")
	var b: float = AudioManager.get_bus_volume("BGM")
	var s: float = AudioManager.get_bus_volume("SFX")
	if master_slider != null:
		master_slider.value = m * 100.0
	if bgm_slider != null:
		bgm_slider.value = b * 100.0
	if sfx_slider != null:
		sfx_slider.value = s * 100.0
	_update_labels()
	_syncing = false


func _update_labels() -> void:
	if master_val_label != null:
		master_val_label.text = "%d%%" % int(round(AudioManager.get_bus_volume("Master") * 100.0))
	if bgm_val_label != null:
		bgm_val_label.text = "%d%%" % int(round(AudioManager.get_bus_volume("BGM") * 100.0))
	if sfx_val_label != null:
		sfx_val_label.text = "%d%%" % int(round(AudioManager.get_bus_volume("SFX") * 100.0))
	if btn_quality != null:
		btn_quality.text = "Ultra (SDFGI + SSR + Névoa)" if GameManager.ultra_graphics else "Leve (Otimizado UHD 630)"
	if btn_camera != null:
		btn_camera.text = GameManager.camera_mode_label()
	if btn_time_of_day != null and TimeOfDayManager != null:
		btn_time_of_day.text = TimeOfDayManager.get_current_label()


func _on_master_changed(val: float) -> void:
	if _syncing:
		return
	AudioManager.set_bus_volume("Master", val / 100.0)
	AudioManager.save_settings()
	_update_labels()


func _on_bgm_changed(val: float) -> void:
	if _syncing:
		return
	AudioManager.set_bus_volume("BGM", val / 100.0)
	AudioManager.save_settings()
	_update_labels()


func _on_sfx_changed(val: float) -> void:
	if _syncing:
		return
	AudioManager.set_bus_volume("SFX", val / 100.0)
	AudioManager.save_settings()
	_update_labels()


func _on_quality_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	GameManager.ultra_graphics = not GameManager.ultra_graphics
	var cur: Node = get_tree().current_scene
	if cur != null and cur.has_method("set_quality_preset"):
		cur.call("set_quality_preset", GameManager.ultra_graphics)
	AudioManager.save_settings()
	_update_labels()


func _on_camera_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	GameManager.cycle_camera_mode()
	AudioManager.save_settings()
	_update_labels()


func _on_time_of_day_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	if TimeOfDayManager != null:
		TimeOfDayManager.cycle_period(false)
	_update_labels()
