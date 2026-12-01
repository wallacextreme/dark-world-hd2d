class_name DialogueBox
extends Control

signal dialogue_started
signal dialogue_ended

const PORTRAIT_BASE: String = "res://assets/ui/portraits/portrait_%s.png"
const CHARS_PER_SEC: float = 54.0

@onready var panel: PanelContainer = $Panel
@onready var left_wrap: PanelContainer = $Panel/Margin/HBox/LeftPortraitWrap
@onready var left_portrait: TextureRect = $Panel/Margin/HBox/LeftPortraitWrap/LeftPortrait
@onready var right_wrap: PanelContainer = $Panel/Margin/HBox/RightPortraitWrap
@onready var right_portrait: TextureRect = $Panel/Margin/HBox/RightPortraitWrap/RightPortrait
@onready var speaker_label: Label = $Panel/Margin/HBox/TextCol/TopRow/NamePlate/SpeakerLabel
@onready var role_label: Label = $Panel/Margin/HBox/TextCol/TopRow/RoleLabel
@onready var body_label: RichTextLabel = $Panel/Margin/HBox/TextCol/BodyLabel
@onready var choices_box: HBoxContainer = $Panel/Margin/HBox/TextCol/BottomRow/ChoicesBox
@onready var continue_hint: Label = $Panel/Margin/HBox/TextCol/BottomRow/ContinueHint

var _lines: Array[Dictionary] = []
var _line_idx: int = 0
var _on_complete: Callable = Callable()
var _typing: bool = false
var _char_accum: float = 0.0
var _last_sfx_char: int = -1
var _blink_t: float = 0.0
var _waiting_choice: bool = false
var _portrait_cache: Dictionary = {}
var _prev_state: GameManager.GameState = GameManager.GameState.EXPLORATION


func _ready() -> void:
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS


func is_dialogue_open() -> bool:
	return visible


func start_dialogue(lines: Array, on_complete: Callable = Callable()) -> void:
	if lines.is_empty():
		if on_complete.is_valid():
			on_complete.call()
		return

	_lines.clear()
	for raw_l: Variant in lines:
		if raw_l is Dictionary:
			_lines.append(raw_l as Dictionary)
	if _lines.is_empty():
		return

	_prev_state = GameManager.current_state
	if _prev_state != GameManager.GameState.DIALOGUE:
		GameManager.set_state(GameManager.GameState.DIALOGUE)

	_line_idx = 0
	_on_complete = on_complete
	visible = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	dialogue_started.emit()
	_show_current_line()


func _show_current_line() -> void:
	_clear_choices()
	_waiting_choice = false
	var line: Dictionary = _lines[_line_idx]

	var speaker: String = str(line.get("speaker", "???"))
	var role: String = str(line.get("role", ""))
	var side: String = str(line.get("side", "left"))
	var portrait_id: String = str(line.get("portrait", "orin"))
	var raw_text: String = str(line.get("text", ""))

	speaker_label.text = speaker
	role_label.text = role
	role_label.visible = not role.is_empty()

	var tex: Texture2D = _load_portrait(portrait_id)
	if side == "right":
		left_wrap.modulate = Color(0.55, 0.55, 0.60, 0.72)
		right_wrap.visible = true
		right_wrap.modulate = Color.WHITE
		right_portrait.texture = tex
	else:
		left_wrap.visible = true
		left_wrap.modulate = Color.WHITE
		left_portrait.texture = tex
		if right_wrap.visible:
			right_wrap.modulate = Color(0.55, 0.55, 0.60, 0.72)

	body_label.text = raw_text
	body_label.visible_characters = 0
	_char_accum = 0.0
	_last_sfx_char = -1
	_typing = true
	_blink_t = 0.0
	continue_hint.text = "[Clique / Enter] Acelerar"
	continue_hint.modulate.a = 0.85


func _process(delta: float) -> void:
	if not visible:
		return
	_blink_t += delta * 5.0

	if _typing:
		var total: int = maxi(1, body_label.get_total_character_count())
		_char_accum += delta * CHARS_PER_SEC
		var vis_chars: int = mini(total, int(_char_accum))
		body_label.visible_characters = vis_chars
		if vis_chars - _last_sfx_char >= 3 and vis_chars < total:
			_last_sfx_char = vis_chars
			AudioManager.play_sfx("ui_talk", randf_range(0.95, 1.06), -6.0)
		if vis_chars >= total:
			_finish_typing()
	elif not _waiting_choice:
		var pulse: float = 0.45 + 0.55 * (0.5 + 0.5 * sin(_blink_t))
		continue_hint.modulate.a = pulse


func _finish_typing() -> void:
	_typing = false
	body_label.visible_characters = -1
	var line: Dictionary = _lines[_line_idx]
	var choices: Array = line.get("choices", []) as Array
	if not choices.is_empty():
		_waiting_choice = true
		continue_hint.text = "[Clique / Enter] Escolher"
		continue_hint.modulate.a = 0.9
		_build_choices(choices)
	else:
		var has_next: bool = (_line_idx + 1) < _lines.size()
		continue_hint.text = "▼ [Clique / Enter] Continuar" if has_next else "▼ [Clique / Enter] Fechar"


func _build_choices(choices: Array) -> void:
	_clear_choices()
	for i: int in range(choices.size()):
		var ch_var: Variant = choices[i]
		if not (ch_var is Dictionary):
			continue
		var ch: Dictionary = ch_var as Dictionary
		var btn: Button = Button.new()
		btn.text = str(ch.get("label", "Opção"))
		btn.custom_minimum_size = Vector2(150, 30)
		var cb: Variant = ch.get("callback", Callable())
		var next_jump: int = int(ch.get("next_line", -1))
		btn.mouse_entered.connect(func() -> void:
			btn.grab_focus()
		)
		btn.pressed.connect(func() -> void:
			AudioManager.play_sfx("ui_confirm")
			_waiting_choice = false
			_clear_choices()
			get_viewport().set_input_as_handled()
			if cb is Callable and (cb as Callable).is_valid():
				_close_internal(false)
				(cb as Callable).call()
			elif next_jump >= 0 and next_jump < _lines.size():
				_line_idx = next_jump
				_show_current_line()
			else:
				advance_or_finish()
		)
		choices_box.add_child(btn)
	call_deferred("_focus_first_choice")


func _focus_first_choice() -> void:
	if choices_box != null and choices_box.get_child_count() > 0 and choices_box.get_child(0) is Button:
		(choices_box.get_child(0) as Button).grab_focus()


func _clear_choices() -> void:
	if choices_box == null:
		return
	for c: Node in choices_box.get_children():
		c.queue_free()


func _input(event: InputEvent) -> void:
	if not visible:
		return
	if event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if not mb.pressed:
			return
		if mb.button_index == MOUSE_BUTTON_LEFT:
			if _waiting_choice and choices_box != null:
				for c: Node in choices_box.get_children():
					if c is Button and (c as Button).get_global_rect().has_point(mb.position):
						return
				return
			if _typing:
				_finish_typing()
			elif not _waiting_choice:
				AudioManager.play_sfx("ui_move")
				advance_or_finish()
			get_viewport().set_input_as_handled()
		elif mb.button_index == MOUSE_BUTTON_RIGHT:
			if _typing:
				_finish_typing()
			elif not _waiting_choice:
				AudioManager.play_sfx("ui_cancel")
				_close_internal(true)
			get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		return
	if event.is_action_pressed("ui_accept"):
		if _typing:
			_finish_typing()
			get_viewport().set_input_as_handled()
		elif not _waiting_choice:
			AudioManager.play_sfx("ui_move")
			advance_or_finish()
			get_viewport().set_input_as_handled()
	elif event.is_action_pressed("ui_cancel"):
		if _typing:
			_finish_typing()
			get_viewport().set_input_as_handled()
		elif not _waiting_choice:
			AudioManager.play_sfx("ui_cancel")
			_close_internal(true)
			get_viewport().set_input_as_handled()


func advance_or_finish() -> void:
	if not visible:
		return
	if _typing:
		_finish_typing()
		return
	if _waiting_choice:
		return
	_line_idx += 1
	if _line_idx < _lines.size():
		_show_current_line()
	else:
		_close_internal(true)


func select_choice_qa(idx: int) -> void:
	if _typing:
		_finish_typing()
	if choices_box != null and idx >= 0 and idx < choices_box.get_child_count():
		var b: Button = choices_box.get_child(idx) as Button
		if b != null:
			b.emit_signal("pressed")


func _close_internal(run_callback: bool) -> void:
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_typing = false
	_waiting_choice = false
	_clear_choices()
	right_wrap.visible = false
	left_wrap.visible = true
	left_wrap.modulate = Color.WHITE
	if GameManager.current_state == GameManager.GameState.DIALOGUE:
		GameManager.set_state(GameManager.GameState.EXPLORATION)
	var cb: Callable = _on_complete
	_on_complete = Callable()
	dialogue_ended.emit()
	if run_callback and cb.is_valid():
		cb.call()


func _load_portrait(portrait_id: String) -> Texture2D:
	if _portrait_cache.has(portrait_id):
		return _portrait_cache[portrait_id] as Texture2D
	var path: String = PORTRAIT_BASE % portrait_id
	if not ResourceLoader.exists(path):
		path = PORTRAIT_BASE % "orin"
	var tex: Texture2D = load(path) as Texture2D
	if tex != null:
		_portrait_cache[portrait_id] = tex
	return tex
