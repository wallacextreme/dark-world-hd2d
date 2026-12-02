class_name PauseMenu
extends Control

@onready var btn_resume: Button = $CenterPanel/Margin/VBox/BtnResume
@onready var btn_bestiary: Button = $CenterPanel/Margin/VBox/BtnBestiary
@onready var btn_load: Button = $CenterPanel/Margin/VBox/BtnLoad
@onready var btn_options: Button = $CenterPanel/Margin/VBox/BtnOptions
@onready var btn_title: Button = $CenterPanel/Margin/VBox/BtnTitle

var _suspended_for_submenu: bool = false


func _ready() -> void:
	visible = false
	process_mode = Node.PROCESS_MODE_ALWAYS
	for b: Button in [btn_resume, btn_bestiary, btn_load, btn_options, btn_title]:
		if b != null:
			b.mouse_entered.connect(func() -> void:
				b.grab_focus()
			)
	if btn_resume != null:
		btn_resume.pressed.connect(close_menu)
	if btn_bestiary != null:
		btn_bestiary.pressed.connect(_on_bestiary_pressed)
	if btn_load != null:
		btn_load.pressed.connect(_on_load_pressed)
	if btn_options != null:
		btn_options.pressed.connect(_on_options_pressed)
	if btn_title != null:
		btn_title.pressed.connect(_on_title_pressed)
	EventBus.global_menu_closed.connect(_on_global_submenu_closed)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		if visible:
			close_menu()
			get_viewport().set_input_as_handled()
		elif GameManager.current_state == GameManager.GameState.EXPLORATION and not GameManager.popup_open and not GameManager.title_preview_mode:
			open_menu()
			get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	if visible and event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_RIGHT:
			close_menu()
			get_viewport().set_input_as_handled()


func open_menu() -> void:
	_suspended_for_submenu = false
	GameManager.set_state(GameManager.GameState.PAUSE)
	AudioManager.play_sfx("ui_confirm")
	visible = true
	await get_tree().process_frame
	if btn_resume != null:
		btn_resume.grab_focus()


func close_menu() -> void:
	if not visible:
		return
	_suspended_for_submenu = false
	AudioManager.play_sfx("ui_cancel")
	visible = false
	GameManager.set_state(GameManager.GameState.EXPLORATION)


func _on_bestiary_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	_suspended_for_submenu = true
	visible = false
	EventBus.bestiary_menu_requested.emit()


func _on_load_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	_suspended_for_submenu = true
	visible = false
	EventBus.save_menu_requested.emit("load")


func _on_options_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	_suspended_for_submenu = true
	visible = false
	EventBus.options_menu_requested.emit()


func _on_title_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	_suspended_for_submenu = false
	visible = false
	Engine.time_scale = 1.0
	SceneTransition.transition_to("res://scenes/ui/TitleScreen.tscn", "", 0.28)


func _on_global_submenu_closed() -> void:
	if _suspended_for_submenu:
		_suspended_for_submenu = false
		GameManager.set_state(GameManager.GameState.PAUSE)
		visible = true
		await get_tree().process_frame
		if btn_resume != null:
			btn_resume.grab_focus()
