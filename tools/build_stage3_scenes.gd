extends RefCounted


func run() -> void:
	var theme: Theme = _build_hd2d_theme()
	ResourceSaver.save(theme, "res://ui/hd2d_theme.tres")
	_build_player_scene()
	_build_npc_scene()
	_build_notification_popup(theme)
	_build_equipment_menu(theme)
	_build_debug_overlay(theme)
	print("[OK] Built Stage 3 scenes and hd2d_theme.tres.")


func _make_panel_style(bg: Color, border: Color, border_w: int = 1, radius: int = 2) -> StyleBoxFlat:
	var sb: StyleBoxFlat = StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(border_w)
	sb.set_corner_radius_all(radius)
	sb.content_margin_left = 8
	sb.content_margin_right = 8
	sb.content_margin_top = 6
	sb.content_margin_bottom = 6
	return sb


func _build_hd2d_theme() -> Theme:
	var t: Theme = Theme.new()
	var panel_sb: StyleBoxFlat = _make_panel_style(Color(0.07, 0.08, 0.11, 0.90), Color("#cfc5ad"), 1, 2)
	var btn_normal: StyleBoxFlat = _make_panel_style(Color(0.11, 0.12, 0.17, 0.88), Color(0.81, 0.77, 0.68, 0.55), 1, 2)
	var btn_hover: StyleBoxFlat = _make_panel_style(Color(0.24, 0.21, 0.13, 0.95), Color("#f5d061"), 2, 2)
	var btn_focus: StyleBoxFlat = _make_panel_style(Color(0.24, 0.21, 0.13, 0.95), Color("#f5d061"), 2, 2)
	var btn_disabled: StyleBoxFlat = _make_panel_style(Color(0.07, 0.08, 0.11, 0.72), Color(0.45, 0.43, 0.39, 0.35), 1, 2)

	t.set_stylebox("panel", "Panel", panel_sb)
	t.set_stylebox("panel", "PanelContainer", panel_sb)
	t.set_stylebox("normal", "Button", btn_normal)
	t.set_stylebox("hover", "Button", btn_hover)
	t.set_stylebox("focus", "Button", btn_focus)
	t.set_stylebox("pressed", "Button", btn_focus)
	t.set_stylebox("disabled", "Button", btn_disabled)

	t.set_color("font_color", "Label", Color(0.96, 0.95, 0.91, 1.0))
	t.set_color("font_shadow_color", "Label", Color(0.0, 0.0, 0.0, 0.88))
	t.set_constant("shadow_offset_x", "Label", 1)
	t.set_constant("shadow_offset_y", "Label", 1)
	t.set_font_size("font_size", "Label", 15)

	t.set_color("font_color", "Button", Color(0.96, 0.95, 0.91, 1.0))
	t.set_color("font_focus_color", "Button", Color("#f5d061"))
	t.set_color("font_hover_color", "Button", Color("#f5d061"))
	t.set_color("font_pressed_color", "Button", Color("#fff9e6"))
	t.set_color("font_hover_pressed_color", "Button", Color("#fff9e6"))
	t.set_color("font_disabled_color", "Button", Color(0.55, 0.54, 0.50, 0.85))
	t.set_font_size("font_size", "Button", 15)

	t.set_color("default_color", "RichTextLabel", Color(0.96, 0.95, 0.91, 1.0))
	t.set_color("font_shadow_color", "RichTextLabel", Color(0.0, 0.0, 0.0, 0.88))
	t.set_font_size("normal_font_size", "RichTextLabel", 14)
	t.set_font_size("bold_font_size", "RichTextLabel", 15)

	var bar_bg: StyleBoxFlat = _make_panel_style(Color(0.04, 0.05, 0.07, 0.92), Color(0.55, 0.53, 0.47, 0.65), 1, 1)
	var bar_fill: StyleBoxFlat = _make_panel_style(Color("#4ca86c"), Color("#7ce09c"), 0, 1)
	t.set_stylebox("background", "ProgressBar", bar_bg)
	t.set_stylebox("fill", "ProgressBar", bar_fill)
	return t


func _build_player_scene() -> void:
	var root: CharacterBody3D = CharacterBody3D.new()
	root.name = "Player"
	root.floor_max_angle = deg_to_rad(50.0)
	root.floor_snap_length = 0.25
	root.set_script(load("res://scenes/characters/Player.gd"))

	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "CollisionShape3D"
	var cap: CapsuleShape3D = CapsuleShape3D.new()
	cap.radius = 0.28
	cap.height = 1.2
	cs.shape = cap
	cs.position = Vector3(0.0, 0.62, 0.0)
	root.add_child(cs)
	cs.owner = root

	var spr: Sprite3D = Sprite3D.new()
	spr.name = "Sprite3D"
	root.add_child(spr)
	spr.owner = root

	var area: Area3D = Area3D.new()
	area.name = "InteractArea"
	var acs: CollisionShape3D = CollisionShape3D.new()
	acs.name = "CollisionShape3D"
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 1.8
	acs.shape = sph
	acs.position = Vector3(0.0, 0.6, 0.0)
	area.add_child(acs)
	root.add_child(area)
	area.owner = root
	acs.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/characters/Player.tscn")
	root.free()


func _build_npc_scene() -> void:
	var root: StaticBody3D = StaticBody3D.new()
	root.name = "NPC"
	root.set_script(load("res://scenes/characters/NPC.gd"))

	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "CollisionShape3D"
	var cap: CapsuleShape3D = CapsuleShape3D.new()
	cap.radius = 0.28
	cap.height = 1.2
	cs.shape = cap
	cs.position = Vector3(0.0, 0.62, 0.0)
	root.add_child(cs)
	cs.owner = root

	var spr: Sprite3D = Sprite3D.new()
	spr.name = "Sprite3D"
	root.add_child(spr)
	spr.owner = root

	var lbl: Label3D = Label3D.new()
	lbl.name = "PromptLabel"
	lbl.text = "[Enter / Clique] Falar"
	lbl.position = Vector3(0.0, 1.95, 0.0)
	lbl.visible = false
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.font_size = 24
	lbl.pixel_size = 0.0085
	lbl.modulate = Color("#f5d061")
	lbl.outline_modulate = Color(0.04, 0.05, 0.08, 0.95)
	lbl.outline_size = 6
	lbl.no_depth_test = true
	lbl.render_priority = 10
	root.add_child(lbl)
	lbl.owner = root

	var area: Area3D = Area3D.new()
	area.name = "DetectArea"
	var acs: CollisionShape3D = CollisionShape3D.new()
	acs.name = "CollisionShape3D"
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 2.0
	acs.shape = sph
	acs.position = Vector3(0.0, 0.6, 0.0)
	area.add_child(acs)
	root.add_child(area)
	area.owner = root
	acs.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/characters/NPC.tscn")
	root.free()


func _build_notification_popup(theme: Theme) -> void:
	var root: Control = Control.new()
	root.name = "NotificationPopup"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = theme
	root.set_script(load("res://ui/NotificationPopup.gd"))

	var dim: ColorRect = ColorRect.new()
	dim.name = "Dimmer"
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dim.color = Color(0.02, 0.03, 0.05, 0.45)
	root.add_child(dim)
	dim.owner = root

	var cc: CenterContainer = CenterContainer.new()
	cc.name = "CenterContainer"
	cc.set_anchors_preset(Control.PRESET_FULL_RECT)
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(cc)
	cc.owner = root

	var panel: PanelContainer = PanelContainer.new()
	panel.name = "Panel"
	panel.custom_minimum_size = Vector2(480, 170)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cc.add_child(panel)
	panel.owner = root

	var margin: MarginContainer = MarginContainer.new()
	margin.name = "Margin"
	margin.add_theme_constant_override("margin_left", 20)
	margin.add_theme_constant_override("margin_right", 20)
	margin.add_theme_constant_override("margin_top", 16)
	margin.add_theme_constant_override("margin_bottom", 16)
	panel.add_child(margin)
	margin.owner = root

	var vbox: VBoxContainer = VBoxContainer.new()
	vbox.name = "VBox"
	vbox.add_theme_constant_override("separation", 12)
	margin.add_child(vbox)
	vbox.owner = root

	var title_lbl: Label = Label.new()
	title_lbl.name = "TitleLabel"
	title_lbl.text = "Notificação"
	title_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title_lbl.add_theme_color_override("font_color", Color("#e6c878"))
	title_lbl.add_theme_font_size_override("font_size", 18)
	vbox.add_child(title_lbl)
	title_lbl.owner = root

	var sep: HSeparator = HSeparator.new()
	sep.name = "HSeparator"
	vbox.add_child(sep)
	sep.owner = root

	var body_lbl: Label = Label.new()
	body_lbl.name = "BodyLabel"
	body_lbl.text = "Mensagem"
	body_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vbox.add_child(body_lbl)
	body_lbl.owner = root

	var close_btn: Button = Button.new()
	close_btn.name = "CloseButton"
	close_btn.text = "Fechar [Enter / Clique]"
	close_btn.custom_minimum_size = Vector2(180, 34)
	close_btn.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vbox.add_child(close_btn)
	close_btn.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://ui/NotificationPopup.tscn")
	root.free()


func _build_equipment_menu(theme: Theme) -> void:
	var root: Control = Control.new()
	root.name = "EquipmentMenu"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = theme
	root.set_script(load("res://ui/EquipmentMenu.gd"))

	var dim: ColorRect = ColorRect.new()
	dim.name = "Backdrop"
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dim.color = Color(0.02, 0.03, 0.05, 0.55)
	root.add_child(dim)
	dim.owner = root

	var cp: PanelContainer = PanelContainer.new()
	cp.name = "CenterPanel"
	cp.set_anchors_preset(Control.PRESET_CENTER)
	cp.offset_left = -520
	cp.offset_top = -270
	cp.offset_right = 520
	cp.offset_bottom = 270
	root.add_child(cp)
	cp.owner = root

	var margin: MarginContainer = MarginContainer.new()
	margin.name = "Margin"
	margin.add_theme_constant_override("margin_left", 18)
	margin.add_theme_constant_override("margin_right", 18)
	margin.add_theme_constant_override("margin_top", 14)
	margin.add_theme_constant_override("margin_bottom", 12)
	cp.add_child(margin)
	margin.owner = root

	var rvb: VBoxContainer = VBoxContainer.new()
	rvb.name = "RootVBox"
	rvb.add_theme_constant_override("separation", 10)
	margin.add_child(rvb)
	rvb.owner = root

	var header: Label = Label.new()
	header.name = "HeaderLabel"
	header.text = "STATUS & EQUIPAMENTOS DA PARTY"
	header.add_theme_color_override("font_color", Color("#e6c878"))
	header.add_theme_font_size_override("font_size", 18)
	rvb.add_child(header)
	header.owner = root

	var cols: HBoxContainer = HBoxContainer.new()
	cols.name = "Columns"
	cols.size_flags_vertical = Control.SIZE_EXPAND_FILL
	cols.add_theme_constant_override("separation", 14)
	rvb.add_child(cols)
	cols.owner = root

	# Left Column: Hero selector + Equipped slots
	var left: VBoxContainer = VBoxContainer.new()
	left.name = "LeftCol"
	left.custom_minimum_size = Vector2(280, 0)
	left.add_theme_constant_override("separation", 8)
	cols.add_child(left)
	left.owner = root

	var l_title: Label = Label.new()
	l_title.name = "LeftTitle"
	l_title.text = "Personagem"
	l_title.add_theme_color_override("font_color", Color("#c8bfa8"))
	left.add_child(l_title)
	l_title.owner = root

	var hero_btns: VBoxContainer = VBoxContainer.new()
	hero_btns.name = "HeroButtons"
	hero_btns.add_theme_constant_override("separation", 6)
	left.add_child(hero_btns)
	hero_btns.owner = root

	var slot_info: RichTextLabel = RichTextLabel.new()
	slot_info.name = "SlotInfoLabel"
	slot_info.bbcode_enabled = true
	slot_info.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_child(slot_info)
	slot_info.owner = root

	# Center Column: Available items + comparison preview
	var center: VBoxContainer = VBoxContainer.new()
	center.name = "CenterCol"
	center.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	center.add_theme_constant_override("separation", 8)
	cols.add_child(center)
	center.owner = root

	var c_title: Label = Label.new()
	c_title.name = "CenterTitle"
	c_title.text = "Inventário Disponível"
	c_title.add_theme_color_override("font_color", Color("#c8bfa8"))
	center.add_child(c_title)
	c_title.owner = root

	var scroll: ScrollContainer = ScrollContainer.new()
	scroll.name = "ItemScroll"
	scroll.custom_minimum_size = Vector2(0, 190)
	center.add_child(scroll)
	scroll.owner = root

	var item_btns: VBoxContainer = VBoxContainer.new()
	item_btns.name = "ItemButtons"
	item_btns.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	item_btns.add_theme_constant_override("separation", 6)
	scroll.add_child(item_btns)
	item_btns.owner = root

	var preview_lbl: RichTextLabel = RichTextLabel.new()
	preview_lbl.name = "PreviewLabel"
	preview_lbl.bbcode_enabled = true
	preview_lbl.size_flags_vertical = Control.SIZE_EXPAND_FILL
	center.add_child(preview_lbl)
	preview_lbl.owner = root

	# Right Column: Party summary cards
	var right: VBoxContainer = VBoxContainer.new()
	right.name = "RightCol"
	right.custom_minimum_size = Vector2(288, 0)
	right.add_theme_constant_override("separation", 8)
	cols.add_child(right)
	right.owner = root

	var r_title: Label = Label.new()
	r_title.name = "RightTitle"
	r_title.text = "Resumo da Party"
	r_title.add_theme_color_override("font_color", Color("#c8bfa8"))
	right.add_child(r_title)
	r_title.owner = root

	var pcards: VBoxContainer = VBoxContainer.new()
	pcards.name = "PartyCards"
	pcards.add_theme_constant_override("separation", 8)
	right.add_child(pcards)
	pcards.owner = root

	# Footer bar
	var sep: HSeparator = HSeparator.new()
	sep.name = "FooterSep"
	rvb.add_child(sep)
	sep.owner = root

	var footer: Label = Label.new()
	footer.name = "FooterLabel"
	footer.text = "[Mouse / Setas] Navegar   |   [Clique Esq. / Enter] Equipar   |   [Clique Dir. / Esc / I] Fechar"
	footer.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	footer.add_theme_color_override("font_color", Color(0.80, 0.78, 0.72, 1.0))
	rvb.add_child(footer)
	footer.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://ui/EquipmentMenu.tscn")
	root.free()


func _build_debug_overlay(theme: Theme) -> void:
	var root: Control = Control.new()
	root.name = "DebugOverlay"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = theme
	root.set_script(load("res://ui/DebugOverlay.gd"))

	var panel: PanelContainer = PanelContainer.new()
	panel.name = "Panel"
	panel.position = Vector2(16, 16)
	panel.custom_minimum_size = Vector2(280, 128)
	root.add_child(panel)
	panel.owner = root

	var margin: MarginContainer = MarginContainer.new()
	margin.name = "Margin"
	margin.add_theme_constant_override("margin_left", 10)
	margin.add_theme_constant_override("margin_right", 10)
	margin.add_theme_constant_override("margin_top", 8)
	margin.add_theme_constant_override("margin_bottom", 8)
	panel.add_child(margin)
	margin.owner = root

	var vbox: VBoxContainer = VBoxContainer.new()
	vbox.name = "VBox"
	vbox.add_theme_constant_override("separation", 8)
	margin.add_child(vbox)
	vbox.owner = root

	var info: Label = Label.new()
	info.name = "InfoLabel"
	info.text = "FPS: 60"
	vbox.add_child(info)
	info.owner = root

	var btn: Button = Button.new()
	btn.name = "PresetButton"
	btn.text = "Qualidade: Ultra [SDFGI+SSR+VolFog]"
	vbox.add_child(btn)
	btn.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://ui/DebugOverlay.tscn")
	root.free()
