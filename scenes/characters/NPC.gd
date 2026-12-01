class_name NPC
extends StaticBody3D

@export var npc_name: String = "Alden"
@export_multiline var dialogue_text: String = "A chuva não dá trégua esta noite."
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
var _anim_timer: float = 0.0
var _anim_frame: int = 0
var _player_near: bool = false
var _quest_marker: Label3D = null
var _marker_time: float = 0.0
var _has_quest_marker: bool = false


func _ready() -> void:
	_setup_sprite()
	_setup_quest_marker()
	EventBus.camera_mode_changed.connect(_on_camera_mode_changed)
	EventBus.quest_updated.connect(_on_quest_refresh)
	EventBus.quest_completed.connect(_on_quest_refresh)
	_apply_billboard_mode(GameManager.camera_mode)
	GameManager.register_interactable(self)
	if prompt_label != null:
		var action_word: String = "Forja" if interaction_type == "shop" else ("Coliseu" if interaction_type == "colosseum" else ("Descansar" if interaction_type == "inn" else "Falar"))
		prompt_label.text = "[Enter / Clique] %s" % action_word
		prompt_label.pixel_size = 0.0085
		prompt_label.font_size = 24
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
	sprite.pixel_size = 0.030
	sprite.flip_h = flip_sprite
	sprite.offset = Vector2(0.0, float(_manifest_entry.get("frame_h", 64)) * 0.5)
	sprite.frame = 0


func _process(delta: float) -> void:
	_anim_timer += delta * 3.0
	if _anim_timer >= 1.0:
		_anim_timer -= 1.0
		_anim_frame = (_anim_frame + 1) % maxi(sprite.hframes, 1)
		sprite.frame = _anim_frame
	if prompt_label != null:
		prompt_label.visible = GameManager.current_state == GameManager.GameState.EXPLORATION and not GameManager.popup_open and GameManager.active_interactable == self
	if _quest_marker != null:
		_quest_marker.visible = _has_quest_marker and GameManager.current_state == GameManager.GameState.EXPLORATION and not GameManager.popup_open
		if _quest_marker.visible:
			_marker_time += delta * 3.5
			_quest_marker.position.y = 2.38 + sin(_marker_time) * 0.08


func get_npc_key() -> String:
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
	_quest_marker.position = Vector3(0.0, 2.38, 0.0)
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
	var lines: Array[Dictionary] = _build_dialogue_lines(key)
	SceneTransition.start_dialogue(lines, func() -> void:
		EventBus.dialogue_finished.emit(key)
		_refresh_quest_marker()
	)


func _build_dialogue_lines(key: String) -> Array[Dictionary]:
	var lines: Array[Dictionary] = []
	var boss_slain: bool = GameManager.is_boss_defeated("colosso_magitek")
	var arena_wins: int = GameManager.get_arena_cleared_count()

	if key == "orin":
		QuestManager.notify_talked_npc("orin")
		var q_main_st: QuestManager.Status = QuestManager.get_status("q_main_ruins")
		if q_main_st == QuestManager.Status.READY_TO_TURN_IN:
			lines.append({
				"speaker": npc_name, "role": "Arquivista de Valenfort", "portrait": "orin", "side": "left",
				"text": "Pelos astros! Vocês derrotaram o [color=#ffdf5a]Colosso Magitek MK-IV[/color] e silenciaram a sobrecarga do reator antigo!",
			})
			lines.append({
				"speaker": "Lyra", "role": "Maga Rúnica", "portrait": "lyra", "side": "right",
				"text": "O selo das 3 alavancas protegia o núcleo desde a Era Antiga, Orin. Trouxemos paz às ruínas.",
			})
			lines.append({
				"speaker": npc_name, "role": "Arquivista de Valenfort", "portrait": "orin", "side": "left",
				"text": "Como gratidão, recebam o [color=#6ee68a]Amuleto do Erudito[/color] e o fundo de pesquisa da Biblioteca!",
				"choices": [
					{"label": "Concluir Missão (+600 G, Amuleto)", "callback": Callable(self, "_complete_quest").bind("q_main_ruins")},
				],
			})
		elif boss_slain:
			lines.append({
				"speaker": npc_name, "role": "Arquivista de Valenfort", "portrait": "orin", "side": "left",
				"text": "Com o Colosso destruído, Valenfort pode respirar em paz. Estudem os tomos antigos sempre que precisarem!",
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
				"text": "E minhas adagas triplas podem quebrar múltiplos escudos num único turno!",
			})
			lines.append({
				"speaker": npc_name, "role": "Arquivista de Valenfort", "portrait": "orin", "side": "left",
				"text": "Nas [color=#7ec8ff]Ruínas Magitek[/color] ao norte (acesse via Mapa [M]), sigam a ordem das runas: Oeste -> Leste -> Centro para abrir o selo.",
			})
	elif key == "borin":
		var q_forja_st: QuestManager.Status = QuestManager.get_status("q_side_forja")
		var greeting: String = "Aço temperado com éter! Um verdadeiro guerreiro não enfrenta a noite sem uma lâmina afiada."
		if boss_slain:
			greeting = "Ouvi dizer que vocês partiram a blindagem do Colosso! Meu aço nunca esteve tão orgulhoso."
		lines.append({
			"speaker": npc_name, "role": "Ferreiro de Valenfort", "portrait": "borin", "side": "left",
			"text": greeting,
		})
		var choices: Array[Dictionary] = [
			{"label": "Abrir Forja (Loja)", "callback": Callable(self, "_open_shop")},
		]
		if q_forja_st == QuestManager.Status.AVAILABLE:
			choices.append({"label": "Aceitar Missão: Aço de Mestre", "callback": Callable(self, "_accept_quest").bind("q_side_forja")})
		elif q_forja_st == QuestManager.Status.READY_TO_TURN_IN:
			choices.append({"label": "Entregar Missão (+300 G, +180 EXP)", "callback": Callable(self, "_complete_quest").bind("q_side_forja")})
		choices.append({"label": "Sair"})
		lines.append({
			"speaker": npc_name, "role": "Forja Magitek", "portrait": "borin", "side": "left",
			"text": "O que deseja forjar ou negociar hoje, grupo?",
			"choices": choices,
		})
	elif key == "clara":
		lines.append({
			"speaker": npc_name, "role": "Estalajadeira", "portrait": "clara", "side": "left",
			"text": "Bem-vindos à Taverna da Bruma! Uma noite quente junto à lareira restaura HP e MP de todos os 4 heróis.",
		})
		lines.append({
			"speaker": "Sera", "role": "Paladina Solar", "portrait": "sera", "side": "right",
			"text": "Descansar antes de explorar as Ruínas ou o Coliseu sempre faz diferença.",
			"choices": [
				{"label": "Descansar (%d G — 100%% HP/MP)" % inn_cost, "callback": Callable(self, "interact")},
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
				"text": "Aliás, vários baús de suprimentos ficaram esquecidos pela vila e estradas. Se abrirem 3 deles, pago uma recompensa!",
				"choices": [
					{"label": "Aceitar: Relíquias de Valenfort", "callback": Callable(self, "_accept_quest").bind("q_side_chests")},
					{"label": "Agora não"},
				],
			})
		elif q_ch_st == QuestManager.Status.READY_TO_TURN_IN:
			lines.append({
				"speaker": npc_name, "role": "Mercador de Valenfort", "portrait": "alden", "side": "left",
				"text": "Vocês já localizaram os 3 baús! Aqui está a recompensa combinada pela ajuda!",
				"choices": [
					{"label": "Concluir Missão (+350 G, +200 EXP)", "callback": Callable(self, "_complete_quest").bind("q_side_chests")},
				],
			})
		else:
			lines.append({
				"speaker": "Vael", "role": "Cavaleiro Magitek", "portrait": "vael", "side": "right",
				"text": "Pressione [M] para o Mapa-Múndi, [J] para Missões ou [Tab] para alternar quem lidera nossa marcha.",
			})
	elif key == "arena_master":
		var q_col_st: QuestManager.Status = QuestManager.get_status("q_side_colosseum")
		var greet: String = "Bem-vindos ao Coliseu dos Campeões! Seis colossais feras aguardam no tablado de areia."
		if arena_wins >= 6:
			greet = "Salve, Campeões Invictos do Coliseu! Todos os 6 guardiões da arena curvaram-se ao seu poder!"
		lines.append({
			"speaker": npc_name, "role": "Mestre do Coliseu", "portrait": "arena_master", "side": "left",
			"text": greet,
		})
		var a_choices: Array[Dictionary] = [
			{"label": "Desafiar Coliseu", "callback": Callable(self, "_open_colosseum")},
		]
		if q_col_st == QuestManager.Status.AVAILABLE:
			a_choices.append({"label": "Aceitar Missão: Glória na Arena", "callback": Callable(self, "_accept_quest").bind("q_side_colosseum")})
		elif q_col_st == QuestManager.Status.READY_TO_TURN_IN:
			a_choices.append({"label": "Receber Consagração (+1200 G)", "callback": Callable(self, "_complete_quest").bind("q_side_colosseum")})
		a_choices.append({"label": "Voltar"})
		lines.append({
			"speaker": npc_name, "role": "Mestre do Coliseu", "portrait": "arena_master", "side": "left",
			"text": "Escolha seu desafio na escada progressiva ou registre sua glória!",
			"choices": a_choices,
		})
	elif key == "veyra":
		var f_sum: Dictionary = GameManager.terro_progress.get_summary(TerroTypes.Structure.FOSSO)
		var t_sum: Dictionary = GameManager.terro_progress.get_summary(TerroTypes.Structure.TORRE)
		lines.append({
			"speaker": npc_name, "role": "Guardiã das Crônicas de Terro", "portrait": "orin", "side": "left",
			"text": "Bem-vindos ao [color=#ffdf5a]Santuário de Terro[/color] — a Cicatriz do Mundo. Aqui convergem o [color=#ff6e6e]Fosso[/color] (150 níveis de descida) e a [color=#7ce8ff]Torre[/color] (150 níveis de ascensão).",
		})
		lines.append({
			"speaker": "Lyra", "role": "Maga Rúnica", "portrait": "lyra", "side": "right",
			"text": "Cada grupo de 10 níveis forma uma região distinta com seu próprio Guardião... e checkpoints seguros a cada 5 andares.",
		})
		lines.append({
			"speaker": npc_name, "role": "Guardiã das Crônicas de Terro", "portrait": "orin", "side": "left",
			"text": "Recorde atual — Fosso: Andar [color=#ff6e6e]%d[/color] (%d/15 chefes)  |  Torre: Andar [color=#7ce8ff]%d[/color] (%d/15 chefes)." % [
				int(f_sum["highest_floor"]), int(f_sum["bosses_defeated_count"]),
				int(t_sum["highest_floor"]), int(t_sum["bosses_defeated_count"]),
			],
			"choices": [
				{"label": "Painel de Expedições de Terro", "callback": Callable(self, "_open_terro_overview")},
				{"label": "Continuar Explorando"},
			],
		})
	elif key == "kaelen":
		lines.append({
			"speaker": npc_name, "role": "Intendente do Santuário", "portrait": "borin", "side": "left",
			"text": "Suprimentos, armas temperadas e registro de relíquias para quem ousa descer ao Fosso ou escalar a Torre!",
			"choices": [
				{"label": "Suprimentos de Expedição (Loja)", "callback": Callable(self, "_open_shop")},
				{"label": "Consultar Painel Fosso / Torre", "callback": Callable(self, "_open_terro_overview")},
				{"label": "Voltar"},
			],
		})
	else:
		# Mirelle / default
		var m_txt: String = dialogue_text
		if boss_slain:
			m_txt = "As patrulhas relataram que as Ruínas Magitek ficaram calmas desde a queda do Colosso. Excelente trabalho, grupo!"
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
				"São %d G para descansar na estalagem, mas você tem apenas %d G." % [inn_cost, GameManager.gold]
			)
	else:
		EventBus.notification_requested.emit(npc_name, dialogue_text)


func _on_body_entered(body: Node3D) -> void:
	if body is Player:
		_player_near = true


func _on_body_exited(body: Node3D) -> void:
	if body is Player:
		_player_near = false
