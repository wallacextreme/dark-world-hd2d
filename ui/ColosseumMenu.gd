class_name ColosseumMenu
extends Control

signal match_confirmed(tier_data: Dictionary)

@onready var header_rank_label: Label = $MainPanel/Margin/RootVBox/HeaderRow/RankLabel
@onready var matches_box: VBoxContainer = $MainPanel/Margin/RootVBox/Columns/LeftPanel/LeftMargin/LeftVBox/MatchesScroll/MatchesList
@onready var poster_boss_name: Label = $MainPanel/Margin/RootVBox/Columns/PosterPanel/PosterMargin/PosterVBox/BossNameLabel
@onready var poster_boss_title: Label = $MainPanel/Margin/RootVBox/Columns/PosterPanel/PosterMargin/PosterVBox/BossTitleLabel
@onready var poster_strength: Label = $MainPanel/Margin/RootVBox/Columns/PosterPanel/PosterMargin/PosterVBox/StrengthLabel
@onready var poster_portrait: TextureRect = $MainPanel/Margin/RootVBox/Columns/PosterPanel/PosterMargin/PosterVBox/PortraitCenter/PortraitRect
@onready var poster_weak_box: HBoxContainer = $MainPanel/Margin/RootVBox/Columns/PosterPanel/PosterMargin/PosterVBox/WeakRow/WeakIcons
@onready var poster_shields_lbl: Label = $MainPanel/Margin/RootVBox/Columns/PosterPanel/PosterMargin/PosterVBox/WeakRow/ShieldsLabel
@onready var poster_desc: RichTextLabel = $MainPanel/Margin/RootVBox/Columns/PosterPanel/PosterMargin/PosterVBox/DescLabel
@onready var poster_rewards: RichTextLabel = $MainPanel/Margin/RootVBox/Columns/PosterPanel/PosterMargin/PosterVBox/RewardsLabel
@onready var btn_close: Button = $MainPanel/Margin/RootVBox/FooterRow/BtnClose

@onready var confirm_modal: Control = $ConfirmModal
@onready var confirm_text: Label = $ConfirmModal/CenterPanel/Margin/VBox/ConfirmText
@onready var btn_yes: Button = $ConfirmModal/CenterPanel/Margin/VBox/BtnRow/BtnYes
@onready var btn_no: Button = $ConfirmModal/CenterPanel/Margin/VBox/BtnRow/BtnNo

var _tiers: Array[Dictionary] = []
var _buttons: Array[Button] = []
var _selected_idx: int = 0


func _ready() -> void:
	visible = false
	if confirm_modal != null:
		confirm_modal.visible = false
	if btn_close != null:
		btn_close.pressed.connect(close_menu)
		btn_close.mouse_entered.connect(func() -> void:
			btn_close.grab_focus()
		)
	if btn_yes != null:
		btn_yes.pressed.connect(_on_confirm_yes)
		btn_yes.mouse_entered.connect(func() -> void:
			btn_yes.grab_focus()
		)
	if btn_no != null:
		btn_no.pressed.connect(_on_confirm_no)
		btn_no.mouse_entered.connect(func() -> void:
			btn_no.grab_focus()
		)


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		return
	if event.is_action_pressed("ui_cancel"):
		if confirm_modal != null and confirm_modal.visible:
			_on_confirm_no()
		else:
			close_menu()
		get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	if visible and event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_RIGHT:
			if confirm_modal != null and confirm_modal.visible:
				_on_confirm_no()
			else:
				close_menu()
			get_viewport().set_input_as_handled()


func open_menu() -> void:
	GameManager.set_state(GameManager.GameState.MENU)
	AudioManager.play_sfx("ui_confirm")
	if confirm_modal != null:
		confirm_modal.visible = false
	_tiers = ArenaRegistry.get_tiers()
	_rebuild_list()
	visible = true
	_selected_idx = 0
	for i: int in range(_tiers.size()):
		var t: Dictionary = _tiers[i]
		var unlocked: bool = GameManager.is_arena_tier_unlocked(str(t["tier_id"]), str(t["previous_tier_id"]))
		var cleared: bool = GameManager.is_arena_tier_cleared(str(t["tier_id"]))
		if unlocked and not cleared:
			_selected_idx = i
			break
	_refresh_poster()
	await get_tree().process_frame
	if _selected_idx < _buttons.size() and is_instance_valid(_buttons[_selected_idx]):
		_buttons[_selected_idx].grab_focus()


func close_menu() -> void:
	if not visible:
		return
	if confirm_modal != null:
		confirm_modal.visible = false
	AudioManager.play_sfx("ui_cancel")
	visible = false
	GameManager.set_state(GameManager.GameState.EXPLORATION)


func _rebuild_list() -> void:
	_buttons.clear()
	if matches_box == null:
		return
	for c: Node in matches_box.get_children():
		c.queue_free()

	GameManager.update_arena_rank()
	if header_rank_label != null:
		header_rank_label.text = "Rank: %s  |  Chefes: %d / %d" % [
			GameManager.arena_rank_title,
			GameManager.get_arena_cleared_count(),
			_tiers.size(),
		]

	for i: int in range(_tiers.size()):
		var t: Dictionary = _tiers[i]
		var tid: String = str(t["tier_id"])
		var prev_id: String = str(t["previous_tier_id"])
		var unlocked: bool = GameManager.is_arena_tier_unlocked(tid, prev_id)
		var cleared: bool = GameManager.is_arena_tier_cleared(tid)

		var btn: Button = Button.new()
		btn.custom_minimum_size = Vector2(360, 50)
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		if unlocked:
			var check: String = "   ✓" if cleared else ""
			btn.text = "⚔  #%d  %s%s" % [int(t["order"]), str(t["boss_name"]), check]
			btn.add_theme_color_override("font_color", Color("#6ae4ff") if cleared else Color("#f2efe6"))
			btn.disabled = false
		else:
			btn.text = "🔒 #%d  [Bloqueado — Vença o anterior]" % int(t["order"])
			btn.add_theme_color_override("font_color", Color("#808694"))
			btn.disabled = true

		var idx_copy: int = i
		btn.focus_entered.connect(func() -> void:
			_selected_idx = idx_copy
			_refresh_poster()
		)
		btn.mouse_entered.connect(func() -> void:
			if not btn.disabled:
				btn.grab_focus()
			_selected_idx = idx_copy
			_refresh_poster()
		)
		btn.pressed.connect(func() -> void:
			_selected_idx = idx_copy
			_refresh_poster()
			_prompt_confirm()
		)
		matches_box.add_child(btn)
		_buttons.append(btn)


func _refresh_poster() -> void:
	if _tiers.is_empty():
		return
	_selected_idx = clampi(_selected_idx, 0, _tiers.size() - 1)
	var t: Dictionary = _tiers[_selected_idx]
	var tid: String = str(t["tier_id"])
	var cleared: bool = GameManager.is_arena_tier_cleared(tid)
	var rating: int = clampi(int(t["strength_rating"]), 1, 10)
	var diamonds: String = "◆".repeat(rating) + "◇".repeat(10 - rating)

	if poster_boss_name != null:
		poster_boss_name.text = str(t["boss_name"]).to_upper()
	if poster_boss_title != null:
		poster_boss_title.text = str(t["boss_title"])
	if poster_strength != null:
		poster_strength.text = "Força: %s (%d/10)" % [diamonds, rating]
	if poster_portrait != null:
		var ppath: String = str(t.get("poster_path", ""))
		poster_portrait.texture = load(ppath) as Texture2D if ResourceLoader.exists(ppath) else null

	var boss_res_path: String = str((t["enemy_paths"] as Array)[0])
	var enemy_res: EnemyData = load(boss_res_path) as EnemyData if ResourceLoader.exists(boss_res_path) else null
	if poster_shields_lbl != null:
		var sh_val: int = enemy_res.max_shields if enemy_res != null else 6
		poster_shields_lbl.text = "Escudos: %d   |   Fraquezas:" % sh_val

	if poster_weak_box != null:
		for c: Node in poster_weak_box.get_children():
			c.queue_free()
		if cleared and enemy_res != null:
			for w: EquipmentData.Element in enemy_res.weaknesses:
				var ic: TextureRect = TextureRect.new()
				ic.texture = load(EquipmentData.element_icon_path(w)) as Texture2D
				ic.custom_minimum_size = Vector2(20, 20)
				ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
				poster_weak_box.add_child(ic)
		else:
			var unk: Label = Label.new()
			unk.text = " ?  ?"
			unk.add_theme_color_override("font_color", Color("#5c3a1e"))
			unk.add_theme_font_size_override("font_size", 16)
			poster_weak_box.add_child(unk)

	if poster_desc != null:
		poster_desc.text = str(t["desc"])
	if poster_rewards != null:
		var claimed: bool = bool(GameManager.arena_claimed_rewards.get(tid, false))
		var first_tag: String = "[color=#226b5c][Coletado ✓][/color]" if claimed else "[color=#8a221c][1ª Vitória][/color]"
		poster_rewards.text = (
			"[b]RECOMPENSAS[/b]\n"
			+ "%s %s\n" % [first_tag, str(t["reward_label"])]
			+ "Vitória: +%d EXP  |  +%d G  (Revanche: +%d EXP / +%d G)" % [
				int(t["first_exp"]), int(t["first_gold"]), int(t["rematch_exp"]), int(t["rematch_gold"])
			]
		)


func _prompt_confirm() -> void:
	var t: Dictionary = _tiers[_selected_idx]
	if not GameManager.is_arena_tier_unlocked(str(t["tier_id"]), str(t["previous_tier_id"])):
		return
	AudioManager.play_sfx("ui_confirm")
	if confirm_text != null:
		confirm_text.text = "Iniciar combate contra %s?" % str(t["boss_name"])
	if confirm_modal != null:
		confirm_modal.visible = true
	if btn_yes != null:
		btn_yes.grab_focus()


func _on_confirm_yes() -> void:
	var t: Dictionary = _tiers[_selected_idx]
	if confirm_modal != null:
		confirm_modal.visible = false
	visible = false
	match_confirmed.emit(t)


func _on_confirm_no() -> void:
	if confirm_modal != null:
		confirm_modal.visible = false
	AudioManager.play_sfx("ui_cancel")
	if _selected_idx < _buttons.size() and is_instance_valid(_buttons[_selected_idx]):
		_buttons[_selected_idx].grab_focus()
