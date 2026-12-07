class_name BattleHUD
extends Control

signal command_selected(action_type: String, skill_id: String, target: CombatantNode)
signal retry_requested
signal lobby_requested

enum MenuState { NONE, MAIN, MAGIC, TARGET }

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
@onready var submenu_scroll: ScrollContainer = get_node_or_null("SubmenuPanel/Margin/VBox/SubmenuScroll") as ScrollContainer
@onready var submenu_buttons: VBoxContainer = _resolve_submenu_buttons()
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
var _menu_state: MenuState = MenuState.NONE
var _target_return_state: MenuState = MenuState.MAIN
var _last_main_button: Button = null
var _target_buttons_map: Dictionary = {}
var _hovered_combatant: CombatantNode = null

var _hero_card_refs: Dictionary = {}
var _enemy_widgets: Dictionary = {}
var _limit_pulse_time: float = 0.0
var _rendered_boss_phase: int = -1

var is_in_submenu: bool = false

var _boost_row: HBoxContainer = null
var _btn_boost_minus: Button = null
var _btn_boost_plus: Button = null
var _boost_value_label: Label = null


func _resolve_submenu_buttons() -> VBoxContainer:
	var in_scroll: VBoxContainer = get_node_or_null("SubmenuPanel/Margin/VBox/SubmenuScroll/SubmenuButtons") as VBoxContainer
	if in_scroll != null:
		return in_scroll
	return get_node_or_null("SubmenuPanel/Margin/VBox/SubmenuButtons") as VBoxContainer


func _ready() -> void:
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	if defeat_panel != null:
		defeat_panel.visible = false
		defeat_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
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
		br_panel.offset_left = -528
	var footer_lbl: Label = get_node_or_null("FooterBar/FooterLabel") as Label
	if footer_lbl != null:
		footer_lbl.text = "[Mouse / Setas] Escolher  |  [Q/E] Boost BP  |  [Clique Esq. / Enter] Confirmar  |  [Dir. / Esc] Voltar"

	_build_boost_row()

	for b: Button in [btn_attack, btn_magic, btn_limit, btn_defend, btn_submenu_back, btn_retry, btn_lobby]:
		_wire_button_hover(b)

	btn_attack.pressed.connect(_on_attack_pressed)
	btn_magic.pressed.connect(_on_magic_pressed)
	btn_limit.pressed.connect(_on_limit_pressed)
	btn_defend.pressed.connect(_on_defend_pressed)
	btn_submenu_back.pressed.connect(_on_submenu_back)
	btn_retry.pressed.connect(func() -> void:
		AudioManager.play_sfx("ui_confirm")
		defeat_panel.visible = false
		defeat_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
		retry_requested.emit()
	)
	if btn_lobby != null:
		btn_lobby.pressed.connect(func() -> void:
			AudioManager.play_sfx("ui_confirm")
			defeat_panel.visible = false
			defeat_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
			lobby_requested.emit()
		)


func _wire_button_hover(btn: Button) -> void:
	if btn == null:
		return
	btn.mouse_entered.connect(func() -> void:
		if not btn.disabled and btn.visible:
			btn.grab_focus()
	)


func start_battle_ui(cam: Camera3D, heroes: Array[CombatantNode], enemies: Array[CombatantNode]) -> void:
	_camera = cam
	_heroes = heroes
	_enemies = enemies
	_active_hero = null
	_menu_state = MenuState.NONE
	_hovered_combatant = null
	_target_buttons_map.clear()
	is_in_submenu = false
	defeat_panel.visible = false
	defeat_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	command_panel.visible = false
	submenu_panel.visible = false
	_build_party_cards()
	_build_enemy_widgets()
	visible = true


func end_battle_ui() -> void:
	visible = false
	_menu_state = MenuState.NONE
	_hovered_combatant = null
	_target_buttons_map.clear()
	is_in_submenu = false
	command_panel.visible = false
	submenu_panel.visible = false
	defeat_panel.visible = false
	defeat_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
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
	_menu_state = MenuState.MAIN
	_hovered_combatant = null
	_target_buttons_map.clear()
	is_in_submenu = false
	submenu_panel.visible = false
	command_panel.visible = true
	active_hero_label.text = "%s — Turno" % hero.combatant_name

	_refresh_boost_row()
	btn_attack.disabled = false
	btn_magic.disabled = false
	btn_magic.text = "Habilidades" if (hero.hero_data != null and hero.hero_data.id == "wallace") else "Magia"
	btn_defend.disabled = false
	var limit_full: bool = hero.limit_gauge >= 100.0
	btn_limit.visible = limit_full
	btn_limit.disabled = not limit_full

	var main_btns: Array[Button] = [btn_attack, btn_magic]
	if btn_limit.visible:
		main_btns.append(btn_limit)
	main_btns.append(btn_defend)
	_wire_vertical_focus(main_btns)

	_last_main_button = btn_attack
	btn_attack.grab_focus()
	call_deferred("_focus_control_safe", btn_attack)


func _build_boost_row() -> void:
	var cmd_vbox: VBoxContainer = get_node_or_null("CommandPanel/Margin/VBox") as VBoxContainer
	if cmd_vbox == null or _boost_row != null:
		return
	_boost_row = HBoxContainer.new()
	_boost_row.name = "BoostRow"
	_boost_row.add_theme_constant_override("separation", 4)

	_btn_boost_minus = Button.new()
	_btn_boost_minus.name = "BtnBoostMinus"
	_btn_boost_minus.text = "- BP [Q]"
	_btn_boost_minus.custom_minimum_size = Vector2(64, 24)
	_btn_boost_minus.add_theme_font_size_override("font_size", 11)
	_wire_button_hover(_btn_boost_minus)
	_btn_boost_minus.pressed.connect(func() -> void: _adjust_active_hero_boost(-1))
	_boost_row.add_child(_btn_boost_minus)

	_boost_value_label = Label.new()
	_boost_value_label.name = "BoostValueLabel"
	_boost_value_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_boost_value_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_boost_value_label.add_theme_font_size_override("font_size", 12)
	_boost_value_label.add_theme_color_override("font_color", Color("#f5d061"))
	_boost_value_label.text = "BP 0/1"
	_boost_row.add_child(_boost_value_label)

	_btn_boost_plus = Button.new()
	_btn_boost_plus.name = "BtnBoostPlus"
	_btn_boost_plus.text = "+ BP [E]"
	_btn_boost_plus.custom_minimum_size = Vector2(64, 24)
	_btn_boost_plus.add_theme_font_size_override("font_size", 11)
	_wire_button_hover(_btn_boost_plus)
	_btn_boost_plus.pressed.connect(func() -> void: _adjust_active_hero_boost(1))
	_boost_row.add_child(_btn_boost_plus)

	cmd_vbox.add_child(_boost_row)
	cmd_vbox.move_child(_boost_row, 1)


func _adjust_active_hero_boost(delta: int) -> void:
	if _active_hero == null:
		return
	_active_hero.adjust_selected_boost(delta)
	_refresh_boost_row()


func _refresh_boost_row() -> void:
	if _active_hero == null:
		return
	var cur_b: int = _active_hero.selected_boost
	var max_avail: int = mini(3, _active_hero.boost_points)
	if _boost_value_label != null:
		_boost_value_label.text = "Boost %d (BP %d)" % [cur_b, _active_hero.boost_points]
		_boost_value_label.add_theme_color_override("font_color", Color("#ff9838") if cur_b >= 2 else (Color("#f5d061") if cur_b == 1 else Color("#f5f2e8")))
	if _btn_boost_minus != null:
		_btn_boost_minus.disabled = cur_b <= 0
	if _btn_boost_plus != null:
		_btn_boost_plus.disabled = cur_b >= max_avail
	var elem_name: String = EquipmentData.element_to_name(_active_hero.hero_data.get_attack_element())
	if cur_b > 0:
		btn_attack.text = "Atacar (%s) [x%d]" % [elem_name, 1 + cur_b]
	else:
		btn_attack.text = "Atacar (%s)" % elem_name


func _unhandled_input(event: InputEvent) -> void:
	if not visible or GameManager.current_state != GameManager.GameState.BATTLE or GameManager.popup_open:
		return
	if _active_hero == null or _menu_state != MenuState.MAIN:
		return
	if event.is_action_pressed("rotate_camera_left"):
		_adjust_active_hero_boost(-1)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("rotate_camera_right"):
		_adjust_active_hero_boost(1)
		get_viewport().set_input_as_handled()
	elif event is InputEventKey:
		var ek: InputEventKey = event as InputEventKey
		if ek.pressed and not ek.echo and ek.keycode == KEY_R:
			_adjust_active_hero_boost(1)
			get_viewport().set_input_as_handled()


func hide_command_menus() -> void:
	_active_hero = null
	_menu_state = MenuState.NONE
	_hovered_combatant = null
	_target_buttons_map.clear()
	is_in_submenu = false
	command_panel.visible = false
	submenu_panel.visible = false


func show_defeat_overlay(allow_lobby: bool = false) -> void:
	hide_command_menus()
	if btn_lobby != null:
		btn_lobby.visible = allow_lobby
	defeat_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	defeat_panel.visible = true
	btn_retry.grab_focus()


func _on_attack_pressed() -> void:
	if _active_hero == null:
		return
	AudioManager.play_sfx("ui_confirm")
	_last_main_button = btn_attack
	_target_return_state = MenuState.MAIN
	_pending_action = "attack"
	_pending_skill = ""
	_open_enemy_target_submenu("Escolher Alvo — Atacar")


func _on_magic_pressed() -> void:
	if _active_hero == null:
		return
	AudioManager.play_sfx("ui_confirm")
	_last_main_button = btn_magic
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
	_menu_state = MenuState.MAGIC
	_hovered_combatant = null
	_target_buttons_map.clear()
	is_in_submenu = true
	submenu_panel.visible = true
	submenu_title.text = ("Habilidades (%s — %d MP)" if (_active_hero.hero_data.id == "wallace") else "Magias (%s — %d MP)") % [_active_hero.combatant_name, _active_hero.current_mp]
	_clear_submenu_buttons()

	var hero_spells: Array[SpellData] = GameManager.get_hero_spells(_active_hero.hero_data)
	var focus_candidates: Array[Button] = []
	var first_enabled: Button = null

	for sp: SpellData in hero_spells:
		var btn: Button = Button.new()
		var scope_tag: String = " [Área]" if (sp.target_scope == SpellData.TargetScope.ALL_ENEMIES or sp.target_scope == SpellData.TargetScope.ALL_ALLIES) else ""
		var hit_tag: String = " [%dx]" % sp.hit_count if sp.hit_count > 1 else ""
		var cost_tag: String = ("%d%% HP" % int(round(sp.hp_cost_ratio * 100.0))) if sp.hp_cost_ratio > 0.0 else ("%d MP" % sp.mp_cost)
		var cd_rem: int = _active_hero.get_skill_cooldown(sp.id)
		var req_tag: String = ""
		if cd_rem > 0:
			req_tag = " [CD %dT]" % cd_rem
		elif sp.requires_berserker and not _active_hero.is_berserker_active:
			req_tag = " [Requer Berserker]"
		btn.text = "%s (%s)%s%s%s" % [sp.nome, cost_tag, scope_tag, hit_tag, req_tag]
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		if sp.category == SpellData.Category.DAMAGE:
			btn.icon = load(EquipmentData.element_icon_path(sp.element)) as Texture2D
		btn.disabled = (_active_hero.current_mp < sp.mp_cost) or (cd_rem > 0) or (sp.requires_berserker and not _active_hero.is_berserker_active)
		_wire_button_hover(btn)
		if not btn.disabled:
			focus_candidates.append(btn)
			if first_enabled == null:
				first_enabled = btn

		var sid: String = sp.id
		var is_self_only: bool = (sp.special_effect == "berserker_transform" or sp.special_effect == "war_cry_taunt")
		var needs_enemy_target: bool = (sp.category == SpellData.Category.DAMAGE and sp.target_scope == SpellData.TargetScope.SINGLE_ENEMY)
		var needs_ally_target: bool = (not is_self_only and sp.target_scope == SpellData.TargetScope.SINGLE_ALLY)
		var is_revive_spell: bool = (sp.category == SpellData.Category.REVIVE)
		var sname: String = sp.nome
		btn.pressed.connect(func() -> void:
			AudioManager.play_sfx("ui_confirm")
			_pending_action = "magic"
			_pending_skill = sid
			if needs_enemy_target:
				_target_return_state = MenuState.MAGIC
				_open_enemy_target_submenu("Alvo — %s" % sname)
			elif needs_ally_target or is_revive_spell:
				_target_return_state = MenuState.MAGIC
				_open_ally_target_submenu("Aliado — %s" % sname, is_revive_spell)
			else:
				var hero_ref: CombatantNode = _active_hero
				hide_command_menus()
				command_selected.emit("magic", sid, hero_ref)
		)
		submenu_buttons.add_child(btn)

	focus_candidates.append(btn_submenu_back)
	_wire_vertical_focus(focus_candidates)
	if submenu_scroll != null:
		submenu_scroll.scroll_vertical = 0

	await get_tree().process_frame
	if _menu_state != MenuState.MAGIC or not visible:
		return
	var target_focus: Button = first_enabled if first_enabled != null else btn_submenu_back
	if is_instance_valid(target_focus):
		target_focus.grab_focus()
		if submenu_scroll != null and target_focus != btn_submenu_back:
			submenu_scroll.ensure_control_visible(target_focus)


func _open_ally_target_submenu(title: String, allow_dead: bool = true) -> void:
	_menu_state = MenuState.TARGET
	_hovered_combatant = null
	_target_buttons_map.clear()
	is_in_submenu = true
	submenu_panel.visible = true
	submenu_title.text = "%s (Clique no Alvo)" % title
	_clear_submenu_buttons()

	var sorted_heroes: Array[CombatantNode] = []
	for h: CombatantNode in _heroes:
		if h.is_dead and allow_dead:
			sorted_heroes.append(h)
	for h: CombatantNode in _heroes:
		if not h.is_dead:
			sorted_heroes.append(h)

	var focus_candidates: Array[Button] = []
	var first_enabled: Button = null
	for h: CombatantNode in sorted_heroes:
		var btn: Button = Button.new()
		var status_tag: String = " [CAÍDO]" if h.is_dead else (" (%d/%d HP)" % [h.current_hp, h.max_hp])
		btn.text = "%s%s" % [h.combatant_name, status_tag]
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		btn.disabled = h.is_dead and not allow_dead
		var target_ref: CombatantNode = h
		if not btn.disabled:
			_target_buttons_map[target_ref] = btn
			focus_candidates.append(btn)
			if first_enabled == null:
				first_enabled = btn
		btn.mouse_entered.connect(func() -> void:
			if not btn.disabled:
				_hovered_combatant = target_ref
				btn.grab_focus()
		)
		btn.focus_entered.connect(func() -> void:
			_hovered_combatant = target_ref
		)
		btn.pressed.connect(func() -> void:
			_execute_target_selection(target_ref)
		)
		submenu_buttons.add_child(btn)

	focus_candidates.append(btn_submenu_back)
	_wire_vertical_focus(focus_candidates)
	if submenu_scroll != null:
		submenu_scroll.scroll_vertical = 0

	await get_tree().process_frame
	if _menu_state != MenuState.TARGET or not visible:
		return
	var target_focus: Button = first_enabled if first_enabled != null else btn_submenu_back
	if is_instance_valid(target_focus):
		target_focus.grab_focus()
		if submenu_scroll != null and target_focus != btn_submenu_back:
			submenu_scroll.ensure_control_visible(target_focus)


func _open_enemy_target_submenu(title: String) -> void:
	_menu_state = MenuState.TARGET
	_hovered_combatant = null
	_target_buttons_map.clear()
	is_in_submenu = true
	submenu_panel.visible = true
	submenu_title.text = "%s (Clique no Alvo)" % title
	_clear_submenu_buttons()

	var focus_candidates: Array[Button] = []
	var first_enabled: Button = null
	for en: CombatantNode in _enemies:
		if en.is_dead:
			continue
		var btn: Button = Button.new()
		var brk_txt: String = " [BREAK!]" if en.is_broken else (" [Escudos: %d]" % en.shields)
		btn.text = "%s (%d/%d)%s" % [en.combatant_name, en.current_hp, en.max_hp, brk_txt]
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var target_ref: CombatantNode = en
		_target_buttons_map[target_ref] = btn
		focus_candidates.append(btn)
		if first_enabled == null:
			first_enabled = btn
		btn.mouse_entered.connect(func() -> void:
			_hovered_combatant = target_ref
			btn.grab_focus()
		)
		btn.focus_entered.connect(func() -> void:
			_hovered_combatant = target_ref
		)
		btn.pressed.connect(func() -> void:
			_execute_target_selection(target_ref)
		)
		submenu_buttons.add_child(btn)

	focus_candidates.append(btn_submenu_back)
	_wire_vertical_focus(focus_candidates)
	if submenu_scroll != null:
		submenu_scroll.scroll_vertical = 0

	await get_tree().process_frame
	if _menu_state != MenuState.TARGET or not visible:
		return
	var target_focus: Button = first_enabled if first_enabled != null else btn_submenu_back
	if is_instance_valid(target_focus):
		target_focus.grab_focus()
		if submenu_scroll != null and target_focus != btn_submenu_back:
			submenu_scroll.ensure_control_visible(target_focus)


func _execute_target_selection(target_ref: CombatantNode) -> void:
	if target_ref == null or not _target_buttons_map.has(target_ref):
		return
	AudioManager.play_sfx("ui_confirm")
	var act: String = _pending_action
	var skl: String = _pending_skill
	hide_command_menus()
	command_selected.emit(act, skl, target_ref)


func _on_submenu_back() -> void:
	if not is_in_submenu:
		return
	AudioManager.play_sfx("ui_cancel")
	_hovered_combatant = null
	_target_buttons_map.clear()
	if _menu_state == MenuState.TARGET and _target_return_state == MenuState.MAGIC:
		_open_magic_submenu()
		return
	_menu_state = MenuState.MAIN
	is_in_submenu = false
	submenu_panel.visible = false
	if command_panel.visible:
		var back_btn: Button = _last_main_button if (_last_main_button != null and not _last_main_button.disabled and _last_main_button.visible) else btn_attack
		call_deferred("_focus_control_safe", back_btn)


func _input(event: InputEvent) -> void:
	if not visible or GameManager.current_state != GameManager.GameState.BATTLE or GameManager.popup_open:
		return
	if is_in_submenu:
		var is_right_cancel: bool = (event is InputEventMouseButton and (event as InputEventMouseButton).pressed and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_RIGHT)
		if event.is_action_pressed("ui_cancel") or is_right_cancel:
			_on_submenu_back()
			get_viewport().set_input_as_handled()
			return

	if _menu_state == MenuState.TARGET:
		if event is InputEventMouseMotion:
			var mpos: Vector2 = (event as InputEventMouseMotion).position
			if not _is_point_over_menu_panels(mpos):
				var hit: CombatantNode = _find_combatant_at_screen_pos(mpos)
				if hit != _hovered_combatant:
					_hovered_combatant = hit
					if hit != null and _target_buttons_map.has(hit):
						var tb: Button = _target_buttons_map[hit] as Button
						if is_instance_valid(tb) and not tb.disabled:
							tb.grab_focus()
		elif event is InputEventMouseButton:
			var mb: InputEventMouseButton = event as InputEventMouseButton
			if mb.pressed and mb.button_index == MOUSE_BUTTON_LEFT and not _is_point_over_menu_panels(mb.position):
				var hit_click: CombatantNode = _find_combatant_at_screen_pos(mb.position)
				if hit_click != null:
					_execute_target_selection(hit_click)
					get_viewport().set_input_as_handled()


func _is_point_over_menu_panels(pos: Vector2) -> bool:
	if command_panel != null and command_panel.visible and command_panel.get_global_rect().has_point(pos):
		return true
	if submenu_panel != null and submenu_panel.visible and submenu_panel.get_global_rect().has_point(pos):
		return true
	return false


func _find_combatant_at_screen_pos(pos: Vector2) -> CombatantNode:
	if _camera == null:
		return null
	# Priority 1: Enemy floating nameplate card
	for c_var: Variant in _target_buttons_map.keys():
		var c: CombatantNode = c_var as CombatantNode
		if c != null and not c.is_hero and _enemy_widgets.has(c):
			var wpanel: PanelContainer = (_enemy_widgets[c] as Dictionary).get("panel") as PanelContainer
			if wpanel != null and wpanel.visible and wpanel.get_global_rect().has_point(pos):
				return c
	# Priority 2: Projected 3D sprite bounding rectangle
	var best: CombatantNode = null
	var best_dist: float = INF
	for c_var: Variant in _target_buttons_map.keys():
		var c: CombatantNode = c_var as CombatantNode
		if c == null or not is_instance_valid(c):
			continue
		var rect: Rect2 = get_combatant_screen_rect(c)
		if rect.has_point(pos):
			var d: float = rect.get_center().distance_squared_to(pos)
			if d < best_dist:
				best_dist = d
				best = c
	return best


func get_combatant_screen_rect(c: CombatantNode) -> Rect2:
	if _camera == null or c == null or not is_instance_valid(c):
		return Rect2()
	var feet_w: Vector3 = c.global_position
	var top_w: Vector3 = c.global_position + Vector3(0.0, c._quad_height, 0.0)
	if _camera.is_position_behind(feet_w) and _camera.is_position_behind(top_w):
		return Rect2()
	var feet_sp: Vector2 = _camera.unproject_position(feet_w)
	var top_sp: Vector2 = _camera.unproject_position(top_w)
	var h_px: float = clampf(absf(feet_sp.y - top_sp.y), 52.0, 320.0)
	var w_px: float = h_px * (1.15 if c.is_boss else 0.90)
	var cx: float = (feet_sp.x + top_sp.x) * 0.5
	var top_y: float = minf(top_sp.y, feet_sp.y) - 10.0
	return Rect2(cx - w_px * 0.5, top_y, w_px, h_px + 20.0)


func get_combatant_screen_center(c: CombatantNode) -> Vector2:
	return get_combatant_screen_rect(c).get_center()


func _wire_vertical_focus(btns: Array[Button]) -> void:
	if btns.is_empty():
		return
	for i: int in range(btns.size()):
		var cur: Button = btns[i]
		var prev_b: Button = btns[(i - 1 + btns.size()) % btns.size()]
		var next_b: Button = btns[(i + 1) % btns.size()]
		cur.focus_neighbor_top = cur.get_path_to(prev_b)
		cur.focus_neighbor_bottom = cur.get_path_to(next_b)


func _focus_control_safe(ctrl: Control) -> void:
	if is_instance_valid(ctrl) and ctrl.is_visible_in_tree():
		ctrl.grab_focus()


func _clear_submenu_buttons() -> void:
	if submenu_buttons == null:
		return
	for c: Node in submenu_buttons.get_children():
		c.queue_free()


func _build_party_cards() -> void:
	_hero_card_refs.clear()
	for c: Node in party_cards_box.get_children():
		c.queue_free()

	for h: CombatantNode in _heroes:
		var card: PanelContainer = PanelContainer.new()
		card.custom_minimum_size = Vector2(468, 36)
		var card_sb: StyleBoxFlat = StyleBoxFlat.new()
		card_sb.bg_color = Color(0.07, 0.09, 0.14, 0.88)
		card_sb.border_color = Color(0.56, 0.51, 0.42, 0.50)
		card_sb.set_border_width_all(1)
		card_sb.set_corner_radius_all(2)
		card_sb.content_margin_left = 6
		card_sb.content_margin_right = 6
		card_sb.content_margin_top = 3
		card_sb.content_margin_bottom = 3
		card.add_theme_stylebox_override("panel", card_sb)
		var row_hb: HBoxContainer = HBoxContainer.new()
		row_hb.add_theme_constant_override("separation", 6)

		var port_rect: TextureRect = TextureRect.new()
		port_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		port_rect.custom_minimum_size = Vector2(32, 32)
		port_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		port_rect.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		var hid: String = h.hero_data.id if h.hero_data != null else "vael"
		var h_path: String = "res://assets/ui/portraits/hud_%s.png" % hid
		var p_path: String = h_path if ResourceLoader.exists(h_path) else ("res://assets/ui/portraits/portrait_%s.png" % hid)
		if ResourceLoader.exists(p_path):
			port_rect.texture = load(p_path) as Texture2D
		row_hb.add_child(port_rect)

		var vb: VBoxContainer = VBoxContainer.new()
		vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		vb.add_theme_constant_override("separation", 2)

		var top: HBoxContainer = HBoxContainer.new()
		var name_lbl: Label = Label.new()
		name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		name_lbl.add_theme_font_size_override("font_size", 12)
		var stats_lbl: Label = Label.new()
		stats_lbl.add_theme_font_size_override("font_size", 11)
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
		atb_bar.custom_minimum_size = Vector2(150, 7)
		atb_bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		atb_bar.add_theme_stylebox_override("fill", _make_fill_box(Color("#4fb6e8")))

		var lim_bar: ProgressBar = ProgressBar.new()
		lim_bar.max_value = 100.0
		lim_bar.show_percentage = false
		lim_bar.custom_minimum_size = Vector2(120, 7)
		lim_bar.add_theme_stylebox_override("fill", _make_fill_box(Color("#f2c94c")))

		bars.add_child(atb_bar)
		bars.add_child(lim_bar)
		vb.add_child(top)
		vb.add_child(bars)
		row_hb.add_child(vb)
		card.add_child(row_hb)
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
		var status_str: String = ""
		if h.is_berserker_active:
			status_str += " [BERSERK x%d +%d%% %dT]" % [h.berserker_stacks, h.berserker_stacks * 10, h.berserker_turns]
		if h.fury_shield_hp > 0:
			status_str += " [ESC %d]" % h.fury_shield_hp
		if h.taunt_turns > 0:
			status_str += " [PROV]"
		if h.def_buff_turns > 0:
			status_str += " [DEF+]"
		if h.atk_buff_turns > 0:
			status_str += " [ATK+]"
		if h.status_burn_turns > 0:
			status_str += " [QUEIM]"
		if h.status_poison_turns > 0:
			status_str += " [VEN]"
		if h.status_regen_turns > 0:
			status_str += " [REG]"
		name_lbl.text = "%s (%s)%s%s" % [h.combatant_name, lv_str, dead_str, status_str]
		var bp_str: String = _format_bp_pips(h.boost_points)
		stats_lbl.text = "HP %d/%d  MP %d/%d  BP %s" % [h.current_hp, h.max_hp, h.current_mp, h.max_mp, bp_str]
		atb_bar.value = h.atb
		lim_bar.value = h.limit_gauge
		if h.is_dead:
			name_lbl.add_theme_color_override("font_color", Color(0.55, 0.45, 0.45))
		elif h.limit_gauge >= 100.0:
			var pulse: float = 0.7 + 0.3 * sin(_limit_pulse_time)
			name_lbl.add_theme_color_override("font_color", Color(1.0, 0.86 * pulse, 0.28))
		elif h.is_berserker_active:
			name_lbl.add_theme_color_override("font_color", Color("#ff5a38"))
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
		panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var vb: VBoxContainer = VBoxContainer.new()
		vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		vb.add_theme_constant_override("separation", 2)

		var name_lbl: Label = Label.new()
		name_lbl.text = en.combatant_name
		name_lbl.add_theme_font_size_override("font_size", 12)
		vb.add_child(name_lbl)

		var hp_bar: ProgressBar = ProgressBar.new()
		hp_bar.max_value = en.max_hp
		hp_bar.value = en.current_hp
		hp_bar.show_percentage = false
		hp_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		hp_bar.custom_minimum_size = Vector2(150, 8)
		hp_bar.add_theme_stylebox_override("fill", _make_fill_box(Color("#d94848")))
		vb.add_child(hp_bar)

		var info_row: HBoxContainer = HBoxContainer.new()
		info_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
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

		var status_lbl: Label = Label.new()
		status_lbl.text = ""
		status_lbl.visible = false
		status_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		status_lbl.add_theme_font_size_override("font_size", 10)
		status_lbl.add_theme_color_override("font_color", Color("#f5d061"))
		vb.add_child(status_lbl)

		panel.add_child(vb)
		enemy_overlay.add_child(panel)

		_enemy_widgets[en] = {
			"panel": panel,
			"hp": hp_bar,
			"shields": s_lbl,
			"break_lbl": brk_lbl,
			"status_lbl": status_lbl,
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
		var st_lbl: Label = refs.get("status_lbl") as Label
		if st_lbl != null:
			var tags: String = _collect_status_tags(en)
			st_lbl.text = tags
			st_lbl.visible = not tags.is_empty()
		if _menu_state == MenuState.TARGET and en == _hovered_combatant:
			panel.self_modulate = Color(1.35, 1.25, 0.85, 1.0)
		else:
			panel.self_modulate = Color.WHITE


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
	if boss_name_label != null:
		var b_title: String = boss.enemy_data.boss_title if boss.enemy_data != null else ""
		var base_bn: String = "%s — %s" % [boss.combatant_name, b_title] if not b_title.is_empty() else boss.combatant_name
		var b_tags: String = _collect_status_tags(boss)
		boss_name_label.text = "%s  %s" % [base_bn, b_tags] if not b_tags.is_empty() else base_bn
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


func _format_bp_pips(bp: int) -> String:
	var clamped: int = clampi(bp, 0, 5)
	var out: String = ""
	for i: int in range(5):
		out += "◆" if i < clamped else "○"
	return out


func _collect_status_tags(c: CombatantNode) -> String:
	var tags: PackedStringArray = PackedStringArray()
	if c.def_buff_turns > 0:
		tags.append("[DEF+]")
	if c.atk_buff_turns > 0:
		tags.append("[ATK+]")
	if c.def_debuff_turns > 0:
		tags.append("[DEF-]")
	if c.status_burn_turns > 0:
		tags.append("[QUEIM]")
	if c.status_poison_turns > 0:
		tags.append("[VEN]")
	if c.status_regen_turns > 0:
		tags.append("[REG]")
	return " ".join(tags)


func set_boost_selected_qa(boost_level: int) -> int:
	if _active_hero == null:
		return 0
	_active_hero.selected_boost = 0
	var applied: int = _active_hero.adjust_selected_boost(clampi(boost_level, 0, 3))
	_refresh_boost_row()
	return applied
