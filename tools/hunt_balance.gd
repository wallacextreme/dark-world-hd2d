extends Node

func _ready() -> void:
	call_deferred("run")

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
		for sample in 16:
			var mode:=sample%4
			GameManager.reset_for_new_game()
			GameManager.set_state(GameManager.GameState.EXPLORATION)
			QuestManager.deserialize(previous)
			QuestManager.accept_quest(id)
			var q:=QuestManager.current_hunt()
			GameManager.current_region_id=q.region
			var lv:int=[1,2,3,4,5,6][i]
			if mode==0: lv=1
			if mode==2: lv+=2
			if mode==3:
				var index:=0
				for past in previous:
					var gear:=GameManager.load_item_by_id(QuestManager.get_quest(past).reward_item_id)
					GameManager.party[[0,1,2,1,0][index]].set_equipped_for_slot(gear.slot,gear)
					index+=1
			for c in GameManager.party:
				while c.level<lv: c.add_exp(c.get_exp_for_next_level())
			GameManager.restore_party_full()
			seed(4321+i*10+(sample/4)*100)
			var data:=load("res://resources/enemies/"+q.enemy+".tres") as EnemyData
			await bm.start_hunt(data)
			var turns:=0
			var last_hp:=0
			var maximum:=0
			var dead:=0
			var second:=false
			var boss_hp:=0
			var frames:=0
			while bm._battle_active and frames<8000:
				frames+=1
				if Engine.time_scale>=1: Engine.time_scale=6.
				if bm._waiting_for_player_input:
					var actor:=bm._pending_hero
					actor.selected_boost=mini(3,actor.boost_points)
					bm.submit_qa_command("attack","",bm.enemies[0])
					turns+=1
				last_hp=0
				maximum=0
				dead=0
				for h in bm.heroes:
					last_hp+=h.current_hp
					maximum+=h.max_hp
					if h.is_dead: dead+=1
				second=second or bm.enemies[0].boss_phase==2
				boss_hp=bm.enemies[0].current_hp
				await get_tree().process_frame
			Engine.time_scale=1.
			assert(frames<8000)
			var win:bool=q.status==QuestManager.Status.READY_TO_TURN_IN
			print("RESULT ",q.rank," ",mode," ",lv," ",win," ",turns," ",roundi(100.*last_hp/maximum)," ",dead," ",boss_hp," ",second)
			if not win: bm._on_lobby_requested()
			GameManager.popup_open=false
			for f in 55: await get_tree().process_frame
		previous[id]={"status":QuestManager.Status.COMPLETED}
		i+=1
	world.queue_free()
	for f in 100: await get_tree().process_frame
	AudioManager.quit_game()
