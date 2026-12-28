extends Node

enum GameState {
	TITLE,
	EXPLORATION,
	DIALOGUE,
	MENU,
	PAUSE,
	BATTLE_TRANSITION,
	BATTLE,
	VICTORY,
	DEFEAT,
	SHOP,
	WORLD_MAP,
	SCENE_TRANSITION,
}

enum CameraMode {
	HD2D_CLASSIC,
	ISOMETRIC,
	TOP_DOWN,
}

var current_state: GameState = GameState.EXPLORATION
var camera_mode: CameraMode = CameraMode.HD2D_CLASSIC
var isometric_yaw_step: int = 0
var playtime_seconds: float = 0.0
var pending_world_pos: Vector3 = Vector3.ZERO
var has_pending_world_pos: bool = false
var title_preview_mode: bool = false
var party: Array[CharacterData] = []
var inventory: Array[EquipmentData] = []
var enemy_templates: Array[EnemyData] = []
var spells_db: Dictionary = {}

var party_hp: Dictionary = {}
var party_mp: Dictionary = {}
var party_exp: int = 0
var gold: int = 600
var active_leader_index: int = 0
var opened_chests: Dictionary = {}
var chest_regions: Dictionary = {}
var region_chest_totals: Dictionary = {
	"valenfort_village": 7,
	"outskirts_road": 2,
	"ash_port": 4,
	"glacial_peak": 3,
	"bell_grotto": 3,
	"magitek_ruins": 1,
	"tidal_cistern": 3,
}
var unlocked_regions: Dictionary = {
	"valenfort_village": true,
	"outskirts_road": true,
	"ash_port": true,
	"glacial_peak": true,
	"magitek_ruins": true,
	"colosseum_arena": true,
	"terro_sanctuary": true,
}
var solved_puzzles: Dictionary = {
	"ruins_lever_seal": false,
}
var defeated_bosses: Dictionary = {
	"colosso_magitek": false,
}
var arena_cleared_tiers: Dictionary = {}
var arena_claimed_rewards: Dictionary = {}
var arena_rank_title: String = "Desafiante"
var current_region_id: String = "valenfort_village"
var pending_spawn_id: String = ""
var ultra_graphics: bool = true
var popup_open: bool = false
var active_interactable: Node3D = null
var _interactables: Array[Node3D] = []
var terro_progress: TerroProgressState = TerroProgressState.new()
var terro_pending_launch: Dictionary = {}


func _ready() -> void:
	_load_initial_data()


func _process(delta: float) -> void:
	if title_preview_mode:
		return
	if current_state != GameState.TITLE and current_state != GameState.PAUSE and current_state != GameState.SCENE_TRANSITION:
		playtime_seconds += delta


func _load_initial_data() -> void:
	party.clear()
	inventory.clear()
	enemy_templates.clear()

	var char_paths: Array[String] = [
		"res://resources/characters/vael.tres",
		"res://resources/characters/lyra.tres",
		"res://resources/characters/kael.tres",
		"res://resources/characters/sera.tres",
		"res://resources/characters/wallace.tres",
	]
	for path: String in char_paths:
		if ResourceLoader.exists(path):
			var c: CharacterData = (load(path) as CharacterData).duplicate(false) as CharacterData
			party.append(c)
			party_hp[c.id] = c.max_hp
			party_mp[c.id] = c.max_mp

	# 3 starting extra items in party inventory (4 equipped + 3 inventory + 3 shop + 2 rare chests = 12)
	var extra_items: Array[String] = [
		"res://resources/items/espada_gelo.tres",
		"res://resources/items/manto_arcano.tres",
		"res://resources/items/amuleto_brasa.tres",
	]
	for path: String in extra_items:
		if ResourceLoader.exists(path):
			inventory.append(load(path) as EquipmentData)

	var enemy_paths: Array[String] = [
		"res://resources/enemies/soldado_imperial.tres",
		"res://resources/enemies/lobo_magitek.tres",
	]
	for path: String in enemy_paths:
		if ResourceLoader.exists(path):
			enemy_templates.append(load(path) as EnemyData)

	spells_db.clear()
	var spell_ids: Array[String] = [
		"fire", "thunder", "blizzard", "corte_flamejante", "cure",
		"cura_total", "escudo_runico", "tempestade_arcana", "furia_glacial", "meteoro_runico",
		"chama_fenix", "chuva_adagas", "quebra_armadura", "ressurreicao", "julgamento_solar",
		"despertar_berserker", "machadada_brutal", "corte_sanguinario",
		"brado_de_guerra", "sede_de_batalha", "cataclismo_berserker",
	]
	for sid: String in spell_ids:
		var sp_path: String = "res://resources/spells/%s.tres" % sid
		if ResourceLoader.exists(sp_path):
			var sp: SpellData = load(sp_path) as SpellData
			if sp != null:
				spells_db[sp.id] = sp


func set_state(new_state: GameState) -> void:
	if current_state == new_state:
		return
	current_state = new_state
	EventBus.state_changed.emit(int(new_state))


func state_to_string(state: GameState = current_state) -> String:
	match state:
		GameState.TITLE:
			return "TITLE"
		GameState.EXPLORATION:
			return "EXPLORATION"
		GameState.DIALOGUE:
			return "DIALOGUE"
		GameState.MENU:
			return "MENU"
		GameState.PAUSE:
			return "PAUSE"
		GameState.BATTLE_TRANSITION:
			return "BATTLE_TRANSITION"
		GameState.BATTLE:
			return "BATTLE"
		GameState.VICTORY:
			return "VICTORY"
		GameState.DEFEAT:
			return "DEFEAT"
		GameState.SHOP:
			return "SHOP"
		GameState.WORLD_MAP:
			return "WORLD_MAP"
		GameState.SCENE_TRANSITION:
			return "SCENE_TRANSITION"
	return "UNKNOWN"


func can_player_move() -> bool:
	return current_state == GameState.EXPLORATION and not popup_open


func can_open_menu() -> bool:
	return current_state == GameState.EXPLORATION and not popup_open


func get_character(char_id: String) -> CharacterData:
	for c: CharacterData in party:
		if c.id == char_id:
			return c
	return null


func equip_item(char_id: String, new_item: EquipmentData) -> bool:
	var character: CharacterData = get_character(char_id)
	if character == null or new_item == null or new_item.slot == EquipmentData.Slot.SUPPLY:
		return false
	var idx: int = inventory.find(new_item)
	if idx == -1:
		return false
	inventory.remove_at(idx)
	var old_item: EquipmentData = character.set_equipped_for_slot(new_item.slot, new_item)
	if old_item != null:
		inventory.append(old_item)
	EventBus.equipment_changed.emit(char_id)
	return true


func use_supply(hero: CharacterData, item: EquipmentData) -> bool:
	if current_state != GameState.MENU or hero == null or not party.has(hero): return false
	if item == null or item.slot != EquipmentData.Slot.SUPPLY: return false
	var index := inventory.find(item)
	if index < 0: return false
	var hp := get_hero_hp(hero)
	var mp := get_hero_mp(hero)
	var gain_hp := clampi(item.restore_hp, 0, maxi(0, hero.max_hp - hp))
	var gain_mp := clampi(item.restore_mp, 0, maxi(0, hero.max_mp - mp))
	if gain_hp + gain_mp == 0: return false
	inventory.remove_at(index)
	set_hero_hp(hero, hp + gain_hp)
	set_hero_mp(hero, mp + gain_mp)
	return true


func add_inventory_item(item: EquipmentData) -> void:
	if item != null:
		inventory.append(item)


func load_item_by_id(item_id: String) -> EquipmentData:
	if item_id.is_empty():
		return null
	var path: String = "res://resources/items/%s.tres" % item_id
	if ResourceLoader.exists(path):
		return load(path) as EquipmentData
	return null


func add_gold(amount: int) -> void:
	if amount <= 0:
		return
	gold += amount
	EventBus.gold_changed.emit(gold)


func spend_gold(amount: int) -> bool:
	if amount < 0 or gold < amount:
		return false
	gold -= amount
	EventBus.gold_changed.emit(gold)
	return true


func buy_item(item: EquipmentData) -> bool:
	if item == null:
		return false
	if not spend_gold(item.price):
		return false
	add_inventory_item(item)
	EventBus.item_bought.emit(item.id)
	return true


func is_chest_opened(chest_id: String) -> bool:
	return opened_chests.has(chest_id)


func mark_chest_opened(chest_id: String, region_id: String = "") -> void:
	var is_new: bool = not opened_chests.has(chest_id)
	opened_chests[chest_id] = true
	if not region_id.is_empty():
		chest_regions[chest_id] = region_id
	if is_new:
		EventBus.chest_opened.emit(chest_id)


func get_active_leader() -> CharacterData:
	if party.is_empty():
		return null
	active_leader_index = clampi(active_leader_index, 0, party.size() - 1)
	return party[active_leader_index]


func cycle_party_leader() -> CharacterData:
	if party.is_empty():
		return null
	active_leader_index = (active_leader_index + 1) % party.size()
	var leader: CharacterData = party[active_leader_index]
	EventBus.leader_changed.emit(leader.id, leader.sprite_key)
	return leader


func get_region_chests_opened(region_id: String) -> int:
	var count: int = 0
	for cid: Variant in chest_regions.keys():
		if str(chest_regions[cid]) == region_id:
			count += 1
	return count


func get_hero_hp(hero: CharacterData) -> int:
	return int(party_hp.get(hero.id, hero.max_hp))


func set_hero_hp(hero: CharacterData, value: int) -> void:
	party_hp[hero.id] = clampi(value, 0, hero.max_hp)


func get_hero_mp(hero: CharacterData) -> int:
	return int(party_mp.get(hero.id, hero.max_mp))


func set_hero_mp(hero: CharacterData, value: int) -> void:
	party_mp[hero.id] = clampi(value, 0, hero.max_mp)


func restore_party_full() -> void:
	for c: CharacterData in party:
		party_hp[c.id] = c.max_hp
		party_mp[c.id] = c.max_mp


func is_region_unlocked(region_id: String) -> bool:
	return bool(unlocked_regions.get(region_id, false))


func is_puzzle_solved(puzzle_id: String) -> bool:
	return bool(solved_puzzles.get(puzzle_id, false))


func mark_puzzle_solved(puzzle_id: String) -> void:
	solved_puzzles[puzzle_id] = true
	EventBus.puzzle_solved.emit(puzzle_id)


func is_boss_defeated(boss_id: String) -> bool:
	return bool(defeated_bosses.get(boss_id, false))


func mark_boss_defeated(boss_id: String) -> void:
	defeated_bosses[boss_id] = true
	EventBus.boss_defeated.emit(boss_id)


func get_isometric_yaw_deg() -> float:
	return 45.0 + float(posmod(isometric_yaw_step, 4)) * 90.0


func cycle_camera_mode() -> void:
	var next_idx: int = (int(camera_mode) + 1) % 3
	camera_mode = next_idx as CameraMode
	EventBus.camera_mode_changed.emit(int(camera_mode), get_isometric_yaw_deg())


func rotate_isometric_camera(step_delta: int) -> void:
	if camera_mode != CameraMode.ISOMETRIC:
		return
	isometric_yaw_step = posmod(isometric_yaw_step + step_delta, 4)
	EventBus.camera_mode_changed.emit(int(camera_mode), get_isometric_yaw_deg())


func camera_mode_label() -> String:
	match camera_mode:
		CameraMode.HD2D_CLASSIC:
			return "HD-2D Clássico"
		CameraMode.ISOMETRIC:
			return "Isométrica %d° [Q/E girar]" % int(get_isometric_yaw_deg())
		CameraMode.TOP_DOWN:
			return "Top-Down"
	return "HD-2D Clássico"


func get_spell(spell_id: String) -> SpellData:
	if spells_db.has(spell_id):
		return spells_db[spell_id] as SpellData
	var sp_path: String = "res://resources/spells/%s.tres" % spell_id
	if ResourceLoader.exists(sp_path):
		var sp: SpellData = load(sp_path) as SpellData
		if sp != null:
			spells_db[spell_id] = sp
		return sp
	return null


func get_all_spells() -> Array[SpellData]:
	var out: Array[SpellData] = []
	for sp_val: Variant in spells_db.values():
		if sp_val is SpellData:
			out.append(sp_val as SpellData)
	return out


func get_hero_spells(hero: CharacterData) -> Array[SpellData]:
	var out: Array[SpellData] = []
	if hero == null:
		return out
	for sid: String in hero.learned_spell_ids:
		var sp: SpellData = get_spell(sid)
		if sp != null:
			out.append(sp)
	return out


func set_camera_mode(mode: CameraMode, yaw_step: int = 0) -> void:
	camera_mode = mode
	isometric_yaw_step = posmod(yaw_step, 4)
	EventBus.camera_mode_changed.emit(int(camera_mode), get_isometric_yaw_deg())


func get_region_display_name(region_id: String) -> String:
	match region_id:
		"valenfort_village":
			return "Vila de Valenfort"
		"outskirts_road":
			return "Estrada do Crepúsculo"
		"glacial_peak":
			return "Pico Glacial"
		"bell_grotto":
			return "Gruta dos Sinos"
		"ash_port":
			return "Porto de Cinzas"
		"magitek_ruins":
			return "Ruínas Magitek"
		"tidal_cistern":
			return "Cisterna das Marés"
		"colosseum_arena":
			return "Coliseu dos Campeões"
		"terro_sanctuary":
			return "Santuário de Terro"
		"terro_fosso":
			return "Terro — O Fosso"
		"terro_torre":
			return "Terro — A Torre"
	return "Valenfort"


func get_arena_cleared_count() -> int:
	var count: int = 0
	for v: Variant in arena_cleared_tiers.values():
		if bool(v):
			count += 1
	return count


func update_arena_rank() -> void:
	var c: int = get_arena_cleared_count()
	if c >= 6:
		arena_rank_title = "Campeão do Coliseu"
	elif c >= 4:
		arena_rank_title = "Veterano"
	elif c >= 2:
		arena_rank_title = "Gladiador"
	else:
		arena_rank_title = "Desafiante"


func is_arena_tier_cleared(tier_id: String) -> bool:
	return bool(arena_cleared_tiers.get(tier_id, false))


func is_arena_tier_unlocked(tier_id: String, prev_tier_id: String) -> bool:
	if prev_tier_id.is_empty():
		return true
	return is_arena_tier_cleared(prev_tier_id) or is_arena_tier_cleared(tier_id)


func mark_arena_tier_cleared(tier_id: String) -> bool:
	var first_clear: bool = not is_arena_tier_cleared(tier_id)
	arena_cleared_tiers[tier_id] = true
	update_arena_rank()
	return first_clear


func claim_arena_reward(tier_id: String) -> bool:
	if bool(arena_claimed_rewards.get(tier_id, false)):
		return false
	arena_claimed_rewards[tier_id] = true
	return true


func unlock_spell_for_party(spell_id: String) -> Array[String]:
	var unlocked_heroes: Array[String] = []
	var sp: SpellData = get_spell(spell_id)
	if sp == null:
		return unlocked_heroes
	for c: CharacterData in party:
		if not c.learned_spell_ids.has(spell_id):
			c.learned_spell_ids.append(spell_id)
			unlocked_heroes.append(c.nome)
	return unlocked_heroes


func reset_for_new_game() -> void:
	party_exp = 0
	gold = 600
	active_leader_index = 0
	playtime_seconds = 0.0
	opened_chests.clear()
	chest_regions.clear()
	unlocked_regions = {
		"valenfort_village": true,
		"outskirts_road": true,
		"ash_port": true,
		"glacial_peak": true,
		"magitek_ruins": true,
		"colosseum_arena": true,
	}
	solved_puzzles = {
		"ruins_lever_seal": false,
	}
	defeated_bosses = {
		"colosso_magitek": false,
	}
	arena_cleared_tiers.clear()
	arena_claimed_rewards.clear()
	arena_rank_title = "Desafiante"
	current_region_id = "valenfort_village"
	pending_spawn_id = "spawn_default"
	has_pending_world_pos = false
	pending_world_pos = Vector3.ZERO
	title_preview_mode = false
	popup_open = false
	active_interactable = null
	terro_progress.reset_defaults()
	terro_pending_launch.clear()
	if BestiaryManager != null:
		BestiaryManager.reset_defaults()
	_load_initial_data()
	EventBus.gold_changed.emit(gold)
	EventBus.camera_mode_changed.emit(int(camera_mode), get_isometric_yaw_deg())


func register_interactable(node: Node3D) -> void:
	if node == null or not is_instance_valid(node):
		return
	if not _interactables.has(node):
		_interactables.append(node)


func unregister_interactable(node: Node3D) -> void:
	_interactables.erase(node)
	if active_interactable == node:
		active_interactable = null


func update_active_interactable(player_pos: Vector3, max_radius: float = 2.30) -> Node3D:
	if not can_player_move() or title_preview_mode:
		active_interactable = null
		return null

	var best: Node3D = null
	var best_dist: float = max_radius
	var alive: Array[Node3D] = []
	for node: Node3D in _interactables:
		if not is_instance_valid(node) or not node.is_inside_tree():
			continue
		alive.append(node)
		if not node.visible:
			continue
		if node.has_method("is_interactable_available") and not bool(node.call("is_interactable_available")):
			continue
		if absf(node.global_position.y - player_pos.y) > 2.2:
			continue
		var d_xz: float = Vector2(node.global_position.x - player_pos.x, node.global_position.z - player_pos.z).length()
		if d_xz <= best_dist:
			best_dist = d_xz
			best = node
	_interactables = alive
	active_interactable = best
	return active_interactable
