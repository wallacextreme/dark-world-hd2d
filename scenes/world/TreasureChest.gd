class_name TreasureChest
extends Area3D

@export var chest_id: String = "chest_default"
@export var region_id: String = "valenfort_village"
@export var item_id: String = ""
@export var gold_reward: int = 0

@onready var prompt_label: Label3D = $PromptLabel
@onready var model_root: Node3D = $ChestModel

var _player_near: bool = false
var _opened: bool = false
var _lid_node: Node3D = null


func _ready() -> void:
	if model_root != null:
		_lid_node = _find_node_by_name(model_root, "Chest_Lid") as Node3D
	_opened = GameManager.is_chest_opened(chest_id)
	if _opened and _lid_node != null:
		_lid_node.rotation_degrees.x = -75.0
	GameManager.register_interactable(self)
	if prompt_label != null:
		prompt_label.text = "[Enter / Clique] Abrir Baú"
		prompt_label.pixel_size = 0.0085
		prompt_label.font_size = 24
		prompt_label.outline_size = 6
		prompt_label.no_depth_test = true
		prompt_label.render_priority = 10
		prompt_label.visible = false
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _exit_tree() -> void:
	GameManager.unregister_interactable(self)


func is_interactable_available() -> bool:
	return not _opened


func _process(_delta: float) -> void:
	if prompt_label != null:
		prompt_label.visible = GameManager.current_state == GameManager.GameState.EXPLORATION and not GameManager.popup_open and not _opened and GameManager.active_interactable == self


func interact() -> void:
	if _opened:
		return
	_opened = true
	GameManager.mark_chest_opened(chest_id, region_id)
	if prompt_label != null:
		prompt_label.visible = false
	AudioManager.play_sfx("ui_confirm")

	if _lid_node != null:
		var tw: Tween = create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(_lid_node, "rotation_degrees:x", -78.0, 0.35)

	var msg_parts: Array[String] = []
	if not item_id.is_empty():
		var item: EquipmentData = GameManager.load_item_by_id(item_id)
		if item != null:
			GameManager.add_inventory_item(item)
			msg_parts.append("Você encontrou: %s!\n%s" % [item.nome, item.descricao])
	if gold_reward > 0:
		GameManager.add_gold(gold_reward)
		msg_parts.append("Você encontrou +%d G! (Ouro total: %d G)" % [gold_reward, GameManager.gold])

	if msg_parts.is_empty():
		msg_parts.append("O baú estava vazio.")
	EventBus.notification_requested.emit("Baú do Tesouro", "\n".join(msg_parts))


func _find_node_by_name(root: Node, target_name: String) -> Node:
	if target_name in root.name:
		return root
	for c: Node in root.get_children():
		var found: Node = _find_node_by_name(c, target_name)
		if found != null:
			return found
	return null


func _on_body_entered(body: Node3D) -> void:
	if body is Player:
		_player_near = true


func _on_body_exited(body: Node3D) -> void:
	if body is Player:
		_player_near = false
