class_name TerroRegionData
extends Resource

@export var id: String = ""
@export var structure: TerroTypes.Structure = TerroTypes.Structure.FOSSO
@export var region_index: int = 1
@export var floor_start: int = 1
@export var floor_end: int = 10

@export var nome: String = ""
@export var subtitulo: String = ""
@export_multiline var descricao: String = ""

@export var kit_id: String = ""
@export var palette_primary: Color = Color.WHITE
@export var palette_secondary: Color = Color.GRAY
@export var palette_accent: Color = Color.GOLD
@export var fog_color: Color = Color(0.05, 0.06, 0.09)
@export var lighting_preset: String = ""
@export var post_grade_preset: String = ""

@export var prop_tags: Array[String] = []
@export var particle_tag: String = ""
@export var bgm_id: String = ""
@export var ambience_id: String = ""
@export var boss_bgm_id: String = "bgm_boss"

@export var enemy_pool_ids: Array[String] = []
@export var allowed_modifiers: Array[int] = []
@export var compatible_rooms: Array[int] = []
@export var possible_objectives: Array[int] = []
@export var possible_events: Array[int] = []
@export var hazard_tags: Array[String] = []
@export var puzzle_tags: Array[String] = []
@export var abyss_pressure_tag: String = ""
@export var celestial_blessing_tags: Array[String] = []

@export var boss_id: String = ""
@export var boss_name: String = ""
@export var boss_title: String = ""
@export var boss_is_supreme: bool = false

@export var reward_item_id: String = ""
@export var reward_gold_bonus: int = 300
@export var reward_exp_bonus: int = 250
@export var recommended_level: int = 4


func contains_floor(floor_num: int) -> bool:
	return floor_num >= floor_start and floor_num <= floor_end


func get_boss_floor() -> int:
	return floor_end


func validate() -> Array[String]:
	var errs: Array[String] = []
	if id.is_empty():
		errs.append("Region id is empty")
	if nome.is_empty():
		errs.append("Region '%s' nome is empty" % id)
	if descricao.is_empty():
		errs.append("Region '%s' descricao is empty" % id)
	if region_index < 1 or region_index > TerroTypes.REGIONS_PER_STRUCTURE:
		errs.append("Region '%s' invalid region_index=%d" % [id, region_index])
	var expected_start: int = (region_index - 1) * TerroTypes.FLOORS_PER_REGION + 1
	var expected_end: int = region_index * TerroTypes.FLOORS_PER_REGION
	if floor_start != expected_start or floor_end != expected_end:
		errs.append("Region '%s' floor range %d..%d != %d..%d" % [id, floor_start, floor_end, expected_start, expected_end])
	if kit_id.is_empty():
		errs.append("Region '%s' kit_id is empty" % id)
	if lighting_preset.is_empty() or post_grade_preset.is_empty():
		errs.append("Region '%s' lighting/post_grade preset is empty" % id)
	if bgm_id.is_empty() or ambience_id.is_empty():
		errs.append("Region '%s' audio preset is empty" % id)
	if enemy_pool_ids.is_empty():
		errs.append("Region '%s' enemy_pool_ids is empty" % id)
	if compatible_rooms.is_empty():
		errs.append("Region '%s' compatible_rooms is empty" % id)
	if possible_objectives.is_empty():
		errs.append("Region '%s' possible_objectives is empty" % id)
	if possible_events.is_empty():
		errs.append("Region '%s' possible_events is empty" % id)
	if prop_tags.is_empty():
		errs.append("Region '%s' prop_tags is empty" % id)
	if boss_id.is_empty() or boss_name.is_empty():
		errs.append("Region '%s' missing boss_id or boss_name" % id)
	if region_index == TerroTypes.REGIONS_PER_STRUCTURE and not boss_is_supreme:
		errs.append("Region '%s' (final region) must have boss_is_supreme=true" % id)
	if region_index < TerroTypes.REGIONS_PER_STRUCTURE and boss_is_supreme:
		errs.append("Region '%s' (non-final) must not have boss_is_supreme=true" % id)
	if structure == TerroTypes.Structure.FOSSO and abyss_pressure_tag.is_empty():
		errs.append("Fosso region '%s' missing abyss_pressure_tag" % id)
	if structure == TerroTypes.Structure.TORRE and celestial_blessing_tags.is_empty():
		errs.append("Torre region '%s' missing celestial_blessing_tags" % id)
	if reward_item_id.is_empty():
		errs.append("Region '%s' missing reward_item_id" % id)
	if recommended_level < 1:
		errs.append("Region '%s' invalid recommended_level=%d" % [id, recommended_level])
	return errs
