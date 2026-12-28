@tool
extends Node

const THEME_PATH: String = "res://ui/hd2d_theme.tres"


func run() -> void:
	_build_colosseum_menu()
	_build_colosseum_arena()
	print("[OK] Built Colosseum Expansion (ColosseumMenu.tscn & ColosseumArena.tscn).")


func _set_owner_recursive(node: Node, root: Node) -> void:
	for c: Node in node.get_children():
		c.owner = root
		_set_owner_recursive(c, root)


func _spawn_glb(parent: Node3D, root: Node, path: String, node_name: String, pos: Vector3, rot_deg: Vector3 = Vector3.ZERO) -> Node3D:
	var inst: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	inst.name = node_name
	inst.position = pos
	inst.rotation_degrees = rot_deg
	parent.add_child(inst)
	inst.owner = root
	return inst


func _build_colosseum_menu() -> void:
	var theme_res: Theme = load(THEME_PATH) as Theme
	var root: Control = Control.new()
	root.name = "ColosseumMenu"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = theme_res
	root.set_script(load("res://ui/ColosseumMenu.gd"))

	var bg: ColorRect = ColorRect.new()
	bg.name = "Backdrop"
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.color = Color(0.02, 0.02, 0.04, 0.72)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(bg)
	bg.owner = root

	var main_p: PanelContainer = PanelContainer.new()
	main_p.name = "MainPanel"
	main_p.set_anchors_preset(Control.PRESET_CENTER)
	main_p.offset_left = -520
	main_p.offset_right = 520
	main_p.offset_top = -310
	main_p.offset_bottom = 310
	root.add_child(main_p)
	main_p.owner = root

	var mg: MarginContainer = MarginContainer.new()
	mg.name = "Margin"
	for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		mg.add_theme_constant_override(side, 18)
	main_p.add_child(mg)
	mg.owner = root

	var rvb: VBoxContainer = VBoxContainer.new()
	rvb.name = "RootVBox"
	rvb.add_theme_constant_override("separation", 10)
	mg.add_child(rvb)
	rvb.owner = root

	var hrow: HBoxContainer = HBoxContainer.new()
	hrow.name = "HeaderRow"
	rvb.add_child(hrow)
	hrow.owner = root

	var htitle: Label = Label.new()
	htitle.name = "TitleLabel"
	htitle.text = "COLISEU DOS CAMPEÕES"
	htitle.add_theme_font_size_override("font_size", 24)
	htitle.add_theme_color_override("font_color", Color("#e6c878"))
	htitle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hrow.add_child(htitle)
	htitle.owner = root

	var rlbl: Label = Label.new()
	rlbl.name = "RankLabel"
	rlbl.text = "Rank: Desafiante  |  Chefes: 0 / 6"
	rlbl.add_theme_font_size_override("font_size", 16)
	rlbl.add_theme_color_override("font_color", Color("#7ce8ff"))
	hrow.add_child(rlbl)
	rlbl.owner = root

	var cols: HBoxContainer = HBoxContainer.new()
	cols.name = "Columns"
	cols.size_flags_vertical = Control.SIZE_EXPAND_FILL
	cols.add_theme_constant_override("separation", 16)
	rvb.add_child(cols)
	cols.owner = root

	# Left Column: Boss Match List
	var lpanel: PanelContainer = PanelContainer.new()
	lpanel.name = "LeftPanel"
	lpanel.custom_minimum_size = Vector2(430, 0)
	cols.add_child(lpanel)
	lpanel.owner = root

	var lmg: MarginContainer = MarginContainer.new()
	lmg.name = "LeftMargin"
	for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		lmg.add_theme_constant_override(side, 12)
	lpanel.add_child(lmg)
	lmg.owner = root

	var lvb: VBoxContainer = VBoxContainer.new()
	lvb.name = "LeftVBox"
	lvb.add_theme_constant_override("separation", 8)
	lmg.add_child(lvb)
	lvb.owner = root

	var lsub: Label = Label.new()
	lsub.name = "MatchesSubLabel"
	lsub.text = "DESAFIOS DO COLISEU"
	lsub.add_theme_color_override("font_color", Color("#c8bfa8"))
	lvb.add_child(lsub)
	lsub.owner = root

	var mscroll: ScrollContainer = ScrollContainer.new()
	mscroll.name = "MatchesScroll"
	mscroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	lvb.add_child(mscroll)
	mscroll.owner = root

	var mlist: VBoxContainer = VBoxContainer.new()
	mlist.name = "MatchesList"
	mlist.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mlist.add_theme_constant_override("separation", 8)
	mscroll.add_child(mlist)
	mlist.owner = root

	# Right Column: Parchment Wanted/Arena Poster
	var ppanel: PanelContainer = PanelContainer.new()
	ppanel.name = "PosterPanel"
	ppanel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var pstyle: StyleBoxTexture = StyleBoxTexture.new()
	if ResourceLoader.exists("res://assets/ui/arena_poster_bg.png"):
		pstyle.texture = load("res://assets/ui/arena_poster_bg.png") as Texture2D
	ppanel.add_theme_stylebox_override("panel", pstyle)
	cols.add_child(ppanel)
	ppanel.owner = root

	var pmg: MarginContainer = MarginContainer.new()
	pmg.name = "PosterMargin"
	pmg.add_theme_constant_override("margin_left", 28)
	pmg.add_theme_constant_override("margin_right", 28)
	pmg.add_theme_constant_override("margin_top", 26)
	pmg.add_theme_constant_override("margin_bottom", 22)
	ppanel.add_child(pmg)
	pmg.owner = root

	var pvb: VBoxContainer = VBoxContainer.new()
	pvb.name = "PosterVBox"
	pvb.add_theme_constant_override("separation", 6)
	pmg.add_child(pvb)
	pvb.owner = root

	var bname: Label = Label.new()
	bname.name = "BossNameLabel"
	bname.text = "GORGON BEHEMOTH"
	bname.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	bname.add_theme_font_size_override("font_size", 22)
	bname.add_theme_color_override("font_color", Color("#f6dea4"))
	pvb.add_child(bname)
	bname.owner = root

	var btitle: Label = Label.new()
	btitle.name = "BossTitleLabel"
	btitle.text = "Besta Blindada das Galerias"
	btitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	btitle.add_theme_font_size_override("font_size", 14)
	btitle.add_theme_color_override("font_color", Color("#3a2414"))
	pvb.add_child(btitle)
	btitle.owner = root

	var str_lbl: Label = Label.new()
	str_lbl.name = "StrengthLabel"
	str_lbl.text = "Força: ◆◆◆◆◇◇◇◇◇◇ (4/10)"
	str_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	str_lbl.add_theme_font_size_override("font_size", 16)
	str_lbl.add_theme_color_override("font_color", Color("#8a2018"))
	pvb.add_child(str_lbl)
	str_lbl.owner = root

	var pcenter: CenterContainer = CenterContainer.new()
	pcenter.name = "PortraitCenter"
	pcenter.custom_minimum_size = Vector2(0, 155)
	pvb.add_child(pcenter)
	pcenter.owner = root

	var prect: TextureRect = TextureRect.new()
	prect.name = "PortraitRect"
	prect.custom_minimum_size = Vector2(148, 148)
	prect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	prect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	prect.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	pcenter.add_child(prect)
	prect.owner = root

	var wrow: HBoxContainer = HBoxContainer.new()
	wrow.name = "WeakRow"
	wrow.alignment = BoxContainer.ALIGNMENT_CENTER
	wrow.add_theme_constant_override("separation", 6)
	pvb.add_child(wrow)
	wrow.owner = root

	var sh_lbl: Label = Label.new()
	sh_lbl.name = "ShieldsLabel"
	sh_lbl.text = "Escudos: 6   |   Fraquezas:"
	sh_lbl.add_theme_font_size_override("font_size", 14)
	sh_lbl.add_theme_color_override("font_color", Color("#3a2414"))
	wrow.add_child(sh_lbl)
	sh_lbl.owner = root

	var wicons: HBoxContainer = HBoxContainer.new()
	wicons.name = "WeakIcons"
	wicons.add_theme_constant_override("separation", 4)
	wrow.add_child(wicons)
	wicons.owner = root

	var d_lbl: RichTextLabel = RichTextLabel.new()
	d_lbl.name = "DescLabel"
	d_lbl.bbcode_enabled = true
	d_lbl.fit_content = true
	d_lbl.custom_minimum_size = Vector2(0, 56)
	d_lbl.add_theme_color_override("default_color", Color("#2a1a10"))
	d_lbl.add_theme_font_size_override("normal_font_size", 14)
	pvb.add_child(d_lbl)
	d_lbl.owner = root

	var rew_lbl: RichTextLabel = RichTextLabel.new()
	rew_lbl.name = "RewardsLabel"
	rew_lbl.bbcode_enabled = true
	rew_lbl.fit_content = true
	rew_lbl.custom_minimum_size = Vector2(0, 74)
	rew_lbl.add_theme_color_override("default_color", Color("#2a1a10"))
	rew_lbl.add_theme_font_size_override("normal_font_size", 14)
	pvb.add_child(rew_lbl)
	rew_lbl.owner = root

	# Footer
	var frow: HBoxContainer = HBoxContainer.new()
	frow.name = "FooterRow"
	rvb.add_child(frow)
	frow.owner = root

	var fhint: Label = Label.new()
	fhint.name = "HintLabel"
	fhint.text = "[Mouse / Setas] Selecionar Chefe   |   [Clique Esq. / Enter] Desafiar   |   [Clique Dir. / Esc] Fechar"
	fhint.add_theme_color_override("font_color", Color(0.80, 0.78, 0.72, 1.0))
	fhint.add_theme_font_size_override("font_size", 13)
	fhint.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	frow.add_child(fhint)
	fhint.owner = root

	var bclose: Button = Button.new()
	bclose.name = "BtnClose"
	bclose.text = "Fechar [Esc]"
	bclose.custom_minimum_size = Vector2(140, 34)
	frow.add_child(bclose)
	bclose.owner = root

	# Confirm Modal
	var cmodal: Control = Control.new()
	cmodal.name = "ConfirmModal"
	cmodal.set_anchors_preset(Control.PRESET_FULL_RECT)
	cmodal.visible = false
	root.add_child(cmodal)
	cmodal.owner = root

	var cbg: ColorRect = ColorRect.new()
	cbg.name = "Dim"
	cbg.set_anchors_preset(Control.PRESET_FULL_RECT)
	cbg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cbg.color = Color(0.01, 0.01, 0.03, 0.55)
	cmodal.add_child(cbg)
	cbg.owner = root

	var cp: PanelContainer = PanelContainer.new()
	cp.name = "CenterPanel"
	cp.set_anchors_preset(Control.PRESET_CENTER)
	cp.offset_left = -220
	cp.offset_right = 220
	cp.offset_top = -85
	cp.offset_bottom = 85
	cmodal.add_child(cp)
	cp.owner = root

	var cm: MarginContainer = MarginContainer.new()
	cm.name = "Margin"
	for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		cm.add_theme_constant_override(side, 18)
	cp.add_child(cm)
	cm.owner = root

	var cvb: VBoxContainer = VBoxContainer.new()
	cvb.name = "VBox"
	cvb.add_theme_constant_override("separation", 16)
	cm.add_child(cvb)
	cvb.owner = root

	var ctxt: Label = Label.new()
	ctxt.name = "ConfirmText"
	ctxt.text = "Iniciar combate?"
	ctxt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ctxt.add_theme_font_size_override("font_size", 17)
	ctxt.add_theme_color_override("font_color", Color("#e6c878"))
	cvb.add_child(ctxt)
	ctxt.owner = root

	var crow: HBoxContainer = HBoxContainer.new()
	crow.name = "BtnRow"
	crow.alignment = BoxContainer.ALIGNMENT_CENTER
	crow.add_theme_constant_override("separation", 18)
	cvb.add_child(crow)
	crow.owner = root

	var byes: Button = Button.new()
	byes.name = "BtnYes"
	byes.text = "Sim"
	byes.custom_minimum_size = Vector2(120, 36)
	crow.add_child(byes)
	byes.owner = root

	var bno: Button = Button.new()
	bno.name = "BtnNo"
	bno.text = "Não"
	bno.custom_minimum_size = Vector2(120, 36)
	crow.add_child(bno)
	bno.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://ui/ColosseumMenu.tscn")
	root.free()


func _add_slab(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, sz: Vector3, with_col: bool, is_cutaway: bool = false) -> void:
	if with_col:
		var sb: StaticBody3D = StaticBody3D.new()
		sb.name = node_name
		sb.position = pos
		var mi: MeshInstance3D = MeshInstance3D.new()
		mi.name = "%sMesh" % node_name
		var box: BoxMesh = BoxMesh.new()
		box.size = sz
		mi.mesh = box
		var cs: CollisionShape3D = CollisionShape3D.new()
		cs.name = "Collision"
		var sh: BoxShape3D = BoxShape3D.new()
		sh.size = sz
		cs.shape = sh
		sb.add_child(mi)
		sb.add_child(cs)
		parent.add_child(sb)
		sb.owner = owner_node
		mi.owner = owner_node
		cs.owner = owner_node
	else:
		var mi2: MeshInstance3D = MeshInstance3D.new()
		mi2.name = ("Cutaway_" + node_name) if is_cutaway else node_name
		mi2.position = pos
		var box2: BoxMesh = BoxMesh.new()
		box2.size = sz
		mi2.mesh = box2
		parent.add_child(mi2)
		mi2.owner = owner_node


func _build_colosseum_arena() -> void:
	var root: Node3D = Node3D.new()
	root.name = "ColosseumArena"
	root.set_script(load("res://scenes/world/ColosseumArena.gd"))

	var wenv: WorldEnvironment = WorldEnvironment.new()
	wenv.name = "WorldEnvironment"
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.05, 0.03, 0.06)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.22, 0.15, 0.16)
	env.ambient_light_energy = 0.36
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 0.92
	env.glow_enabled = true
	env.glow_hdr_threshold = 1.28
	env.glow_intensity = 0.32
	env.glow_bloom = 0.07
	env.ssao_enabled = true
	env.ssao_radius = 0.90
	env.ssao_intensity = 1.60
	wenv.environment = env
	root.add_child(wenv)
	wenv.owner = root

	# Shadow light 1 of 1 (SunLight casts crisp directional sunset shadows onto sand without OmniLight cubemap seams!)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.name = "SunLight"
	sun.rotation_degrees = Vector3(-42.0, 32.0, 0.0)
	sun.light_color = Color("#ffbe76")
	sun.light_energy = 1.05
	sun.shadow_enabled = true
	sun.shadow_bias = 0.05
	sun.shadow_normal_bias = 1.5
	root.add_child(sun)
	sun.owner = root

	# Arena central fill light (shadow_enabled = false avoids OmniLight cubemap seams across billboards)
	var arena_l: OmniLight3D = OmniLight3D.new()
	arena_l.name = "ArenaMainLight"
	arena_l.position = Vector3(0.0, 6.8, -0.5)
	arena_l.light_color = Color("#ffd494")
	arena_l.light_energy = 1.15
	arena_l.omni_range = 18.0
	arena_l.omni_attenuation = 1.45
	arena_l.shadow_enabled = false
	root.add_child(arena_l)
	arena_l.owner = root

	var geo: Node3D = Node3D.new()
	geo.name = "ArenaGeometry"
	root.add_child(geo)
	geo.owner = root

	# Sand Arena Floor + Dark Outer Cutaway Skirt
	_add_slab(geo, root, "ArenaSandFloor", Vector3(0.0, -0.25, 0.0), Vector3(26.0, 0.5, 22.0), true)
	_add_slab(geo, root, "SkirtSouth", Vector3(0.0, -0.1, 15.5), Vector3(44.0, 0.2, 9.0), false, true)
	_add_slab(geo, root, "SkirtSouthDrop", Vector3(0.0, -2.0, 11.1), Vector3(44.0, 4.0, 0.2), false, true)
	_add_slab(geo, root, "SkirtNorth", Vector3(0.0, -0.1, -16.0), Vector3(44.0, 0.2, 9.0), false, true)
	_add_slab(geo, root, "SkirtWest", Vector3(-17.5, -0.1, 0.0), Vector3(9.0, 0.2, 36.0), false, true)
	_add_slab(geo, root, "SkirtEast", Vector3(17.5, -0.1, 0.0), Vector3(9.0, 0.2, 36.0), false, true)

	# Monumental Arch Gate & Flanking Warrior Statues (North Back)
	_spawn_glb(geo, root, "res://assets/models/colosseum/colosseum_arch_gate.glb", "ArenaArchGate", Vector3(0.0, 0.0, -9.8))
	_spawn_glb(geo, root, "res://assets/models/colosseum/colosseum_statue.glb", "StatueWest", Vector3(-4.0, 0.0, -8.8), Vector3(0, 15, 0))
	_spawn_glb(geo, root, "res://assets/models/colosseum/colosseum_statue.glb", "StatueEast", Vector3(4.0, 0.0, -8.8), Vector3(0, -15, 0))

	# Modular Colosseum Walls + Alternating Red/Blue Banners + Bleachers
	var wall_cfg: Array[Array] = [
		["WallNW1", Vector3(-9.2, 0.0, -8.8), Vector3(0, 22, 0), true],
		["WallNW2", Vector3(-5.2, 0.0, -10.0), Vector3(0, 8, 0), false],
		["WallNE2", Vector3(5.2, 0.0, -10.0), Vector3(0, -8, 0), false],
		["WallNE1", Vector3(9.2, 0.0, -8.8), Vector3(0, -22, 0), true],
		["WallW1", Vector3(-11.2, 0.0, -4.5), Vector3(0, 78, 0), false],
		["WallW2", Vector3(-11.8, 0.0, 0.2), Vector3(0, 90, 0), true],
		["WallW3", Vector3(-11.2, 0.0, 4.8), Vector3(0, 102, 0), false],
		["WallE1", Vector3(11.2, 0.0, -4.5), Vector3(0, -78, 0), false],
		["WallE2", Vector3(11.8, 0.0, 0.2), Vector3(0, -90, 0), true],
		["WallE3", Vector3(11.2, 0.0, 4.8), Vector3(0, -102, 0), false],
	]
	for witem: Array in wall_cfg:
		var wpos: Vector3 = witem[1] as Vector3
		var wrot: Vector3 = witem[2] as Vector3
		_spawn_glb(geo, root, "res://assets/models/colosseum/colosseum_wall_segment.glb", str(witem[0]), wpos, wrot)
		var b_path: String = "res://assets/models/colosseum/colosseum_banner_red.glb" if bool(witem[3]) else "res://assets/models/colosseum/colosseum_banner_blue.glb"
		_spawn_glb(geo, root, b_path, "Banner_%s" % str(witem[0]), wpos + Vector3(0.0, 0.75, 0.0), wrot)

	for bitem: Array in [
		["BleacherNW", Vector3(-8.2, 0.0, -11.0), Vector3(0, 18, 0)],
		["BleacherNE", Vector3(8.2, 0.0, -11.0), Vector3(0, -18, 0)],
		["BleacherW", Vector3(-12.6, 0.0, -1.5), Vector3(0, 90, 0)],
		["BleacherW2", Vector3(-12.6, 0.0, 3.0), Vector3(0, 90, 0)],
		["BleacherE", Vector3(12.6, 0.0, -1.5), Vector3(0, -90, 0)],
		["BleacherE2", Vector3(12.6, 0.0, 3.0), Vector3(0, -90, 0)],
	]:
		_spawn_glb(geo, root, "res://assets/models/colosseum/colosseum_bleachers.glb", str(bitem[0]), bitem[1] as Vector3, bitem[2] as Vector3)

	# 4 Torch Braziers (shadow_enabled = false for UHD 630 performance)
	for br_idx: int in range(4):
		var br_pos: Vector3 = [
			Vector3(-6.2, 0.0, -6.8), Vector3(6.2, 0.0, -6.8),
			Vector3(-7.4, 0.0, 5.2), Vector3(7.4, 0.0, 5.2),
		][br_idx]
		_spawn_glb(geo, root, "res://assets/models/colosseum/colosseum_brazier.glb", "Brazier_%d" % br_idx, br_pos)
		var bl: OmniLight3D = OmniLight3D.new()
		bl.name = "BrazierLight_%d" % br_idx
		bl.set_script(load("res://scripts/world/FlickerLight.gd"))
		bl.set("base_energy", 1.15)
		bl.position = br_pos + Vector3(0.0, 1.9, 0.0)
		bl.light_color = Color("#ff8a30")
		bl.light_energy = 1.15
		bl.omni_range = 6.2
		bl.shadow_enabled = false
		geo.add_child(bl)
		bl.owner = root

	# 3 Soft Volumetric Diagonal God-Ray Cones (Fresnel + vertical fade shader, cast_shadow = OFF)
	var ray_shader: Shader = load("res://shaders/god_ray.gdshader") as Shader
	for r_idx: int in range(3):
		var ray: MeshInstance3D = MeshInstance3D.new()
		ray.name = "GodRay_%d" % r_idx
		var cyl: CylinderMesh = CylinderMesh.new()
		cyl.top_radius = 0.85
		cyl.bottom_radius = 2.8
		cyl.height = 13.0
		cyl.radial_segments = 24
		cyl.rings = 6
		cyl.cap_top = false
		cyl.cap_bottom = false
		ray.mesh = cyl
		ray.position = Vector3(-3.2 + float(r_idx) * 3.2, 5.6, -1.6)
		ray.rotation_degrees = Vector3(14.0, 0.0, -28.0)
		ray.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var rmat: ShaderMaterial = ShaderMaterial.new()
		rmat.shader = ray_shader
		rmat.set_shader_parameter("ray_color", Color(1.0, 0.80, 0.44))
		rmat.set_shader_parameter("ray_alpha", 0.12)
		rmat.set_shader_parameter("edge_power", 2.5)
		rmat.set_shader_parameter("dust_speed", 0.18 + float(r_idx) * 0.04)
		ray.material_override = rmat
		geo.add_child(ray)
		ray.owner = root

	# Grounded Arena Scuff & Contact AO Decals
	for ad_cfg: Array in [
		["Decal_ArenaScuff", Vector3(0.0, 0.0, -1.2), Vector3(11.5, 0.40, 9.0), "res://assets/textures/decals/decal_arena_scuff.png", Vector3.ZERO],
		["AO_Brazier0", Vector3(-6.2, 0.0, -6.8), Vector3(1.8, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_Brazier1", Vector3(6.2, 0.0, -6.8), Vector3(1.8, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_Brazier2", Vector3(-7.4, 0.0, 5.2), Vector3(1.8, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_Brazier3", Vector3(7.4, 0.0, 5.2), Vector3(1.8, 0.35, 1.8), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_StatueW", Vector3(-4.0, 0.0, -8.8), Vector3(2.2, 0.35, 2.2), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_StatueE", Vector3(4.0, 0.0, -8.8), Vector3(2.2, 0.35, 2.2), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_ArenaDesk", Vector3(-6.8, 0.0, 2.2), Vector3(2.4, 0.35, 3.0), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_HealCrystal", Vector3(4.8, 0.0, 4.4), Vector3(2.0, 0.35, 2.0), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_SaveCrystal", Vector3(6.6, 0.0, 4.4), Vector3(2.0, 0.35, 2.0), "res://assets/textures/decals/decal_ao_round.png", Vector3.ZERO],
		["AO_WallN", Vector3(0.0, 0.0, -9.4), Vector3(18.0, 0.35, 1.2), "res://assets/textures/decals/decal_ao_wall_seam.png", Vector3.ZERO],
		["AO_WallW", Vector3(-11.0, 0.0, 0.0), Vector3(13.0, 0.35, 1.2), "res://assets/textures/decals/decal_ao_wall_seam.png", Vector3(0, 90, 0)],
		["AO_WallE", Vector3(11.0, 0.0, 0.0), Vector3(13.0, 0.35, 1.2), "res://assets/textures/decals/decal_ao_wall_seam.png", Vector3(0, -90, 0)],
	]:
		var ad_tex: String = str(ad_cfg[3])
		if ResourceLoader.exists(ad_tex):
			var ad: Decal = Decal.new()
			ad.name = str(ad_cfg[0])
			ad.position = ad_cfg[1] as Vector3
			ad.size = ad_cfg[2] as Vector3
			ad.rotation_degrees = ad_cfg[4] as Vector3
			ad.texture_albedo = load(ad_tex) as Texture2D
			ad.albedo_mix = 0.85
			geo.add_child(ad)
			ad.owner = root

	# Golden Arena Dust Motes (soft radial texture, zero square artifacts!)
	var motes: GPUParticles3D = GPUParticles3D.new()
	motes.name = "ArenaDustMotes"
	motes.position = Vector3(0.0, 2.2, 0.0)
	motes.amount = 60
	motes.lifetime = 4.5
	var pmat: ParticleProcessMaterial = ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pmat.emission_box_extents = Vector3(9.0, 2.0, 8.0)
	pmat.gravity = Vector3(0.0, 0.08, 0.0)
	pmat.initial_velocity_min = 0.05
	pmat.initial_velocity_max = 0.16
	var m_grad: Gradient = Gradient.new()
	m_grad.set_color(0, Color(1.0, 0.86, 0.45, 0.0))
	m_grad.add_point(0.30, Color(1.0, 0.88, 0.50, 0.46))
	m_grad.add_point(0.75, Color(1.0, 0.82, 0.42, 0.30))
	m_grad.set_color(m_grad.get_point_count() - 1, Color(1.0, 0.80, 0.40, 0.0))
	var m_gtex: GradientTexture1D = GradientTexture1D.new()
	m_gtex.gradient = m_grad
	pmat.color_ramp = m_gtex
	motes.process_material = pmat
	var qm: QuadMesh = QuadMesh.new()
	qm.size = Vector2(0.11, 0.11)
	var qmat: StandardMaterial3D = StandardMaterial3D.new()
	qmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	qmat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	qmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	qmat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	qmat.vertex_color_use_as_albedo = true
	if ResourceLoader.exists("res://assets/textures/vfx/soft_mote.png"):
		qmat.albedo_texture = load("res://assets/textures/vfx/soft_mote.png") as Texture2D
	qm.material = qmat
	motes.draw_pass_1 = qm
	geo.add_child(motes)
	motes.owner = root

	# Registration Desk Prop (placed along SW flank clear of BattleCamera frustum) & Sculpted Flank Exit Arch
	_spawn_glb(geo, root, "res://assets/models/colosseum/arena_desk_board.glb", "ArenaDeskProp", Vector3(-6.8, 0.0, 2.2), Vector3(0, 72, 0))
	_spawn_glb(geo, root, "res://assets/models/colosseum/colosseum_exit_arch.glb", "SouthExitArch", Vector3(-6.8, 0.0, 6.2), Vector3(0, 56, 0))

	# Animated Spectator Crowd
	var crowd: Node3D = Node3D.new()
	crowd.name = "ArenaCrowd"
	crowd.set_script(load("res://scenes/world/ArenaCrowd.gd"))
	root.add_child(crowd)
	crowd.owner = root

	# BattleArena (centered on sand floor!)
	var arena: Node3D = Node3D.new()
	arena.name = "BattleArena"
	arena.position = Vector3(0.0, 0.0, -1.2)
	root.add_child(arena)
	arena.owner = root
	for m_pair: Array in [
		["HeroSlot0", Vector3(2.25, 0.0, -1.75)],
		["HeroSlot1", Vector3(3.05, 0.0, -0.55)],
		["HeroSlot2", Vector3(3.85, 0.0, 0.65)],
		["HeroSlot3", Vector3(4.65, 0.0, 1.85)],
		["EnemySlot0", Vector3(-3.1, 0.0, -0.1)],
		["EnemySlot1", Vector3(-1.5, 0.0, -1.7)],
		["EnemySlot2", Vector3(-1.5, 0.0, 1.5)],
		["BattleCameraAnchor", Vector3(0.1, 4.6, 11.4)],
	]:
		var mk: Marker3D = Marker3D.new()
		mk.name = str(m_pair[0])
		mk.position = m_pair[1] as Vector3
		arena.add_child(mk)
		mk.owner = root

	var spawns: Node3D = Node3D.new()
	spawns.name = "SpawnPoints"
	root.add_child(spawns)
	spawns.owner = root
	var sp_ent: Marker3D = Marker3D.new()
	sp_ent.name = "spawn_entrance"
	sp_ent.position = Vector3(0.0, 0.06, 5.4)
	spawns.add_child(sp_ent)
	sp_ent.owner = root

	# Interactables: Master NPC, Healing Crystal, Save Crystal, South Exit Portal
	var inter: Node3D = Node3D.new()
	inter.name = "Interactables"
	root.add_child(inter)
	inter.owner = root

	var master: StaticBody3D = (load("res://scenes/characters/NPC.tscn") as PackedScene).instantiate() as StaticBody3D
	master.name = "NPC_ArenaMaster"
	master.position = Vector3(-5.8, 0.0, 2.2)
	master.set("npc_name", "Mestre da Arena")
	master.set("sprite_key", "npc_guard")
	master.set("interaction_type", "colosseum")
	var mp: Label3D = master.get_node_or_null("PromptLabel") as Label3D
	if mp != null:
		mp.text = "[Enter] Desafiar Coliseu"
	inter.add_child(master)
	master.owner = root

	var h_crys: Area3D = (load("res://scenes/dungeon/HealingCrystal.tscn") as PackedScene).instantiate() as Area3D
	h_crys.name = "HealingCrystal"
	h_crys.position = Vector3(4.8, 0.0, 4.4)
	inter.add_child(h_crys)
	h_crys.owner = root

	if ResourceLoader.exists("res://scenes/world/SaveCrystal.tscn"):
		var s_crys: Area3D = (load("res://scenes/world/SaveCrystal.tscn") as PackedScene).instantiate() as Area3D
		s_crys.name = "SaveCrystal"
		s_crys.position = Vector3(6.6, 0.0, 4.4)
		inter.add_child(s_crys)
		s_crys.owner = root

	var dp: Area3D = (load("res://scenes/world/DoorPortal.tscn") as PackedScene).instantiate() as Area3D
	dp.name = "PortalToValenfort"
	dp.position = Vector3(-5.9, 0.0, 5.8)
	dp.set("target_scene", "res://scenes/world/MainWorld.tscn")
	dp.set("target_spawn_id", "spawn_south_gate")
	dp.set("prompt_text", "[Enter] Retornar a Valenfort")
	inter.add_child(dp)
	dp.owner = root

	var bm: Node = Node.new()
	bm.name = "BattleManager"
	bm.set_script(load("res://scenes/battle/BattleManager.gd"))
	root.add_child(bm)
	bm.owner = root

	var player: Node3D = (load("res://scenes/characters/Player.tscn") as PackedScene).instantiate() as Node3D
	player.name = "Player"
	player.position = sp_ent.position
	root.add_child(player)
	player.owner = root

	var cam: Camera3D = Camera3D.new()
	cam.name = "HD2DCamera"
	cam.set_script(load("res://scenes/characters/HD2DCamera.gd"))
	cam.set("follow_offset", Vector3(0.0, 5.8, 12.2))
	cam.set("base_rotation_deg", Vector3(-25.5, 0.0, 0.0))
	cam.set("target_path", NodePath("../Player"))
	cam.current = true
	root.add_child(cam)
	cam.owner = root

	var ui_layer: CanvasLayer = CanvasLayer.new()
	ui_layer.name = "UILayer"
	root.add_child(ui_layer)
	ui_layer.owner = root
	for upath: String in [
		"res://ui/BattleHUD.tscn",
		"res://ui/EquipmentMenu.tscn",
		"res://ui/ShopMenu.tscn",
		"res://ui/WorldMap.tscn",
		"res://ui/ColosseumMenu.tscn",
		"res://ui/NotificationPopup.tscn",
		"res://ui/DebugOverlay.tscn",
	]:
		var uinst: Control = (load(upath) as PackedScene).instantiate() as Control
		ui_layer.add_child(uinst)
		uinst.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/world/ColosseumArena.tscn")
	root.free()
