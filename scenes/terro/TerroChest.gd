class_name TerroChest
extends Area3D

signal opened(chest_id: String, summary_text: String)

var chest_id: String = ""
var gold_amount: int = 120
var item_id: String = ""
var is_secret: bool = false

var _opened: bool = false
var _prompt_label: Label3D = null
var _lid_node: Node3D = null


func setup(p_id: String, p_gold: int, p_item_id: String, p_secret: bool, already_opened: bool = false) -> void:
	chest_id = p_id
	gold_amount = p_gold
	item_id = p_item_id
	is_secret = p_secret
	_opened = already_opened
	name = "TerroChest_%s" % p_id

	var cs: CollisionShape3D = CollisionShape3D.new()
	var shp: BoxShape3D = BoxShape3D.new()
	shp.size = Vector3(1.8, 1.8, 1.8)
	cs.shape = shp
	cs.position = Vector3(0.0, 0.9, 0.0)
	add_child(cs)

	var model_path: String = "res://assets/models/ruins/legendary_chest.glb" if is_secret else "res://assets/models/interiors/treasure_chest.glb"
	if ResourceLoader.exists(model_path):
		var inst: Node3D = (load(model_path) as PackedScene).instantiate() as Node3D
		add_child(inst)
		_lid_node = _find_partial(inst, "Lid") as Node3D
		if _opened and _lid_node != null:
			_lid_node.rotation_degrees.x = -75.0

	_prompt_label = Label3D.new()
	_prompt_label.text = "[Enter / Clique] Abrir Baú Secreto" if is_secret else "[Enter / Clique] Abrir Baú"
	_prompt_label.position = Vector3(0.0, 1.85, 0.0)
	_prompt_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_prompt_label.pixel_size = 0.0085
	_prompt_label.font_size = 24
	_prompt_label.outline_size = 6
	_prompt_label.no_depth_test = true
	_prompt_label.render_priority = 10
	_prompt_label.modulate = Color("#ffdf5a") if is_secret else Color("#fff4cf")
	_prompt_label.visible = false
	add_child(_prompt_label)


func _ready() -> void:
	GameManager.register_interactable(self)


func _exit_tree() -> void:
	GameManager.unregister_interactable(self)


func is_interactable_available() -> bool:
	return not _opened


func _process(_delta: float) -> void:
	if _prompt_label != null:
		_prompt_label.visible = (
			not _opened
			and GameManager.current_state == GameManager.GameState.EXPLORATION
			and not GameManager.popup_open
			and GameManager.active_interactable == self
		)


func interact() -> void:
	if _opened:
		return
	_opened = true
	if _prompt_label != null:
		_prompt_label.visible = false
	AudioManager.play_sfx("ui_confirm")
	if _lid_node != null:
		var tw: Tween = create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(_lid_node, "rotation_degrees:x", -78.0, 0.32)

	var parts: Array[String] = []
	if not item_id.is_empty():
		var eq: EquipmentData = GameManager.load_item_by_id(item_id)
		if eq != null:
			GameManager.add_inventory_item(eq)
			parts.append("Item: %s" % eq.nome)
	if gold_amount > 0:
		GameManager.add_gold(gold_amount)
		parts.append("+%d G (Total: %d G)" % [gold_amount, GameManager.gold])

	var summary: String = "  |  ".join(parts) if not parts.is_empty() else "Baú vazio."
	opened.emit(chest_id, summary)


func _find_partial(node: Node, pattern: String) -> Node:
	if pattern.to_lower() in node.name.to_lower():
		return node
	for c: Node in node.get_children():
		var f: Node = _find_partial(c, pattern)
		if f != null:
			return f
	return null
