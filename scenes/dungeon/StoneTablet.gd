class_name StoneTablet
extends Area3D

@export_multiline var inscription: String = "Estela Antiga:\n\"Primeiro desperte a Chama a Oeste; em seguida, o Trovão a Leste; por fim, o Éter no Centro.\""

@onready var prompt_label: Label3D = get_node_or_null("PromptLabel") as Label3D

var _player_near: bool = false


func _ready() -> void:
	GameManager.register_interactable(self)
	if prompt_label != null:
		prompt_label.text = "[Enter / Clique] Ler Inscrição"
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


func _process(_delta: float) -> void:
	if prompt_label != null:
		prompt_label.visible = GameManager.current_state == GameManager.GameState.EXPLORATION and not GameManager.popup_open and GameManager.active_interactable == self


func interact() -> void:
	AudioManager.play_sfx("ui_confirm")
	EventBus.notification_requested.emit("Estela das Ruínas", inscription)


func _on_body_entered(body: Node3D) -> void:
	if body is Player:
		_player_near = true


func _on_body_exited(body: Node3D) -> void:
	if body is Player:
		_player_near = false
