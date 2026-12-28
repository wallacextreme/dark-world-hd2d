class_name WorldMap
extends Control

const REGIONS: Array[Dictionary] = [
	{
		"id": "valenfort_village",
		"name": "Vila de Valenfort",
		"scene": "res://scenes/world/MainWorld.tscn",
		"spawn": "spawn_south_gate",
		"unlocked": true,
		"danger": "Seguro (Base)",
		"services": "Taverna / Forja / Biblioteca / Feira do Leste",
		"desc": "A oeste da forja, a Rua dos Ofícios leva à relojoaria e à botica. Para chegar ao porto, atravesse a feira a leste.",
		"pin_norm": Vector2(0.333, 0.500),
	},
	{
		"id": "outskirts_road",
		"name": "Estrada do Crepúsculo",
		"scene": "res://scenes/world/OutskirtsRoad.tscn",
		"spawn": "spawn_from_village",
		"unlocked": true,
		"danger": "Lv. 3–5 (Perigoso)",
		"services": "Rota Florestal / Combates / Posto do Porto",
		"desc": "Trilha antiga entre ruínas e florestas onde Sentinelas Magitek e Lobos Mecânicos patrulham à noite.",
		"pin_norm": Vector2(0.424, 0.435),
	},
	{
		"id": "ash_port",
		"name": "Porto de Cinzas",
		"scene": "res://scenes/world/AshPort.tscn",
		"spawn": "spawn_quay",
		"unlocked": true,
		"danger": "Seguro (Docas)",
		"services": "Cais / Hospedaria / Travessias",
		"desc": "Siga pelo píer central até o arco azul da Cisterna das Marés. A Casa de Mapas fica a oeste e a Tecelagem a leste.",
		"pin_norm": Vector2(0.211, 0.680),
	},
	{
		"id": "magitek_ruins",
		"name": "Ruínas Magitek",
		"scene": "res://scenes/world/MagitekRuins.tscn",
		"spawn": "spawn_entrance",
		"unlocked": true,
		"danger": "Lv. 5+ (Dungeon / Chefe)",
		"services": "Puzzle / Baú Lendário / Chefe",
		"desc": "Sítio escavado de tecnologia arcana antiga guardado pelo Colosso Magitek MK-IV.",
		"pin_norm": Vector2(0.555, 0.625),
	},
	{
		"id": "colosseum_arena",
		"name": "Coliseu dos Campeões",
		"scene": "res://scenes/world/ColosseumArena.tscn",
		"spawn": "spawn_entrance",
		"unlocked": true,
		"danger": "Lv. 4–12 (Boss Rush 6 Tiers)",
		"services": "Arena de Chefes / Prêmios Únicos",
		"desc": "Grande arena imperial de combates contra 6 chefes colossais com recompensas lendárias.",
		"pin_norm": Vector2(0.640, 0.440),
	},
	{
		"id": "glacial_peak",
		"name": "Pico Glacial",
		"scene": "res://scenes/world/GlacialPeak.tscn",
		"spawn": "square",
		"unlocked": true,
		"danger": "Vila segura / Gruta com combates",
		"services": "Hospedaria / Observatório / Gruta",
		"desc": "Entre pela praça da vila. A hospedaria fica a oeste e o observatório a leste. O arco de gelo leva à Gruta dos Sinos.",
		"pin_norm": Vector2(0.568, 0.255),
	},
	{
		"id": "terro_sanctuary",
		"name": "Santuário de Terro",
		"scene": "res://scenes/terro/TerroSanctuary.tscn",
		"spawn": "spawn_entrance",
		"unlocked": true,
		"danger": "Lv. 3–60+ (300 Níveis)",
		"services": "Portais Fosso & Torre / Cristal",
		"desc": "A Cicatriz do Mundo: hub ancestral que conecta os 150 níveis do Fosso e os 150 níveis da Torre em 30 regiões.",
		"pin_norm": Vector2(0.755, 0.305),
	},
]

@onready var map_canvas: TextureRect = $MapCanvas
@onready var pins_layer: Control = $MapCanvas/PinsLayer
@onready var info_title: Label = $SidePanel/Margin/VBox/RegionTitle
@onready var info_body: RichTextLabel = $SidePanel/Margin/VBox/RegionBody
@onready var travel_btn: Button = $SidePanel/Margin/VBox/BtnTravel
@onready var close_btn: Button = $SidePanel/Margin/VBox/BtnClose

var _selected_idx: int = 0
var _pin_buttons: Array[Button] = []


func _ready() -> void:
	visible = false
	EventBus.world_map_requested.connect(open_map)
	if map_canvas != null and ResourceLoader.exists("res://assets/ui/world_map_continent.png"):
		map_canvas.texture = load("res://assets/ui/world_map_continent.png") as Texture2D
	if travel_btn != null:
		travel_btn.pressed.connect(_on_travel_pressed)
		travel_btn.mouse_entered.connect(func() -> void:
			if not travel_btn.disabled:
				travel_btn.grab_focus()
		)
	if close_btn != null:
		close_btn.pressed.connect(close_map)
		close_btn.mouse_entered.connect(func() -> void:
			close_btn.grab_focus()
		)
	_build_pins()


func _build_pins() -> void:
	if pins_layer == null:
		return
	for c: Node in pins_layer.get_children():
		c.queue_free()
	_pin_buttons.clear()

	for i: int in range(REGIONS.size()):
		var reg: Dictionary = REGIONS[i]
		var btn: Button = Button.new()
		var unlocked: bool = bool(reg["unlocked"])
		btn.text = ("★ %s" % str(reg["name"])) if unlocked else ("🔒 %s" % str(reg["name"]))
		btn.custom_minimum_size = Vector2(185, 34)
		btn.anchor_left = (reg["pin_norm"] as Vector2).x
		btn.anchor_top = (reg["pin_norm"] as Vector2).y
		btn.anchor_right = (reg["pin_norm"] as Vector2).x
		btn.anchor_bottom = (reg["pin_norm"] as Vector2).y
		btn.offset_left = -92
		btn.offset_top = -17
		btn.offset_right = 92
		btn.offset_bottom = 17
		var idx: int = i
		btn.focus_entered.connect(func() -> void:
			_selected_idx = idx
			_refresh_side_panel()
		)
		btn.mouse_entered.connect(func() -> void:
			btn.grab_focus()
			_selected_idx = idx
			_refresh_side_panel()
		)
		btn.pressed.connect(func() -> void:
			_selected_idx = idx
			btn.grab_focus()
			_refresh_side_panel()
			_on_travel_pressed()
		)
		pins_layer.add_child(btn)
		_pin_buttons.append(btn)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_world_map"):
		if visible:
			close_map()
			get_viewport().set_input_as_handled()
		elif GameManager.can_open_menu():
			open_map()
			get_viewport().set_input_as_handled()
	elif visible and event.is_action_pressed("ui_cancel"):
		close_map()
		get_viewport().set_input_as_handled()


func _input(event: InputEvent) -> void:
	if visible and event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.pressed and mb.button_index == MOUSE_BUTTON_RIGHT:
			close_map()
			get_viewport().set_input_as_handled()


func open_map() -> void:
	if visible or not GameManager.can_open_menu():
		return
	GameManager.set_state(GameManager.GameState.WORLD_MAP)
	AudioManager.play_sfx("ui_confirm")
	visible = true

	for i: int in range(REGIONS.size()):
		if str(REGIONS[i]["id"]) == GameManager.current_region_id:
			_selected_idx = i
			break

	_refresh_pins()
	_refresh_side_panel()
	await get_tree().process_frame
	if _selected_idx >= 0 and _selected_idx < _pin_buttons.size():
		_pin_buttons[_selected_idx].grab_focus()


func close_map() -> void:
	if not visible:
		return
	AudioManager.play_sfx("ui_cancel")
	visible = false
	if GameManager.current_state == GameManager.GameState.WORLD_MAP:
		GameManager.set_state(GameManager.GameState.EXPLORATION)


func _refresh_pins() -> void:
	for i: int in range(REGIONS.size()):
		if i >= _pin_buttons.size():
			continue
		var reg: Dictionary = REGIONS[i]
		var btn: Button = _pin_buttons[i]
		var is_here: bool = str(reg["id"]) == GameManager.current_region_id
		var unlocked: bool = bool(reg["unlocked"])
		if is_here:
			btn.text = "● %s (Aqui)" % str(reg["name"])
			btn.add_theme_color_override("font_color", Color("#ffdf5a"))
		elif str(reg["id"]) == "magitek_ruins" and GameManager.is_boss_defeated("colosso_magitek"):
			btn.text = "★ %s [Chefe ★]" % str(reg["name"])
			btn.add_theme_color_override("font_color", Color("#ffdf5a"))
		elif str(reg["id"]) == "colosseum_arena":
			var ac: int = GameManager.get_arena_cleared_count()
			btn.text = ("⚔ %s (%d/6)" % [str(reg["name"]), ac]) if ac < 6 else ("★ %s [Campeão]" % str(reg["name"]))
			btn.add_theme_color_override("font_color", Color("#ffdf5a") if ac >= 6 else Color("#7ce8ff"))
		elif str(reg["id"]) == "terro_sanctuary":
			var fs: Dictionary = GameManager.terro_progress.get_summary(TerroTypes.Structure.FOSSO)
			var ts: Dictionary = GameManager.terro_progress.get_summary(TerroTypes.Structure.TORRE)
			btn.text = "✦ %s (F:%d | T:%d)" % [str(reg["name"]), int(fs["highest_floor"]), int(ts["highest_floor"])]
			btn.add_theme_color_override("font_color", Color("#d8a6ff"))
		elif unlocked:
			btn.text = "★ %s" % str(reg["name"])
			btn.add_theme_color_override("font_color", Color("#f2efe6"))
		else:
			btn.text = "🔒 %s" % str(reg["name"])
			btn.add_theme_color_override("font_color", Color("#8a8f9b"))


func _refresh_side_panel() -> void:
	var reg: Dictionary = REGIONS[_selected_idx]
	var rid: String = str(reg["id"])
	var unlocked: bool = bool(reg["unlocked"])
	var is_here: bool = rid == GameManager.current_region_id

	if info_title != null:
		info_title.text = str(reg["name"])

	var chest_line: String = ""
	if GameManager.region_chest_totals.has(rid):
		var opened: int = GameManager.get_region_chests_opened(rid)
		var total: int = int(GameManager.region_chest_totals[rid])
		chest_line = "\n[color=#c8bfa8]Baús Coletados:[/color] %d / %d" % [opened, total]
	if rid == "magitek_ruins":
		var boss_tag: String = "[color=#ffdf5a]Derrotado ★[/color]" if GameManager.is_boss_defeated("colosso_magitek") else "[color=#ff7864]Ativo[/color]"
		chest_line += "\n[color=#c8bfa8]Chefe: Colosso Magitek:[/color] %s" % boss_tag
	elif rid == "colosseum_arena":
		GameManager.update_arena_rank()
		chest_line += "\n[color=#e6c878]Rank:[/color] %s\n[color=#c8bfa8]Chefes Derrotados:[/color] %d / 6\n[color=#ffdf5a]Recompensa Suprema:[/color] Selo do Campeão" % [
			GameManager.arena_rank_title, GameManager.get_arena_cleared_count()
		]
	elif rid == "terro_sanctuary":
		var f_sum: Dictionary = GameManager.terro_progress.get_summary(TerroTypes.Structure.FOSSO)
		var t_sum: Dictionary = GameManager.terro_progress.get_summary(TerroTypes.Structure.TORRE)
		chest_line += "\n[color=#ff6e6e]O Fosso:[/color] Nv. Max %d  |  Chefes %d/15  |  Regiões %d/15\n[color=#7ce8ff]A Torre:[/color] Nv. Max %d  |  Chefes %d/15  |  Regiões %d/15" % [
			int(f_sum["highest_floor"]), int(f_sum["bosses_defeated_count"]), int(f_sum["unlocked_regions_count"]),
			int(t_sum["highest_floor"]), int(t_sum["bosses_defeated_count"]), int(t_sum["unlocked_regions_count"]),
		]

	var status_tag: String = "[color=#6ee68a]Você está aqui[/color]" if is_here else ("[color=#e6c878]Desbloqueada[/color]" if unlocked else "[color=#ee6b6b]Bloqueada (Em Breve)[/color]")
	if info_body != null:
		info_body.text = (
			"%s\n\n" % status_tag
			+ "[color=#c8bfa8]Perigo:[/color] %s\n" % str(reg["danger"])
			+ "[color=#c8bfa8]Serviços:[/color] %s%s\n\n" % [str(reg["services"]), chest_line]
			+ "%s\n\n[color=#e6c878]Ouro da Party: %d G[/color]" % [str(reg["desc"]), GameManager.gold]
		)

	if travel_btn != null:
		travel_btn.disabled = (not unlocked) or is_here
		travel_btn.text = "Região Atual" if is_here else ("Viagem Rápida [Enter]" if unlocked else "Indisponível")


func _on_travel_pressed() -> void:
	var reg: Dictionary = REGIONS[_selected_idx]
	if not bool(reg["unlocked"]):
		AudioManager.play_sfx("ui_cancel")
		return
	var target_scene: String = str(reg["scene"])
	var target_spawn: String = str(reg["spawn"])
	if str(reg["id"]) == GameManager.current_region_id:
		close_map()
		return
	AudioManager.play_sfx("ui_confirm")
	visible = false
	SceneTransition.transition_to(target_scene, target_spawn)
