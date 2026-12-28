extends Node3D
class_name StatusAuraVisual

const STATUS_COLORS: Dictionary = {
	"DEF_BUFF": Color("#5ad8ff"),
	"ATK_BUFF": Color("#ffae38"),
	"DEF_DEBUFF": Color("#b85aff"),
	"BURN": Color("#ff5a20"),
	"POISON": Color("#58d848"),
	"REGEN": Color("#66f09a"),
	"BOSS_OVERDRIVE": Color("#ff3328"),
	"BERSERK": Color("#ff3820"),
	"TAUNT": Color("#ffba3b"),
}

var _rune_mesh: MeshInstance3D = null
var _rune_mat: ShaderMaterial = null
var _particles: GPUParticles3D = null
var _particle_mat: StandardMaterial3D = null
var _radius_scale: float = 0.85
var _current_status: String = "NONE"


func _ready() -> void:
	_build_visuals()
	set_status(_current_status)


func set_radius_scale(scale_val: float) -> void:
	_radius_scale = clampf(scale_val, 0.55, 2.2)
	if _rune_mesh != null:
		_rune_mesh.scale = Vector3(_radius_scale, 1.0, _radius_scale)
	if _particles != null:
		var pm: ParticleProcessMaterial = _particles.process_material as ParticleProcessMaterial
		if pm != null:
			pm.emission_ring_radius = 0.42 * _radius_scale


func _build_visuals() -> void:
	if _rune_mesh != null:
		return
	_rune_mesh = MeshInstance3D.new()
	_rune_mesh.name = "StatusRuneDisc"
	_rune_mesh.mesh = VFXController.extract_mesh("vfx_rune_disc.glb")
	_rune_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_rune_mesh.position = Vector3(0.0, 0.03, 0.0)
	_rune_mesh.scale = Vector3(_radius_scale, 1.0, _radius_scale)
	_rune_mat = ShaderMaterial.new()
	_rune_mat.shader = VFXController.SHADER_STATUS
	_rune_mat.set_shader_parameter("opacity", 0.44)
	_rune_mat.set_shader_parameter("ring_count", 12.0)
	_rune_mat.set_shader_parameter("hdr_emission", 1.35)
	_rune_mesh.material_override = _rune_mat
	add_child(_rune_mesh)

	_particles = GPUParticles3D.new()
	_particles.name = "StatusParticles"
	var ultra: bool = GameManager.ultra_graphics if GameManager != null else true
	_particles.amount = 8 if ultra else 4
	_particles.lifetime = 0.95
	_particles.one_shot = false
	_particles.emitting = false
	_particles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_particles.position = Vector3(0.0, 0.08, 0.0)

	var pm: ParticleProcessMaterial = ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	pm.emission_ring_axis = Vector3.UP
	pm.emission_ring_radius = 0.42 * _radius_scale
	pm.emission_ring_inner_radius = 0.18 * _radius_scale
	pm.emission_ring_height = 0.08
	pm.direction = Vector3.UP
	pm.spread = 12.0
	pm.initial_velocity_min = 0.35
	pm.initial_velocity_max = 0.65
	pm.gravity = Vector3(0.0, 0.15, 0.0)
	pm.scale_min = 0.75
	pm.scale_max = 1.25
	_particles.process_material = pm

	var qm: QuadMesh = QuadMesh.new()
	qm.size = Vector2(0.14, 0.14)
	_particle_mat = StandardMaterial3D.new()
	_particle_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_particle_mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	_particle_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_particle_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_particle_mat.albedo_color = Color("#5ad8ff")
	if ResourceLoader.exists("res://assets/textures/vfx/soft_spark.png"):
		_particle_mat.albedo_texture = load("res://assets/textures/vfx/soft_spark.png") as Texture2D
	qm.material = _particle_mat
	_particles.draw_pass_1 = qm
	add_child(_particles)


func set_status(status_key: String) -> void:
	_current_status = status_key
	if _rune_mesh == null:
		return
	if status_key == "NONE" or not STATUS_COLORS.has(status_key):
		visible = false
		_rune_mesh.visible = false
		_particles.emitting = false
		return
	var col: Color = STATUS_COLORS[status_key] as Color
	visible = true
	_rune_mesh.visible = true
	if _rune_mat != null:
		_rune_mat.set_shader_parameter("aura_color", col)
		_rune_mat.set_shader_parameter("rotation_speed", -1.15 if status_key in ["DEF_DEBUFF", "BURN", "POISON", "BOSS_OVERDRIVE"] else 0.85)
	if _particle_mat != null:
		_particle_mat.albedo_color = Color(col.r, col.g, col.b, 0.82)
	var ultra: bool = GameManager.ultra_graphics if GameManager != null else true
	_particles.amount = 8 if ultra else 4
	_particles.emitting = true
