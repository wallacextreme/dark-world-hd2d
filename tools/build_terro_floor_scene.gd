@tool
extends Node

const THEME_PATH: String = "res://ui/hd2d_theme.tres"


func run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://scenes/terro"))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://ui"))
	_build_expedition_hud()
	_build_blessing_menu()
	_build_terro_floor_scene()
	print("[OK] Built Terro Procedural Floor Scene (TerroExpeditionHUD.tscn, TerroBlessingMenu.tscn & TerroFloorScene.tscn).")


func _spawn_packed(parent: Node, root: Node, path: String, node_name: String) -> Node:
	var inst: Node = (load(path) as PackedScene).instantiate()
	inst.name = node_name
	parent.add_child(inst)
	inst.owner = root
	return inst


func _build_expedition_hud() -> void:
	var theme_res: Theme = load(THEME_PATH) as Theme
	var root: Control = Control.new()
	root.name = "TerroExpeditionHUD"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = theme_res
	root.set_script(load("res://ui/TerroExpeditionHUD.gd"))

	var tl: PanelContainer = PanelContainer.new()
	tl.name = "TopLeftPanel"
	tl.offset_left = 16
	tl.offset_top = 80
	tl.offset_right = 510
	tl.offset_bottom = 196
	tl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(tl)
	tl.owner = root

	var tl_mg: MarginContainer = MarginContainer.new()
	tl_mg.name = "Margin"
	for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		tl_mg.add_theme_constant_override(side, 10)
	tl.add_child(tl_mg)
	tl_mg.owner = root

	var tl_vb: VBoxContainer = VBoxContainer.new()
	tl_vb.name = "VBox"
	tl_vb.add_theme_constant_override("separation", 4)
	tl_mg.add_child(tl_vb)
	tl_vb.owner = root

	var tlbl: Label = Label.new()
	tlbl.name = "TitleLabel"
	tlbl.text = "O FOSSO — CAVERNAS DO LIMIAR"
	tlbl.add_theme_font_size_override("font_size", 15)
	tlbl.add_theme_color_override("font_color", Color("#ff8888"))
	tl_vb.add_child(tlbl)
	tlbl.owner = root

	var flbl: Label = Label.new()
	flbl.name = "FloorLabel"
	flbl.text = "Andar 1 / 150  •  Região 1 (1/10)"
	flbl.add_theme_font_size_override("font_size", 14)
	flbl.add_theme_color_override("font_color", Color("#f5f2e8"))
	tl_vb.add_child(flbl)
	flbl.owner = root

	var olbl: Label = Label.new()
	olbl.name = "ObjectiveLabel"
	olbl.text = "Objetivo: Exploração  |  Salas: 5"
	olbl.add_theme_font_size_override("font_size", 13)
	olbl.add_theme_color_override("font_color", Color("#e6c878"))
	tl_vb.add_child(olbl)
	olbl.owner = root

	var flav: Label = Label.new()
	flav.name = "FlavorLabel"
	flav.text = "Pressão: Cavernas do Limiar"
	flav.add_theme_font_size_override("font_size", 12)
	flav.add_theme_color_override("font_color", Color("#b8d4e8"))
	tl_vb.add_child(flav)
	flav.owner = root

	var tr: PanelContainer = PanelContainer.new()
	tr.name = "TopRightPanel"
	tr.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	tr.offset_left = -280
	tr.offset_top = 14
	tr.offset_right = -16
	tr.offset_bottom = 98
	root.add_child(tr)
	tr.owner = root

	var tr_mg: MarginContainer = MarginContainer.new()
	tr_mg.name = "Margin"
	for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		tr_mg.add_theme_constant_override(side, 10)
	tr.add_child(tr_mg)
	tr_mg.owner = root

	var tr_vb: VBoxContainer = VBoxContainer.new()
	tr_vb.name = "VBox"
	tr_vb.add_theme_constant_override("separation", 6)
	tr_mg.add_child(tr_vb)
	tr_vb.owner = root

	var slbl: Label = Label.new()
	slbl.name = "SeedLabel"
	slbl.text = "Seed: 0  |  Módulos: 0"
	slbl.add_theme_font_size_override("font_size", 12)
	slbl.add_theme_color_override("font_color", Color("#c8bfa8"))
	slbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	tr_vb.add_child(slbl)
	slbl.owner = root

	var bret: Button = Button.new()
	bret.name = "BtnRetreat"
	bret.text = "Recuar ao Santuário"
	bret.custom_minimum_size = Vector2(220, 32)
	tr_vb.add_child(bret)
	bret.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://ui/TerroExpeditionHUD.tscn")
	root.free()


func _build_blessing_menu() -> void:
	var theme_res: Theme = load(THEME_PATH) as Theme
	var root: Control = Control.new()
	root.name = "TerroBlessingMenu"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = theme_res
	root.set_script(load("res://ui/TerroBlessingMenu.gd"))

	var bg: ColorRect = ColorRect.new()
	bg.name = "Backdrop"
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.color = Color(0.02, 0.025, 0.045, 0.76)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(bg)
	bg.owner = root

	var mp: PanelContainer = PanelContainer.new()
	mp.name = "MainPanel"
	mp.set_anchors_preset(Control.PRESET_CENTER)
	mp.offset_left = -360
	mp.offset_right = 360
	mp.offset_top = -195
	mp.offset_bottom = 195
	root.add_child(mp)
	mp.owner = root

	var mg: MarginContainer = MarginContainer.new()
	mg.name = "Margin"
	for side: String in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		mg.add_theme_constant_override(side, 18)
	mp.add_child(mg)
	mg.owner = root

	var vb: VBoxContainer = VBoxContainer.new()
	vb.name = "VBox"
	vb.add_theme_constant_override("separation", 10)
	mg.add_child(vb)
	vb.owner = root

	var tl: Label = Label.new()
	tl.name = "TitleLabel"
	tl.text = "RESSONÂNCIA CELESTIAL"
	tl.add_theme_font_size_override("font_size", 20)
	tl.add_theme_color_override("font_color", Color("#7ce8ff"))
	vb.add_child(tl)
	tl.owner = root

	var sl: Label = Label.new()
	sl.name = "SubtitleLabel"
	sl.text = "Escolha uma Bênção da Torre:"
	sl.add_theme_font_size_override("font_size", 14)
	sl.add_theme_color_override("font_color", Color("#e6c878"))
	vb.add_child(sl)
	sl.owner = root

	var cb: VBoxContainer = VBoxContainer.new()
	cb.name = "ChoicesBox"
	cb.size_flags_vertical = Control.SIZE_EXPAND_FILL
	cb.add_theme_constant_override("separation", 8)
	vb.add_child(cb)
	cb.owner = root

	var bcl: Button = Button.new()
	bcl.name = "BtnClose"
	bcl.text = "Deixar para Depois [Esc]"
	bcl.custom_minimum_size = Vector2(200, 34)
	vb.add_child(bcl)
	bcl.owner = root

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://ui/TerroBlessingMenu.tscn")
	root.free()


func _build_terro_floor_scene() -> void:
	var root: Node3D = Node3D.new()
	root.name = "TerroFloorScene"
	root.set_script(load("res://scenes/terro/TerroFloorScene.gd"))

	var env_node: WorldEnvironment = WorldEnvironment.new()
	env_node.name = "WorldEnvironment"
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#090d14")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.24, 0.28, 0.36)
	env.ambient_light_energy = 0.72
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.glow_enabled = true
	env.glow_intensity = 0.32
	env.glow_bloom = 0.05
	env.fog_enabled = true
	env.fog_light_color = Color("#0d1522")
	env.fog_density = 0.011
	env_node.environment = env
	root.add_child(env_node)
	env_node.owner = root

	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.name = "DirectionalLight3D"
	sun.rotation_degrees = Vector3(-45.0, -30.0, 0.0)
	sun.light_color = Color("#d8e4ff")
	sun.light_energy = 0.55
	sun.shadow_enabled = true
	root.add_child(sun)
	sun.owner = root

	var gf: Node3D = Node3D.new()
	gf.name = "GeneratedFloor"
	root.add_child(gf)
	gf.owner = root

	var inter: Node3D = Node3D.new()
	inter.name = "Interactables"
	root.add_child(inter)
	inter.owner = root

	# Offset BattleArena with real textured HD-2D stone floor & non-shadow light!
	var arena: Node3D = Node3D.new()
	arena.name = "BattleArena"
	arena.position = Vector3(120.0, 0.0, 120.0)
	root.add_child(arena)
	arena.owner = root

	var arena_floor: MeshInstance3D = MeshInstance3D.new()
	arena_floor.name = "ArenaFloorStone"
	var af_box: BoxMesh = BoxMesh.new()
	af_box.size = Vector3(18.0, 0.4, 13.0)
	arena_floor.mesh = af_box
	arena_floor.position = Vector3(0.0, -0.2, 0.0)
	var af_mat: StandardMaterial3D = StandardMaterial3D.new()
	af_mat.albedo_color = Color("#4a5160")
	af_mat.roughness = 0.85
	if ResourceLoader.exists("res://assets/textures/ruins_floor_tile.png"):
		af_mat.albedo_texture = load("res://assets/textures/ruins_floor_tile.png") as Texture2D
		af_mat.uv1_triplanar = true
		af_mat.uv1_world_triplanar = true
		af_mat.uv1_scale = Vector3(0.45, 0.45, 0.45)
		af_mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	arena_floor.material_override = af_mat
	arena.add_child(arena_floor)
	arena_floor.owner = root

	var arena_light: OmniLight3D = OmniLight3D.new()
	arena_light.name = "ArenaMainLight"
	arena_light.position = Vector3(0.0, 4.5, 2.0)
	arena_light.light_color = Color("#ffe8c8")
	arena_light.light_energy = 1.65
	arena_light.omni_range = 16.0
	arena_light.shadow_enabled = false
	arena.add_child(arena_light)
	arena_light.owner = root

	for px: float in [-5.6, 5.6]:
		var pinst: Node3D = _spawn_packed(arena, root, "res://assets/models/terro/fosso_rock_pillar.glb", "ArenaPillar_%d" % int(absf(px))) as Node3D
		pinst.position = Vector3(px, 0.0, -4.4)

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

	var bm: Node = Node.new()
	bm.name = "BattleManager"
	bm.set_script(load("res://scenes/battle/BattleManager.gd"))
	root.add_child(bm)
	bm.owner = root

	var player: Node3D = _spawn_packed(root, root, "res://scenes/characters/Player.tscn", "Player") as Node3D
	player.position = Vector3(0.0, 0.08, 0.6)

	var cam: Camera3D = Camera3D.new()
	cam.name = "HD2DCamera"
	cam.set_script(load("res://scenes/characters/HD2DCamera.gd"))
	cam.set("follow_offset", Vector3(0.0, 6.8, 10.6))
	cam.set("base_rotation_deg", Vector3(-31.5, 0.0, 0.0))
	cam.set("target_path", NodePath("../Player"))
	cam.current = true
	root.add_child(cam)
	cam.owner = root

	var hud_layer: CanvasLayer = CanvasLayer.new()
	hud_layer.name = "TerroHUDLayer"
	hud_layer.layer = 14
	root.add_child(hud_layer)
	hud_layer.owner = root
	_spawn_packed(hud_layer, root, "res://ui/TerroExpeditionHUD.tscn", "TerroExpeditionHUD")

	var ui_layer: CanvasLayer = CanvasLayer.new()
	ui_layer.name = "UILayer"
	ui_layer.layer = 20
	root.add_child(ui_layer)
	ui_layer.owner = root
	for upath: String in [
		"res://ui/BattleHUD.tscn",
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
	_spawn_packed(modal_layer, root, "res://ui/TerroBlessingMenu.tscn", "TerroBlessingMenu")

	var packed: PackedScene = PackedScene.new()
	packed.pack(root)
	ResourceSaver.save(packed, "res://scenes/terro/TerroFloorScene.tscn")
	root.free()
