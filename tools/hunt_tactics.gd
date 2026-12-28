extends Node

func _ready() -> void:
	call_deferred("run")

const STYLES:=["basico","elemental","berserker","defesa","trofeus","risco"]
var moves:Dictionary={}

func choose(bm:BattleManager, mode:int) -> void:
	var actor:=bm._pending_hero
	var boss:=bm.enemies[0]
	var target:=boss
	var action:="attack"
	var skill:=""
	var available:Dictionary={}
	for s in GameManager.get_hero_spells(actor.hero_data):
		if actor.current_mp<s.mp_cost or actor.get_skill_cooldown(s.id)>0: continue
		if s.requires_berserker and not actor.is_berserker_active: continue
		if s.hp_cost_ratio>0 and actor.current_hp<=actor.max_hp*(s.hp_cost_ratio+.25): continue
		available[s.id]=s
	var hurt:=actor
	var fallen:CombatantNode=null
	for h in bm.heroes:
		if h.is_dead: fallen=h
		elif h.current_hp*hurt.max_hp<hurt.current_hp*h.max_hp: hurt=h
	var guard:=mode in [3,5]
	var rage:=mode in [2,4]
	actor.selected_boost=mini(3,actor.boost_points)
	if mode!=0:
		if actor.limit_gauge>=100.:
			action="limit"
			skill="limit_break"
			target=actor
		elif guard and fallen!=null and available.has("ressurreicao"):
			skill="ressurreicao"
			target=fallen
		elif guard and hurt.current_hp<.72*hurt.max_hp and available.has("cure"):
			skill="cura_total" if available.has("cura_total") else "cure"
			target=hurt
		elif guard and available.has("escudo_runico") and actor.def_buff_turns==0 and boss.current_hp>boss.max_hp*.33:
			skill="escudo_runico"
			target=actor
		elif guard and available.has("brado_de_guerra") and actor.taunt_turns==0 and not moves.has("brado_de_guerra"):
			skill="brado_de_guerra"
			target=actor
		elif guard and boss.is_charging_ultimate and boss.shields>2:
			action="defend"
			target=actor
		elif rage and available.has("despertar_berserker") and not actor.is_berserker_active:
			skill="despertar_berserker"
			target=actor
		elif rage and available.has("cataclismo_berserker"):
			skill="cataclismo_berserker"
		elif rage and available.has("quebra_armadura") and boss.def_debuff_turns<=0:
			skill="quebra_armadura"
		elif guard and available.has("sede_de_batalha") and actor.current_hp<actor.max_hp*.85:
			skill="sede_de_batalha"
		else:
			var best:=0.
			for id in available:
				var spell:SpellData=available[id]
				if spell.category!=SpellData.Category.DAMAGE or spell.special_effect in ["berserker_transform","war_cry_taunt"]: continue
				var weak:=boss.current_weaknesses().has(spell.element)
				if not rage and not weak and not boss.is_broken: continue
				var score:=spell.power_multiplier*spell.hit_count*(1.4 if weak else 1.)
				if score>best:
					best=score
					skill=id
		if action!="limit" and not skill.is_empty(): action="magic"
	var label:=skill if skill!="" else action
	if action=="limit": label+="_"+actor.hero_data.id
	moves[label]=moves.get(label,0)+1
	bm.submit_qa_command(action,skill,target)

func run() -> void:
	GameManager.reset_for_new_game()
	GameManager.ultra_graphics=false
	GameManager.set_state(GameManager.GameState.EXPLORATION)
	var world:Node=load("res://scenes/world/OutskirtsRoad.tscn").instantiate()
	add_child(world)
	world.player.random_encounters_enabled=false
	var bm:BattleManager=world.battle_manager
	for f in 6: await get_tree().process_frame
	var previous:Dictionary={}
	var i:=0
	for id in QuestManager.HUNTS:
		var ranks:=OS.get_cmdline_user_args()
		if not ranks.is_empty() and not ranks.has(str(QuestManager.HUNTS[id].rank)):
			previous[id]={"status":QuestManager.Status.COMPLETED}
			i+=1
			continue
		for sample in 18:
			moves.clear()
			var mode:=sample%6
			GameManager.reset_for_new_game()
			GameManager.set_state(GameManager.GameState.EXPLORATION)
			QuestManager.deserialize(previous)
			QuestManager.accept_quest(id)
			var q:=QuestManager.current_hunt()
			GameManager.current_region_id=q.region
			var lv:int=[1,2,3,4,5,6][i]
			if mode==5: lv=1
			if mode==4 and i==5: lv=8
			if mode==4:
				var index:=0
				for past in previous:
					var gear:=GameManager.load_item_by_id(QuestManager.get_quest(past).reward_item_id)
					GameManager.party[[0,1,2,1,0][index]].set_equipped_for_slot(gear.slot,gear)
					index+=1
			for c in GameManager.party:
				while c.level<lv: c.add_exp(c.get_exp_for_next_level(),GameManager.get_all_spells())
			GameManager.restore_party_full()
			seed(4321+i*10+(sample/6)*100)
			var data:=load("res://resources/enemies/"+q.enemy+".tres") as EnemyData
			await bm.start_hunt(data)
			var turns:=0
			var last_hp:=0
			var maximum:=0
			var dead:=0
			var second:=false
			var boss_hp:=0
			var frames:=0
			var mp:=0
			var breaks:=0
			var broken:=false
			while bm._battle_active and frames<8000:
				frames+=1
				if Engine.time_scale>=1: Engine.time_scale=6.
				if bm._waiting_for_player_input and not bm._executing_action and bm._action_queue.is_empty() and not bm._pending_hero.is_dead:
					choose(bm,mode)
					turns+=1
				mp=0
				if bm.enemies[0].is_broken and not broken: breaks+=1
				broken=bm.enemies[0].is_broken
				last_hp=0
				maximum=0
				dead=0
				for h in bm.heroes:
					last_hp+=h.current_hp
					mp+=h.max_mp-h.current_mp
					maximum+=h.max_hp
					if h.is_dead: dead+=1
				second=second or bm.enemies[0].boss_phase==2
				boss_hp=bm.enemies[0].current_hp
				await get_tree().process_frame
			Engine.time_scale=1.
			assert(frames<8000)
			var win:bool=q.status==QuestManager.Status.READY_TO_TURN_IN
			print("TACTIC ",q.rank," ",STYLES[mode]," ",lv," ",win," ",turns," ",roundi(100.*last_hp/maximum)," ",dead," ",boss_hp," ",second," ",mp," ",breaks," ",sample/6," ",JSON.stringify(moves))
			if not win: bm._on_lobby_requested()
			GameManager.popup_open=false
			for f in 55: await get_tree().process_frame
		previous[id]={"status":QuestManager.Status.COMPLETED}
		i+=1
	for f in 90: await get_tree().process_frame
	world.queue_free()
	for f in 100: await get_tree().process_frame
	AudioManager.quit_game()
