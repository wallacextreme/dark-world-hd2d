extends Node

const SAVE_VERSION: int = 2
const MIN_SUPPORTED_VERSION: int = 1
const MAX_SLOTS: int = 3
const SAVE_DIR: String = "user://saves"


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(SAVE_DIR)


func get_slot_path(slot: int) -> String:
	return "%s/slot_%d.json" % [SAVE_DIR, clampi(slot, 1, MAX_SLOTS)]


func get_backup_path(slot: int) -> String:
	return "%s/slot_%d.json.bak" % [SAVE_DIR, clampi(slot, 1, MAX_SLOTS)]


func get_temp_path(slot: int) -> String:
	return "%s/slot_%d.json.tmp" % [SAVE_DIR, clampi(slot, 1, MAX_SLOTS)]


static func migrate_save_dict(raw: Dictionary) -> Dictionary:
	if raw.is_empty():
		return {}
	var ver: int = int(raw.get("save_version", 0))
	if ver < MIN_SUPPORTED_VERSION or ver > SAVE_VERSION:
		return {}
	if not (raw.get("world", null) is Dictionary) or not (raw.get("party", null) is Array):
		return {}

	var d: Dictionary = raw.duplicate(true)
	var world: Dictionary = (d.get("world", {}) as Dictionary).duplicate(true)
	var unlocked: Dictionary = (world.get("unlocked_regions", {}) as Dictionary).duplicate(true)
	unlocked["terro_sanctuary"] = true
	world["unlocked_regions"] = unlocked
	if not (world.get("terro_runtime", null) is Dictionary):
		world["terro_runtime"] = {"in_terro_floor": false}
	d["world"] = world

	var meta: Dictionary = (d.get("meta", {}) as Dictionary).duplicate(true)
	if not meta.has("terro_summary"):
		meta["terro_summary"] = ""
	d["meta"] = meta

	if not (d.get("terro_progress", null) is Dictionary) or (d["terro_progress"] as Dictionary).is_empty():
		var fresh_terro: TerroProgressState = TerroProgressState.new()
		d["terro_progress"] = fresh_terro.serialize()

	if not (d.get("bestiary", null) is Dictionary):
		d["bestiary"] = {}

	d["save_version"] = SAVE_VERSION
	return d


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

	var f_sum: Dictionary = GameManager.terro_progress.get_summary(TerroTypes.Structure.FOSSO)
	var t_sum: Dictionary = GameManager.terro_progress.get_summary(TerroTypes.Structure.TORRE)
	var f_hi: int = int(f_sum.get("highest_floor", 0))
	var t_hi: int = int(t_sum.get("highest_floor", 0))
	var terro_sum_str: String = ("Fosso %d/150 • Torre %d/150" % [f_hi, t_hi]) if (f_hi > 0 or t_hi > 0) else ""

	var region_display: String = GameManager.get_region_display_name(GameManager.current_region_id)
	var terro_runtime: Dictionary = {"in_terro_floor": false}
	var floor_scene: TerroFloorScene = scene as TerroFloorScene
	if floor_scene != null and floor_scene.active_floor_data != null:
		var fd: TerroFloorData = floor_scene.active_floor_data
		terro_runtime = {
			"in_terro_floor": true,
			"structure": int(fd.structure),
			"floor_num": fd.floor_num,
			"floor_seed": fd.floor_seed,
			"region_id": fd.region_id,
		}
		var rname: String = floor_scene.active_region.nome if floor_scene.active_region != null else fd.region_id
		region_display = "%s — Andar %d (%s)" % [
			TerroTypes.structure_display_name(fd.structure), fd.floor_num, rname
		]

	var data: Dictionary = {
		"save_version": SAVE_VERSION,
		"meta": {
			"slot_index": slot,
			"timestamp_str": ts_str,
			"timestamp_unix": ts_unix,
			"playtime_seconds": GameManager.playtime_seconds,
			"region_id": GameManager.current_region_id,
			"region_name": region_display,
			"party_summary": "  •  ".join(summary_parts),
			"gold": GameManager.gold,
			"bosses_defeated_count": bosses_count,
			"terro_summary": terro_sum_str,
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
			"terro_runtime": terro_runtime,
		},
		"economy": {
			"gold": GameManager.gold,
			"party_exp": GameManager.party_exp,
			"inventory_ids": inv_ids,
		},
		"party": party_arr,
		"quests": QuestManager.serialize(),
		"terro_progress": GameManager.terro_progress.serialize(),
		"bestiary": BestiaryManager.serialize() if BestiaryManager != null else {},
	}

	var json_text: String = JSON.stringify(data, "\t")
	if not (JSON.parse_string(json_text) is Dictionary):
		push_warning("SaveManager: serialized JSON verification failed for slot %d" % slot)
		return false

	var dst_path: String = get_slot_path(slot)
	var bak_path: String = get_backup_path(slot)
	var tmp_path: String = get_temp_path(slot)
	var dst_abs: String = ProjectSettings.globalize_path(dst_path)
	var bak_abs: String = ProjectSettings.globalize_path(bak_path)
	var tmp_abs: String = ProjectSettings.globalize_path(tmp_path)

	var f: FileAccess = FileAccess.open(tmp_path, FileAccess.WRITE)
	if f == null:
		push_warning("SaveManager: failed to open temp file for slot %d" % slot)
		return false
	f.store_string(json_text)
	f.flush()
	f.close()

	if FileAccess.file_exists(dst_path):
		var bak_err: Error = DirAccess.copy_absolute(dst_abs, bak_abs)
		if bak_err != OK:
			push_warning("SaveManager: backup copy failed for slot %d (err %d)" % [slot, int(bak_err)])
		DirAccess.remove_absolute(dst_abs)

	var ren_err: Error = DirAccess.rename_absolute(tmp_abs, dst_abs)
	if ren_err != OK:
		push_warning("SaveManager: atomic rename failed for slot %d (err %d)" % [slot, int(ren_err)])
		if FileAccess.file_exists(bak_path):
			DirAccess.copy_absolute(bak_abs, dst_abs)
		return false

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
		"terro_sanctuary": true,
	}) as Dictionary).duplicate(true)
	GameManager.unlocked_regions["ash_port"] = true
	GameManager.unlocked_regions["glacial_peak"] = true
	GameManager.unlocked_regions["colosseum_arena"] = true
	GameManager.unlocked_regions["terro_sanctuary"] = true
	GameManager.arena_cleared_tiers = (world.get("arena_cleared_tiers", {}) as Dictionary).duplicate(true)
	GameManager.arena_claimed_rewards = (world.get("arena_claimed_rewards", {}) as Dictionary).duplicate(true)
	GameManager.update_arena_rank()

	GameManager.terro_progress.deserialize(raw.get("terro_progress", {}) as Dictionary)
	GameManager.terro_pending_launch.clear()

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
	if target_scene == "res://scenes/terro/TerroFloorScene.tscn":
		var trt: Dictionary = world.get("terro_runtime", {}) as Dictionary
		var st_int: int = int(trt.get("structure", 0))
		var fl_num: int = int(trt.get("floor_num", 1))
		if bool(trt.get("in_terro_floor", false)) and TerroTypes.is_valid_floor(fl_num):
			GameManager.terro_pending_launch = {
				"structure": st_int,
				"floor_num": fl_num,
				"restore_saved_pos": true,
			}
		else:
			target_scene = "res://scenes/terro/TerroSanctuary.tscn"
	GameManager.current_region_id = str(world.get("region_id", "valenfort_village"))

	QuestManager.deserialize(raw.get("quests", {}) as Dictionary)
	if BestiaryManager != null:
		BestiaryManager.deserialize(raw.get("bestiary", {}) as Dictionary)
		BestiaryManager.sync_from_legacy_progress()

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
	var deleted_any: bool = false
	for p: String in [get_slot_path(slot), get_backup_path(slot), get_temp_path(slot)]:
		if FileAccess.file_exists(p):
			if DirAccess.remove_absolute(ProjectSettings.globalize_path(p)) == OK:
				deleted_any = true
	return deleted_any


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


func _parse_save_file(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var txt: String = FileAccess.get_file_as_string(path)
	if txt.is_empty():
		return {}
	var parser: JSON = JSON.new()
	if parser.parse(txt) != OK or not (parser.data is Dictionary):
		return {}
	return migrate_save_dict(parser.data as Dictionary)


func _read_raw_slot(slot: int) -> Dictionary:
	var primary: Dictionary = _parse_save_file(get_slot_path(slot))
	if not primary.is_empty():
		return primary
	var bak_path: String = get_backup_path(slot)
	if FileAccess.file_exists(bak_path):
		var recovered: Dictionary = _parse_save_file(bak_path)
		if not recovered.is_empty():
			push_warning("SaveManager: slot %d primary missing/corrupt; recovered cleanly from .bak" % slot)
			return recovered
	return {}
