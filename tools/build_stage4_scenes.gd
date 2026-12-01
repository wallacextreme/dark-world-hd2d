extends RefCounted


func run() -> void:
	var theme: Theme = load("res://ui/hd2d_theme.tres") as Theme
	_build_combatant_node()
	_build_floating_damage()
	_build_battle_hud(theme)
	print("[OK] Built Stage 4 scenes (CombatantNode, FloatingDamage, BattleHUD).")


func _build_combatant_node() -> void:
	var root: Node3D = Node3D.new()
	root.name = "CombatantNode"
	root.set_script(load("res://scenes/battle/CombatantNode.gd"))

	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.name = "SpriteMesh"
	root.add_child(mi)
	mi.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/battle/CombatantNode.tscn")
	root.free()


func _build_floating_damage() -> void:
	var lbl: Label = Label.new()
	lbl.name = "FloatingDamage"
	lbl.set_script(load("res://scenes/battle/FloatingDamage.gd"))

	var packed: PackedScene = PackedScene.new()
	packed.pack(lbl)
	ResourceSaver.save(packed, "res://scenes/battle/FloatingDamage.tscn")
	lbl.free()


func _build_battle_hud(theme: Theme) -> void:
	var root: Control = Control.new()
	root.name = "BattleHUD"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = theme
	root.set_script(load("res://ui/BattleHUD.gd"))

	var overlay: Control = Control.new()
	overlay.name = "EnemyOverlay"
	overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(overlay)
	overlay.owner = root

	# Top-Center Boss Bar Panel (hidden for normal battles)
	var boss_panel: PanelContainer = PanelContainer.new()
	boss_panel.name = "BossBarPanel"
	boss_panel.set_anchors_preset(Control.PRESET_CENTER_TOP)
	boss_panel.offset_left = -290
	boss_panel.offset_right = 290
	boss_panel.offset_top = 14
	boss_panel.offset_bottom = 108
	boss_panel.visible = false
	root.add_child(boss_panel)
	boss_panel.owner = root

	var bpm: MarginContainer = MarginContainer.new()
	bpm.name = "Margin"
	bpm.add_theme_constant_override("margin_left", 14)
	bpm.add_theme_constant_override("margin_right", 14)
	bpm.add_theme_constant_override("margin_top", 8)
	bpm.add_theme_constant_override("margin_bottom", 8)
	boss_panel.add_child(bpm)
	bpm.owner = root

	var bvb: VBoxContainer = VBoxContainer.new()
	bvb.name = "VBox"
	bvb.add_theme_constant_override("separation", 5)
	bpm.add_child(bvb)
	bvb.owner = root

	var bhead: HBoxContainer = HBoxContainer.new()
	bhead.name = "Header"
	bvb.add_child(bhead)
	bhead.owner = root

	var bname: Label = Label.new()
	bname.name = "BossNameLabel"
	bname.text = "Colosso Magitek MK-IV — Guardião do Reator Antigo"
	bname.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bname.add_theme_color_override("font_color", Color("#e6c878"))
	bname.add_theme_font_size_override("font_size", 15)
	bhead.add_child(bname)
	bname.owner = root

	var bphase: Label = Label.new()
	bphase.name = "BossPhaseBadge"
	bphase.text = "FASE 1"
	bphase.add_theme_color_override("font_color", Color("#6ec8ff"))
	bphase.add_theme_font_size_override("font_size", 14)
	bhead.add_child(bphase)
	bphase.owner = root

	var bhp_wrap: Control = Control.new()
	bhp_wrap.name = "BossHPContainer"
	bhp_wrap.custom_minimum_size = Vector2(0, 16)
	bvb.add_child(bhp_wrap)
	bhp_wrap.owner = root

	var bhp_bar: ProgressBar = ProgressBar.new()
	bhp_bar.name = "BossHPBar"
	bhp_bar.set_anchors_preset(Control.PRESET_FULL_RECT)
	bhp_bar.show_percentage = false
	bhp_wrap.add_child(bhp_bar)
	bhp_bar.owner = root

	var half_mark: ColorRect = ColorRect.new()
	half_mark.name = "HalfMarker"
	half_mark.anchor_left = 0.5
	half_mark.anchor_right = 0.5
	half_mark.anchor_top = 0.0
	half_mark.anchor_bottom = 1.0
	half_mark.offset_left = -1
	half_mark.offset_right = 1
	half_mark.color = Color("#ffdf5a")
	bhp_wrap.add_child(half_mark)
	half_mark.owner = root

	var binfo: HBoxContainer = HBoxContainer.new()
	binfo.name = "InfoRow"
	binfo.add_theme_constant_override("separation", 6)
	bvb.add_child(binfo)
	binfo.owner = root

	var bshield_icon: TextureRect = TextureRect.new()
	bshield_icon.name = "ShieldIcon"
	bshield_icon.texture = load("res://assets/icons/shield.png") as Texture2D
	bshield_icon.custom_minimum_size = Vector2(18, 18)
	bshield_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	binfo.add_child(bshield_icon)
	bshield_icon.owner = root

	var bshield_lbl: Label = Label.new()
	bshield_lbl.name = "BossShieldsLabel"
	bshield_lbl.text = "6"
	bshield_lbl.add_theme_font_size_override("font_size", 15)
	binfo.add_child(bshield_lbl)
	bshield_lbl.owner = root

	var bbrk_lbl: Label = Label.new()
	bbrk_lbl.name = "BossBreakLabel"
	bbrk_lbl.text = " BREAK!"
	bbrk_lbl.add_theme_color_override("font_color", Color("#ffdf5a"))
	bbrk_lbl.add_theme_font_size_override("font_size", 14)
	bbrk_lbl.visible = false
	binfo.add_child(bbrk_lbl)
	bbrk_lbl.owner = root

	var bsp: Control = Control.new()
	bsp.name = "Spacer"
	bsp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	binfo.add_child(bsp)
	bsp.owner = root

	var bw_box: HBoxContainer = HBoxContainer.new()
	bw_box.name = "BossWeaknessBox"
	bw_box.add_theme_constant_override("separation", 5)
	binfo.add_child(bw_box)
	bw_box.owner = root

	# Boss Charge Warning Banner
	var charge_banner: PanelContainer = PanelContainer.new()
	charge_banner.name = "BossChargeBanner"
	charge_banner.set_anchors_preset(Control.PRESET_CENTER_TOP)
	charge_banner.offset_left = -280
	charge_banner.offset_right = 280
	charge_banner.offset_top = 114
	charge_banner.offset_bottom = 148
	charge_banner.visible = false
	root.add_child(charge_banner)
	charge_banner.owner = root

	var charge_lbl: Label = Label.new()
	charge_lbl.name = "ChargeLabel"
	charge_lbl.text = "⚠ CARREGANDO CANHÃO DE ÉTER — QUEBRE OS ESCUDOS! ⚠"
	charge_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	charge_lbl.add_theme_color_override("font_color", Color("#ff5a4a"))
	charge_lbl.add_theme_font_size_override("font_size", 14)
	charge_banner.add_child(charge_lbl)
	charge_lbl.owner = root

	# Phase / Interruption Announcement Banner
	var phase_banner: PanelContainer = PanelContainer.new()
	phase_banner.name = "PhaseBanner"
	phase_banner.set_anchors_preset(Control.PRESET_CENTER_TOP)
	phase_banner.offset_left = -240
	phase_banner.offset_right = 240
	phase_banner.offset_top = 156
	phase_banner.offset_bottom = 194
	phase_banner.visible = false
	root.add_child(phase_banner)
	phase_banner.owner = root

	var phase_lbl: Label = Label.new()
	phase_lbl.name = "PhaseText"
	phase_lbl.text = "SOBRECARGA MAGITEK — FASE 2!"
	phase_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	phase_lbl.add_theme_color_override("font_color", Color("#ff4238"))
	phase_lbl.add_theme_font_size_override("font_size", 16)
	phase_banner.add_child(phase_lbl)
	phase_lbl.owner = root

	# Command Panel (bottom-left)
	var cmd_panel: PanelContainer = PanelContainer.new()
	cmd_panel.name = "CommandPanel"
	cmd_panel.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	cmd_panel.offset_left = 24
	cmd_panel.offset_top = -246
	cmd_panel.offset_right = 248
	cmd_panel.offset_bottom = -46
	root.add_child(cmd_panel)
	cmd_panel.owner = root

	var cm: MarginContainer = MarginContainer.new()
	cm.name = "Margin"
	cm.add_theme_constant_override("margin_left", 10)
	cm.add_theme_constant_override("margin_right", 10)
	cm.add_theme_constant_override("margin_top", 8)
	cm.add_theme_constant_override("margin_bottom", 8)
	cmd_panel.add_child(cm)
	cm.owner = root

	var cvb: VBoxContainer = VBoxContainer.new()
	cvb.name = "VBox"
	cvb.add_theme_constant_override("separation", 6)
	cm.add_child(cvb)
	cvb.owner = root

	var act_lbl: Label = Label.new()
	act_lbl.name = "ActiveHeroLabel"
	act_lbl.text = "Vael — Turno"
	act_lbl.add_theme_color_override("font_color", Color("#f5d061"))
	cvb.add_child(act_lbl)
	act_lbl.owner = root

	for pair: Array in [
		["BtnAttack", "Atacar"],
		["BtnMagic", "Magia"],
		["BtnLimit", "★ LIMIT BREAK"],
		["BtnDefend", "Defender"],
	]:
		var cmd_btn_name: String = str(pair[0])
		var btext: String = str(pair[1])
		var b: Button = Button.new()
		b.name = cmd_btn_name
		b.text = btext
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		if cmd_btn_name == "BtnLimit":
			b.add_theme_color_override("font_color", Color("#ffdf5a"))
		cvb.add_child(b)
		b.owner = root

	# Submenu Panel (beside command panel, with ScrollContainer for spells/targets)
	var sub_panel: PanelContainer = PanelContainer.new()
	sub_panel.name = "SubmenuPanel"
	sub_panel.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	sub_panel.offset_left = 258
	sub_panel.offset_top = -246
	sub_panel.offset_right = 602
	sub_panel.offset_bottom = -46
	root.add_child(sub_panel)
	sub_panel.owner = root

	var sm: MarginContainer = MarginContainer.new()
	sm.name = "Margin"
	sm.add_theme_constant_override("margin_left", 10)
	sm.add_theme_constant_override("margin_right", 10)
	sm.add_theme_constant_override("margin_top", 8)
	sm.add_theme_constant_override("margin_bottom", 8)
	sub_panel.add_child(sm)
	sm.owner = root

	var svb: VBoxContainer = VBoxContainer.new()
	svb.name = "VBox"
	svb.add_theme_constant_override("separation", 6)
	sm.add_child(svb)
	svb.owner = root

	var stitle: Label = Label.new()
	stitle.name = "SubmenuTitle"
	stitle.text = "Submenu"
	stitle.add_theme_color_override("font_color", Color("#f5d061"))
	svb.add_child(stitle)
	stitle.owner = root

	var sscroll: ScrollContainer = ScrollContainer.new()
	sscroll.name = "SubmenuScroll"
	sscroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sscroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sscroll.follow_focus = true
	svb.add_child(sscroll)
	sscroll.owner = root

	var sbtns: VBoxContainer = VBoxContainer.new()
	sbtns.name = "SubmenuButtons"
	sbtns.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sbtns.add_theme_constant_override("separation", 5)
	sscroll.add_child(sbtns)
	sbtns.owner = root

	var sback: Button = Button.new()
	sback.name = "BtnBack"
	sback.text = "Voltar [Esc / Botão Dir.]"
	svb.add_child(sback)
	sback.owner = root

	# Bottom-right Party Status Cards
	var br_panel: PanelContainer = PanelContainer.new()
	br_panel.name = "BottomRightPanel"
	br_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	br_panel.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	br_panel.offset_left = -528
	br_panel.offset_top = -246
	br_panel.offset_right = -24
	br_panel.offset_bottom = -46
	root.add_child(br_panel)
	br_panel.owner = root

	var bm: MarginContainer = MarginContainer.new()
	bm.name = "Margin"
	bm.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bm.add_theme_constant_override("margin_left", 8)
	bm.add_theme_constant_override("margin_right", 8)
	bm.add_theme_constant_override("margin_top", 4)
	bm.add_theme_constant_override("margin_bottom", 4)
	br_panel.add_child(bm)
	bm.owner = root

	var pcards: VBoxContainer = VBoxContainer.new()
	pcards.name = "PartyCards"
	pcards.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pcards.add_theme_constant_override("separation", 4)
	bm.add_child(pcards)
	pcards.owner = root

	# Footer bar
	var footer_panel: PanelContainer = PanelContainer.new()
	footer_panel.name = "FooterBar"
	footer_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	footer_panel.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	footer_panel.offset_left = 24
	footer_panel.offset_right = -24
	footer_panel.offset_top = -38
	footer_panel.offset_bottom = -8
	root.add_child(footer_panel)
	footer_panel.owner = root

	var footer_lbl: Label = Label.new()
	footer_lbl.name = "FooterLabel"
	footer_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	footer_lbl.text = "[Mouse / Setas] Escolher  |  [Clique Esq. / Enter] Confirmar (ou clique no Alvo 3D)  |  [Clique Dir. / Esc] Voltar"
	footer_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	footer_lbl.add_theme_color_override("font_color", Color(0.80, 0.78, 0.72, 1.0))
	footer_lbl.add_theme_font_size_override("font_size", 13)
	footer_panel.add_child(footer_lbl)
	footer_lbl.owner = root

	# Defeat overlay
	var def_cc: CenterContainer = CenterContainer.new()
	def_cc.name = "DefeatOverlay"
	def_cc.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(def_cc)
	def_cc.owner = root

	var dpanel: PanelContainer = PanelContainer.new()
	dpanel.name = "Panel"
	dpanel.custom_minimum_size = Vector2(380, 150)
	def_cc.add_child(dpanel)
	dpanel.owner = root

	var dm: MarginContainer = MarginContainer.new()
	dm.name = "Margin"
	dm.add_theme_constant_override("margin_left", 20)
	dm.add_theme_constant_override("margin_right", 20)
	dm.add_theme_constant_override("margin_top", 16)
	dm.add_theme_constant_override("margin_bottom", 16)
	dpanel.add_child(dm)
	dm.owner = root

	var dvb: VBoxContainer = VBoxContainer.new()
	dvb.name = "VBox"
	dvb.add_theme_constant_override("separation", 12)
	dm.add_child(dvb)
	dvb.owner = root

	var dlbl: Label = Label.new()
	dlbl.name = "Title"
	dlbl.text = "PARTY DERROTADA"
	dlbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	dlbl.add_theme_color_override("font_color", Color("#ee6b6b"))
	dlbl.add_theme_font_size_override("font_size", 18)
	dvb.add_child(dlbl)
	dlbl.owner = root

	var rbtn: Button = Button.new()
	rbtn.name = "BtnRetry"
	rbtn.text = "Tentar Novamente"
	rbtn.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	dvb.add_child(rbtn)
	rbtn.owner = root

	var lbtn: Button = Button.new()
	lbtn.name = "BtnReturnLobby"
	lbtn.text = "Voltar ao Lobby do Coliseu"
	lbtn.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	lbtn.visible = false
	dvb.add_child(lbtn)
	lbtn.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://ui/BattleHUD.tscn")
	root.free()
