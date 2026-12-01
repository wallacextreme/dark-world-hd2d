class_name TerroExpeditionHUD
extends Control

signal retreat_requested

@onready var title_label: Label = $TopLeftPanel/Margin/VBox/TitleLabel
@onready var floor_label: Label = $TopLeftPanel/Margin/VBox/FloorLabel
@onready var objective_label: Label = $TopLeftPanel/Margin/VBox/ObjectiveLabel
@onready var flavor_label: Label = get_node_or_null("TopLeftPanel/Margin/VBox/FlavorLabel") as Label
@onready var seed_label: Label = $TopRightPanel/Margin/VBox/SeedLabel
@onready var btn_retreat: Button = $TopRightPanel/Margin/VBox/BtnRetreat


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	if btn_retreat != null:
		btn_retreat.pressed.connect(func() -> void:
			AudioManager.play_sfx("ui_confirm")
			retreat_requested.emit()
		)
		btn_retreat.mouse_entered.connect(func() -> void:
			btn_retreat.grab_focus()
		)
	if not EventBus.state_changed.is_connected(_on_state_changed):
		EventBus.state_changed.connect(_on_state_changed)


func _on_state_changed(new_state: int) -> void:
	var st: GameManager.GameState = new_state as GameManager.GameState
	visible = st in [
		GameManager.GameState.EXPLORATION,
		GameManager.GameState.DIALOGUE,
	]


func update_floor_info(floor_data: TerroFloorData, region: TerroRegionData, extra_status: String = "") -> void:
	if floor_data == null or region == null:
		return
	var s_name: String = TerroTypes.structure_display_name(floor_data.structure)
	if title_label != null:
		title_label.text = "%s — %s" % [s_name.to_upper(), region.nome]
		title_label.add_theme_color_override("font_color", Color("#ff8888") if floor_data.structure == TerroTypes.Structure.FOSSO else Color("#7ce8ff"))
	if floor_label != null:
		var tag: String = " [CHEFE REGIONAL]" if TerroTypes.is_boss_floor(floor_data.floor_num) else (" [CHECKPOINT]" if TerroTypes.is_checkpoint_floor(floor_data.floor_num) else "")
		floor_label.text = "Andar %d / 150  •  Região %d (%d/10)%s" % [
			floor_data.floor_num, floor_data.region_index, floor_data.local_floor, tag
		]
	if objective_label != null:
		var pri_title: String = str(floor_data.primary_objective.get("title", "Exploração"))
		var done_tag: String = " ✔" if bool(floor_data.primary_objective.get("completed", false)) else ""
		objective_label.text = "Objetivo: %s%s  |  Salas: %d" % [pri_title, done_tag, floor_data.rooms.size()]
	if flavor_label != null:
		if not extra_status.is_empty():
			flavor_label.text = extra_status
		elif floor_data.structure == TerroTypes.Structure.FOSSO:
			flavor_label.text = "Pressão: %s" % region.abyss_pressure_tag
		else:
			flavor_label.text = "Ressonância Celestial: Altares ativos na Torre"
	if seed_label != null:
		seed_label.text = "Seed: %d  |  Módulos: %d" % [floor_data.floor_seed, floor_data.rooms.size()]
