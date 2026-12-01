extends Node

enum Status { AVAILABLE, ACTIVE, READY_TO_TURN_IN, COMPLETED }

const QUEST_ORDER: Array[String] = [
	"q_main_ruins",
	"q_side_forja",
	"q_side_chests",
	"q_side_colosseum",
]

var quests: Dictionary = {}


func _ready() -> void:
	reset_for_new_game()
	EventBus.puzzle_solved.connect(_on_puzzle_solved)
	EventBus.boss_defeated.connect(_on_boss_defeated)
	EventBus.chest_opened.connect(_on_chest_opened)
	EventBus.item_bought.connect(_on_item_or_equip)
	EventBus.equipment_changed.connect(_on_item_or_equip)
	EventBus.battle_finished.connect(_on_battle_finished)
	EventBus.arena_match_won.connect(_on_arena_match_won)


func reset_for_new_game() -> void:
	quests = {
		"q_main_ruins": {
			"id": "q_main_ruins",
			"title": "Sombras sob Valenfort",
			"category": "Principal",
			"giver": "Erudito Orin",
			"giver_key": "orin",
			"location": "Biblioteca de Valenfort -> Ruínas Magitek",
			"description": "Energia antiga desperta sob as Ruínas Magitek ao norte. Converse com o Erudito Orin na Biblioteca, decifre o selo das 3 alavancas e detenha o Colosso Magitek MK-IV.",
			"status": Status.ACTIVE,
			"step": 0,
			"flags": {"talked_orin": false, "puzzle_done": false, "boss_done": false},
			"reward_gold": 600,
			"reward_exp": 350,
			"reward_item_id": "amuleto_erudito",
			"reward_text": "+600 G, +350 EXP, Amuleto do Erudito",
		},
		"q_side_forja": {
			"id": "q_side_forja",
			"title": "Aço de Mestre",
			"category": "Secundária",
			"giver": "Ferreiro Borin",
			"giver_key": "borin",
			"location": "Forja de Valenfort -> Estrada do Crepúsculo",
			"description": "Borin quer testar suas lâminas em combate real. Adquira ou equipe um equipamento e vença uma batalha na Estrada do Crepúsculo antes de retornar à Forja.",
			"status": Status.AVAILABLE,
			"step": 0,
			"flags": {"gear_ready": false, "road_win": false},
			"reward_gold": 300,
			"reward_exp": 180,
			"reward_item_id": "",
			"reward_text": "+300 G, +180 EXP",
		},
		"q_side_chests": {
			"id": "q_side_chests",
			"title": "Relíquias de Valenfort",
			"category": "Secundária",
			"giver": "Mercador Alden",
			"giver_key": "alden",
			"location": "Praça de Valenfort & Arredores",
			"description": "Antigos baús de suprimentos ficaram espalhados pela vila, interiores e estradas. Encontre e abra ao menos 3 baús do tesouro e avise Alden.",
			"status": Status.AVAILABLE,
			"step": 0,
			"flags": {"chests": 0},
			"reward_gold": 350,
			"reward_exp": 200,
			"reward_item_id": "",
			"reward_text": "+350 G, +200 EXP",
		},
		"q_side_colosseum": {
			"id": "q_side_colosseum",
			"title": "Glória na Arena",
			"category": "Secundária",
			"giver": "Mestre da Arena",
			"giver_key": "arena_master",
			"location": "Coliseu dos Campeões",
			"description": "Prove o valor de toda a party nos combates progressivos do Coliseu até derrotar todos os 6 Campeões da Arena.",
			"status": Status.AVAILABLE,
			"step": 0,
			"flags": {"cleared": 0},
			"reward_gold": 1200,
			"reward_exp": 600,
			"reward_item_id": "",
			"reward_text": "+1200 G, +600 EXP",
		},
	}
	EventBus.quest_updated.emit("q_main_ruins")


func get_quest(qid: String) -> Dictionary:
	return quests.get(qid, {}) as Dictionary


func get_status(qid: String) -> Status:
	if not quests.has(qid):
		return Status.AVAILABLE
	return int((quests[qid] as Dictionary).get("status", Status.AVAILABLE)) as Status


func get_current_objective(qid: String) -> String:
	if not quests.has(qid):
		return ""
	var q: Dictionary = quests[qid] as Dictionary
	var st: Status = int(q.get("status", Status.AVAILABLE)) as Status
	var flags: Dictionary = q.get("flags", {}) as Dictionary

	match qid:
		"q_main_ruins":
			if st == Status.COMPLETED:
				return "Missão concluída! Ruínas pacificadas."
			if st == Status.READY_TO_TURN_IN:
				return "Retorne ao Erudito Orin na Biblioteca."
			if not bool(flags.get("talked_orin", false)):
				return "Fale com o Erudito Orin na Biblioteca."
			if not bool(flags.get("puzzle_done", false)):
				return "Resolva o selo das 3 alavancas nas Ruínas."
			return "Derrote o Colosso Magitek MK-IV nas Ruínas."
		"q_side_forja":
			if st == Status.AVAILABLE:
				return "Converse com Ferreiro Borin na Forja."
			if st == Status.COMPLETED:
				return "Missão concluída!"
			if st == Status.READY_TO_TURN_IN:
				return "Retorne ao Ferreiro Borin na Forja."
			if not bool(flags.get("gear_ready", false)):
				return "Compre ou equipe um item novo (Forja / [I])."
			return "Vença 1 batalha na Estrada do Crepúsculo."
		"q_side_chests":
			var cnt: int = mini(3, maxi(GameManager.opened_chests.size(), int(flags.get("chests", 0))))
			if st == Status.AVAILABLE:
				return "Converse com Mercador Alden na Praça."
			if st == Status.COMPLETED:
				return "Missão concluída!"
			if st == Status.READY_TO_TURN_IN:
				return "Relate a descoberta ao Mercador Alden."
			return "Abra 3 baús do tesouro (%d/3)." % cnt
		"q_side_colosseum":
			var clr: int = maxi(GameManager.get_arena_cleared_count(), int(flags.get("cleared", 0)))
			if st == Status.AVAILABLE:
				return "Fale com o Mestre da Arena no Coliseu."
			if st == Status.COMPLETED:
				return "Campeão Supremo consagrado! (6/6)"
			if st == Status.READY_TO_TURN_IN:
				return "Fale com o Mestre da Arena pela recompensa."
			if clr < 1:
				return "Vença o primeiro desafio do Coliseu (%d/1)." % clr
			return "Conquiste todos os 6 títulos da Arena (%d/6)." % clr
	return ""


func get_npc_marker_type(npc_key: String) -> String:
	var has_available: bool = false
	for qid: String in QUEST_ORDER:
		var q: Dictionary = quests[qid] as Dictionary
		if str(q.get("giver_key", "")) != npc_key:
			continue
		var st: Status = int(q.get("status", Status.AVAILABLE)) as Status
		if st == Status.READY_TO_TURN_IN:
			return "?"
		if st == Status.AVAILABLE:
			has_available = true
	return "!" if has_available else ""


func get_active_summary() -> Dictionary:
	for qid: String in QUEST_ORDER:
		var q: Dictionary = quests[qid] as Dictionary
		var st: Status = int(q.get("status", Status.AVAILABLE)) as Status
		if st == Status.READY_TO_TURN_IN or st == Status.ACTIVE:
			return {
				"id": qid,
				"title": str(q.get("title", "")),
				"category": str(q.get("category", "")),
				"status": st,
				"objective": get_current_objective(qid),
			}
	return {}


func accept_quest(qid: String) -> void:
	if not quests.has(qid):
		return
	var q: Dictionary = quests[qid] as Dictionary
	if int(q["status"]) != Status.AVAILABLE:
		return
	q["status"] = Status.ACTIVE
	sync_with_world_state(false)
	EventBus.quest_updated.emit(qid)
	_toast("Nova Missão: %s" % str(q["title"]))


func notify_talked_npc(npc_key: String) -> void:
	if npc_key == "orin" and quests.has("q_main_ruins"):
		var q: Dictionary = quests["q_main_ruins"] as Dictionary
		var flags: Dictionary = q["flags"] as Dictionary
		if not bool(flags.get("talked_orin", false)):
			flags["talked_orin"] = true
			sync_with_world_state(true)
			EventBus.quest_updated.emit("q_main_ruins")


func complete_quest(qid: String) -> Dictionary:
	if not quests.has(qid):
		return {}
	var q: Dictionary = quests[qid] as Dictionary
	if int(q["status"]) != Status.READY_TO_TURN_IN:
		return {}

	q["status"] = Status.COMPLETED
	var r_gold: int = int(q.get("reward_gold", 0))
	var r_exp: int = int(q.get("reward_exp", 0))
	var r_item_id: String = str(q.get("reward_item_id", ""))

	if r_gold > 0:
		GameManager.add_gold(r_gold)
	if r_exp > 0:
		GameManager.party_exp += r_exp
		var all_spells: Array[SpellData] = GameManager.get_all_spells()
		for c: CharacterData in GameManager.party:
			var lv_res: Dictionary = c.add_exp(r_exp, all_spells)
			if bool(lv_res.get("leveled_up", false)):
				GameManager.set_hero_hp(c, c.max_hp)
				GameManager.set_hero_mp(c, c.max_mp)
				EventBus.character_leveled_up.emit(c.id, lv_res)
	if not r_item_id.is_empty():
		var item: EquipmentData = GameManager.load_item_by_id(r_item_id)
		if item != null:
			GameManager.add_inventory_item(item)

	AudioManager.play_sfx("quest_complete")
	EventBus.quest_completed.emit(qid)
	EventBus.quest_updated.emit(qid)
	_toast("Missão Concluída: %s (%s)" % [str(q["title"]), str(q["reward_text"])])
	return {
		"title": str(q["title"]),
		"gold": r_gold,
		"exp": r_exp,
		"item_id": r_item_id,
		"reward_text": str(q["reward_text"]),
	}


func sync_with_world_state(emit_toast: bool = true) -> void:
	if quests.has("q_main_ruins"):
		var qm: Dictionary = quests["q_main_ruins"] as Dictionary
		if int(qm["status"]) != Status.COMPLETED:
			var fm: Dictionary = qm["flags"] as Dictionary
			if GameManager.is_puzzle_solved("ruins_lever_seal"):
				fm["talked_orin"] = true
				fm["puzzle_done"] = true
			if GameManager.is_boss_defeated("colosso_magitek"):
				fm["talked_orin"] = true
				fm["puzzle_done"] = true
				fm["boss_done"] = true
				if int(qm["status"]) != Status.READY_TO_TURN_IN:
					qm["status"] = Status.READY_TO_TURN_IN
					EventBus.quest_updated.emit("q_main_ruins")
					if emit_toast:
						_toast("Atualização: Retorne ao Erudito Orin!")

	if quests.has("q_side_chests"):
		var qc: Dictionary = quests["q_side_chests"] as Dictionary
		var fc: Dictionary = qc["flags"] as Dictionary
		fc["chests"] = GameManager.opened_chests.size()
		if int(qc["status"]) == Status.ACTIVE and int(fc["chests"]) >= 3:
			qc["status"] = Status.READY_TO_TURN_IN
			EventBus.quest_updated.emit("q_side_chests")
			if emit_toast:
				_toast("Relíquias de Valenfort: Retorne a Alden!")

	if quests.has("q_side_colosseum"):
		var qa: Dictionary = quests["q_side_colosseum"] as Dictionary
		var fa: Dictionary = qa["flags"] as Dictionary
		var clr: int = GameManager.get_arena_cleared_count()
		fa["cleared"] = clr
		if int(qa["status"]) == Status.ACTIVE and clr >= 6:
			qa["status"] = Status.READY_TO_TURN_IN
			EventBus.quest_updated.emit("q_side_colosseum")
			if emit_toast:
				_toast("Glória na Arena: Retorne ao Mestre!")

	if quests.has("q_side_forja"):
		var qf: Dictionary = quests["q_side_forja"] as Dictionary
		var ff: Dictionary = qf["flags"] as Dictionary
		if int(qf["status"]) == Status.ACTIVE and bool(ff.get("gear_ready", false)) and bool(ff.get("road_win", false)):
			qf["status"] = Status.READY_TO_TURN_IN
			EventBus.quest_updated.emit("q_side_forja")
			if emit_toast:
				_toast("Aço de Mestre: Retorne ao Ferreiro Borin!")


func _on_puzzle_solved(puzzle_id: String) -> void:
	if puzzle_id == "ruins_lever_seal":
		sync_with_world_state(true)
		EventBus.quest_updated.emit("q_main_ruins")


func _on_boss_defeated(boss_id: String) -> void:
	if boss_id == "colosso_magitek":
		sync_with_world_state(true)


func _on_chest_opened(_chest_id: String) -> void:
	sync_with_world_state(true)
	EventBus.quest_updated.emit("q_side_chests")


func _on_item_or_equip(_arg: String) -> void:
	if quests.has("q_side_forja"):
		var qf: Dictionary = quests["q_side_forja"] as Dictionary
		var ff: Dictionary = qf["flags"] as Dictionary
		if not bool(ff.get("gear_ready", false)):
			ff["gear_ready"] = true
			sync_with_world_state(true)
			EventBus.quest_updated.emit("q_side_forja")


func _on_battle_finished(victory: bool) -> void:
	if not victory:
		return
	if quests.has("q_side_forja") and GameManager.current_region_id == "outskirts_road":
		var qf: Dictionary = quests["q_side_forja"] as Dictionary
		var ff: Dictionary = qf["flags"] as Dictionary
		if not bool(ff.get("road_win", false)):
			ff["road_win"] = true
			sync_with_world_state(true)
			EventBus.quest_updated.emit("q_side_forja")


func _on_arena_match_won(_tier_id: String, _first_clear: bool) -> void:
	sync_with_world_state(true)
	EventBus.quest_updated.emit("q_side_colosseum")


func _toast(msg: String) -> void:
	if SceneTransition != null and SceneTransition.has_method("show_quest_toast"):
		SceneTransition.call("show_quest_toast", msg)


func serialize() -> Dictionary:
	var out: Dictionary = {}
	for qid: String in QUEST_ORDER:
		if quests.has(qid):
			var q: Dictionary = quests[qid] as Dictionary
			out[qid] = {
				"status": int(q.get("status", Status.AVAILABLE)),
				"step": int(q.get("step", 0)),
				"flags": (q.get("flags", {}) as Dictionary).duplicate(true),
			}
	return out


func deserialize(data: Dictionary) -> void:
	reset_for_new_game()
	if data.is_empty():
		sync_with_world_state(false)
		return
	for qid: String in QUEST_ORDER:
		if data.has(qid) and quests.has(qid) and data[qid] is Dictionary:
			var saved: Dictionary = data[qid] as Dictionary
			var target: Dictionary = quests[qid] as Dictionary
			target["status"] = int(saved.get("status", target["status"]))
			target["step"] = int(saved.get("step", target["step"]))
			if saved.get("flags") is Dictionary:
				target["flags"] = (saved["flags"] as Dictionary).duplicate(true)
	sync_with_world_state(false)
	EventBus.quest_updated.emit("q_main_ruins")
