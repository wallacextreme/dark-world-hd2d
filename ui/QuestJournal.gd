class_name QuestJournal
extends Control

@onready var header_label: Label = $CenterPanel/Margin/RootVBox/HeaderLabel
@onready var quest_list: VBoxContainer = $CenterPanel/Margin/RootVBox/Columns/LeftCol/QuestScroll/QuestButtons
@onready var detail_label: RichTextLabel = $CenterPanel/Margin/RootVBox/Columns/RightCol/DetailLabel

var _selected_qid: String = "q_main_ruins"


func _ready() -> void:
	visible = false
	process_mode = Node.PROCESS_MODE_ALWAYS
	EventBus.quest_updated.connect(_on_quest_updated)
	EventBus.quest_completed.connect(_on_quest_updated)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_quest_journal"):
		if visible:
			close_journal()
			get_viewport().set_input_as_handled()
		elif GameManager.can_open_menu():
			open_journal()
			get_viewport().set_input_as_handled()
	elif visible and event.is_action_pressed("ui_cancel"):
		close_journal()
		get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	if visible and event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_RIGHT:
			close_journal()
			get_viewport().set_input_as_handled()


func open_journal() -> void:
	GameManager.set_state(GameManager.GameState.MENU)
	AudioManager.play_sfx("ui_confirm")
	visible = true
	refresh_ui()
	call_deferred("_focus_first")


func close_journal() -> void:
	if not visible:
		return
	AudioManager.play_sfx("ui_cancel")
	visible = false
	if GameManager.current_state == GameManager.GameState.MENU:
		GameManager.set_state(GameManager.GameState.EXPLORATION)


func refresh_ui() -> void:
	var completed_n: int = 0
	for qid: String in QuestManager.QUEST_ORDER:
		if QuestManager.get_status(qid) == QuestManager.Status.COMPLETED:
			completed_n += 1
	header_label.text = "DIÁRIO DE MISSÕES   |   Concluídas: %d / %d" % [completed_n, QuestManager.QUEST_ORDER.size()]

	header_label.text += "   |   Caçador • %s" % QuestManager.hunt_rank()
	for c: Node in quest_list.get_children():
		c.queue_free()

	for qid: String in QuestManager.QUEST_ORDER:
		var q: Dictionary = QuestManager.get_quest(qid)
		var st: QuestManager.Status = QuestManager.get_status(qid)
		var prefix: String = "[★]" if str(q.get("category", "")) == "Principal" else "[•]"
		if q.has("rank"): prefix="[%s]"%q.rank
		var badge: String = _status_short(st)
		var btn: Button = Button.new()
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.text = "%s %s (%s)" % [prefix, str(q.get("title", qid)), badge]
		if st == QuestManager.Status.COMPLETED:
			btn.add_theme_color_override("font_color", Color("#80d890"))
		elif st == QuestManager.Status.READY_TO_TURN_IN:
			btn.add_theme_color_override("font_color", Color("#ffdf5a"))
		elif st == QuestManager.Status.AVAILABLE:
			btn.add_theme_color_override("font_color", Color("#9ca6b8"))
		var captured_id: String = qid
		btn.mouse_entered.connect(func() -> void:
			btn.grab_focus()
		)
		btn.focus_entered.connect(func() -> void:
			_selected_qid = captured_id
			_update_detail()
		)
		btn.pressed.connect(func() -> void:
			_selected_qid = captured_id
			AudioManager.play_sfx("ui_move")
			_update_detail()
		)
		quest_list.add_child(btn)

	_update_detail()


func _update_detail() -> void:
	var q: Dictionary = QuestManager.get_quest(_selected_qid)
	if q.is_empty():
		detail_label.text = ""
		return
	var st: QuestManager.Status = QuestManager.get_status(_selected_qid)
	var st_col: String = "#ffdf5a" if st == QuestManager.Status.READY_TO_TURN_IN else ("#6ee68a" if st == QuestManager.Status.COMPLETED else ("#7ec8ff" if st == QuestManager.Status.ACTIVE else "#b4bcc8"))
	var st_label: String = _status_long(st)
	var obj: String = QuestManager.get_current_objective(_selected_qid)

	detail_label.text = (
		"[b][color=#e6c878]%s[/color][/b]  [color=#c8bfa8][%s][/color]\n" % [str(q.get("title", "")), str(q.get("category", ""))]
		+ "Estado: [color=%s]%s[/color]\n" % [st_col, st_label]
		+ "Contratante: %s  |  Local: %s\n\n" % [str(q.get("giver", "")), str(q.get("location", ""))]
		+ "[b]Objetivo Atual:[/b]\n[color=#ffdf5a]▶ %s[/color]\n\n" % obj
		+ "[b]Histórico:[/b]\n[color=#d8d4c8]%s[/color]\n\n" % str(q.get("description", ""))
		+ "[b]Recompensas:[/b]\n[color=#88e898]%s[/color]" % str(q.get("reward_text", ""))
	)


func _status_short(st: QuestManager.Status) -> String:
	match st:
		QuestManager.Status.LOCKED: return "Bloqueada"
		QuestManager.Status.AVAILABLE:
			return "Disponível"
		QuestManager.Status.ACTIVE:
			return "Em Curso"
		QuestManager.Status.READY_TO_TURN_IN:
			return "Entregar!"
		QuestManager.Status.COMPLETED:
			return "Concluída"
	return ""


func _status_long(st: QuestManager.Status) -> String:
	match st:
		QuestManager.Status.LOCKED: return "Bloqueada pela Guilda de Caça"
		QuestManager.Status.AVAILABLE:
			return "Disponível (Converse com o NPC marcado com !)"
		QuestManager.Status.ACTIVE:
			return "Em Andamento"
		QuestManager.Status.READY_TO_TURN_IN:
			return "Pronta para Entregar! (Retorne ao NPC marcado com ?)"
		QuestManager.Status.COMPLETED:
			return "Missão Concluída"
	return ""


func _focus_first() -> void:
	await get_tree().process_frame
	if quest_list.get_child_count() > 0 and quest_list.get_child(0) is Button:
		(quest_list.get_child(0) as Button).grab_focus()


func _on_quest_updated(_qid: String) -> void:
	if visible:
		refresh_ui()
