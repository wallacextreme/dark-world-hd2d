extends RefCounted


func run() -> void:
	var theme: Theme = load("res://ui/hd2d_theme.tres") as Theme
	_build_door_portal()
	_build_treasure_chest()
	_build_shop_menu(theme)
	_build_world_map(theme)
	_build_interior_inn()
	_build_interior_blacksmith()
	_build_interior_library()
	_build_outskirts_road()
	print("[OK] Built all Sprint 3 scenes (Portals, Chest, ShopMenu, WorldMap, 3 Interiors, OutskirtsRoad).")


func _set_owner_recursive(node: Node, owner_node: Node) -> void:
	node.owner = owner_node
	for c: Node in node.get_children():
		_set_owner_recursive(c, owner_node)


func _spawn_glb(parent: Node3D, owner_node: Node, path: String, node_name: String, pos: Vector3, rot_deg: Vector3 = Vector3.ZERO, scale_vec: Vector3 = Vector3.ONE) -> Node3D:
	var scene: PackedScene = load(path) as PackedScene
	var inst: Node3D = scene.instantiate() as Node3D
	inst.name = node_name
	inst.position = pos
	inst.rotation_degrees = rot_deg
	inst.scale = scale_vec
	parent.add_child(inst)
	inst.owner = owner_node
	return inst


func _add_slab(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, sz: Vector3, mat: Material, with_col: bool = true) -> void:
	if with_col:
		var sb: StaticBody3D = StaticBody3D.new()
		sb.name = node_name
		sb.position = pos
		var mi: MeshInstance3D = MeshInstance3D.new()
		mi.name = "%sMesh" % node_name
		var box: BoxMesh = BoxMesh.new()
		box.size = sz
		mi.mesh = box
		mi.material_override = mat
		var cs: CollisionShape3D = CollisionShape3D.new()
		cs.name = "Collision"
		var shape: BoxShape3D = BoxShape3D.new()
		shape.size = sz
		cs.shape = shape
		sb.add_child(mi)
		sb.add_child(cs)
		parent.add_child(sb)
		sb.owner = owner_node
		mi.owner = owner_node
		cs.owner = owner_node
	else:
		var mi2: MeshInstance3D = MeshInstance3D.new()
		mi2.name = node_name
		mi2.position = pos
		var box2: BoxMesh = BoxMesh.new()
		box2.size = sz
		mi2.mesh = box2
		mi2.material_override = mat
		parent.add_child(mi2)
		mi2.owner = owner_node


func _add_wall_blocker(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, sz: Vector3) -> void:
	var sb: StaticBody3D = StaticBody3D.new()
	sb.name = node_name
	sb.position = pos
	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "Collision"
	var sh: BoxShape3D = BoxShape3D.new()
	sh.size = sz
	cs.shape = sh
	sb.add_child(cs)
	parent.add_child(sb)
	sb.owner = owner_node
	cs.owner = owner_node


func _make_prompt_label(txt: String, y: float = 1.65) -> Label3D:
	var lbl: Label3D = Label3D.new()
	lbl.name = "PromptLabel"
	lbl.text = txt
	lbl.position = Vector3(0.0, y, 0.0)
	lbl.visible = false
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.font_size = 24
	lbl.pixel_size = 0.0085
	lbl.modulate = Color("#f5d061")
	lbl.outline_modulate = Color(0.04, 0.05, 0.08, 0.95)
	lbl.outline_size = 6
	lbl.no_depth_test = true
	lbl.render_priority = 10
	return lbl


func _build_door_portal() -> void:
	var root: Area3D = Area3D.new()
	root.name = "DoorPortal"
	root.set_script(load("res://scenes/world/DoorPortal.gd"))

	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "CollisionShape3D"
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(1.8, 2.0, 1.6)
	cs.shape = box
	cs.position = Vector3(0.0, 1.0, 0.0)
	root.add_child(cs)
	cs.owner = root

	var lbl: Label3D = _make_prompt_label("[Enter] Entrar", 1.85)
	root.add_child(lbl)
	lbl.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/world/DoorPortal.tscn")
	root.free()


func _build_treasure_chest() -> void:
	var root: Area3D = Area3D.new()
	root.name = "TreasureChest"
	root.set_script(load("res://scenes/world/TreasureChest.gd"))

	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "CollisionShape3D"
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 1.5
	cs.shape = sph
	cs.position = Vector3(0.0, 0.4, 0.0)
	root.add_child(cs)
	cs.owner = root

	var model: Node3D = (load("res://assets/models/interiors/treasure_chest.glb") as PackedScene).instantiate() as Node3D
	model.name = "ChestModel"
	root.add_child(model)
	model.owner = root

	var lbl: Label3D = _make_prompt_label("[Enter / Clique] Abrir Baú", 1.35)
	root.add_child(lbl)
	lbl.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/world/TreasureChest.tscn")
	root.free()


func _build_shop_menu(theme: Theme) -> void:
	var root: Control = Control.new()
	root.name = "ShopMenu"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = theme
	root.set_script(load("res://ui/ShopMenu.gd"))

	var dim: ColorRect = ColorRect.new()
	dim.name = "Backdrop"
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dim.color = Color(0.02, 0.03, 0.05, 0.58)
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
	header.text = "FORJA MAGITEK DE BORIN   |   Ouro: 600 G"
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

	var left: VBoxContainer = VBoxContainer.new()
	left.name = "LeftCol"
	left.custom_minimum_size = Vector2(320, 0)
	left.add_theme_constant_override("separation", 8)
	cols.add_child(left)
	left.owner = root

	var lt: Label = Label.new()
	lt.name = "LeftTitle"
	lt.text = "Equipamentos à Venda"
	lt.add_theme_color_override("font_color", Color("#c8bfa8"))
	left.add_child(lt)
	lt.owner = root

	var scroll: ScrollContainer = ScrollContainer.new()
	scroll.name = "ItemScroll"
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_child(scroll)
	scroll.owner = root

	var sbtns: VBoxContainer = VBoxContainer.new()
	sbtns.name = "ShopButtons"
	sbtns.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sbtns.add_theme_constant_override("separation", 6)
	scroll.add_child(sbtns)
	sbtns.owner = root

	var center: VBoxContainer = VBoxContainer.new()
	center.name = "CenterCol"
	center.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	center.add_theme_constant_override("separation", 8)
	cols.add_child(center)
	center.owner = root

	var htoggle: Button = Button.new()
	htoggle.name = "HeroToggleButton"
	htoggle.text = "Comparar com: Vael [Tab]"
	center.add_child(htoggle)
	htoggle.owner = root

	var prev_lbl: RichTextLabel = RichTextLabel.new()
	prev_lbl.name = "PreviewLabel"
	prev_lbl.bbcode_enabled = true
	prev_lbl.size_flags_vertical = Control.SIZE_EXPAND_FILL
	center.add_child(prev_lbl)
	prev_lbl.owner = root

	var right: VBoxContainer = VBoxContainer.new()
	right.name = "RightCol"
	right.custom_minimum_size = Vector2(288, 0)
	right.add_theme_constant_override("separation", 8)
	cols.add_child(right)
	right.owner = root

	var rt: Label = Label.new()
	rt.name = "RightTitle"
	rt.text = "Resumo da Party"
	rt.add_theme_color_override("font_color", Color("#c8bfa8"))
	right.add_child(rt)
	rt.owner = root

	var pcards: VBoxContainer = VBoxContainer.new()
	pcards.name = "PartyCards"
	pcards.add_theme_constant_override("separation", 8)
	right.add_child(pcards)
	pcards.owner = root

	var sep: HSeparator = HSeparator.new()
	sep.name = "FooterSep"
	rvb.add_child(sep)
	sep.owner = root

	var footer: Label = Label.new()
	footer.name = "FooterLabel"
	footer.text = "[Setas] Navegar   |   [Enter] Comprar   |   [Tab] Trocar Herói   |   [Esc] Fechar"
	footer.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	footer.add_theme_color_override("font_color", Color("#c8bfa8"))
	rvb.add_child(footer)
	footer.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://ui/ShopMenu.tscn")
	root.free()


func _build_world_map(theme: Theme) -> void:
	var root: Control = Control.new()
	root.name = "WorldMap"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = theme
	root.set_script(load("res://ui/WorldMap.gd"))

	var canvas: TextureRect = TextureRect.new()
	canvas.name = "MapCanvas"
	canvas.set_anchors_preset(Control.PRESET_FULL_RECT)
	canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	canvas.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	canvas.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	root.add_child(canvas)
	canvas.owner = root

	var pins: Control = Control.new()
	pins.name = "PinsLayer"
	pins.set_anchors_preset(Control.PRESET_FULL_RECT)
	pins.mouse_filter = Control.MOUSE_FILTER_IGNORE
	canvas.add_child(pins)
	pins.owner = root

	var side: PanelContainer = PanelContainer.new()
	side.name = "SidePanel"
	side.set_anchors_preset(Control.PRESET_RIGHT_WIDE)
	side.offset_left = -380
	side.offset_right = -24
	side.offset_top = 32
	side.offset_bottom = -56
	root.add_child(side)
	side.owner = root

	var sm: MarginContainer = MarginContainer.new()
	sm.name = "Margin"
	sm.add_theme_constant_override("margin_left", 16)
	sm.add_theme_constant_override("margin_right", 16)
	sm.add_theme_constant_override("margin_top", 14)
	sm.add_theme_constant_override("margin_bottom", 14)
	side.add_child(sm)
	sm.owner = root

	var vb: VBoxContainer = VBoxContainer.new()
	vb.name = "VBox"
	vb.add_theme_constant_override("separation", 10)
	sm.add_child(vb)
	vb.owner = root

	var title: Label = Label.new()
	title.name = "RegionTitle"
	title.text = "Vila de Valenfort"
	title.add_theme_color_override("font_color", Color("#e6c878"))
	title.add_theme_font_size_override("font_size", 20)
	vb.add_child(title)
	title.owner = root

	var sep: HSeparator = HSeparator.new()
	sep.name = "Sep"
	vb.add_child(sep)
	sep.owner = root

	var body: RichTextLabel = RichTextLabel.new()
	body.name = "RegionBody"
	body.bbcode_enabled = true
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(body)
	body.owner = root

	var bt: Button = Button.new()
	bt.name = "BtnTravel"
	bt.text = "Viagem Rápida [Enter]"
	bt.custom_minimum_size = Vector2(0, 38)
	vb.add_child(bt)
	bt.owner = root

	var bc: Button = Button.new()
	bc.name = "BtnClose"
	bc.text = "Fechar [Esc / M]"
	bc.custom_minimum_size = Vector2(0, 34)
	vb.add_child(bc)
	bc.owner = root

	var footer_panel: PanelContainer = PanelContainer.new()
	footer_panel.name = "FooterBar"
	footer_panel.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	footer_panel.offset_left = 24
	footer_panel.offset_right = -24
	footer_panel.offset_top = -42
	footer_panel.offset_bottom = -10
	root.add_child(footer_panel)
	footer_panel.owner = root

	var fl: Label = Label.new()
	fl.name = "FooterLabel"
	fl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fl.text = "[Mouse / Setas] Selecionar Região   |   [Clique Esq. / Enter] Viagem Rápida   |   [Clique Dir. / Esc / M] Fechar"
	fl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	fl.add_theme_color_override("font_color", Color(0.80, 0.78, 0.72, 1.0))
	footer_panel.add_child(fl)
	fl.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://ui/WorldMap.tscn")
	root.free()


func _make_interior_base(scene_name: String, w: float, d: float, wall_h: float, ambient_col: Color, wall_prefix: String = "Body", use_plaster_upper: bool = false, spawn_pos: Vector3 = Vector3(-3.2, 0.06, 0.5), use_flagstone_floor: bool = false) -> Dictionary:
	var root: Node3D = Node3D.new()
	root.name = scene_name
	root.set_script(load("res://scenes/interiors/InteriorScene.gd"))

	var we: WorldEnvironment = WorldEnvironment.new()
	we.name = "WorldEnvironment"
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.015, 0.01, 0.018)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = ambient_col
	env.ambient_light_energy = 0.16
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 0.96
	env.glow_enabled = true
	env.glow_hdr_threshold = 1.24
	env.glow_intensity = 0.34
	env.glow_bloom = 0.08
	env.ssao_enabled = true
	env.ssao_radius = 0.85
	env.ssao_intensity = 1.65
	env.ssr_enabled = false
	env.sdfgi_enabled = true
	env.volumetric_fog_enabled = false
	we.environment = env
	root.add_child(we)
	we.owner = root

	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.name = "DirectionalLight3D"
	sun.light_color = Color("#ffe0bd")
	sun.light_energy = 0.16
	sun.shadow_enabled = true
	sun.shadow_bias = 0.05
	sun.rotation_degrees = Vector3(-52.0, -25.0, 0.0)
	root.add_child(sun)
	sun.owner = root

	var geo: Node3D = Node3D.new()
	geo.name = "RoomGeometry"
	root.add_child(geo)
	geo.owner = root

	var placeholder: StandardMaterial3D = StandardMaterial3D.new()
	var floor_name: String = "FloorFlagstone" if use_flagstone_floor else "FloorWood"
	# Floor + Back Wall + Side Walls (cutaway south front so camera sees cleanly inside!)
	_add_slab(geo, root, floor_name, Vector3(0.0, -0.25, 0.0), Vector3(w, 0.5, d), placeholder, true)
	_add_slab(geo, root, "%sBackWall" % wall_prefix, Vector3(0.0, wall_h * 0.5, -d * 0.5), Vector3(w, wall_h, 0.45), placeholder, true)
	_add_slab(geo, root, "%sLeftWall" % wall_prefix, Vector3(-w * 0.5, wall_h * 0.5, 0.0), Vector3(0.45, wall_h, d), placeholder, true)
	_add_slab(geo, root, "%sRightWall" % wall_prefix, Vector3(w * 0.5, wall_h * 0.5, 0.0), Vector3(0.45, wall_h, d), placeholder, true)
	if use_plaster_upper:
		_add_slab(geo, root, "PlasterUpperBack", Vector3(0.0, 2.45, -d * 0.5 + 0.14), Vector3(w - 0.5, 2.1, 0.22), placeholder, false)
		_add_slab(geo, root, "PlasterUpperLeft", Vector3(-w * 0.5 + 0.14, 2.45, 0.0), Vector3(0.22, 2.1, d - 0.5), placeholder, false)
		_add_slab(geo, root, "PlasterUpperRight", Vector3(w * 0.5 - 0.14, 2.45, 0.0), Vector3(0.22, 2.1, d - 0.5), placeholder, false)

	# Wall-seam AO decals hugging baseboards + weathered plaster patches
	_add_decal(geo, root, "AO_WallSeamBack", Vector3(0.0, 0.0, -d * 0.5 + 0.55), Vector3(w - 0.4, 0.32, 0.95), "res://assets/textures/decals/decal_ao_wall_seam.png", Vector3.ZERO)
	_add_decal(geo, root, "AO_WallSeamLeft", Vector3(-w * 0.5 + 0.55, 0.0, 0.0), Vector3(d - 0.4, 0.32, 0.95), "res://assets/textures/decals/decal_ao_wall_seam.png", Vector3(0, 90, 0))
	_add_decal(geo, root, "AO_WallSeamRight", Vector3(w * 0.5 - 0.55, 0.0, 0.0), Vector3(d - 0.4, 0.32, 0.95), "res://assets/textures/decals/decal_ao_wall_seam.png", Vector3(0, -90, 0))
	_add_decal(geo, root, "WeatherPatchBackL", Vector3(-2.6, 2.15, -d * 0.5 + 0.24), Vector3(1.5, 0.28, 1.25), "res://assets/textures/decals/decal_plaster_patch.png", Vector3(90, 0, 0))
	_add_decal(geo, root, "WeatherPatchBackR", Vector3(2.8, 1.95, -d * 0.5 + 0.24), Vector3(1.35, 0.28, 1.1), "res://assets/textures/decals/decal_plaster_patch.png", Vector3(90, 0, 0))
	_add_decal(geo, root, "WeatherPatchSideR", Vector3(w * 0.5 - 0.24, 1.85, -1.2), Vector3(1.4, 0.28, 1.1), "res://assets/textures/decals/decal_plaster_patch.png", Vector3(0, 0, 90))

	# Organic jagged cutaway diorama overhang along top foreground (frames corners cleanly above chandelier)
	if ResourceLoader.exists("res://assets/models/interiors/diorama_overhang.glb"):
		_spawn_glb(geo, root, "res://assets/models/interiors/diorama_overhang.glb", "DioramaOverhang", Vector3(0.0, 4.18, 3.65))

	# Horizontal timber wainscoting & crown trim
	_add_slab(geo, root, "WoodWainscotBack", Vector3(0.0, 1.05, -d * 0.5 + 0.24), Vector3(w - 0.4, 0.14, 0.10), placeholder, false)
	_add_slab(geo, root, "WoodCrownBack", Vector3(0.0, 3.55, -d * 0.5 + 0.24), Vector3(w - 0.4, 0.18, 0.14), placeholder, false)
	_add_slab(geo, root, "WoodWainscotLeft", Vector3(-w * 0.5 + 0.24, 1.05, 0.0), Vector3(0.10, 0.14, d - 0.4), placeholder, false)
	_add_slab(geo, root, "WoodCrownLeft", Vector3(-w * 0.5 + 0.24, 3.55, 0.0), Vector3(0.14, 0.18, d - 0.4), placeholder, false)
	_add_slab(geo, root, "WoodWainscotRight", Vector3(w * 0.5 - 0.24, 1.05, 0.0), Vector3(0.10, 0.14, d - 0.4), placeholder, false)
	_add_slab(geo, root, "WoodCrownRight", Vector3(w * 0.5 - 0.24, 3.55, 0.0), Vector3(0.14, 0.18, d - 0.4), placeholder, false)

	# Wall pillars in 4 corners + 2 mid-bay pilasters on back wall
	for px: float in [-w * 0.5 + 0.25, w * 0.5 - 0.25]:
		for pz: float in [-d * 0.5 + 0.25, d * 0.5 - 0.25]:
			_spawn_glb(geo, root, "res://assets/models/interiors/wall_pillar.glb", "Pillar_%d_%d" % [int(px * 10), int(pz * 10)], Vector3(px, 0.0, pz))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_pillar.glb", "PillarMidL", Vector3(-1.8, 0.0, -d * 0.5 + 0.22))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_pillar.glb", "PillarMidR", Vector3(1.8, 0.0, -d * 0.5 + 0.22))

	# Pitch-black Cutaway Caps & Outer Cutaway Skirt (eliminates any gray void strip!)
	_add_slab(geo, root, "CutawayCapBack", Vector3(0.0, wall_h + 0.06, -d * 0.5), Vector3(w + 0.6, 0.14, 0.56), placeholder, false)
	_add_slab(geo, root, "CutawayCapLeft", Vector3(-w * 0.5, wall_h + 0.06, 0.0), Vector3(0.56, 0.14, d + 0.5), placeholder, false)
	_add_slab(geo, root, "CutawayCapRight", Vector3(w * 0.5, wall_h + 0.06, 0.0), Vector3(0.56, 0.14, d + 0.5), placeholder, false)
	_add_slab(geo, root, "CutawayCapFront", Vector3(0.0, 0.10, d * 0.5 + 0.18), Vector3(w + 1.0, 0.24, 0.44), placeholder, false)

	_add_slab(geo, root, "CutawaySkirtSouth", Vector3(0.0, 0.0, d * 0.5 + 3.35), Vector3(w + 14.0, 0.12, 6.0), placeholder, false)
	_add_slab(geo, root, "CutawaySkirtSouthDrop", Vector3(0.0, -1.75, d * 0.5 + 0.38), Vector3(w + 14.0, 3.5, 0.18), placeholder, false)
	_add_slab(geo, root, "CutawaySkirtNorth", Vector3(0.0, 0.0, -d * 0.5 - 3.25), Vector3(w + 14.0, 0.12, 6.0), placeholder, false)
	_add_slab(geo, root, "CutawaySkirtWest", Vector3(-w * 0.5 - 3.25, 0.0, 0.0), Vector3(6.0, 0.12, d + 12.0), placeholder, false)
	_add_slab(geo, root, "CutawaySkirtEast", Vector3(w * 0.5 + 3.25, 0.0, 0.0), Vector3(6.0, 0.12, d + 12.0), placeholder, false)

	_add_wall_blocker(geo, root, "SouthFrontGuard", Vector3(0.0, 1.2, d * 0.5 + 0.2), Vector3(w, 2.5, 0.4))

	# Floating golden dust motes
	var dust: GPUParticles3D = GPUParticles3D.new()
	dust.name = "GoldenDust"
	dust.position = Vector3(0.0, 1.8, 0.0)
	dust.amount = 45
	dust.lifetime = 6.0
	var pmat: ParticleProcessMaterial = ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pmat.emission_box_extents = Vector3(4.8, 1.6, 3.8)
	pmat.gravity = Vector3(0.0, 0.06, 0.0)
	pmat.direction = Vector3(0.0, 1.0, 0.0)
	pmat.spread = 180.0
	pmat.initial_velocity_min = 0.02
	pmat.initial_velocity_max = 0.08
	pmat.color = Color("#ffd884")
	dust.process_material = pmat
	var quad: QuadMesh = QuadMesh.new()
	quad.size = Vector2(0.045, 0.045)
	var dmat: StandardMaterial3D = StandardMaterial3D.new()
	dmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	dmat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	dmat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	dmat.albedo_color = Color("#ffd884")
	quad.material = dmat
	dust.draw_pass_1 = quad
	root.add_child(dust)
	dust.owner = root

	var spawns: Node3D = Node3D.new()
	spawns.name = "SpawnPoints"
	root.add_child(spawns)
	spawns.owner = root
	var m_door: Marker3D = Marker3D.new()
	m_door.name = "spawn_door"
	m_door.position = spawn_pos
	spawns.add_child(m_door)
	m_door.owner = root

	var npcs: Node3D = Node3D.new()
	npcs.name = "NPCs"
	root.add_child(npcs)
	npcs.owner = root

	var inter: Node3D = Node3D.new()
	inter.name = "Interactables"
	root.add_child(inter)
	inter.owner = root

	var player: Node3D = (load("res://scenes/characters/Player.tscn") as PackedScene).instantiate() as Node3D
	player.name = "Player"
	player.position = m_door.position
	root.add_child(player)
	player.owner = root

	var p_fill: OmniLight3D = OmniLight3D.new()
	p_fill.name = "PlayerFillLight"
	p_fill.position = Vector3(0.0, 1.5, 1.2)
	p_fill.light_color = Color("#ffe4c2")
	p_fill.light_energy = 0.45
	p_fill.omni_range = 3.8
	player.add_child(p_fill)
	p_fill.owner = root

	var cam: Camera3D = Camera3D.new()
	cam.name = "HD2DCamera"
	cam.set_script(load("res://scenes/characters/HD2DCamera.gd"))
	cam.set("base_fov", 37.0)
	cam.set("base_rotation_deg", Vector3(-20.5, 0.0, 0.0))
	cam.set("follow_offset", Vector3(0.0, 4.1, 8.9))
	cam.set("use_bounds", true)
	cam.set("bounds_min", Vector3(-1.35, 4.0, 8.2))
	cam.set("bounds_max", Vector3(1.35, 4.2, 9.0))
	cam.set("dof_near_dist", 4.6)
	cam.set("dof_far_dist", 20.0)
	cam.set("dof_amount", 0.07)
	cam.set("target_path", NodePath("../Player"))
	cam.current = true
	root.add_child(cam)
	cam.owner = root

	var ui_layer: CanvasLayer = CanvasLayer.new()
	ui_layer.name = "UILayer"
	ui_layer.layer = 1
	root.add_child(ui_layer)
	ui_layer.owner = root
	for p: String in [
		"res://ui/EquipmentMenu.tscn",
		"res://ui/ShopMenu.tscn",
		"res://ui/WorldMap.tscn",
		"res://ui/NotificationPopup.tscn",
		"res://ui/DebugOverlay.tscn",
	]:
		var ui_inst: Control = (load(p) as PackedScene).instantiate() as Control
		ui_layer.add_child(ui_inst)
		ui_inst.owner = root

	return {"root": root, "geo": geo, "npcs": npcs, "inter": inter}


func _add_decal(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, sz: Vector3, tex_path: String, rot_deg: Vector3 = Vector3.ZERO) -> void:
	if not ResourceLoader.exists(tex_path):
		return
	var dec: Decal = Decal.new()
	dec.name = node_name
	dec.position = pos
	dec.size = sz
	dec.rotation_degrees = rot_deg
	dec.texture_albedo = load(tex_path) as Texture2D
	dec.albedo_mix = 0.88
	parent.add_child(dec)
	dec.owner = owner_node


func _add_god_ray(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, rot_deg: Vector3, top_r: float, bot_r: float, h: float, col: Color, alpha: float) -> void:
	var ray: MeshInstance3D = MeshInstance3D.new()
	ray.name = node_name
	var cyl: CylinderMesh = CylinderMesh.new()
	cyl.top_radius = top_r
	cyl.bottom_radius = bot_r
	cyl.height = h
	cyl.radial_segments = 20
	cyl.rings = 4
	cyl.cap_top = false
	cyl.cap_bottom = false
	ray.mesh = cyl
	ray.position = pos
	ray.rotation_degrees = rot_deg
	ray.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var smat: ShaderMaterial = ShaderMaterial.new()
	smat.shader = load("res://shaders/god_ray.gdshader") as Shader
	smat.set_shader_parameter("ray_color", col)
	smat.set_shader_parameter("ray_alpha", alpha)
	smat.set_shader_parameter("edge_power", 2.4)
	ray.material_override = smat
	parent.add_child(ray)
	ray.owner = owner_node


func _add_flicker(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, col: Color, energy: float, rng: float, shadows: bool) -> void:
	var omni: OmniLight3D = OmniLight3D.new()
	omni.name = node_name
	omni.set_script(load("res://scripts/world/FlickerLight.gd"))
	omni.set("base_energy", energy)
	omni.position = pos
	omni.light_color = col
	omni.omni_range = rng
	omni.omni_attenuation = 1.75
	omni.shadow_enabled = shadows
	omni.shadow_bias = 0.04
	parent.add_child(omni)
	omni.owner = owner_node


func _add_door_portal(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, target_scene: String, target_spawn: String, prompt: String) -> void:
	var dp: Area3D = (load("res://scenes/world/DoorPortal.tscn") as PackedScene).instantiate() as Area3D
	dp.name = node_name
	dp.position = pos
	dp.set("target_scene", target_scene)
	dp.set("target_spawn_id", target_spawn)
	dp.set("prompt_text", prompt)
	parent.add_child(dp)
	dp.owner = owner_node


func _add_exit_door(geo: Node3D, inter: Node3D, owner_node: Node, pos: Vector3, rot_y: float, target_spawn: String) -> void:
	_spawn_glb(geo, owner_node, "res://assets/models/interiors/exit_doorway.glb", "ExitDoorModel", pos, Vector3(0.0, rot_y, 0.0))
	var inward: Vector3 = Vector3(0.0, 0.0, 1.0).rotated(Vector3.UP, deg_to_rad(rot_y))
	var dp: Area3D = (load("res://scenes/world/DoorPortal.tscn") as PackedScene).instantiate() as Area3D
	dp.name = "DoorExit"
	dp.position = pos + inward * 0.35
	dp.set("target_scene", "res://scenes/world/MainWorld.tscn")
	dp.set("target_spawn_id", target_spawn)
	dp.set("prompt_text", "[Enter / Clique] Sair para Valenfort")
	dp.set("trigger_on_walk", true)
	dp.set("entry_grace_time", 0.9)
	dp.set("walk_exit_radius", 0.85)
	inter.add_child(dp)
	dp.owner = owner_node

	var moon: OmniLight3D = OmniLight3D.new()
	moon.name = "ExitMoonLight"
	moon.position = pos + inward * 0.65 + Vector3(0.0, 1.4, 0.0)
	moon.light_color = Color("#7eb4ff")
	moon.light_energy = 1.35
	moon.omni_range = 4.0
	moon.shadow_enabled = false
	geo.add_child(moon)
	moon.owner = owner_node


func _add_chest(parent: Node3D, owner_node: Node, node_name: String, pos: Vector3, rot_y: float, chest_id: String, region_id: String, item_id: String, gold: int) -> void:
	var ch: Area3D = (load("res://scenes/world/TreasureChest.tscn") as PackedScene).instantiate() as Area3D
	ch.name = node_name
	ch.position = pos
	ch.rotation_degrees = Vector3(0.0, rot_y, 0.0)
	ch.set("chest_id", chest_id)
	ch.set("region_id", region_id)
	ch.set("item_id", item_id)
	ch.set("gold_reward", gold)
	parent.add_child(ch)
	ch.owner = owner_node


func _build_interior_inn() -> void:
	var d: Dictionary = _make_interior_base("InteriorInn", 10.8, 9.0, 4.2, Color(0.24, 0.16, 0.15), "Body", true, Vector3(-3.2, 0.06, 0.35), false)
	var root: Node3D = d["root"]
	var geo: Node3D = d["geo"]
	var npcs: Node3D = d["npcs"]
	var inter: Node3D = d["inter"]

	_add_exit_door(geo, inter, root, Vector3(-5.12, 0.0, 0.35), 90.0, "spawn_from_inn")

	_spawn_glb(geo, root, "res://assets/models/interiors/carpet_rug.glb", "RugMain", Vector3(-0.2, 0.0, 0.2))
	_spawn_glb(geo, root, "res://assets/models/interiors/stone_fireplace.glb", "Fireplace", Vector3(-3.1, 0.0, -4.05))
	_spawn_glb(geo, root, "res://assets/models/props_barrel_crate.glb", "HearthWood", Vector3(-4.4, 0.0, -3.4))
	_spawn_glb(geo, root, "res://assets/models/interiors/tavern_counter.glb", "TavernCounter", Vector3(1.4, 0.0, -2.35))
	_spawn_glb(geo, root, "res://assets/models/interiors/tavern_bar_clutter.glb", "BarClutter1", Vector3(3.75, 0.0, -3.55))
	_spawn_glb(geo, root, "res://assets/models/interiors/tavern_bar_clutter.glb", "BarClutter2", Vector3(-0.2, 0.0, -3.75))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_shelf_bottles.glb", "BarShelf1", Vector3(1.3, 2.05, -4.25))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_shelf_bottles.glb", "BarShelf2", Vector3(3.1, 2.05, -4.25))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_frames_board.glb", "InnNoticeBoard", Vector3(-1.0, 2.1, -4.25))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_sconce.glb", "SconceL", Vector3(-4.65, 2.2, -3.95))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_sconce.glb", "SconceR", Vector3(4.65, 2.2, -3.95))

	_spawn_glb(geo, root, "res://assets/models/interiors/wooden_table_chairs.glb", "Table1", Vector3(-2.3, 0.0, -1.4))
	_spawn_glb(geo, root, "res://assets/models/interiors/wooden_table_chairs.glb", "Table2", Vector3(-2.3, 0.0, 2.25))
	_spawn_glb(geo, root, "res://assets/models/interiors/wooden_table_chairs.glb", "Table3", Vector3(0.55, 0.0, 2.35))
	_spawn_glb(geo, root, "res://assets/models/interiors/chandelier.glb", "Chandelier", Vector3(-0.4, 2.95, 0.0))
	_spawn_glb(geo, root, "res://assets/models/interiors/inn_bed.glb", "InnBed1", Vector3(4.15, 0.0, -0.25), Vector3(0, -90, 0))
	_spawn_glb(geo, root, "res://assets/models/interiors/inn_bed.glb", "InnBed2", Vector3(4.15, 0.0, 1.9), Vector3(0, -90, 0))
	_spawn_glb(geo, root, "res://assets/models/interiors/book_stacks.glb", "BedsideBooks", Vector3(4.2, 0.0, 0.85))
	_spawn_glb(geo, root, "res://assets/models/interiors/scroll_basket.glb", "BedsideBasket", Vector3(4.5, 0.0, 0.85))
	_spawn_glb(geo, root, "res://assets/models/interiors/potted_fern.glb", "FernL", Vector3(-4.35, 0.0, 3.3))
	_spawn_glb(geo, root, "res://assets/models/interiors/potted_fern.glb", "FernR", Vector3(4.35, 0.0, 3.3))

	for ao_inn: Array in [
		["AO_Fireplace", Vector3(-3.1, 0.0, -3.55), Vector3(2.8, 0.32, 1.8)],
		["AO_Counter", Vector3(1.4, 0.0, -2.35), Vector3(3.8, 0.32, 1.8)],
		["AO_Table1", Vector3(-2.3, 0.0, -1.4), Vector3(2.8, 0.32, 1.5)],
		["AO_Table2", Vector3(-2.3, 0.0, 2.25), Vector3(2.8, 0.32, 1.5)],
		["AO_Table3", Vector3(0.55, 0.0, 2.35), Vector3(2.8, 0.32, 1.5)],
		["AO_Bed1", Vector3(4.15, 0.0, -0.25), Vector3(2.4, 0.32, 1.6)],
		["AO_Bed2", Vector3(4.15, 0.0, 1.9), Vector3(2.4, 0.32, 1.6)],
		["AO_ChestInn", Vector3(4.35, 0.0, -2.05), Vector3(1.5, 0.32, 1.3)],
	]:
		_add_decal(geo, root, str(ao_inn[0]), ao_inn[1] as Vector3, ao_inn[2] as Vector3, "res://assets/textures/decals/decal_ao_round.png")

	_add_god_ray(geo, root, "InnGodRay", Vector3(-0.4, 2.2, -0.1), Vector3(8.0, 0.0, 12.0), 0.7, 2.1, 4.4, Color(1.0, 0.80, 0.44), 0.09)
	_add_flicker(geo, root, "FireplaceLight", Vector3(-3.1, 1.15, -3.15), Color("#ff8a34"), 2.4, 7.2, true)
	_add_flicker(geo, root, "ChandelierLight", Vector3(-0.4, 2.65, 0.0), Color("#ffbc5c"), 1.35, 7.0, false)
	_add_flicker(geo, root, "BarLight", Vector3(1.6, 2.15, -2.5), Color("#ffaa4c"), 1.3, 6.2, false)

	var clara: Node3D = (load("res://scenes/characters/NPC.tscn") as PackedScene).instantiate() as Node3D
	clara.name = "NPC_Clara"
	clara.position = Vector3(1.2, 0.0, -1.15)
	clara.set("npc_name", "Estalajadeira Clara")
	clara.set("dialogue_text", "Bem-vindos à Taverna da Bruma! Uma noite quente junto à lareira restaura todas as forças.")
	clara.set("sprite_key", "lyra")
	clara.set("interaction_type", "inn")
	clara.set("inn_cost", 30)
	npcs.add_child(clara)
	clara.owner = root

	_add_chest(inter, root, "Chest_Inn", Vector3(4.35, 0.0, -2.05), -90.0, "inn_chest_capa", "valenfort_village", "capa_bruma", 0)

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/interiors/InteriorInn.tscn")
	root.free()


func _build_interior_blacksmith() -> void:
	var d: Dictionary = _make_interior_base("InteriorBlacksmith", 10.8, 9.0, 4.2, Color(0.22, 0.14, 0.14), "Body", false, Vector3(3.2, 0.06, 0.45), true)
	var root: Node3D = d["root"]
	var geo: Node3D = d["geo"]
	var npcs: Node3D = d["npcs"]
	var inter: Node3D = d["inter"]

	_add_exit_door(geo, inter, root, Vector3(5.12, 0.0, 0.45), -90.0, "spawn_from_blacksmith")

	_spawn_glb(geo, root, "res://assets/models/interiors/blacksmith_forge.glb", "Forge", Vector3(-3.2, 0.0, -3.55))
	_spawn_glb(geo, root, "res://assets/models/interiors/anvil.glb", "Anvil", Vector3(-1.45, 0.0, -1.35))
	_spawn_glb(geo, root, "res://assets/models/interiors/quench_trough_coal.glb", "QuenchCoal", Vector3(-3.65, 0.0, -0.65))
	_spawn_glb(geo, root, "res://assets/models/interiors/weapon_display_stand.glb", "DisplayStand1", Vector3(0.65, 0.0, -3.85))
	_spawn_glb(geo, root, "res://assets/models/interiors/weapon_display_stand.glb", "DisplayStand2", Vector3(2.85, 0.0, -3.85))
	_spawn_glb(geo, root, "res://assets/models/interiors/weapon_rack.glb", "SideWeaponRack", Vector3(-4.65, 0.0, 1.4), Vector3(0, 90, 0))
	_spawn_glb(geo, root, "res://assets/models/interiors/tavern_counter.glb", "ShopCounter", Vector3(2.1, 0.0, -1.85), Vector3.ZERO, Vector3(0.72, 0.95, 0.85))
	_spawn_glb(geo, root, "res://assets/models/interiors/desk_clutter.glb", "CounterLedger", Vector3(2.45, 0.96, -1.85))
	_spawn_glb(geo, root, "res://assets/models/props_barrel_crate.glb", "SmithPropsL", Vector3(-3.8, 0.0, 2.8))
	_spawn_glb(geo, root, "res://assets/models/props_barrel_crate.glb", "SmithPropsR", Vector3(2.4, 0.0, 2.9))
	_spawn_glb(geo, root, "res://assets/models/interiors/tavern_bar_clutter.glb", "OreBarrels", Vector3(-0.6, 0.0, 3.0))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_frames_board.glb", "ForgeBoard", Vector3(-1.0, 2.15, -4.25))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_shelf_bottles.glb", "IngotShelf", Vector3(4.15, 2.0, -4.25))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_sconce.glb", "SconceL", Vector3(-4.65, 2.2, -3.8))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_sconce.glb", "SconceR", Vector3(4.65, 2.2, -3.8))
	_spawn_glb(geo, root, "res://assets/models/interiors/chandelier.glb", "Chandelier", Vector3(0.0, 2.95, -0.3))
	_spawn_glb(geo, root, "res://assets/models/interiors/book_stacks.glb", "ManualsStack", Vector3(3.4, 0.0, -2.2))

	for ao_bs: Array in [
		["AO_Forge", Vector3(-3.2, 0.0, -3.55), Vector3(2.8, 0.32, 2.0)],
		["AO_Anvil", Vector3(-1.45, 0.0, -1.35), Vector3(1.5, 0.32, 1.5)],
		["AO_Quench", Vector3(-3.65, 0.0, -0.65), Vector3(2.5, 0.32, 1.4)],
		["AO_Counter", Vector3(2.1, 0.0, -1.85), Vector3(3.0, 0.32, 1.8)],
		["AO_SmithPropsL", Vector3(-3.8, 0.0, 2.8), Vector3(2.0, 0.32, 1.6)],
		["AO_SmithPropsR", Vector3(2.4, 0.0, 2.9), Vector3(2.0, 0.32, 1.6)],
		["AO_OreBarrels", Vector3(-0.6, 0.0, 3.0), Vector3(2.6, 0.32, 1.6)],
	]:
		_add_decal(geo, root, str(ao_bs[0]), ao_bs[1] as Vector3, ao_bs[2] as Vector3, "res://assets/textures/decals/decal_ao_round.png")

	_add_god_ray(geo, root, "ForgeGodRay", Vector3(0.0, 2.2, -0.4), Vector3(8.0, 0.0, -10.0), 0.7, 2.0, 4.4, Color(1.0, 0.76, 0.40), 0.09)
	_add_flicker(geo, root, "ForgeLight", Vector3(-3.0, 1.35, -2.55), Color("#ff6418"), 2.6, 7.6, true)
	_add_flicker(geo, root, "CoalLight", Vector3(-3.5, 0.95, -0.65), Color("#ff7428"), 1.15, 5.2, false)
	_add_flicker(geo, root, "ShopLight", Vector3(1.4, 2.4, -1.2), Color("#ffaa55"), 1.35, 6.8, false)

	var borin: Node3D = (load("res://scenes/characters/NPC.tscn") as PackedScene).instantiate() as Node3D
	borin.name = "NPC_Borin"
	borin.position = Vector3(0.35, 0.0, -1.25)
	borin.set("npc_name", "Ferreiro Borin")
	borin.set("dialogue_text", "Aço temperado com éter! Escolha o que precisa.")
	borin.set("sprite_key", "npc_villager")
	borin.set("interaction_type", "shop")
	borin.set("shop_title", "Forja Magitek de Borin")
	var stock: Array[String] = ["lanca_tempestuosa", "espada_longa_magitek", "couraca_imperial", "amuleto_brasa"]
	borin.set("shop_item_ids", stock)
	npcs.add_child(borin)
	borin.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/interiors/InteriorBlacksmith.tscn")
	root.free()


func _build_interior_library() -> void:
	var d: Dictionary = _make_interior_base("InteriorLibrary", 10.8, 9.0, 4.2, Color(0.20, 0.14, 0.22), "Brick", false, Vector3(-3.2, 0.06, 0.6), true)
	var root: Node3D = d["root"]
	var geo: Node3D = d["geo"]
	var npcs: Node3D = d["npcs"]
	var inter: Node3D = d["inter"]

	_add_exit_door(geo, inter, root, Vector3(-5.12, 0.0, 0.6), 90.0, "spawn_from_library")

	_spawn_glb(geo, root, "res://assets/models/interiors/carpet_rug.glb", "RugStudy", Vector3(0.0, 0.0, 0.4))
	_spawn_glb(geo, root, "res://assets/models/interiors/bookshelf.glb", "Bookshelf1", Vector3(-3.7, 0.0, -4.15))
	_spawn_glb(geo, root, "res://assets/models/interiors/bookshelf.glb", "Bookshelf2", Vector3(-1.6, 0.0, -4.15))
	_spawn_glb(geo, root, "res://assets/models/interiors/bookshelf.glb", "Bookshelf3", Vector3(1.6, 0.0, -4.15))
	_spawn_glb(geo, root, "res://assets/models/interiors/bookshelf.glb", "Bookshelf4", Vector3(3.7, 0.0, -4.15))
	_spawn_glb(geo, root, "res://assets/models/interiors/bookshelf.glb", "BookshelfSide", Vector3(-4.9, 0.0, -2.5), Vector3(0, 90, 0))
	_spawn_glb(geo, root, "res://assets/models/interiors/wooden_ladder.glb", "LibraryLadder", Vector3(-1.3, 0.0, -3.55))

	_spawn_glb(geo, root, "res://assets/models/interiors/wall_frames_board.glb", "LoreBoard", Vector3(0.0, 2.05, -4.25))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_shelf_bottles.glb", "RightWallShelf", Vector3(5.15, 2.05, -1.6), Vector3(0, -90, 0))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_shelf_bottles.glb", "LeftWallShelf", Vector3(-5.15, 2.15, -2.4), Vector3(0, 90, 0))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_sconce.glb", "SconceL", Vector3(-2.65, 2.2, -4.24))
	_spawn_glb(geo, root, "res://assets/models/interiors/wall_sconce.glb", "SconceR", Vector3(2.65, 2.2, -4.24))

	_spawn_glb(geo, root, "res://assets/models/interiors/study_desk.glb", "StudyDesk", Vector3(0.0, 0.0, -1.35))
	_spawn_glb(geo, root, "res://assets/models/interiors/desk_clutter.glb", "DeskClutter", Vector3(0.0, 0.83, -1.35))
	_spawn_glb(geo, root, "res://assets/models/interiors/chandelier.glb", "Chandelier", Vector3(0.0, 2.95, -0.3))
	_spawn_glb(geo, root, "res://assets/models/interiors/alchemy_table.glb", "AlchemyTable", Vector3(4.25, 0.0, -1.55), Vector3(0, -90, 0))
	_spawn_glb(geo, root, "res://assets/models/interiors/scroll_basket.glb", "ScrollBasket1", Vector3(-3.8, 0.0, -1.1))
	_spawn_glb(geo, root, "res://assets/models/interiors/scroll_basket.glb", "ScrollBasket2", Vector3(1.45, 0.0, -1.85))
	_spawn_glb(geo, root, "res://assets/models/interiors/potted_fern.glb", "FernR", Vector3(4.35, 0.0, 3.25))
	_spawn_glb(geo, root, "res://assets/models/interiors/potted_fern.glb", "FernL", Vector3(-4.25, 0.0, 3.25))
	_spawn_glb(geo, root, "res://assets/models/interiors/book_stacks.glb", "BooksFloor1", Vector3(-1.65, 0.0, -0.35))
	_spawn_glb(geo, root, "res://assets/models/interiors/book_stacks.glb", "BooksFloor2", Vector3(1.75, 0.0, 0.85))
	_spawn_glb(geo, root, "res://assets/models/interiors/book_stacks.glb", "BooksFloor3", Vector3(3.15, 0.0, 2.35))
	_spawn_glb(geo, root, "res://assets/models/interiors/book_stacks.glb", "BooksFloor4", Vector3(-2.85, 0.0, 2.75))

	for ao_lib: Array in [
		["AO_StudyDesk", Vector3(0.0, 0.0, -1.35), Vector3(2.3, 0.32, 1.4)],
		["AO_AlchemyTable", Vector3(4.25, 0.0, -1.55), Vector3(1.4, 0.32, 2.3)],
		["AO_Bookshelf1", Vector3(-3.7, 0.0, -4.05), Vector3(1.9, 0.32, 1.0)],
		["AO_Bookshelf2", Vector3(-1.6, 0.0, -4.05), Vector3(1.9, 0.32, 1.0)],
		["AO_Bookshelf3", Vector3(1.6, 0.0, -4.05), Vector3(1.9, 0.32, 1.0)],
		["AO_Bookshelf4", Vector3(3.7, 0.0, -4.05), Vector3(1.9, 0.32, 1.0)],
		["AO_Basket1", Vector3(-3.8, 0.0, -1.1), Vector3(1.1, 0.32, 1.1)],
		["AO_Basket2", Vector3(1.45, 0.0, -1.85), Vector3(1.1, 0.32, 1.1)],
		["AO_ChestLib", Vector3(4.3, 0.0, 1.35), Vector3(1.5, 0.32, 1.3)],
		["AO_FernL", Vector3(-4.25, 0.0, 3.25), Vector3(1.0, 0.32, 1.0)],
		["AO_FernR", Vector3(4.35, 0.0, 3.25), Vector3(1.0, 0.32, 1.0)],
	]:
		_add_decal(geo, root, str(ao_lib[0]), ao_lib[1] as Vector3, ao_lib[2] as Vector3, "res://assets/textures/decals/decal_ao_round.png")

	_add_god_ray(geo, root, "StudyGodRay", Vector3(0.0, 2.2, -0.5), Vector3(10.0, 0.0, -8.0), 0.75, 2.2, 4.5, Color(1.0, 0.82, 0.46), 0.10)
	_add_flicker(geo, root, "CandleLight", Vector3(0.25, 1.45, -1.15), Color("#ffae44"), 2.6, 6.8, true)
	_add_flicker(geo, root, "ChandelierLight", Vector3(0.0, 2.65, -0.3), Color("#ffbc64"), 1.25, 7.2, false)
	_add_flicker(geo, root, "AlchemyGlow", Vector3(4.0, 1.3, -1.55), Color("#84f0a8"), 0.95, 4.2, false)

	var orin: Node3D = (load("res://scenes/characters/NPC.tscn") as PackedScene).instantiate() as Node3D
	orin.name = "NPC_Orin"
	orin.position = Vector3(-1.35, 0.0, -1.25)
	orin.set("npc_name", "Erudito Orin")
	orin.set("dialogue_text", "Nos pergaminhos antigos: acertar uma fraqueza elemental (Fogo, Gelo ou Raio) reduz o escudo inimigo. Ao zerar os escudos, o BREAK causa 2x de dano!")
	orin.set("sprite_key", "npc_villager")
	npcs.add_child(orin)
	orin.owner = root

	_add_chest(inter, root, "Chest_Library", Vector3(4.3, 0.0, 1.35), -90.0, "library_chest_broche", "valenfort_village", "broche_guardiao", 0)

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/interiors/InteriorLibrary.tscn")
	root.free()


func _build_outskirts_road() -> void:
	var root: Node3D = Node3D.new()
	root.name = "OutskirtsRoad"
	root.set_script(load("res://scenes/world/OutskirtsRoad.gd"))

	var we: WorldEnvironment = WorldEnvironment.new()
	we.name = "WorldEnvironment"
	var env: Environment = Environment.new()
	var sky: Sky = Sky.new()
	var sky_mat: ProceduralSkyMaterial = ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.03, 0.05, 0.12)
	sky_mat.sky_horizon_color = Color(0.11, 0.16, 0.28)
	sky_mat.ground_bottom_color = Color(0.02, 0.03, 0.05)
	sky_mat.ground_horizon_color = Color(0.07, 0.10, 0.17)
	sky.sky_material = sky_mat
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.34
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 0.95
	env.glow_enabled = true
	env.glow_hdr_threshold = 1.25
	env.glow_intensity = 0.36
	env.glow_bloom = 0.09
	env.ssao_enabled = true
	env.ssao_radius = 0.85
	env.ssao_intensity = 1.50
	env.ssr_enabled = true
	env.sdfgi_enabled = true
	env.volumetric_fog_enabled = true
	env.volumetric_fog_density = 0.018
	env.volumetric_fog_albedo = Color(0.32, 0.44, 0.64)
	we.environment = env
	root.add_child(we)
	we.owner = root

	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.name = "DirectionalLight3D"
	sun.light_color = Color("#6b8bbd")
	sun.light_energy = 0.62
	sun.shadow_enabled = true
	sun.shadow_bias = 0.06
	sun.shadow_normal_bias = 1.2
	sun.rotation_degrees = Vector3(-42.0, -28.0, 0.0)
	root.add_child(sun)
	sun.owner = root

	var geo: Node3D = Node3D.new()
	geo.name = "WorldGeometry"
	root.add_child(geo)
	geo.owner = root

	var road_mat: StandardMaterial3D = StandardMaterial3D.new()
	road_mat.albedo_texture = load("res://assets/textures/dirt_road.png") as Texture2D
	road_mat.normal_enabled = true
	road_mat.normal_texture = load("res://assets/textures/dirt_road_normal.png") as Texture2D
	road_mat.normal_scale = 0.35
	road_mat.roughness_texture = load("res://assets/textures/dirt_road_roughness.png") as Texture2D
	road_mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	road_mat.uv1_scale = Vector3(14.0, 8.0, 1.0)
	_add_slab(geo, root, "RoadGround", Vector3(0.0, -0.25, 0.0), Vector3(38.0, 0.5, 18.0), road_mat, true)

	var wet_mat: ShaderMaterial = ShaderMaterial.new()
	wet_mat.shader = load("res://shaders/wet_cobblestone.gdshader") as Shader
	wet_mat.set_shader_parameter("albedo_tex", load("res://assets/textures/cobblestone.png"))
	wet_mat.set_shader_parameter("normal_tex", load("res://assets/textures/cobblestone_normal.png"))
	wet_mat.set_shader_parameter("roughness_tex", load("res://assets/textures/cobblestone_roughness.png"))
	wet_mat.set_shader_parameter("uv_scale", Vector2(18.0, 4.0))
	_add_slab(geo, root, "StonePathStrip", Vector3(0.0, -0.22, 0.0), Vector3(36.0, 0.5, 4.2), wet_mat, false)

	_add_wall_blocker(geo, root, "WallN", Vector3(0.0, 1.5, -7.0), Vector3(38.0, 3.0, 0.6))
	_add_wall_blocker(geo, root, "WallS", Vector3(0.0, 1.5, 7.0), Vector3(38.0, 3.0, 0.6))
	_add_wall_blocker(geo, root, "WallW", Vector3(-17.5, 1.5, 0.0), Vector3(0.6, 3.0, 16.0))
	_add_wall_blocker(geo, root, "WallE", Vector3(17.5, 1.5, 0.0), Vector3(0.6, 3.0, 16.0))

	# Trees along northern forest edge & far flanks (never blocking camera view of Player or BattleArena)
	for pos: Vector3 in [
		Vector3(-15.5, 0.0, -4.8), Vector3(-9.5, 0.0, -5.4), Vector3(-3.5, 0.0, -5.0),
		Vector3(2.8, 0.0, -5.2), Vector3(8.5, 0.0, -5.4), Vector3(14.5, 0.0, -4.5),
		Vector3(-16.2, 0.0, 5.2), Vector3(15.2, 0.0, 5.4),
	]:
		_spawn_glb(geo, root, "res://assets/models/tree_stylized.glb", "Tree_%d_%d" % [int(pos.x), int(pos.z)], pos)

	_spawn_glb(geo, root, "res://assets/models/interiors/village_gate.glb", "RuinArch", Vector3(11.5, 0.0, -2.5), Vector3(0, -15, 0))
	_spawn_glb(geo, root, "res://assets/models/shop_sign.glb", "RoadSign", Vector3(-12.5, 0.0, -2.4))
	_spawn_glb(geo, root, "res://assets/models/props_barrel_crate.glb", "RuinCrates", Vector3(13.5, 0.0, 2.8))

	for ao_out: Array in [
		["AO_RuinArch", Vector3(11.5, 0.0, -2.5), Vector3(4.5, 0.35, 2.2)],
		["AO_RoadSign", Vector3(-12.5, 0.0, -2.4), Vector3(1.4, 0.35, 1.4)],
		["AO_RuinCrates", Vector3(13.5, 0.0, 2.8), Vector3(2.0, 0.35, 1.6)],
	]:
		_add_decal(geo, root, str(ao_out[0]), ao_out[1] as Vector3, ao_out[2] as Vector3, "res://assets/textures/decals/decal_ao_round.png")

	var road_lamps: Array[Vector3] = [
		Vector3(-10.0, 0.0, -2.6), Vector3(0.0, 0.0, -2.6), Vector3(10.0, 0.0, -2.6)
	]
	for idx: int in range(road_lamps.size()):
		var lp: Vector3 = road_lamps[idx]
		_spawn_glb(geo, root, "res://assets/models/street_lamp.glb", "RoadLamp_%d" % idx, lp)
		_add_flicker(geo, root, "RoadOmni_%d" % idx, lp + Vector3(0.55, 2.75, 0.0), Color("#ff9e44"), 1.65, 7.5, idx == 1)

	var spawns: Node3D = Node3D.new()
	spawns.name = "SpawnPoints"
	root.add_child(spawns)
	spawns.owner = root
	var m_vil: Marker3D = Marker3D.new()
	m_vil.name = "spawn_from_village"
	m_vil.position = Vector3(-11.5, 0.06, 0.2)
	spawns.add_child(m_vil)
	m_vil.owner = root

	var inter: Node3D = Node3D.new()
	inter.name = "Interactables"
	root.add_child(inter)
	inter.owner = root
	_add_door_portal(inter, root, "PortalToVillage", Vector3(-14.5, 0.0, 0.0), "res://scenes/world/MainWorld.tscn", "spawn_south_gate", "[Enter] Voltar para Valenfort")
	_add_chest(inter, root, "Chest_Outskirts", Vector3(14.5, 0.0, 2.6), -35.0, "outskirts_chest_gold", "outskirts_road", "", 300)

	# BattleArena on center road
	var arena: Node3D = Node3D.new()
	arena.name = "BattleArena"
	arena.position = Vector3(1.5, 0.0, 0.0)
	root.add_child(arena)
	arena.owner = root
	var arena_markers: Array[Array] = [
		["HeroSlot0", Vector3(1.85, 0.0, -1.75)],
		["HeroSlot1", Vector3(2.65, 0.0, -0.55)],
		["HeroSlot2", Vector3(3.45, 0.0, 0.65)],
		["HeroSlot3", Vector3(4.25, 0.0, 1.85)],
		["EnemySlot0", Vector3(-2.35, 0.0, -0.95)],
		["EnemySlot1", Vector3(-2.85, 0.0, 0.95)],
		["BattleCameraAnchor", Vector3(0.2, 4.3, 10.4)],
	]
	for pair: Array in arena_markers:
		var mk: Marker3D = Marker3D.new()
		mk.name = str(pair[0])
		mk.position = pair[1] as Vector3
		arena.add_child(mk)
		mk.owner = root
	var akey: OmniLight3D = OmniLight3D.new()
	akey.name = "ArenaKeyLight"
	akey.position = Vector3(0.0, 3.2, 2.8)
	akey.light_color = Color("#dce6ff")
	akey.light_energy = 1.15
	akey.omni_range = 10.5
	arena.add_child(akey)
	akey.owner = root

	var enemy_fill: OmniLight3D = OmniLight3D.new()
	enemy_fill.name = "ArenaEnemyFillLight"
	enemy_fill.position = Vector3(-1.4, 2.2, 2.2)
	enemy_fill.light_color = Color("#dce8ff")
	enemy_fill.light_energy = 1.55
	enemy_fill.omni_range = 8.0
	enemy_fill.shadow_enabled = false
	arena.add_child(enemy_fill)
	enemy_fill.owner = root

	var bm: Node = Node.new()
	bm.name = "BattleManager"
	bm.set_script(load("res://scenes/battle/BattleManager.gd"))
	root.add_child(bm)
	bm.owner = root

	var player: Node3D = (load("res://scenes/characters/Player.tscn") as PackedScene).instantiate() as Node3D
	player.name = "Player"
	player.position = m_vil.position
	root.add_child(player)
	player.owner = root

	var p_fill: OmniLight3D = OmniLight3D.new()
	p_fill.name = "PlayerFillLight"
	p_fill.position = Vector3(0.0, 1.4, 1.3)
	p_fill.light_color = Color("#ffe6c8")
	p_fill.light_energy = 0.50
	p_fill.omni_range = 3.8
	player.add_child(p_fill)
	p_fill.owner = root

	var cam: Camera3D = Camera3D.new()
	cam.name = "HD2DCamera"
	cam.set_script(load("res://scenes/characters/HD2DCamera.gd"))
	cam.set("target_path", NodePath("../Player"))
	cam.current = true
	root.add_child(cam)
	cam.owner = root

	var ui_layer: CanvasLayer = CanvasLayer.new()
	ui_layer.name = "UILayer"
	ui_layer.layer = 1
	root.add_child(ui_layer)
	ui_layer.owner = root
	for p: String in [
		"res://ui/BattleHUD.tscn",
		"res://ui/EquipmentMenu.tscn",
		"res://ui/ShopMenu.tscn",
		"res://ui/WorldMap.tscn",
		"res://ui/NotificationPopup.tscn",
		"res://ui/DebugOverlay.tscn",
	]:
		var ui_inst: Control = (load(p) as PackedScene).instantiate() as Control
		ui_layer.add_child(ui_inst)
		ui_inst.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/world/OutskirtsRoad.tscn")
	root.free()
