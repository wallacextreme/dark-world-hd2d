extends Node3D
class_name BossSkillSequencer

@onready var anim_player: AnimationPlayer = $AnimPlayer

var _arena: Node3D = null
var _boss: CombatantNode = null
var _ult_atk: EnemyAttackData = null
var _targets: Array[Vector3] = []
var _camera: Node = null
var _hud: Node = null
var _on_impact: Callable = Callable()
var _centroid: Vector3 = Vector3.ZERO
var _vfx_color: Color = Color(1.0, 0.32, 0.20)
var _impact_fired: bool = false


func _exit_tree() -> void:
	if anim_player != null and anim_player.is_playing():
		anim_player.stop()
	if _boss != null and is_instance_valid(_boss) and _boss.has_method("set_rim_aura"):
		_boss.call("set_rim_aura", 0.0)


func play_ultimate(
	arena: Node3D,
	boss: CombatantNode,
	ult_atk: EnemyAttackData,
	target_positions: Array[Vector3],
	camera: Node,
	hud: Node,
	on_impact: Callable
) -> void:
	_arena = arena
	_boss = boss
	_ult_atk = ult_atk
	_targets = target_positions.duplicate()
	_camera = camera
	_hud = hud
	_on_impact = on_impact
	_impact_fired = false

	if not _targets.is_empty():
		var sum_pos: Vector3 = Vector3.ZERO
		for pt: Vector3 in _targets:
			sum_pos += pt
		_centroid = sum_pos / float(_targets.size())
	elif is_instance_valid(_arena):
		_centroid = _arena.global_position

	if _ult_atk != null:
		_vfx_color = EnemyVFXLibrary.get_preset_meta(_ult_atk.vfx_id).get("color", Color(1.0, 0.32, 0.20))

	if anim_player == null or not is_inside_tree():
		if _on_impact.is_valid():
			_on_impact.call()
		queue_free()
		return

	var anim: Animation = Animation.new()
	anim.length = 1.70
	var track_idx: int = anim.add_track(Animation.TYPE_METHOD)
	anim.track_set_path(track_idx, NodePath("."))
	anim.track_insert_key(track_idx, 0.00, {"method": &"call_boss_windup", "args": []})
	anim.track_insert_key(track_idx, 0.45, {"method": &"call_spawn_telegraph", "args": []})
	anim.track_insert_key(track_idx, 0.90, {"method": &"call_trigger_vfx_3d", "args": []})
	anim.track_insert_key(track_idx, 1.15, {"method": &"call_apply_impact", "args": []})
	anim.track_insert_key(track_idx, 1.65, {"method": &"call_restore_camera", "args": []})

	var lib: AnimationLibrary = AnimationLibrary.new()
	lib.add_animation(&"boss_ultimate", anim)
	if anim_player.has_animation_library(&""):
		anim_player.remove_animation_library(&"")
	anim_player.add_animation_library(&"", lib)
	anim_player.play(&"boss_ultimate")

	await anim_player.animation_finished
	if not _impact_fired and _on_impact.is_valid():
		_impact_fired = true
		_on_impact.call()
	if is_instance_valid(self):
		queue_free()


func call_boss_windup() -> void:
	if not is_instance_valid(_boss) or not is_instance_valid(_arena):
		return
	var ult_title: String = ""
	if _ult_atk != null:
		ult_title = _ult_atk.telegraph_banner if not _ult_atk.telegraph_banner.is_empty() else ("%s: %s!" % [_boss.combatant_name.to_upper(), _ult_atk.nome])
	else:
		ult_title = "%s: CANHAO DO ETER!" % _boss.combatant_name.to_upper()
	if _hud != null and is_instance_valid(_hud) and _hud.has_method("show_phase_banner"):
		_hud.call("show_phase_banner", ult_title, Color("#ff6644"))
	_boss.play_state("windup")
	_boss.set_rim_aura(2.2, _vfx_color)
	if _camera != null and is_instance_valid(_camera) and _camera.has_method("trigger_action_focus"):
		_camera.call("trigger_action_focus", _boss.get_center_world_pos(), 1.15, 0.55)


func call_spawn_telegraph() -> void:
	if not is_instance_valid(_boss) or not is_instance_valid(_arena):
		return
	if AudioManager != null:
		AudioManager.play_sfx("boss_charge")
	VFXController.play_effect(_arena, "spell_buff", _centroid, _centroid, 2, {
		"core_color": _vfx_color.lightened(0.35),
		"edge_color": _vfx_color,
		"play_sfx": false,
		"force_shadow": false,
		"duration": 0.48,
	})


func call_trigger_vfx_3d() -> void:
	if not is_instance_valid(_boss) or not is_instance_valid(_arena):
		return
	var origin: Vector3 = _boss.get_center_world_pos() + Vector3(0.9, 0.2, 0.0)
	if _ult_atk != null:
		_boss.play_state(_ult_atk.anim_state)
		EnemyVFXLibrary.play_preset(_arena, _ult_atk.vfx_id, origin, _targets, _camera, _ult_atk.sfx_id, _ult_atk.power_multiplier, 3)
	else:
		_boss.play_anim("attack")
		SpellVFX.play_boss_aether_cannon(_arena, origin, _targets, _camera)
	if _camera != null and is_instance_valid(_camera) and _camera.has_method("trigger_screen_shake"):
		_camera.call("trigger_screen_shake", 0.38, 0.35)


func call_apply_impact() -> void:
	if _impact_fired:
		return
	_impact_fired = true
	if _on_impact.is_valid():
		_on_impact.call()


func call_restore_camera() -> void:
	if is_instance_valid(_boss):
		_boss.set_rim_aura(0.0)
		if not _boss.is_dead:
			_boss.play_state("idle")
	if is_instance_valid(_arena) and _camera != null and is_instance_valid(_camera) and _camera.has_method("transition_to_battle"):
		var cam_anchor: Marker3D = _arena.get_node_or_null("BattleCameraAnchor") as Marker3D
		if cam_anchor != null:
			_camera.call("transition_to_battle", cam_anchor.global_position, _arena.global_position + Vector3(0.0, 1.35, 0.0), 36.0, 0.40)
