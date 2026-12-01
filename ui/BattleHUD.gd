class_name BattleHUD
extends Control

signal command_selected(action_type: String, skill_id: String, target: CombatantNode)
signal retry_requested
signal lobby_requested

@onready var enemy_overlay: Control = $EnemyOverlay
@onready var party_cards_box: VBoxContainer = $BottomRightPanel/Margin/PartyCards
@onready var command_panel: PanelContainer = $CommandPanel
@onready var active_hero_label: Label = $CommandPanel/Margin/VBox/ActiveHeroLabel
@onready var btn_attack: Button = $CommandPanel/Margin/VBox/BtnAttack
@onready var btn_magic: Button = $CommandPanel/Margin/VBox/BtnMagic
@onready var btn_limit: Button = $CommandPanel/Margin/VBox/BtnLimit
@onready var btn_defend: Button = $CommandPanel/Margin/VBox/BtnDefend

@onready var submenu_panel: PanelContainer = $SubmenuPanel
@onready var submenu_title: Label = $SubmenuPanel/Margin/VBox/SubmenuTitle
@onready var submenu_buttons: VBoxContainer = $SubmenuPanel/Margin/VBox/SubmenuButtons
@onready var btn_submenu_back: Button = $SubmenuPanel/Margin/VBox/BtnBack

@onready var defeat_panel: CenterContainer = $DefeatOverlay
@onready var btn_retry: Button = $DefeatOverlay/Panel/Margin/VBox/BtnRetry
@onready var btn_lobby: Button = get_node_or_null("DefeatOverlay/Panel/Margin/VBox/BtnReturnLobby") as Button

@onready var boss_bar_panel: PanelContainer = get_node_or_null("BossBarPanel") as PanelContainer
@onready var boss_name_label: Label = get_node_or_null("BossBarPanel/Margin/VBox/Header/BossNameLabel") as Label
@onready var boss_phase_badge: Label = get_node_or_null("BossBarPanel/Margin/VBox/Header/BossPhaseBadge") as Label
@onready var boss_hp_bar: ProgressBar = get_node_or_null("BossBarPanel/Margin/VBox/BossHPContainer/BossHPBar") as ProgressBar
@onready var boss_shields_label: Label = get_node_or_null("BossBarPanel/Margin/VBox/InfoRow/BossShieldsLabel") as Label
@onready var boss_break_label: Label = get_node_or_null("BossBarPanel/Margin/VBox/InfoRow/BossBreakLabel") as Label
@onready var boss_weakness_box: HBoxContainer = get_node_or_null("BossBarPanel/Margin/VBox/InfoRow/BossWeaknessBox") as HBoxContainer
@onready var boss_charge_banner: PanelContainer = get_node_or_null("BossChargeBanner") as PanelContainer
@onready var phase_banner: PanelContainer = get_node_or_null("PhaseBanner") as PanelContainer
@onready var phase_text_label: Label = get_node_or_null("PhaseBanner/PhaseText") as Label

var _camera: Camera3D = null
var _heroes: Array[CombatantNode] = []
var _enemies: Array[CombatantNode] = []
var _active_hero: CombatantNode = null
var _pending_action: String = ""
var _pending_skill: String = ""

var _hero_card_refs: Dictionary = {}
var _enemy_widgets: Dictionary = {}
var _limit_pulse_time: float = 0.0
var _rendered_boss_phase: int = -1

var is_in_submenu: bool = false


func _ready() -> void:
	visible = false
	if defeat_panel != null:
		defeat_panel.visible = false
	if command_panel != null:
		command_panel.visible = false
	if submenu_panel != null:
		submenu_panel.visible = false
	if boss_bar_panel != null:
		boss_bar_panel.visible = false
	if boss_charge_banner != null:
		boss_charge_banner.visible = false
	if phase_banner != null:
		phase_banner.visible = false
	if boss_hp_bar != null:
		boss_hp_bar.add_theme_stylebox_override("fill", _make_fill_box(Color("#d94848")))
	var br_panel: Control = get_node_or_null("BottomRightPanel") as Control
	if br_panel != null:
		br_panel.offset_left = -520
	var footer_lbl: Label = get_node_or_null("FooterBar/FooterLabel") as Label
	if footer_lbl != null:
		footer_lbl.text = "[Setas] Escolher  |  [Enter] Confirmar  |  [Esc] Voltar  |  [C] Câmera  |  [K] Limit Break"

	btn_attack.pressed.connect(_on_attack_pressed)
	btn_magic.pressed.connect(_on_magic_pressed)
	btn_limit.pressed.connect(_on_limit_pressed)
	btn_defend.pressed.connect(_on_defend_pressed)
	btn_submenu_back.pressed.connect(_on_submenu_back)
	btn_retry.pressed.connect(func() -> void:
		AudioManager.play_sfx("ui_confirm")
		defeat_panel.visible = false
		retry_requested.emit()
	)
	if btn_lobby != null:
		btn_lobby.pressed.connect(func() -> void:
			AudioManager.play_sfx("ui_confirm")
			defeat_panel.visible = false
			lobby_requested.emit()
		)


func start_battle_ui(cam: Camera3D, heroes: Array[CombatantNode], enemies: Array[CombatantNode]) -> void:
	_camera = cam
	_heroes = heroes
	_enemies = enemies
	_active_hero = null
	is_in_submenu = false
	defeat_panel.visible = false
	command_panel.visible = false
	submenu_panel.visible = false
	_build_party_cards()
	_build_enemy_widgets()
	visible = true


func end_battle_ui() -> void:
	visible = false
	is_in_submenu = false
	command_panel.visible = false
	submenu_panel.visible = false
	defeat_panel.visible = false
	if boss_bar_panel != null:
		boss_bar_panel.visible = false
	if boss_charge_banner != null:
		boss_charge_banner.visible = false
	if phase_banner != null:
		phase_banner.visible = false
	_rendered_boss_phase = -1
	_clear_enemy_widgets()


func _process(delta: float) -> void:
	if not visible:
		return
	_limit_pulse_time += delta * 6.0
	_update_party_cards()
	_update_enemy_widgets()


func show_command_for_hero(hero: CombatantNode) -> void:
	_active_hero = hero
	is_in_submenu = false
	submenu_panel.visible = false
	command_panel.visible = true
	active_hero_label.text = "%s — Turno" % hero.combatant_name

	var elem_name: String = EquipmentData.element_to_name(hero.hero_data.get_attack_element())
	btn_attack.text = "Atacar (%s)" % elem_name
	var limit_full: bool = hero.limit_gauge >= 100.0
	btn_limit.visible = limit_full
	btn_limit.disabled = not limit_full
	btn_attack.grab_focus()


func hide_command_menus() -> void:
	_active_hero = null
	is_in_submenu = false
	command_panel.visible = false
	submenu_panel.visible = false


func show_defeat_overlay(allow_lobby: bool = false) -> void:
	hide_command_menus()
	if btn_lobby != null:
		btn_lobby.visible = allow_lobby
	defeat_panel.visible = true
	btn_retry.grab_focus()


func _on_attack_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	_pending_action = "attack"
	_pending_skill = ""
	_open_enemy_target_submenu("Escolher Alvo — Atacar")


func _on_magic_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	_open_magic_submenu()


func _on_limit_pressed() -> void:
	if _active_hero == null or _active_hero.limit_gauge < 100.0:
		return
	AudioManager.play_sfx("ui_confirm")
	var hero_ref: CombatantNode = _active_hero
	hide_command_menus()
	command_selected.emit("limit", "limit_break", hero_ref)


func _on_defend_pressed() -> void:
	if _active_hero == null:
		return
	AudioManager.play_sfx("ui_confirm")
	var hero_ref: CombatantNode = _active_hero
	hide_command_menus()
	command_selected.emit("defend", "", hero_ref)


func _open_magic_submenu() -> void:
	if _active_hero == null or _active_hero.hero_data == null:
		return
	is_in_submenu = true
	submenu_panel.visible = true
	submenu_title.text = "Magias (Wait ATB Pausado)"
	_clear_submenu_buttons()

	var hero_spells: Array[SpellData] = GameManager.get_hero_spells(_active_hero.hero_data)
	for sp: SpellData in hero_spells:
		var btn: Button = Button.new()
		var scope_tag: String = " [Área]" if (sp.target_scope == SpellData.TargetScope.ALL_ENEMIES or sp.target_scope == SpellData.TargetScope.ALL_ALLIES) else ""
		var hit_tag: String = " [%dx]" % sp.hit_count if sp.hit_count > 1 else ""
		btn.text = "%s (%d MP)%s%s" % [sp.nome, sp.mp_cost, scope_tag, hit_tag]
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		if sp.category == SpellData.Category.DAMAGE:
			btn.icon = load(EquipmentData.element_icon_path(sp.element)) as Texture2D
		btn.disabled = _active_hero.current_mp < sp.mp_cost
		var sid: String = sp.id
		var needs_enemy_target: bool = (sp.category == SpellData.Category.DAMAGE and sp.target_scope == SpellData.TargetScope.SINGLE_ENEMY)
		var needs_ally_target: bool = (sp.target_scope == SpellData.TargetScope.SINGLE_ALLY)
		var is_revive_spell: bool = (sp.category == SpellData.Category.REVIVE)
		var sname: String = sp.nome
		btn.pressed.connect(func() -> void:
			AudioManager.play_sfx("ui_confirm")
			_pending_action = "magic"
			_pending_skill = sid
			if needs_enemy_target:
				_open_enemy_target_submenu("Alvo — %s" % sname)
			elif needs_ally_target:
				_open_ally_target_submenu("Aliado — %s" % sname, is_revive_spell)
			else:
				var hero_ref: CombatantNode = _active_hero
				hide_command_menus()
				command_selected.emit("magic", sid, hero_ref)
		)
		submenu_buttons.add_child(btn)

	await get_tree().process_frame
	if submenu_buttons.get_child_count() > 0 and submenu_buttons.get_child(0) is Button:
		(submenu_buttons.get_child(0) as Button).grab_focus()


func _open_ally_target_submenu(title: String, allow_dead: bool = true) -> void:
	is_in_submenu = true
	submenu_panel.visible = true
	submenu_title.text = "%s (Wait)" % title
	_clear_submenu_buttons()

	var sorted_heroes: Array[CombatantNode] = []
	for h: CombatantNode in _heroes:
		if h.is_dead and allow_dead:
			sorted_heroes.append(h)
	for h: CombatantNode in _heroes:
		if not h.is_dead:
			sorted_heroes.append(h)

	for h: CombatantNode in sorted_heroes:
		var btn: Button = Button.new()
		var status_tag: String = " [CAÍDO]" if h.is_dead else (" (%d/%d HP)" % [h.current_hp, h.max_hp])
		btn.text = "%s%s" % [h.combatant_name, status_tag]
		btn.disabled = h.is_dead and not allow_dead
		var target_ref: CombatantNode = h
		btn.pressed.connect(func() -> void:
			AudioManager.play_sfx("ui_confirm")
			var act: String = _pending_action
			var skl: String = _pending_skill
			hide_command_menus()
			command_selected.emit(act, skl, target_ref)
		)
		submenu_buttons.add_child(btn)

	await get_tree().process_frame
	if submenu_buttons.get_child_count() > 0 and submenu_buttons.get_child(0) is Button:
		(submenu_buttons.get_child(0) as Button).grab_focus()


func _open_enemy_target_submenu(title: String) -> void:
	is_in_submenu = true
	submenu_panel.visible = true
	submenu_title.text = "%s (Wait)" % title
	_clear_submenu_buttons()

	for en: CombatantNode in _enemies:
		if en.is_dead:
			continue
		var btn: Button = Button.new()
		var brk_txt: String = " [BREAK!]" if en.is_broken else (" [Escudos: %d]" % en.shields)
		btn.text = "%s (%d/%d)%s" % [en.combatant_name, en.current_hp, en.max_hp, brk_txt]
		var target_ref: CombatantNode = en
		btn.pressed.connect(func() -> void:
			AudioManager.play_sfx("ui_confirm")
			var act: String = _pending_action
			var skl: String = _pending_skill
			hide_command_menus()
			command_selected.emit(act, skl, target_ref)
		)
		submenu_buttons.add_child(btn)

	await get_tree().process_frame
	if submenu_buttons.get_child_count() > 0 and submenu_buttons.get_child(0) is Button:
		(submenu_buttons.get_child(0) as Button).grab_focus()


func _on_submenu_back() -> void:
	AudioManager.play_sfx("ui_cancel")
	is_in_submenu = false
	submenu_panel.visible = false
	if command_panel.visible:
		btn_attack.grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if not visible or not is_in_submenu:
		return
	if event.is_action_pressed("ui_cancel"):
		_on_submenu_back()
		get_viewport().set_input_as_handled()


func _clear_submenu_buttons() -> void:
	for c: Node in submenu_buttons.get_children():
		c.queue_free()


func _build_party_cards() -> void:
	_hero_card_refs.clear()
	for c: Node in party_cards_box.get_children():
		c.queue_free()

	for h: CombatantNode in _heroes:
		var card: PanelContainer = PanelContainer.new()
		card.custom_minimum_size = Vector2(468, 43)
		var vb: VBoxContainer = VBoxContainer.new()
		vb.add_theme_constant_override("separation", 2)

		var top: HBoxContainer = HBoxContainer.new()
		var name_lbl: Label = Label.new()
		name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		name_lbl.add_theme_font_size_override("font_size", 13)
		var stats_lbl: Label = Label.new()
		stats_lbl.add_theme_font_size_override("font_size", 12)
		var lv_str: String = "Nv.%d" % h.hero_data.level if h.hero_data != null else "Nv.1"
		var dead_str: String = " [CAÍDO]" if h.is_dead else ""
		var buff_str: String = " [DEF+]" if h.def_buff_turns > 0 else ""
		name_lbl.text = "%s (%s)%s%s" % [h.combatant_name, lv_str, dead_str, buff_str]
		var exp_cur: int = h.hero_data.current_exp if h.hero_data != null else 0
		var exp_nxt: int = h.hero_data.get_exp_for_next_level() if h.hero_data != null else 100
		stats_lbl.text = "HP %d/%d  MP %d/%d  EXP %d/%d" % [h.current_hp, h.max_hp, h.current_mp, h.max_mp, exp_cur, exp_nxt]
		top.add_child(name_lbl)
		top.add_child(stats_lbl)

		var bars: HBoxContainer = HBoxContainer.new()
		bars.add_theme_constant_override("separation", 8)
		var atb_bar: ProgressBar = ProgressBar.new()
		atb_bar.max_value = 100.0
		atb_bar.show_percentage = false
		atb_bar.custom_minimum_size = Vector2(165, 8)
		atb_bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		atb_bar.add_theme_stylebox_override("fill", _make_fill_box(Color("#4fb6e8")))

		var lim_bar: ProgressBar = ProgressBar.new()
		lim_bar.max_value = 100.0
		lim_bar.show_percentage = false
		lim_bar.custom_minimum_size = Vector2(130, 8)
		lim_bar.add_theme_stylebox_override("fill", _make_fill_box(Color("#f2c94c")))

		bars.add_child(atb_bar)
		bars.add_child(lim_bar)
		vb.add_child(top)
		vb.add_child(bars)
		card.add_child(vb)
		party_cards_box.add_child(card)

		_hero_card_refs[h] = {
			"name": name_lbl,
			"stats": stats_lbl,
			"atb": atb_bar,
			"limit": lim_bar,
		}


func _update_party_cards() -> void:
	for h: CombatantNode in _heroes:
		if not _hero_card_refs.has(h):
			continue
		var refs: Dictionary = _hero_card_refs[h] as Dictionary
		var name_lbl: Label = refs["name"] as Label
		var stats_lbl: Label = refs["stats"] as Label
		var atb_bar: ProgressBar = refs["atb"] as ProgressBar
		var lim_bar: ProgressBar = refs["limit"] as ProgressBar

		var lv_str: String = "Nv.%d" % h.hero_data.level if h.hero_data != null else "Nv.1"
		var dead_str: String = " [CAÍDO]" if h.is_dead else ""
		var buff_str: String = " [DEF+]" if h.def_buff_turns > 0 else ""
		name_lbl.text = "%s (%s)%s%s" % [h.combatant_name, lv_str, dead_str, buff_str]
		var exp_cur: int = h.hero_data.current_exp if h.hero_data != null else 0
		var exp_nxt: int = h.hero_data.get_exp_for_next_level() if h.hero_data != null else 100
		stats_lbl.text = "HP %d/%d  MP %d/%d  EXP %d/%d" % [h.current_hp, h.max_hp, h.current_mp, h.max_mp, exp_cur, exp_nxt]
		atb_bar.value = h.atb
		lim_bar.value = h.limit_gauge
		if h.is_dead:
			name_lbl.add_theme_color_override("font_color", Color(0.55, 0.45, 0.45))
		elif h.limit_gauge >= 100.0:
			var pulse: float = 0.7 + 0.3 * sin(_limit_pulse_time)
			name_lbl.add_theme_color_override("font_color", Color(1.0, 0.86 * pulse, 0.28))
		elif h == _active_hero:
			name_lbl.add_theme_color_override("font_color", Color("#e6c878"))
		else:
			name_lbl.add_theme_color_override("font_color", Color("#f2efe6"))


func _clear_enemy_widgets() -> void:
	_enemy_widgets.clear()
	for c: Node in enemy_overlay.get_children():
		c.queue_free()


func _build_enemy_widgets() -> void:
	_clear_enemy_widgets()
	_rendered_boss_phase = -1
	if boss_bar_panel != null:
		boss_bar_panel.visible = false
	if boss_charge_banner != null:
		boss_charge_banner.visible = false
	var shield_tex: Texture2D = load("res://assets/icons/shield.png") as Texture2D

	for en: CombatantNode in _enemies:
		if en.is_boss:
			_setup_boss_bar(en)
			continue
		var panel: PanelContainer = PanelContainer.new()
		panel.custom_minimum_size = Vector2(168, 56)
		var vb: VBoxContainer = VBoxContainer.new()
		vb.add_theme_constant_override("separation", 2)

		var name_lbl: Label = Label.new()
		name_lbl.text = en.combatant_name
		name_lbl.add_theme_font_size_override("font_size", 12)
		vb.add_child(name_lbl)

		var hp_bar: ProgressBar = ProgressBar.new()
		hp_bar.max_value = en.max_hp
		hp_bar.value = en.current_hp
		hp_bar.show_percentage = false
		hp_bar.custom_minimum_size = Vector2(150, 8)
		hp_bar.add_theme_stylebox_override("fill", _make_fill_box(Color("#d94848")))
		vb.add_child(hp_bar)

		var info_row: HBoxContainer = HBoxContainer.new()
		info_row.add_theme_constant_override("separation", 4)
		var s_icon: TextureRect = TextureRect.new()
		s_icon.texture = shield_tex
		s_icon.custom_minimum_size = Vector2(16, 16)
		s_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		info_row.add_child(s_icon)

		var s_lbl: Label = Label.new()
		s_lbl.text = str(en.shields)
		s_lbl.add_theme_font_size_override("font_size", 13)
		info_row.add_child(s_lbl)

		var brk_lbl: Label = Label.new()
		brk_lbl.text = " BREAK!"
		brk_lbl.add_theme_color_override("font_color", Color("#ffdf5a"))
		brk_lbl.add_theme_font_size_override("font_size", 12)
		brk_lbl.visible = false
		info_row.add_child(brk_lbl)

		var spacer: Control = Control.new()
		spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		info_row.add_child(spacer)

		if en.enemy_data != null:
			for w_elem: EquipmentData.Element in en.enemy_data.weaknesses:
				var w_icon: TextureRect = TextureRect.new()
				w_icon.texture = load(EquipmentData.element_icon_path(w_elem)) as Texture2D
				w_icon.custom_minimum_size = Vector2(16, 16)
				w_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
				info_row.add_child(w_icon)

		vb.add_child(info_row)
		panel.add_child(vb)
		enemy_overlay.add_child(panel)

		_enemy_widgets[en] = {
			"panel": panel,
			"hp": hp_bar,
			"shields": s_lbl,
			"break_lbl": brk_lbl,
		}


func _update_enemy_widgets() -> void:
	if _camera == null:
		return
	for en: CombatantNode in _enemies:
		if en.is_boss:
			_update_boss_bar(en)
			continue
		if not _enemy_widgets.has(en):
			continue
		var refs: Dictionary = _enemy_widgets[en] as Dictionary
		var panel: PanelContainer = refs["panel"] as PanelContainer
		if en.is_dead or _camera.is_position_behind(en.get_head_world_pos()):
			panel.visible = false
			continue
		panel.visible = true
		var sp: Vector2 = _camera.unproject_position(en.get_head_world_pos())
		panel.position = sp - Vector2(panel.size.x * 0.5, panel.size.y + 8.0)
		(refs["hp"] as ProgressBar).value = en.current_hp
		(refs["shields"] as Label).text = str(en.shields)
		(refs["break_lbl"] as Label).visible = en.is_broken


func _setup_boss_bar(boss: CombatantNode) -> void:
	if boss_bar_panel == null:
		return
	boss_bar_panel.visible = true
	if boss_name_label != null:
		var title: String = boss.enemy_data.boss_title if boss.enemy_data != null else ""
		boss_name_label.text = "%s — %s" % [boss.combatant_name, title] if not title.is_empty() else boss.combatant_name
	if boss_hp_bar != null:
		boss_hp_bar.max_value = boss.max_hp
		boss_hp_bar.value = boss.current_hp
	_rebuild_boss_weaknesses(boss)


func _rebuild_boss_weaknesses(boss: CombatantNode) -> void:
	_rendered_boss_phase = boss.boss_phase
	if boss_weakness_box == null:
		return
	for c: Node in boss_weakness_box.get_children():
		c.queue_free()
	for w_elem: EquipmentData.Element in boss.active_weaknesses:
		var w_icon: TextureRect = TextureRect.new()
		w_icon.texture = load(EquipmentData.element_icon_path(w_elem)) as Texture2D
		w_icon.custom_minimum_size = Vector2(18, 18)
		w_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		boss_weakness_box.add_child(w_icon)


func _update_boss_bar(boss: CombatantNode) -> void:
	if boss_bar_panel == null:
		return
	boss_bar_panel.visible = not boss.is_dead
	if boss_hp_bar != null:
		boss_hp_bar.value = boss.current_hp
	if boss_shields_label != null:
		boss_shields_label.text = str(boss.shields)
	if boss_break_label != null:
		boss_break_label.visible = boss.is_broken
	if boss_phase_badge != null:
		boss_phase_badge.text = "FASE %d" % boss.boss_phase
		boss_phase_badge.add_theme_color_override("font_color", Color("#ff483a") if boss.boss_phase >= 2 else Color("#6ec8ff"))
	if boss.boss_phase != _rendered_boss_phase:
		_rebuild_boss_weaknesses(boss)
	if boss_charge_banner != null:
		boss_charge_banner.visible = boss.is_charging_ultimate and not boss.is_dead
		if boss_charge_banner.visible:
			var ch_lbl: Label = boss_charge_banner.get_node_or_null("ChargeLabel") as Label
			if ch_lbl != null and boss.enemy_data != null and not boss.enemy_data.ultimate_charge_text.is_empty():
				ch_lbl.text = boss.enemy_data.ultimate_charge_text
			var p: float = 0.72 + 0.28 * sin(_limit_pulse_time * 1.4)
			boss_charge_banner.modulate = Color(1.0, p, p, 1.0)


func show_phase_banner(msg: String, col: Color = Color("#ff5a3a")) -> void:
	if phase_banner == null or phase_text_label == null:
		return
	phase_text_label.text = msg
	phase_text_label.add_theme_color_override("font_color", col)
	phase_banner.modulate.a = 1.0
	phase_banner.visible = true
	var tw: Tween = create_tween()
	tw.tween_interval(1.8)
	tw.tween_property(phase_banner, "modulate:a", 0.0, 0.45)
	await tw.finished
	if is_instance_valid(phase_banner):
		phase_banner.visible = false


func _make_fill_box(col: Color) -> StyleBoxFlat:
	var sb: StyleBoxFlat = StyleBoxFlat.new()
	sb.bg_color = col
	sb.set_corner_radius_all(1)
	return sb
