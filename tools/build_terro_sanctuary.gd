@tool
extends Node

const THEME_PATH: String = "res://ui/hd2d_theme.tres"


func run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://scenes/terro"))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://ui"))
	_build_sanctuary_menu()
	_build_terro_sanctuary_scene()
	print("[OK] Built Terro Sanctuary (TerroSanctuaryMenu.tscn & TerroSanctuary.tscn).")


func _spawn_glb(parent: Node3D, root: Node, path: String, node_name: String, pos: Vector3, rot_deg: Vector3 = Vector3.ZERO) -> Node3D:
	var inst: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	inst.name = node_name
	inst.position = pos
	inst.rotation_degrees = rot_deg
	parent.add_child(inst)
	inst.owner = root
	return inst


func _spawn_packed(parent: Node, root: Node, path: String, node_name: String) -> Node:
	var inst: Node = (load(path) as PackedScene).instantiate()
	inst.name = node_name
	parent.add_child(inst)
	inst.owner = root
	return inst


func _add_wall_collider(parent: Node3D, root: Node, col_name: String, pos: Vector3, size: Vector3) -> void:
	var sb: StaticBody3D = StaticBody3D.new()
	sb.name = col_name
	sb.position = pos
	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "Shape"
	var box: BoxShape3D = BoxShape3D.new()
	box.size = size
	cs.shape = box
	sb.add_child(cs)
	parent.add_child(sb)
	sb.owner = root
	cs.owner = root


func _build_sanctuary_menu() -> void:
	var theme_res: Theme = load(THEME_PATH) as Theme
	var root: Control = Control.new()
	root.name = "TerroSanctuaryMenu"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = theme_res
	root.set_script(load("res://ui/TerroSanctuaryMenu.gd"))

	var bg: ColorRect = ColorRect.new()
	bg.name = "Backdrop"
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.color = Color(0.02, 0.025, 0.045, 0.78)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(bg)
	bg.owner = root

	var main_p: PanelContainer = PanelContainer.new()
	main_p.name = "MainPanel"
	main_p.set_anchors_preset(Control.PRESET_CENTER)
	main_p.offset_left = -540
	main_p.offset_right = 540
	main_p.offset_top = -315
	main_p.offset_bottom = 315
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
	rvb.add_theme_constant_override("separation", 12)
	mg.add_child(rvb)
	rvb.owner = root

	var hrow: HBoxContainer = HBoxContainer.new()
	hrow.name = "HeaderRow"
	rvb.add_child(hrow)
	hrow.owner = root

	var htitle: Label = Label.new()
	htitle.name = "TitleLabel"
	htitle.text = "SANTUÁRIO DE TERRO — PAINEL DE EXPEDIÇÕES"
	htitle.add_theme_font_size_override("font_size", 22)
	htitle.add_theme_color_override("font_color", Color("#f5d061"))
	htitle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hrow.add_child(htitle)
	htitle.owner = root

	var hsub: Label = Label.new()
	hsub.name = "SubtitleLabel"
	hsub.text = "Ouro: 600 G   |   Party: 4 Heróis"
	hsub.add_theme_font_size_override("font_size", 15)
	hsub.add_theme_color_override("font_color", Color("#c8bfa8"))
	hrow.add_child(hsub)
	hsub.owner = root

	var ov_row: HBoxContainer = HBoxContainer.new()
	ov_row.name = "OverviewRow"
	ov_row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	ov_row.add_theme_constant_override("separation", 16)
	rvb.add_child(ov_row)
	ov_row.owner = root

	for side_cfg: Array in [
		["Fosso", "O FOSSO — DESCIDA ABISSAL", Color("#ff7a7a"), "BtnFossoContinue", "BtnFossoCheckpoint", "BtnFossoNew", "FossoStats"],
		["Torre", "A TORRE — ASCENSÃO CELESTE", Color("#7ce8ff"), "BtnTorreContinue", "BtnTorreCheckpoint", "BtnTorreNew", "TorreStats"],
	]:
		var p_node: PanelContainer = PanelContainer.new()
		p_node.name = "%sPanel" % str(side_cfg[0])
		p_node.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ov_row.add_child(p_node)
		p_node.owner = root

		var p_mg: MarginContainer = MarginContainer.new()
		p_mg.name = "Margin"
		for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
			p_mg.add_theme_constant_override(side, 16)
		p_node.add_child(p_mg)
		p_mg.owner = root

		var p_vb: VBoxContainer = VBoxContainer.new()
		p_vb.name = "VBox"
		p_vb.add_theme_constant_override("separation", 8)
		p_mg.add_child(p_vb)
		p_vb.owner = root

		var hdr: Label = Label.new()
		hdr.name = "HeaderLabel"
		hdr.text = str(side_cfg[1])
		hdr.add_theme_font_size_override("font_size", 18)
		hdr.add_theme_color_override("font_color", side_cfg[2] as Color)
		p_vb.add_child(hdr)
		hdr.owner = root

		var rtx: RichTextLabel = RichTextLabel.new()
		rtx.name = str(side_cfg[6])
		rtx.bbcode_enabled = true
		rtx.size_flags_vertical = Control.SIZE_EXPAND_FILL
		rtx.text = ""
		p_vb.add_child(rtx)
		rtx.owner = root

		for bname: String in [str(side_cfg[3]), str(side_cfg[4]), str(side_cfg[5])]:
			var btn: Button = Button.new()
			btn.name = bname
			btn.custom_minimum_size = Vector2(0, 38)
			btn.text = bname
			p_vb.add_child(btn)
			btn.owner = root

	# Catalog Panel (30 Regions & Bosses)
	var cat_p: PanelContainer = PanelContainer.new()
	cat_p.name = "CatalogPanel"
	cat_p.visible = false
	cat_p.size_flags_vertical = Control.SIZE_EXPAND_FILL
	rvb.add_child(cat_p)
	cat_p.owner = root

	var cat_mg: MarginContainer = MarginContainer.new()
	cat_mg.name = "Margin"
	for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		cat_mg.add_theme_constant_override(side, 14)
	cat_p.add_child(cat_mg)
	cat_mg.owner = root

	var cat_vb: VBoxContainer = VBoxContainer.new()
	cat_vb.name = "VBox"
	cat_vb.add_theme_constant_override("separation", 8)
	cat_mg.add_child(cat_vb)
	cat_vb.owner = root

	var cat_sc: ScrollContainer = ScrollContainer.new()
	cat_sc.name = "CatalogScroll"
	cat_sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	cat_vb.add_child(cat_sc)
	cat_sc.owner = root

	var cat_tx: RichTextLabel = RichTextLabel.new()
	cat_tx.name = "CatalogText"
	cat_tx.bbcode_enabled = true
	cat_tx.fit_content = true
	cat_tx.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cat_sc.add_child(cat_tx)
	cat_tx.owner = root

	# Footer
	var frow: HBoxContainer = HBoxContainer.new()
	frow.name = "FooterRow"
	frow.add_theme_constant_override("separation", 12)
	rvb.add_child(frow)
	frow.owner = root

	var bcat: Button = Button.new()
	bcat.name = "BtnToggleCatalog"
	bcat.text = "Catálogo das 30 Regiões"
	bcat.custom_minimum_size = Vector2(240, 38)
	frow.add_child(bcat)
	bcat.owner = root

	var beq: Button = Button.new()
	beq.name = "BtnEquip"
	beq.text = "Equipamentos & Status [I]"
	beq.custom_minimum_size = Vector2(220, 38)
	frow.add_child(beq)
	beq.owner = root

	var sp: Control = Control.new()
	sp.name = "Spacer"
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	frow.add_child(sp)
	sp.owner = root

	var bcl: Button = Button.new()
	bcl.name = "BtnClose"
	bcl.text = "Fechar [Esc]"
	bcl.custom_minimum_size = Vector2(150, 38)
	frow.add_child(bcl)
	bcl.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://ui/TerroSanctuaryMenu.tscn")
	root.free()


func _make_portal(parent: Node3D, root: Node, node_name: String, pos: Vector3, rot_deg: Vector3, glb_path: String, structure_id: String, prompt: String, pcol: Color) -> void:
	var area: Area3D = Area3D.new()
	area.name = node_name
	area.position = pos
	area.rotation_degrees = rot_deg
	area.set_script(load("res://scenes/terro/TerroPortal.gd"))
	area.set("structure_id", structure_id)
	area.set("prompt_text", prompt)
	area.set("portal_color", pcol)
	parent.add_child(area)
	area.owner = root

	_spawn_glb(area, root, glb_path, "PortalArchMesh", Vector3.ZERO)

	var veil: MeshInstance3D = MeshInstance3D.new()
	veil.name = "PortalVeil"
	var qm: QuadMesh = QuadMesh.new()
	qm.size = Vector2(1.85, 2.55)
	veil.mesh = qm
	veil.position = Vector3(0.0, 1.48, 0.0)
	area.add_child(veil)
	veil.owner = root

	var col: CollisionShape3D = CollisionShape3D.new()
	col.name = "InteractCol"
	var shp: BoxShape3D = BoxShape3D.new()
	shp.size = Vector3(2.6, 2.4, 2.2)
	col.shape = shp
	col.position = Vector3(0.0, 1.2, 0.4)
	area.add_child(col)
	col.owner = root

	var light: OmniLight3D = OmniLight3D.new()
	light.name = "PortalLight"
	light.position = Vector3(0.0, 1.8, 0.9)
	light.light_color = pcol
	light.light_energy = 2.2
	light.omni_range = 6.5
	light.shadow_enabled = false
	area.add_child(light)
	light.owner = root

	var lbl: Label3D = Label3D.new()
	lbl.name = "PromptLabel"
	lbl.text = prompt
	lbl.position = Vector3(0.0, 4.15, 0.0)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.modulate = Color("#fff4cf")
	lbl.visible = false
	area.add_child(lbl)
	lbl.owner = root


func _build_terro_sanctuary_scene() -> void:
	var root: Node3D = Node3D.new()
	root.name = "TerroSanctuary"
	root.set_script(load("res://scenes/terro/TerroSanctuary.gd"))

	var env_node: WorldEnvironment = WorldEnvironment.new()
	env_node.name = "WorldEnvironment"
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#080c16")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.20, 0.22, 0.28)
	env.ambient_light_energy = 0.48
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.glow_bloom = 0.05
	env.fog_enabled = true
	env.fog_light_color = Color("#121a2e")
	env.fog_density = 0.008
	env_node.environment = env
	root.add_child(env_node)
	env_node.owner = root

	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.name = "DirectionalLight3D"
	sun.rotation_degrees = Vector3(-42.0, -28.0, 0.0)
	sun.light_color = Color("#e8dcff")
	sun.light_energy = 0.56
	sun.shadow_enabled = true
	root.add_child(sun)
	sun.owner = root

	var geo: Node3D = Node3D.new()
	geo.name = "SanctuaryGeometry"
	root.add_child(geo)
	geo.owner = root

	# Floor dais + solid floor collider + perimeter boundaries
	_spawn_glb(geo, root, "res://assets/models/terro/terro_floor_dais.glb", "SanctuaryDais", Vector3.ZERO)
	_add_wall_collider(geo, root, "FloorCollider", Vector3(0.0, -0.25, 0.0), Vector3(22.0, 0.50, 22.0))
	_add_wall_collider(geo, root, "WallNorth", Vector3(0.0, 1.5, -8.8), Vector3(19.0, 3.0, 0.8))
	_add_wall_collider(geo, root, "WallSouth", Vector3(0.0, 1.5, 8.8), Vector3(19.0, 3.0, 0.8))
	_add_wall_collider(geo, root, "WallWest", Vector3(-9.2, 1.5, 0.0), Vector3(0.8, 3.0, 18.0))
	_add_wall_collider(geo, root, "WallEast", Vector3(9.2, 1.5, 0.0), Vector3(0.8, 3.0, 18.0))

	# Framing pillars & braziers (Fosso side West, Torre side East)
	for px: float in [-7.6, -3.2]:
		_spawn_glb(geo, root, "res://assets/models/terro/fosso_rock_pillar.glb", "FossoPillar_%d" % int(absf(px) * 10.0), Vector3(px, 0.0, -6.4))
	for px: float in [3.2, 7.6]:
		_spawn_glb(geo, root, "res://assets/models/terro/torre_marble_pillar.glb", "TorrePillar_%d" % int(absf(px) * 10.0), Vector3(px, 0.0, -6.4))
	_spawn_glb(geo, root, "res://assets/models/terro/fosso_crystal_cluster.glb", "FossoCrystalAccent", Vector3(-7.4, 0.0, 2.2), Vector3(0, 25, 0))
	_spawn_glb(geo, root, "res://assets/models/terro/torre_brass_brazier.glb", "TorreBrazierNorthW", Vector3(-2.6, 0.0, -4.6))
	_spawn_glb(geo, root, "res://assets/models/terro/torre_brass_brazier.glb", "TorreBrazierNorthE", Vector3(2.6, 0.0, -4.6))

	# Spawns
	var spawns: Node3D = Node3D.new()
	spawns.name = "SpawnPoints"
	root.add_child(spawns)
	spawns.owner = root
	var sp_ent: Marker3D = Marker3D.new()
	sp_ent.name = "spawn_entrance"
	sp_ent.position = Vector3(0.0, 0.06, 2.6)
	spawns.add_child(sp_ent)
	sp_ent.owner = root

	# Interactables
	var inter: Node3D = Node3D.new()
	inter.name = "Interactables"
	root.add_child(inter)
	inter.owner = root

	_make_portal(
		inter, root, "PortalFosso",
		Vector3(-5.6, 0.0, -1.4), Vector3(0.0, 26.0, 0.0),
		"res://assets/models/terro/terro_portal_fosso.glb",
		"fosso", "[Enter / Clique] Portal do Fosso (150 Níveis)", Color("#ff3b4e")
	)
	_make_portal(
		inter, root, "PortalTorre",
		Vector3(5.6, 0.0, -1.4), Vector3(0.0, -26.0, 0.0),
		"res://assets/models/terro/terro_portal_torre.glb",
		"torre", "[Enter / Clique] Portal da Torre (150 Níveis)", Color("#63e6ff")
	)

	# Status Obelisk (North Center)
	var obelisk: Area3D = Area3D.new()
	obelisk.name = "StatusObelisk"
	obelisk.position = Vector3(0.0, 0.0, -5.0)
	obelisk.set_script(load("res://scenes/terro/TerroStatusObelisk.gd"))
	inter.add_child(obelisk)
	obelisk.owner = root
	_spawn_glb(obelisk, root, "res://assets/models/terro/terro_sanctuary_obelisk.glb", "ObeliskMesh", Vector3.ZERO)
	var ob_col: CollisionShape3D = CollisionShape3D.new()
	ob_col.name = "InteractCol"
	var ob_shp: BoxShape3D = BoxShape3D.new()
	ob_shp.size = Vector3(1.8, 2.4, 1.8)
	ob_col.shape = ob_shp
	ob_col.position = Vector3(0.0, 1.2, 0.0)
	obelisk.add_child(ob_col)
	ob_col.owner = root
	var ob_light: OmniLight3D = OmniLight3D.new()
	ob_light.name = "ObeliskLight"
	ob_light.position = Vector3(0.0, 3.0, 0.5)
	ob_light.light_color = Color("#8ef2ff")
	ob_light.light_energy = 1.9
	ob_light.omni_range = 6.0
	ob_light.shadow_enabled = false
	obelisk.add_child(ob_light)
	ob_light.owner = root
	var ob_lbl: Label3D = Label3D.new()
	ob_lbl.name = "PromptLabel"
	ob_lbl.position = Vector3(0.0, 3.85, 0.0)
	ob_lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	ob_lbl.modulate = Color("#fff4cf")
	ob_lbl.visible = false
	obelisk.add_child(ob_lbl)
	ob_lbl.owner = root

	# NPCs: Guardiã Veyra & Intendente Kaelen
	var veyra: StaticBody3D = _spawn_packed(inter, root, "res://scenes/characters/NPC.tscn", "NPC_Veyra") as StaticBody3D
	veyra.position = Vector3(-2.3, 0.0, -2.5)
	veyra.set("npc_name", "Guardiã Veyra")
	veyra.set("sprite_key", "npc_villager")

	var kaelen: StaticBody3D = _spawn_packed(inter, root, "res://scenes/characters/NPC.tscn", "NPC_Kaelen") as StaticBody3D
	kaelen.position = Vector3(2.3, 0.0, -2.5)
	kaelen.set("npc_name", "Intendente Kaelen")
	kaelen.set("sprite_key", "npc_guard")
	kaelen.set("interaction_type", "shop")
	kaelen.set("shop_title", "Arsenal do Santuário de Terro")
	var shop_items: Array[String] = ["espada_longa_magitek", "cajado_voltaico", "lanca_tempestuosa", "cota_magitek", "broche_guardiao"]
	kaelen.set("shop_item_ids", shop_items)

	# Healing & Save Crystals
	var h_crys: Node3D = _spawn_packed(inter, root, "res://scenes/dungeon/HealingCrystal.tscn", "HealingCrystal") as Node3D
	h_crys.position = Vector3(-3.0, 0.0, 4.4)
	var s_crys: Node3D = _spawn_packed(inter, root, "res://scenes/world/SaveCrystal.tscn", "SaveCrystal") as Node3D
	s_crys.position = Vector3(3.0, 0.0, 4.4)

	# Return portal to Valenfort
	var exit_dp: Area3D = _spawn_packed(inter, root, "res://scenes/world/DoorPortal.tscn", "PortalToValenfort") as Area3D
	exit_dp.position = Vector3(0.0, 0.0, 7.2)
	exit_dp.set("target_scene", "res://scenes/world/MainWorld.tscn")
	exit_dp.set("target_spawn_id", "spawn_south_gate")
	exit_dp.set("prompt_text", "[Enter / Clique] Retornar a Valenfort")

	# Player & Camera
	var player: Node3D = _spawn_packed(root, root, "res://scenes/characters/Player.tscn", "Player") as Node3D
	player.position = sp_ent.position

	var cam: Camera3D = Camera3D.new()
	cam.name = "HD2DCamera"
	cam.set_script(load("res://scenes/characters/HD2DCamera.gd"))
	cam.set("follow_offset", Vector3(0.0, 6.2, 12.6))
	cam.set("base_rotation_deg", Vector3(-26.0, 0.0, 0.0))
	cam.set("target_path", NodePath("../Player"))
	cam.current = true
	root.add_child(cam)
	cam.owner = root

	# UI Layer (>= 10 above HD2DPostGradeLayer)
	var ui_layer: CanvasLayer = CanvasLayer.new()
	ui_layer.name = "UILayer"
	ui_layer.layer = 14
	root.add_child(ui_layer)
	ui_layer.owner = root
	for upath: String in [
		"res://ui/EquipmentMenu.tscn",
		"res://ui/ShopMenu.tscn",
		"res://ui/WorldMap.tscn",
		"res://ui/NotificationPopup.tscn",
		"res://ui/DebugOverlay.tscn",
	]:
		_spawn_packed(ui_layer, root, upath, upath.get_file().get_basename())

	var modal_layer: CanvasLayer = CanvasLayer.new()
	modal_layer.name = "TerroModalLayer"
	modal_layer.layer = 50
	root.add_child(modal_layer)
	modal_layer.owner = root
	_spawn_packed(modal_layer, root, "res://ui/TerroSanctuaryMenu.tscn", "TerroSanctuaryMenu")

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/terro/TerroSanctuary.tscn")
	root.free()
