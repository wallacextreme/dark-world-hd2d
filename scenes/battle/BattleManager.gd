class_name BattleManager
extends Node

const COMBATANT_SCENE: PackedScene = preload("res://scenes/battle/CombatantNode.tscn")
const FLOATING_DMG_SCENE: PackedScene = preload("res://scenes/battle/FloatingDamage.tscn")

var _world: Node = null
var _camera: HD2DCamera = null
var _player: Player = null
var _arena: Node3D = null
var _normal_arena: Node3D = null
var _boss_arena: Node3D = null
var _boss_data: EnemyData = null
var _hunt: EnemyData = null
var _hud: BattleHUD = null
var _ui_layer: CanvasLayer = null

var heroes: Array[CombatantNode] = []
var enemies: Array[CombatantNode] = []
var region_enemies: Array[EnemyData] = []
var encounter_formations: Array = []
var _encounter_idx: int = 0

var _action_queue: Array[Dictionary] = []
var _executing_action: bool = false
var _waiting_for_player_input: bool = false
var _pending_hero: CombatantNode = null
var _ready_hero_queue: Array[CombatantNode] = []
var _battle_active: bool = false
var _waiting_victory_close: bool = false
var _is_boss_battle: bool = false
var _active_boss: CombatantNode = null
var _boss_turn_counter: int = 0
var _is_arena_battle: bool = false
var _active_arena_tier: Dictionary = {}
var _is_terro_battle: bool = false
var _terro_context: Dictionary = {}
var _terro_blessings: Dictionary = {"atk_mult": 1.0, "mag_mult": 1.0, "def_mult": 1.0, "extra_shield_break": 0}
var _terro_retry_templates: Array[EnemyData] = []
var _current_attacking_enemy: CombatantNode = null
var _hitstop_watchdog_end_msec: int = 0
var _visual_director: BattleVisualDirector = BattleVisualDirector.new()


func _ready() -> void:
	EventBus.battle_requested.connect(_on_battle_requested)


func _exit_tree() -> void:
	# Mandatory safety guarantee: never leave Engine.time_scale locked on exit
	Engine.time_scale = 1.0
	VFXController.clear_pool()
	if _visual_director != null:
		_visual_director.exit_battle()


func setup_references(world: Node, cam: HD2DCamera, player_node: Player, arena: Node3D, hud: BattleHUD, ui_layer: CanvasLayer) -> void:
	_world = world
	var contract:=QuestManager.current_hunt()
	if not contract.is_empty() and contract.status==QuestManager.Status.ACTIVE and contract.region==GameManager.current_region_id:
		var host:=world.get_node_or_null("Interactables")
		if host and not host.has_node("HuntTarget"):
			var target:=preload("res://scripts/world/HuntTarget.gd").new()
			target.name="HuntTarget"
			target.manager=self
			target.contract=contract
			target.enemy=load("res://resources/enemies/%s.tres"%contract.enemy) as EnemyData
			target.position=Vector3(float(contract.x),0,float(contract.z))
			host.add_child(target)
	_camera = cam
	_player = player_node
	_arena = arena
	_normal_arena = arena
	_hud = hud
	_ui_layer = ui_layer
	if _hud != null:
		if not _hud.command_selected.is_connected(_on_hud_command_selected):
			_hud.command_selected.connect(_on_hud_command_selected)
		if not _hud.retry_requested.is_connected(_on_retry_requested):
			_hud.retry_requested.connect(_on_retry_requested)
		if _hud.has_signal("lobby_requested") and not _hud.is_connected("lobby_requested", _on_lobby_requested):
			_hud.connect("lobby_requested", _on_lobby_requested)


func set_boss_arena(boss_arena: Node3D, boss_data: EnemyData) -> void:
	_boss_arena = boss_arena
	_boss_data = boss_data


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("debug_start_battle"):
		if GameManager.current_state == GameManager.GameState.EXPLORATION and not GameManager.popup_open:
			EventBus.battle_requested.emit()
			get_viewport().set_input_as_handled()
	elif event.is_action_pressed("debug_fill_limit"):
		if GameManager.current_state == GameManager.GameState.BATTLE and _battle_active:
			fill_all_limits_qa()
			get_viewport().set_input_as_handled()


func fill_all_limits_qa() -> void:
	for h: CombatantNode in heroes:
		if not h.is_dead:
			h.limit_gauge = 100.0
			h.set_limit_aura(true)
			EventBus.limit_ready.emit(h)
	AudioManager.play_sfx("ui_confirm")
	if _waiting_for_player_input and _pending_hero != null and _hud != null and not _hud.is_in_submenu:
		_hud.show_command_for_hero(_pending_hero)


func _on_battle_requested() -> void:
	if GameManager.current_state != GameManager.GameState.EXPLORATION:
		return
	start_battle()


func start_battle() -> void:
	var target_arena: Node3D = _normal_arena if _normal_arena != null else _arena
	if _battle_active or target_arena == null:
		return
	_is_boss_battle = false
	_is_arena_battle = false
	_active_arena_tier = {}
	_is_terro_battle = false
	_terro_context = {}
	_terro_blessings = {"atk_mult": 1.0, "mag_mult": 1.0, "def_mult": 1.0, "extra_shield_break": 0}
	_terro_retry_templates.clear()
	_arena = target_arena
	_active_boss = null
	_boss_turn_counter = 0

	var enemy_list: Array[EnemyData] = []
	if not encounter_formations.is_empty():
		var raw_form: Variant = encounter_formations[_encounter_idx % encounter_formations.size()]
		_encounter_idx += 1
		if raw_form is Array:
			for e_item: Variant in raw_form as Array:
				if e_item is EnemyData:
					enemy_list.append(e_item as EnemyData)
	if enemy_list.is_empty():
		enemy_list = region_enemies if not region_enemies.is_empty() else GameManager.enemy_templates

	await _begin_battle_sequence(enemy_list, 33.0)


func start_hunt(enemy:EnemyData) -> void:
	if _battle_active or _normal_arena==null or enemy==null: return
	var q:=QuestManager.current_hunt()
	if q.is_empty() or q.status!=QuestManager.Status.ACTIVE or q.enemy!=enemy.id or q.region!=GameManager.current_region_id: return
	_hunt=enemy
	_arena=_normal_arena
	_is_boss_battle=true
	_is_arena_battle=false
	_active_arena_tier={}
	_reset_terro_state()
	_boss_turn_counter=0
	AudioManager.play_sfx("boss_roar")
	var group:Array[EnemyData]=[enemy]
	await _begin_battle_sequence(group,36.)


func start_boss_battle(custom_boss: EnemyData = null) -> void:
	var target_arena: Node3D = _boss_arena if _boss_arena != null else _normal_arena
	var boss_res: EnemyData = custom_boss if custom_boss != null else _boss_data
	if _battle_active or target_arena == null or boss_res == null:
		return
	_is_boss_battle = true
	_is_arena_battle = false
	_active_arena_tier = {}
	_is_terro_battle = false
	_terro_context = {}
	_terro_blessings = {"atk_mult": 1.0, "mag_mult": 1.0, "def_mult": 1.0, "extra_shield_break": 0}
	_terro_retry_templates.clear()
	_arena = target_arena
	_boss_turn_counter = 0
	AudioManager.play_sfx("boss_roar")
	if _camera != null:
		_camera.add_trauma(0.5)
	var b_list: Array[EnemyData] = [boss_res]
	await _begin_battle_sequence(b_list, 36.0)


func start_arena_match(tier_data: Dictionary) -> void:
	var target_arena: Node3D = _normal_arena if _normal_arena != null else _arena
	if _battle_active or target_arena == null or tier_data.is_empty():
		return
	_is_boss_battle = true
	_is_arena_battle = true
	_active_arena_tier = tier_data
	_reset_terro_state()
	_arena = target_arena
	_boss_turn_counter = 0
	AudioManager.play_sfx("arena_horn")
	AudioManager.play_sfx("crowd_cheer", 1.0, -3.0)
	if _camera != null:
		_camera.add_trauma(0.35)
	var e_list: Array[EnemyData] = []
	for raw_p: Variant in (tier_data.get("enemy_paths", []) as Array):
		var p_str: String = str(raw_p)
		if ResourceLoader.exists(p_str):
			var ed: EnemyData = load(p_str) as EnemyData
			if ed != null:
				e_list.append(ed)
	if e_list.is_empty():
		return
	EventBus.arena_match_started.emit(str(tier_data.get("tier_id", "")))
	await _begin_battle_sequence(e_list, 36.0)


func start_terro_encounter(enemy_list: Array[EnemyData], context: Dictionary = {}) -> void:
	var target_arena: Node3D = _normal_arena if _normal_arena != null else _arena
	if _battle_active or target_arena == null or enemy_list.is_empty():
		return
	_is_terro_battle = true
	_is_arena_battle = false
	_active_arena_tier = {}
	_is_boss_battle = bool(context.get("is_boss", false))
	_terro_context = context.duplicate(true)
	_terro_blessings = TerroDifficulty.compute_blessing_bonuses(context.get("active_blessings", []) as Array)
	_terro_retry_templates.clear()
	var runtime_list: Array[EnemyData] = []
	for ed: EnemyData in enemy_list:
		if ed == null:
			continue
		var copy_a: EnemyData = ed.duplicate(true) as EnemyData
		var copy_b: EnemyData = ed.duplicate(true) as EnemyData
		if ed.has_meta("terro_modifiers"):
			copy_a.set_meta("terro_modifiers", ed.get_meta("terro_modifiers"))
			copy_b.set_meta("terro_modifiers", ed.get_meta("terro_modifiers"))
		_terro_retry_templates.append(copy_a)
		runtime_list.append(copy_b)
	if runtime_list.is_empty():
		_reset_terro_state()
		return
	_arena = target_arena
	_boss_turn_counter = 0
	var fov: float = 36.0 if _is_boss_battle else 33.0
	await _begin_battle_sequence(runtime_list, fov)
	if _is_boss_battle and _hud != null and _active_boss != null:
		_hud.show_phase_banner(_active_boss.combatant_name.to_upper(), Color("#ffd870"))


func _reset_terro_state() -> void:
	_is_terro_battle = false
	_terro_context = {}
	_terro_blessings = {"atk_mult": 1.0, "mag_mult": 1.0, "def_mult": 1.0, "extra_shield_break": 0}
	_terro_retry_templates.clear()
	_current_attacking_enemy = null


func _get_enemy_modifiers(enemy: CombatantNode) -> Array[int]:
	var out: Array[int] = []
	if enemy == null or enemy.enemy_data == null or not enemy.enemy_data.has_meta("terro_modifiers"):
		return out
	var raw_var: Variant = enemy.enemy_data.get_meta("terro_modifiers", [])
	if raw_var is Array:
		for m: Variant in (raw_var as Array):
			out.append(int(m))
	return out


func _hero_effective_defense(target: CombatantNode) -> float:
	var def_val: float = float(target.get_defense())
	if _is_terro_battle:
		def_val *= float(_terro_blessings.get("def_mult", 1.0))
	return def_val


func _begin_battle_sequence(enemy_list: Array[EnemyData], target_fov: float) -> void:
	_battle_active = true
	_action_queue.clear()
	_ready_hero_queue.clear()
	_executing_action = false
	_waiting_for_player_input = false
	_pending_hero = null
	GameManager.set_state(GameManager.GameState.BATTLE_TRANSITION)
	AudioManager.play_bgm("bgm_boss" if _is_boss_battle else "bgm_battle", 0.65, false)

	if _player != null:
		_player.visible = false

	_clear_combatants()
	_spawn_combatants(enemy_list)
	if _visual_director != null:
		_visual_director.enter_battle(_world, _arena, heroes, enemies, GameManager.current_region_id, _is_boss_battle)

	var cam_anchor: Marker3D = _arena.get_node("BattleCameraAnchor") as Marker3D
	if _camera != null and cam_anchor != null:
		await _camera.transition_to_battle(cam_anchor.global_position, _arena.global_position + Vector3(0.0, 1.35 if _is_boss_battle else 0.85, 0.0), target_fov, 0.55)

	if _hud != null:
		_hud.shield_step = _shield_step()
		_hud.start_battle_ui(_camera, heroes, enemies)
	GameManager.set_state(GameManager.GameState.BATTLE)


func apply_battle_quality_preset(ultra: bool) -> void:
	if _visual_director != null:
		_visual_director.apply_quality_preset(ultra)


func _spawn_combatants(enemy_list: Array[EnemyData]) -> void:
	var s0: Marker3D = _arena.get_node_or_null("HeroSlot0") as Marker3D
	var base_p: Vector3 = s0.global_position if s0 != null else (_arena.global_position + Vector3(1.85, 0.0, -1.75))
	var offsets: Array[Vector3] = [
		Vector3(0.35, 0.0, 0.30),   # 0: Vael (Back-Top)
		Vector3(1.35, 0.0, 1.45),   # 1: Lyra (Back-Mid)
		Vector3(-0.34, 0.0, 2.58),  # 2: Kael (Front-Low)
		Vector3(2.00, 0.0, 2.40),   # 3: Sera (Back-Low)
		Vector3(-1.16, 0.0, 1.10),  # 4: Wallace (Front-Vanguard)
	]
	for i: int in range(GameManager.party.size()):
		var pos: Vector3 = base_p + (offsets[i] if i < offsets.size() else Vector3(0.70 * float(i), 0.0, 0.85 * float(i)))
		var node: CombatantNode = COMBATANT_SCENE.instantiate() as CombatantNode
		_arena.add_child(node)
		node.setup_hero(GameManager.party[i], pos)
		heroes.append(node)

	_active_boss = null
	var count: int = enemy_list.size()
	for i: int in range(count):
		var pos: Vector3 = _arena.global_position + Vector3(-2.5, 0.0, float(i) * 1.4)
		var slot0: Marker3D = _arena.get_node_or_null("EnemySlot0") as Marker3D
		var slot1: Marker3D = _arena.get_node_or_null("EnemySlot1") as Marker3D
		var slot2: Marker3D = _arena.get_node_or_null("EnemySlot2") as Marker3D
		if count >= 3 and _is_boss_battle and slot0 != null and slot1 != null:
			if i == 0:
				pos = slot0.global_position
			elif i == 1:
				pos = slot1.global_position
			else:
				pos = slot2.global_position if slot2 != null else (slot1.global_position + Vector3(0.45, 0.0, 1.35))
		elif count >= 3 and not _is_boss_battle and slot0 != null and slot1 != null:
			if i == 0:
				pos = slot0.global_position + Vector3(0.0, 0.0, -0.45)
			elif i == 1:
				pos = slot1.global_position + Vector3(-0.35, 0.0, -0.40)
			else:
				pos = slot1.global_position + Vector3(1.75, 0.0, 0.82)
		else:
			var slot: Marker3D = _arena.get_node_or_null("EnemySlot%d" % i) as Marker3D
			if slot != null:
				pos = slot.global_position
		var node: CombatantNode = COMBATANT_SCENE.instantiate() as CombatantNode
		_arena.add_child(node)
		node.setup_enemy(enemy_list[i], pos)
		# A marked quarry is alert. Give it time to act before a full party can chain breaks.
		if _hunt != null and enemy_list[i] == _hunt:
			node.atb = 67.0
		enemies.append(node)
		if BestiaryManager != null and enemy_list[i] != null:
			BestiaryManager.record_encounter(enemy_list[i].id)
		if node.is_boss:
			_active_boss = node
	_ensure_enemy_fill_light()


func _ensure_enemy_fill_light() -> void:
	if _arena == null or enemies.is_empty():
		return
	var fill: OmniLight3D = _arena.get_node_or_null("ArenaEnemyFillLight") as OmniLight3D
	if fill == null:
		fill = OmniLight3D.new()
		fill.name = "ArenaEnemyFillLight"
		fill.shadow_enabled = false
		_arena.add_child(fill)
	var avg_pos: Vector3 = Vector3.ZERO
	for e: CombatantNode in enemies:
		avg_pos += e.global_position
	avg_pos /= float(maxi(1, enemies.size()))
	fill.global_position = avg_pos + Vector3(1.1, 2.25, 2.35)
	var prof: BattleArenaProfile = BattleArenaProfile.get_profile_for_region(GameManager.current_region_id, _is_boss_battle)
	fill.light_color = prof.enemy_key_color
	fill.light_energy = prof.enemy_key_energy
	fill.omni_range = 9.5
	fill.visible = true


func _clear_combatants() -> void:
	for h: CombatantNode in heroes:
		if is_instance_valid(h):
			h.queue_free()
	for e: CombatantNode in enemies:
		if is_instance_valid(e):
			e.queue_free()
	heroes.clear()
	enemies.clear()
	if _arena != null:
		var fill: OmniLight3D = _arena.get_node_or_null("ArenaEnemyFillLight") as OmniLight3D
		if fill != null:
			fill.visible = false


func _process(delta: float) -> void:
	if _hitstop_watchdog_end_msec > 0 and Time.get_ticks_msec() >= _hitstop_watchdog_end_msec:
		Engine.time_scale = 1.0
		_hitstop_watchdog_end_msec = 0
	if not _battle_active or GameManager.current_state != GameManager.GameState.BATTLE:
		return

	# ATB Mode Wait: pause ATB fill whenever player is inside submenus (Magic / Target) or executing an action
	var wait_paused: bool = (_hud != null and _hud.is_in_submenu) or _executing_action
	if not wait_paused:
		for h: CombatantNode in heroes:
			if h.is_dead or h == _pending_hero or _ready_hero_queue.has(h):
				continue
			h.atb = minf(100.0, h.atb + delta * (12.0 + h.get_speed() * 1.15))
			if h.atb >= 100.0:
				_ready_hero_queue.append(h)

		for e: CombatantNode in enemies:
			if e.is_dead or _is_actor_queued(e):
				continue
			e.atb = minf(100.0, e.atb + delta * (10.0 + e.get_speed() * 1.05))
			if e.atb >= 100.0:
				if e.is_broken:
					e.shields = e.max_shields
					e.set_broken_state(false)
					e.atb = 0.0
				else:
					_action_queue.append({"actor": e, "type": "enemy_attack", "skill": "", "target": null})

	if not _waiting_for_player_input and not _ready_hero_queue.is_empty():
		_prompt_next_hero()

	if not _executing_action and not _action_queue.is_empty():
		var next_act: Dictionary = _action_queue.pop_front() as Dictionary
		_execute_action(next_act)


func _is_actor_queued(actor: CombatantNode) -> bool:
	for act: Dictionary in _action_queue:
		if act.get("actor") == actor:
			return true
	return false


func _prompt_next_hero() -> void:
	while not _ready_hero_queue.is_empty():
		var candidate: CombatantNode = _ready_hero_queue.pop_front() as CombatantNode
		if not candidate.is_dead:
			_pending_hero = candidate
			_pending_hero.is_defending = false
			_pending_hero.gain_turn_bp()
			_pending_hero.selected_boost = 0
			_pending_hero.set_boost_visual(0)
			_waiting_for_player_input = true
			if _hud != null:
				_hud.show_command_for_hero(_pending_hero)
			return


func _on_hud_command_selected(action_type: String, skill_id: String, target: CombatantNode) -> void:
	if _pending_hero == null:
		return
	var hero_actor: CombatantNode = _pending_hero
	_pending_hero = null
	_waiting_for_player_input = false
	var used_boost: int = 0
	if action_type == "attack" or action_type == "magic":
		used_boost = clampi(hero_actor.selected_boost, 0, mini(3, hero_actor.boost_points))
		hero_actor.boost_points -= used_boost
		hero_actor.spent_bp_last_turn = used_boost > 0
	hero_actor.selected_boost = 0
	hero_actor.set_boost_visual(0)
	_action_queue.append({
		"actor": hero_actor,
		"type": action_type,
		"skill": skill_id,
		"target": target,
		"boost": used_boost,
	})


func submit_qa_command(action_type: String, skill_id: String = "", target: CombatantNode = null) -> void:
	if _hud != null:
		_hud.hide_command_menus()
	_on_hud_command_selected(action_type, skill_id, target)


func _execute_action(act: Dictionary) -> void:
	_executing_action = true
	var actor: CombatantNode = act.get("actor") as CombatantNode
	if actor == null or actor.is_dead or not _battle_active:
		_executing_action = false
		return

	var act_type: String = str(act.get("type", ""))
	var skill_id: String = str(act.get("skill", ""))
	var target: CombatantNode = act.get("target") as CombatantNode
	var boost_lv: int = clampi(int(act.get("boost", 0)), 0, 3)

	var applied_buff: bool = false
	if act_type == "attack":
		await _perform_hero_attack(actor, target, boost_lv)
	elif act_type == "magic":
		applied_buff = await _perform_hero_magic(actor, skill_id, target, boost_lv)
	elif act_type == "limit":
		await _perform_limit_break(actor)
	elif act_type == "defend":
		await _perform_defend(actor)
	elif act_type == "enemy_attack":
		await _perform_enemy_attack(actor)

	if not actor.is_dead and _battle_active:
		if actor.status_burn_turns > 0 or actor.status_poison_turns > 0:
			var status_dot: int = maxi(2, int(round(float(actor.max_hp) * 0.04)))
			if actor.current_hp > 1:
				status_dot = mini(status_dot, actor.current_hp - 1)
				actor.current_hp -= status_dot
				if actor.is_hero and actor.hero_data != null:
					GameManager.set_hero_hp(actor.hero_data, actor.current_hp)
					actor.recalculate_berserker_state()
				_spawn_floating_number(status_dot, actor.get_head_world_pos() + Vector3(0.14, 0.10, 0.0), false, false, false)
		if actor.status_regen_turns > 0 and actor.current_hp < actor.max_hp:
			var status_hot: int = maxi(2, int(round(float(actor.max_hp) * 0.05)))
			actor.current_hp = mini(actor.max_hp, actor.current_hp + status_hot)
			if actor.is_hero and actor.hero_data != null:
				GameManager.set_hero_hp(actor.hero_data, actor.current_hp)
				actor.recalculate_berserker_state()
			_spawn_floating_number(status_hot, actor.get_head_world_pos(), false, true, false)

	if actor.is_hero and not applied_buff and act_type != "defend":
		actor.tick_buffs()
	elif not actor.is_hero:
		actor.tick_buffs()

	actor.atb = 0.0
	_check_battle_end()
	_executing_action = false


func _perform_hero_attack(hero: CombatantNode, target: CombatantNode, boost_level: int = 0) -> void:
	if target == null or target.is_dead:
		target = _first_alive(enemies)
	if target == null:
		return
	var elem: EquipmentData.Element = hero.hero_data.get_attack_element()
	hero.play_anim("attack")
	if boost_level >= 2 and _camera != null:
		_camera.trigger_action_focus(target.global_position, 0.85 + 0.15 * float(boost_level), 0.52)
	await hero.lunge_toward(target.global_position, 1.0)
	var total_hits: int = 1 + clampi(boost_level, 0, 3)
	for hit_i: int in range(total_hits):
		if target.is_dead:
			break
		SpellVFX.play_weapon_slash(_arena, target.get_center_world_pos(), elem, boost_level if hit_i == 0 else maxi(0, boost_level - 1))
		await _apply_damage_to_enemy(hero, target, float(hero.get_attack()), 1.0, elem)
	await hero.return_home()
	hero.play_anim("idle")


func _perform_hero_magic(hero: CombatantNode, skill_id: String, target: CombatantNode, boost_level: int = 0) -> bool:
	var sp: SpellData = GameManager.get_spell(skill_id)
	if sp == null or hero.current_mp < sp.mp_cost:
		hero.play_anim("idle")
		return false
	if hero.get_skill_cooldown(sp.id) > 0:
		hero.play_anim("idle")
		return false
	if sp.requires_berserker and not hero.is_berserker_active:
		hero.play_anim("idle")
		return false

	var boost_mults: Array[float] = [1.0, 1.35, 1.75, 2.25]
	var b_lv: int = clampi(boost_level, 0, 3)
	var b_pow: float = boost_mults[b_lv]

	hero.play_anim("cast")
	hero.current_mp -= sp.mp_cost
	GameManager.set_hero_mp(hero.hero_data, hero.current_mp)
	if sp.cooldown_turns > 0:
		hero.set_skill_cooldown(sp.id, sp.cooldown_turns)
	if sp.hp_cost_ratio > 0.0:
		var hp_cost: int = int(round(float(hero.max_hp) * sp.hp_cost_ratio))
		hero.current_hp = maxi(1, hero.current_hp - hp_cost)
		GameManager.set_hero_hp(hero.hero_data, hero.current_hp)
		hero.recalculate_berserker_state()
		_spawn_floating_text("-%d HP" % hp_cost, hero.get_head_world_pos(), Color("#ff6a55"), 18)

	if sp.special_effect == "berserker_transform":
		var dur: int = 4 + b_lv
		hero.enter_berserker(dur)
		if _camera != null:
			_camera.trigger_screen_shake(0.28, 0.25)
		await VFXController.play_effect(_arena, "latent_wallace", hero.get_center_world_pos(), hero.get_center_world_pos(), maxi(1, b_lv), {
			"duration": 0.42,
			"force_shadow": true,
		})
		if _hud != null:
			_hud.show_phase_banner("%s: DESPERTAR BERSERKER! (%d TURNOS)" % [hero.combatant_name.to_upper(), dur], Color("#ff4a2e"))
		if is_instance_valid(hero) and not hero.is_dead:
			hero.play_anim("idle")
		return true

	if sp.special_effect == "war_cry_taunt":
		var dur_t: int = 2 + b_lv
		hero.taunt_turns = maxi(hero.taunt_turns, dur_t)
		var missing_hp: int = maxi(0, hero.max_hp - hero.current_hp)
		var shield_val: int = maxi(15, int(round(float(missing_hp) * 0.30 * b_pow)))
		hero.fury_shield_hp = maxi(hero.fury_shield_hp, shield_val)
		hero.refresh_status_visuals()
		await VFXController.play_effect(_arena, "spell_buff", hero.get_center_world_pos(), hero.get_center_world_pos(), b_lv, {
			"color": Color("#ff9c38"),
			"sfx_id": "boss_roar",
			"duration": 0.40,
		})
		_spawn_floating_text("ESCUDO +%d" % shield_val, hero.get_head_world_pos(), Color("#ffcf5a"), 20)
		if _hud != null:
			_hud.show_phase_banner("BRADO DE GUERRA! PROVOCAÇÃO + ESCUDO %d" % shield_val, Color("#ffcf5a"))
		if is_instance_valid(hero) and not hero.is_dead:
			hero.play_anim("idle")
		return true

	if sp.category == SpellData.Category.REVIVE:
		var ally_target: CombatantNode = target if (target != null and target.is_hero) else null
		if ally_target == null:
			for h_cand: CombatantNode in heroes:
				if h_cand.is_dead:
					ally_target = h_cand
					break
		if ally_target == null:
			ally_target = hero
		await SpellVFX.play_revive(_arena, ally_target.get_center_world_pos(), b_lv)
		var restored_hp: int = 0
		if ally_target.is_dead:
			restored_hp = ally_target.revive_with_ratio(minf(1.0, sp.power_multiplier * b_pow))
			if _hud != null:
				_hud.show_phase_banner("%s RESSUSCITADO!" % ally_target.combatant_name.to_upper(), Color("#ffdf5a"))
		else:
			restored_hp = maxi(12, int(ceil(float(ally_target.max_hp) * 0.40 * b_pow)))
			ally_target.current_hp = mini(ally_target.max_hp, ally_target.current_hp + restored_hp)
			GameManager.set_hero_hp(ally_target.hero_data, ally_target.current_hp)
			ally_target.recalculate_berserker_state()
		_spawn_floating_number(restored_hp, ally_target.get_head_world_pos(), false, true, false)
		EventBus.damage_dealt.emit(ally_target, restored_hp, false, true)
		hero.play_anim("idle")
		return false

	if sp.category == SpellData.Category.HEAL:
		var pos_list: Array[Vector3] = []
		var heal_targets: Array[CombatantNode] = []
		if sp.target_scope == SpellData.TargetScope.SINGLE_ALLY and target != null and target.is_hero and not target.is_dead:
			heal_targets.append(target)
		else:
			for h: CombatantNode in heroes:
				if not h.is_dead:
					heal_targets.append(h)
		for h: CombatantNode in heal_targets:
			pos_list.append(h.get_center_world_pos())
		await SpellVFX.play_cure(_arena, pos_list, b_lv)
		for h: CombatantNode in heal_targets:
			var heal_amt: int = int(hero.get_magic() * sp.power_multiplier * b_pow + randf_range(8.0, 16.0))
			h.current_hp = mini(h.max_hp, h.current_hp + heal_amt)
			GameManager.set_hero_hp(h.hero_data, h.current_hp)
			h.recalculate_berserker_state()
			_spawn_floating_number(heal_amt, h.get_head_world_pos(), false, true, false)
			EventBus.damage_dealt.emit(h, heal_amt, false, true)
		hero.play_anim("idle")
		return false

	if sp.category == SpellData.Category.BUFF_DEF or sp.category == SpellData.Category.BUFF_ATK:
		var bpos: Array[Vector3] = []
		var buff_dur: int = 3 + b_lv
		for h: CombatantNode in heroes:
			if not h.is_dead:
				bpos.append(h.get_center_world_pos())
				if sp.category == SpellData.Category.BUFF_DEF:
					h.def_buff_turns = maxi(h.def_buff_turns, buff_dur)
				else:
					h.atk_buff_turns = maxi(h.atk_buff_turns, buff_dur)
				h.refresh_status_visuals()
		await SpellVFX.play_buff_shield(_arena, bpos, b_lv)
		if _hud != null:
			var b_label: String = "DEF +35%%" if sp.category == SpellData.Category.BUFF_DEF else "ATK +30%%"
			_hud.show_phase_banner("%s! (%s por %d turnos)" % [sp.nome.to_upper(), b_label, buff_dur], Color("#ffdf5a"))
		hero.play_anim("idle")
		return true

	# Offensive Spell (Single or All Enemies, 1 or more hits)
	var targets: Array[CombatantNode] = []
	if sp.target_scope == SpellData.TargetScope.ALL_ENEMIES:
		for en: CombatantNode in enemies:
			if not en.is_dead:
				targets.append(en)
	else:
		if target == null or target.is_dead:
			target = _first_alive(enemies)
		if target != null:
			targets.append(target)

	if targets.is_empty():
		hero.play_anim("idle")
		return false

	var target_centers: Array[Vector3] = []
	for en: CombatantNode in targets:
		target_centers.append(en.get_center_world_pos())

	if b_lv >= 2 and _camera != null:
		_camera.trigger_action_focus(target_centers[0], 0.9 + 0.15 * float(b_lv), 0.56)

	if sp.vfx_key == "fire":
		await SpellVFX.play_fire(_arena, hero.get_center_world_pos(), target_centers[0], b_lv)
	elif sp.vfx_key == "thunder":
		await SpellVFX.play_thunder(_arena, target_centers[0], b_lv)
	elif sp.vfx_key == "ice":
		await SpellVFX.play_ice(_arena, target_centers[0], b_lv)
	elif sp.vfx_key == "fire_slash":
		hero.play_anim("attack")
		await hero.lunge_toward(targets[0].global_position, 1.0)
		AudioManager.play_sfx(sp.sfx_name)
		SpellVFX.play_weapon_slash(_arena, target_centers[0], EquipmentData.Element.FIRE, b_lv)
	elif sp.vfx_key == "arcane_storm":
		await SpellVFX.play_arcane_storm(_arena, target_centers, _camera, b_lv)
	elif sp.vfx_key == "glacial_fury":
		await SpellVFX.play_glacial_fury(_arena, target_centers, _camera, b_lv)
	elif sp.vfx_key == "meteor":
		var avg: Vector3 = Vector3.ZERO
		for tc: Vector3 in target_centers:
			avg += tc
		avg /= float(target_centers.size())
		await SpellVFX.play_meteor(_arena, avg, target_centers, _camera, b_lv)
	elif sp.vfx_key == "dagger_rain":
		await SpellVFX.play_dagger_rain(_arena, target_centers[0], b_lv)
	elif sp.vfx_key == "solar_judgment":
		await SpellVFX.play_solar_judgment(_arena, target_centers, _camera, b_lv)
	elif sp.vfx_key == "axe_cleave" or sp.vfx_key == "blood_cleave":
		hero.play_anim("attack")
		await hero.lunge_toward(targets[0].global_position, 1.0)
		AudioManager.play_sfx(sp.sfx_name)
		var cleave_col: Color = Color("#ff3a28") if sp.vfx_key == "blood_cleave" else Color("#ffae42")
		await VFXController.play_effect(_arena, "latent_wallace", hero.get_center_world_pos(), target_centers[0], b_lv, {
			"color": cleave_col,
			"play_sfx": false,
			"duration": 0.30,
		})
	elif sp.vfx_key == "cataclysm_berserker":
		hero.play_anim("attack")
		await hero.lunge_toward(target_centers[0], 0.9)
		var avg_c: Vector3 = Vector3.ZERO
		for tc: Vector3 in target_centers:
			avg_c += tc
		avg_c /= float(target_centers.size())
		await SpellVFX.play_meteor(_arena, avg_c, target_centers, _camera, maxi(2, b_lv))
	elif sp.vfx_key == "phoenix_flame":
		var h_centers: Array[Vector3] = []
		for hc: CombatantNode in heroes:
			if not hc.is_dead:
				h_centers.append(hc.get_center_world_pos())
		await SpellVFX.play_phoenix_flame(_arena, target_centers, h_centers, _camera, b_lv)
		for hc: CombatantNode in heroes:
			if not hc.is_dead:
				var p_heal: int = maxi(10, int(ceil(float(hc.max_hp) * 0.35 * b_pow)))
				hc.current_hp = mini(hc.max_hp, hc.current_hp + p_heal)
				GameManager.set_hero_hp(hc.hero_data, hc.current_hp)
				hc.recalculate_berserker_state()
				_spawn_floating_number(p_heal, hc.get_head_world_pos(), false, true, false)
				EventBus.damage_dealt.emit(hc, p_heal, false, true)

	var stat_val: float = float(hero.get_magic())
	if sp.uses_physical_atk or sp.vfx_key == "dagger_rain" or sp.id == "quebra_armadura":
		stat_val = float(hero.get_attack())
	elif sp.vfx_key == "fire_slash":
		stat_val = maxf(float(hero.get_attack()), float(hero.get_magic()))

	var skill_mult: float = sp.power_multiplier * b_pow
	if sp.special_effect == "cataclysm_berserker":
		skill_mult = (sp.power_multiplier + 0.25 * float(hero.berserker_stacks)) * b_pow
	var ig_def: float = sp.ignores_def_ratio if (sp.special_effect != "brutal_axe" or hero.is_berserker_active) else 0.0
	var force_brk: bool = (sp.special_effect == "brutal_axe" and hero.is_berserker_active)

	var total_dmg_dealt: int = 0
	for _hit_i: int in range(maxi(1, sp.hit_count)):
		for en: CombatantNode in targets:
			if en.is_dead:
				continue
			# Check each hit so the rest of a combo benefits immediately from a break.
			var hit_mult := skill_mult
			if _hunt != null and en.enemy_data == _hunt and not en.is_broken and en.shields > 0:
				hit_mult *= 1.0 - _hunt.guarded_skill_reduction_pct / 100.0
			total_dmg_dealt += await _apply_damage_to_enemy(hero, en, stat_val, hit_mult, sp.element, ig_def, force_brk)

	if sp.lifesteal_ratio > 0.0 and total_dmg_dealt > 0 and not hero.is_dead:
		var ls_heal: int = maxi(1, int(round(float(total_dmg_dealt) * sp.lifesteal_ratio)))
		hero.current_hp = mini(hero.max_hp, hero.current_hp + ls_heal)
		GameManager.set_hero_hp(hero.hero_data, hero.current_hp)
		hero.recalculate_berserker_state()
		_spawn_floating_number(ls_heal, hero.get_head_world_pos(), false, true, false)
		EventBus.damage_dealt.emit(hero, ls_heal, false, true)

	if sp.debuff_def_turns > 0:
		for en: CombatantNode in targets:
			if not en.is_dead:
				en.def_debuff_turns = sp.debuff_def_turns + b_lv
				en.refresh_status_visuals()
				if _hud != null:
					_hud.show_phase_banner("%s: DEF -25%%!" % en.combatant_name.to_upper(), Color("#88e4ff"))

	if sp.vfx_key in ["fire_slash", "axe_cleave", "blood_cleave", "cataclysm_berserker"]:
		await hero.return_home()
	hero.play_anim("idle")
	return false


func _perform_limit_break(hero: CombatantNode) -> void:
	hero.limit_gauge = 0.0
	hero.set_limit_aura(false)
	hero.play_anim("cast")

	var hero_id: String = hero.hero_data.id.to_lower() if hero.hero_data != null else "vael"
	var power_title: String = "LÂMINAS DA FENDA SOMBRIA"
	var accent_col: Color = Color("#ff6a3a")
	var preset_id: String = "latent_vael"
	match hero_id:
		"lyra":
			power_title = "CONVERGÊNCIA ARCANA"
			accent_col = Color("#5ad8ff")
			preset_id = "latent_lyra"
		"kael":
			power_title = "INSTINTO DAS SOMBRAS"
			accent_col = Color("#b868ff")
			preset_id = "latent_kael"
		"sera":
			power_title = "ÉGIDE DA AURORA DIVINA"
			accent_col = Color("#ffd85a")
			preset_id = "latent_sera"
		"wallace":
			power_title = "FÚRIA ANCESTRAL DO BERSERKER"
			accent_col = Color("#ff3a24")
			preset_id = "latent_wallace"
		_:
			power_title = "LÂMINAS DA FENDA SOMBRIA"
			accent_col = Color("#ff6a3a")
			preset_id = "latent_vael"

	hero.set_rim_aura(2.4, accent_col)
	if _visual_director != null:
		_visual_director.set_limit_break_mood(true, accent_col)
	if _camera != null:
		_camera.trigger_action_focus(hero.global_position, 1.15, 0.55)

	var cutin_scene: PackedScene = load("res://ui/LatentCutIn.tscn") as PackedScene
	if cutin_scene != null:
		var cutin: LatentCutIn = cutin_scene.instantiate() as LatentCutIn
		if cutin != null:
			add_child(cutin)
			cutin.play_cutin(hero_id, hero.combatant_name, power_title, accent_col)

	await get_tree().create_timer(LatentCutIn.PEAK_DELAY).timeout
	if not is_instance_valid(_arena) or not is_instance_valid(hero):
		return

	var alive_enemies: Array[CombatantNode] = []
	var enemy_center: Vector3 = Vector3.ZERO
	for en: CombatantNode in enemies:
		if not en.is_dead:
			alive_enemies.append(en)
			enemy_center += en.get_center_world_pos()
	if not alive_enemies.is_empty():
		enemy_center /= float(alive_enemies.size())
	else:
		enemy_center = _arena.global_position

	if hero_id == "vael":
		for slash_i: int in range(3):
			VFXController.play_effect(_arena, preset_id, hero.get_center_world_pos(), enemy_center, 3, {
				"force_shadow": slash_i == 0,
				"play_sfx": slash_i == 0,
				"slash_yaw": -28.0 + float(slash_i) * 28.0,
				"slash_roll": 28.0 - float(slash_i) * 32.0,
				"duration": 0.42,
			})
			await get_tree().create_timer(0.11).timeout
		if _camera != null:
			_camera.trigger_screen_shake(0.36, 0.30)
	elif hero_id == "kael":
		for k_i: int in range(5):
			var k_pos: Vector3 = alive_enemies[k_i % alive_enemies.size()].get_center_world_pos() if not alive_enemies.is_empty() else enemy_center
			VFXController.play_effect(_arena, preset_id, hero.get_center_world_pos(), k_pos, 3, {
				"force_shadow": k_i == 0,
				"play_sfx": k_i % 2 == 0,
				"slash_yaw": -40.0 + float(k_i) * 20.0,
				"slash_roll": -35.0 if k_i % 2 == 0 else 35.0,
				"duration": 0.28,
			})
			await get_tree().create_timer(0.07).timeout
		if _camera != null:
			_camera.trigger_screen_shake(0.30, 0.25)
	elif hero_id == "lyra":
		if _camera != null:
			_camera.trigger_action_focus(enemy_center, 1.18, 0.65)
		await VFXController.play_effect(_arena, preset_id, hero.get_center_world_pos(), enemy_center, 3, {
			"force_shadow": true,
			"duration": 0.52,
		})
	elif hero_id == "wallace":
		if not hero.is_berserker_active:
			hero.enter_berserker(4)
		for w_i: int in range(3):
			VFXController.play_effect(_arena, preset_id, hero.get_center_world_pos(), enemy_center, 3, {
				"force_shadow": w_i == 0,
				"play_sfx": w_i == 0,
				"slash_yaw": -32.0 + float(w_i) * 32.0,
				"slash_roll": 34.0 - float(w_i) * 34.0,
				"duration": 0.42,
			})
			await get_tree().create_timer(0.10).timeout
		if _camera != null:
			_camera.trigger_screen_shake(0.45, 0.34)
	else:
		var party_center: Vector3 = hero.get_center_world_pos()
		VFXController.play_effect(_arena, preset_id, party_center, party_center, 3, {
			"force_shadow": false,
			"play_sfx": true,
			"duration": 0.50,
		})
		await VFXController.play_effect(_arena, preset_id, hero.get_center_world_pos(), enemy_center, 3, {
			"force_shadow": true,
			"play_sfx": false,
			"duration": 0.50,
		})

	if not is_instance_valid(_arena) or not is_instance_valid(hero):
		return

	if hero_id == "sera":
		if _hud != null:
			_hud.show_phase_banner("ÉGIDE DA AURORA DIVINA! (+HP / REVIVER / DEF+)", Color("#ffd85a"))
		for h: CombatantNode in heroes:
			if h.is_dead:
				var rev_hp: int = h.revive_with_ratio(0.35)
				_spawn_floating_number(rev_hp, h.get_head_world_pos(), false, true, false)
				EventBus.damage_dealt.emit(h, rev_hp, false, true)
			else:
				var s_heal: int = maxi(16, int(ceil(float(h.max_hp) * 0.65)))
				h.current_hp = mini(h.max_hp, h.current_hp + s_heal)
				if h.hero_data != null:
					GameManager.set_hero_hp(h.hero_data, h.current_hp)
				_spawn_floating_number(s_heal, h.get_head_world_pos(), false, true, false)
				EventBus.damage_dealt.emit(h, s_heal, false, true)
			h.def_buff_turns = maxi(h.def_buff_turns, 3)
			h.refresh_status_visuals()
	elif hero_id == "lyra":
		var mp_restore: int = maxi(4, int(ceil(float(hero.max_mp) * 0.25)))
		hero.current_mp = mini(hero.max_mp, hero.current_mp + mp_restore)
		if hero.hero_data != null:
			GameManager.set_hero_mp(hero.hero_data, hero.current_mp)
		_spawn_floating_number(mp_restore, hero.get_head_world_pos(), false, true, false)
		if _hud != null:
			_hud.show_phase_banner("CONVERGÊNCIA ARCANA! (+%d MP)" % mp_restore, Color("#5ad8ff"))

	var dmg_mult: float = 2.9 if hero_id == "vael" else (2.65 if hero_id == "lyra" else (2.95 if hero_id == "kael" else (3.1 if hero_id == "wallace" else 2.2)))
	var base_stat: float = float(hero.get_magic()) if hero_id == "lyra" else (float(hero.get_attack()) if hero_id == "wallace" else maxf(float(hero.get_attack()), float(hero.get_magic())))
	for en: CombatantNode in enemies:
		if en.is_dead:
			continue
		if hero_id == "vael" and not en.is_broken and en.shields > 0:
			en.shields = maxi(0, en.shields - 3)
			if en.shields == 0:
				en.set_broken_state(true)
				en.atb = 0.0
				if en.is_boss and en.is_charging_ultimate:
					en.is_charging_ultimate = false
					en.set_charge_aura(false)
				EventBus.enemy_broken.emit(en)
				VFXController.play_effect(_arena, "break_shatter", en.get_center_world_pos(), en.get_center_world_pos(), 2, {
					"sfx_id": "break_shatter_aaa",
					"force_shadow": false,
					"duration": 0.42,
				})
		elif hero_id == "kael":
			en.def_debuff_turns = maxi(en.def_debuff_turns, 3)
			en.refresh_status_visuals()

		var mult_break: float = 2.0 if en.is_broken else 1.0
		var dmg: int = maxi(1, int((base_stat * dmg_mult) * mult_break * randf_range(0.95, 1.05)))
		en.current_hp = maxi(0, en.current_hp - dmg)
		_spawn_floating_number(dmg, en.get_head_world_pos(), true, false, en.is_broken)
		EventBus.damage_dealt.emit(en, dmg, true, false)
		en.play_hit_flash(accent_col)
		if en.current_hp <= 0:
			if is_instance_valid(hero):
				hero.on_enemy_killed()
			if BestiaryManager != null and en.enemy_data != null:
				BestiaryManager.record_defeat(en.enemy_data.id)
			if en.is_boss:
				await en.play_boss_collapse()
			else:
				await en.mark_dead()
		else:
			await _check_boss_phase2_trigger(en)

	if _visual_director != null:
		_visual_director.set_limit_break_mood(false, accent_col)
	if is_instance_valid(hero):
		if hero.is_berserker_active:
			hero.recalculate_berserker_state()
		else:
			hero.set_rim_aura(0.0)
	if is_instance_valid(_arena):
		var cam_anchor: Marker3D = _arena.get_node_or_null("BattleCameraAnchor") as Marker3D
		if _camera != null and cam_anchor != null:
			await _camera.transition_to_battle(cam_anchor.global_position, _arena.global_position + Vector3(0.0, 1.35 if _is_boss_battle else 0.85, 0.0), 36.0 if _is_boss_battle else 33.0, 0.40)
	if is_instance_valid(hero) and not hero.is_dead:
		hero.play_anim("idle")


func _perform_defend(hero: CombatantNode) -> void:
	hero.is_defending = true
	var mp_gain: int = maxi(2, int(round(float(hero.max_mp) * 0.10)))
	hero.current_mp = mini(hero.max_mp, hero.current_mp + mp_gain)
	GameManager.set_hero_mp(hero.hero_data, hero.current_mp)
	_spawn_floating_number(mp_gain, hero.get_head_world_pos(), false, true, false)
	await get_tree().create_timer(0.25).timeout


func _pick_enemy_attack(enemy: CombatantNode, telegraphed_only: int = -1) -> EnemyAttackData:
	if enemy == null or enemy.enemy_data == null or enemy.enemy_data.enemy_attacks.is_empty():
		return null
	var pool: Array[EnemyAttackData] = []
	for atk: EnemyAttackData in enemy.enemy_data.enemy_attacks:
		if atk == null:
			continue
		if atk.phase_requirement > 0 and atk.phase_requirement != enemy.boss_phase:
			continue
		if telegraphed_only == 1 and not atk.is_telegraphed:
			continue
		if telegraphed_only == 0 and atk.is_telegraphed:
			continue
		pool.append(atk)
	if pool.is_empty():
		for atk: EnemyAttackData in enemy.enemy_data.enemy_attacks:
			if atk != null and (atk.phase_requirement <= 0 or atk.phase_requirement == enemy.boss_phase):
				pool.append(atk)
	if pool.is_empty():
		for atk: EnemyAttackData in enemy.enemy_data.enemy_attacks:
			if atk != null:
				pool.append(atk)
	if pool.is_empty():
		return null
	var total_weight: float = 0.0
	for atk: EnemyAttackData in pool:
		total_weight += maxf(0.1, atk.weight)
	var roll: float = randf() * total_weight
	var acc: float = 0.0
	for atk: EnemyAttackData in pool:
		acc += maxf(0.1, atk.weight)
		if roll <= acc:
			return atk
	return pool[pool.size() - 1]


func _apply_attack_status_effect(atk: EnemyAttackData, attacker: CombatantNode, target: CombatantNode) -> void:
	if atk == null:
		return
	var eff: String = atk.status_effect
	if eff.is_empty() or eff == "NONE":
		return
	if eff == "REGEN" and attacker != null and not attacker.is_dead:
		attacker.status_regen_turns = maxi(attacker.status_regen_turns, 3)
		attacker.refresh_status_visuals()
		var heal_amt: int = maxi(2, int(round(float(attacker.max_hp) * 0.06)))
		attacker.current_hp = mini(attacker.max_hp, attacker.current_hp + heal_amt)
		_spawn_floating_number(heal_amt, attacker.get_head_world_pos(), false, true, false)
		return
	if target == null or target.is_dead:
		return
	match eff:
		"DEF_DOWN":
			target.def_debuff_turns = maxi(target.def_debuff_turns, 2)
			target.refresh_status_visuals()
		"MP_DRAIN":
			if target.current_mp > 0:
				target.current_mp = maxi(0, target.current_mp - 4)
				GameManager.set_hero_mp(target.hero_data, target.current_mp)
		"ATK_DOWN":
			if target.current_mp > 0:
				target.current_mp = maxi(0, target.current_mp - 2)
				GameManager.set_hero_mp(target.hero_data, target.current_mp)
		"POISON":
			target.status_poison_turns = maxi(target.status_poison_turns, 3)
			target.refresh_status_visuals()
			var dot_p: int = maxi(2, int(round(float(target.max_hp) * 0.04)))
			if target.current_hp > 1:
				dot_p = mini(dot_p, target.current_hp - 1)
				target.current_hp -= dot_p
				GameManager.set_hero_hp(target.hero_data, target.current_hp)
				target.recalculate_berserker_state()
				_spawn_floating_number(dot_p, target.get_head_world_pos() + Vector3(0.18, 0.12, 0.0), false, false, false)
		"BURN":
			target.status_burn_turns = maxi(target.status_burn_turns, 3)
			target.refresh_status_visuals()
			var dot_b: int = maxi(2, int(round(float(target.max_hp) * 0.04)))
			if target.current_hp > 1:
				dot_b = mini(dot_b, target.current_hp - 1)
				target.current_hp -= dot_b
				GameManager.set_hero_hp(target.hero_data, target.current_hp)
				target.recalculate_berserker_state()
				_spawn_floating_number(dot_b, target.get_head_world_pos() + Vector3(0.18, 0.12, 0.0), false, false, false)


func _perform_enemy_attack(enemy: CombatantNode) -> void:
	if _is_terro_battle and enemy != null and not enemy.is_dead:
		var mods: Array[int] = _get_enemy_modifiers(enemy)
		if mods.has(TerroTypes.EnemyModifier.REGENERATIVE) and enemy.current_hp < enemy.max_hp and not enemy.is_broken:
			var regen: int = maxi(2, int(round(float(enemy.max_hp) * 0.05)))
			enemy.current_hp = mini(enemy.max_hp, enemy.current_hp + regen)
			_spawn_floating_number(regen, enemy.get_head_world_pos(), false, true, false)

	_current_attacking_enemy = enemy
	if enemy.is_boss:
		await _perform_boss_turn(enemy)
		_current_attacking_enemy = null
		return

	if enemy.enemy_data != null and not enemy.enemy_data.enemy_attacks.is_empty():
		var atk: EnemyAttackData = _pick_enemy_attack(enemy, 0)
		if atk != null:
			if BestiaryManager != null:
				BestiaryManager.record_attack_seen(enemy.enemy_data.id, atk.id)
			if atk.target_scope == "SELF_BUFF":
				if _hud != null:
					_hud.show_phase_banner("%s: %s!" % [enemy.combatant_name.to_upper(), atk.nome], Color("#ffd478"))
				enemy.play_state("windup")
				await get_tree().create_timer(0.16).timeout
				enemy.play_state(atk.anim_state)
				var self_pts: Array[Vector3] = []
				self_pts.append(enemy.get_center_world_pos())
				await EnemyVFXLibrary.play_preset(_arena, atk.vfx_id, enemy.get_center_world_pos(), self_pts, _camera, atk.sfx_id, atk.power_multiplier)
				_apply_attack_status_effect(atk, enemy, null)
				enemy.play_state("idle")
				_current_attacking_enemy = null
				return

			var atk_targets: Array[CombatantNode] = []
			if atk.target_scope == "ALL_ALLIES":
				for h: CombatantNode in heroes:
					if not h.is_dead:
						atk_targets.append(h)
			else:
				var single_target: CombatantNode = _random_alive_hero()
				if single_target != null:
					atk_targets.append(single_target)

			if atk_targets.is_empty():
				_current_attacking_enemy = null
				return

			if _hud != null:
				_hud.show_phase_banner("%s: %s!" % [enemy.combatant_name.to_upper(), atk.nome], Color("#ffd478"))
			enemy.play_state("windup")
			await get_tree().create_timer(0.18).timeout
			enemy.play_state(atk.anim_state)

			var lunged: bool = false
			if atk.anim_state == "attack_phys" and atk.target_scope == "SINGLE_ALLY":
				await enemy.lunge_toward(atk_targets[0].global_position, 0.95)
				lunged = true

			var vfx_centers: Array[Vector3] = []
			for t: CombatantNode in atk_targets:
				vfx_centers.append(t.get_center_world_pos())
			await EnemyVFXLibrary.play_preset(_arena, atk.vfx_id, enemy.get_center_world_pos(), vfx_centers, _camera, atk.sfx_id, atk.power_multiplier)

			var use_phys: bool = (atk.element == EquipmentData.Element.PHYSICAL or atk.anim_state == "attack_phys")
			var base_stat: float = float(enemy.get_attack()) if use_phys else float(enemy.get_magic())
			var flash_col: Color = EnemyVFXLibrary.get_preset_meta(atk.vfx_id).get("color", Color(1.0, 0.30, 0.30))
			var hits: int = maxi(1, atk.hit_count)
			var per_hit_power: float = (base_stat * atk.power_multiplier) / float(hits)

			for h_target: CombatantNode in atk_targets:
				for hit_idx: int in range(hits):
					if h_target.is_dead:
						break
					await _apply_enemy_damage_to_hero(per_hit_power, h_target, flash_col)
				if not h_target.is_dead:
					_apply_attack_status_effect(atk, enemy, h_target)

			if lunged:
				await enemy.return_home()
			enemy.play_state("idle")
			_current_attacking_enemy = null
			return

	var eid: String = enemy.enemy_data.id if enemy.enemy_data != null else ""
	if eid == "mago_sombrio":
		var m_target: CombatantNode = _random_alive_hero()
		if m_target == null:
			_current_attacking_enemy = null
			return
		enemy.play_anim("cast")
		if randi() % 2 == 0:
			await SpellVFX.play_fire(_arena, enemy.get_center_world_pos(), m_target.get_center_world_pos())
		else:
			await SpellVFX.play_ice(_arena, m_target.get_center_world_pos())
		await _apply_enemy_damage_to_hero(float(enemy.get_magic()) * 1.15, m_target, Color(1.0, 0.45, 0.25))
		enemy.play_anim("idle")
		_current_attacking_enemy = null
		return

	if eid == "espectro_eter":
		enemy.play_anim("cast")
		var first_h: CombatantNode = _first_alive(heroes)
		if first_h != null:
			await SpellVFX.play_boss_plasma(_arena, enemy.get_center_world_pos(), first_h.get_center_world_pos())
		for h: CombatantNode in heroes:
			if h.is_dead:
				continue
			h.current_mp = maxi(0, h.current_mp - 5)
			GameManager.set_hero_mp(h.hero_data, h.current_mp)
			await _apply_enemy_damage_to_hero(float(enemy.get_magic()) * 0.78, h, Color(0.45, 0.88, 1.0))
		enemy.play_anim("idle")
		_current_attacking_enemy = null
		return

	var target: CombatantNode = _random_alive_hero()
	if target == null:
		_current_attacking_enemy = null
		return
	await enemy.play_telegraph_flash(0.25)
	enemy.play_anim("attack")
	await enemy.lunge_toward(target.global_position, 0.95)
	await _apply_enemy_damage_to_hero(float(enemy.get_attack()) * 1.15, target, Color(1.0, 0.25, 0.25))
	await enemy.return_home()
	enemy.play_anim("idle")
	_current_attacking_enemy = null


func _apply_enemy_damage_to_hero(raw_power: float, target: CombatantNode, flash_col: Color) -> void:
	var raw: float = raw_power - _hero_effective_defense(target) * 0.5
	var mult_def: float = 0.5 if target.is_defending else 1.0
	var dmg: int = maxi(1, int(raw * mult_def * randf_range(0.92, 1.08)))
	if _is_terro_battle and _current_attacking_enemy != null:
		var mods: Array[int] = _get_enemy_modifiers(_current_attacking_enemy)
		if mods.has(TerroTypes.EnemyModifier.FRENZIED):
			dmg = int(ceil(float(dmg) * 1.15))
		if mods.has(TerroTypes.EnemyModifier.VAMPIRIC) and not _current_attacking_enemy.is_dead:
			var leech: int = maxi(2, int(round(float(dmg) * 0.25)))
			_current_attacking_enemy.current_hp = mini(_current_attacking_enemy.max_hp, _current_attacking_enemy.current_hp + leech)
			_spawn_floating_number(leech, _current_attacking_enemy.get_head_world_pos(), false, true, false)
		if mods.has(TerroTypes.EnemyModifier.CURSED) and target.current_mp > 0:
			target.current_mp = maxi(0, target.current_mp - 2)
			GameManager.set_hero_mp(target.hero_data, target.current_mp)
	await _apply_final_hero_damage(target, dmg, flash_col, 25.0)


func _apply_final_hero_damage(target: CombatantNode, dmg: int, flash_col: Color, limit_gain: float = 25.0) -> void:
	if target == null or target.is_dead:
		return
	var remaining_dmg: int = dmg
	if target.fury_shield_hp > 0:
		var absorbed: int = mini(target.fury_shield_hp, remaining_dmg)
		target.fury_shield_hp -= absorbed
		remaining_dmg -= absorbed
		if remaining_dmg <= 0:
			AudioManager.play_sfx("hit_normal")
			_spawn_floating_text("ESCUDO! (%d)" % absorbed, target.get_head_world_pos(), Color("#ffd464"), 18)
			await target.play_hit_flash(Color(1.0, 0.82, 0.35))
			return

	if target.is_berserker_active and target.berserker_guts_available and target.current_hp > 1 and (target.current_hp - remaining_dmg) <= 0:
		target.berserker_guts_available = false
		target.current_hp = 1
		target.berserker_turns += 1
		if target.hero_data != null:
			GameManager.set_hero_hp(target.hero_data, 1)
		target.recalculate_berserker_state()
		AudioManager.play_sfx("boss_roar")
		if _camera != null:
			_camera.add_trauma(0.45)
		_spawn_floating_text("INDOMÁVEL! +100%", target.get_head_world_pos(), Color("#ff5038"), 24)
		if _hud != null:
			_hud.show_phase_banner("%s: DETERMINAÇÃO IMORTAL! (+100%% / +1 TURNO)" % target.combatant_name.to_upper(), Color("#ff5038"))
		EventBus.damage_dealt.emit(target, remaining_dmg, false, false)
		_add_limit_gauge(target, 35.0)
		await target.play_hit_flash(Color(1.0, 0.25, 0.15))
		return

	target.current_hp = maxi(0, target.current_hp - remaining_dmg)
	if target.hero_data != null:
		GameManager.set_hero_hp(target.hero_data, target.current_hp)
	target.recalculate_berserker_state()
	AudioManager.play_sfx("hit_normal")
	_spawn_floating_number(remaining_dmg, target.get_head_world_pos(), false, false, false)
	EventBus.damage_dealt.emit(target, remaining_dmg, false, false)
	if target.current_hp > 0:
		_add_limit_gauge(target, limit_gain)
	await target.play_hit_flash(flash_col)
	if target.current_hp <= 0:
		await target.mark_dead()


func _execute_boss_ultimate_impact(boss: CombatantNode, ult_atk: EnemyAttackData, done_flag: Array[bool]) -> void:
	if is_instance_valid(boss) and not boss.is_dead and is_instance_valid(_arena):
		if ult_atk != null:
			var ult_col: Color = EnemyVFXLibrary.get_preset_meta(ult_atk.vfx_id).get("color", Color(1.0, 0.28, 0.20))
			var use_phys_ult: bool = (ult_atk.element == EquipmentData.Element.PHYSICAL or ult_atk.anim_state == "attack_phys")
			var base_ult: float = float(boss.get_attack()) if use_phys_ult else float(boss.get_magic())
			var ult_hits: int = maxi(1, ult_atk.hit_count)
			for h: CombatantNode in heroes:
				if h.is_dead or not is_instance_valid(h):
					continue
				for hit_idx: int in range(ult_hits):
					if h.is_dead or not is_instance_valid(h):
						break
					var raw_aoe: float = (base_ult * ult_atk.power_multiplier) / float(ult_hits) - _hero_effective_defense(h) * 0.45
					var mult_def: float = 0.5 if h.is_defending else 1.0
					var dmg_aoe: int = maxi(8, int(raw_aoe * mult_def * randf_range(0.95, 1.05)))
					await _apply_final_hero_damage(h, dmg_aoe, ult_col, 30.0)
				if is_instance_valid(h) and not h.is_dead:
					_apply_attack_status_effect(ult_atk, boss, h)
		else:
			for h: CombatantNode in heroes:
				if h.is_dead or not is_instance_valid(h):
					continue
				var raw_aoe: float = float(boss.get_magic()) * 1.75 - _hero_effective_defense(h) * 0.45
				var mult_def: float = 0.5 if h.is_defending else 1.0
				var dmg_aoe: int = maxi(8, int(raw_aoe * mult_def * randf_range(0.95, 1.05)))
				await _apply_final_hero_damage(h, dmg_aoe, Color(1.0, 0.28, 0.20), 30.0)
	done_flag[0] = true


func _perform_boss_turn(boss: CombatantNode) -> void:
	if boss.is_charging_ultimate:
		boss.is_charging_ultimate = false
		boss.set_charge_aura(false)
		var ult_atk: EnemyAttackData = _pick_enemy_attack(boss, 1)
		var targets: Array[Vector3] = []
		for h: CombatantNode in heroes:
			if not h.is_dead:
				targets.append(h.get_center_world_pos())
		if ult_atk != null and BestiaryManager != null and boss.enemy_data != null:
			BestiaryManager.record_attack_seen(boss.enemy_data.id, ult_atk.id)

		var impact_done: Array[bool] = [false]
		var impact_cb: Callable = func() -> void:
			await _execute_boss_ultimate_impact(boss, ult_atk, impact_done)

		var seq_scene: PackedScene = load("res://scenes/battle/BossSkillSequencer.tscn") as PackedScene
		var seq: BossSkillSequencer = seq_scene.instantiate() as BossSkillSequencer if seq_scene != null else null
		if seq != null and is_instance_valid(_arena):
			_arena.add_child(seq)
			await seq.play_ultimate(_arena, boss, ult_atk, targets, _camera, _hud, impact_cb)
		else:
			await _execute_boss_ultimate_impact(boss, ult_atk, impact_done)

		var impact_guard: int = 0
		while not impact_done[0] and is_instance_valid(_arena) and impact_guard < 180:
			await get_tree().process_frame
			impact_guard += 1
		if is_instance_valid(boss) and not boss.is_dead:
			boss.play_state("idle")
		return

	_boss_turn_counter += 1
	var charge_interval: int = 2 if boss.boss_phase >= 2 else 3
	if _boss_turn_counter % charge_interval == 0:
		boss.is_charging_ultimate = true
		boss.play_state("windup")
		boss.set_charge_aura(true)
		AudioManager.play_sfx("boss_charge")
		var upcoming_ult: EnemyAttackData = _pick_enemy_attack(boss, 1)
		if upcoming_ult != null and _hud != null:
			var warn_txt: String = upcoming_ult.telegraph_banner if not upcoming_ult.telegraph_banner.is_empty() else ("%s ESTA CONCENTRANDO PODER!" % boss.combatant_name.to_upper())
			_hud.show_phase_banner(warn_txt, Color("#ffae42"))
		EventBus.boss_charging_started.emit(boss.combatant_name)
		await get_tree().create_timer(0.45).timeout
		return

	var norm_atk: EnemyAttackData = _pick_enemy_attack(boss, 0)
	if norm_atk != null:
		if BestiaryManager != null and boss.enemy_data != null:
			BestiaryManager.record_attack_seen(boss.enemy_data.id, norm_atk.id)
		if norm_atk.target_scope == "SELF_BUFF":
			if _hud != null:
				_hud.show_phase_banner("%s: %s!" % [boss.combatant_name.to_upper(), norm_atk.nome], Color("#ffd478"))
			boss.play_state("windup")
			await get_tree().create_timer(0.20).timeout
			boss.play_state(norm_atk.anim_state)
			var self_pts: Array[Vector3] = []
			self_pts.append(boss.get_center_world_pos())
			await EnemyVFXLibrary.play_preset(_arena, norm_atk.vfx_id, boss.get_center_world_pos(), self_pts, _camera, norm_atk.sfx_id, norm_atk.power_multiplier)
			_apply_attack_status_effect(norm_atk, boss, null)
			boss.play_state("idle")
			return

		var boss_targets: Array[CombatantNode] = []
		if norm_atk.target_scope == "ALL_ALLIES":
			for h: CombatantNode in heroes:
				if not h.is_dead:
					boss_targets.append(h)
		else:
			var single_h: CombatantNode = _random_alive_hero()
			if single_h != null:
				boss_targets.append(single_h)
		if boss_targets.is_empty():
			return

		if _hud != null:
			_hud.show_phase_banner("%s: %s!" % [boss.combatant_name.to_upper(), norm_atk.nome], Color("#ffd478"))
		boss.play_state("windup")
		await get_tree().create_timer(0.22).timeout
		boss.play_state(norm_atk.anim_state)

		var boss_lunged: bool = false
		if norm_atk.anim_state == "attack_phys" and norm_atk.target_scope == "SINGLE_ALLY":
			await boss.lunge_toward(boss_targets[0].global_position, 1.0)
			boss_lunged = true

		var vfx_pts: Array[Vector3] = []
		for t: CombatantNode in boss_targets:
			vfx_pts.append(t.get_center_world_pos())
		await EnemyVFXLibrary.play_preset(_arena, norm_atk.vfx_id, boss.get_center_world_pos() + Vector3(0.9, 0.2, 0.0), vfx_pts, _camera, norm_atk.sfx_id, norm_atk.power_multiplier)

		var use_phys: bool = (norm_atk.element == EquipmentData.Element.PHYSICAL or norm_atk.anim_state == "attack_phys")
		var base_stat: float = float(boss.get_attack()) if use_phys else float(boss.get_magic())
		var hit_col: Color = EnemyVFXLibrary.get_preset_meta(norm_atk.vfx_id).get("color", Color(1.0, 0.28, 0.28))
		var hits: int = maxi(1, norm_atk.hit_count)
		var per_hit_pwr: float = (base_stat * norm_atk.power_multiplier) / float(hits)

		for h: CombatantNode in boss_targets:
			for hit_idx: int in range(hits):
				if h.is_dead:
					break
				var raw_b: float = per_hit_pwr - _hero_effective_defense(h) * (0.5 if norm_atk.target_scope == "SINGLE_ALLY" else 0.4)
				var mult_def: float = 0.5 if h.is_defending else 1.0
				var dmg_b: int = maxi(4, int(raw_b * mult_def * randf_range(0.92, 1.08)))
				await _apply_final_hero_damage(h, dmg_b, hit_col, 25.0 if norm_atk.target_scope == "SINGLE_ALLY" else 20.0)
			if not h.is_dead:
				_apply_attack_status_effect(norm_atk, boss, h)

		if boss_lunged:
			await boss.return_home()
		boss.play_state("idle")
		return

	if _boss_turn_counter % 2 == 1:
		var target: CombatantNode = _random_alive_hero()
		if target == null:
			return
		await boss.play_telegraph_flash(0.25)
		boss.play_anim("attack")
		await boss.lunge_toward(target.global_position, 1.0)
		var raw: float = float(boss.get_attack()) * 1.25 - _hero_effective_defense(target) * 0.5
		var mult_def: float = 0.5 if target.is_defending else 1.0
		var dmg: int = maxi(4, int(raw * mult_def * randf_range(0.92, 1.08)))
		if _camera != null:
			_camera.add_trauma(0.35)
		await _apply_final_hero_damage(target, dmg, Color(1.0, 0.25, 0.25), 25.0)
		await boss.return_home()
		boss.play_anim("idle")
	else:
		boss.play_anim("attack")
		var first_h: CombatantNode = _first_alive(heroes)
		if first_h != null:
			await SpellVFX.play_boss_plasma(_arena, boss.get_center_world_pos() + Vector3(0.9, 0.2, 0.0), first_h.get_center_world_pos())
		for h: CombatantNode in heroes:
			if h.is_dead:
				continue
			var raw_p: float = float(boss.get_magic()) * 0.92 - _hero_effective_defense(h) * 0.4
			var mult_def: float = 0.5 if h.is_defending else 1.0
			var dmg_p: int = maxi(4, int(raw_p * mult_def * randf_range(0.92, 1.08)))
			await _apply_final_hero_damage(h, dmg_p, Color(0.45, 0.88, 1.0), 20.0)
		boss.play_anim("idle")


func _apply_damage_to_enemy(
	attacker: CombatantNode,
	enemy: CombatantNode,
	atk_or_mag: float,
	mult_skill: float,
	elem: EquipmentData.Element,
	ignore_def_ratio: float = 0.0,
	force_shield_break: bool = false
) -> int:
	var is_weak: bool = enemy.current_weaknesses().has(elem)
	if is_weak and BestiaryManager != null and enemy.enemy_data != null:
		BestiaryManager.record_weakness(enemy.enemy_data.id, int(elem))
	var mult_fraqueza: float = 1.4 if is_weak else 1.0
	var mult_break: float = 2.0 if enemy.is_broken else 1.0

	var stat_effective: float = atk_or_mag
	var shield_break_step: int = _shield_step()
	if _is_terro_battle:
		if elem == EquipmentData.Element.PHYSICAL:
			stat_effective *= float(_terro_blessings.get("atk_mult", 1.0))
		else:
			stat_effective *= float(_terro_blessings.get("mag_mult", 1.0))

	var eff_def: float = float(enemy.get_defense()) * clampf(1.0 - ignore_def_ratio, 0.0, 1.0)
	var raw_dmg: float = (stat_effective * mult_skill - eff_def * 0.5) * mult_fraqueza * mult_break * randf_range(0.92, 1.08)
	var is_crit: bool = (attacker != null and attacker.is_hero and randf() < attacker.get_crit_chance())
	if is_crit:
		raw_dmg *= 1.5
	var dmg: int = maxi(1, int(raw_dmg))
	enemy.current_hp = maxi(0, enemy.current_hp - dmg)

	var triggered_break: bool = false
	var interrupted_charge: bool = false
	if (is_weak or force_shield_break) and not enemy.is_broken and enemy.shields > 0:
		enemy.shields = maxi(0, enemy.shields - shield_break_step)
		SpellVFX.play_weakness_sparks(_arena, enemy.get_center_world_pos())
		if enemy.shields == 0:
			triggered_break = true
			enemy.set_broken_state(true)
			enemy.atb = 0.0
			if enemy.is_boss and enemy.is_charging_ultimate:
				interrupted_charge = true
				enemy.is_charging_ultimate = false
				enemy.set_charge_aura(false)
			_add_limit_gauge(attacker, 35.0)
			EventBus.enemy_broken.emit(enemy)
		else:
			AudioManager.play_sfx("hit_weakness")
	else:
		AudioManager.play_sfx("hit_weakness" if is_weak else "hit_normal")

	_spawn_floating_number(dmg, enemy.get_head_world_pos(), is_weak or is_crit, false, triggered_break)
	EventBus.damage_dealt.emit(enemy, dmg, is_weak, false)

	if interrupted_charge and _hud != null:
		_hud.show_phase_banner("ATAQUE INTERROMPIDO! BREAK!", Color("#ffdf5a"))
	elif triggered_break and _hud != null:
		_hud.show_phase_banner("BREAK!", Color("#5ad8ff"))

	if triggered_break:
		var brk_pos: Vector3 = enemy.get_center_world_pos()
		if _visual_director != null:
			_visual_director.pulse_break_flash()
		VFXController.play_effect(_arena, "break_shatter", brk_pos, brk_pos, 2, {
			"sfx_id": "break_shatter_aaa",
			"force_shadow": true,
			"duration": 0.48,
		})
		if _camera != null:
			_camera.trigger_action_focus(brk_pos, 1.15, 0.55)
			_camera.trigger_screen_shake(0.32, 0.28)
		await _trigger_break_hitstop()

	await enemy.play_hit_flash(Color(1.0, 0.85, 0.28) if is_weak else Color(1.0, 0.25, 0.25))
	if enemy.current_hp <= 0:
		if attacker != null and attacker.is_hero:
			attacker.on_enemy_killed()
		if BestiaryManager != null and enemy.enemy_data != null:
			BestiaryManager.record_defeat(enemy.enemy_data.id)
		if enemy.is_boss:
			await enemy.play_boss_collapse()
		else:
			await enemy.mark_dead()
	else:
		await _check_boss_phase2_trigger(enemy)
	return dmg


func _check_boss_phase2_trigger(enemy: CombatantNode) -> void:
	if not enemy.is_boss or enemy.enemy_data == null or enemy.boss_phase >= 2 or enemy.current_hp <= 0:
		return
	var threshold: int = int(float(enemy.max_hp) * enemy.enemy_data.phase2_hp_ratio)
	if enemy.current_hp <= threshold:
		enemy.enter_phase2()
		if BestiaryManager != null:
			BestiaryManager.record_phase2_seen(enemy.enemy_data.id)
		if enemy.enemy_data.phase2_heal_amount > 0:
			var p2h: int = enemy.enemy_data.phase2_heal_amount
			enemy.current_hp = mini(enemy.max_hp, enemy.current_hp + p2h)
			_spawn_floating_number(p2h, enemy.get_head_world_pos(), false, true, false)
			AudioManager.play_sfx("phoenix_cry")
		else:
			AudioManager.play_sfx("boss_roar")
		if _camera != null:
			_camera.add_trauma(0.75)
		if _hunt==null and _world != null and _world.has_method("set_boss_overload_lighting"):
			_world.call("set_boss_overload_lighting", true)
		if _hud != null:
			var b_txt: String = enemy.enemy_data.phase2_banner_text if not enemy.enemy_data.phase2_banner_text.is_empty() else "SOBRECARGA MAGITEK — FASE 2!"
			_hud.show_phase_banner(b_txt, Color("#ff4238"))
		EventBus.boss_phase_changed.emit(enemy.combatant_name, 2)
		await get_tree().create_timer(0.35).timeout


func _trigger_break_hitstop() -> void:
	AudioManager.play_sfx("shield_break")
	if _camera != null:
		_camera.add_trauma(0.55)
	_hitstop_watchdog_end_msec = Time.get_ticks_msec() + 140
	Engine.time_scale = 0.08
	await get_tree().create_timer(0.09, true, false, true).timeout
	_hitstop_watchdog_end_msec = 0
	Engine.time_scale = 1.0


func _add_limit_gauge(hero: CombatantNode, amount: float) -> void:
	var prev: float = hero.limit_gauge
	hero.limit_gauge = minf(100.0, hero.limit_gauge + amount)
	if prev < 100.0 and hero.limit_gauge >= 100.0:
		hero.set_limit_aura(true)
		EventBus.limit_ready.emit(hero)


func _spawn_floating_number(amount: int, world_pos: Vector3, is_weak: bool, is_heal: bool, is_break: bool) -> void:
	if _camera == null or _ui_layer == null:
		return
	var lbl: FloatingDamage = FLOATING_DMG_SCENE.instantiate() as FloatingDamage
	_ui_layer.add_child(lbl)
	var sp: Vector2 = _camera.unproject_position(world_pos)
	lbl.setup(amount, sp, is_weak, is_heal, is_break)


func _spawn_floating_text(msg: String, world_pos: Vector3, col: Color = Color("#ff5038"), font_sz: int = 22) -> void:
	if _camera == null or _ui_layer == null:
		return
	var lbl: FloatingDamage = FLOATING_DMG_SCENE.instantiate() as FloatingDamage
	_ui_layer.add_child(lbl)
	var sp: Vector2 = _camera.unproject_position(world_pos)
	lbl.setup_text(msg, sp, col, font_sz)


func _check_battle_end() -> void:
	if not _battle_active:
		return
	var any_enemy_alive: bool = _first_alive(enemies) != null
	var any_hero_alive: bool = _first_alive(heroes) != null

	if not any_enemy_alive:
		_handle_victory()
	elif not any_hero_alive:
		_handle_defeat()


func _handle_victory() -> void:
	_battle_active = false
	_waiting_for_player_input = false
	Engine.time_scale = 1.0
	for h: CombatantNode in heroes:
		h.set_limit_aura(false)
	if _hud != null:
		_hud.hide_command_menus()
	AudioManager.play_bgm("bgm_victory", 0.35, false)
	GameManager.set_state(GameManager.GameState.VICTORY)

	var total_exp: int = 0
	var total_gold: int = 0
	var drop_names: Array[String] = []
	var first_clear_arena: bool = false
	var arena_tid: String = str(_active_arena_tier.get("tier_id", ""))

	if _is_arena_battle and not _active_arena_tier.is_empty():
		first_clear_arena = GameManager.mark_arena_tier_cleared(arena_tid)
		total_exp = int(_active_arena_tier.get("first_exp", 250)) if first_clear_arena else int(_active_arena_tier.get("rematch_exp", 150))
		total_gold = int(_active_arena_tier.get("first_gold", 450)) if first_clear_arena else int(_active_arena_tier.get("rematch_gold", 250))
		if GameManager.claim_arena_reward(arena_tid):
			var r_item_id: String = str(_active_arena_tier.get("reward_item_id", ""))
			if not r_item_id.is_empty():
				var eq_rew: EquipmentData = GameManager.load_item_by_id(r_item_id)
				if eq_rew != null:
					GameManager.add_inventory_item(eq_rew)
					drop_names.append(eq_rew.nome)
			var r_spell_id: String = str(_active_arena_tier.get("reward_spell_id", ""))
			if not r_spell_id.is_empty():
				GameManager.unlock_spell_for_party(r_spell_id)
				var sp_rew: SpellData = GameManager.get_spell(r_spell_id)
				if sp_rew != null:
					drop_names.append("Magia: " + sp_rew.nome)
	else:
		for e: CombatantNode in enemies:
			if e.enemy_data != null:
				total_exp += e.enemy_data.exp_reward
				total_gold += e.enemy_data.gold_reward
				if e.is_boss and e.enemy_data.guaranteed_drop != null:
					GameManager.add_inventory_item(e.enemy_data.guaranteed_drop)
					drop_names.append(e.enemy_data.guaranteed_drop.nome)

	GameManager.party_exp += total_exp
	var gold_reward: int = total_gold if total_gold > 0 else randi_range(120, 220)
	GameManager.add_gold(gold_reward)

	var all_spells: Array[SpellData] = GameManager.get_all_spells()
	var levelup_lines: Array[String] = []
	var any_levelup: bool = false
	for i: int in range(heroes.size()):
		var hn: CombatantNode = heroes[i]
		var cd: CharacterData = hn.hero_data
		if cd == null:
			continue
		var grant_exp: int = total_exp if not hn.is_dead else maxi(1, int(float(total_exp) * 0.5))
		var res: Dictionary = cd.add_exp(grant_exp, all_spells)
		if bool(res["leveled_up"]):
			any_levelup = true
			GameManager.set_hero_hp(cd, cd.max_hp)
			GameManager.set_hero_mp(cd, cd.max_mp)
			EventBus.character_leveled_up.emit(cd.id, res)
			var gains: Dictionary = res["stat_gains"] as Dictionary
			var sp_arr: Array = res["unlocked_spells"] as Array
			var sp_txt: String = (" — Nova(s) Magia(s): %s!" % ", ".join(sp_arr)) if not sp_arr.is_empty() else ""
			levelup_lines.append("★ LEVEL UP! %s Nv. %d -> %d (+%d HP, +%d ATK, +%d MAG)%s" % [
				cd.nome, int(res["old_level"]), int(res["new_level"]),
				int(gains["hp"]), int(gains["atk"]), int(gains["mag"]), sp_txt
			])
	if any_levelup:
		AudioManager.play_sfx("level_up")

	if _is_boss_battle:
		if _world != null and _world.has_method("set_boss_overload_lighting"):
			_world.call("set_boss_overload_lighting", false)
		if _hunt != null:
			if _active_boss != null and _active_boss.enemy_data == _hunt:
				QuestManager.hunt_victory(_hunt.id)
		elif _is_arena_battle:
			EventBus.arena_match_won.emit(arena_tid, first_clear_arena)
		else:
			var boss_id: String = _active_boss.enemy_data.id if (_active_boss != null and _active_boss.enemy_data != null) else "colosso_magitek"
			GameManager.mark_boss_defeated(boss_id)

	var lv_block: String = ("\n" + "\n".join(levelup_lines)) if not levelup_lines.is_empty() else ""
	_waiting_victory_close = true
	if _is_arena_battle:
		var drop_line_a: String = ("\nRecompensa Exclusiva: ★ %s!" % ", ".join(drop_names)) if not drop_names.is_empty() else ""
		var unlock_line: String = "\nNovo Rank: %s (%d / 6)" % [GameManager.arena_rank_title, GameManager.get_arena_cleared_count()]
		EventBus.notification_requested.emit(
			"VITÓRIA NO COLISEU!",
			"%s derrotado!%s%s%s\nEXP: +%d  |  Ouro: +%d G (Total: %d G)\nPressione Close / Enter para retornar à Arena." % [
				str(_active_arena_tier.get("boss_name", "Campeão")), drop_line_a, unlock_line, lv_block, total_exp, gold_reward, GameManager.gold
			]
		)
	elif _is_boss_battle:
		var drop_line: String = ("\nItem Obtido: ★ %s!" % ", ".join(drop_names)) if not drop_names.is_empty() else ""
		var boss_disp: String = _active_boss.combatant_name if _active_boss != null else "Colosso Magitek MK-IV"
		var slay_line: String = "O Colosso Magitek MK-IV foi destruído!" if "Colosso Magitek" in boss_disp else ("%s foi derrotado!" % boss_disp)
		if _hunt!=null: slay_line=boss_disp+" caiu! Volte à Mestra Mara em Valenfort."
		EventBus.notification_requested.emit(
			"ALVO ABATIDO" if _hunt!=null else "VITÓRIA ÉPICA — CHEFE DERROTADO!",
			"%s%s%s\nEXP: +%d  |  Ouro: +%d G (Total: %d G)\nPressione Close / Enter para retornar." % [
				slay_line, drop_line, lv_block, total_exp, gold_reward, GameManager.gold
			]
		)
	else:
		EventBus.notification_requested.emit(
			"VITÓRIA!",
			"Ameaça eliminada!%s\nEXP: +%d  |  Ouro: +%d G (Total: %d G)\nPressione Close / Enter para retornar." % [
				lv_block, total_exp, gold_reward, GameManager.gold
			]
		)
	_await_victory_popup_close()


func _await_victory_popup_close() -> void:
	while GameManager.popup_open and is_inside_tree():
		await get_tree().process_frame
	if not _waiting_victory_close:
		return
	_waiting_victory_close = false
	await finish_battle_return(true)


func _handle_defeat() -> void:
	_battle_active = false
	_waiting_for_player_input = false
	_hitstop_watchdog_end_msec = 0
	Engine.time_scale = 1.0
	GameManager.set_state(GameManager.GameState.DEFEAT)
	if _hud != null:
		_hud.show_defeat_overlay(_is_arena_battle or _is_terro_battle or _hunt!=null, _hunt!=null)


func _on_retry_requested() -> void:
	GameManager.restore_party_full()
	_clear_combatants()
	var was_boss: bool = _is_boss_battle
	var was_arena: bool = _is_arena_battle
	var was_terro: bool = _is_terro_battle
	_battle_active = false
	if _hunt!=null:
		start_hunt(_hunt)
	elif was_terro and not _terro_retry_templates.is_empty():
		if _world != null and _world.has_method("set_boss_overload_lighting"):
			_world.call("set_boss_overload_lighting", false)
		var retry_list: Array[EnemyData] = []
		for tmpl: EnemyData in _terro_retry_templates:
			var cp: EnemyData = tmpl.duplicate(true) as EnemyData
			if tmpl.has_meta("terro_modifiers"):
				cp.set_meta("terro_modifiers", tmpl.get_meta("terro_modifiers"))
			retry_list.append(cp)
		start_terro_encounter(retry_list, _terro_context)
	elif was_arena and not _active_arena_tier.is_empty():
		if _world != null and _world.has_method("set_boss_overload_lighting"):
			_world.call("set_boss_overload_lighting", false)
		start_arena_match(_active_arena_tier)
	elif was_boss:
		if _world != null and _world.has_method("set_boss_overload_lighting"):
			_world.call("set_boss_overload_lighting", false)
		start_boss_battle()
	else:
		start_battle()


func _on_lobby_requested() -> void:
	GameManager.restore_party_full()
	_is_arena_battle = false
	_active_arena_tier = {}
	_reset_terro_state()
	if _world != null and _world.has_method("set_boss_overload_lighting"):
		_world.call("set_boss_overload_lighting", false)
	await finish_battle_return(false)


func finish_battle_return(victory: bool) -> void:
	_hunt=null
	_hitstop_watchdog_end_msec = 0
	Engine.time_scale = 1.0
	_reset_terro_state()
	if _hud != null:
		_hud.end_battle_ui()
	_clear_combatants()
	if _visual_director != null:
		_visual_director.exit_battle()
	if _player != null:
		_player.visible = true
		_player.reset_step_counter()
	if _camera != null:
		await _camera.return_to_exploration(0.55)
	AudioManager.restore_area_bgm(0.8)
	GameManager.set_state(GameManager.GameState.EXPLORATION)
	EventBus.battle_finished.emit(victory)


func _first_alive(list: Array[CombatantNode]) -> CombatantNode:
	for c: CombatantNode in list:
		if not c.is_dead:
			return c
	return null


func _random_alive_hero() -> CombatantNode:
	var taunters: Array[CombatantNode] = []
	var alive: Array[CombatantNode] = []
	for h: CombatantNode in heroes:
		if not h.is_dead:
			alive.append(h)
			if h.taunt_turns > 0:
				taunters.append(h)
	if not taunters.is_empty():
		return taunters[randi() % taunters.size()]
	if alive.is_empty():
		return null
	return alive[randi() % alive.size()]

func _shield_step() -> int:
	return 1 + int(_terro_blessings.get("extra_shield_break", 0)) if _is_terro_battle else 1
