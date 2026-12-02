class_name SaveLoadMenu
extends Control

signal menu_closed

enum Mode { SAVE, LOAD }

@onready var title_label: Label = $CenterPanel/Margin/RootVBox/TitleLabel
@onready var status_label: Label = $CenterPanel/Margin/RootVBox/StatusLabel
@onready var slots_box: VBoxContainer = $CenterPanel/Margin/RootVBox/SlotsBox
@onready var confirm_row: HBoxContainer = $CenterPanel/Margin/RootVBox/ConfirmRow
@onready var confirm_label: Label = $CenterPanel/Margin/RootVBox/ConfirmRow/ConfirmLabel
@onready var btn_confirm_yes: Button = $CenterPanel/Margin/RootVBox/ConfirmRow/BtnConfirmYes
@onready var btn_confirm_no: Button = $CenterPanel/Margin/RootVBox/ConfirmRow/BtnConfirmNo
@onready var btn_close: Button = $CenterPanel/Margin/RootVBox/FooterRow/BtnClose

var current_mode: Mode = Mode.LOAD
var _pending_overwrite_slot: int = -1
var _restore_state: GameManager.GameState = GameManager.GameState.EXPLORATION
var _slot_buttons: Array[Button] = []


func _ready() -> void:
	visible = false
	process_mode = Node.PROCESS_MODE_ALWAYS
	if confirm_row != null:
		confirm_row.visible = false
	if btn_confirm_yes != null:
		btn_confirm_yes.pressed.connect(_on_confirm_overwrite_yes)
		btn_confirm_yes.mouse_entered.connect(func() -> void:
			btn_confirm_yes.grab_focus()
		)
	if btn_confirm_no != null:
		btn_confirm_no.pressed.connect(_on_confirm_overwrite_no)
		btn_confirm_no.mouse_entered.connect(func() -> void:
			btn_confirm_no.grab_focus()
		)
	if btn_close != null:
		btn_close.pressed.connect(close_menu)
		btn_close.mouse_entered.connect(func() -> void:
			btn_close.grab_focus()
		)


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		return
	if event.is_action_pressed("ui_cancel"):
		if confirm_row != null and confirm_row.visible:
			_on_confirm_overwrite_no()
		else:
			close_menu()
		get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	if visible and event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_RIGHT:
			if confirm_row != null and confirm_row.visible:
				_on_confirm_overwrite_no()
			else:
				close_menu()
			get_viewport().set_input_as_handled()


func open_menu(mode_str: String = "load") -> void:
	current_mode = Mode.SAVE if mode_str.to_lower() == "save" else Mode.LOAD
	_pending_overwrite_slot = -1
	if confirm_row != null:
		confirm_row.visible = false
	if GameManager.current_state != GameManager.GameState.MENU:
		_restore_state = GameManager.current_state
	GameManager.set_state(GameManager.GameState.MENU)
	if title_label != null:
		title_label.text = "CRISTAL DE SALVAMENTO — GRAVAR" if current_mode == Mode.SAVE else "CARREGAR JOGO"
	if status_label != null:
		status_label.text = "Escolha um slot para registrar sua jornada:" if current_mode == Mode.SAVE else "Escolha um slot salvo para continuar:"
	AudioManager.play_sfx("ui_confirm")
	_rebuild_slots()
	visible = true
	await get_tree().process_frame
	for b: Button in _slot_buttons:
		if is_instance_valid(b) and not b.disabled:
			b.grab_focus()
			return
	if btn_close != null:
		btn_close.grab_focus()


func close_menu() -> void:
	if not visible:
		return
	AudioManager.play_sfx("ui_cancel")
	visible = false
	if _restore_state == GameManager.GameState.MENU:
		_restore_state = GameManager.GameState.EXPLORATION
	GameManager.set_state(_restore_state)
	menu_closed.emit()
	EventBus.global_menu_closed.emit()


func _rebuild_slots() -> void:
	_slot_buttons.clear()
	if slots_box == null:
		return
	for c: Node in slots_box.get_children():
		c.queue_free()

	for slot_idx: int in range(1, SaveManager.MAX_SLOTS + 1):
		var meta: Dictionary = SaveManager.get_slot_metadata(slot_idx)
		var exists: bool = bool(meta.get("exists", false))

		var card: PanelContainer = PanelContainer.new()
		card.custom_minimum_size = Vector2(720, 88)

		var btn: Button = Button.new()
		btn.custom_minimum_size = Vector2(704, 80)
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT

		if exists:
			var reg_name: String = str(meta.get("region_name", "Valenfort"))
			var summary: String = str(meta.get("party_summary", "Vael / Lyra"))
			var gold_amt: int = int(meta.get("gold", 0))
			var pt_str: String = SaveManager.format_playtime(float(meta.get("playtime_seconds", 0.0)))
			var bosses: int = int(meta.get("bosses_defeated_count", 0))
			var boss_badge: String = "   |   ★ Chefe" if bosses > 0 else ""
			var terro_sum: String = str(meta.get("terro_summary", ""))
			var terro_badge: String = ("   |   Terro: %s" % terro_sum) if not terro_sum.is_empty() else ""
			var ts_str: String = str(meta.get("timestamp_str", ""))
			btn.text = "SLOT %d  —  %s   (%s)\n%s   |   Ouro: %d G   |   Tempo: %s%s%s" % [
				slot_idx, reg_name, ts_str, summary, gold_amt, pt_str, boss_badge, terro_badge
			]
			btn.disabled = false
		else:
			btn.text = "SLOT %d  —  [ Vazio ]\nNenhum registro salvo neste compartimento." % slot_idx
			btn.disabled = (current_mode == Mode.LOAD)

		var s_copy: int = slot_idx
		var has_save: bool = exists
		btn.mouse_entered.connect(func() -> void:
			if not btn.disabled:
				btn.grab_focus()
		)
		btn.pressed.connect(func() -> void:
			_on_slot_pressed(s_copy, has_save)
		)
		card.add_child(btn)
		slots_box.add_child(card)
		_slot_buttons.append(btn)


func _on_slot_pressed(slot_idx: int, exists: bool) -> void:
	if current_mode == Mode.LOAD:
		if not exists:
			return
		visible = false
		SaveManager.load_game(slot_idx)
		return

	# SAVE mode
	if exists:
		_pending_overwrite_slot = slot_idx
		if confirm_label != null:
			confirm_label.text = "Sobrescrever Slot %d?" % slot_idx
		if confirm_row != null:
			confirm_row.visible = true
		AudioManager.play_sfx("ui_move")
		if btn_confirm_yes != null:
			btn_confirm_yes.grab_focus()
	else:
		_perform_save(slot_idx)


func _on_confirm_overwrite_yes() -> void:
	if _pending_overwrite_slot > 0:
		var target_s: int = _pending_overwrite_slot
		_pending_overwrite_slot = -1
		if confirm_row != null:
			confirm_row.visible = false
		_perform_save(target_s)


func _on_confirm_overwrite_no() -> void:
	_pending_overwrite_slot = -1
	if confirm_row != null:
		confirm_row.visible = false
	AudioManager.play_sfx("ui_cancel")
	if not _slot_buttons.is_empty():
		_slot_buttons[0].grab_focus()


func _perform_save(slot_idx: int) -> void:
	var ok: bool = SaveManager.save_game(slot_idx)
	_rebuild_slots()
	if status_label != null:
		status_label.text = "★ Progresso salvo no Slot %d!" % slot_idx if ok else "Erro ao gravar no Slot %d." % slot_idx
	await get_tree().process_frame
	if slot_idx - 1 >= 0 and slot_idx - 1 < _slot_buttons.size() and is_instance_valid(_slot_buttons[slot_idx - 1]):
		_slot_buttons[slot_idx - 1].grab_focus()
