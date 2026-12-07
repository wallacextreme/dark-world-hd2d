class_name CombatantNode
extends Node3D

@onready var sprite_mesh: MeshInstance3D = $SpriteMesh

var is_hero: bool = true
var hero_data: CharacterData = null
var enemy_data: EnemyData = null

var combatant_name: String = ""
var max_hp: int = 100
var current_hp: int = 100
var max_mp: int = 40
var current_mp: int = 40

var atb: float = 0.0
var limit_gauge: float = 0.0
var shields: int = 0
var max_shields: int = 0
var is_broken: bool = false
var is_defending: bool = false
var is_dead: bool = false

var is_boss: bool = false
var boss_phase: int = 1
var is_charging_ultimate: bool = false
var active_weaknesses: Array[EquipmentData.Element] = []
var speed_multiplier: float = 1.0
var def_buff_turns: int = 0
var atk_buff_turns: int = 0
var def_debuff_turns: int = 0
var status_burn_turns: int = 0
var status_poison_turns: int = 0
var status_regen_turns: int = 0

var boost_points: int = 1
var selected_boost: int = 0
var spent_bp_last_turn: bool = false

var home_position: Vector3 = Vector3.ZERO

var _shader_mat: ShaderMaterial = null
var _manifest_entry: Dictionary = {}
var _current_anim: String = "idle"
var _anim_timer: float = 0.0
var _anim_frame: int = 0
var _manual_override: bool = false
var _base_flip_h: bool = false
var _base_pixel_size: float = 0.035
var _quad_height: float = 2.0
var _boost_aura_mesh: MeshInstance3D = null
var _boost_light: OmniLight3D = null
var _status_aura: StatusAuraVisual = null
var active_status_visual: String = "NONE"

# Berserker / Barbarian Hero State
var is_berserker_active: bool = false
var berserker_turns: int = 0
var berserker_stacks: int = 0
var berserker_multiplier: float = 1.0
var berserker_guts_available: bool = false
var taunt_turns: int = 0
var fury_shield_hp: int = 0
var skill_cooldowns: Dictionary = {}


func setup_hero(data: CharacterData, start_pos: Vector3) -> void:
	is_hero = true
	is_boss = false
	boss_phase = 1
	is_charging_ultimate = false
	speed_multiplier = 1.0
	def_buff_turns = 0
	atk_buff_turns = 0
	def_debuff_turns = 0
	status_burn_turns = 0
	status_poison_turns = 0
	status_regen_turns = 0
	is_berserker_active = false
	berserker_turns = 0
	berserker_stacks = 0
	berserker_multiplier = 1.0
	berserker_guts_available = false
	taunt_turns = 0
	fury_shield_hp = 0
	skill_cooldowns.clear()
	refresh_status_visuals()
	boost_points = 1
	selected_boost = 0
	spent_bp_last_turn = false
	active_weaknesses.clear()
	hero_data = data
	combatant_name = data.nome
	max_hp = data.max_hp
	current_hp = GameManager.get_hero_hp(data)
	max_mp = data.max_mp
	current_mp = GameManager.get_hero_mp(data)
	atb = randf_range(15.0, 35.0)
	limit_gauge = 0.0
	is_dead = current_hp <= 0
	home_position = start_pos
	global_position = start_pos
	_base_flip_h = true  # Heroes on the right face left toward enemies
	_configure_visual(data.sprite_key, 0.031)


func setup_enemy(data: EnemyData, start_pos: Vector3) -> void:
	is_hero = false
	enemy_data = data
	is_boss = data.is_boss
	boss_phase = 1
	is_charging_ultimate = false
	speed_multiplier = 1.0
	def_buff_turns = 0
	atk_buff_turns = 0
	def_debuff_turns = 0
	status_burn_turns = 0
	status_poison_turns = 0
	status_regen_turns = 0
	is_berserker_active = false
	berserker_turns = 0
	berserker_stacks = 0
	berserker_multiplier = 1.0
	berserker_guts_available = false
	taunt_turns = 0
	fury_shield_hp = 0
	skill_cooldowns.clear()
	refresh_status_visuals()
	boost_points = 1
	selected_boost = 0
	spent_bp_last_turn = false
	active_weaknesses = data.weaknesses.duplicate()
	combatant_name = data.nome
	max_hp = data.max_hp
	current_hp = data.max_hp
	max_mp = 0
	current_mp = 0
	max_shields = data.max_shields
	shields = data.max_shields
	atb = randf_range(5.0, 20.0)
	is_broken = false
	is_dead = false
	home_position = start_pos
	global_position = start_pos
	_base_flip_h = false  # Enemies on the left face right toward heroes
	var ps: float = 0.0335 * (data.boss_scale_multiplier / 2.6) if is_boss else (0.034 if data.sprite_key == "lobo_magitek" else 0.035)
	_configure_visual(data.sprite_key, ps)
	if is_boss:
		set_emissive_tint(data.emissive_phase1_color, 1.45)


func _configure_visual(sprite_key: String, pixel_size: float) -> void:
	_base_pixel_size = pixel_size
	_manifest_entry = AssetManifest.get_entry(sprite_key)
	var fw: float = float(_manifest_entry.get("frame_w", 64))
	var fh: float = float(_manifest_entry.get("frame_h", 64))
	var effective_ps: float = pixel_size * (128.0 / fw) if (is_boss and fw > 128.0) else pixel_size
	var q: QuadMesh = QuadMesh.new()
	q.size = Vector2(fw * effective_ps, fh * effective_ps)
	_quad_height = q.size.y
	sprite_mesh.mesh = q
	sprite_mesh.position = Vector3(0.0, q.size.y * 0.5, 0.0)
	sprite_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON

	_shader_mat = ShaderMaterial.new()
	_shader_mat.shader = load("res://shaders/sprite_flash.gdshader") as Shader
	_shader_mat.set_shader_parameter("albedo_tex", AssetManifest.load_sprite_texture(sprite_key))
	var em_tex: Texture2D = AssetManifest.load_emissive_texture(sprite_key)
	_shader_mat.set_shader_parameter("has_emissive", em_tex != null)
	if em_tex != null:
		_shader_mat.set_shader_parameter("emissive_tex", em_tex)
	var norm_tex: Texture2D = AssetManifest.load_normal_texture(sprite_key)
	_shader_mat.set_shader_parameter("has_normal_map", norm_tex != null)
	if norm_tex != null:
		_shader_mat.set_shader_parameter("normal_tex", norm_tex)
	_shader_mat.set_shader_parameter("hframes", int(_manifest_entry.get("hframes", 4)))
	_shader_mat.set_shader_parameter("vframes", int(_manifest_entry.get("vframes", 5)))
	_shader_mat.set_shader_parameter("cell_pixels", fw)
	_shader_mat.set_shader_parameter("flip_h", _base_flip_h)
	_shader_mat.set_shader_parameter("full_billboard", GameManager.camera_mode == GameManager.CameraMode.TOP_DOWN)
	_shader_mat.set_shader_parameter("current_frame", 0)
	sprite_mesh.material_override = _shader_mat
	if not EventBus.camera_mode_changed.is_connected(_on_camera_mode_changed):
		EventBus.camera_mode_changed.connect(_on_camera_mode_changed)


func swap_sprite_sheet(new_sprite_key: String) -> void:
	## Swap active spritesheet (e.g., Phase-2 boss metamorphosis) while preserving current combatant height.
	_configure_visual(new_sprite_key, _base_pixel_size)
	_anim_frame = 0
	play_state(_current_anim)


func _on_camera_mode_changed(mode_int: int, _yaw_deg: float) -> void:
	if _shader_mat != null:
		_shader_mat.set_shader_parameter("full_billboard", (mode_int as GameManager.CameraMode) == GameManager.CameraMode.TOP_DOWN)


func _process(delta: float) -> void:
	if _shader_mat == null or _manual_override:
		return
	if is_dead and _current_anim != "death":
		return
	var row_idx: int = _resolve_anim_row(_current_anim)
	var hframes: int = maxi(int(_manifest_entry.get("hframes", 4)), 1)
	var fps: float = _state_fps(_current_anim)
	_anim_timer += delta * fps
	if _anim_timer >= 1.0:
		_anim_timer -= 1.0
		if _current_anim == "death":
			_anim_frame = mini(_anim_frame + 1, hframes - 1)
		else:
			_anim_frame = (_anim_frame + 1) % hframes
	_shader_mat.set_shader_parameter("current_frame", row_idx * hframes + _anim_frame)


func _resolve_anim_row(anim_name: String) -> int:
	var rows: Dictionary = _manifest_entry.get("rows", {"idle": 0})
	if rows.has(anim_name):
		return int(rows[anim_name])
	match anim_name:
		"move":
			return int(rows.get("walk", 0))
		"windup":
			return int(rows.get("charge", rows.get("cast", 0)))
		"attack_phys":
			return int(rows.get("attack", 0))
		"attack_magic":
			return int(rows.get("cast", rows.get("attack", 0)))
		"charge":
			return int(rows.get("windup", rows.get("cast", 0)))
		_:
			return int(rows.get("idle", 0))


func _state_fps(anim_name: String) -> float:
	match anim_name:
		"move", "walk":
			return 7.5
		"windup", "charge":
			return 7.0
		"attack_phys", "attack":
			return 10.0
		"attack_magic", "cast":
			return 9.0
		"hit":
			return 8.0
		"death":
			return 7.0
		_:
			return 4.5


func play_anim(anim_name: String) -> void:
	_manual_override = false
	if _current_anim == anim_name:
		return
	_current_anim = anim_name
	_anim_frame = 0
	_anim_timer = 0.0
	if _shader_mat != null:
		var hframes: int = maxi(int(_manifest_entry.get("hframes", 4)), 1)
		_shader_mat.set_shader_parameter("current_frame", _resolve_anim_row(anim_name) * hframes)


func play_state(state_name: String) -> void:
	play_anim(state_name)


func set_manual_frame(row: int, col: int) -> void:
	_manual_override = true
	if _shader_mat == null:
		return
	var hframes: int = maxi(int(_manifest_entry.get("hframes", 4)), 1)
	var vframes: int = maxi(int(_manifest_entry.get("vframes", 4)), 1)
	var rc: int = clampi(row, 0, vframes - 1)
	var cc: int = clampi(col, 0, hframes - 1)
	_shader_mat.set_shader_parameter("current_frame", rc * hframes + cc)


func get_manifest_entry() -> Dictionary:
	return _manifest_entry.duplicate(true)


func get_speed() -> float:
	if is_hero and hero_data != null:
		var spd: float = float(hero_data.get_total_velocidade())
		if is_berserker_active:
			spd *= berserker_multiplier
		return spd
	if not is_hero and enemy_data != null:
		return float(enemy_data.velocidade) * speed_multiplier
	return 15.0


func get_attack() -> int:
	var base_atk: int = 15
	if is_hero and hero_data != null:
		base_atk = hero_data.get_total_ataque()
		if is_berserker_active:
			base_atk = int(round(float(base_atk) * berserker_multiplier))
	elif not is_hero and enemy_data != null:
		base_atk = enemy_data.ataque
	if atk_buff_turns > 0:
		return int(ceil(float(base_atk) * 1.25))
	return base_atk


func get_magic() -> int:
	if is_hero and hero_data != null:
		var mag: int = hero_data.get_total_magia()
		if is_berserker_active:
			mag = int(round(float(mag) * berserker_multiplier))
		return mag
	if not is_hero and enemy_data != null:
		return enemy_data.magia
	return 15


func get_defense() -> int:
	var base_def: int = 10
	if is_hero and hero_data != null:
		base_def = hero_data.get_total_defesa()
		if is_berserker_active:
			base_def = int(round(float(base_def) * berserker_multiplier))
	elif not is_hero and enemy_data != null:
		base_def = enemy_data.defesa
	var mult: float = 1.0
	if def_buff_turns > 0:
		mult *= 1.35
	if def_debuff_turns > 0:
		mult *= 0.75
	return maxi(1, int(round(float(base_def) * mult)))


func get_crit_chance() -> float:
	var lv: int = hero_data.level if (is_hero and hero_data != null) else 1
	var base_crit: float = 0.08 + 0.002 * float(maxi(0, lv - 1))
	if is_berserker_active:
		base_crit *= berserker_multiplier
	return clampf(base_crit, 0.05, 0.75)


func get_skill_cooldown(skill_id: String) -> int:
	return int(skill_cooldowns.get(skill_id, 0))


func set_skill_cooldown(skill_id: String, turns: int) -> void:
	if turns <= 0:
		skill_cooldowns.erase(skill_id)
	else:
		skill_cooldowns[skill_id] = turns


func recalculate_berserker_state() -> void:
	if not is_berserker_active or is_dead:
		berserker_stacks = 0
		berserker_multiplier = 1.0
		return
	if current_hp <= 1:
		berserker_stacks = 10
	else:
		var hp_ratio: float = clampf(float(current_hp) / maxf(1.0, float(max_hp)), 0.0, 1.0)
		berserker_stacks = clampi(int(floor((1.0 - hp_ratio) * 10.0)), 0, 9)
	berserker_multiplier = 1.0 + float(berserker_stacks) * 0.10
	var em_energy: float = 1.5 + float(berserker_stacks) * 0.35
	set_emissive_tint(Color(1.0, 0.32, 0.16, 1.0), em_energy)
	set_rim_aura(0.85 + float(berserker_stacks) * 0.24, Color(1.0, 0.28, 0.14, 1.0))


func enter_berserker(duration_turns: int = 4) -> void:
	is_berserker_active = true
	berserker_turns = maxi(berserker_turns, duration_turns)
	berserker_guts_available = true
	def_debuff_turns = 0
	if hero_data != null and hero_data.sprite_key == "wallace":
		swap_sprite_sheet("wallace_berserker")
	recalculate_berserker_state()
	refresh_status_visuals()


func exit_berserker() -> void:
	if not is_berserker_active:
		return
	is_berserker_active = false
	berserker_turns = 0
	berserker_stacks = 0
	berserker_multiplier = 1.0
	berserker_guts_available = false
	if hero_data != null and not hero_data.sprite_key.is_empty():
		swap_sprite_sheet(hero_data.sprite_key)
	set_emissive_tint(Color.WHITE, 1.0)
	set_rim_aura(0.0)
	refresh_status_visuals()


func on_enemy_killed() -> void:
	if is_berserker_active:
		berserker_turns += 1


func tick_buffs() -> void:
	if def_buff_turns > 0:
		def_buff_turns -= 1
	if atk_buff_turns > 0:
		atk_buff_turns -= 1
	if def_debuff_turns > 0:
		def_debuff_turns -= 1
	if status_burn_turns > 0:
		status_burn_turns -= 1
	if status_poison_turns > 0:
		status_poison_turns -= 1
	if status_regen_turns > 0:
		status_regen_turns -= 1
	if taunt_turns > 0:
		taunt_turns -= 1
	for cd_key: String in skill_cooldowns.keys():
		var next_cd: int = int(skill_cooldowns[cd_key]) - 1
		if next_cd <= 0:
			skill_cooldowns.erase(cd_key)
		else:
			skill_cooldowns[cd_key] = next_cd
	if is_berserker_active:
		berserker_turns -= 1
		if berserker_turns <= 0:
			exit_berserker()
			return
		recalculate_berserker_state()
	refresh_status_visuals()


func refresh_status_visuals() -> void:
	var next_key: String = "NONE"
	if not is_dead:
		if is_boss and boss_phase >= 2:
			next_key = "BOSS_OVERDRIVE"
		elif is_berserker_active:
			next_key = "BERSERK"
		elif status_burn_turns > 0:
			next_key = "BURN"
		elif status_poison_turns > 0:
			next_key = "POISON"
		elif def_debuff_turns > 0:
			next_key = "DEF_DEBUFF"
		elif atk_buff_turns > 0:
			next_key = "ATK_BUFF"
		elif def_buff_turns > 0:
			next_key = "DEF_BUFF"
		elif taunt_turns > 0:
			next_key = "TAUNT"
		elif status_regen_turns > 0:
			next_key = "REGEN"
	active_status_visual = next_key
	if next_key == "NONE" and _status_aura == null:
		return
	if _status_aura == null:
		_status_aura = StatusAuraVisual.new()
		_status_aura.name = "StatusAuraVisual"
		_status_aura.set_radius_scale(1.35 if is_boss else 0.85)
		add_child(_status_aura)
	_status_aura.set_status(next_key)


func gain_turn_bp() -> void:
	if spent_bp_last_turn:
		spent_bp_last_turn = false
		return
	boost_points = mini(5, boost_points + 1)


func adjust_selected_boost(delta: int) -> int:
	var max_spend: int = mini(3, boost_points)
	var next_lv: int = clampi(selected_boost + delta, 0, max_spend)
	if next_lv != selected_boost:
		selected_boost = next_lv
		set_boost_visual(selected_boost)
	return selected_boost


func set_boost_visual(level: int) -> void:
	var lv: int = clampi(level, 0, 3)
	if lv <= 0:
		if _boost_aura_mesh != null and is_instance_valid(_boost_aura_mesh):
			_boost_aura_mesh.visible = false
		if _boost_light != null and is_instance_valid(_boost_light):
			_boost_light.visible = false
		if not is_charging_ultimate and limit_gauge < 100.0:
			set_limit_aura(false)
		if is_berserker_active:
			recalculate_berserker_state()
		else:
			set_rim_aura(0.0)
		return

	if AudioManager != null:
		AudioManager.play_sfx("boost_charge_%d" % lv)

	if _boost_aura_mesh == null:
		var shell_m: Mesh = VFXController.extract_mesh("vfx_aura_shell.glb")
		if shell_m != null:
			_boost_aura_mesh = MeshInstance3D.new()
			_boost_aura_mesh.name = "BoostAuraMesh"
			_boost_aura_mesh.mesh = shell_m
			_boost_aura_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var smat: ShaderMaterial = ShaderMaterial.new()
			smat.shader = VFXController.SHADER_EROSION
			smat.set_shader_parameter("erosion_progress", 0.38)
			smat.set_shader_parameter("opacity", 0.36)
			_boost_aura_mesh.material_override = smat
			add_child(_boost_aura_mesh)

	if _boost_light == null:
		_boost_light = OmniLight3D.new()
		_boost_light.name = "BoostAuraLight"
		_boost_light.shadow_enabled = false
		_boost_light.position = Vector3(0.0, 0.9, 0.35)
		add_child(_boost_light)

	var tier_col: Color = Color("#6ad8ff") if lv == 1 else (Color("#f5d061") if lv == 2 else Color("#ff7c2e"))
	if _boost_aura_mesh != null and is_instance_valid(_boost_aura_mesh):
		_boost_aura_mesh.visible = true
		_boost_aura_mesh.scale = Vector3.ONE * (0.72 + 0.14 * float(lv))
		var smat: ShaderMaterial = _boost_aura_mesh.material_override as ShaderMaterial
		if smat != null:
			smat.set_shader_parameter("core_color", tier_col.lightened(0.4))
			smat.set_shader_parameter("edge_color", tier_col)
			smat.set_shader_parameter("hdr_emission", 1.25 + 0.55 * float(lv))
	if _boost_light != null and is_instance_valid(_boost_light):
		_boost_light.visible = true
		_boost_light.light_color = tier_col
		_boost_light.light_energy = 0.8 + 0.75 * float(lv)
		_boost_light.omni_range = 2.6 + 0.6 * float(lv)
	if _shader_mat != null:
		set_rim_aura(1.1 + 0.45 * float(lv), tier_col)
		if limit_gauge < 100.0 and not is_charging_ultimate:
			_shader_mat.set_shader_parameter("aura_color", tier_col)
			_shader_mat.set_shader_parameter("aura_intensity", 0.75 + 0.25 * float(lv))


func get_head_world_pos() -> Vector3:
	return global_position + Vector3(0.0, _quad_height + 0.12, 0.0)


func get_center_world_pos() -> Vector3:
	return global_position + Vector3(0.0, _quad_height * 0.52, 0.0)


func set_emissive_tint(col: Color, strength: float = 2.6) -> void:
	if _shader_mat != null:
		_shader_mat.set_shader_parameter("emissive_tint", col)
		_shader_mat.set_shader_parameter("emissive_strength", strength)


func set_charge_aura(active: bool) -> void:
	if _shader_mat != null:
		_shader_mat.set_shader_parameter("aura_color", Color(1.0, 0.28, 0.18, 1.0) if active else Color(1.0, 0.82, 0.25, 1.0))
		_shader_mat.set_shader_parameter("aura_intensity", 1.45 if active else 0.0)


func enter_phase2() -> void:
	if not is_boss or enemy_data == null or boss_phase >= 2:
		return
	boss_phase = 2
	max_shields = enemy_data.phase2_shields
	shields = max_shields
	if not enemy_data.phase2_weaknesses.is_empty():
		active_weaknesses = enemy_data.phase2_weaknesses.duplicate()
	speed_multiplier = 1.2
	set_broken_state(false)
	set_emissive_tint(Color(1.0, 0.28, 0.16, 1.0), 3.6)
	refresh_status_visuals()


func lunge_toward(target_pos: Vector3, step_dist: float = 0.95) -> void:
	var dir: Vector3 = (target_pos - home_position).normalized()
	var dest: Vector3 = home_position + dir * step_dist
	var tw: Tween = create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "global_position", dest, 0.14)
	await tw.finished


func return_home() -> void:
	var tw: Tween = create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(self, "global_position", home_position, 0.18)
	await tw.finished


func play_telegraph_flash(duration: float = 0.25) -> void:
	if _shader_mat == null:
		return
	_shader_mat.set_shader_parameter("flash_color", Color(1.0, 1.0, 1.0, 1.0))
	_shader_mat.set_shader_parameter("flash_amount", 0.9)
	await get_tree().create_timer(duration).timeout
	if _shader_mat != null:
		_shader_mat.set_shader_parameter("flash_amount", 0.0)


func set_rim_aura(strength: float, color: Color = Color(0.35, 0.78, 1.0, 1.0)) -> void:
	if _shader_mat != null:
		_shader_mat.set_shader_parameter("rim_aura_strength", clampf(strength, 0.0, 4.0))
		_shader_mat.set_shader_parameter("rim_aura_color", color)


func play_hit_flash(color: Color = Color(1.0, 0.25, 0.25, 1.0)) -> void:
	play_anim("hit")
	if _shader_mat != null:
		_shader_mat.set_shader_parameter("hit_flash_color", color)
		_shader_mat.set_shader_parameter("hit_flash_amount", 0.88)
	var shake_x: float = -0.18 if is_hero else 0.18
	var tw: Tween = create_tween()
	tw.tween_property(self, "global_position", home_position + Vector3(shake_x, 0.0, 0.0), 0.07)
	tw.tween_property(self, "global_position", home_position, 0.10)
	await tw.finished
	if _shader_mat != null:
		_shader_mat.set_shader_parameter("hit_flash_amount", 0.0)
	if not is_dead:
		play_anim("charge" if is_charging_ultimate else "idle")


func set_limit_aura(active: bool) -> void:
	if _shader_mat != null:
		_shader_mat.set_shader_parameter("aura_color", Color(1.0, 0.82, 0.25, 1.0))
		_shader_mat.set_shader_parameter("aura_intensity", 1.25 if active else 0.0)


func set_broken_state(broken: bool) -> void:
	is_broken = broken
	if _shader_mat != null:
		_shader_mat.set_shader_parameter("broken_tint", 1.0 if broken else 0.0)


func mark_dead() -> void:
	is_dead = true
	atb = 0.0
	is_berserker_active = false
	berserker_turns = 0
	berserker_stacks = 0
	berserker_multiplier = 1.0
	berserker_guts_available = false
	taunt_turns = 0
	fury_shield_hp = 0
	set_limit_aura(false)
	set_rim_aura(0.0)
	refresh_status_visuals()
	var rows: Dictionary = _manifest_entry.get("rows", {})
	if rows.has("death"):
		play_anim("death")
		await get_tree().create_timer(0.36).timeout
		if not is_instance_valid(self):
			return
	var tw: Tween = create_tween()
	tw.tween_property(sprite_mesh, "scale", Vector3(1.0, 0.05, 1.0), 0.18)
	await tw.finished
	visible = false


func play_boss_collapse() -> void:
	is_dead = true
	atb = 0.0
	is_charging_ultimate = false
	set_charge_aura(false)
	set_rim_aura(0.0)
	refresh_status_visuals()
	var rows: Dictionary = _manifest_entry.get("rows", {})
	if rows.has("death"):
		play_anim("death")
	for i: int in range(4):
		if _shader_mat != null:
			_shader_mat.set_shader_parameter("flash_color", Color(1.0, 0.92, 0.65, 1.0))
			_shader_mat.set_shader_parameter("flash_amount", 0.9 if i % 2 == 0 else 0.2)
		global_position = home_position + Vector3(-0.22 if i % 2 == 0 else 0.22, 0.0, 0.0)
		await get_tree().create_timer(0.11).timeout
	global_position = home_position
	var tw: Tween = create_tween().set_parallel(true)
	tw.tween_property(sprite_mesh, "scale", Vector3(1.15, 0.04, 1.0), 0.35)
	tw.tween_property(sprite_mesh, "position:y", 0.1, 0.35)
	await tw.finished
	visible = false


func revive_full() -> void:
	is_dead = false
	visible = true
	sprite_mesh.scale = Vector3.ONE
	current_hp = max_hp
	current_mp = max_mp
	is_berserker_active = false
	berserker_turns = 0
	berserker_stacks = 0
	berserker_multiplier = 1.0
	taunt_turns = 0
	fury_shield_hp = 0
	if hero_data != null and not hero_data.sprite_key.is_empty():
		_configure_visual(hero_data.sprite_key, _base_pixel_size)
	atb = randf_range(10.0, 30.0)
	is_defending = false
	set_broken_state(false)
	refresh_status_visuals()
	play_anim("idle")


func revive_with_ratio(hp_ratio: float = 0.5) -> int:
	is_dead = false
	visible = true
	sprite_mesh.scale = Vector3.ONE
	var restored: int = maxi(1, int(ceil(float(max_hp) * clampf(hp_ratio, 0.1, 1.0))))
	current_hp = mini(max_hp, restored)
	if is_hero and hero_data != null:
		GameManager.set_hero_hp(hero_data, current_hp)
	atb = randf_range(15.0, 35.0)
	is_defending = false
	set_broken_state(false)
	recalculate_berserker_state()
	refresh_status_visuals()
	play_anim("idle")
	return current_hp
