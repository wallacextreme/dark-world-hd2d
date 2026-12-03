class_name BestiaryMenu
extends Control

const COMBATANT_SCENE: PackedScene = preload("res://scenes/battle/CombatantNode.tscn")
const HD2D_THEME: Theme = preload("res://ui/hd2d_theme.tres")

const ANIM_STATES: Array[Dictionary] = [
	{"id": "idle", "label": "Idle"},
	{"id": "move", "label": "Move"},
	{"id": "windup", "label": "Windup"},
	{"id": "attack_phys", "label": "Atq Fís"},
	{"id": "attack_magic", "label": "Atq Mág"},
	{"id": "hit", "label": "Hit"},
	{"id": "death", "label": "Death"},
]

const FILTERS: Array[Dictionary] = [
	{"id": "ALL", "label": "Todos"},
	{"id": "CAMPAIGN", "label": "Campanha"},
	{"id": "COLOSSEUM", "label": "Coliseu"},
	{"id": "FOSSO", "label": "Fosso"},
	{"id": "TORRE", "label": "Torre"},
	{"id": "BOSSES", "label": "Chefes"},
	{"id": "HEROES", "label": "Heróis"},
]

const STUDIO_AURAS: Array[String] = [
	"NONE",
	"DEF_BUFF",
	"ATK_BUFF",
	"DEF_DEBUFF",
	"BURN",
	"POISON",
	"REGEN",
	"BOSS_OVERDRIVE",
]

const HERO_LAB_CATALOG: Array[Dictionary] = [
	{
		"id": "vael",
		"nome": "Vael",
		"role": "Cavaleiro Magitek",
		"latent_title": "Lâminas da Fenda Sombria",
		"latent_preset": "latent_vael",
		"accent_col": Color("#ff6a3a"),
		"desc": "Vanguardista de lâmina rúnica. Seu Poder Latente desfere 3 cortes cruzados que quebram 3 escudos ignorando fraqueza.",
		"signature_spells": [
			{"id": "corte_flamejante", "label": "Corte Flamejante (Fogo)", "vfx_preset": "spell_fire"},
			{"id": "escudo_runico", "label": "Escudo Rúnico (DEF+)", "vfx_preset": "spell_buff"},
		],
	},
	{
		"id": "lyra",
		"nome": "Lyra",
		"role": "Maga Rúnica",
		"latent_title": "Convergência Arcana",
		"latent_preset": "latent_lyra",
		"accent_col": Color("#5ad8ff"),
		"desc": "Conjuradora suprema dos elementos primordiais. Seu Poder Latente evoca pilares arcanos e restaura 25% do próprio MP.",
		"signature_spells": [
			{"id": "tempestade_arcana", "label": "Tempestade Arcana (Raio)", "vfx_preset": "spell_thunder"},
			{"id": "furia_glacial", "label": "Fúria Glacial (Gelo)", "vfx_preset": "spell_ice"},
			{"id": "meteoro_runico", "label": "Meteoro Rúnico (Fogo)", "vfx_preset": "spell_meteor"},
		],
	},
	{
		"id": "kael",
		"nome": "Kael",
		"role": "Patrulheiro das Sombras",
		"latent_title": "Instinto das Sombras",
		"latent_preset": "latent_kael",
		"accent_col": Color("#b868ff"),
		"desc": "Assassino ágil de golpes múltiplos. Seu Poder Latente executa 5 estocadas velozes e reduz a Defesa inimiga (-25%).",
		"signature_spells": [
			{"id": "chuva_adagas", "label": "Chuva de Adagas (5 hits)", "vfx_preset": "latent_kael"},
			{"id": "quebra_armadura", "label": "Quebra-Armadura (Gelo / DEF-)", "vfx_preset": "spell_ice"},
		],
	},
	{
		"id": "sera",
		"nome": "Sera",
		"role": "Paladina Solar",
		"latent_title": "Égide da Aurora Divina",
		"latent_preset": "latent_sera",
		"accent_col": Color("#ffd85a"),
		"desc": "Guardiã radiante da aurora. Cura todo o grupo, ressuscita aliados caídos, concede DEF+ e castiga inimigos com luz solar.",
		"signature_spells": [
			{"id": "julgamento_solar", "label": "Julgamento Solar (Raio)", "vfx_preset": "spell_thunder"},
			{"id": "ressurreicao", "label": "Ressurreição (Luz)", "vfx_preset": "spell_revive"},
			{"id": "cura_total", "label": "Cura Divina (Cura)", "vfx_preset": "spell_cure"},
		],
	},
]

var _from_pause: bool = false
var _studio_mode: bool = false
var _active_filter: String = "ALL"
var _selected_id: String = ""
var _current_state_name: String = "idle"
var _paused_frame: bool = false
var _manual_col: int = 0
var _boss_phase_preview: int = 1
var _zoom_close: bool = false
var _preview_busy: bool = false
var _preview_token: int = 0
var _studio_boost_level: int = 0
var _studio_aura_idx: int = 0
var _view_mode_3d: bool = false
var _glb_angle_mode: String = "auto"
var _emissive_highlight: bool = false

var _counter_label: Label = null
var _filter_buttons: Dictionary = {}
var _btn_studio: Button = null
var _btn_close: Button = null
var _enemy_list_box: VBoxContainer = null
var _enemy_buttons: Dictionary = {}

var _subviewport: SubViewport = null
var _stage_root: Node3D = null
var _vfx_stage: Node3D = null
var _studio_camera: Camera3D = null
var _rim_light: OmniLight3D = null
var _target_marker: MeshInstance3D = null
var _preview_node: CombatantNode = null
var _preview_glb_node: Node3D = null

var _stage_overlay_label: Label = null
var _pose_buttons: Dictionary = {}
var _btn_play_pause: Button = null
var _btn_prev_frame: Button = null
var _btn_next_frame: Button = null
var _frame_label: Label = null
var _btn_phase_toggle: Button = null
var _btn_zoom: Button = null
var _boost_buttons: Dictionary = {}
var _btn_test_break: Button = null
var _btn_cycle_aura: Button = null
var _btn_view_3d: Button = null
var _btn_emissive_toggle: Button = null
var _glb_angle_row: HBoxContainer = null
var _glb_angle_buttons: Dictionary = {}

var _detail_name: Label = null
var _detail_sub: Label = null
var _stats_grid: GridContainer = null
var _weakness_label: RichTextLabel = null
var _lore_label: RichTextLabel = null
var _attacks_box: VBoxContainer = null


func _ready() -> void:
	visible = false
	process_mode = Node.PROCESS_MODE_ALWAYS
	theme = HD2D_THEME
	_build_ui()
	_build_studio_3d()
	if EventBus != null and not EventBus.bestiary_updated.is_connected(_on_bestiary_updated):
		EventBus.bestiary_updated.connect(_on_bestiary_updated)


func _process(delta: float) -> void:
	if visible and _view_mode_3d and _glb_angle_mode == "auto" and _preview_glb_node != null and is_instance_valid(_preview_glb_node):
		_preview_glb_node.rotate_y(delta * 0.65)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_bestiary"):
		if visible:
			close_menu()
			get_viewport().set_input_as_handled()
		elif GameManager.can_open_menu() and not GameManager.title_preview_mode:
			open_menu(false)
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


func _build_ui() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)

	var backdrop: ColorRect = ColorRect.new()
	backdrop.name = "Backdrop"
	backdrop.set_anchors_preset(Control.PRESET_FULL_RECT)
	backdrop.mouse_filter = Control.MOUSE_FILTER_STOP
	backdrop.color = Color(0.02, 0.025, 0.045, 0.84)
	add_child(backdrop)

	var frame: PanelContainer = PanelContainer.new()
	frame.name = "MainFrame"
	frame.anchor_left = 0.025
	frame.anchor_top = 0.035
	frame.anchor_right = 0.975
	frame.anchor_bottom = 0.965
	frame.add_theme_stylebox_override("panel", _make_panel_style(Color("#090c14"), Color("#c8bfa8"), 2))
	add_child(frame)

	var margin: MarginContainer = MarginContainer.new()
	margin.add_theme_constant_override("margin_left", 14)
	margin.add_theme_constant_override("margin_right", 14)
	margin.add_theme_constant_override("margin_top", 12)
	margin.add_theme_constant_override("margin_bottom", 12)
	frame.add_child(margin)

	var root_vbox: VBoxContainer = VBoxContainer.new()
	root_vbox.add_theme_constant_override("separation", 10)
	margin.add_child(root_vbox)

	# Header bar
	var header: HBoxContainer = HBoxContainer.new()
	header.add_theme_constant_override("separation", 8)
	root_vbox.add_child(header)

	var title_box: VBoxContainer = VBoxContainer.new()
	title_box.add_theme_constant_override("separation", 2)
	header.add_child(title_box)

	var title_lbl: Label = Label.new()
	title_lbl.text = "BESTIÁRIO & ESTÚDIO HD-2D"
	title_lbl.add_theme_font_size_override("font_size", 20)
	title_lbl.add_theme_color_override("font_color", Color("#f5d061"))
	title_box.add_child(title_lbl)

	_counter_label = Label.new()
	_counter_label.text = "Descobertos: 0/45  •  Abates: 0"
	_counter_label.add_theme_font_size_override("font_size", 13)
	_counter_label.add_theme_color_override("font_color", Color("#f5f2e8"))
	title_box.add_child(_counter_label)

	var spacer: Control = Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(spacer)

	var filter_row: HBoxContainer = HBoxContainer.new()
	filter_row.add_theme_constant_override("separation", 4)
	header.add_child(filter_row)
	for f: Dictionary in FILTERS:
		var fid: String = String(f["id"])
		var fbtn: Button = Button.new()
		fbtn.text = String(f["label"])
		fbtn.custom_minimum_size = Vector2(74, 32)
		_wire_hover_focus(fbtn)
		fbtn.pressed.connect(func() -> void:
			_active_filter = fid
			if AudioManager != null:
				AudioManager.play_sfx("ui_move")
			_refresh_list()
		)
		filter_row.add_child(fbtn)
		_filter_buttons[fid] = fbtn

	_btn_studio = Button.new()
	_btn_studio.text = "Estúdio: OFF"
	_btn_studio.custom_minimum_size = Vector2(128, 32)
	_wire_hover_focus(_btn_studio)
	_btn_studio.pressed.connect(func() -> void:
		set_studio_mode(not _studio_mode)
		if AudioManager != null:
			AudioManager.play_sfx("ui_confirm")
	)
	header.add_child(_btn_studio)

	_btn_close = Button.new()
	_btn_close.text = "Fechar [Esc]"
	_btn_close.custom_minimum_size = Vector2(108, 32)
	_wire_hover_focus(_btn_close)
	_btn_close.pressed.connect(close_menu)
	header.add_child(_btn_close)

	var sep_top: HSeparator = HSeparator.new()
	root_vbox.add_child(sep_top)

	# 3-Column Content Body
	var body: HBoxContainer = HBoxContainer.new()
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 12)
	root_vbox.add_child(body)

	# Column 1: Enemy Roster
	var left_panel: PanelContainer = PanelContainer.new()
	left_panel.custom_minimum_size = Vector2(248, 0)
	left_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left_panel.add_theme_stylebox_override("panel", _make_panel_style(Color("#0d121d"), Color("#7c7566"), 1))
	body.add_child(left_panel)

	var left_mg: MarginContainer = MarginContainer.new()
	left_mg.add_theme_constant_override("margin_left", 6)
	left_mg.add_theme_constant_override("margin_right", 6)
	left_mg.add_theme_constant_override("margin_top", 6)
	left_mg.add_theme_constant_override("margin_bottom", 6)
	left_panel.add_child(left_mg)

	var left_scroll: ScrollContainer = ScrollContainer.new()
	left_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	left_mg.add_child(left_scroll)

	_enemy_list_box = VBoxContainer.new()
	_enemy_list_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_enemy_list_box.add_theme_constant_override("separation", 4)
	left_scroll.add_child(_enemy_list_box)

	# Column 2: Live 3D HD-2D Studio Stage & Transport Controls
	var center_vbox: VBoxContainer = VBoxContainer.new()
	center_vbox.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	center_vbox.size_flags_vertical = Control.SIZE_EXPAND_FILL
	center_vbox.add_theme_constant_override("separation", 8)
	body.add_child(center_vbox)

	var stage_panel: PanelContainer = PanelContainer.new()
	stage_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	stage_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	stage_panel.add_theme_stylebox_override("panel", _make_panel_style(Color("#070a12"), Color("#c8bfa8"), 1))
	center_vbox.add_child(stage_panel)

	var sv_holder: Control = Control.new()
	sv_holder.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sv_holder.size_flags_vertical = Control.SIZE_EXPAND_FILL
	stage_panel.add_child(sv_holder)

	var svc: SubViewportContainer = SubViewportContainer.new()
	svc.set_anchors_preset(Control.PRESET_FULL_RECT)
	svc.stretch = true
	sv_holder.add_child(svc)

	_subviewport = SubViewport.new()
	_subviewport.name = "BestiarySubViewport"
	_subviewport.own_world_3d = true
	_subviewport.transparent_bg = false
	_subviewport.msaa_3d = Viewport.MSAA_DISABLED
	_subviewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
	svc.add_child(_subviewport)

	_stage_overlay_label = Label.new()
	_stage_overlay_label.position = Vector2(12, 8)
	_stage_overlay_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stage_overlay_label.add_theme_font_size_override("font_size", 13)
	_stage_overlay_label.add_theme_color_override("font_color", Color("#f5d061"))
	sv_holder.add_child(_stage_overlay_label)

	# Pose Buttons Row
	var pose_row: HBoxContainer = HBoxContainer.new()
	pose_row.add_theme_constant_override("separation", 4)
	center_vbox.add_child(pose_row)
	for anim_item: Dictionary in ANIM_STATES:
		var aid: String = String(anim_item["id"])
		var pbtn: Button = Button.new()
		pbtn.text = String(anim_item["label"])
		pbtn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		pbtn.custom_minimum_size = Vector2(0, 32)
		_wire_hover_focus(pbtn)
		pbtn.pressed.connect(func() -> void:
			set_anim_state(aid)
			if AudioManager != null:
				AudioManager.play_sfx("ui_move")
		)
		pose_row.add_child(pbtn)
		_pose_buttons[aid] = pbtn

	# Transport / Frame / Phase / Zoom Row
	var transport_row: HBoxContainer = HBoxContainer.new()
	transport_row.add_theme_constant_override("separation", 6)
	center_vbox.add_child(transport_row)

	_btn_play_pause = Button.new()
	_btn_play_pause.text = "Pausar"
	_btn_play_pause.custom_minimum_size = Vector2(88, 32)
	_wire_hover_focus(_btn_play_pause)
	_btn_play_pause.pressed.connect(_toggle_pause_anim)
	transport_row.add_child(_btn_play_pause)

	_btn_prev_frame = Button.new()
	_btn_prev_frame.text = "◀ Quadro"
	_btn_prev_frame.custom_minimum_size = Vector2(88, 32)
	_wire_hover_focus(_btn_prev_frame)
	_btn_prev_frame.pressed.connect(func() -> void: step_manual_frame(-1))
	transport_row.add_child(_btn_prev_frame)

	_frame_label = Label.new()
	_frame_label.text = "Auto"
	_frame_label.custom_minimum_size = Vector2(56, 32)
	_frame_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_frame_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_frame_label.add_theme_color_override("font_color", Color("#f5f2e8"))
	transport_row.add_child(_frame_label)

	_btn_next_frame = Button.new()
	_btn_next_frame.text = "Quadro ▶"
	_btn_next_frame.custom_minimum_size = Vector2(88, 32)
	_wire_hover_focus(_btn_next_frame)
	_btn_next_frame.pressed.connect(func() -> void: step_manual_frame(1))
	transport_row.add_child(_btn_next_frame)

	_btn_phase_toggle = Button.new()
	_btn_phase_toggle.text = "Fase 1"
	_btn_phase_toggle.custom_minimum_size = Vector2(78, 32)
	_wire_hover_focus(_btn_phase_toggle)
	_btn_phase_toggle.pressed.connect(toggle_boss_phase)
	transport_row.add_child(_btn_phase_toggle)

	_btn_zoom = Button.new()
	_btn_zoom.text = "Zoom"
	_btn_zoom.custom_minimum_size = Vector2(74, 32)
	_wire_hover_focus(_btn_zoom)
	_btn_zoom.pressed.connect(_toggle_zoom)
	transport_row.add_child(_btn_zoom)

	# AAA VFX Lab Row (Boost 0..3, BREAK Shatter, Status Aura Cycle)
	var vfx_lab_row: HBoxContainer = HBoxContainer.new()
	vfx_lab_row.add_theme_constant_override("separation", 6)
	center_vbox.add_child(vfx_lab_row)

	var boost_lbl: Label = Label.new()
	boost_lbl.text = "Boost:"
	boost_lbl.custom_minimum_size = Vector2(48, 28)
	boost_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	boost_lbl.add_theme_font_size_override("font_size", 12)
	boost_lbl.add_theme_color_override("font_color", Color("#f5d061"))
	vfx_lab_row.add_child(boost_lbl)

	for b_lv: int in range(4):
		var lv_cap: int = b_lv
		var bbtn: Button = Button.new()
		bbtn.text = str(b_lv)
		bbtn.custom_minimum_size = Vector2(36, 28)
		_wire_hover_focus(bbtn)
		bbtn.pressed.connect(func() -> void:
			set_studio_boost(lv_cap)
			if AudioManager != null:
				AudioManager.play_sfx("ui_move")
		)
		vfx_lab_row.add_child(bbtn)
		_boost_buttons[b_lv] = bbtn

	var lab_spacer: Control = Control.new()
	lab_spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vfx_lab_row.add_child(lab_spacer)

	_btn_test_break = Button.new()
	_btn_test_break.text = "▶ BREAK Shatter"
	_btn_test_break.custom_minimum_size = Vector2(138, 28)
	_wire_hover_focus(_btn_test_break)
	_btn_test_break.pressed.connect(func() -> void: preview_break_shatter())
	vfx_lab_row.add_child(_btn_test_break)

	_btn_cycle_aura = Button.new()
	_btn_cycle_aura.text = "Aura: OFF"
	_btn_cycle_aura.custom_minimum_size = Vector2(150, 28)
	_wire_hover_focus(_btn_cycle_aura)
	_btn_cycle_aura.pressed.connect(func() -> void:
		cycle_studio_status_aura()
		if AudioManager != null:
			AudioManager.play_sfx("ui_move")
	)
	vfx_lab_row.add_child(_btn_cycle_aura)

	# Remaster 3D GLB & Emissive Inspection Row (default OFF)
	var remaster_row: HBoxContainer = HBoxContainer.new()
	remaster_row.add_theme_constant_override("separation", 6)
	center_vbox.add_child(remaster_row)

	_btn_view_3d = Button.new()
	_btn_view_3d.text = "Vista: Sprite HD-2D"
	_btn_view_3d.custom_minimum_size = Vector2(168, 28)
	_wire_hover_focus(_btn_view_3d)
	_btn_view_3d.pressed.connect(func() -> void:
		toggle_view_mode_3d()
		if AudioManager != null:
			AudioManager.play_sfx("ui_move")
	)
	remaster_row.add_child(_btn_view_3d)

	_btn_emissive_toggle = Button.new()
	_btn_emissive_toggle.text = "Emissivo: Normal"
	_btn_emissive_toggle.custom_minimum_size = Vector2(168, 28)
	_wire_hover_focus(_btn_emissive_toggle)
	_btn_emissive_toggle.pressed.connect(func() -> void:
		toggle_emissive_preview()
		if AudioManager != null:
			AudioManager.play_sfx("ui_move")
	)
	remaster_row.add_child(_btn_emissive_toggle)

	_glb_angle_row = HBoxContainer.new()
	_glb_angle_row.add_theme_constant_override("separation", 4)
	_glb_angle_row.visible = false
	center_vbox.add_child(_glb_angle_row)
	for ang_spec: Dictionary in [
		{"id": "auto", "label": "3D: Auto"},
		{"id": "front", "label": "Frente"},
		{"id": "back", "label": "Costas"},
		{"id": "left", "label": "Esq"},
		{"id": "right", "label": "Dir"},
	]:
		var aid: String = String(ang_spec["id"])
		var abtn: Button = Button.new()
		abtn.text = String(ang_spec["label"])
		abtn.custom_minimum_size = Vector2(64, 24)
		_wire_hover_focus(abtn)
		abtn.pressed.connect(func() -> void:
			set_view_3d_angle(aid)
			if AudioManager != null:
				AudioManager.play_sfx("ui_move")
		)
		_glb_angle_row.add_child(abtn)
		_glb_angle_buttons[aid] = abtn

	# Column 3: Detailed Dossier & Attacks
	var right_panel: PanelContainer = PanelContainer.new()
	right_panel.custom_minimum_size = Vector2(390, 0)
	right_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right_panel.add_theme_stylebox_override("panel", _make_panel_style(Color("#0d121d"), Color("#7c7566"), 1))
	body.add_child(right_panel)

	var right_mg: MarginContainer = MarginContainer.new()
	right_mg.add_theme_constant_override("margin_left", 10)
	right_mg.add_theme_constant_override("margin_right", 10)
	right_mg.add_theme_constant_override("margin_top", 10)
	right_mg.add_theme_constant_override("margin_bottom", 10)
	right_panel.add_child(right_mg)

	var right_scroll: ScrollContainer = ScrollContainer.new()
	right_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	right_mg.add_child(right_scroll)

	var detail_vbox: VBoxContainer = VBoxContainer.new()
	detail_vbox.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	detail_vbox.add_theme_constant_override("separation", 8)
	right_scroll.add_child(detail_vbox)

	_detail_name = Label.new()
	_detail_name.add_theme_font_size_override("font_size", 18)
	_detail_name.add_theme_color_override("font_color", Color("#f5d061"))
	_detail_name.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	detail_vbox.add_child(_detail_name)

	_detail_sub = Label.new()
	_detail_sub.add_theme_font_size_override("font_size", 13)
	_detail_sub.add_theme_color_override("font_color", Color("#d8d0be"))
	_detail_sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	detail_vbox.add_child(_detail_sub)

	_stats_grid = GridContainer.new()
	_stats_grid.columns = 3
	_stats_grid.add_theme_constant_override("h_separation", 8)
	_stats_grid.add_theme_constant_override("v_separation", 4)
	detail_vbox.add_child(_stats_grid)

	_weakness_label = RichTextLabel.new()
	_weakness_label.fit_content = true
	_weakness_label.bbcode_enabled = true
	_weakness_label.scroll_active = false
	_weakness_label.add_theme_font_size_override("normal_font_size", 13)
	detail_vbox.add_child(_weakness_label)

	var sep_lore: HSeparator = HSeparator.new()
	detail_vbox.add_child(sep_lore)

	_lore_label = RichTextLabel.new()
	_lore_label.fit_content = true
	_lore_label.bbcode_enabled = true
	_lore_label.scroll_active = false
	_lore_label.add_theme_font_size_override("normal_font_size", 13)
	_lore_label.add_theme_color_override("default_color", Color("#f5f2e8"))
	detail_vbox.add_child(_lore_label)

	var sep_atks: HSeparator = HSeparator.new()
	detail_vbox.add_child(sep_atks)

	var atks_hdr: Label = Label.new()
	atks_hdr.text = "ATAQUES & VFX AO VIVO"
	atks_hdr.add_theme_font_size_override("font_size", 14)
	atks_hdr.add_theme_color_override("font_color", Color("#f5d061"))
	detail_vbox.add_child(atks_hdr)

	_attacks_box = VBoxContainer.new()
	_attacks_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_attacks_box.add_theme_constant_override("separation", 6)
	detail_vbox.add_child(_attacks_box)


func _build_studio_3d() -> void:
	_stage_root = Node3D.new()
	_stage_root.name = "StudioStageRoot"
	_subviewport.add_child(_stage_root)

	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#080c16")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#8aa4d6")
	env.ambient_light_energy = 0.65
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.glow_enabled = true
	env.glow_intensity = 0.45
	env.glow_hdr_threshold = 1.22
	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = env
	_stage_root.add_child(we)

	var key_light: DirectionalLight3D = DirectionalLight3D.new()
	key_light.rotation_degrees = Vector3(-40.0, -28.0, 0.0)
	key_light.light_color = Color("#fff4df")
	key_light.light_energy = 1.35
	key_light.shadow_enabled = true
	key_light.shadow_bias = 0.05
	key_light.shadow_normal_bias = 0.45
	_stage_root.add_child(key_light)

	_rim_light = OmniLight3D.new()
	_rim_light.position = Vector3(-1.4, 2.2, -1.5)
	_rim_light.light_color = Color("#5ad8ff")
	_rim_light.light_energy = 2.8
	_rim_light.omni_range = 8.0
	_rim_light.shadow_enabled = false
	_stage_root.add_child(_rim_light)

	# Basalt studio plinth
	var floor_mesh: MeshInstance3D = MeshInstance3D.new()
	var cyl: CylinderMesh = CylinderMesh.new()
	cyl.top_radius = 2.65
	cyl.bottom_radius = 2.85
	cyl.height = 0.24
	cyl.radial_segments = 24
	floor_mesh.mesh = cyl
	floor_mesh.position = Vector3(0.15, -0.12, 0.0)
	var fmat: StandardMaterial3D = StandardMaterial3D.new()
	fmat.albedo_color = Color("#181e2c")
	fmat.roughness = 0.85
	floor_mesh.material_override = fmat
	_stage_root.add_child(floor_mesh)

	# VFX target impact marker on right side of pedestal
	_target_marker = MeshInstance3D.new()
	var ring_m: CylinderMesh = CylinderMesh.new()
	ring_m.top_radius = 0.36
	ring_m.bottom_radius = 0.36
	ring_m.height = 0.03
	ring_m.radial_segments = 20
	_target_marker.mesh = ring_m
	_target_marker.position = Vector3(1.15, 0.02, 0.0)
	var tmat: StandardMaterial3D = StandardMaterial3D.new()
	tmat.albedo_color = Color("#f5d061")
	tmat.emission_enabled = true
	tmat.emission = Color("#f5d061")
	tmat.emission_energy_multiplier = 1.4
	_target_marker.material_override = tmat
	_stage_root.add_child(_target_marker)

	_vfx_stage = Node3D.new()
	_vfx_stage.name = "StudioVFXStage"
	_stage_root.add_child(_vfx_stage)

	_studio_camera = Camera3D.new()
	_studio_camera.fov = 34.0
	_studio_camera.current = true
	_stage_root.add_child(_studio_camera)
	_frame_studio_camera(2.2)


func open_menu(from_pause: bool = false) -> void:
	_from_pause = from_pause
	_preview_token += 1
	_preview_busy = false
	_clear_vfx_stage()
	GameManager.set_state(GameManager.GameState.MENU)
	if AudioManager != null:
		AudioManager.play_sfx("ui_confirm")
	if _subviewport != null:
		_subviewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	visible = true
	_refresh_list()
	await get_tree().process_frame
	if not _selected_id.is_empty() and _enemy_buttons.has(_selected_id):
		(_enemy_buttons[_selected_id] as Button).grab_focus()
	elif _btn_close != null:
		_btn_close.grab_focus()


func close_menu() -> void:
	if not visible:
		return
	_preview_token += 1
	_preview_busy = false
	_studio_aura_idx = 0
	_studio_boost_level = 0
	_view_mode_3d = false
	_emissive_highlight = false
	Engine.time_scale = 1.0
	_clear_preview_glb()
	_clear_vfx_stage()
	_refresh_lab_buttons()
	if _subviewport != null:
		_subviewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
	if AudioManager != null:
		AudioManager.play_sfx("ui_cancel")
	visible = false
	if _from_pause:
		_from_pause = false
		EventBus.global_menu_closed.emit()
	elif GameManager.current_state == GameManager.GameState.MENU:
		GameManager.set_state(GameManager.GameState.EXPLORATION)


func set_studio_mode(enabled: bool) -> void:
	_studio_mode = enabled
	if _btn_studio != null:
		_btn_studio.text = "Estúdio: ON" if _studio_mode else "Estúdio: OFF"
		_btn_studio.add_theme_color_override("font_color", Color("#f5d061") if _studio_mode else Color("#f5f2e8"))
	_refresh_list()


func _on_bestiary_updated(enemy_id: String) -> void:
	if not visible:
		return
	_update_header_stats()
	if enemy_id == _selected_id:
		_rebuild_detail_and_stage()


func _update_header_stats() -> void:
	if BestiaryManager == null or _counter_label == null:
		return
	var st: Dictionary = BestiaryManager.get_completion_stats()
	var studio_tag: String = "  |  [MODO ESTÚDIO]" if _studio_mode else ""
	_counter_label.text = "Descobertos: %d/%d  •  Abates: %d%s" % [
		int(st.get("discovered", 0)),
		int(st.get("total", 45)),
		int(st.get("total_kills", 0)),
		studio_tag,
	]


func set_active_filter(fid: String) -> void:
	_active_filter = fid
	_preview_token += 1
	_preview_busy = false
	_clear_vfx_stage()
	_refresh_list()


func set_studio_boost(level: int) -> void:
	_studio_boost_level = clampi(level, 0, 3)
	if _preview_node != null and is_instance_valid(_preview_node):
		_preview_node.boost_points = 3
		_preview_node.set_boost_visual(_studio_boost_level)
	_refresh_lab_buttons()


func cycle_studio_status_aura() -> String:
	_studio_aura_idx = (_studio_aura_idx + 1) % STUDIO_AURAS.size()
	_apply_studio_aura()
	_refresh_lab_buttons()
	return STUDIO_AURAS[_studio_aura_idx]


func toggle_view_mode_3d() -> void:
	_view_mode_3d = not _view_mode_3d
	_refresh_lab_buttons()
	_rebuild_detail_and_stage()


func set_view_mode_3d(enabled: bool) -> void:
	if _view_mode_3d == enabled:
		return
	_view_mode_3d = enabled
	_refresh_lab_buttons()
	_rebuild_detail_and_stage()


func set_view_3d_angle(mode: String) -> void:
	_glb_angle_mode = mode
	if _preview_glb_node != null and is_instance_valid(_preview_glb_node):
		match mode:
			"front":
				_preview_glb_node.rotation_degrees.y = 0.0
			"back":
				_preview_glb_node.rotation_degrees.y = 180.0
			"left":
				_preview_glb_node.rotation_degrees.y = -90.0
			"right":
				_preview_glb_node.rotation_degrees.y = 90.0
	_refresh_lab_buttons()


func toggle_emissive_preview() -> void:
	_emissive_highlight = not _emissive_highlight
	_refresh_lab_buttons()
	_rebuild_detail_and_stage()


func _clear_preview_glb() -> void:
	if _preview_glb_node != null and is_instance_valid(_preview_glb_node):
		_preview_glb_node.queue_free()
		_preview_glb_node = null


func _refresh_lab_buttons() -> void:
	for lv_key: Variant in _boost_buttons.keys():
		var lv_i: int = int(lv_key)
		var bbtn: Button = _boost_buttons[lv_key] as Button
		if bbtn != null:
			bbtn.add_theme_color_override("font_color", Color("#f5d061") if lv_i == _studio_boost_level else Color("#f5f2e8"))
	if _btn_cycle_aura != null:
		var a_key: String = STUDIO_AURAS[_studio_aura_idx]
		_btn_cycle_aura.text = "Aura: OFF" if a_key == "NONE" else ("Aura: %s" % a_key)
		_btn_cycle_aura.add_theme_color_override("font_color", Color("#f5d061") if a_key != "NONE" else Color("#f5f2e8"))
	if _btn_view_3d != null:
		_btn_view_3d.text = "Vista: Modelo 3D" if _view_mode_3d else "Vista: Sprite HD-2D"
		_btn_view_3d.add_theme_color_override("font_color", Color("#f5d061") if _view_mode_3d else Color("#f5f2e8"))
	if _btn_emissive_toggle != null:
		_btn_emissive_toggle.text = "Emissivo: Destaque" if _emissive_highlight else "Emissivo: Normal"
		_btn_emissive_toggle.add_theme_color_override("font_color", Color("#f5d061") if _emissive_highlight else Color("#f5f2e8"))
	if _glb_angle_row != null:
		_glb_angle_row.visible = _view_mode_3d
	for aid: Variant in _glb_angle_buttons.keys():
		var abtn: Button = _glb_angle_buttons[aid] as Button
		if abtn != null:
			abtn.add_theme_color_override("font_color", Color("#f5d061") if String(aid) == _glb_angle_mode else Color("#f5f2e8"))


func _refresh_list() -> void:
	_update_header_stats()
	_refresh_lab_buttons()
	for fid: String in _filter_buttons.keys():
		var fb: Button = _filter_buttons[fid] as Button
		var active: bool = (fid == _active_filter)
		fb.add_theme_color_override("font_color", Color("#f5d061") if active else Color("#f5f2e8"))

	if _enemy_list_box == null:
		return
	for ch: Node in _enemy_list_box.get_children():
		ch.queue_free()
	_enemy_buttons.clear()

	if _active_filter == "HEROES":
		var valid_h: bool = not _find_hero_catalog(_selected_id).is_empty()
		if not valid_h:
			_selected_id = String(HERO_LAB_CATALOG[0]["id"])
		for hcat: Dictionary in HERO_LAB_CATALOG:
			var hid: String = String(hcat["id"])
			var hbtn: Button = Button.new()
			hbtn.alignment = HORIZONTAL_ALIGNMENT_LEFT
			hbtn.clip_text = true
			hbtn.text = "[★] %s" % String(hcat["nome"])
			hbtn.custom_minimum_size = Vector2(0, 30)
			var h_sel: bool = (hid == _selected_id)
			hbtn.add_theme_color_override("font_color", Color("#f5d061") if h_sel else Color("#f5f2e8"))
			var cap_hid: String = hid
			_wire_hover_focus(hbtn)
			hbtn.focus_entered.connect(func() -> void:
				if _selected_id != cap_hid:
					select_hero(cap_hid)
			)
			hbtn.pressed.connect(func() -> void:
				select_hero(cap_hid)
				if AudioManager != null:
					AudioManager.play_sfx("ui_move")
			)
			_enemy_list_box.add_child(hbtn)
			_enemy_buttons[hid] = hbtn
		_rebuild_detail_and_stage()
		return

	if BestiaryManager == null:
		return

	var ids: Array[String] = BestiaryManager.get_catalog_ids(_active_filter)
	if ids.is_empty():
		_selected_id = ""
		_rebuild_detail_and_stage()
		return
	if not ids.has(_selected_id):
		_selected_id = ids[0]

	for eid: String in ids:
		var ed: EnemyData = BestiaryManager.get_enemy_data(eid)
		var ent: Dictionary = BestiaryManager.get_entry(eid)
		var known: bool = _studio_mode or bool(ent.get("seen", false))
		var kills: int = int(ent.get("defeated_count", 0))
		var badge: String = "[★]" if (ed != null and ed.is_boss and known) else ("[✓]" if kills > 0 else ("[•]" if known else "[?]"))
		var display_name: String = (ed.nome if ed != null else eid) if known else "???"
		var btn: Button = Button.new()
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.clip_text = true
		btn.text = "%s %s" % [badge, display_name]
		btn.custom_minimum_size = Vector2(0, 30)
		var is_sel: bool = (eid == _selected_id)
		btn.add_theme_color_override("font_color", Color("#f5d061") if is_sel else (Color("#f5f2e8") if known else Color("#8f96a8")))
		var cap_id: String = eid
		_wire_hover_focus(btn)
		btn.focus_entered.connect(func() -> void:
			if _selected_id != cap_id:
				select_enemy(cap_id)
		)
		btn.pressed.connect(func() -> void:
			select_enemy(cap_id)
			if AudioManager != null:
				AudioManager.play_sfx("ui_move")
		)
		_enemy_list_box.add_child(btn)
		_enemy_buttons[eid] = btn

	_rebuild_detail_and_stage()


func select_enemy(enemy_id: String) -> void:
	if BestiaryManager == null or BestiaryManager.get_enemy_data(enemy_id) == null:
		return
	_preview_token += 1
	_preview_busy = false
	_clear_vfx_stage()
	_studio_aura_idx = 0
	_studio_boost_level = 0
	if _active_filter == "HEROES":
		_active_filter = "ALL"
		_selected_id = enemy_id
		_refresh_list()
		return
	_selected_id = enemy_id
	_boss_phase_preview = 1
	_paused_frame = false
	_manual_col = 0
	_current_state_name = "idle"
	_refresh_lab_buttons()
	for eid: String in _enemy_buttons.keys():
		var btn: Button = _enemy_buttons[eid] as Button
		var ent: Dictionary = BestiaryManager.get_entry(eid)
		var known: bool = _studio_mode or bool(ent.get("seen", false))
		btn.add_theme_color_override("font_color", Color("#f5d061") if eid == _selected_id else (Color("#f5f2e8") if known else Color("#8f96a8")))
	_rebuild_detail_and_stage()


func select_hero(hero_id: String) -> void:
	if _find_hero_catalog(hero_id).is_empty():
		return
	_preview_token += 1
	_preview_busy = false
	_clear_vfx_stage()
	if _active_filter != "HEROES":
		_active_filter = "HEROES"
		_selected_id = hero_id
		_refresh_list()
		return
	_selected_id = hero_id
	_boss_phase_preview = 1
	_paused_frame = false
	_manual_col = 0
	_current_state_name = "idle"
	for hid: String in _enemy_buttons.keys():
		var hbtn: Button = _enemy_buttons[hid] as Button
		hbtn.add_theme_color_override("font_color", Color("#f5d061") if hid == _selected_id else Color("#f5f2e8"))
	_rebuild_detail_and_stage()


func _find_hero_catalog(hero_id: String) -> Dictionary:
	for hcat: Dictionary in HERO_LAB_CATALOG:
		if String(hcat.get("id", "")) == hero_id:
			return hcat
	return {}


func _find_party_hero_data(hero_id: String) -> CharacterData:
	if GameManager != null:
		for ch: CharacterData in GameManager.party:
			if ch != null and ch.id.to_lower() == hero_id:
				return ch
	var path: String = "res://resources/characters/%s.tres" % hero_id
	if ResourceLoader.exists(path):
		return load(path) as CharacterData
	return null


func _rebuild_detail_and_stage() -> void:
	if _active_filter == "HEROES":
		var hcat: Dictionary = _find_hero_catalog(_selected_id)
		if not hcat.is_empty():
			_rebuild_hero_detail_and_stage(hcat)
			return
	if BestiaryManager == null:
		return
	var ed: EnemyData = BestiaryManager.get_enemy_data(_selected_id)
	var ent: Dictionary = BestiaryManager.get_entry(_selected_id)
	if ed == null:
		_detail_name.text = "Nenhuma criatura"
		_detail_sub.text = ""
		_weakness_label.text = ""
		_lore_label.text = ""
		return

	var known: bool = _studio_mode or bool(ent.get("seen", false))
	var kills: int = int(ent.get("defeated_count", 0))

	_spawn_preview_combatant(ed, known)
	_update_transport_labels(ed, known)

	if not known:
		_detail_name.text = "???"
		_detail_sub.text = "Região: %s  •  Não catalogado" % (ed.habitat_region if not ed.habitat_region.is_empty() else "Desconhecida")
		_populate_stats_grid(null, 0, false)
		_weakness_label.text = "[b][color=#f5d061]Fraquezas:[/color][/b] [color=#9ca4b8]?  ?  ?[/color]"
		_lore_label.text = "Encontre ou derrote esta criatura em combate (ou ative o [b]Estúdio: ON[/b]) para inspecionar o registro completo."
		_populate_attacks_list(ed, ent, false)
		return

	var role_tag: String = ("CHEFE • %s" % ed.boss_title) if (ed.is_boss and not ed.boss_title.is_empty()) else ("CHEFE" if ed.is_boss else "Inimigo Comum")
	var v_status: String = ed.visual_treatment_status if not ed.visual_treatment_status.is_empty() else "BASE"
	_detail_name.text = ed.nome
	_detail_sub.text = "%s  |  %s  |  Selo: %s" % [role_tag, ed.habitat_region, v_status]
	_populate_stats_grid(ed, kills, true)

	var rev_weaks: Array = ent.get("revealed_weaknesses", []) as Array
	var weak_parts: Array[String] = []
	for w_el: EquipmentData.Element in ed.weaknesses:
		if _studio_mode or rev_weaks.has(int(w_el)):
			var wcol: String = "#" + BestiaryManager.element_color(int(w_el)).to_html(false)
			weak_parts.append("[color=%s][%s][/color]" % [wcol, BestiaryManager.element_label(int(w_el))])
		else:
			weak_parts.append("[color=#8f96a8][?][/color]")
	var weak_bb: String = "[b][color=#f5d061]Fraquezas:[/color][/b] " + (" ".join(weak_parts) if not weak_parts.is_empty() else "Nenhuma")
	if ed.is_boss and not ed.phase2_weaknesses.is_empty() and (_studio_mode or bool(ent.get("phase2_seen", false))):
		var p2_parts: Array[String] = []
		for w2: EquipmentData.Element in ed.phase2_weaknesses:
			var wcol2: String = "#" + BestiaryManager.element_color(int(w2)).to_html(false)
			p2_parts.append("[color=%s][%s][/color]" % [wcol2, BestiaryManager.element_label(int(w2))])
		weak_bb += "\n[b][color=#ff8c66]Fase 2:[/color][/b] " + " ".join(p2_parts)
	_weakness_label.text = weak_bb
	_lore_label.text = ed.lore_entry if not ed.lore_entry.is_empty() else "Sem registro histórico disponível."
	_populate_attacks_list(ed, ent, true)


func _populate_stats_grid(ed: EnemyData, kills: int, known: bool) -> void:
	for c: Node in _stats_grid.get_children():
		c.queue_free()
	var items: Array[Array] = []
	if known and ed != null:
		items = [
			["HP", str(ed.max_hp)],
			["ATK", str(ed.ataque)],
			["MAG", str(ed.magia)],
			["DEF", str(ed.defesa)],
			["VEL", str(ed.velocidade)],
			["ESCUDOS", str(ed.max_shields)],
			["EXP", str(ed.exp_reward)],
			["OURO", str(ed.gold_reward)],
			["ABATES", str(kills)],
		]
	else:
		for lbl: String in ["HP", "ATK", "MAG", "DEF", "VEL", "ESCUDOS", "EXP", "OURO", "ABATES"]:
			items.append([lbl, "?"])
	for pair: Array in items:
		var lbl: Label = Label.new()
		lbl.text = "%s: %s" % [String(pair[0]), String(pair[1])]
		lbl.add_theme_font_size_override("font_size", 12)
		lbl.add_theme_color_override("font_color", Color("#f5f2e8"))
		_stats_grid.add_child(lbl)


func _populate_attacks_list(ed: EnemyData, ent: Dictionary, known: bool) -> void:
	for c: Node in _attacks_box.get_children():
		c.queue_free()
	if ed.enemy_attacks.is_empty():
		var empty_lbl: Label = Label.new()
		empty_lbl.text = "Nenhum ataque registrado."
		empty_lbl.add_theme_color_override("font_color", Color("#9ca4b8"))
		_attacks_box.add_child(empty_lbl)
		return

	var seen_atks: Array = ent.get("seen_attacks", []) as Array
	for idx: int in range(ed.enemy_attacks.size()):
		var atk: EnemyAttackData = ed.enemy_attacks[idx]
		if atk == null:
			continue
		var atk_known: bool = _studio_mode or (known and seen_atks.has(atk.id))
		var card: PanelContainer = PanelContainer.new()
		card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		card.add_theme_stylebox_override("panel", _make_panel_style(Color("#121826"), Color("#565e70") if atk_known else Color("#353b4a"), 1))
		_attacks_box.add_child(card)

		var cmg: MarginContainer = MarginContainer.new()
		cmg.add_theme_constant_override("margin_left", 8)
		cmg.add_theme_constant_override("margin_right", 8)
		cmg.add_theme_constant_override("margin_top", 6)
		cmg.add_theme_constant_override("margin_bottom", 6)
		card.add_child(cmg)

		var cv: VBoxContainer = VBoxContainer.new()
		cv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cv.add_theme_constant_override("separation", 3)
		cmg.add_child(cv)

		var top_line: HBoxContainer = HBoxContainer.new()
		top_line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		top_line.add_theme_constant_override("separation", 6)
		cv.add_child(top_line)

		var nm: Label = Label.new()
		nm.text = atk.nome if atk_known else "Ataque Desconhecido"
		nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		nm.add_theme_font_size_override("font_size", 13)
		nm.add_theme_color_override("font_color", Color("#f5d061") if atk_known else Color("#8f96a8"))
		top_line.add_child(nm)

		if atk_known:
			var play_btn: Button = Button.new()
			play_btn.text = "▶ Testar"
			play_btn.custom_minimum_size = Vector2(88, 26)
			var cap_idx: int = idx
			_wire_hover_focus(play_btn)
			play_btn.pressed.connect(func() -> void: preview_attack(cap_idx))
			top_line.add_child(play_btn)

			var scope_str: String = "Grupo" if atk.target_scope == "ALL_ALLIES" else ("Suporte" if atk.target_scope == "SELF_BUFF" else "Alvo Único")
			var tel_str: String = "  •  ⚠ Telégrafo" if atk.is_telegraphed else ""
			var tags: Label = Label.new()
			tags.text = "%s  •  %s  •  %.2fx%s" % [
				BestiaryManager.element_label(int(atk.element)),
				scope_str,
				atk.power_multiplier,
				tel_str,
			]
			tags.add_theme_font_size_override("font_size", 11)
			tags.add_theme_color_override("font_color", BestiaryManager.element_color(int(atk.element)))
			cv.add_child(tags)

			var desc: Label = Label.new()
			desc.text = atk.descricao
			desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			desc.add_theme_font_size_override("font_size", 12)
			desc.add_theme_color_override("font_color", Color("#f5f2e8"))
			cv.add_child(desc)
		else:
			var hide_lbl: Label = Label.new()
			hide_lbl.text = "Observe este golpe em combate para liberar a ficha e preview."
			hide_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			hide_lbl.add_theme_font_size_override("font_size", 11)
			hide_lbl.add_theme_color_override("font_color", Color("#8f96a8"))
			cv.add_child(hide_lbl)


func _spawn_preview_combatant(ed: EnemyData, known: bool) -> void:
	_clear_preview_glb()
	if _preview_node != null and is_instance_valid(_preview_node):
		_preview_node.queue_free()
		_preview_node = null
	if _stage_root == null or ed == null:
		return

	_preview_node = COMBATANT_SCENE.instantiate() as CombatantNode
	_stage_root.add_child(_preview_node)
	_preview_node.setup_enemy(ed, Vector3(-0.75, 0.0, 0.0))
	_preview_node.play_state(_current_state_name)

	if known:
		if ed.is_boss and _boss_phase_preview >= 2:
			_preview_node.enter_phase2()
			if _rim_light != null:
				_rim_light.light_color = Color("#ff4638")
				_rim_light.light_energy = 3.4
		else:
			if _rim_light != null:
				_rim_light.light_color = ed.emissive_phase1_color if ed.is_boss else Color("#5ad8ff")
				_rim_light.light_energy = 2.8
		if _view_mode_3d:
			var glb_path: String = "res://assets/models/enemies/%s/%s.glb" % [ed.id, ed.id]
			if ResourceLoader.exists(glb_path):
				var packed_glb: PackedScene = load(glb_path) as PackedScene
				if packed_glb != null:
					_preview_glb_node = packed_glb.instantiate() as Node3D
					if _preview_glb_node != null:
						_preview_glb_node.position = Vector3(-0.75, 0.0, 0.0)
						var scl_f: float = 0.72 if ed.is_boss else 0.85
						_preview_glb_node.scale = Vector3.ONE * scl_f
						_stage_root.add_child(_preview_glb_node)
						_preview_node.visible = false
						set_view_3d_angle(_glb_angle_mode)
		elif _emissive_highlight:
			if _preview_node._shader_mat != null:
				_preview_node._shader_mat.set_shader_parameter("flash_color", Color(0.03, 0.035, 0.055, 1.0))
				_preview_node._shader_mat.set_shader_parameter("flash_amount", 0.78)
			_preview_node.set_emissive_tint(ed.emissive_phase1_color if ed.is_boss else Color("#5ad8ff"), 2.4)
	else:
		_preview_node.set_emissive_tint(Color.BLACK, 0.0)
		if _preview_node._shader_mat != null:
			_preview_node._shader_mat.set_shader_parameter("flash_color", Color(0.02, 0.025, 0.04, 1.0))
			_preview_node._shader_mat.set_shader_parameter("flash_amount", 0.92)
		if _rim_light != null:
			_rim_light.light_color = Color("#46526b")
			_rim_light.light_energy = 1.6

	var quad_h: float = 2.2
	if _preview_node.sprite_mesh != null and _preview_node.sprite_mesh.mesh is QuadMesh:
		quad_h = (_preview_node.sprite_mesh.mesh as QuadMesh).size.y
	if known:
		_apply_studio_aura()
		if _studio_boost_level > 0:
			_preview_node.set_boost_visual(_studio_boost_level)
	_frame_studio_camera(quad_h)


func _spawn_preview_hero(hero_id: String) -> void:
	_clear_preview_glb()
	if _preview_node != null and is_instance_valid(_preview_node):
		_preview_node.queue_free()
		_preview_node = null
	if _stage_root == null:
		return
	var hd: CharacterData = _find_party_hero_data(hero_id)
	if hd == null:
		return
	_preview_node = COMBATANT_SCENE.instantiate() as CombatantNode
	_stage_root.add_child(_preview_node)
	_preview_node.setup_hero(hd, Vector3(-0.75, 0.0, 0.0))
	if _preview_node._shader_mat != null:
		_preview_node._shader_mat.set_shader_parameter("flip_h", false)
	_preview_node.play_state(_current_state_name)
	_preview_node.boost_points = 3
	_preview_node.set_boost_visual(_studio_boost_level)
	_apply_studio_aura()
	if _rim_light != null:
		var hcat: Dictionary = _find_hero_catalog(hero_id)
		_rim_light.light_color = hcat.get("accent_col", Color("#5ad8ff")) as Color
		_rim_light.light_energy = 2.8
	var quad_h: float = 2.0
	if _preview_node.sprite_mesh != null and _preview_node.sprite_mesh.mesh is QuadMesh:
		quad_h = (_preview_node.sprite_mesh.mesh as QuadMesh).size.y
	_frame_studio_camera(quad_h)


func _apply_studio_aura() -> void:
	if _preview_node == null or not is_instance_valid(_preview_node):
		return
	_preview_node.def_buff_turns = 0
	_preview_node.atk_buff_turns = 0
	_preview_node.def_debuff_turns = 0
	_preview_node.status_burn_turns = 0
	_preview_node.status_poison_turns = 0
	_preview_node.status_regen_turns = 0
	var a_key: String = STUDIO_AURAS[_studio_aura_idx]
	match a_key:
		"DEF_BUFF":
			_preview_node.def_buff_turns = 3
		"ATK_BUFF":
			_preview_node.atk_buff_turns = 3
		"DEF_DEBUFF":
			_preview_node.def_debuff_turns = 3
		"BURN":
			_preview_node.status_burn_turns = 3
		"POISON":
			_preview_node.status_poison_turns = 3
		"REGEN":
			_preview_node.status_regen_turns = 3
		"BOSS_OVERDRIVE":
			_preview_node.boss_phase = 2
	if a_key != "BOSS_OVERDRIVE" and not (_preview_node.is_boss and _boss_phase_preview >= 2):
		_preview_node.boss_phase = 1
	_preview_node.refresh_status_visuals()


func _rebuild_hero_detail_and_stage(hcat: Dictionary) -> void:
	var hid: String = String(hcat.get("id", "vael"))
	var hd: CharacterData = _find_party_hero_data(hid)
	_spawn_preview_hero(hid)
	_update_transport_labels(null, true)

	_detail_name.text = "%s — %s" % [String(hcat["nome"]), String(hcat["role"])]
	_detail_sub.text = "Herói Jogável  |  Laboratório VFX & Poder Latente"
	for c: Node in _stats_grid.get_children():
		c.queue_free()
	var h_items: Array[Array] = [
		["HP", str(hd.max_hp if hd != null else 200)],
		["MP", str(hd.max_mp if hd != null else 50)],
		["ATK", str(hd.get_total_ataque() if hd != null else 30)],
		["MAG", str(hd.get_total_magia() if hd != null else 30)],
		["DEF", str(hd.get_total_defesa() if hd != null else 20)],
		["VEL", str(hd.get_total_velocidade() if hd != null else 20)],
		["NV", str(hd.level if hd != null else 1)],
		["BOOST", "Lv.%d" % _studio_boost_level],
		["AURA", STUDIO_AURAS[_studio_aura_idx]],
	]
	for pair: Array in h_items:
		var sl: Label = Label.new()
		sl.text = "%s: %s" % [String(pair[0]), String(pair[1])]
		sl.add_theme_font_size_override("font_size", 12)
		sl.add_theme_color_override("font_color", Color("#f5f2e8"))
		_stats_grid.add_child(sl)

	var acc: Color = hcat.get("accent_col", Color("#f5d061")) as Color
	_weakness_label.text = "[b][color=#f5d061]Poder Latente:[/color][/b] [color=#%s]%s[/color]" % [acc.to_html(false), String(hcat["latent_title"])]
	_lore_label.text = String(hcat["desc"])

	for c: Node in _attacks_box.get_children():
		c.queue_free()

	# Latent Power Card
	var lcard: PanelContainer = PanelContainer.new()
	lcard.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lcard.add_theme_stylebox_override("panel", _make_panel_style(Color("#151b2b"), acc, 1))
	_attacks_box.add_child(lcard)
	var lmg: MarginContainer = MarginContainer.new()
	lmg.add_theme_constant_override("margin_left", 8)
	lmg.add_theme_constant_override("margin_right", 8)
	lmg.add_theme_constant_override("margin_top", 6)
	lmg.add_theme_constant_override("margin_bottom", 6)
	lcard.add_child(lmg)
	var lhb: HBoxContainer = HBoxContainer.new()
	lhb.add_theme_constant_override("separation", 6)
	lmg.add_child(lhb)
	var lnm: Label = Label.new()
	lnm.text = "★ %s" % String(hcat["latent_title"])
	lnm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lnm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	lnm.add_theme_font_size_override("font_size", 13)
	lnm.add_theme_color_override("font_color", Color("#f5d061"))
	lhb.add_child(lnm)
	var lbtn: Button = Button.new()
	lbtn.text = "▶ Poder Latente"
	lbtn.custom_minimum_size = Vector2(124, 28)
	_wire_hover_focus(lbtn)
	lbtn.pressed.connect(func() -> void: preview_hero_latent(hid))
	lhb.add_child(lbtn)

	# Signature Spells
	var sig_list: Array = hcat.get("signature_spells", []) as Array
	for sp_item: Variant in sig_list:
		var sp_dict: Dictionary = sp_item as Dictionary
		var scard: PanelContainer = PanelContainer.new()
		scard.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		scard.add_theme_stylebox_override("panel", _make_panel_style(Color("#121826"), Color("#565e70"), 1))
		_attacks_box.add_child(scard)
		var smg: MarginContainer = MarginContainer.new()
		smg.add_theme_constant_override("margin_left", 8)
		smg.add_theme_constant_override("margin_right", 8)
		smg.add_theme_constant_override("margin_top", 6)
		smg.add_theme_constant_override("margin_bottom", 6)
		scard.add_child(smg)
		var shb: HBoxContainer = HBoxContainer.new()
		shb.add_theme_constant_override("separation", 6)
		smg.add_child(shb)
		var snm: Label = Label.new()
		snm.text = String(sp_dict.get("label", "Magia"))
		snm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		snm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		snm.add_theme_font_size_override("font_size", 12)
		snm.add_theme_color_override("font_color", Color("#f5f2e8"))
		shb.add_child(snm)
		var preset_cap: String = String(sp_dict.get("vfx_preset", "spell_fire"))
		var sbtn: Button = Button.new()
		sbtn.text = "▶ Testar VFX"
		sbtn.custom_minimum_size = Vector2(108, 26)
		_wire_hover_focus(sbtn)
		sbtn.pressed.connect(func() -> void: _preview_hero_spell(preset_cap))
		shb.add_child(sbtn)


func _frame_studio_camera(quad_h: float) -> void:
	if _studio_camera == null:
		return
	var base_dist: float = maxf(4.6, quad_h * 2.15)
	var dist: float = base_dist * (0.72 if _zoom_close else 1.0)
	var center_y: float = quad_h * 0.48
	_studio_camera.position = Vector3(0.15, center_y + 0.55, dist)
	_studio_camera.look_at(Vector3(0.15, center_y, 0.0), Vector3.UP)


func set_anim_state(state_name: String) -> void:
	_current_state_name = state_name
	_paused_frame = false
	if _preview_node != null and is_instance_valid(_preview_node):
		_preview_node.play_state(state_name)
	_update_transport_labels(BestiaryManager.get_enemy_data(_selected_id) if BestiaryManager != null else null, true)


func _toggle_pause_anim() -> void:
	if _preview_node == null or not is_instance_valid(_preview_node):
		return
	if _paused_frame:
		_paused_frame = false
		_preview_node.play_state(_current_state_name)
	else:
		_paused_frame = true
		var row: int = _preview_node._resolve_anim_row(_current_state_name)
		_manual_col = clampi(_preview_node._anim_frame, 0, 3)
		_preview_node.set_manual_frame(row, _manual_col)
	_update_transport_labels(BestiaryManager.get_enemy_data(_selected_id) if BestiaryManager != null else null, true)


func step_manual_frame(delta: int) -> void:
	if _preview_node == null or not is_instance_valid(_preview_node):
		return
	_paused_frame = true
	_manual_col = posmod(_manual_col + delta, 4)
	var row: int = _preview_node._resolve_anim_row(_current_state_name)
	_preview_node.set_manual_frame(row, _manual_col)
	_update_transport_labels(BestiaryManager.get_enemy_data(_selected_id) if BestiaryManager != null else null, true)


func toggle_boss_phase() -> void:
	if BestiaryManager == null:
		return
	var ed: EnemyData = BestiaryManager.get_enemy_data(_selected_id)
	if ed == null or not ed.is_boss:
		return
	_boss_phase_preview = 2 if _boss_phase_preview == 1 else 1
	var ent: Dictionary = BestiaryManager.get_entry(_selected_id)
	var known: bool = _studio_mode or bool(ent.get("seen", false))
	_spawn_preview_combatant(ed, known)
	_update_transport_labels(ed, known)


func _toggle_zoom() -> void:
	_zoom_close = not _zoom_close
	var quad_h: float = 2.2
	if _preview_node != null and is_instance_valid(_preview_node) and _preview_node.sprite_mesh != null and _preview_node.sprite_mesh.mesh is QuadMesh:
		quad_h = (_preview_node.sprite_mesh.mesh as QuadMesh).size.y
	_frame_studio_camera(quad_h)
	_update_transport_labels(BestiaryManager.get_enemy_data(_selected_id) if BestiaryManager != null else null, true)


func preview_attack(attack_idx: int) -> void:
	if _preview_busy or BestiaryManager == null or _vfx_stage == null or _preview_node == null or not is_instance_valid(_preview_node):
		return
	var ed: EnemyData = BestiaryManager.get_enemy_data(_selected_id)
	if ed == null or attack_idx < 0 or attack_idx >= ed.enemy_attacks.size():
		return
	var atk: EnemyAttackData = ed.enemy_attacks[attack_idx]
	if atk == null:
		return

	_preview_busy = true
	var tok: int = _preview_token
	_paused_frame = false
	_current_state_name = "windup"
	_preview_node.play_state("windup")
	_update_transport_labels(ed, true)
	await get_tree().create_timer(0.18, true, false, true).timeout
	if tok != _preview_token or not visible or not is_instance_valid(_preview_node):
		_preview_busy = false
		return

	_current_state_name = atk.anim_state
	_preview_node.play_state(atk.anim_state)
	_update_transport_labels(ed, true)

	var origin_pt: Vector3 = _preview_node.get_center_world_pos() + Vector3(0.45, 0.0, 0.0)
	var target_pts: Array[Vector3] = []
	if atk.target_scope == "SELF_BUFF":
		target_pts.append(_preview_node.get_center_world_pos())
	else:
		target_pts.append(_target_marker.global_position + Vector3(0.0, 0.6, 0.0))

	await EnemyVFXLibrary.play_preset(_vfx_stage, atk.vfx_id, origin_pt, target_pts, null, atk.sfx_id, minf(1.45, atk.power_multiplier), _studio_boost_level)
	Engine.time_scale = 1.0
	if tok != _preview_token or not visible or not is_instance_valid(_preview_node):
		_preview_busy = false
		return

	_current_state_name = "idle"
	_preview_node.play_state("idle")
	_preview_busy = false
	_update_transport_labels(ed, true)


func preview_break_shatter() -> void:
	if _preview_busy or _vfx_stage == null or _preview_node == null or not is_instance_valid(_preview_node):
		return
	_preview_busy = true
	var tok: int = _preview_token
	var c_pos: Vector3 = _preview_node.get_center_world_pos()
	_preview_node.set_broken_state(true)
	_preview_node.play_hit_flash(Color(1.0, 0.85, 0.30))
	await VFXController.play_effect(_vfx_stage, "break_shatter", c_pos, c_pos, maxi(2, _studio_boost_level), {
		"sfx_id": "break_shatter_aaa",
		"force_shadow": true,
		"duration": 0.52,
	})
	if tok != _preview_token or not visible:
		_preview_busy = false
		return
	if is_instance_valid(_preview_node):
		_preview_node.set_broken_state(false)
		_preview_node.play_state("idle")
	_preview_busy = false


func preview_hero_latent(hero_id: String) -> void:
	if _preview_busy or _vfx_stage == null or _preview_node == null or not is_instance_valid(_preview_node):
		return
	var hcat: Dictionary = _find_hero_catalog(hero_id)
	if hcat.is_empty():
		return
	_preview_busy = true
	var tok: int = _preview_token
	var acc: Color = hcat.get("accent_col", Color("#f5d061")) as Color
	var preset_id: String = String(hcat.get("latent_preset", "latent_vael"))
	var lv: int = maxi(2, _studio_boost_level)

	_current_state_name = "cast"
	_preview_node.play_state("cast")
	_preview_node.set_rim_aura(2.4, acc)
	_update_transport_labels(null, true)

	var cutin_scene: PackedScene = load("res://ui/LatentCutIn.tscn") as PackedScene
	if cutin_scene != null:
		var cutin: LatentCutIn = cutin_scene.instantiate() as LatentCutIn
		if cutin != null:
			cutin.layer = 95
			add_child(cutin)
			cutin.play_cutin(hero_id, String(hcat["nome"]), String(hcat["latent_title"]), acc)

	await get_tree().create_timer(LatentCutIn.PEAK_DELAY, true, false, true).timeout
	if tok != _preview_token or not visible or not is_instance_valid(_preview_node):
		if is_instance_valid(_preview_node):
			_preview_node.set_rim_aura(0.0)
		_preview_busy = false
		return

	var orig_pt: Vector3 = _preview_node.get_center_world_pos()
	var tgt_pt: Vector3 = _target_marker.global_position + Vector3(0.0, 0.65, 0.0) if hero_id != "sera" else orig_pt
	await VFXController.play_effect(_vfx_stage, preset_id, orig_pt, tgt_pt, lv, {
		"force_shadow": true,
		"duration": 0.56,
	})
	if tok != _preview_token or not visible:
		_preview_busy = false
		return
	if is_instance_valid(_preview_node):
		_preview_node.set_rim_aura(0.0)
		_current_state_name = "idle"
		_preview_node.play_state("idle")
		_update_transport_labels(null, true)
	_preview_busy = false


func _preview_hero_spell(vfx_preset: String) -> void:
	if _preview_busy or _vfx_stage == null or _preview_node == null or not is_instance_valid(_preview_node):
		return
	_preview_busy = true
	var tok: int = _preview_token
	_current_state_name = "cast"
	_preview_node.play_state("cast")
	_update_transport_labels(null, true)
	var orig_pt: Vector3 = _preview_node.get_center_world_pos()
	var tgt_pt: Vector3 = orig_pt if (vfx_preset == "spell_buff" or vfx_preset == "spell_cure") else (_target_marker.global_position + Vector3(0.0, 0.65, 0.0))
	await VFXController.play_effect(_vfx_stage, vfx_preset, orig_pt, tgt_pt, _studio_boost_level, {
		"force_shadow": _studio_boost_level >= 2,
		"duration": 0.52,
	})
	if tok != _preview_token or not visible:
		_preview_busy = false
		return
	if is_instance_valid(_preview_node):
		_current_state_name = "idle"
		_preview_node.play_state("idle")
		_update_transport_labels(null, true)
	_preview_busy = false


func _update_transport_labels(ed: EnemyData, known: bool) -> void:
	for aid: String in _pose_buttons.keys():
		var pb: Button = _pose_buttons[aid] as Button
		pb.add_theme_color_override("font_color", Color("#f5d061") if aid == _current_state_name else Color("#f5f2e8"))
	if _btn_play_pause != null:
		_btn_play_pause.text = "Play" if _paused_frame else "Pausar"
	if _frame_label != null:
		_frame_label.text = ("Q %d/4" % (_manual_col + 1)) if _paused_frame else "Auto"
	if _btn_phase_toggle != null:
		var boss_ok: bool = (ed != null and ed.is_boss and known)
		_btn_phase_toggle.disabled = not boss_ok
		_btn_phase_toggle.text = ("Fase %d" % _boss_phase_preview) if boss_ok else "Fase 1"
	if _btn_zoom != null:
		_btn_zoom.text = "Zoom: Perto" if _zoom_close else "Zoom: Padrão"
	if _stage_overlay_label != null:
		var phase_txt: String = ("  •  Fase %d" % _boss_phase_preview) if (ed != null and ed.is_boss and known) else ""
		var mode_txt: String = "  •  [ESTÚDIO]" if _studio_mode else ""
		var boost_txt: String = ("  •  Boost %d" % _studio_boost_level) if _studio_boost_level > 0 else ""
		_stage_overlay_label.text = "PALCO 3D AO VIVO  •  Estado: %s%s%s%s" % [_current_state_name.to_upper(), phase_txt, mode_txt, boost_txt]


func _clear_vfx_stage() -> void:
	if _vfx_stage == null or not is_instance_valid(_vfx_stage):
		return
	for ch: Node in _vfx_stage.get_children():
		ch.queue_free()


func get_vfx_child_count() -> int:
	if _vfx_stage == null or not is_instance_valid(_vfx_stage):
		return 0
	return _vfx_stage.get_child_count()


func get_viewport_update_mode() -> int:
	if _subviewport == null:
		return -1
	return int(_subviewport.render_target_update_mode)


func _wire_hover_focus(btn: Button) -> void:
	btn.mouse_entered.connect(func() -> void:
		btn.grab_focus()
	)


func _make_panel_style(bg: Color, border: Color, border_w: int) -> StyleBoxFlat:
	var sb: StyleBoxFlat = StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(border_w)
	sb.set_corner_radius_all(3)
	return sb
