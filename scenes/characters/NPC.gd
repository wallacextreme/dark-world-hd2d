class_name NPC
extends StaticBody3D

@export var npc_name: String = "Alden"
@export_multiline var dialogue_text: String = "A chuva nÃ£o dÃ¡ trÃ©gua esta noite."
@export var sprite_key: String = "npc_villager"
@export var flip_sprite: bool = false
@export var interaction_type: String = "dialogue"  # dialogue | inn | shop
@export var inn_cost: int = 30
@export var shop_title: String = "Forja Magitek de Borin"
@export var shop_item_ids: Array[String] = []

@onready var sprite: Sprite3D = $Sprite3D
@onready var prompt_label: Label3D = $PromptLabel
@onready var detect_area: Area3D = $DetectArea

var _manifest_entry: Dictionary = {}
var _motion := preload("res://scripts/world/ActorMotion.gd").new()
var resident_id := ""
var _player_near: bool = false
var _visitor: Player
var _quest_marker: Label3D = null
var _marker_time: float = 0.0
var _has_quest_marker: bool = false


func _ready() -> void:
	preload("res://scripts/world/SpriteLighting.gd").ground_sprite(sprite)
	_setup_sprite()
	_setup_quest_marker()
	EventBus.camera_mode_changed.connect(_on_camera_mode_changed)
	EventBus.quest_updated.connect(_on_quest_refresh)
	EventBus.quest_completed.connect(_on_quest_refresh)
	_apply_billboard_mode(GameManager.camera_mode)
	GameManager.register_interactable(self)
	if prompt_label != null:
		var action_word: String = "Forja" if interaction_type == "shop" else ("Coliseu" if interaction_type == "colosseum" else ("Descansar (%d G)" % inn_cost if interaction_type == "inn" else "Falar"))
		prompt_label.text = "[Enter / Clique] %s" % action_word
		prompt_label.pixel_size = 0.0085
		prompt_label.font_size = 24
		prompt_label.position.y *= preload("res://scripts/world/SpriteLighting.gd").field_scale(self)
		prompt_label.outline_size = 6
		prompt_label.no_depth_test = true
		prompt_label.render_priority = 10
		prompt_label.visible = false
	if detect_area != null:
		detect_area.body_entered.connect(_on_body_entered)
		detect_area.body_exited.connect(_on_body_exited)
	_refresh_quest_marker()


func _exit_tree() -> void:
	GameManager.unregister_interactable(self)


func _on_camera_mode_changed(mode_int: int, _yaw_deg: float) -> void:
	_apply_billboard_mode(mode_int as GameManager.CameraMode)


func _apply_billboard_mode(mode: GameManager.CameraMode) -> void:
	if sprite == null:
		return
	var fh: float = float(_manifest_entry.get("frame_h", 64))
	if mode == GameManager.CameraMode.TOP_DOWN:
		sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		sprite.offset = Vector2(0.0, fh * 0.44)
	else:
		sprite.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		sprite.offset = Vector2(0.0, fh * 0.5)


func _setup_sprite() -> void:
	_motion.bind(sprite_key, npc_name)
	_manifest_entry = AssetManifest.get_entry(sprite_key)
	var tex: Texture2D = AssetManifest.load_sprite_texture(sprite_key)
	if tex != null:
		sprite.texture = tex
	sprite.hframes = int(_manifest_entry.get("hframes", 4))
	sprite.vframes = int(_manifest_entry.get("vframes", 2))
	sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.shaded = true
	sprite.double_sided = true
	sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	sprite.alpha_scissor_threshold = 0.5
	sprite.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	sprite.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	sprite.pixel_size = 0.030 * preload("res://scripts/world/SpriteLighting.gd").field_scale(self)
	sprite.flip_h = flip_sprite
	sprite.offset = Vector2(0.0, float(_manifest_entry.get("frame_h", 64)) * 0.5)
	sprite.frame = 0


func _process(delta: float) -> void:
	if _player_near and is_instance_valid(_visitor):
		var camera := get_viewport().get_camera_3d()
		if camera != null:
			var side := (_visitor.global_position-global_position).dot(camera.global_basis.x)
			if absf(side) > 0.24:
				sprite.flip_h = side < 0.0
	sprite.frame = _motion.advance(delta, false, 0.0, sprite.hframes)
	if prompt_label != null:
		prompt_label.visible = GameManager.current_state == GameManager.GameState.EXPLORATION and not GameManager.popup_open and GameManager.active_interactable == self
	if _quest_marker != null:
		_quest_marker.visible = _has_quest_marker and GameManager.current_state == GameManager.GameState.EXPLORATION and not GameManager.popup_open
		if _quest_marker.visible:
			_marker_time += delta * 3.5
			_quest_marker.position.y = 2.38 * preload("res://scripts/world/SpriteLighting.gd").field_scale(self) + sin(_marker_time) * 0.08


func get_npc_key() -> String:
	if not resident_id.is_empty():
		return resident_id
	var low: String = npc_name.to_lower()
	if "orin" in low:
		return "orin"
	if "borin" in low:
		return "borin"
	if "clara" in low:
		return "clara"
	if "alden" in low:
		return "alden"
	if "mirelle" in low:
		return "mirelle"
	if "arena" in low:
		return "arena_master"
	if "veyra" in low:
		return "veyra"
	if "kaelen" in low:
		return "kaelen"
	return "orin"


func _setup_quest_marker() -> void:
	_quest_marker = Label3D.new()
	_quest_marker.name = "QuestMarker"
	_quest_marker.position = Vector3.UP * 2.38 * preload("res://scripts/world/SpriteLighting.gd").field_scale(self)
	_quest_marker.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_quest_marker.font_size = 64
	_quest_marker.pixel_size = 0.0085
	_quest_marker.outline_size = 12
	_quest_marker.outline_modulate = Color(0.05, 0.05, 0.08, 1.0)
	_quest_marker.no_depth_test = true
	_quest_marker.visible = false
	add_child(_quest_marker)


func _on_quest_refresh(_qid: String) -> void:
	_refresh_quest_marker()


func _refresh_quest_marker() -> void:
	if _quest_marker == null or GameManager.title_preview_mode:
		return
	var mark: String = QuestManager.get_npc_marker_type(get_npc_key())
	if mark.is_empty():
		_has_quest_marker = false
		_quest_marker.visible = false
	else:
		_has_quest_marker = true
		_quest_marker.text = mark
		_quest_marker.modulate = Color("#6ee68a") if mark == "?" else Color("#ffdf5a")
		_quest_marker.visible = GameManager.current_state == GameManager.GameState.EXPLORATION and not GameManager.popup_open


func interact_dialogue() -> void:
	AudioManager.play_sfx("ui_confirm")
	var key: String = get_npc_key()
	var lines: Array[Dictionary] = conversation(key)
	SceneTransition.start_dialogue(lines, func() -> void:
		EventBus.dialogue_finished.emit(key)
		_refresh_quest_marker()
	)


# Keep local directions and inn services available throughout every quest.
func conversation(key:String) -> Array[Dictionary]:
	if key==QuestManager.MASTER: return _hunt_dialogue()
	var lines:=_build_dialogue_lines(key)
	if resident_id.is_empty(): return lines
	var report:=QuestManager.report_line(key)
	if not report.is_empty():
		lines.push_front({"speaker":npc_name,"role":"Recado","portrait":"","side":"left","text":report})
		if interaction_type=="inn":
			lines.back().choices[0].callback=Callable(self,"_rest_after_report").bind(key)
	var job:=QuestManager.job_for(key)
	if job.is_empty() or job.status==QuestManager.Status.COMPLETED: return lines
	var entry:Dictionary={"speaker":npc_name,"role":job.title,"portrait":"","side":"left"}
	match job.status:
		QuestManager.Status.AVAILABLE:
			entry.text=job.description+"\n[color=#ffdf5a]"+job.reward_text+"[/color]"
			entry.choices=[{"label":"Aceitar missão","callback":Callable(self,"_accept_quest").bind(job.id)},{"label":"Agora não"}]
		QuestManager.Status.ACTIVE:
			entry.text=QuestManager.get_current_objective(job.id)
		QuestManager.Status.READY_TO_TURN_IN:
			entry.text=job.ending+"\n[color=#ffdf5a]"+job.reward_text+"[/color]"
			entry.choices=[{"label":"Receber recompensa","callback":Callable(self,"_complete_quest").bind(job.id)}]
	lines.append(entry)
	return lines


func _hunt_dialogue() -> Array[Dictionary]:
	var q:=QuestManager.current_hunt()
	var line:Dictionary={"speaker":"Mestra Mara","role":"Guilda de Caça • "+QuestManager.hunt_rank(),"portrait":"","side":"left"}
	if q.is_empty():
		line.text="Seis marcas no seu brasão. Agora é você quem ensina os novatos a voltar para casa. A guilda reconhece sua caçada como lenda."
	elif q.status==QuestManager.Status.READY_TO_TURN_IN:
		line.text="A queda de %s está confirmada. Você conquistou o título de %s!\n[color=#ffdf5a]%s[/color]" % [q.title,q.promotion,q.reward_text]
		line.choices=[{"label":"Receber e subir de rank","callback":Callable(self,"_complete_quest").bind(q.id)}]
	elif q.status==QuestManager.Status.ACTIVE:
		line.text=QuestManager.get_current_objective(q.id)+"\nProcure o alvo marcado e use Enter para enfrentá-lo."
	else:
		var briefing:=line.duplicate()
		briefing.text="[color=#ffdf5a]%s[/color] • %s\n%s" % [q.title,q.location,q.description]
		line.text="%s\n[color=#ffdf5a]%s[/color]\nPróximo rank • %s" % [q.hint,q.reward_text,q.promotion]
		line.choices=[{"label":"Aceitar caçada","callback":Callable(self,"_accept_quest").bind(q.id)},{"label":"Agora não"}]
		return [briefing,line]
	return [line]


func _rest_after_report(key:String) -> void:
	# Rest closes the dialogue without its normal completion callback.
	EventBus.dialogue_finished.emit(key)
	interact()


func _build_dialogue_lines(key: String) -> Array[Dictionary]:
	var lines: Array[Dictionary] = []
	var boss_slain: bool = GameManager.is_boss_defeated("colosso_magitek")
	var arena_wins: int = GameManager.get_arena_cleared_count()

	if not resident_id.is_empty():
		var entry := {"speaker":npc_name, "role":GameManager.get_region_display_name(GameManager.current_region_id),
			"portrait":"", "side":"left", "text":dialogue_text}
		if interaction_type == "inn":
			entry["choices"] = [
				{"label":"Descansar (%d G)" % inn_cost, "callback":Callable(self,"interact")},
				{"label":"Seguir viagem"}
			]
		lines.append(entry)
		return lines
	if key == "orin":
		QuestManager.notify_talked_npc("orin")
		var q_main_st: QuestManager.Status = QuestManager.get_status("q_main_ruins")
		if q_main_st == QuestManager.Status.READY_TO_TURN_IN:
			lines.append({
				"speaker": npc_name, "role": "Arquivista de Valenfort", "portrait": "orin", "side": "left",
				"text": "Pelos astros! VocÃªs derrotaram o [color=#ffdf5a]Colosso Magitek MK-IV[/color] e silenciaram a sobrecarga do reator antigo!",
			})
			lines.append({
				"speaker": "Lyra", "role": "Maga RÃºnica", "portrait": "lyra", "side": "right",
				"text": "O selo das 3 alavancas protegia o nÃºcleo desde a Era Antiga, Orin. Trouxemos paz Ã s ruÃ­nas.",
			})
			lines.append({
				"speaker": npc_name, "role": "Arquivista de Valenfort", "portrait": "orin", "side": "left",
				"text": "Como gratidÃ£o, recebam o [color=#6ee68a]Amuleto do Erudito[/color] e o fundo de pesquisa da Biblioteca!",
				"choices": [
					{"label": "Concluir MissÃ£o (+600 G, Amuleto)", "callback": Callable(self, "_complete_quest").bind("q_main_ruins")},
				],
			})
		elif boss_slain:
			lines.append({
				"speaker": npc_name, "role": "Arquivista de Valenfort", "portrait": "orin", "side": "left",
				"text": "Com o Colosso destruÃ­do, Valenfort pode respirar em paz. Estudem os tomos antigos sempre que precisarem!",
			})
			lines.append({
				"speaker": "Sera", "role": "Paladina Solar", "portrait": "sera", "side": "right",
				"text": "A luz solar voltou a brilhar sobre estas terras, mestre Orin.",
			})
		else:
			lines.append({
				"speaker": npc_name, "role": "Arquivista de Valenfort", "portrait": "orin", "side": "left",
				"text": "Nos pergaminhos antigos: acertar uma fraqueza elemental (Fogo, Gelo ou Raio) reduz o escudo inimigo. Ao zerar, o [color=#ffdf5a]BREAK[/color] causa 2x de dano!",
			})
			lines.append({
				"speaker": "Kael", "role": "Patrulheiro das Sombras", "portrait": "kael", "side": "right",
				"text": "E minhas adagas triplas podem quebrar mÃºltiplos escudos num Ãºnico turno!",
			})
			lines.append({
				"speaker": npc_name, "role": "Arquivista de Valenfort", "portrait": "orin", "side": "left",
				"text": "Nas [color=#7ec8ff]RuÃ­nas Magitek[/color] ao norte (acesse via Mapa [M]), sigam a ordem das runas: Oeste -> Leste -> Centro para abrir o selo.",
			})
	elif key == "borin":
		var q_forja_st: QuestManager.Status = QuestManager.get_status("q_side_forja")
		var greeting: String = "AÃ§o temperado com Ã©ter! Um verdadeiro guerreiro nÃ£o enfrenta a noite sem uma lÃ¢mina afiada."
		if boss_slain:
			greeting = "Ouvi dizer que vocÃªs partiram a blindagem do Colosso! Meu aÃ§o nunca esteve tÃ£o orgulhoso."
		lines.append({
			"speaker": npc_name, "role": "Ferreiro de Valenfort", "portrait": "borin", "side": "left",
			"text": greeting,
		})
		var choices: Array[Dictionary] = [
			{"label": "Abrir Forja (Loja)", "callback": Callable(self, "_open_shop")},
		]
		if q_forja_st == QuestManager.Status.AVAILABLE:
			choices.append({"label": "Aceitar MissÃ£o: AÃ§o de Mestre", "callback": Callable(self, "_accept_quest").bind("q_side_forja")})
		elif q_forja_st == QuestManager.Status.READY_TO_TURN_IN:
			choices.append({"label": "Entregar MissÃ£o (+300 G, +180 EXP)", "callback": Callable(self, "_complete_quest").bind("q_side_forja")})
		choices.append({"label": "Sair"})
		lines.append({
			"speaker": npc_name, "role": "Forja Magitek", "portrait": "borin", "side": "left",
			"text": "O que deseja forjar ou negociar hoje, grupo?",
			"choices": choices,
		})
	elif key == "clara":
		lines.append({
			"speaker": npc_name, "role": "Estalajadeira", "portrait": "clara", "side": "left",
			"text": "Bem-vindos Ã  Taverna da Bruma! Uma noite quente junto Ã  lareira restaura HP e MP de todos os 4 herÃ³is.",
		})
		lines.append({
			"speaker": "Sera", "role": "Paladina Solar", "portrait": "sera", "side": "right",
			"text": "Descansar antes de explorar as RuÃ­nas ou o Coliseu sempre faz diferenÃ§a.",
			"choices": [
				{"label": "Descansar (%d G â€” 100%% HP/MP)" % inn_cost, "callback": Callable(self, "interact")},
				{"label": "Conversar mais tarde"},
			],
		})
	elif key == "alden":
		var q_ch_st: QuestManager.Status = QuestManager.get_status("q_side_chests")
		lines.append({
			"speaker": npc_name, "role": "Mercador de Valenfort", "portrait": "alden", "side": "left",
			"text": "Valenfort tem tudo: a Forja e a Taverna ficam a oeste; atravesse a ponte a leste para a Biblioteca do Erudito Orin.",
		})
		if q_ch_st == QuestManager.Status.AVAILABLE:
			lines.append({
				"speaker": npc_name, "role": "Mercador de Valenfort", "portrait": "alden", "side": "left",
				"text": "AliÃ¡s, vÃ¡rios baÃºs de suprimentos ficaram esquecidos pela vila e estradas. Se abrirem 3 deles, pago uma recompensa!",
				"choices": [
					{"label": "Aceitar: RelÃ­quias de Valenfort", "callback": Callable(self, "_accept_quest").bind("q_side_chests")},
					{"label": "Agora nÃ£o"},
				],
			})
		elif q_ch_st == QuestManager.Status.READY_TO_TURN_IN:
			lines.append({
				"speaker": npc_name, "role": "Mercador de Valenfort", "portrait": "alden", "side": "left",
				"text": "VocÃªs jÃ¡ localizaram os 3 baÃºs! Aqui estÃ¡ a recompensa combinada pela ajuda!",
				"choices": [
					{"label": "Concluir MissÃ£o (+350 G, +200 EXP)", "callback": Callable(self, "_complete_quest").bind("q_side_chests")},
				],
			})
		else:
			lines.append({
				"speaker": "Vael", "role": "Cavaleiro Magitek", "portrait": "vael", "side": "right",
				"text": "Pressione [M] para o Mapa-MÃºndi, [J] para MissÃµes ou [Tab] para alternar quem lidera nossa marcha.",
			})
	elif key == "arena_master":
		var q_col_st: QuestManager.Status = QuestManager.get_status("q_side_colosseum")
		var greet: String = "Bem-vindos ao Coliseu dos CampeÃµes! Seis colossais feras aguardam no tablado de areia."
		if arena_wins >= 6:
			greet = "Salve, CampeÃµes Invictos do Coliseu! Todos os 6 guardiÃµes da arena curvaram-se ao seu poder!"
		lines.append({
			"speaker": npc_name, "role": "Mestre do Coliseu", "portrait": "arena_master", "side": "left",
			"text": greet,
		})
		var a_choices: Array[Dictionary] = [
			{"label": "Desafiar Coliseu", "callback": Callable(self, "_open_colosseum")},
		]
		if q_col_st == QuestManager.Status.AVAILABLE:
			a_choices.append({"label": "Aceitar MissÃ£o: GlÃ³ria na Arena", "callback": Callable(self, "_accept_quest").bind("q_side_colosseum")})
		elif q_col_st == QuestManager.Status.READY_TO_TURN_IN:
			a_choices.append({"label": "Receber ConsagraÃ§Ã£o (+1200 G)", "callback": Callable(self, "_complete_quest").bind("q_side_colosseum")})
		a_choices.append({"label": "Voltar"})
		lines.append({
			"speaker": npc_name, "role": "Mestre do Coliseu", "portrait": "arena_master", "side": "left",
			"text": "Escolha seu desafio na escada progressiva ou registre sua glÃ³ria!",
			"choices": a_choices,
		})
	elif key == "veyra":
		var f_sum: Dictionary = GameManager.terro_progress.get_summary(TerroTypes.Structure.FOSSO)
		var t_sum: Dictionary = GameManager.terro_progress.get_summary(TerroTypes.Structure.TORRE)
		lines.append({
			"speaker": npc_name, "role": "GuardiÃ£ das CrÃ´nicas de Terro", "portrait": "orin", "side": "left",
			"text": "Bem-vindos ao [color=#ffdf5a]SantuÃ¡rio de Terro[/color] â€” a Cicatriz do Mundo. Aqui convergem o [color=#ff6e6e]Fosso[/color] (150 nÃ­veis de descida) e a [color=#7ce8ff]Torre[/color] (150 nÃ­veis de ascensÃ£o).",
		})
		lines.append({
			"speaker": "Lyra", "role": "Maga RÃºnica", "portrait": "lyra", "side": "right",
			"text": "Cada grupo de 10 nÃ­veis forma uma regiÃ£o distinta com seu prÃ³prio GuardiÃ£o... e checkpoints seguros a cada 5 andares.",
		})
		lines.append({
			"speaker": npc_name, "role": "GuardiÃ£ das CrÃ´nicas de Terro", "portrait": "orin", "side": "left",
			"text": "Recorde atual â€” Fosso: Andar [color=#ff6e6e]%d[/color] (%d/15 chefes)  |  Torre: Andar [color=#7ce8ff]%d[/color] (%d/15 chefes)." % [
				int(f_sum["highest_floor"]), int(f_sum["bosses_defeated_count"]),
				int(t_sum["highest_floor"]), int(t_sum["bosses_defeated_count"]),
			],
			"choices": [
				{"label": "Painel de ExpediÃ§Ãµes de Terro", "callback": Callable(self, "_open_terro_overview")},
				{"label": "Continuar Explorando"},
			],
		})
	elif key == "kaelen":
		lines.append({
			"speaker": npc_name, "role": "Intendente do SantuÃ¡rio", "portrait": "borin", "side": "left",
			"text": "Suprimentos, armas temperadas e registro de relÃ­quias para quem ousa descer ao Fosso ou escalar a Torre!",
			"choices": [
				{"label": "Suprimentos de ExpediÃ§Ã£o (Loja)", "callback": Callable(self, "_open_shop")},
				{"label": "Consultar Painel Fosso / Torre", "callback": Callable(self, "_open_terro_overview")},
				{"label": "Voltar"},
			],
		})
	else:
		# Mirelle / default
		var m_txt: String = dialogue_text
		if boss_slain:
			m_txt = "As patrulhas relataram que as RuÃ­nas Magitek ficaram calmas desde a queda do Colosso. Excelente trabalho, grupo!"
		lines.append({
			"speaker": npc_name, "role": "Guarda de Valenfort", "portrait": "mirelle", "side": "left",
			"text": m_txt,
		})
		lines.append({
			"speaker": "Vael", "role": "Cavaleiro Magitek", "portrait": "vael", "side": "right",
			"text": "Continuaremos vigilantes em Valenfort e nos arredores.",
		})
	return lines


func _accept_quest(qid: String) -> void:
	QuestManager.accept_quest(qid)


func _complete_quest(qid: String) -> void:
	QuestManager.complete_quest(qid)


func _open_shop() -> void:
	EventBus.shop_requested.emit(shop_title, shop_item_ids)


func _open_colosseum() -> void:
	EventBus.colosseum_menu_requested.emit()


func _open_terro_overview() -> void:
	EventBus.terro_expedition_menu_requested.emit("overview")


func interact() -> void:
	AudioManager.play_sfx("ui_confirm")
	if interaction_type == "shop":
		EventBus.shop_requested.emit(shop_title, shop_item_ids)
	elif interaction_type == "colosseum":
		EventBus.colosseum_menu_requested.emit()
	elif interaction_type == "inn":
		if GameManager.spend_gold(inn_cost):
			await SceneTransition.quick_fade_rest(func() -> void:
				GameManager.restore_party_full()
				AudioManager.play_sfx("magic_heal")
			)
			EventBus.notification_requested.emit(
				npc_name,
				"%s\n\n(-%d G | Ouro restante: %d G)\nHP e MP da party 100%% restaurados!" % [
					dialogue_text, inn_cost, GameManager.gold
				]
			)
		else:
			EventBus.notification_requested.emit(
				npc_name,
				"SÃ£o %d G para descansar na estalagem, mas vocÃª tem apenas %d G." % [inn_cost, GameManager.gold]
			)
	else:
		EventBus.notification_requested.emit(npc_name, dialogue_text)


func _on_body_entered(body: Node3D) -> void:
	if body is Player:
		_player_near = true
		_visitor = body as Player


func _on_body_exited(body: Node3D) -> void:
	if body is Player:
		_player_near = false
		_visitor = null
		sprite.flip_h = flip_sprite
