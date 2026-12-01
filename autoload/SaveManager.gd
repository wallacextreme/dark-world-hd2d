extends Node

const SAVE_VERSION: int = 1
const MAX_SLOTS: int = 3
const SAVE_DIR: String = "user://saves"


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(SAVE_DIR)


func get_slot_path(slot: int) -> String:
	return "%s/slot_%d.json" % [SAVE_DIR, clampi(slot, 1, MAX_SLOTS)]


func save_game(slot: int) -> bool:
	if slot < 1 or slot > MAX_SLOTS:
		return false
	DirAccess.make_dir_recursive_absolute(SAVE_DIR)

	var scene: Node = get_tree().current_scene
	var scene_path: String = scene.scene_file_path if scene != null and not scene.scene_file_path.is_empty() else "res://scenes/world/MainWorld.tscn"
	var player_pos: Vector3 = Vector3(-0.8, 0.06, 2.8)
	if scene != null:
		var player_node: Node3D = scene.get_node_or_null("Player") as Node3D
		if player_node != null:
			player_pos = player_node.global_position

	var now: Dictionary = Time.get_datetime_dict_from_system()
	var ts_str: String = "%02d/%02d/%04d %02d:%02d" % [
		int(now.get("day", 1)),
		int(now.get("month", 1)),
		int(now.get("year", 2026)),
		int(now.get("hour", 0)),
		int(now.get("minute", 0)),
	]
	var ts_unix: int = int(Time.get_unix_time_from_system())

	var summary_parts: Array[String] = []
	var party_arr: Array[Dictionary] = []
	for c: CharacterData in GameManager.party:
		summary_parts.append("%s Nv.%d" % [c.nome, c.level])
		var spells_copy: Array[String] = []
		for sid: String in c.learned_spell_ids:
			spells_copy.append(sid)
		party_arr.append({
			"id": c.id,
			"level": c.level,
			"current_exp": c.current_exp,
			"max_hp": c.max_hp,
			"max_mp": c.max_mp,
			"ataque_base": c.ataque_base,
			"magia_base": c.magia_base,
			"defesa_base": c.defesa_base,
			"velocidade_base": c.velocidade_base,
			"current_hp": GameManager.get_hero_hp(c),
			"current_mp": GameManager.get_hero_mp(c),
			"arma_id": c.arma_equipada.id if c.arma_equipada != null else "",
			"armadura_id": c.armadura_equipada.id if c.armadura_equipada != null else "",
			"reliquia_id": c.reliquia_equipada.id if c.reliquia_equipada != null else "",
			"learned_spell_ids": spells_copy,
		})

	var inv_ids: Array[String] = []
	for item: EquipmentData in GameManager.inventory:
		if item != null:
			inv_ids.append(item.id)

	var bosses_count: int = 0
	for b_val: Variant in GameManager.defeated_bosses.values():
		if bool(b_val):
			bosses_count += 1

	var data: Dictionary = {
		"save_version": SAVE_VERSION,
		"meta": {
			"slot_index": slot,
			"timestamp_str": ts_str,
			"timestamp_unix": ts_unix,
			"playtime_seconds": GameManager.playtime_seconds,
			"region_id": GameManager.current_region_id,
			"region_name": GameManager.get_region_display_name(GameManager.current_region_id),
			"party_summary": "  •  ".join(summary_parts),
			"gold": GameManager.gold,
			"bosses_defeated_count": bosses_count,
		},
		"world": {
			"scene_path": scene_path,
			"region_id": GameManager.current_region_id,
			"player_pos": [player_pos.x, player_pos.y, player_pos.z],
			"camera_mode": int(GameManager.camera_mode),
			"camera_yaw_step": GameManager.isometric_yaw_step,
			"opened_chests": GameManager.opened_chests.duplicate(true),
			"chest_regions": GameManager.chest_regions.duplicate(true),
			"solved_puzzles": GameManager.solved_puzzles.duplicate(true),
			"defeated_bosses": GameManager.defeated_bosses.duplicate(true),
			"unlocked_regions": GameManager.unlocked_regions.duplicate(true),
			"arena_cleared_tiers": GameManager.arena_cleared_tiers.duplicate(true),
			"arena_claimed_rewards": GameManager.arena_claimed_rewards.duplicate(true),
			"arena_rank_title": GameManager.arena_rank_title,
		},
		"economy": {
			"gold": GameManager.gold,
			"party_exp": GameManager.party_exp,
			"inventory_ids": inv_ids,
		},
		"party": party_arr,
		"quests": QuestManager.serialize(),
	}

	var f: FileAccess = FileAccess.open(get_slot_path(slot), FileAccess.WRITE)
	if f == null:
		push_warning("SaveManager: failed to write slot %d" % slot)
		return false
	f.store_string(JSON.stringify(data, "\t"))
	f.close()
	AudioManager.play_sfx("crystal_heal")
	return true


func load_game(slot: int) -> bool:
	var raw: Dictionary = _read_raw_slot(slot)
	if raw.is_empty():
		return false

	Engine.time_scale = 1.0
	GameManager.reset_for_new_game()

	var meta: Dictionary = raw.get("meta", {}) as Dictionary
	var world: Dictionary = raw.get("world", {}) as Dictionary
	var eco: Dictionary = raw.get("economy", {}) as Dictionary
	var party_data: Array = raw.get("party", []) as Array

	GameManager.playtime_seconds = float(meta.get("playtime_seconds", 0.0))
	GameManager.gold = int(eco.get("gold", 600))
	GameManager.party_exp = int(eco.get("party_exp", 0))
	EventBus.gold_changed.emit(GameManager.gold)

	GameManager.inventory.clear()
	for raw_id: Variant in (eco.get("inventory_ids", []) as Array):
		var eq: EquipmentData = GameManager.load_item_by_id(str(raw_id))
		if eq != null:
			GameManager.inventory.append(eq)

	GameManager.opened_chests = (world.get("opened_chests", {}) as Dictionary).duplicate(true)
	GameManager.chest_regions = (world.get("chest_regions", {}) as Dictionary).duplicate(true)
	GameManager.solved_puzzles = (world.get("solved_puzzles", {"ruins_lever_seal": false}) as Dictionary).duplicate(true)
	GameManager.defeated_bosses = (world.get("defeated_bosses", {"colosso_magitek": false}) as Dictionary).duplicate(true)
	GameManager.unlocked_regions = (world.get("unlocked_regions", {
		"valenfort_village": true,
		"outskirts_road": true,
		"magitek_ruins": true,
		"colosseum_arena": true,
	}) as Dictionary).duplicate(true)
	GameManager.unlocked_regions["colosseum_arena"] = true
	GameManager.arena_cleared_tiers = (world.get("arena_cleared_tiers", {}) as Dictionary).duplicate(true)
	GameManager.arena_claimed_rewards = (world.get("arena_claimed_rewards", {}) as Dictionary).duplicate(true)
	GameManager.update_arena_rank()

	for raw_hero: Variant in party_data:
		if not (raw_hero is Dictionary):
			continue
		var hd: Dictionary = raw_hero as Dictionary
		var c: CharacterData = GameManager.get_character(str(hd.get("id", "")))
		if c == null:
			continue
		c.level = int(hd.get("level", 1))
		c.current_exp = int(hd.get("current_exp", 0))
		c.max_hp = int(hd.get("max_hp", c.max_hp))
		c.max_mp = int(hd.get("max_mp", c.max_mp))
		c.ataque_base = int(hd.get("ataque_base", c.ataque_base))
		c.magia_base = int(hd.get("magia_base", c.magia_base))
		c.defesa_base = int(hd.get("defesa_base", c.defesa_base))
		c.velocidade_base = int(hd.get("velocidade_base", c.velocidade_base))
		c.arma_equipada = GameManager.load_item_by_id(str(hd.get("arma_id", "")))
		c.armadura_equipada = GameManager.load_item_by_id(str(hd.get("armadura_id", "")))
		c.reliquia_equipada = GameManager.load_item_by_id(str(hd.get("reliquia_id", "")))
		var restored_spells: Array[String] = []
		for sid: Variant in (hd.get("learned_spell_ids", []) as Array):
			restored_spells.append(str(sid))
		c.learned_spell_ids = restored_spells
		GameManager.set_hero_hp(c, int(hd.get("current_hp", c.max_hp)))
		GameManager.set_hero_mp(c, int(hd.get("current_mp", c.max_mp)))

	var cam_mode_i: int = clampi(int(world.get("camera_mode", 0)), 0, 2)
	var yaw_step_i: int = int(world.get("camera_yaw_step", 0))
	GameManager.set_camera_mode(cam_mode_i as GameManager.CameraMode, yaw_step_i)

	var pos_arr: Array = world.get("player_pos", [-0.8, 0.06, 2.8]) as Array
	if pos_arr.size() >= 3:
		GameManager.pending_world_pos = Vector3(float(pos_arr[0]), float(pos_arr[1]), float(pos_arr[2]))
		GameManager.has_pending_world_pos = true

	var target_scene: String = str(world.get("scene_path", "res://scenes/world/MainWorld.tscn"))
	if not ResourceLoader.exists(target_scene):
		target_scene = "res://scenes/world/MainWorld.tscn"
	GameManager.current_region_id = str(world.get("region_id", "valenfort_village"))

	QuestManager.deserialize(raw.get("quests", {}) as Dictionary)

	AudioManager.play_sfx("ui_confirm")
	SceneTransition.transition_to(target_scene, "", 0.25)
	return true


func get_slot_metadata(slot: int) -> Dictionary:
	var raw: Dictionary = _read_raw_slot(slot)
	if raw.is_empty():
		return {"exists": false, "slot_index": slot}
	var meta: Dictionary = (raw.get("meta", {}) as Dictionary).duplicate(true)
	meta["exists"] = true
	meta["slot_index"] = slot
	return meta


func get_most_recent_slot() -> int:
	var best_slot: int = -1
	var best_ts: int = -1
	for s: int in range(1, MAX_SLOTS + 1):
		var meta: Dictionary = get_slot_metadata(s)
		if bool(meta.get("exists", false)):
			var ts: int = int(meta.get("timestamp_unix", 0))
			if ts >= best_ts:
				best_ts = ts
				best_slot = s
	return best_slot


func delete_slot(slot: int) -> bool:
	var path: String = get_slot_path(slot)
	if not FileAccess.file_exists(path):
		return false
	return DirAccess.remove_absolute(ProjectSettings.globalize_path(path)) == OK


func start_new_game() -> void:
	Engine.time_scale = 1.0
	GameManager.reset_for_new_game()
	QuestManager.reset_for_new_game()
	AudioManager.play_sfx("ui_confirm")
	SceneTransition.transition_to("res://scenes/world/MainWorld.tscn", "spawn_default", 0.30)


func format_playtime(sec: float) -> String:
	var total: int = maxi(0, int(sec))
	var hrs: int = total / 3600
	var mins: int = (total % 3600) / 60
	var secs: int = total % 60
	return "%02d:%02d:%02d" % [hrs, mins, secs]


func _read_raw_slot(slot: int) -> Dictionary:
	var path: String = get_slot_path(slot)
	if not FileAccess.file_exists(path):
		return {}
	var txt: String = FileAccess.get_file_as_string(path)
	if txt.is_empty():
		return {}
	var parsed: Variant = JSON.parse_string(txt)
	if not (parsed is Dictionary):
		return {}
	var d: Dictionary = parsed as Dictionary
	if int(d.get("save_version", 0)) != SAVE_VERSION or not d.has("world") or not d.has("party"):
		return {}
	return d
