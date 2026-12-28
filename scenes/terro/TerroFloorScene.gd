class_name TerroFloorScene
extends Node3D

@onready var world_env: WorldEnvironment = $WorldEnvironment
@onready var sun_light: DirectionalLight3D = $DirectionalLight3D
@onready var generated_floor: Node3D = $GeneratedFloor
@onready var interactables: Node3D = $Interactables
@onready var player: Player = $Player
@onready var hd2d_camera: HD2DCamera = $HD2DCamera
@onready var ui_layer: CanvasLayer = $UILayer
@onready var hud_layer: CanvasLayer = $TerroHUDLayer
@onready var expedition_hud: TerroExpeditionHUD = $TerroHUDLayer/TerroExpeditionHUD
@onready var modal_layer: CanvasLayer = get_node_or_null("TerroModalLayer") as CanvasLayer
@onready var blessing_menu: TerroBlessingMenu = get_node_or_null("TerroModalLayer/TerroBlessingMenu") as TerroBlessingMenu
@onready var debug_overlay: DebugOverlay = get_node_or_null("UILayer/DebugOverlay") as DebugOverlay
@onready var battle_arena: Node3D = $BattleArena
@onready var battle_manager: BattleManager = get_node_or_null("BattleManager") as BattleManager
@onready var battle_hud: BattleHUD = get_node_or_null("UILayer/BattleHUD") as BattleHUD

var is_ultra_preset: bool = true
var active_floor_data: TerroFloorData = null
var active_region: TerroRegionData = null
var room_modules: Dictionary = {}
var _mat_cache: Dictionary = {}
var _transitioning: bool = false
var _biome_particles: CPUParticles3D = null

var _pending_encounter_node: TerroEnemyNode = null
var _pending_encounter_id: String = ""
var _pending_is_boss: bool = false
var _pending_blessing_event_node: TerroEventNode = null


func _ready() -> void:
	if not EventBus.battle_finished.is_connected(_on_battle_finished):
		EventBus.battle_finished.connect(_on_battle_finished)
	if blessing_menu != null and not blessing_menu.blessing_selected.is_connected(_on_blessing_selected):
		blessing_menu.blessing_selected.connect(_on_blessing_selected)
	_build_active_floor()


func _exit_tree() -> void:
	if EventBus.battle_finished.is_connected(_on_battle_finished):
		EventBus.battle_finished.disconnect(_on_battle_finished)


func _process(_delta: float) -> void:
	if _biome_particles != null and player != null and is_instance_valid(player):
		_biome_particles.global_position = player.global_position + Vector3(0.0, 1.8, 0.0)


func _get_active_expedition() -> Dictionary:
	if active_floor_data == null:
		return {}
	var tr: Dictionary = GameManager.terro_progress.get_track(active_floor_data.structure)
	return tr.get("active_expedition", {}) as Dictionary


func _build_active_floor() -> void:
	var structure: TerroTypes.Structure = TerroTypes.Structure.FOSSO
	var floor_num: int = 1
	if not GameManager.terro_pending_launch.is_empty():
		structure = int(GameManager.terro_pending_launch.get("structure", 0)) as TerroTypes.Structure
		floor_num = int(GameManager.terro_pending_launch.get("floor_num", 1))
	elif GameManager.terro_progress.has_active_expedition(TerroTypes.Structure.TORRE):
		structure = TerroTypes.Structure.TORRE
		floor_num = int(GameManager.terro_progress.get_summary(structure)["current_floor"])
	elif GameManager.terro_progress.has_active_expedition(TerroTypes.Structure.FOSSO):
		structure = TerroTypes.Structure.FOSSO
		floor_num = int(GameManager.terro_progress.get_summary(structure)["current_floor"])

	if not GameManager.terro_progress.has_active_expedition(structure):
		GameManager.terro_progress.start_expedition(structure, floor_num, TerroSeed.generate_master_seed())

	var tr: Dictionary = GameManager.terro_progress.get_track(structure)
	var exp_dict: Dictionary = tr.get("active_expedition", {}) as Dictionary
	var mseed: int = int(exp_dict.get("master_seed", 123456))
	var eid: String = str(exp_dict.get("expedition_id", "exp_default"))
	exp_dict["floor_num"] = floor_num

	active_region = TerroCatalog.get_region_for_floor(structure, floor_num)
	active_floor_data = TerroGenerator.generate_floor(structure, floor_num, mseed, eid, false)
	exp_dict["floor_seed"] = active_floor_data.floor_seed

	GameManager.current_region_id = "terro_torre" if structure == TerroTypes.Structure.TORRE else "terro_fosso"
	_apply_region_atmosphere()
	_instantiate_rooms()
	_spawn_gameplay_entities()
	_build_biome_particles()
	_place_player_at_entrance()

	if hd2d_camera != null and player != null:
		hd2d_camera.set_follow_target(player)
	if debug_overlay != null:
		debug_overlay.bind_world(self, player)
	if battle_manager != null and battle_hud != null:
		battle_manager.setup_references(self, hd2d_camera, player, battle_arena, battle_hud, ui_layer)
	if expedition_hud != null:
		_refresh_hud()
		if not expedition_hud.retreat_requested.is_connected(_on_retreat_requested):
			expedition_hud.retreat_requested.connect(_on_retreat_requested)

	set_quality_preset(GameManager.ultra_graphics)
	SceneTransition.set_post_grade_preset("terro_torre" if structure == TerroTypes.Structure.TORRE else "terro_fosso")
	if TerroTypes.is_checkpoint_floor(floor_num):
		var prev_ckpt: int = int(tr.get("last_checkpoint", 1))
		if floor_num > prev_ckpt:
			tr["last_checkpoint"] = floor_num
			EventBus.terro_checkpoint_reached.emit(TerroTypes.structure_to_id(structure), floor_num)
			SceneTransition.show_quest_toast("Checkpoint desbloqueado: %s Andar %d!" % [
				TerroTypes.structure_display_name(structure), floor_num
			])
	if active_region != null:
		if active_region.structure == TerroTypes.Structure.FOSSO and active_region.kit_id in ["fosso_kit_cavern", "fosso_kit_fungal", "fosso_kit_crypt"]:
			AudioManager.set_ambience_volume(-18.0)
			AudioManager.start_ambience("rain_loop")
		else:
			AudioManager.stop_ambience()
		var bgm_target: String = active_region.bgm_id
		var bgm_file: String = "res://assets/audio/music/%s.wav" % bgm_target
		if not ResourceLoader.exists(bgm_file):
			bgm_target = "bgm_terro_torre" if active_region.structure == TerroTypes.Structure.TORRE else "bgm_terro_fosso"
		AudioManager.play_bgm(bgm_target, 0.85, true)
	EventBus.terro_floor_entered.emit(TerroTypes.structure_to_id(structure), floor_num, active_floor_data.floor_seed)


func _refresh_hud() -> void:
	if expedition_hud == null or active_floor_data == null or active_region == null:
		return
	var extra: String = ""
	if active_floor_data.structure == TerroTypes.Structure.TORRE:
		var exp_dict: Dictionary = _get_active_expedition()
		var bl_arr: Array = exp_dict.get("active_blessings", []) as Array
		if bl_arr.is_empty():
			extra = "Bênçãos Ativas: 0 (procure um Altar Celeste)"
		else:
			var titles: Array[String] = []
			for b_var: Variant in bl_arr:
				if b_var is Dictionary:
					titles.append(str((b_var as Dictionary).get("title", "Bênção")).split(" (")[0])
			extra = "Bênçãos (%d): %s" % [bl_arr.size(), ", ".join(titles)]
	expedition_hud.update_floor_info(active_floor_data, active_region, extra)


func _apply_region_atmosphere() -> void:
	if active_region == null or world_env == null or world_env.environment == null:
		return
	var env: Environment = world_env.environment
	var is_torre: bool = active_region.structure == TerroTypes.Structure.TORRE
	var lpreset: String = active_region.lighting_preset
	env.background_color = active_region.fog_color
	env.fog_light_color = active_region.fog_color.lerp(active_region.palette_accent, 0.14)
	env.fog_density = 0.008 if is_torre else 0.013
	env.ambient_light_color = active_region.palette_secondary.lerp(Color.WHITE, 0.24 if is_torre else 0.14)
	env.ambient_light_energy = 0.56 if is_torre else 0.42
	env.glow_enabled = true
	env.glow_bloom = 0.05
	env.glow_hdr_threshold = 1.15
	if sun_light != null:
		var base_sun: Color = Color("#fff0d4") if is_torre else Color("#b8ccff")
		if "amber" in lpreset or "warm" in lpreset or "gold" in lpreset or "forge" in lpreset or "magma" in lpreset:
			base_sun = base_sun.lerp(Color("#ffd699"), 0.45)
		elif "indigo" in lpreset or "abyss" in lpreset or "void" in lpreset or "blue" in lpreset:
			base_sun = base_sun.lerp(Color("#9bb8ff"), 0.40)
		elif "biolum" in lpreset or "emerald" in lpreset or "aurora" in lpreset or "teal" in lpreset:
			base_sun = base_sun.lerp(Color("#b6ffe2"), 0.35)
		sun_light.light_color = base_sun
		sun_light.light_energy = 0.64 if is_torre else 0.48


func _build_biome_particles() -> void:
	if _biome_particles != null:
		_biome_particles.queue_free()
		_biome_particles = null
	if active_region == null:
		return
	var p: CPUParticles3D = CPUParticles3D.new()
	p.name = "TerroBiomeParticles"
	p.position = Vector3(0.0, 1.8, 0.0)
	p.amount = 36 if is_ultra_preset else 14
	p.lifetime = 2.6
	p.preprocess = 1.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(7.0, 1.3, 5.5)

	var tag: String = active_region.particle_tag
	var is_rising: bool = ("ember" in tag or "spark" in tag or "upward" in tag or "motes" in tag or "fireflies" in tag)
	p.direction = Vector3(0.0, 1.0 if is_rising else -0.6, 0.0)
	p.spread = 40.0
	p.gravity = Vector3(0.0, 0.14 if is_rising else -0.10, 0.0)
	p.initial_velocity_min = 0.18
	p.initial_velocity_max = 0.48

	var q: QuadMesh = QuadMesh.new()
	q.size = Vector2(0.11, 0.11)
	var pmat: StandardMaterial3D = StandardMaterial3D.new()
	pmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var pcol: Color = active_region.palette_accent.lerp(Color.WHITE, 0.35)
	pcol.a = 0.46
	pmat.albedo_color = pcol
	pmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pmat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	pmat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	if ResourceLoader.exists("res://assets/textures/vfx/soft_mote.png"):
		pmat.albedo_texture = load("res://assets/textures/vfx/soft_mote.png") as Texture2D
	q.material = pmat
	p.mesh = q
	add_child(p)
	_biome_particles = p


func _instantiate_rooms() -> void:
	for c: Node in generated_floor.get_children():
		c.queue_free()
	for c: Node in interactables.get_children():
		c.queue_free()
	room_modules.clear()
	_mat_cache.clear()

	var locked_by_room: Dictionary = {}
	for e: Dictionary in active_floor_data.edges:
		if bool(e.get("locked", false)):
			var a: String = str(e["from"])
			var b: String = str(e["to"])
			var d: int = int(e["dir"])
			var opp: int = int(TerroTypes.opposite_dir(d as TerroTypes.Direction))
			var k_id: String = str(e.get("key_id", ""))
			if not locked_by_room.has(a):
				locked_by_room[a] = {}
			if not locked_by_room.has(b):
				locked_by_room[b] = {}
			(locked_by_room[a] as Dictionary)[d] = k_id
			(locked_by_room[b] as Dictionary)[opp] = k_id

	for rdict: Dictionary in active_floor_data.rooms:
		var rid: String = str(rdict["id"])
		var mod: TerroRoomModule = TerroRoomModule.new()
		generated_floor.add_child(mod)
		var lmap: Dictionary = locked_by_room.get(rid, {}) as Dictionary
		mod.build_from_data(rdict, active_region, lmap, _mat_cache)
		room_modules[rid] = mod


func _spawn_gameplay_entities() -> void:
	var exp_dict: Dictionary = _get_active_expedition()
	var opened_chests: Dictionary = exp_dict.get("opened_chests", {}) as Dictionary
	var resolved_events: Dictionary = exp_dict.get("resolved_events", {}) as Dictionary
	var defeated_encounters: Dictionary = exp_dict.get("defeated_encounters", {}) as Dictionary
	var completed_objs: Dictionary = exp_dict.get("completed_objectives", {}) as Dictionary
	var is_torre: bool = active_floor_data.structure == TerroTypes.Structure.TORRE

	# 1. Exit Portal in exit_room_id
	var exit_mod: TerroRoomModule = room_modules.get(active_floor_data.exit_room_id) as TerroRoomModule
	if exit_mod != null:
		_spawn_exit_portal(exit_mod.global_position + Vector3(0.0, 0.0, -0.5))

	# 2. HealingCrystal in every REST room
	for rdict: Dictionary in active_floor_data.rooms:
		if int(rdict.get("kind", -1)) == TerroTypes.RoomKind.REST:
			var rmod: TerroRoomModule = room_modules.get(str(rdict["id"])) as TerroRoomModule
			if rmod != null and ResourceLoader.exists("res://scenes/dungeon/HealingCrystal.tscn"):
				var hc: Node3D = (load("res://scenes/dungeon/HealingCrystal.tscn") as PackedScene).instantiate() as Node3D
				hc.name = "TerroHealingCrystal_%s" % str(rdict["id"])
				hc.position = rmod.global_position + Vector3(2.4, 0.0, -2.0)
				interactables.add_child(hc)

	# 3. Mechanisms for unlock_keys (excluding boss_seal_key which unlocks on boss victory)
	for rdict: Dictionary in active_floor_data.rooms:
		var rid: String = str(rdict["id"])
		var ukeys: Array = rdict.get("unlock_keys", []) as Array
		if ukeys.is_empty():
			continue
		for k_var: Variant in ukeys:
			var key_id: String = str(k_var)
			if key_id == "boss_seal_key":
				continue
			var mmod: TerroRoomModule = room_modules.get(rid) as TerroRoomModule
			if mmod == null:
				continue
			var mech_id: String = "%s_mech_%s" % [active_floor_data.floor_id, key_id]
			var already_done: bool = bool(completed_objs.get(mech_id, false))
			if already_done:
				_unlock_seal_all_rooms(key_id)
			var mech: TerroMechanism = TerroMechanism.new()
			mech.position = mmod.global_position + Vector3(-1.8, 0.0, -1.5)
			mech.setup(mech_id, key_id, is_torre, already_done)
			mech.activated.connect(_on_mechanism_activated)
			interactables.add_child(mech)

	# 4. Treasure & Secret Chests
	for ch: Dictionary in active_floor_data.chests:
		var cid: String = str(ch["id"])
		var cmod: TerroRoomModule = room_modules.get(str(ch["room_id"])) as TerroRoomModule
		if cmod == null:
			continue
		var is_sec: bool = bool(ch.get("is_secret", false))
		var gold_amt: int = (240 if is_sec else 130) + active_floor_data.floor_num * 12
		var chest: TerroChest = TerroChest.new()
		chest.position = cmod.global_position + Vector3(0.0, 0.0, -1.2)
		chest.setup(cid, gold_amt, "", is_sec, bool(opened_chests.get(cid, false)))
		chest.opened.connect(_on_chest_opened)
		interactables.add_child(chest)

	# 5. Events + Torre Celestial Blessing Altars
	var altar_rooms: Dictionary = {}
	for ev: Dictionary in active_floor_data.events:
		var ev_id: String = str(ev["id"])
		var ev_kind: int = int(ev.get("kind", TerroTypes.EventKind.MYSTERIOUS_CRYSTAL))
		var ev_rid: String = str(ev.get("room_id", ""))
		if ev_kind == TerroTypes.EventKind.BLESSING_ALTAR:
			altar_rooms[ev_rid] = true
		var emod: TerroRoomModule = room_modules.get(ev_rid) as TerroRoomModule
		if emod == null:
			continue
		var enode: TerroEventNode = TerroEventNode.new()
		enode.position = emod.global_position + Vector3(-2.3, 0.0, -2.0)
		enode.setup(ev_id, ev_kind, is_torre, bool(resolved_events.get(ev_id, false)))
		enode.blessing_altar_requested.connect(_on_blessing_altar_requested.bind(enode))
		enode.event_resolved.connect(_on_event_resolved)
		interactables.add_child(enode)

	for bl: Dictionary in active_floor_data.blessings:
		var brid: String = str(bl.get("room_id", ""))
		if altar_rooms.has(brid):
			continue
		var bmod: TerroRoomModule = room_modules.get(brid) as TerroRoomModule
		if bmod == null:
			continue
		var bl_id: String = str(bl["id"])
		var bnode: TerroEventNode = TerroEventNode.new()
		bnode.position = bmod.global_position + Vector3(-2.3, 0.0, -2.0)
		bnode.setup(bl_id, TerroTypes.EventKind.BLESSING_ALTAR, true, bool(resolved_events.get(bl_id, false)))
		bnode.blessing_altar_requested.connect(_on_blessing_altar_requested.bind(bnode))
		bnode.event_resolved.connect(_on_event_resolved)
		interactables.add_child(bnode)

	# 6. Hazards (Fosso Abyss Pressure zones)
	for hz: Dictionary in active_floor_data.hazards:
		var hmod: TerroRoomModule = room_modules.get(str(hz.get("room_id", ""))) as TerroRoomModule
		if hmod == null:
			continue
		var hzone: TerroHazardZone = TerroHazardZone.new()
		hzone.position = hmod.global_position + Vector3(1.6, 0.0, 0.5)
		hzone.setup(str(hz.get("tag", "abyss_hazard")), active_region.palette_accent)
		hzone.hazard_triggered.connect(_on_hazard_triggered)
		interactables.add_child(hzone)

	# 7. Encounters & Regional Guardian Bosses
	for enc: Dictionary in active_floor_data.encounters:
		var enc_id: String = str(enc["id"])
		if bool(defeated_encounters.get(enc_id, false)):
			if bool(enc.get("is_boss", false)):
				_unlock_seal_all_rooms("boss_seal_key")
			continue
		var emod: TerroRoomModule = room_modules.get(str(enc.get("room_id", ""))) as TerroRoomModule
		if emod == null:
			continue
		var eids: Array[String] = []
		for ev_s: Variant in (enc.get("enemy_ids", []) as Array):
			eids.append(str(ev_s))
		var is_boss_enc: bool = bool(enc.get("is_boss", false))
		var disp_name: String = active_region.boss_name if is_boss_enc else "Patrulha de Terro"
		var enode: TerroEnemyNode = TerroEnemyNode.new()
		enode.position = emod.global_position + (Vector3(0.0, 0.0, -1.4) if is_boss_enc else Vector3(1.5, 0.0, -1.2))
		enode.setup(enc_id, eids, is_boss_enc, disp_name)
		enode.encounter_triggered.connect(_on_encounter_triggered)
		interactables.add_child(enode)


func _unlock_seal_all_rooms(key_id: String) -> void:
	for mod_var: Variant in room_modules.values():
		if mod_var is TerroRoomModule:
			(mod_var as TerroRoomModule).unlock_seal(key_id)


func _on_mechanism_activated(mech_id: String, unlock_key: String) -> void:
	var exp_dict: Dictionary = _get_active_expedition()
	var completed_objs: Dictionary = exp_dict.get("completed_objectives", {}) as Dictionary
	completed_objs[mech_id] = true
	exp_dict["completed_objectives"] = completed_objs
	_unlock_seal_all_rooms(unlock_key)
	if not bool(active_floor_data.primary_objective.get("completed", false)):
		active_floor_data.primary_objective["completed"] = true
	_refresh_hud()
	SceneTransition.show_quest_toast("Selo destravado! Caminho para a saída liberado.")


func _on_chest_opened(chest_id: String, summary: String) -> void:
	var exp_dict: Dictionary = _get_active_expedition()
	var oc: Dictionary = exp_dict.get("opened_chests", {}) as Dictionary
	oc[chest_id] = true
	exp_dict["opened_chests"] = oc
	EventBus.notification_requested.emit("Baú de Terro", summary)


func _on_hazard_triggered(dmg: int) -> void:
	SceneTransition.show_quest_toast("Pressão do Abismo causou -%d HP! Desvie dos círculos." % dmg)


func _on_blessing_altar_requested(event_id: String, enode: TerroEventNode) -> void:
	if blessing_menu == null or active_floor_data == null:
		return
	_pending_blessing_event_node = enode
	var b_seed: int = TerroSeed.derive_sub_seed(active_floor_data.floor_seed, event_id)
	blessing_menu.open_choices(b_seed, active_floor_data.floor_num)


func _on_blessing_selected(blessing: Dictionary) -> void:
	var exp_dict: Dictionary = _get_active_expedition()
	if _pending_blessing_event_node != null and is_instance_valid(_pending_blessing_event_node):
		var ev_id: String = _pending_blessing_event_node.event_id
		_pending_blessing_event_node.mark_resolved()
		var re: Dictionary = exp_dict.get("resolved_events", {}) as Dictionary
		re[ev_id] = true
		exp_dict["resolved_events"] = re
	_pending_blessing_event_node = null

	var bid: String = str(blessing.get("id", ""))
	if bid == "bl_mp":
		for c: CharacterData in GameManager.party:
			GameManager.set_hero_mp(c, mini(c.max_mp, GameManager.get_hero_mp(c) + maxi(5, int(c.max_mp * 0.35))))
	elif bid == "bl_hp":
		for c: CharacterData in GameManager.party:
			GameManager.set_hero_hp(c, mini(c.max_hp, GameManager.get_hero_hp(c) + maxi(20, int(c.max_hp * 0.45))))
	else:
		var bl_arr: Array = exp_dict.get("active_blessings", []) as Array
		bl_arr.append(blessing.duplicate(true))
		exp_dict["active_blessings"] = bl_arr

	_refresh_hud()
	SceneTransition.show_quest_toast("Bênção Ativa: %s" % str(blessing.get("title", "")))


func _on_event_resolved(ev_id: String, _kind: int, reward_text: String) -> void:
	var exp_dict: Dictionary = _get_active_expedition()
	var re: Dictionary = exp_dict.get("resolved_events", {}) as Dictionary
	re[ev_id] = true
	exp_dict["resolved_events"] = re
	if not reward_text.is_empty():
		EventBus.notification_requested.emit("Descoberta em Terro", reward_text)


func _on_encounter_triggered(node: TerroEnemyNode) -> void:
	if battle_manager == null or node == null or active_floor_data == null:
		return
	_pending_encounter_node = node
	_pending_encounter_id = node.encounter_id
	_pending_is_boss = node.is_boss

	var enc_seed: int = TerroSeed.derive_sub_seed(active_floor_data.floor_seed, node.encounter_id)
	var enemy_list: Array[EnemyData] = TerroDifficulty.build_encounter_group(
		active_floor_data.structure,
		active_floor_data.floor_num,
		enc_seed,
		node.enemy_ids,
		node.is_boss
	)
	if enemy_list.is_empty():
		_pending_encounter_node = null
		_pending_encounter_id = ""
		_pending_is_boss = false
		return

	var exp_dict: Dictionary = _get_active_expedition()
	var ctx: Dictionary = {
		"encounter_id": node.encounter_id,
		"floor_num": active_floor_data.floor_num,
		"structure": int(active_floor_data.structure),
		"region_id": active_floor_data.region_id,
		"is_boss": node.is_boss,
		"active_blessings": (exp_dict.get("active_blessings", []) as Array).duplicate(true),
	}
	battle_manager.start_terro_encounter(enemy_list, ctx)


func _on_battle_finished(victory: bool) -> void:
	var had_pending: bool = _pending_encounter_node != null or not _pending_encounter_id.is_empty()
	if not victory or active_floor_data == null:
		_pending_encounter_node = null
		_pending_encounter_id = ""
		_pending_is_boss = false
		if not victory and had_pending and not _transitioning:
			_on_retreat_requested()
		return

	var exp_dict: Dictionary = _get_active_expedition()
	if not _pending_encounter_id.is_empty():
		var def_map: Dictionary = exp_dict.get("defeated_encounters", {}) as Dictionary
		def_map[_pending_encounter_id] = true
		exp_dict["defeated_encounters"] = def_map
	if _pending_encounter_node != null and is_instance_valid(_pending_encounter_node):
		_pending_encounter_node.queue_free()

	if _pending_is_boss and active_region != null:
		var st: TerroTypes.Structure = active_floor_data.structure
		var first_boss: bool = GameManager.terro_progress.record_boss_defeated(st, active_region.boss_id, active_region.region_index)
		var first_reward: bool = GameManager.terro_progress.claim_first_clear_reward(st, active_region.id + "_boss_clear")
		if first_reward:
			var rel: EquipmentData = GameManager.load_item_by_id(active_region.reward_item_id)
			if rel != null:
				GameManager.add_inventory_item(rel)
			GameManager.add_gold(active_region.reward_gold_bonus)
			SceneTransition.show_quest_toast("Relíquia Obtida: %s! (+%d G)" % [
				rel.nome if rel != null else active_region.reward_item_id,
				active_region.reward_gold_bonus
			])
		elif first_boss:
			SceneTransition.show_quest_toast("Guardião derrotado! Próxima região desbloqueada.")
		_unlock_seal_all_rooms("boss_seal_key")
		active_floor_data.primary_objective["completed"] = true
		_refresh_hud()

	_pending_encounter_node = null
	_pending_encounter_id = ""
	_pending_is_boss = false


func _spawn_exit_portal(world_pos: Vector3) -> void:
	var ep: TerroExitPortal = TerroExitPortal.new()
	ep.name = "TerroExitPortal"
	ep.position = world_pos

	var orb: MeshInstance3D = MeshInstance3D.new()
	orb.name = "OrbMesh"
	var sm: SphereMesh = SphereMesh.new()
	sm.radius = 0.55
	sm.height = 1.25
	orb.mesh = sm
	orb.position = Vector3(0.0, 1.45, 0.0)
	ep.add_child(orb)

	var col: CollisionShape3D = CollisionShape3D.new()
	col.name = "InteractCol"
	var shp: BoxShape3D = BoxShape3D.new()
	shp.size = Vector3(2.2, 2.2, 2.2)
	col.shape = shp
	col.position = Vector3(0.0, 1.1, 0.0)
	ep.add_child(col)

	var lbl: Label3D = Label3D.new()
	lbl.name = "PromptLabel"
	lbl.position = Vector3(0.0, 2.55, 0.0)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.modulate = Color("#fff4cf")
	lbl.visible = false
	ep.add_child(lbl)

	interactables.add_child(ep)
	var is_torre: bool = active_floor_data.structure == TerroTypes.Structure.TORRE
	var next_floor: int = active_floor_data.floor_num + 1
	var p_txt: String = "[Enter / Clique] Retornar ao Santuário (Andar 150 Concluído)" if next_floor > TerroTypes.MAX_FLOOR else "[Enter / Clique] Avançar para Andar %d" % next_floor
	ep.set_portal_style(Color("#7ce8ff") if is_torre else Color("#ff5b6e"), p_txt)
	ep.triggered.connect(_on_exit_portal_triggered)


func _place_player_at_entrance() -> void:
	if player == null:
		return
	player.random_encounters_enabled = false
	if GameManager.has_pending_world_pos:
		var target_pos: Vector3 = GameManager.pending_world_pos
		GameManager.has_pending_world_pos = false
		GameManager.pending_spawn_id = ""
		var near_room: bool = false
		for rm_var: Variant in room_modules.values():
			var rm: TerroRoomModule = rm_var as TerroRoomModule
			if rm != null and rm.global_position.distance_to(Vector3(target_pos.x, rm.global_position.y, target_pos.z)) <= 8.0:
				near_room = true
				break
		if near_room:
			player.global_position = target_pos
			return
	var ent_mod: TerroRoomModule = room_modules.get(active_floor_data.entrance_room_id) as TerroRoomModule
	if ent_mod != null:
		player.global_position = ent_mod.get_player_spawn_pos()


func _on_exit_portal_triggered() -> void:
	if _transitioning or active_floor_data == null:
		return
	_transitioning = true
	var st: TerroTypes.Structure = active_floor_data.structure
	GameManager.terro_progress.record_floor_cleared(st, active_floor_data.floor_num)
	EventBus.terro_floor_cleared.emit(TerroTypes.structure_to_id(st), active_floor_data.floor_num)
	if active_floor_data.floor_num >= TerroTypes.MAX_FLOOR:
		_on_retreat_requested()
		return
	GameManager.terro_pending_launch = {
		"structure": int(st),
		"floor_num": active_floor_data.floor_num + 1,
	}
	SceneTransition.transition_to("res://scenes/terro/TerroFloorScene.tscn", "spawn_entrance", 0.25)


func _on_retreat_requested() -> void:
	if active_floor_data != null:
		EventBus.terro_expedition_retreated.emit(TerroTypes.structure_to_id(active_floor_data.structure))
	GameManager.terro_pending_launch.clear()
	SceneTransition.transition_to("res://scenes/terro/TerroSanctuary.tscn", "spawn_entrance", 0.28)


func set_quality_preset(ultra: bool) -> void:
	is_ultra_preset = ultra
	GameManager.ultra_graphics = ultra
	if get_viewport() != null:
		get_viewport().msaa_3d = Viewport.MSAA_2X if ultra else Viewport.MSAA_DISABLED
	if _biome_particles != null:
		_biome_particles.amount = 36 if ultra else 14
	if world_env == null or world_env.environment == null:
		return
	var env: Environment = world_env.environment
	env.sdfgi_enabled = ultra
	env.ssr_enabled = false
	env.ssao_enabled = ultra
	env.volumetric_fog_enabled = false
	env.glow_enabled = true
	env.glow_bloom = 0.05
	env.glow_hdr_threshold = 1.15
	if sun_light != null:
		sun_light.shadow_enabled = ultra
