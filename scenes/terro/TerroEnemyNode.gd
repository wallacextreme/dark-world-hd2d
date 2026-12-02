class_name TerroEnemyNode
extends Area3D

signal encounter_triggered(node: TerroEnemyNode)

var encounter_id: String = ""
var enemy_ids: Array[String] = []
var is_boss: bool = false
var display_name: String = "Guardião"

var _sprite: Sprite3D = null
var _prompt_label: Label3D = null
var _manifest_entry: Dictionary = {}
var _anim_t: float = 0.0
var _anim_f: int = 0
var _defeated: bool = false


func setup(p_id: String, p_enemy_ids: Array[String], p_is_boss: bool, p_name: String) -> void:
	encounter_id = p_id
	enemy_ids = p_enemy_ids.duplicate()
	is_boss = p_is_boss
	display_name = p_name
	name = "TerroEnemy_%s" % p_id

	var cs: CollisionShape3D = CollisionShape3D.new()
	var shp: BoxShape3D = BoxShape3D.new()
	shp.size = Vector3(2.8, 2.6, 2.8) if is_boss else Vector3(2.0, 2.0, 2.0)
	cs.shape = shp
	cs.position = Vector3(0.0, 1.2, 0.0)
	add_child(cs)

	var raw_id: String = enemy_ids[0] if not enemy_ids.is_empty() else "soldado_imperial"
	var lead_key: String = raw_id
	var res_path: String = "res://resources/enemies/%s.tres" % raw_id
	if ResourceLoader.exists(res_path):
		var ed: EnemyData = ResourceLoader.load(res_path) as EnemyData
		if ed != null and not ed.sprite_key.is_empty():
			lead_key = ed.sprite_key
	_manifest_entry = AssetManifest.get_entry(lead_key)
	_sprite = Sprite3D.new()
	_sprite.texture = AssetManifest.load_sprite_texture(lead_key)
	_sprite.hframes = int(_manifest_entry.get("hframes", 4))
	_sprite.vframes = int(_manifest_entry.get("vframes", 4))
	_sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	_sprite.shaded = true
	_sprite.double_sided = true
	_sprite.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	_sprite.alpha_scissor_threshold = 0.5
	_sprite.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	var fh: float = float(_manifest_entry.get("frame_h", 128 if is_boss else 64))
	_sprite.pixel_size = 0.028 if is_boss else 0.032
	_sprite.offset = Vector2(0.0, fh * 0.5)
	_sprite.frame = 0
	add_child(_sprite)

	if is_boss:
		var aura: OmniLight3D = OmniLight3D.new()
		aura.position = Vector3(0.0, 2.0, 0.6)
		aura.light_color = Color("#ffd480")
		aura.light_energy = 2.0
		aura.omni_range = 6.5
		aura.shadow_enabled = false
		add_child(aura)

	_prompt_label = Label3D.new()
	_prompt_label.text = ("[Enter / Clique] Desafiar %s" % display_name) if is_boss else ("[Enter / Clique] Enfrentar %s" % display_name)
	_prompt_label.position = Vector3(0.0, 3.6 if is_boss else 2.25, 0.0)
	_prompt_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_prompt_label.pixel_size = 0.0085
	_prompt_label.font_size = 24
	_prompt_label.outline_size = 6
	_prompt_label.no_depth_test = true
	_prompt_label.render_priority = 10
	_prompt_label.modulate = Color("#ff8a80") if is_boss else Color("#fff4cf")
	_prompt_label.visible = false
	add_child(_prompt_label)


func _ready() -> void:
	GameManager.register_interactable(self)


func _exit_tree() -> void:
	GameManager.unregister_interactable(self)


func is_interactable_available() -> bool:
	return not _defeated


func _process(delta: float) -> void:
	if _sprite != null and not _defeated:
		_anim_t += delta * 3.5
		if _anim_t >= 1.0:
			_anim_t -= 1.0
			_anim_f = (_anim_f + 1) % maxi(_sprite.hframes, 1)
			_sprite.frame = _anim_f
	if _prompt_label != null:
		_prompt_label.visible = (
			not _defeated
			and GameManager.current_state == GameManager.GameState.EXPLORATION
			and not GameManager.popup_open
			and GameManager.active_interactable == self
		)


func interact() -> void:
	if _defeated:
		return
	AudioManager.play_sfx("ui_confirm")
	encounter_triggered.emit(self)
