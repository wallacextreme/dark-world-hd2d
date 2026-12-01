class_name QuestTrackerHUD
extends Control

@onready var tracker_panel: PanelContainer = $TrackerPanel
@onready var quest_title: Label = $TrackerPanel/Margin/VBox/QuestTitle
@onready var quest_obj: Label = $TrackerPanel/Margin/VBox/QuestObj
@onready var hints_label: Label = $HintsBar/HintsLabel


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	EventBus.quest_updated.connect(_on_refresh)
	EventBus.quest_completed.connect(_on_refresh)
	EventBus.state_changed.connect(_on_state_changed)
	EventBus.leader_changed.connect(_on_leader_changed)
	call_deferred("_refresh")


func _on_refresh(_a: String = "") -> void:
	_refresh()


func _on_leader_changed(_id: String, _sk: String) -> void:
	_refresh()


func _on_state_changed(_new_state: int) -> void:
	_refresh()


func _refresh() -> void:
	var show_hud: bool = (GameManager.current_state == GameManager.GameState.EXPLORATION) and not GameManager.title_preview_mode and not GameManager.popup_open
	visible = show_hud
	if not show_hud:
		return

	var summary: Dictionary = QuestManager.get_active_summary()
	if summary.is_empty():
		tracker_panel.visible = false
	else:
		tracker_panel.visible = true
		var cat: String = str(summary.get("category", ""))
		quest_title.text = "[%s] %s" % [cat, str(summary.get("title", ""))]
		quest_obj.text = "▶ " + str(summary.get("objective", ""))

	var leader: CharacterData = GameManager.get_active_leader()
	var leader_name: String = leader.nome if leader != null else "Vael"
	hints_label.text = "[WASD] Mover | [Clique / Enter] Interagir | [J] Missões | [I] Equip. | [M] Mapa | [Tab] Líder: %s | [C] Câmera | [F1] Qualidade" % leader_name
