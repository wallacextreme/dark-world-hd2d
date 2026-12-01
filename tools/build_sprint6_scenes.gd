@tool
extends Node

const THEME_PATH: String = "res://ui/hd2d_theme.tres"


func run() -> void:
	_build_save_crystal()
	_build_save_load_menu()
	_build_options_menu()
	_build_pause_menu()
	_build_title_screen()
	print("[OK] Built Sprint 6 scenes (SaveCrystal, SaveLoadMenu, OptionsMenu, PauseMenu, TitleScreen).")


func _set_owner_recursive(node: Node, root: Node) -> void:
	for c: Node in node.get_children():
		c.owner = root
		_set_owner_recursive(c, root)


func _build_save_crystal() -> void:
	var root: Area3D = Area3D.new()
	root.name = "SaveCrystal"
	root.set_script(load("res://scenes/world/SaveCrystal.gd"))

	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "CollisionShape3D"
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 1.65
	cs.shape = sph
	cs.position = Vector3(0.0, 0.70, 0.0)
	root.add_child(cs)
	cs.owner = root

	if ResourceLoader.exists("res://assets/models/props/save_crystal.glb"):
		var mdl: Node3D = (load("res://assets/models/props/save_crystal.glb") as PackedScene).instantiate() as Node3D
		mdl.name = "SaveCrystalModel"
		root.add_child(mdl)
		mdl.owner = root

	var light: OmniLight3D = OmniLight3D.new()
	light.name = "SaveGlowLight"
	light.position = Vector3(0.0, 1.50, 0.0)
	light.light_color = Color("#ffcf66")
	light.light_energy = 2.2
	light.omni_range = 5.5
	light.omni_attenuation = 1.4
	light.shadow_enabled = false
	root.add_child(light)
	light.owner = root

	var motes: GPUParticles3D = GPUParticles3D.new()
	motes.name = "CrystalMotes"
	motes.position = Vector3(0.0, 1.10, 0.0)
	motes.amount = 18
	motes.lifetime = 2.2
	var pmat: ParticleProcessMaterial = ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	pmat.emission_ring_radius = 0.65
	pmat.emission_ring_inner_radius = 0.25
	pmat.emission_ring_height = 0.2
	pmat.gravity = Vector3(0.0, 0.28, 0.0)
	pmat.initial_velocity_min = 0.12
	pmat.initial_velocity_max = 0.30
	pmat.color = Color(1.0, 0.85, 0.38)
	motes.process_material = pmat
	var qm: QuadMesh = QuadMesh.new()
	qm.size = Vector2(0.06, 0.06)
	var qmat: StandardMaterial3D = StandardMaterial3D.new()
	qmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	qmat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	qmat.albedo_color = Color(1.0, 0.88, 0.45, 0.90)
	qmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	qm.material = qmat
	motes.draw_pass_1 = qm
	root.add_child(motes)
	motes.owner = root

	var lbl: Label3D = Label3D.new()
	lbl.name = "PromptLabel"
	lbl.text = "[Enter] Cristal de Salvamento"
	lbl.position = Vector3(0.0, 2.35, 0.0)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.font_size = 34
	lbl.outline_size = 6
	lbl.modulate = Color("#ffd978")
	lbl.visible = false
	root.add_child(lbl)
	lbl.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/world/SaveCrystal.tscn")
	root.free()


func _make_backdrop(root: Control, owner_node: Node, alpha: float = 0.72) -> void:
	var bg: ColorRect = ColorRect.new()
	bg.name = "Backdrop"
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.color = Color(0.02, 0.025, 0.045, alpha)
	bg.mouse_filter = Control.MOUSE_FILTER_STOP
	root.add_child(bg)
	bg.owner = owner_node


func _build_save_load_menu() -> void:
	var theme_res: Theme = load(THEME_PATH) as Theme
	var root: Control = Control.new()
	root.name = "SaveLoadMenu"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = theme_res
	root.set_script(load("res://ui/SaveLoadMenu.gd"))
	_make_backdrop(root, root, 0.72)

	var cc: CenterContainer = CenterContainer.new()
	cc.name = "Center"
	cc.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(cc)
	cc.owner = root

	var panel: PanelContainer = PanelContainer.new()
	panel.name = "CenterPanel"
	panel.custom_minimum_size = Vector2(780, 470)
	cc.add_child(panel)
	panel.owner = root

	var mg: MarginContainer = MarginContainer.new()
	mg.name = "Margin"
	for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		mg.add_theme_constant_override(side, 20)
	panel.add_child(mg)
	mg.owner = root

	var vb: VBoxContainer = VBoxContainer.new()
	vb.name = "RootVBox"
	vb.add_theme_constant_override("separation", 12)
	mg.add_child(vb)
	vb.owner = root

	var title_lbl: Label = Label.new()
	title_lbl.name = "TitleLabel"
	title_lbl.text = "CRISTAL DE SALVAMENTO"
	title_lbl.add_theme_font_size_override("font_size", 24)
	title_lbl.add_theme_color_override("font_color", Color("#e6c878"))
	vb.add_child(title_lbl)
	title_lbl.owner = root

	var status_lbl: Label = Label.new()
	status_lbl.name = "StatusLabel"
	status_lbl.text = "Escolha um slot:"
	status_lbl.add_theme_color_override("font_color", Color("#c8bfa8"))
	vb.add_child(status_lbl)
	status_lbl.owner = root

	var slots_box: VBoxContainer = VBoxContainer.new()
	slots_box.name = "SlotsBox"
	slots_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	slots_box.add_theme_constant_override("separation", 10)
	vb.add_child(slots_box)
	slots_box.owner = root

	var crow: HBoxContainer = HBoxContainer.new()
	crow.name = "ConfirmRow"
	crow.visible = false
	crow.add_theme_constant_override("separation", 12)
	vb.add_child(crow)
	crow.owner = root

	var clbl: Label = Label.new()
	clbl.name = "ConfirmLabel"
	clbl.text = "Sobrescrever Slot?"
	clbl.add_theme_color_override("font_color", Color("#ffcf66"))
	clbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	crow.add_child(clbl)
	clbl.owner = root

	var byes: Button = Button.new()
	byes.name = "BtnConfirmYes"
	byes.text = "Sim, Sobrescrever"
	byes.custom_minimum_size = Vector2(160, 34)
	crow.add_child(byes)
	byes.owner = root

	var bno: Button = Button.new()
	bno.name = "BtnConfirmNo"
	bno.text = "Não"
	bno.custom_minimum_size = Vector2(100, 34)
	crow.add_child(bno)
	bno.owner = root

	var frow: HBoxContainer = HBoxContainer.new()
	frow.name = "FooterRow"
	vb.add_child(frow)
	frow.owner = root

	var sp: Control = Control.new()
	sp.name = "Spacer"
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	frow.add_child(sp)
	sp.owner = root

	var bclose: Button = Button.new()
	bclose.name = "BtnClose"
	bclose.text = "Fechar [Esc]"
	bclose.custom_minimum_size = Vector2(150, 36)
	frow.add_child(bclose)
	bclose.owner = root

	# Note: Build helper reparented CenterPanel under Center -> fix node path in script!
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	cc.remove_child(panel)
	root.remove_child(cc)
	cc.free()

	var cwrap: CenterContainer = CenterContainer.new()
	cwrap.name = "CenterContainer"
	cwrap.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(cwrap)
	cwrap.owner = root
	cwrap.add_child(panel)
	_set_owner_recursive(panel, root)

	#Wait: SaveLoadMenu.gd references $CenterPanel/... so let's reparent CenterPanel directly centered on root?
	# Even cleaner: anchor CenterPanel directly with PRESET_CENTER so path is $CenterPanel/Margin/RootVBox!
	cwrap.remove_child(panel)
	root.remove_child(cwrap)
	cwrap.free()
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.offset_left = -390
	panel.offset_right = 390
	panel.offset_top = -235
	panel.offset_bottom = 235
	root.add_child(panel)
	panel.owner = root
	_set_owner_recursive(panel, root)

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://ui/SaveLoadMenu.tscn")
	root.free()


func _build_options_menu() -> void:
	var theme_res: Theme = load(THEME_PATH) as Theme
	var root: Control = Control.new()
	root.name = "OptionsMenu"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = theme_res
	root.set_script(load("res://ui/OptionsMenu.gd"))
	_make_backdrop(root, root, 0.72)

	var panel: PanelContainer = PanelContainer.new()
	panel.name = "CenterPanel"
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.offset_left = -320
	panel.offset_right = 320
	panel.offset_top = -205
	panel.offset_bottom = 205
	root.add_child(panel)
	panel.owner = root

	var mg: MarginContainer = MarginContainer.new()
	mg.name = "Margin"
	for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		mg.add_theme_constant_override(side, 22)
	panel.add_child(mg)
	mg.owner = root

	var vb: VBoxContainer = VBoxContainer.new()
	vb.name = "VBox"
	vb.add_theme_constant_override("separation", 14)
	mg.add_child(vb)
	vb.owner = root

	var title_lbl: Label = Label.new()
	title_lbl.name = "TitleLabel"
	title_lbl.text = "OPÇÕES DO SISTEMA"
	title_lbl.add_theme_font_size_override("font_size", 24)
	title_lbl.add_theme_color_override("font_color", Color("#e6c878"))
	vb.add_child(title_lbl)
	title_lbl.owner = root

	for s_cfg: Array in [
		["MasterRow", "Volume Geral (Master):", "MasterSlider", "MasterValue"],
		["BGMRow", "Música (BGM):", "BGMSlider", "BGMValue"],
		["SFXRow", "Efeitos Sonoros (SFX):", "SFXSlider", "SFXValue"],
	]:
		var row: HBoxContainer = HBoxContainer.new()
		row.name = str(s_cfg[0])
		row.add_theme_constant_override("separation", 12)
		vb.add_child(row)
		row.owner = root

		var l: Label = Label.new()
		l.name = "Label"
		l.text = str(s_cfg[1])
		l.custom_minimum_size = Vector2(210, 0)
		row.add_child(l)
		l.owner = root

		var sl: HSlider = HSlider.new()
		sl.name = str(s_cfg[2])
		sl.min_value = 0.0
		sl.max_value = 100.0
		sl.step = 5.0
		sl.value = 85.0
		sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(sl)
		sl.owner = root

		var vl: Label = Label.new()
		vl.name = str(s_cfg[3])
		vl.text = "85%"
		vl.custom_minimum_size = Vector2(54, 0)
		vl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		vl.add_theme_color_override("font_color", Color("#e6c878"))
		row.add_child(vl)
		vl.owner = root

	for b_cfg: Array in [
		["QualityRow", "Qualidade Gráfica:", "BtnQuality", "Ultra (SDFGI + SSR + Névoa)"],
		["CameraRow", "Câmera Padrão:", "BtnCamera", "HD-2D Clássico"],
	]:
		var row2: HBoxContainer = HBoxContainer.new()
		row2.name = str(b_cfg[0])
		row2.add_theme_constant_override("separation", 12)
		vb.add_child(row2)
		row2.owner = root

		var l2: Label = Label.new()
		l2.name = "Label"
		l2.text = str(b_cfg[1])
		l2.custom_minimum_size = Vector2(210, 0)
		row2.add_child(l2)
		l2.owner = root

		var bt: Button = Button.new()
		bt.name = str(b_cfg[2])
		bt.text = str(b_cfg[3])
		bt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row2.add_child(bt)
		bt.owner = root

	var sep: HSeparator = HSeparator.new()
	sep.name = "Sep"
	vb.add_child(sep)
	sep.owner = root

	var bback: Button = Button.new()
	bback.name = "BtnBack"
	bback.text = "Salvar e Voltar [Esc]"
	bback.custom_minimum_size = Vector2(0, 38)
	vb.add_child(bback)
	bback.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://ui/OptionsMenu.tscn")
	root.free()


func _build_pause_menu() -> void:
	var theme_res: Theme = load(THEME_PATH) as Theme
	var root: Control = Control.new()
	root.name = "PauseMenu"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = theme_res
	root.set_script(load("res://ui/PauseMenu.gd"))
	_make_backdrop(root, root, 0.65)

	var panel: PanelContainer = PanelContainer.new()
	panel.name = "CenterPanel"
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.offset_left = -180
	panel.offset_right = 180
	panel.offset_top = -150
	panel.offset_bottom = 150
	root.add_child(panel)
	panel.owner = root

	var mg: MarginContainer = MarginContainer.new()
	mg.name = "Margin"
	for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		mg.add_theme_constant_override(side, 20)
	panel.add_child(mg)
	mg.owner = root

	var vb: VBoxContainer = VBoxContainer.new()
	vb.name = "VBox"
	vb.add_theme_constant_override("separation", 10)
	mg.add_child(vb)
	vb.owner = root

	var tlbl: Label = Label.new()
	tlbl.name = "TitleLabel"
	tlbl.text = "JOGO PAUSADO"
	tlbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	tlbl.add_theme_font_size_override("font_size", 22)
	tlbl.add_theme_color_override("font_color", Color("#e6c878"))
	vb.add_child(tlbl)
	tlbl.owner = root

	var sep: HSeparator = HSeparator.new()
	sep.name = "Sep"
	vb.add_child(sep)
	sep.owner = root

	for binfo: Array in [
		["BtnResume", "Retomar [Esc]"],
		["BtnLoad", "Carregar Jogo"],
		["BtnOptions", "Opções"],
		["BtnTitle", "Voltar à Tela Título"],
	]:
		var btn: Button = Button.new()
		btn.name = str(binfo[0])
		btn.text = str(binfo[1])
		btn.custom_minimum_size = Vector2(0, 38)
		vb.add_child(btn)
		btn.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://ui/PauseMenu.tscn")
	root.free()


func _build_title_screen() -> void:
	var theme_res: Theme = load(THEME_PATH) as Theme
	var root: Node3D = Node3D.new()
	root.name = "TitleScreen"
	root.set_script(load("res://scenes/ui/TitleScreen.gd"))

	var mount: Node3D = Node3D.new()
	mount.name = "DioramaMount"
	root.add_child(mount)
	mount.owner = root

	var cam: Camera3D = Camera3D.new()
	cam.name = "TitleCamera"
	cam.fov = 34.0
	cam.position = Vector3(1.5, 5.6, 11.2)
	cam.current = true
	root.add_child(cam)
	cam.owner = root

	var canvas: CanvasLayer = CanvasLayer.new()
	canvas.name = "CanvasLayer"
	canvas.layer = 10
	root.add_child(canvas)
	canvas.owner = root

	var ui_root: Control = Control.new()
	ui_root.name = "Root"
	ui_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	ui_root.theme = theme_res
	canvas.add_child(ui_root)
	ui_root.owner = root

	var vig: ColorRect = ColorRect.new()
	vig.name = "VignetteOverlay"
	vig.set_anchors_preset(Control.PRESET_FULL_RECT)
	vig.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sh_mat: ShaderMaterial = ShaderMaterial.new()
	sh_mat.shader = load("res://shaders/vignette.gdshader") as Shader
	vig.material = sh_mat
	ui_root.add_child(vig)
	vig.owner = root

	var logo_box: VBoxContainer = VBoxContainer.new()
	logo_box.name = "LogoBox"
	logo_box.set_anchors_preset(Control.PRESET_TOP_WIDE)
	logo_box.offset_top = 56
	logo_box.offset_bottom = 225
	logo_box.add_theme_constant_override("separation", 8)
	ui_root.add_child(logo_box)
	logo_box.owner = root

	var main_title: Label = Label.new()
	main_title.name = "MainTitle"
	main_title.text = "DARK WORLD"
	main_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	main_title.add_theme_font_size_override("font_size", 64)
	main_title.add_theme_color_override("font_color", Color("#f3d98b"))
	main_title.add_theme_color_override("font_outline_color", Color(0.02, 0.02, 0.05, 0.96))
	main_title.add_theme_constant_override("outline_size", 8)
	main_title.add_theme_color_override("font_shadow_color", Color(0.0, 0.0, 0.0, 0.78))
	main_title.add_theme_constant_override("shadow_offset_x", 0)
	main_title.add_theme_constant_override("shadow_offset_y", 5)
	logo_box.add_child(main_title)
	main_title.owner = root

	var line_cc: CenterContainer = CenterContainer.new()
	line_cc.name = "OrnamentCenter"
	logo_box.add_child(line_cc)
	line_cc.owner = root

	var line: ColorRect = ColorRect.new()
	line.name = "OrnamentLine"
	line.custom_minimum_size = Vector2(460, 2)
	line.color = Color("#e6c878")
	line_cc.add_child(line)
	line.owner = root

	var sub_title: Label = Label.new()
	sub_title.name = "SubTitle"
	sub_title.text = "CHRONICLES OF VALENFORT — HD-2D"
	sub_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub_title.add_theme_font_size_override("font_size", 19)
	sub_title.add_theme_color_override("font_color", Color("#e5decb"))
	sub_title.add_theme_color_override("font_outline_color", Color(0.02, 0.02, 0.05, 0.92))
	sub_title.add_theme_constant_override("outline_size", 4)
	logo_box.add_child(sub_title)
	sub_title.owner = root

	var menu_panel: PanelContainer = PanelContainer.new()
	menu_panel.name = "MenuPanel"
	menu_panel.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	menu_panel.offset_left = -210
	menu_panel.offset_right = 210
	menu_panel.offset_top = -312
	menu_panel.offset_bottom = -64
	ui_root.add_child(menu_panel)
	menu_panel.owner = root

	var m_mg: MarginContainer = MarginContainer.new()
	m_mg.name = "Margin"
	for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		m_mg.add_theme_constant_override(side, 16)
	menu_panel.add_child(m_mg)
	m_mg.owner = root

	var m_vb: VBoxContainer = VBoxContainer.new()
	m_vb.name = "VBox"
	m_vb.add_theme_constant_override("separation", 8)
	m_mg.add_child(m_vb)
	m_vb.owner = root

	for mbtn: Array in [
		["BtnContinue", "Continuar"],
		["BtnNewGame", "Novo Jogo"],
		["BtnLoad", "Carregar Jogo"],
		["BtnOptions", "Opções"],
		["BtnQuit", "Sair"],
	]:
		var btn: Button = Button.new()
		btn.name = str(mbtn[0])
		btn.text = str(mbtn[1])
		btn.custom_minimum_size = Vector2(0, 38)
		m_vb.add_child(btn)
		btn.owner = root

	var fbar: PanelContainer = PanelContainer.new()
	fbar.name = "FooterBar"
	fbar.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	fbar.offset_left = 24
	fbar.offset_right = -24
	fbar.offset_top = -42
	fbar.offset_bottom = -10
	ui_root.add_child(fbar)
	fbar.owner = root

	var fh: HBoxContainer = HBoxContainer.new()
	fh.name = "FooterHBox"
	fbar.add_child(fh)
	fh.owner = root

	var clbl: Label = Label.new()
	clbl.name = "ControlsLabel"
	clbl.text = "  v1.0 Vertical Slice   |   [Setas / Mouse] Navegar   |   [Enter] Confirmar"
	clbl.add_theme_color_override("font_color", Color("#c8bfa8"))
	clbl.add_theme_font_size_override("font_size", 13)
	clbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fh.add_child(clbl)
	clbl.owner = root

	var mlbl: Label = Label.new()
	mlbl.name = "MusicLabel"
	mlbl.text = "♪ Tema: Chronicles of Valenfort  "
	mlbl.add_theme_color_override("font_color", Color("#e6c878"))
	mlbl.add_theme_font_size_override("font_size", 13)
	mlbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	fh.add_child(mlbl)
	mlbl.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/ui/TitleScreen.tscn")
	root.free()
