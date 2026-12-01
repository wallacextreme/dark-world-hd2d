class_name TerroHazardZone
extends Area3D

signal hazard_triggered(dmg_amount: int)

var hazard_tag: String = "abyss_hazard"
var _ring_mat: StandardMaterial3D = null
var _player_inside: bool = false
var _cycle_t: float = 0.0
var _cooldown: float = 0.0


func setup(p_tag: String, tint: Color) -> void:
	hazard_tag = p_tag
	name = "TerroHazard_%s" % p_tag

	var cs: CollisionShape3D = CollisionShape3D.new()
	var cyl: CylinderShape3D = CylinderShape3D.new()
	cyl.radius = 1.65
	cyl.height = 1.2
	cs.shape = cyl
	cs.position = Vector3(0.0, 0.6, 0.0)
	add_child(cs)

	var mi: MeshInstance3D = MeshInstance3D.new()
	var disc: CylinderMesh = CylinderMesh.new()
	disc.top_radius = 1.65
	disc.bottom_radius = 1.65
	disc.height = 0.04
	mi.mesh = disc
	mi.position = Vector3(0.0, 0.025, 0.0)
	_ring_mat = StandardMaterial3D.new()
	_ring_mat.albedo_color = Color(tint.r, tint.g, tint.b, 0.35)
	_ring_mat.emission_enabled = true
	_ring_mat.emission = tint
	_ring_mat.emission_energy_multiplier = 0.7
	_ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mi.material_override = _ring_mat
	add_child(mi)

	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _on_body_entered(body: Node3D) -> void:
	if body is Player:
		_player_inside = true


func _on_body_exited(body: Node3D) -> void:
	if body is Player:
		_player_inside = false


func _process(delta: float) -> void:
	if _cooldown > 0.0:
		_cooldown = maxf(0.0, _cooldown - delta)
	_cycle_t = fmod(_cycle_t + delta, 3.2)
	var is_warning: bool = _cycle_t >= 1.8 and _cycle_t < 2.5
	var is_active: bool = _cycle_t >= 2.5
	if _ring_mat != null:
		if is_active:
			_ring_mat.emission_energy_multiplier = 2.4
			_ring_mat.albedo_color.a = 0.68
		elif is_warning:
			_ring_mat.emission_energy_multiplier = 1.4
			_ring_mat.albedo_color.a = 0.48
		else:
			_ring_mat.emission_energy_multiplier = 0.45
			_ring_mat.albedo_color.a = 0.25

	if _player_inside and is_active and _cooldown <= 0.0 and GameManager.can_player_move():
		_cooldown = 2.4
		_apply_hazard_chip()


func _apply_hazard_chip() -> void:
	var max_chip: int = 0
	for c: CharacterData in GameManager.party:
		var cur_hp: int = GameManager.get_hero_hp(c)
		if cur_hp > 1:
			var chip: int = maxi(1, int(float(c.max_hp) * 0.08))
			var new_hp: int = maxi(1, cur_hp - chip)
			GameManager.set_hero_hp(c, new_hp)
			max_chip = maxi(max_chip, cur_hp - new_hp)
	AudioManager.play_sfx("hit_normal")
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam != null and cam.has_method("add_trauma"):
		cam.call("add_trauma", 0.25)
	hazard_triggered.emit(max_chip)
