class_name EquipmentMenu
extends Control

@onready var header_label: Label = get_node_or_null("CenterPanel/Margin/RootVBox/HeaderLabel") as Label
@onready var left_col: VBoxContainer = $CenterPanel/Margin/RootVBox/Columns/LeftCol
@onready var hero_list: VBoxContainer = $CenterPanel/Margin/RootVBox/Columns/LeftCol/HeroButtons
@onready var slot_info_label: RichTextLabel = $CenterPanel/Margin/RootVBox/Columns/LeftCol/SlotInfoLabel
@onready var item_list: VBoxContainer = $CenterPanel/Margin/RootVBox/Columns/CenterCol/ItemScroll/ItemButtons
@onready var preview_label: RichTextLabel = $CenterPanel/Margin/RootVBox/Columns/CenterCol/PreviewLabel
@onready var party_cards: VBoxContainer = $CenterPanel/Margin/RootVBox/Columns/RightCol/PartyScroll/PartyCards

var _selected_hero_idx: int = 0
var _hovered_item: EquipmentData = null
var _selected_portrait_rect: TextureRect = null
var _selected_portrait_title: Label = null


func _ready() -> void:
	visible = false
	_ensure_selected_portrait_banner()
	EventBus.equipment_changed.connect(_on_equipment_changed)


func _ensure_selected_portrait_banner() -> void:
	if _selected_portrait_rect != null or left_col == null:
		return
	var banner: HBoxContainer = HBoxContainer.new()
	banner.name = "SelectedPortraitBanner"
	banner.add_theme_constant_override("separation", 8)
	_selected_portrait_rect = TextureRect.new()
	_selected_portrait_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_selected_portrait_rect.custom_minimum_size = Vector2(54, 54)
	_selected_portrait_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_selected_portrait_rect.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	banner.add_child(_selected_portrait_rect)

	_selected_portrait_title = Label.new()
	_selected_portrait_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_selected_portrait_title.add_theme_font_size_override("font_size", 13)
	_selected_portrait_title.add_theme_color_override("font_color", Color("#f5d061"))
	banner.add_child(_selected_portrait_title)

	left_col.add_child(banner)
	var slot_idx: int = slot_info_label.get_index() if slot_info_label != null else left_col.get_child_count() - 1
	left_col.move_child(banner, maxi(0, slot_idx))


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_inventory"):
		if visible:
			close_menu()
			get_viewport().set_input_as_handled()
		elif GameManager.can_open_menu():
			open_menu()
			get_viewport().set_input_as_handled()
	elif visible and event.is_action_pressed("ui_cancel"):
		close_menu()
		get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	if visible and event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_RIGHT:
			close_menu()
			get_viewport().set_input_as_handled()


func open_menu() -> void:
	GameManager.set_state(GameManager.GameState.MENU)
	AudioManager.play_sfx("ui_confirm")
	visible = true
	_selected_hero_idx = 0
	refresh_ui()
	_focus_first_item_or_hero()


func close_menu() -> void:
	if not visible:
		return
	AudioManager.play_sfx("ui_cancel")
	visible = false
	GameManager.set_state(GameManager.GameState.EXPLORATION)


func refresh_ui() -> void:
	if header_label != null:
		header_label.text = "STATUS & EQUIPAMENTOS DA PARTY   |   Ouro: %d G" % GameManager.gold
	if GameManager.party.is_empty():
		return
	_selected_hero_idx = clampi(_selected_hero_idx, 0, GameManager.party.size() - 1)
	var hero: CharacterData = GameManager.party[_selected_hero_idx]

	_rebuild_hero_buttons(hero)
	_update_slots_text(hero)
	_rebuild_item_buttons(hero)
	_rebuild_party_cards()
	_update_preview(hero, _hovered_item)


func _rebuild_hero_buttons(active_hero: CharacterData) -> void:
	for child: Node in hero_list.get_children():
		child.queue_free()
	for i: int in range(GameManager.party.size()):
		var c: CharacterData = GameManager.party[i]
		var btn: Button = Button.new()
		btn.text = ("%s (%s)" % [c.nome, c.classe]) if c != active_hero else ("▶ %s (%s)" % [c.nome, c.classe])
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		var idx: int = i
		btn.mouse_entered.connect(func() -> void:
			btn.grab_focus()
		)
		btn.pressed.connect(func() -> void:
			_selected_hero_idx = idx
			AudioManager.play_sfx("ui_move")
			refresh_ui()
			call_deferred("_focus_hero_btn", idx)
		)
		hero_list.add_child(btn)


func _focus_hero_btn(idx: int) -> void:
	if idx >= 0 and idx < hero_list.get_child_count() and hero_list.get_child(idx) is Button:
		(hero_list.get_child(idx) as Button).grab_focus()


func _update_slots_text(hero: CharacterData) -> void:
	_ensure_selected_portrait_banner()
	if _selected_portrait_rect != null:
		var p_path: String = "res://assets/ui/portraits/portrait_%s.png" % hero.id
		if ResourceLoader.exists(p_path):
			_selected_portrait_rect.texture = load(p_path) as Texture2D
	if _selected_portrait_title != null:
		_selected_portrait_title.text = "%s\nNv. %d • %s" % [hero.nome, hero.level, hero.classe]
	var w_name: String = hero.arma_equipada.nome if hero.arma_equipada != null else "—"
	var a_name: String = hero.armadura_equipada.nome if hero.armadura_equipada != null else "—"
	var r_name: String = hero.reliquia_equipada.nome if hero.reliquia_equipada != null else "—"
	var elem_str: String = EquipmentData.element_to_name(hero.get_attack_element())
	var spell_names: Array[String] = []
	for sp: SpellData in GameManager.get_hero_spells(hero):
		spell_names.append("%s (%dMP)" % [sp.nome, sp.mp_cost])
	var spells_line: String = ", ".join(spell_names) if not spell_names.is_empty() else "—"
	slot_info_label.text = (
		"[b]Equipado (%s — Nv. %d)[/b]\n" % [hero.nome, hero.level]
		+ "[color=#88d8ff]EXP: %d / %d[/color]\n" % [hero.current_exp, hero.get_exp_for_next_level()]
		+ "[color=#c8bfa8]Arma:[/color] %s\n" % w_name
		+ "[color=#c8bfa8]Armadura:[/color] %s\n" % a_name
		+ "[color=#c8bfa8]Relíquia:[/color] %s\n\n" % r_name
		+ "[b]Atributos Totais[/b]\n"
		+ "ATK: %d  |  MAG: %d\nDEF: %d  |  VEL: %d\n" % [
			hero.get_total_ataque(), hero.get_total_magia(),
			hero.get_total_defesa(), hero.get_total_velocidade()
		]
		+ "Elemento: [color=#e6c878]%s[/color]\n" % elem_str
		+ "[color=#c8bfa8]Magias:[/color] %s" % spells_line
	)


func _rebuild_item_buttons(hero: CharacterData) -> void:
	for child: Node in item_list.get_children():
		child.queue_free()
	_hovered_item = null

	if GameManager.inventory.is_empty():
		var empty_lbl: Label = Label.new()
		empty_lbl.text = "(Inventário vazio)"
		item_list.add_child(empty_lbl)
		return

	for item: EquipmentData in GameManager.inventory:
		var btn: Button = Button.new()
		btn.text = "[%s] %s" % [EquipmentData.slot_to_name(item.slot), item.nome]
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		if item.icone != null:
			btn.icon = item.icone
		var captured: EquipmentData = item
		btn.focus_entered.connect(func() -> void:
			_hovered_item = captured
			_update_preview(hero, captured)
		)
		btn.mouse_entered.connect(func() -> void:
			btn.grab_focus()
			_hovered_item = captured
			_update_preview(hero, captured)
		)
		btn.pressed.connect(func() -> void:
			if captured.slot == EquipmentData.Slot.SUPPLY:
				if not GameManager.use_supply(hero,captured):
					preview_label.text = "%s não precisa desta provisão. O item foi mantido." % hero.nome
					return
				AudioManager.play_sfx("magic_heal")
				refresh_ui()
				_focus_first_item_or_hero()
			elif GameManager.equip_item(hero.id, captured):
				AudioManager.play_sfx("ui_confirm")
				refresh_ui()
				_focus_first_item_or_hero()
		)
		item_list.add_child(btn)

	_hovered_item = GameManager.inventory[0]


func _update_preview(hero: CharacterData, item: EquipmentData) -> void:
	if item == null:
		preview_label.text = "[color=#c8bfa8]Selecione um equipamento para comparar atributos.[/color]"
		return
	if item.slot == EquipmentData.Slot.SUPPLY:
		preview_label.text = "[b]%s[/b]\n%s\n\nUsar em %s · HP %d/%d · MP %d/%d" % [item.nome,item.descricao,hero.nome,GameManager.get_hero_hp(hero),hero.max_hp,GameManager.get_hero_mp(hero),hero.max_mp]
		return
	var current_in_slot: EquipmentData = hero.get_equipped_for_slot(item.slot)
	var old_atk: int = current_in_slot.bonus_ataque if current_in_slot != null else 0
	var old_mag: int = current_in_slot.bonus_magia if current_in_slot != null else 0
	var old_def: int = current_in_slot.bonus_defesa if current_in_slot != null else 0
	var old_vel: int = current_in_slot.bonus_velocidade if current_in_slot != null else 0

	var d_atk: int = item.bonus_ataque - old_atk
	var d_mag: int = item.bonus_magia - old_mag
	var d_def: int = item.bonus_defesa - old_def
	var d_vel: int = item.bonus_velocidade - old_vel

	var elem_info: String = EquipmentData.element_to_name(item.elemento_ataque) if item.slot == EquipmentData.Slot.WEAPON else EquipmentData.element_to_name(hero.get_attack_element())
	preview_label.text = (
		"[b]%s[/b]\n[color=#c8bfa8]%s[/color]\n\n" % [item.nome, item.descricao]
		+ "ATK: %d (%s)   MAG: %d (%s)\n" % [hero.get_total_ataque() + d_atk, _fmt_delta(d_atk), hero.get_total_magia() + d_mag, _fmt_delta(d_mag)]
		+ "DEF: %d (%s)   VEL: %d (%s)\n" % [hero.get_total_defesa() + d_def, _fmt_delta(d_def), hero.get_total_velocidade() + d_vel, _fmt_delta(d_vel)]
		+ "Elemento resultante: [color=#e6c878]%s[/color]" % elem_info
	)


func _fmt_delta(d: int) -> String:
	if d > 0:
		return "[color=#6ee68a]+%d[/color]" % d
	if d < 0:
		return "[color=#ee6b6b]%d[/color]" % d
	return "[color=#9aa0ad]+0[/color]"


func _rebuild_party_cards() -> void:
	for child: Node in party_cards.get_children():
		child.queue_free()
	for c: CharacterData in GameManager.party:
		var panel: PanelContainer = PanelContainer.new()
		var margin: MarginContainer = MarginContainer.new()
		margin.add_theme_constant_override("margin_left", 6)
		margin.add_theme_constant_override("margin_right", 8)
		margin.add_theme_constant_override("margin_top", 4)
		margin.add_theme_constant_override("margin_bottom", 4)
		var card_hb: HBoxContainer = HBoxContainer.new()
		card_hb.add_theme_constant_override("separation", 6)

		var hud_icon: TextureRect = TextureRect.new()
		hud_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		hud_icon.custom_minimum_size = Vector2(38, 38)
		hud_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		hud_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		var h_path: String = "res://assets/ui/portraits/hud_%s.png" % c.id
		var p_path: String = h_path if ResourceLoader.exists(h_path) else ("res://assets/ui/portraits/portrait_%s.png" % c.id)
		if ResourceLoader.exists(p_path):
			hud_icon.texture = load(p_path) as Texture2D
		card_hb.add_child(hud_icon)

		var card_vb: VBoxContainer = VBoxContainer.new()
		card_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		card_vb.add_theme_constant_override("separation", 3)
		var lbl: RichTextLabel = RichTextLabel.new()
		lbl.bbcode_enabled = true
		lbl.fit_content = true
		lbl.scroll_active = false
		lbl.custom_minimum_size = Vector2(186, 52)
		lbl.add_theme_font_size_override("normal_font_size", 11)
		lbl.add_theme_font_size_override("bold_font_size", 11)
		var hp: int = GameManager.get_hero_hp(c)
		var mp: int = GameManager.get_hero_mp(c)
		var next_exp: int = c.get_exp_for_next_level()
		lbl.text = (
			"[b][color=#e6c878]%s[/color][/b] (Nv.%d) — %s\n" % [c.nome, c.level, c.classe]
			+ "HP: %d/%d   MP: %d/%d\n" % [hp, c.max_hp, mp, c.max_mp]
			+ "ATK %d | MAG %d | DEF %d | VEL %d\n" % [
				c.get_total_ataque(), c.get_total_magia(), c.get_total_defesa(), c.get_total_velocidade()
			]
			+ "[color=#88d8ff]EXP: %d / %d[/color]" % [c.current_exp, next_exp]
		)
		var exp_bar: ProgressBar = ProgressBar.new()
		exp_bar.max_value = maxf(1.0, float(next_exp))
		exp_bar.value = float(c.current_exp)
		exp_bar.show_percentage = false
		exp_bar.custom_minimum_size = Vector2(160, 6)
		var fill_sb: StyleBoxFlat = StyleBoxFlat.new()
		fill_sb.bg_color = Color("#58c4ff")
		exp_bar.add_theme_stylebox_override("fill", fill_sb)
		card_vb.add_child(lbl)
		card_vb.add_child(exp_bar)
		card_hb.add_child(card_vb)
		margin.add_child(card_hb)
		panel.add_child(margin)
		party_cards.add_child(panel)


func _focus_first_item_or_hero() -> void:
	await get_tree().process_frame
	if item_list.get_child_count() > 0 and item_list.get_child(0) is Button:
		(item_list.get_child(0) as Button).grab_focus()
	elif hero_list.get_child_count() > 0 and hero_list.get_child(0) is Button:
		(hero_list.get_child(0) as Button).grab_focus()


func _on_equipment_changed(_char_id: String) -> void:
	if visible:
		refresh_ui()
