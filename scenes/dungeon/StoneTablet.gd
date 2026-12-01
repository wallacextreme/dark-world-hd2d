class_name StoneTablet
extends Area3D

@export_multiline var inscription: String = "Estela Antiga:\n\"Primeiro desperte a Chama a Oeste; em seguida, o Trovão a Leste; por fim, o Éter no Centro.\""

@onready var prompt_label: Label3D = get_node_or_null("PromptLabel") as Label3D

var _player_near: bool = false


func _ready() -> void:
	if prompt_label != null:
		prompt_label.text = "[Enter] Ler Inscrição"
		prompt_label.visible = false
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _process(_delta: float) -> void:
	if prompt_label != null:
		prompt_label.visible = _player_near and GameManager.can_player_move()


func interact() -> void:
	AudioManager.play_sfx("ui_confirm")
	EventBus.notification_requested.emit("Estela das Ruínas", inscription)


func _on_body_entered(body: Node3D) -> void:
	if body is Player:
		_player_near = true


func _on_body_exited(body: Node3D) -> void:
	if body is Player:
		_player_near = false
