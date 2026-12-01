class_name TerroEventNode
extends Area3D

signal blessing_altar_requested(event_id: String)
signal event_resolved(event_id: String, kind: int, reward_text: String)

var event_id: String = ""
var event_kind: int = TerroTypes.EventKind.MYSTERIOUS_CRYSTAL

var _resolved: bool = false
var _prompt_label: Label3D = null
var _orb_mat: StandardMaterial3D = null
var _orb_mesh: MeshInstance3D = null
var _t: float = 0.0


func setup(p_id: String, p_kind: int, is_torre: bool, already_resolved: bool = false) -> void:
	event_id = p_id
	event_kind = p_kind
	_resolved = already_resolved
	name = "TerroEvent_%s" % p_id

	var cs: CollisionShape3D = CollisionShape3D.new()
	var shp: BoxShape3D = BoxShape3D.new()
	shp.size = Vector3(1.9, 2.0, 1.9)
	cs.shape = shp
	cs.position = Vector3(0.0, 1.0, 0.0)
	add_child(cs)

	var col: Color = _color_for_kind(p_kind, is_torre)
	if p_kind == TerroTypes.EventKind.BLESSING_ALTAR:
		var ob: String = "res://assets/models/terro/terro_sanctuary_obelisk.glb"
		if ResourceLoader.exists(ob):
			var inst: Node3D = (load(ob) as PackedScene).instantiate() as Node3D
			inst.scale = Vector3(0.72, 0.72, 0.72)
			add_child(inst)
	elif p_kind == TerroTypes.EventKind.NARRATIVE_EVENT:
		var tab: String = "res://assets/models/ruins/stone_tablet.glb"
		if ResourceLoader.exists(tab):
			var inst: Node3D = (load(tab) as PackedScene).instantiate() as Node3D
			add_child(inst)
	else:
		# Pedestal + hovering resonant sphere
		var ped: MeshInstance3D = MeshInstance3D.new()
		var cm: CylinderMesh = CylinderMesh.new()
		cm.top_radius = 0.36
		cm.bottom_radius = 0.46
		cm.height = 0.72
		ped.mesh = cm
		ped.position = Vector3(0.0, 0.36, 0.0)
		add_child(ped)

		_orb_mesh = MeshInstance3D.new()
		var sm: SphereMesh = SphereMesh.new()
		sm.radius = 0.30
		sm.height = 0.60
		_orb_mesh.mesh = sm
		_orb_mesh.position = Vector3(0.0, 1.15, 0.0)
		_orb_mat = StandardMaterial3D.new()
		_orb_mat.albedo_color = col
		_orb_mat.emission_enabled = true
		_orb_mat.emission = col
		_orb_mat.emission_energy_multiplier = 2.2
		_orb_mesh.material_override = _orb_mat
		add_child(_orb_mesh)

	if _resolved and _orb_mat != null:
		_orb_mat.emission_energy_multiplier = 0.35

	_prompt_label = Label3D.new()
	_prompt_label.text = "[Enter / Clique] %s" % _label_for_kind(p_kind)
	_prompt_label.position = Vector3(0.0, 2.35, 0.0)
	_prompt_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_prompt_label.pixel_size = 0.0085
	_prompt_label.font_size = 24
	_prompt_label.outline_size = 6
	_prompt_label.no_depth_test = true
	_prompt_label.render_priority = 10
	_prompt_label.modulate = Color("#fff4cf")
	_prompt_label.visible = false
	add_child(_prompt_label)


func _ready() -> void:
	GameManager.register_interactable(self)


func _exit_tree() -> void:
	GameManager.unregister_interactable(self)


func is_interactable_available() -> bool:
	return not _resolved


func _process(delta: float) -> void:
	_t += delta
	if _orb_mesh != null:
		_orb_mesh.position.y = 1.15 + sin(_t * 2.5) * 0.08
	if _prompt_label != null:
		_prompt_label.visible = (
			not _resolved
			and GameManager.current_state == GameManager.GameState.EXPLORATION
			and not GameManager.popup_open
			and GameManager.active_interactable == self
		)


func mark_resolved() -> void:
	_resolved = true
	if _prompt_label != null:
		_prompt_label.visible = false
	if _orb_mat != null:
		_orb_mat.emission_energy_multiplier = 0.35


func interact() -> void:
	if _resolved:
		return
	AudioManager.play_sfx("ui_confirm")
	if event_kind == TerroTypes.EventKind.BLESSING_ALTAR:
		blessing_altar_requested.emit(event_id)
		return
	if event_kind == TerroTypes.EventKind.LOST_MERCHANT:
		mark_resolved()
		var items: Array[String] = ["espada_longa_magitek", "cajado_voltaico", "cota_magitek", "broche_guardiao"]
		EventBus.shop_requested.emit("Mercador Perdido de Terro", items)
		event_resolved.emit(event_id, event_kind, "Mercador desbloqueou arsenal temporário!")
		return

	mark_resolved()
	var msg: String = ""
	if event_kind == TerroTypes.EventKind.WOUNDED_ADVENTURER:
		GameManager.add_gold(140)
		msg = "Aventureiro resgatado! Ele compartilhou suprimentos (+140 G)."
	elif event_kind == TerroTypes.EventKind.NARRATIVE_EVENT:
		msg = "Inscrição antiga decifrada: registros da criação de Terro e dos Guardiões."
	elif event_kind == TerroTypes.EventKind.CURSED_ROOM:
		GameManager.add_gold(200)
		msg = "Selaste a urna amaldiçoada e recuperou ouro antigo (+200 G)."
	else:
		# MYSTERIOUS_CRYSTAL / ENERGY_SOURCE / HIDDEN_TREASURE / REWARD_CHAMBER
		for c: CharacterData in GameManager.party:
			GameManager.set_hero_hp(c, mini(c.max_hp, GameManager.get_hero_hp(c) + int(c.max_hp * 0.35)))
			GameManager.set_hero_mp(c, mini(c.max_mp, GameManager.get_hero_mp(c) + int(c.max_mp * 0.35)))
		GameManager.add_gold(110)
		msg = "Energia da fonte absorvida (+35% HP/MP da party e +110 G)!"

	event_resolved.emit(event_id, event_kind, msg)


func _label_for_kind(k: int) -> String:
	match k:
		TerroTypes.EventKind.BLESSING_ALTAR:
			return "Altar de Bênçãos Celestes"
		TerroTypes.EventKind.LOST_MERCHANT:
			return "Falar com Mercador Perdido"
		TerroTypes.EventKind.WOUNDED_ADVENTURER:
			return "Socorrer Aventureiro"
		TerroTypes.EventKind.NARRATIVE_EVENT:
			return "Ler Inscrição Antiga"
		TerroTypes.EventKind.ENERGY_SOURCE:
			return "Canalizar Fonte de Éter"
		_:
			return "Examinar Cristal Misterioso"


func _color_for_kind(k: int, is_torre: bool) -> Color:
	if k == TerroTypes.EventKind.BLESSING_ALTAR:
		return Color("#ffe478")
	if k == TerroTypes.EventKind.CURSED_ROOM:
		return Color("#d948ff")
	return Color("#7ce8ff") if is_torre else Color("#5effc8")
