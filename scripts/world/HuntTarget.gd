extends Node3D

var contract:Dictionary
var enemy:EnemyData
var manager:Node
var sprite:=Sprite3D.new()
var prompt:=Label3D.new()
var tick:=0.
var idle_row:=0
var move_row:=0

func _ready() -> void:
	var sheet:=AssetManifest.get_entry(enemy.sprite_key)
	sprite.texture=AssetManifest.load_sprite_texture(enemy.sprite_key)
	sprite.hframes=int(sheet.get("hframes",4))
	sprite.vframes=int(sheet.get("vframes",5))
	idle_row=int(sheet.get("rows",{}).get("idle",0))
	move_row=int(sheet.get("rows",{}).get("move",idle_row))
	sprite.pixel_size=2.55/float(sheet.get("frame_h",128))
	sprite.position.y=1.27
	sprite.texture_filter=BaseMaterial3D.TEXTURE_FILTER_NEAREST
	sprite.billboard=BaseMaterial3D.BILLBOARD_FIXED_Y
	sprite.alpha_cut=SpriteBase3D.ALPHA_CUT_DISCARD
	sprite.modulate=Color(contract.color).lerp(Color.WHITE,.56)
	add_child(sprite)
	preload("res://scripts/world/SpriteLighting.gd").ground_sprite(sprite)
	var glow:=OmniLight3D.new()
	glow.position.y=1.14
	glow.light_color=Color(contract.color)
	glow.light_energy=1.92
	glow.omni_range=3.65
	add_child(glow)
	prompt.position.y=2.67
	prompt.pixel_size=.007
	prompt.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	prompt.font_size=24
	prompt.outline_size=7
	prompt.modulate=Color("#ffdb84")
	prompt.visibility_range_end=16.
	add_child(prompt)
	GameManager.register_interactable(self)

func _exit_tree() -> void:
	GameManager.unregister_interactable(self)

func is_interactable_available() -> bool:
	return GameManager.can_player_move() and contract.status==QuestManager.Status.ACTIVE

func _process(delta:float) -> void:
	visible=contract.status==QuestManager.Status.ACTIVE and GameManager.current_state in [GameManager.GameState.EXPLORATION,GameManager.GameState.MENU]
	if not visible: return
	tick+=delta
	var nearby:=GameManager.active_interactable==self
	var row:=move_row if nearby else idle_row
	sprite.frame=row*sprite.hframes+int(tick*(7.5 if nearby else 4.5))%sprite.hframes
	prompt.text="◆ %s • %s"%[contract.rank,contract.title]+("\n[Enter / Clique] Caçar" if nearby else "")

func interact() -> void:
	if is_interactable_available():
		manager.start_hunt(enemy)

