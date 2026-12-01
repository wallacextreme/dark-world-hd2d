class_name ArenaCrowd
extends Node3D

var _spectators: Array[Dictionary] = []
var _time: float = 0.0
var _cheer_intensity: float = 0.0
var _cheer_timer: float = 0.0


func _ready() -> void:
	_spawn_spectators()
	if not EventBus.enemy_broken.is_connected(_on_exciting_event):
		EventBus.enemy_broken.connect(_on_exciting_event)
	if not EventBus.limit_ready.is_connected(_on_exciting_event):
		EventBus.limit_ready.connect(_on_exciting_event)
	if not EventBus.arena_match_won.is_connected(_on_arena_won):
		EventBus.arena_match_won.connect(_on_arena_won)


func _spawn_spectators() -> void:
	var sprite_keys: Array[String] = ["npc_villager", "npc_guard", "soldado_imperial", "arqueiro_imperial"]
	var tints: Array[Color] = [
		Color(0.95, 0.88, 0.80),
		Color(0.86, 0.90, 0.98),
		Color(0.98, 0.86, 0.78),
		Color(0.88, 0.94, 0.84),
	]

	# Place spectators strictly BEHIND the 1.65m parapet wall, standing directly on top of the 4 bleacher steps:
	# Bleacher steps sit at step tops Y = 1.55, 2.15, 2.75, 3.35.
	var placements: Array[Dictionary] = []

	# North-West Bleacher at (-8.2, 0, -11.0), rot_y = 18 deg
	for i: int in range(6):
		var tier: int = i % 3
		var lx: float = [-1.65, -0.55, 0.55, 1.65, -1.1, 1.1][i]
		var lz: float = -float(tier) * 0.90
		var local_xz: Vector2 = Vector2(lx, lz).rotated(deg_to_rad(-18.0))
		var wy: float = 1.56 + float(tier) * 0.60
		placements.append({"pos": Vector3(-8.2 + local_xz.x, wy, -11.0 + local_xz.y), "tier": tier, "flip": false})

	# North-East Bleacher at (8.2, 0, -11.0), rot_y = -18 deg
	for i: int in range(6):
		var tier: int = i % 3
		var lx: float = [-1.65, -0.55, 0.55, 1.65, -1.1, 1.1][i]
		var lz: float = -float(tier) * 0.90
		var local_xz: Vector2 = Vector2(lx, lz).rotated(deg_to_rad(18.0))
		var wy: float = 1.56 + float(tier) * 0.60
		placements.append({"pos": Vector3(8.2 + local_xz.x, wy, -11.0 + local_xz.y), "tier": tier, "flip": true})

	# West Bleachers (BleacherW & BleacherW2 at X = -12.6, Z = -1.5 & 3.0)
	var side_zs: Array[float] = [-3.2, -2.0, -0.8, 0.6, 1.8, 3.0, 4.2]
	for k: int in range(side_zs.size()):
		var tier_w: int = k % 3
		var wx: float = -(12.6 + float(tier_w) * 0.90)
		var wy_w: float = 1.56 + float(tier_w) * 0.60
		placements.append({"pos": Vector3(wx, wy_w, side_zs[k]), "tier": tier_w, "flip": false})

	# East Bleachers (BleacherE & BleacherE2 at X = +12.6, Z = -1.5 & 3.0)
	for k: int in range(side_zs.size()):
		var tier_e: int = k % 3
		var ex: float = 12.6 + float(tier_e) * 0.90
		var wy_e: float = 1.56 + float(tier_e) * 0.60
		placements.append({"pos": Vector3(ex, wy_e, side_zs[k]), "tier": tier_e, "flip": true})

	for idx: int in range(placements.size()):
		var pl: Dictionary = placements[idx]
		var p: Vector3 = pl["pos"] as Vector3
		var tier: int = int(pl["tier"])
		var skey: String = sprite_keys[idx % sprite_keys.size()]
		var entry: Dictionary = AssetManifest.get_entry(skey)
		var tex: Texture2D = AssetManifest.load_sprite_texture(skey)
		var spr: Sprite3D = Sprite3D.new()
		spr.name = "Spectator_%d" % idx
		spr.texture = tex
		spr.hframes = int(entry.get("hframes", 4))
		spr.vframes = int(entry.get("vframes", 2))
		spr.frame = 0
		spr.pixel_size = 0.029
		spr.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		spr.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		spr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var depth_shade: float = 0.90 - float(tier) * 0.14
		var base_t: Color = tints[idx % tints.size()]
		spr.modulate = Color(base_t.r * depth_shade, base_t.g * depth_shade, base_t.b * depth_shade, 1.0)
		spr.flip_h = bool(pl["flip"])
		spr.position = p + Vector3(0.0, 0.78, 0.0)
		add_child(spr)
		_spectators.append({
			"node": spr,
			"base_y": spr.position.y,
			"phase": float(idx) * 0.67,
		})


func _process(delta: float) -> void:
	_time += delta
	if _cheer_timer > 0.0:
		_cheer_timer = maxf(0.0, _cheer_timer - delta)
		if _cheer_timer <= 0.0:
			_cheer_intensity = 0.0

	var amp: float = 0.05 + _cheer_intensity * 0.20
	var spd: float = 4.2 + _cheer_intensity * 9.5
	for item: Dictionary in _spectators:
		var n: Sprite3D = item["node"] as Sprite3D
		if is_instance_valid(n):
			var bounce: float = absf(sin(_time * spd + float(item["phase"]))) * amp
			n.position.y = float(item["base_y"]) + bounce


func cheer_intense(duration: float = 2.4) -> void:
	_cheer_intensity = 1.0
	_cheer_timer = duration
	AudioManager.play_sfx("crowd_cheer", randf_range(0.95, 1.06), -2.0)


func _on_exciting_event(_arg: Node3D) -> void:
	cheer_intense(2.2)


func _on_arena_won(_tier_id: String, _first_clear: bool) -> void:
	cheer_intense(3.2)
