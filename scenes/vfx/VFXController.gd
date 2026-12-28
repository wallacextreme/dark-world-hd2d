class_name VFXController
extends Node3D

const VFX_SCENE_PATH: String = "res://scenes/vfx/VFXController.tscn"
const MESH_DIR: String = "res://assets/models/vfx"
const VFX_FLIP_DIR: String = "res://assets/vfx"

const SHADER_EROSION: Shader = preload("res://shaders/vfx/vfx_erosion_energy.gdshader")
const SHADER_SLASH: Shader = preload("res://shaders/vfx/vfx_slash_arc.gdshader")
const SHADER_SHATTER: Shader = preload("res://shaders/vfx/vfx_break_shatter.gdshader")
const SHADER_STATUS: Shader = preload("res://shaders/vfx/vfx_status_aura.gdshader")

const BOOST_SCALES: Array[float] = [1.0, 1.22, 1.48, 1.80]
const BOOST_HDR: Array[float] = [1.25, 1.55, 1.85, 2.15]
const BOOST_LIGHT: Array[float] = [2.1, 2.9, 3.8, 4.9]
const BOOST_PARTICLE_MULT: Array[float] = [1.0, 1.35, 1.70, 2.10]

static var _mesh_cache: Dictionary = {}
static var _tex_cache: Dictionary = {}
static var _active_shadow_lights: int = 0
static var _self_scene: PackedScene = null
static var _shared_burst_quad: QuadMesh = null
static var _shared_smoke_quad: QuadMesh = null
static var _pool: Array[VFXController] = []
const MAX_POOL_SIZE: int = 8

@onready var core_mesh: MeshInstance3D = $CoreMesh
@onready var secondary_mesh: MeshInstance3D = $SecondaryMesh
@onready var pixel_flipbook: Sprite3D = $PixelFlipbook
@onready var burst_particles: GPUParticles3D = $BurstParticles
@onready var residual_smoke: GPUParticles3D = $ResidualSmoke
@onready var dynamic_light: OmniLight3D = $DynamicLight
@onready var vfx_animator: AnimationPlayer = $VFXAnimator
@onready var vfx_audio: AudioStreamPlayer3D = $VFXAudio

var _holds_shadow_slot: bool = false
var _core_mat: ShaderMaterial = null
var _sec_mat: ShaderMaterial = null
var _recipe: Dictionary = {}
var _boost: int = 0
var _reusable_anim: Animation = null
var _reusable_lib: AnimationLibrary = null
var _anim_method_track: int = -1


func _exit_tree() -> void:
	_release_shadow_slot()


static func get_active_shadow_light_count() -> int:
	return _active_shadow_lights


func _release_shadow_slot() -> void:
	if _holds_shadow_slot:
		_holds_shadow_slot = false
		_active_shadow_lights = maxi(0, _active_shadow_lights - 1)
	if dynamic_light != null and is_instance_valid(dynamic_light):
		dynamic_light.shadow_enabled = false


static func extract_mesh(glb_filename: String) -> Mesh:
	if _mesh_cache.has(glb_filename):
		return _mesh_cache[glb_filename] as Mesh
	var full_path: String = "%s/%s" % [MESH_DIR, glb_filename]
	if not ResourceLoader.exists(full_path):
		return null
	var packed: PackedScene = load(full_path) as PackedScene
	if packed == null:
		return null
	var root: Node = packed.instantiate()
	var found: Mesh = _find_first_mesh(root)
	root.free()
	if found != null:
		_mesh_cache[glb_filename] = found
	return found


static func _find_first_mesh(node: Node) -> Mesh:
	if node is MeshInstance3D:
		var mi: MeshInstance3D = node as MeshInstance3D
		if mi.mesh != null:
			return mi.mesh
	for child: Node in node.get_children():
		var m: Mesh = _find_first_mesh(child)
		if m != null:
			return m
	return null


static func _load_flipbook(name_no_ext: String) -> Texture2D:
	if name_no_ext.is_empty():
		return null
	if _tex_cache.has(name_no_ext):
		return _tex_cache[name_no_ext] as Texture2D
	var path: String = "%s/%s.png" % [VFX_FLIP_DIR, name_no_ext]
	if not ResourceLoader.exists(path):
		return null
	var tex: Texture2D = load(path) as Texture2D
	if tex != null:
		_tex_cache[name_no_ext] = tex
	return tex


static func clear_pool() -> void:
	for inst: VFXController in _pool:
		if is_instance_valid(inst):
			inst.free()
	_pool.clear()


static func _acquire_instance() -> VFXController:
	while not _pool.is_empty():
		var cand: VFXController = _pool.pop_back()
		if is_instance_valid(cand) and cand.get_parent() == null:
			return cand
	if _self_scene == null and ResourceLoader.exists(VFX_SCENE_PATH):
		_self_scene = load(VFX_SCENE_PATH) as PackedScene
	if _self_scene != null:
		return _self_scene.instantiate() as VFXController
	return null


static func _recycle_instance(ctrl: VFXController) -> void:
	if not is_instance_valid(ctrl):
		return
	ctrl._release_shadow_slot()
	if ctrl.burst_particles != null:
		ctrl.burst_particles.emitting = false
	if ctrl.residual_smoke != null:
		ctrl.residual_smoke.emitting = false
	if ctrl.vfx_animator != null and ctrl.vfx_animator.is_playing():
		ctrl.vfx_animator.stop()
	var par: Node = ctrl.get_parent()
	if par != null:
		par.remove_child(ctrl)
	if _pool.size() < MAX_POOL_SIZE:
		_pool.append(ctrl)
	else:
		ctrl.queue_free()


static func play_effect(
	parent: Node3D,
	preset_id: String,
	origin_pos: Vector3,
	target_pos: Vector3,
	boost_level: int = 0,
	options: Dictionary = {}
) -> void:
	if parent == null or not is_instance_valid(parent) or parent.get_tree() == null:
		return
	var ctrl: VFXController = _acquire_instance()
	if ctrl == null:
		return
	parent.add_child(ctrl)
	await ctrl._execute(preset_id, origin_pos, target_pos, clampi(boost_level, 0, 3), options)


func _execute(
	preset_id: String,
	origin_pos: Vector3,
	target_pos: Vector3,
	boost_level: int,
	options: Dictionary
) -> void:
	_boost = clampi(boost_level, 0, 3)
	_recipe = _get_recipe(preset_id)
	var ultra: bool = GameManager.ultra_graphics if GameManager != null else true
	var scale_mult: float = BOOST_SCALES[_boost] * float(options.get("scale_mult", 1.0))
	var hdr_val: float = BOOST_HDR[_boost]
	var light_e: float = BOOST_LIGHT[_boost] * float(_recipe.get("light_mult", 1.0))
	var duration: float = float(options.get("duration", _recipe.get("duration", 0.44)))

	var core_col: Color = _recipe.get("core_color", Color("#ffd478"))
	var edge_col: Color = _recipe.get("edge_color", Color("#ff5a2a"))
	if options.has("color") and options["color"] is Color:
		edge_col = options["color"] as Color
		core_col = edge_col.lightened(0.45)

	var place_at_origin: bool = bool(_recipe.get("is_beam", false))
	global_position = origin_pos if place_at_origin else target_pos

	# 1. Core Blender 3D mesh + ShaderMaterial
	var mesh_file: String = String(_recipe.get("mesh", "vfx_nova_dome.glb"))
	var loaded_mesh: Mesh = extract_mesh(mesh_file)
	if core_mesh != null and loaded_mesh != null:
		core_mesh.mesh = loaded_mesh
		core_mesh.visible = true
		var shader_kind: String = String(_recipe.get("shader_kind", "erosion"))
		_core_mat = ShaderMaterial.new()
		if shader_kind == "slash":
			_core_mat.shader = SHADER_SLASH
			_core_mat.set_shader_parameter("core_color", core_col)
			_core_mat.set_shader_parameter("edge_color", edge_col)
			_core_mat.set_shader_parameter("hdr_emission", hdr_val)
			_core_mat.set_shader_parameter("swipe_progress", 0.05)
			_core_mat.set_shader_parameter("erosion_progress", 0.0)
			core_mesh.rotation_degrees = Vector3(
				float(options.get("slash_pitch", 18.0)),
				float(options.get("slash_yaw", -25.0)),
				float(options.get("slash_roll", 34.0))
			)
			core_mesh.scale = Vector3.ONE * scale_mult * 0.95
		elif shader_kind == "shatter":
			_core_mat.shader = SHADER_SHATTER
			_core_mat.set_shader_parameter("shard_color", core_col)
			_core_mat.set_shader_parameter("flash_color", edge_col)
			_core_mat.set_shader_parameter("hdr_emission", hdr_val * 1.1)
			_core_mat.set_shader_parameter("shatter_progress", 0.0)
			core_mesh.position = Vector3(0.0, 0.85, 0.0)
			core_mesh.scale = Vector3.ONE * (1.15 * scale_mult)
		else:
			_core_mat.shader = SHADER_EROSION
			_core_mat.set_shader_parameter("core_color", core_col)
			_core_mat.set_shader_parameter("edge_color", edge_col)
			_core_mat.set_shader_parameter("hdr_emission", hdr_val)
			_core_mat.set_shader_parameter("erosion_progress", 0.0)
			_core_mat.set_shader_parameter("opacity", 0.92)
			if bool(_recipe.get("is_beam", false)):
				var beam_dir: Vector3 = target_pos - origin_pos
				var beam_len: float = maxf(0.8, beam_dir.length())
				core_mesh.position = Vector3.ZERO
				if beam_len > 0.05:
					core_mesh.look_at(target_pos, Vector3.UP)
				core_mesh.scale = Vector3(0.75 * scale_mult, 0.75 * scale_mult, beam_len)
			else:
				core_mesh.position = Vector3(0.0, 0.02, 0.0)
				core_mesh.scale = Vector3.ONE * scale_mult
		core_mesh.material_override = _core_mat
	elif core_mesh != null:
		core_mesh.visible = false

	# 2. Secondary Mesh (shockwave ring or rune disc on floor)
	var sec_file: String = String(_recipe.get("secondary_mesh", ""))
	if sec_file.is_empty() and _boost >= 2:
		sec_file = "vfx_shockwave_ring.glb"
	var sec_mesh: Mesh = extract_mesh(sec_file) if not sec_file.is_empty() else null
	if secondary_mesh != null and sec_mesh != null:
		secondary_mesh.mesh = sec_mesh
		secondary_mesh.visible = true
		secondary_mesh.position = (target_pos - global_position) * Vector3(1.0, 0.0, 1.0) + Vector3(0.0, 0.04, 0.0)
		secondary_mesh.scale = Vector3.ONE * (0.65 * scale_mult)
		_sec_mat = ShaderMaterial.new()
		if sec_file == "vfx_rune_disc.glb":
			_sec_mat.shader = SHADER_STATUS
			_sec_mat.set_shader_parameter("aura_color", edge_col)
			_sec_mat.set_shader_parameter("hdr_emission", hdr_val * 0.8)
			_sec_mat.set_shader_parameter("opacity", 0.58)
		else:
			_sec_mat.shader = SHADER_EROSION
			_sec_mat.set_shader_parameter("core_color", core_col)
			_sec_mat.set_shader_parameter("edge_color", edge_col)
			_sec_mat.set_shader_parameter("hdr_emission", hdr_val * 0.85)
			_sec_mat.set_shader_parameter("erosion_progress", 0.15)
		secondary_mesh.material_override = _sec_mat
	elif secondary_mesh != null:
		secondary_mesh.visible = false

	# 3. Pixel-Art Flipbook Sprite3D (Nearest)
	var flip_id: String = String(_recipe.get("flipbook", ""))
	var flip_tex: Texture2D = _load_flipbook(flip_id)
	if pixel_flipbook != null and flip_tex != null:
		pixel_flipbook.texture = flip_tex
		pixel_flipbook.hframes = 6
		pixel_flipbook.vframes = 1
		pixel_flipbook.frame = 0
		pixel_flipbook.position = (target_pos - global_position) + Vector3(0.0, 0.35, 0.0)
		pixel_flipbook.pixel_size = 0.024 * scale_mult
		pixel_flipbook.modulate = Color(1.0, 1.0, 1.0, 1.0)
		pixel_flipbook.visible = true
	elif pixel_flipbook != null:
		pixel_flipbook.visible = false

	# 4. GPUParticles3D (capped <= 64 Ultra, 50% in Leve mode; skip secondary smoke in Leve to cut overdraw)
	var p_mult: float = BOOST_PARTICLE_MULT[_boost] * (1.0 if ultra else 0.5)
	var burst_count: int = clampi(int(round(20.0 * p_mult)), 4, 64)
	_configure_particles(burst_particles, edge_col, core_col, burst_count, 3.8 * scale_mult, 0.36, true)
	if burst_particles != null:
		burst_particles.position = target_pos - global_position + Vector3(0.0, 0.35, 0.0)
	if residual_smoke != null:
		residual_smoke.visible = ultra
		if ultra:
			var smoke_count: int = clampi(int(round(8.0 * p_mult)), 4, 32)
			_configure_particles(residual_smoke, edge_col.darkened(0.35), Color(0.5, 0.5, 0.55, 0.45), smoke_count, 1.6 * scale_mult, 0.44, false)
			residual_smoke.position = target_pos - global_position + Vector3(0.0, 0.20, 0.0)
		else:
			residual_smoke.emitting = false

	# 5. DynamicLight (at most 1 shadow_enabled=true OmniLight3D in Ultra when Lv.3 or shadow requested)
	var wants_shadow: bool = bool(options.get("force_shadow", _boost >= 3 or bool(_recipe.get("allow_shadow", false))))
	if dynamic_light != null:
		dynamic_light.position = target_pos - global_position + Vector3(0.0, 1.25, 0.55)
		dynamic_light.light_color = edge_col.lerp(core_col, 0.35)
		dynamic_light.light_energy = light_e
		dynamic_light.omni_range = 6.2 * scale_mult
		dynamic_light.shadow_bias = 0.05
		dynamic_light.shadow_normal_bias = 0.45
		if ultra and wants_shadow and _active_shadow_lights < 1:
			_active_shadow_lights += 1
			_holds_shadow_slot = true
			dynamic_light.shadow_enabled = true
		else:
			dynamic_light.shadow_enabled = false

	# 6. SFX
	var play_sound: bool = bool(options.get("play_sfx", true))
	var sfx_name: String = String(options.get("sfx_id", _recipe.get("sfx", "")))
	if play_sound and not sfx_name.is_empty():
		var played_3d: bool = false
		var sfx_path: String = "res://assets/audio/%s.wav" % sfx_name
		if vfx_audio != null and ResourceLoader.exists(sfx_path):
			vfx_audio.bus = &"SFX"
			vfx_audio.stream = load(sfx_path) as AudioStream
			vfx_audio.pitch_scale = 1.0 + 0.06 * float(_boost)
			vfx_audio.play()
			played_3d = true
		if not played_3d and AudioManager != null:
			AudioManager.play_sfx(sfx_name, 1.0 + 0.06 * float(_boost))

	# 7. AnimationPlayer with Call Method Track + parallel progress tween
	_setup_animator_track(duration)
	if vfx_animator != null and vfx_animator.has_animation("fx_play"):
		vfx_animator.play("fx_play")

	var tw: Tween = create_tween().set_parallel(true)
	tw.tween_method(_anim_step_progress, 0.0, 1.0, duration)
	if secondary_mesh != null and secondary_mesh.visible:
		tw.tween_property(secondary_mesh, "scale", Vector3.ONE * (1.55 * scale_mult), duration).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	if dynamic_light != null:
		tw.tween_property(dynamic_light, "light_energy", 0.0, duration).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	await tw.finished

	_recycle_instance(self)


func _setup_animator_track(duration: float) -> void:
	if vfx_animator == null:
		return
	var len_sec: float = maxf(0.18, duration)
	var smoke_t: float = minf(duration * 0.42, 0.22)
	if _reusable_anim == null:
		_reusable_lib = AnimationLibrary.new()
		_reusable_anim = Animation.new()
		_anim_method_track = _reusable_anim.add_track(Animation.TYPE_METHOD)
		_reusable_anim.track_set_path(_anim_method_track, NodePath("."))
		_reusable_anim.track_insert_key(_anim_method_track, 0.02, {"method": &"_anim_trigger_burst", "args": []})
		_reusable_anim.track_insert_key(_anim_method_track, smoke_t, {"method": &"_anim_trigger_smoke", "args": []})
		_reusable_lib.add_animation(&"fx_play", _reusable_anim)
		if vfx_animator.has_animation_library(&""):
			vfx_animator.remove_animation_library(&"")
		vfx_animator.add_animation_library(&"", _reusable_lib)
	_reusable_anim.length = len_sec
	_reusable_anim.track_set_key_time(_anim_method_track, 1, smoke_t)


func _anim_trigger_burst() -> void:
	if burst_particles != null and is_instance_valid(burst_particles):
		burst_particles.restart()
		burst_particles.emitting = true


func _anim_trigger_smoke() -> void:
	if residual_smoke != null and is_instance_valid(residual_smoke) and residual_smoke.visible:
		residual_smoke.restart()
		residual_smoke.emitting = true


func _anim_step_progress(t: float) -> void:
	if _core_mat != null:
		var kind: String = String(_recipe.get("shader_kind", "erosion"))
		if kind == "slash":
			_core_mat.set_shader_parameter("swipe_progress", lerpf(0.05, 1.32, clampf(t * 1.35, 0.0, 1.0)))
			_core_mat.set_shader_parameter("erosion_progress", clampf((t - 0.35) / 0.65, 0.0, 1.0))
		elif kind == "shatter":
			_core_mat.set_shader_parameter("shatter_progress", clampf(t, 0.0, 1.0))
		else:
			_core_mat.set_shader_parameter("erosion_progress", clampf(0.14 + t * 0.86, 0.0, 1.0))
			_core_mat.set_shader_parameter("opacity", clampf(1.0 - maxf(0.0, t - 0.68) / 0.32, 0.0, 0.72))
	if _sec_mat != null:
		if _sec_mat.shader == SHADER_STATUS:
			_sec_mat.set_shader_parameter("opacity", clampf((1.0 - t) * 0.62, 0.0, 0.62))
		else:
			_sec_mat.set_shader_parameter("erosion_progress", clampf(t, 0.0, 1.0))
	if pixel_flipbook != null and pixel_flipbook.visible:
		pixel_flipbook.frame = clampi(int(floor(t * 5.99)), 0, 5)
		pixel_flipbook.modulate.a = clampf(1.0 - maxf(0.0, t - 0.72) / 0.28, 0.0, 1.0)


func _configure_particles(
	node: GPUParticles3D,
	col_a: Color,
	col_b: Color,
	count: int,
	speed: float,
	lifetime_sec: float,
	is_burst: bool
) -> void:
	if node == null:
		return
	node.amount = maxi(4, count)
	node.lifetime = lifetime_sec
	node.one_shot = true
	node.explosiveness = 0.90 if is_burst else 0.70

	var pmat: ParticleProcessMaterial = ParticleProcessMaterial.new()
	pmat.direction = Vector3(0.0, 1.0, 0.0)
	pmat.spread = 115.0 if is_burst else 160.0
	pmat.initial_velocity_min = speed * 0.45
	pmat.initial_velocity_max = speed
	pmat.gravity = Vector3(0.0, -5.5 if is_burst else 0.6, 0.0)
	pmat.scale_min = 0.75
	pmat.scale_max = 1.45 if is_burst else 2.0
	var grad: Gradient = Gradient.new()
	grad.set_color(0, Color(col_b.r, col_b.g, col_b.b, 0.95))
	grad.set_color(1, Color(col_a.r, col_a.g, col_a.b, 0.0))
	var gtex: GradientTexture1D = GradientTexture1D.new()
	gtex.gradient = grad
	pmat.color_ramp = gtex
	node.process_material = pmat

	if is_burst:
		if _shared_burst_quad == null:
			_shared_burst_quad = QuadMesh.new()
			_shared_burst_quad.size = Vector2(0.18, 0.18)
			var bm: StandardMaterial3D = StandardMaterial3D.new()
			bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			bm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
			bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			bm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
			bm.vertex_color_use_as_albedo = true
			if ResourceLoader.exists("res://assets/textures/vfx/soft_spark.png"):
				bm.albedo_texture = load("res://assets/textures/vfx/soft_spark.png") as Texture2D
			_shared_burst_quad.material = bm
		node.draw_pass_1 = _shared_burst_quad
	else:
		if _shared_smoke_quad == null:
			_shared_smoke_quad = QuadMesh.new()
			_shared_smoke_quad.size = Vector2(0.34, 0.34)
			var sm: StandardMaterial3D = StandardMaterial3D.new()
			sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			sm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
			sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			sm.blend_mode = BaseMaterial3D.BLEND_MODE_MIX
			sm.vertex_color_use_as_albedo = true
			if ResourceLoader.exists("res://assets/textures/vfx/soft_smoke.png"):
				sm.albedo_texture = load("res://assets/textures/vfx/soft_smoke.png") as Texture2D
			_shared_smoke_quad.material = sm
		node.draw_pass_1 = _shared_smoke_quad


const RECIPES: Dictionary = {
		"fx_claw_rend": {"mesh": "vfx_slash_arc.glb", "secondary_mesh": "", "shader_kind": "slash", "flipbook": "fx_claw_rend", "core_color": Color("#ffcf87"), "edge_color": Color("#ff5b4d"), "duration": 0.34, "sfx": "hit_normal", "allow_shadow": false},
		"fx_heavy_slam": {"mesh": "vfx_shockwave_ring.glb", "secondary_mesh": "vfx_nova_dome.glb", "shader_kind": "erosion", "flipbook": "fx_heavy_slam", "core_color": Color("#ffd98e"), "edge_color": Color("#ff7c2e"), "duration": 0.42, "sfx": "hit_normal", "allow_shadow": false},
		"fx_arrow_volley": {"mesh": "vfx_slash_arc.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "slash", "flipbook": "fx_arrow_volley", "core_color": Color("#e8f0a8"), "edge_color": Color("#8fd8ff"), "duration": 0.36, "sfx": "hit_weakness", "allow_shadow": false},
		"fx_magma_breath": {"mesh": "vfx_nova_dome.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "erosion", "flipbook": "fx_magma_breath", "core_color": Color("#ffcf56"), "edge_color": Color("#ff4b18"), "duration": 0.46, "sfx": "magic_fire", "allow_shadow": true},
		"fx_glacial_spikes": {"mesh": "vfx_ice_cluster.glb", "secondary_mesh": "vfx_rune_disc.glb", "shader_kind": "erosion", "flipbook": "fx_glacial_spikes", "core_color": Color("#e0f8ff"), "edge_color": Color("#48c6ff"), "duration": 0.44, "sfx": "magic_ice", "allow_shadow": true},
		"fx_volt_chain": {"mesh": "vfx_energy_pillar.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "erosion", "flipbook": "fx_volt_chain", "core_color": Color("#fff7b2"), "edge_color": Color("#ffd438"), "duration": 0.40, "sfx": "magic_thunder", "allow_shadow": true},
		"fx_venom_spores": {"mesh": "vfx_vortex_cone.glb", "secondary_mesh": "vfx_rune_disc.glb", "shader_kind": "erosion", "flipbook": "fx_venom_spores", "core_color": Color("#c87aff"), "edge_color": Color("#55e65a"), "duration": 0.45, "sfx": "magic_ice", "allow_shadow": false},
		"fx_abyss_tidal": {"mesh": "vfx_vortex_cone.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "erosion", "flipbook": "fx_abyss_tidal", "core_color": Color("#7affef"), "edge_color": Color("#2d9cff"), "duration": 0.48, "sfx": "magic_ice", "allow_shadow": false},
		"fx_solar_nova": {"mesh": "vfx_nova_dome.glb", "secondary_mesh": "vfx_rune_disc.glb", "shader_kind": "erosion", "flipbook": "fx_solar_nova", "core_color": Color("#fff5c8"), "edge_color": Color("#ffaa22"), "duration": 0.50, "sfx": "phoenix_cry", "allow_shadow": true},
		"fx_aether_beam": {"mesh": "vfx_beam_cylinder.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "erosion", "flipbook": "fx_aether_beam", "is_beam": true, "core_color": Color("#ffffff"), "edge_color": Color("#46d8ff"), "duration": 0.50, "sfx": "boss_ultimate", "allow_shadow": true},
		"fx_shadow_curse": {"mesh": "vfx_vortex_cone.glb", "secondary_mesh": "vfx_rune_disc.glb", "shader_kind": "erosion", "flipbook": "fx_shadow_curse", "core_color": Color("#ff4a8d"), "edge_color": Color("#8b4aff"), "duration": 0.46, "sfx": "boss_roar", "allow_shadow": false},
		"fx_sand_vortex": {"mesh": "vfx_vortex_cone.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "erosion", "flipbook": "fx_sand_vortex", "core_color": Color("#fff0b5"), "edge_color": Color("#d9a24b"), "duration": 0.46, "sfx": "magic_meteor", "allow_shadow": false},
		"fx_celestial_judgment": {"mesh": "vfx_energy_pillar.glb", "secondary_mesh": "vfx_rune_disc.glb", "shader_kind": "erosion", "flipbook": "fx_celestial_judgment", "core_color": Color("#ffffff"), "edge_color": Color("#ffd85e"), "duration": 0.52, "sfx": "magic_meteor", "allow_shadow": true},
		"fx_corrupted_rift": {"mesh": "vfx_energy_pillar.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "erosion", "flipbook": "fx_corrupted_rift", "core_color": Color("#ff88c2"), "edge_color": Color("#9f3bff"), "duration": 0.52, "sfx": "boss_ultimate", "allow_shadow": true},
		"fx_ocular_beam": {"mesh": "vfx_beam_cylinder.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "erosion", "flipbook": "fx_ocular_beam", "is_beam": true, "core_color": Color("#fff0a8"), "edge_color": Color("#ff7b28"), "duration": 0.48, "sfx": "boss_ultimate", "allow_shadow": true},
		"fx_antimagic_cone": {"mesh": "vfx_vortex_cone.glb", "secondary_mesh": "vfx_rune_disc.glb", "shader_kind": "erosion", "flipbook": "fx_antimagic_cone", "core_color": Color("#ffd86b"), "edge_color": Color("#a24bff"), "duration": 0.46, "sfx": "boss_roar", "allow_shadow": false},

		"spell_slash": {"mesh": "vfx_slash_arc.glb", "secondary_mesh": "", "shader_kind": "slash", "flipbook": "fx_claw_rend", "core_color": Color("#fff5df"), "edge_color": Color("#f5d061"), "duration": 0.30, "sfx": "hit_normal", "allow_shadow": false},
		"spell_fire": {"mesh": "vfx_nova_dome.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "erosion", "flipbook": "fx_magma_breath", "core_color": Color("#ffe27a"), "edge_color": Color("#ff5818"), "duration": 0.44, "sfx": "magic_fire", "allow_shadow": true},
		"spell_ice": {"mesh": "vfx_ice_cluster.glb", "secondary_mesh": "vfx_rune_disc.glb", "shader_kind": "erosion", "flipbook": "fx_glacial_spikes", "core_color": Color("#e8fbff"), "edge_color": Color("#48c6ff"), "duration": 0.44, "sfx": "magic_ice", "allow_shadow": true},
		"spell_thunder": {"mesh": "vfx_energy_pillar.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "erosion", "flipbook": "fx_volt_chain", "core_color": Color("#fffbd0"), "edge_color": Color("#ffd840"), "duration": 0.42, "sfx": "magic_thunder", "allow_shadow": true},
		"spell_cure": {"mesh": "vfx_energy_pillar.glb", "secondary_mesh": "vfx_rune_disc.glb", "shader_kind": "erosion", "flipbook": "", "core_color": Color("#e8ffe8"), "edge_color": Color("#5ae88a"), "duration": 0.44, "sfx": "crystal_heal", "allow_shadow": false},
		"spell_buff": {"mesh": "vfx_aura_shell.glb", "secondary_mesh": "vfx_rune_disc.glb", "shader_kind": "erosion", "flipbook": "", "core_color": Color("#fff2b5"), "edge_color": Color("#6ad8ff"), "duration": 0.42, "sfx": "magic_buff", "allow_shadow": false},
		"spell_arcane_storm": {"mesh": "vfx_vortex_cone.glb", "secondary_mesh": "vfx_rune_disc.glb", "shader_kind": "erosion", "flipbook": "", "core_color": Color("#e5f8ff"), "edge_color": Color("#68a8ff"), "duration": 0.48, "sfx": "magic_thunder", "allow_shadow": true},
		"spell_meteor": {"mesh": "vfx_nova_dome.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "erosion", "flipbook": "fx_solar_nova", "core_color": Color("#ffd87a"), "edge_color": Color("#ff3b22"), "duration": 0.54, "sfx": "magic_meteor", "allow_shadow": true},
		"spell_phoenix": {"mesh": "vfx_energy_pillar.glb", "secondary_mesh": "vfx_nova_dome.glb", "shader_kind": "erosion", "flipbook": "fx_solar_nova", "core_color": Color("#fff6cc"), "edge_color": Color("#ff7020"), "duration": 0.54, "sfx": "phoenix_cry", "allow_shadow": true},
		"spell_dagger_rain": {"mesh": "vfx_vortex_cone.glb", "secondary_mesh": "vfx_slash_arc.glb", "shader_kind": "erosion", "flipbook": "fx_arrow_volley", "core_color": Color("#a8ffe2"), "edge_color": Color("#38c8ff"), "duration": 0.42, "sfx": "hit_weakness", "allow_shadow": false},
		"spell_revive": {"mesh": "vfx_energy_pillar.glb", "secondary_mesh": "vfx_rune_disc.glb", "shader_kind": "erosion", "flipbook": "fx_celestial_judgment", "core_color": Color("#ffffff"), "edge_color": Color("#ffe278"), "duration": 0.50, "sfx": "crystal_heal", "allow_shadow": true},
		"spell_solar_judgment": {"mesh": "vfx_energy_pillar.glb", "secondary_mesh": "vfx_rune_disc.glb", "shader_kind": "erosion", "flipbook": "fx_celestial_judgment", "core_color": Color("#fff8d4"), "edge_color": Color("#ffc640"), "duration": 0.54, "sfx": "magic_meteor", "allow_shadow": true},
		"break_shatter": {"mesh": "vfx_break_shards.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "shatter", "flipbook": "", "core_color": Color("#5ad8ff"), "edge_color": Color("#ffdf5a"), "duration": 0.46, "sfx": "shield_break", "allow_shadow": true, "light_mult": 1.35},
		"latent_vael": {"mesh": "vfx_slash_arc.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "slash", "flipbook": "fx_corrupted_rift", "core_color": Color("#ffd0e0"), "edge_color": Color("#c82850"), "duration": 0.46, "sfx": "boss_ultimate", "allow_shadow": true, "light_mult": 1.25},
		"latent_lyra": {"mesh": "vfx_energy_pillar.glb", "secondary_mesh": "vfx_rune_disc.glb", "shader_kind": "erosion", "flipbook": "fx_aether_beam", "core_color": Color("#d8f6ff"), "edge_color": Color("#5590ff"), "duration": 0.54, "sfx": "magic_meteor", "allow_shadow": true, "light_mult": 1.25},
		"latent_kael": {"mesh": "vfx_slash_arc.glb", "secondary_mesh": "vfx_vortex_cone.glb", "shader_kind": "slash", "flipbook": "fx_arrow_volley", "core_color": Color("#ccfff0"), "edge_color": Color("#28e6b8"), "duration": 0.36, "sfx": "hit_weakness", "allow_shadow": true},
		"latent_sera": {"mesh": "vfx_energy_pillar.glb", "secondary_mesh": "vfx_nova_dome.glb", "shader_kind": "erosion", "flipbook": "fx_celestial_judgment", "core_color": Color("#fff9dc"), "edge_color": Color("#ffcf56"), "duration": 0.54, "sfx": "phoenix_cry", "allow_shadow": true, "light_mult": 1.3},
	"latent_wallace": {"mesh": "vfx_slash_arc.glb", "secondary_mesh": "vfx_shockwave_ring.glb", "shader_kind": "slash", "flipbook": "fx_heavy_slam", "core_color": Color("#ffe29a"), "edge_color": Color("#ff3820"), "duration": 0.44, "sfx": "boss_roar", "allow_shadow": true, "light_mult": 1.35},
}


static func _get_recipe(preset_id: String) -> Dictionary:
	if RECIPES.has(preset_id):
		return RECIPES[preset_id] as Dictionary
	return RECIPES["fx_claw_rend"] as Dictionary
