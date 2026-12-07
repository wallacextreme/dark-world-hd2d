class_name ShopMenu
extends Control

@onready var header_label: Label = $CenterPanel/Margin/RootVBox/HeaderLabel
@onready var shop_list: VBoxContainer = $CenterPanel/Margin/RootVBox/Columns/LeftCol/ItemScroll/ShopButtons
@onready var hero_toggle_btn: Button = $CenterPanel/Margin/RootVBox/Columns/CenterCol/HeroToggleButton
@onready var preview_label: RichTextLabel = $CenterPanel/Margin/RootVBox/Columns/CenterCol/PreviewLabel
@onready var party_cards: VBoxContainer = $CenterPanel/Margin/RootVBox/Columns/RightCol/PartyScroll/PartyCards

var _shop_title: String = "Forja Magitek"
var _stock: Array[EquipmentData] = []
var _selected_hero_idx: int = 0
var _hovered_item: EquipmentData = null


func _ready() -> void:
	visible = false
	EventBus.shop_requested.connect(_on_shop_requested)
	if hero_toggle_btn != null:
		hero_toggle_btn.pressed.connect(_on_toggle_hero)
		hero_toggle_btn.mouse_entered.connect(func() -> void:
			hero_toggle_btn.grab_focus()
		)


func _on_shop_requested(title: String, item_ids: Array[String]) -> void:
	if not GameManager.can_open_menu():
		return
	_shop_title = title
	_stock.clear()
	for id: String in item_ids:
		var item: EquipmentData = GameManager.load_item_by_id(id)
		if item != null:
			_stock.append(item)
	open_shop()


func open_shop() -> void:
	GameManager.set_state(GameManager.GameState.SHOP)
	AudioManager.play_sfx("ui_confirm")
	visible = true
	_selected_hero_idx = 0
	refresh_ui()
	await get_tree().process_frame
	if shop_list.get_child_count() > 0 and shop_list.get_child(0) is Button:
		(shop_list.get_child(0) as Button).grab_focus()


func close_shop() -> void:
	if not visible:
		return
	AudioManager.play_sfx("ui_cancel")
	visible = false
	GameManager.set_state(GameManager.GameState.EXPLORATION)


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		return
	if event.is_action_pressed("ui_cancel"):
		close_shop()
		get_viewport().set_input_as_handled()
	elif event is InputEventKey and (event as InputEventKey).pressed and (event as InputEventKey).keycode == KEY_TAB:
		_on_toggle_hero()
		get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	if visible and event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_RIGHT:
			close_shop()
			get_viewport().set_input_as_handled()


func _on_toggle_hero() -> void:
	if GameManager.party.is_empty():
		return
	_selected_hero_idx = (_selected_hero_idx + 1) % GameManager.party.size()
	AudioManager.play_sfx("ui_move")
	refresh_ui()


func refresh_ui() -> void:
	if header_label != null:
		header_label.text = "%s   |   Ouro: %d G" % [_shop_title.to_upper(), GameManager.gold]
	if GameManager.party.is_empty():
		return
	var hero: CharacterData = GameManager.party[_selected_hero_idx]
	if hero_toggle_btn != null:
		hero_toggle_btn.text = "Comparar com: %s (%s) [Tab]" % [hero.nome, hero.classe]
	_rebuild_shop_list(hero)
	_rebuild_party_cards()
	_update_preview(hero, _hovered_item)


func _rebuild_shop_list(hero: CharacterData) -> void:
	for c: Node in shop_list.get_children():
		c.queue_free()
	if _stock.is_empty():
		return
	for item: EquipmentData in _stock:
		var btn: Button = Button.new()
		btn.text = "[%d G] %s (%s)" % [item.price, item.nome, EquipmentData.slot_to_name(item.slot)]
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		if item.icone != null:
			btn.icon = item.icone
		btn.disabled = GameManager.gold < item.price
		var captured: EquipmentData = item
		btn.focus_entered.connect(func() -> void:
			_hovered_item = captured
			_update_preview(hero, captured)
		)
		btn.mouse_entered.connect(func() -> void:
			if not btn.disabled:
				btn.grab_focus()
			_hovered_item = captured
			_update_preview(hero, captured)
		)
		btn.pressed.connect(func() -> void:
			if GameManager.buy_item(captured):
				AudioManager.play_sfx("ui_confirm")
				refresh_ui()
			else:
				AudioManager.play_sfx("ui_cancel")
		)
		shop_list.add_child(btn)
	if _hovered_item == null:
		_hovered_item = _stock[0]


func _update_preview(hero: CharacterData, item: EquipmentData) -> void:
	if item == null:
		preview_label.text = "[color=#c8bfa8]Selecione um equipamento à venda.[/color]"
		return
	var cur: EquipmentData = hero.get_equipped_for_slot(item.slot)
	var d_atk: int = item.bonus_ataque - (cur.bonus_ataque if cur != null else 0)
	var d_mag: int = item.bonus_magia - (cur.bonus_magia if cur != null else 0)
	var d_def: int = item.bonus_defesa - (cur.bonus_defesa if cur != null else 0)
	var d_vel: int = item.bonus_velocidade - (cur.bonus_velocidade if cur != null else 0)
	var elem_info: String = EquipmentData.element_to_name(item.elemento_ataque) if item.slot == EquipmentData.Slot.WEAPON else EquipmentData.element_to_name(hero.get_attack_element())
	preview_label.text = (
		"[b]%s[/b] — [color=#e6c878]%d G[/color]\n[color=#c8bfa8]%s[/color]\n\n" % [item.nome, item.price, item.descricao]
		+ "Comparação (%s):\n" % hero.nome
		+ "ATK: %d (%s)   MAG: %d (%s)\n" % [hero.get_total_ataque() + d_atk, _fmt(d_atk), hero.get_total_magia() + d_mag, _fmt(d_mag)]
		+ "DEF: %d (%s)   VEL: %d (%s)\n" % [hero.get_total_defesa() + d_def, _fmt(d_def), hero.get_total_velocidade() + d_vel, _fmt(d_vel)]
		+ "Elemento resultante: [color=#e6c878]%s[/color]" % elem_info
	)


func _fmt(d: int) -> String:
	if d > 0:
		return "[color=#6ee68a]+%d[/color]" % d
	if d < 0:
		return "[color=#ee6b6b]%d[/color]" % d
	return "[color=#9aa0ad]+0[/color]"


func _rebuild_party_cards() -> void:
	for c: Node in party_cards.get_children():
		c.queue_free()
	for ch: CharacterData in GameManager.party:
		var panel: PanelContainer = PanelContainer.new()
		var margin: MarginContainer = MarginContainer.new()
		margin.add_theme_constant_override("margin_left", 6)
		margin.add_theme_constant_override("margin_right", 8)
		margin.add_theme_constant_override("margin_top", 4)
		margin.add_theme_constant_override("margin_bottom", 4)
		var hb: HBoxContainer = HBoxContainer.new()
		hb.add_theme_constant_override("separation", 6)

		var hud_icon: TextureRect = TextureRect.new()
		hud_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		hud_icon.custom_minimum_size = Vector2(34, 34)
		hud_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		hud_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		var h_path: String = "res://assets/ui/portraits/hud_%s.png" % ch.id
		var p_path: String = h_path if ResourceLoader.exists(h_path) else ("res://assets/ui/portraits/portrait_%s.png" % ch.id)
		if ResourceLoader.exists(p_path):
			hud_icon.texture = load(p_path) as Texture2D
		hb.add_child(hud_icon)

		var lbl: RichTextLabel = RichTextLabel.new()
		lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		lbl.bbcode_enabled = true
		lbl.fit_content = true
		lbl.scroll_active = false
		lbl.custom_minimum_size = Vector2(188, 52)
		lbl.add_theme_font_size_override("normal_font_size", 11)
		lbl.add_theme_font_size_override("bold_font_size", 11)
		lbl.text = (
			"[b][color=#e6c878]%s[/color][/b] — %s\n" % [ch.nome, ch.classe]
			+ "HP: %d/%d   MP: %d/%d\n" % [GameManager.get_hero_hp(ch), ch.max_hp, GameManager.get_hero_mp(ch), ch.max_mp]
			+ "ATK %d | MAG %d | DEF %d | VEL %d" % [ch.get_total_ataque(), ch.get_total_magia(), ch.get_total_defesa(), ch.get_total_velocidade()]
		)
		hb.add_child(lbl)
		margin.add_child(hb)
		panel.add_child(margin)
		party_cards.add_child(panel)
