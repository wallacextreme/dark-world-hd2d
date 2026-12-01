class_name NotificationPopup
extends Control

@onready var title_label: Label = $CenterContainer/Panel/Margin/VBox/TitleLabel
@onready var body_label: Label = $CenterContainer/Panel/Margin/VBox/BodyLabel
@onready var close_button: Button = $CenterContainer/Panel/Margin/VBox/CloseButton


func _ready() -> void:
	visible = false
	process_mode = Node.PROCESS_MODE_ALWAYS
	EventBus.notification_requested.connect(_on_notification_requested)
	if close_button != null:
		close_button.pressed.connect(close_popup)
		close_button.mouse_entered.connect(func() -> void:
			close_button.grab_focus()
		)


func _on_notification_requested(title: String, message: String) -> void:
	show_popup(title, message)


func show_popup(title: String, message: String) -> void:
	if title_label != null:
		title_label.text = title
	if body_label != null:
		body_label.text = message
	visible = true
	GameManager.popup_open = true
	if close_button != null:
		close_button.grab_focus()


func close_popup() -> void:
	if not visible:
		return
	AudioManager.play_sfx("ui_cancel")
	visible = false
	GameManager.popup_open = false


func _input(event: InputEvent) -> void:
	if not visible:
		return
	if event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.pressed and (mb.button_index == MOUSE_BUTTON_LEFT or mb.button_index == MOUSE_BUTTON_RIGHT):
			close_popup()
			get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("ui_accept"):
		close_popup()
		get_viewport().set_input_as_handled()
