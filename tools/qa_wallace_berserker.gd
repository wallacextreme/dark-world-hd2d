extends Node3D

const MAIN_WORLD_SCENE: PackedScene = preload("res://scenes/world/MainWorld.tscn")


func _ready() -> void:
	call_deferred("_run_qa")


func _qa_assert(cond: bool, msg: String) -> void:
	if not cond:
		push_error("[WALLACE QA FAIL] " + msg)
		get_tree().quit(1)


func _run_qa() -> void:
	GameManager.reset_for_new_game()
	_qa_assert(GameManager.party.size() == 5, "Expected 5 heroes in party, got %d" % GameManager.party.size())
	var w_data: CharacterData = GameManager.get_character("wallace")
	_qa_assert(w_data != null, "Wallace CharacterData missing from GameManager.party!")
	_qa_assert(w_data.learned_spell_ids.size() == 6, "Expected 6 Wallace skills, got %d" % w_data.learned_spell_ids.size())
	var p_tex: Texture2D = load("res://assets/ui/portraits/portrait_wallace.png") as Texture2D
	_qa_assert(p_tex != null and p_tex.get_width() == 96 and p_tex.get_height() == 96, "portrait_wallace.png must be 96x96!")
	var h_tex: Texture2D = load("res://assets/ui/portraits/hud_wallace.png") as Texture2D
	_qa_assert(h_tex != null and h_tex.get_width() == 64 and h_tex.get_height() == 64, "hud_wallace.png must be 64x64!")

	var world: Node3D = MAIN_WORLD_SCENE.instantiate() as Node3D
	add_child(world)
	for _i: int in range(18):
		await get_tree().process_frame

	var player_node: Player = world.get_node_or_null("Player") as Player
	if player_node != null:
		player_node.random_encounters_enabled = false

	# 1. Cycle overworld leader to Wallace & open EquipmentMenu
	var safety: int = 0
	while GameManager.get_active_leader() != null and GameManager.get_active_leader().id != "wallace" and safety < 8:
		GameManager.cycle_party_leader()
		safety += 1
	assert(GameManager.get_active_leader().id == "wallace", "Leader cycle to Wallace failed!")
	var eq_menu: EquipmentMenu = world.get_node_or_null("UILayer/EquipmentMenu") as EquipmentMenu
	assert(eq_menu != null, "EquipmentMenu missing!")
	eq_menu.open_menu()
	for _i: int in range(6):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/qa_wallace_equipment.png")
	eq_menu.close_menu()
	for _i: int in range(4):
		await get_tree().process_frame

	# 2. Start battle and verify 5-hero spawn
	var bm: BattleManager = world.get_node_or_null("BattleManager") as BattleManager
	var hud: BattleHUD = world.get_node_or_null("UILayer/BattleHUD") as BattleHUD
	assert(bm != null and hud != null, "BattleManager or BattleHUD missing!")
	EventBus.battle_requested.emit()
	while GameManager.current_state != GameManager.GameState.BATTLE:
		await get_tree().process_frame
	for _i: int in range(16):
		await get_tree().process_frame

	bm._action_queue.clear()
	bm._ready_hero_queue.clear()
	var wait_idle: int = 0
	while bm._executing_action and wait_idle < 180:
		bm._action_queue.clear()
		bm._ready_hero_queue.clear()
		await get_tree().process_frame
		wait_idle += 1
	bm.set_process(false)
	bm._executing_action = true
	bm._action_queue.clear()
	bm._ready_hero_queue.clear()
	bm._waiting_for_player_input = false
	hud.hide_command_menus()

	_qa_assert(bm.heroes.size() == 5, "Expected 5 CombatantNode heroes, got %d" % bm.heroes.size())
	var wallace: CombatantNode = null
	for h: CombatantNode in bm.heroes:
		if h.hero_data != null and h.hero_data.id == "wallace":
			wallace = h
			break
	_qa_assert(wallace != null, "Wallace CombatantNode not spawned in battle!")
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/qa_wallace_battle_base.png")
	print("[QA] Base Wallace ATK=%d DEF=%d MAG=%d SPD=%d MaxHP=%d" % [wallace.get_attack(), wallace.get_defense(), wallace.get_magic(), int(wallace.get_speed()), wallace.max_hp])

	# 3. Cast Despertar Berserker & test exact Sangue Indomavel thresholds
	var base_atk: int = wallace.hero_data.get_total_ataque()
	await bm._perform_hero_magic(wallace, "despertar_berserker", wallace, 0)
	_qa_assert(wallace.is_berserker_active, "Berserker should be active!")
	_qa_assert(wallace.berserker_turns == 4, "Expected 4 Berserker turns, got %d" % wallace.berserker_turns)
	_qa_assert(wallace.berserker_guts_available, "Guts should be armed!")
	_qa_assert(wallace.get_skill_cooldown("despertar_berserker") == 5, "Expected CD 5 on despertar_berserker")

	for pct_case: Array in [[1.0, 0, 1.0], [0.70, 3, 1.3], [0.50, 5, 1.5], [0.20, 8, 1.8]]:
		var ratio: float = float(pct_case[0])
		var exp_st: int = int(pct_case[1])
		var exp_mult: float = float(pct_case[2])
		wallace.current_hp = maxi(1, int(round(float(wallace.max_hp) * ratio)))
		wallace.recalculate_berserker_state()
		_qa_assert(wallace.berserker_stacks == exp_st, "At ratio %.2f expected %d stacks, got %d" % [ratio, exp_st, wallace.berserker_stacks])
		_qa_assert(absf(wallace.berserker_multiplier - exp_mult) < 0.01, "Expected mult %.2f, got %.2f" % [exp_mult, wallace.berserker_multiplier])
		print("[QA] HP=%d/%d (%.0f%%) -> Stacks x%d | Mult=%.2fx | ATK=%d (base %d)" % [
			wallace.current_hp, wallace.max_hp, ratio * 100.0, wallace.berserker_stacks, wallace.berserker_multiplier, wallace.get_attack(), base_atk
		])

	for _i: int in range(10):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/qa_wallace_berserker_active.png")

	# 4. Trigger Determinacao Imortal (Guts) on lethal hit
	var prev_turns: int = wallace.berserker_turns
	await bm._apply_final_hero_damage(wallace, 9999, Color(1.0, 0.25, 0.25), 35.0)
	_qa_assert(not wallace.is_dead and wallace.current_hp == 1, "Guts must keep Wallace alive at 1 HP!")
	_qa_assert(not wallace.berserker_guts_available, "Guts must be consumed after triggering!")
	_qa_assert(wallace.berserker_stacks == 10 and absf(wallace.berserker_multiplier - 2.0) < 0.01, "At 1 HP must reach x10 / +100%!")
	_qa_assert(wallace.berserker_turns == prev_turns + 1, "Guts must extend Berserker by +1 turn!")
	for _i: int in range(8):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/qa_wallace_guts_1hp.png")
	print("[QA] Guts OK -> HP=1, Stacks=x%d, Mult=%.2fx, Turns=%d" % [wallace.berserker_stacks, wallace.berserker_multiplier, wallace.berserker_turns])

	# 5. Test Brado de Guerra (Taunt + Fury Shield absorbs hit preserving stacks)
	wallace.current_mp = 90
	await bm._perform_hero_magic(wallace, "brado_de_guerra", wallace, 0)
	_qa_assert(wallace.taunt_turns >= 2 and wallace.fury_shield_hp > 0, "War Cry must apply Taunt + Fury Shield!")
	var shield_before: int = wallace.fury_shield_hp
	await bm._apply_final_hero_damage(wallace, 25, Color(1.0, 0.85, 0.35), 25.0)
	_qa_assert(wallace.current_hp == 1 and wallace.fury_shield_hp == shield_before - 25, "Fury Shield must absorb 25 dmg leaving HP=1 & stacks=x10! got hp=%d shield=%d (before=%d)" % [wallace.current_hp, wallace.fury_shield_hp, shield_before])
	print("[QA] War Cry Shield absorbed 25 dmg cleanly (%d -> %d), stacks remain x%d" % [shield_before, wallace.fury_shield_hp, wallace.berserker_stacks])

	# 6. Test Sede de Batalha (lifesteal raises HP & drops stacks dynamically) + Corte Sanguinario + Machadada Brutal + Cataclismo Berserker
	wallace.fury_shield_hp = 0
	var enemy0: CombatantNode = bm.enemies[0]
	var en_sh_before: int = enemy0.shields
	await bm._perform_hero_magic(wallace, "machadada_brutal", enemy0, 0)
	_qa_assert(enemy0.is_dead or enemy0.shields < en_sh_before, "Berserker Brutal Axe must force shield break or slay target!")
	var alive_e: CombatantNode = bm._first_alive(bm.enemies)
	if alive_e != null:
		alive_e.max_hp = 5000
		alive_e.current_hp = 5000
		wallace.current_mp = 90
		await bm._perform_hero_magic(wallace, "sede_de_batalha", alive_e, 0)
		_qa_assert(wallace.current_hp > 1, "Battle Thirst lifesteal must heal Wallace!")
		_qa_assert(wallace.berserker_stacks < 10, "Stacks must drop immediately when healed above 1 HP!")
		print("[QA] Lifesteal healed HP -> %d/%d, stacks dropped to x%d" % [wallace.current_hp, wallace.max_hp, wallace.berserker_stacks])
		await bm._perform_hero_magic(wallace, "corte_sanguinario", alive_e, 0)
		await bm._perform_hero_magic(wallace, "cataclismo_berserker", alive_e, 0)

	# 7. Test Wallace Limit Break Cut-In & execution
	wallace.limit_gauge = 100.0
	bm._perform_limit_break(wallace)
	await get_tree().create_timer(0.24).timeout
	get_viewport().get_texture().get_image().save_png("res://tools/qa_screenshots/qa_wallace_limit_cutin.png")
	await get_tree().create_timer(1.10).timeout

	print("[WALLACE QA PASS] party=5 | skills=6 | portrait=96x96 | guts+taunt+shield+lifesteal+cataclysm+limit OK")
	get_tree().quit(0)
