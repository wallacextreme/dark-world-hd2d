class_name TerroBlessingMenu
extends Control

signal blessing_selected(blessing: Dictionary)
signal menu_closed

const BLESSINGS_POOL: Array[Dictionary] = [
	{"id": "bl_atk", "title": "Luz do Vigor (+15% ATK Físico)", "scope": "Expedição", "desc": "Lâminas e golpes físicos recebem bênção solar nesta subida."},
	{"id": "bl_mag", "title": "Foco Arcano (+15% MAG)", "scope": "Expedição", "desc": "Magias elementais amplificadas pela ressonância da Torre."},
	{"id": "bl_def", "title": "Bastião Dourado (+15% DEF)", "scope": "Expedição", "desc": "Armaduras reforçadas reduzem impacto físico e elemental."},
	{"id": "bl_mp", "title": "Sopro Celeste (+35% MP Agora)", "scope": "Imediato", "desc": "Restaura 35% de MP de todos os 4 heróis imediatamente."},
	{"id": "bl_hp", "title": "Orvalho Vital (+45% HP Agora)", "scope": "Imediato", "desc": "Cura 45% de HP de todos os heróis ativos imediatamente."},
	{"id": "bl_break", "title": "Impacto Demolidor (+Eficiência BREAK)", "scope": "Região", "desc": "Concentra a guarda dos heróis para quebrar escudos com mais pressão."},
]

@onready var title_label: Label = $MainPanel/Margin/VBox/TitleLabel
@onready var subtitle_label: Label = $MainPanel/Margin/VBox/SubtitleLabel
@onready var choices_box: VBoxContainer = $MainPanel/Margin/VBox/ChoicesBox
@onready var btn_close: Button = $MainPanel/Margin/VBox/BtnClose

var _buttons: Array[Button] = []


func _ready() -> void:
	visible = false
	if btn_close != null:
		btn_close.pressed.connect(close_menu)
		btn_close.mouse_entered.connect(func() -> void:
			btn_close.grab_focus()
		)


func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("ui_cancel"):
		close_menu()
		get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	if visible and event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_RIGHT:
			close_menu()
			get_viewport().set_input_as_handled()


func open_choices(seed_val: int, floor_num: int) -> void:
	GameManager.set_state(GameManager.GameState.MENU)
	if subtitle_label != null:
		subtitle_label.text = "Altar da Ressonância Celestial — Andar %d  |  Escolha 1 Bênção:" % floor_num

	for c: Node in choices_box.get_children():
		c.queue_free()
	_buttons.clear()

	var rng: RandomNumberGenerator = TerroSeed.create_rng(seed_val)
	var pool_copy: Array[Dictionary] = BLESSINGS_POOL.duplicate(true)
	var picked: Array[Dictionary] = []
	while picked.size() < 3 and not pool_copy.is_empty():
		var idx: int = rng.randi_range(0, pool_copy.size() - 1)
		picked.append(pool_copy[idx])
		pool_copy.remove_at(idx)

	for opt: Dictionary in picked:
		var b: Button = Button.new()
		b.custom_minimum_size = Vector2(0, 56)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.text = "★ [%s] %s\n   %s" % [str(opt["scope"]), str(opt["title"]), str(opt["desc"])]
		var opt_copy: Dictionary = opt.duplicate(true)
		b.mouse_entered.connect(func() -> void:
			b.grab_focus()
		)
		b.pressed.connect(func() -> void:
			_on_pick(opt_copy)
		)
		choices_box.add_child(b)
		_buttons.append(b)

	visible = true
	await get_tree().process_frame
	if not _buttons.is_empty():
		_buttons[0].grab_focus()


func close_menu() -> void:
	if not visible:
		return
	AudioManager.play_sfx("ui_cancel")
	visible = false
	if GameManager.current_state == GameManager.GameState.MENU:
		GameManager.set_state(GameManager.GameState.EXPLORATION)
	menu_closed.emit()


func _on_pick(opt: Dictionary) -> void:
	AudioManager.play_sfx("crystal_heal")
	visible = false
	if GameManager.current_state == GameManager.GameState.MENU:
		GameManager.set_state(GameManager.GameState.EXPLORATION)
	blessing_selected.emit(opt)
