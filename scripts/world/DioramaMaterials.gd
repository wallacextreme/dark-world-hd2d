class_name DioramaMaterials
extends RefCounted

var mat_stone_wall: StandardMaterial3D = null
var mat_colosseum_stone: StandardMaterial3D = null
var mat_ruins_stone: StandardMaterial3D = null
var mat_magitek_bronze: StandardMaterial3D = null
var mat_ruins_floor: StandardMaterial3D = null
var mat_conduit_cyan: StandardMaterial3D = null
var mat_crystal_arcane: StandardMaterial3D = null
var mat_obsidian: StandardMaterial3D = null
var mat_brick_wall: StandardMaterial3D = null
var mat_plaster_wall: StandardMaterial3D = null
var mat_roof_slate: StandardMaterial3D = null
var mat_wood_planks: StandardMaterial3D = null
var mat_interior_wood: StandardMaterial3D = null
var mat_interior_flagstone: StandardMaterial3D = null
var mat_door_wood: StandardMaterial3D = null
var mat_cutaway_cap: StandardMaterial3D = null
var mat_cutaway_frame: StandardMaterial3D = null
var mat_colosseum_exit_arch: StandardMaterial3D = null
var mat_door_light: StandardMaterial3D = null
var mat_flame: StandardMaterial3D = null
var mat_iron: StandardMaterial3D = null
var mat_brass: StandardMaterial3D = null
var mat_steel: StandardMaterial3D = null
var mat_bridge_stone: StandardMaterial3D = null
var mat_bark: StandardMaterial3D = null
var mat_rug: StandardMaterial3D = null
var mat_parchment_board: StandardMaterial3D = null
var mat_fabric: StandardMaterial3D = null
var mat_books: StandardMaterial3D = null
var mat_book_red: StandardMaterial3D = null
var mat_book_blue: StandardMaterial3D = null
var mat_book_brown: StandardMaterial3D = null
var mat_parchment: StandardMaterial3D = null
var mat_quill: StandardMaterial3D = null
var mat_wax: StandardMaterial3D = null
var mat_ceramic: StandardMaterial3D = null
var mat_fern: StandardMaterial3D = null
var mat_potion_emerald: StandardMaterial3D = null
var mat_potion_cobalt: StandardMaterial3D = null
var mat_potion_ruby: StandardMaterial3D = null
var mat_window_glow: StandardMaterial3D = null
var mat_lamp_glass: StandardMaterial3D = null
var mat_ember: StandardMaterial3D = null
var mat_fountain_water: StandardMaterial3D = null
var mat_foliage_wind: ShaderMaterial = null
var mat_arena_sand: StandardMaterial3D = null
var mat_banner_red: StandardMaterial3D = null
var mat_banner_blue: StandardMaterial3D = null


func _init() -> void:
	mat_stone_wall = _make_pbr("stone_wall", Vector2(0.48, 0.48), Color(0.92, 0.92, 0.96), 0.42, true)
	mat_colosseum_stone = _make_pbr("colosseum_stone", Vector2(0.45, 0.45), Color(0.95, 0.88, 0.78), 0.42, true)
	mat_ruins_stone = _make_pbr("ruins_stone", Vector2(0.46, 0.46), Color(0.96, 0.91, 0.88), 0.44, true)
	mat_magitek_bronze = _make_pbr("magitek_bronze", Vector2(0.55, 0.55), Color(0.96, 0.84, 0.72), 0.38, true)
	mat_magitek_bronze.metallic = 0.66
	mat_magitek_bronze.roughness = 0.38
	mat_ruins_floor = _make_pbr("ruins_floor_tile", Vector2(0.48, 0.48), Color(0.76, 0.80, 0.88), 0.40, true)
	mat_ruins_floor.metallic = 0.08

	mat_conduit_cyan = StandardMaterial3D.new()
	mat_conduit_cyan.albedo_color = Color(0.24, 0.82, 0.96)
	mat_conduit_cyan.emission_enabled = true
	mat_conduit_cyan.emission = Color(0.18, 0.76, 0.94)
	mat_conduit_cyan.emission_energy_multiplier = 1.15
	mat_conduit_cyan.roughness = 0.24

	mat_crystal_arcane = StandardMaterial3D.new()
	mat_crystal_arcane.albedo_color = Color(0.22, 0.68, 0.90)
	mat_crystal_arcane.metallic = 0.16
	mat_crystal_arcane.roughness = 0.18
	mat_crystal_arcane.emission_enabled = true
	mat_crystal_arcane.emission = Color(0.16, 0.62, 0.88)
	mat_crystal_arcane.emission_energy_multiplier = 1.10

	mat_obsidian = StandardMaterial3D.new()
	mat_obsidian.albedo_color = Color(0.06, 0.065, 0.095)
	mat_obsidian.metallic = 0.18
	mat_obsidian.roughness = 0.68

	mat_brick_wall = _make_pbr("brick_wall", Vector2(0.58, 0.58), Color(0.92, 0.85, 0.82), 0.45, true)
	mat_plaster_wall = _make_pbr("plaster_wall", Vector2(0.45, 0.45), Color(0.94, 0.90, 0.86), 0.32, true)
	mat_roof_slate = _make_pbr("roof_slate", Vector2(0.55, 0.55), Color(0.84, 0.88, 0.98), 0.40, true)
	mat_wood_planks = _make_pbr("wood_planks", Vector2(0.60, 0.60), Color(0.90, 0.84, 0.80), 0.36, true)
	mat_interior_wood = _make_pbr("interior_wood", Vector2(0.52, 0.52), Color(0.90, 0.84, 0.78), 0.36, true)
	mat_interior_flagstone = _make_pbr("interior_flagstone", Vector2(0.52, 0.52), Color(0.94, 0.90, 0.85), 0.44, true)
	mat_door_wood = _make_pbr("wood_planks", Vector2(1.4, 1.4), Color(0.75, 0.65, 0.58), 0.36, false)
	mat_bridge_stone = _make_pbr("bridge_stone", Vector2(0.52, 0.52), Color(0.92, 0.92, 0.96), 0.40, true)
	mat_bark = _make_pbr("bark", Vector2(1.4, 1.8), Color(0.88, 0.82, 0.78), 0.38, false)
	# Keep rug non-triplanar so rug_fabric.png maps 1:1 to carpet_rug.glb
	mat_rug = _make_pbr("rug_fabric", Vector2(1.0, 1.0), Color(1.0, 0.96, 0.92), 0.28, false)

	mat_parchment_board = StandardMaterial3D.new()
	mat_parchment_board.albedo_texture = load("res://assets/textures/parchment_board.png") as Texture2D
	mat_parchment_board.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	mat_parchment_board.roughness = 0.85

	mat_cutaway_cap = StandardMaterial3D.new()
	mat_cutaway_cap.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat_cutaway_cap.albedo_color = Color(0.012, 0.012, 0.018)

	mat_cutaway_frame = StandardMaterial3D.new()
	mat_cutaway_frame.albedo_color = Color(0.08, 0.055, 0.06)
	mat_cutaway_frame.normal_enabled = true
	mat_cutaway_frame.normal_texture = load("res://assets/textures/stone_wall_normal.png") as Texture2D
	mat_cutaway_frame.normal_scale = 0.50
	mat_cutaway_frame.uv1_triplanar = true
	mat_cutaway_frame.uv1_world_triplanar = true
	mat_cutaway_frame.uv1_scale = Vector3(0.45, 0.45, 0.45)
	mat_cutaway_frame.roughness = 0.95

	mat_colosseum_exit_arch = StandardMaterial3D.new()
	mat_colosseum_exit_arch.albedo_color = Color(0.10, 0.08, 0.07)
	mat_colosseum_exit_arch.emission_enabled = true
	mat_colosseum_exit_arch.emission = Color(0.75, 0.46, 0.22)
	mat_colosseum_exit_arch.emission_energy_multiplier = 0.35
	mat_colosseum_exit_arch.roughness = 0.92

	mat_door_light = StandardMaterial3D.new()
	mat_door_light.albedo_color = Color(0.54, 0.72, 0.92)
	mat_door_light.emission_enabled = true
	mat_door_light.emission = Color(0.44, 0.66, 0.90)
	mat_door_light.emission_energy_multiplier = 0.95
	mat_door_light.roughness = 0.24

	mat_flame = StandardMaterial3D.new()
	mat_flame.albedo_color = Color(1.0, 0.66, 0.24)
	mat_flame.emission_enabled = true
	mat_flame.emission = Color(1.0, 0.54, 0.14)
	mat_flame.emission_energy_multiplier = 1.15
	mat_flame.roughness = 0.32

	mat_iron = StandardMaterial3D.new()
	mat_iron.albedo_color = Color(0.11, 0.12, 0.15)
	mat_iron.metallic = 0.72
	mat_iron.roughness = 0.48

	mat_brass = StandardMaterial3D.new()
	mat_brass.albedo_color = Color("#b88c3a")
	mat_brass.metallic = 0.68
	mat_brass.roughness = 0.42

	mat_steel = StandardMaterial3D.new()
	mat_steel.albedo_color = Color("#9ba4b2")
	mat_steel.metallic = 0.88
	mat_steel.roughness = 0.28

	mat_fabric = StandardMaterial3D.new()
	mat_fabric.albedo_color = Color(0.68, 0.26, 0.28)
	mat_fabric.roughness = 0.90

	mat_books = StandardMaterial3D.new()
	mat_books.albedo_color = Color(0.58, 0.32, 0.24)
	mat_books.roughness = 0.75

	mat_book_red = StandardMaterial3D.new()
	mat_book_red.albedo_color = Color("#8b2626")
	mat_book_red.roughness = 0.74

	mat_book_blue = StandardMaterial3D.new()
	mat_book_blue.albedo_color = Color("#24426e")
	mat_book_blue.roughness = 0.74

	mat_book_brown = StandardMaterial3D.new()
	mat_book_brown.albedo_color = Color("#5c3a24")
	mat_book_brown.roughness = 0.76

	mat_parchment = StandardMaterial3D.new()
	mat_parchment.albedo_color = Color("#dfd2b2")
	mat_parchment.roughness = 0.88

	mat_quill = StandardMaterial3D.new()
	mat_quill.albedo_color = Color("#f4f2eb")
	mat_quill.roughness = 0.65

	mat_wax = StandardMaterial3D.new()
	mat_wax.albedo_color = Color("#efe3c4")
	mat_wax.roughness = 0.62

	mat_ceramic = StandardMaterial3D.new()
	mat_ceramic.albedo_color = Color("#a85d3c")
	mat_ceramic.roughness = 0.58

	mat_fern = StandardMaterial3D.new()
	mat_fern.albedo_color = Color("#3c7a48")
	mat_fern.roughness = 0.78

	mat_potion_emerald = _make_potion_mat(Color(0.16, 0.86, 0.45), 0.9)
	mat_potion_cobalt = _make_potion_mat(Color(0.22, 0.54, 0.98), 1.0)
	mat_potion_ruby = _make_potion_mat(Color(0.92, 0.22, 0.28), 1.0)

	mat_window_glow = StandardMaterial3D.new()
	mat_window_glow.albedo_texture = load("res://assets/textures/window_glow.png") as Texture2D
	mat_window_glow.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	mat_window_glow.emission_enabled = true
	mat_window_glow.emission_texture = mat_window_glow.albedo_texture
	mat_window_glow.emission = Color("#ff9c38")
	mat_window_glow.emission_energy_multiplier = 1.35
	mat_window_glow.roughness = 0.25

	mat_lamp_glass = StandardMaterial3D.new()
	mat_lamp_glass.albedo_color = Color(1.0, 0.76, 0.34)
	mat_lamp_glass.emission_enabled = true
	mat_lamp_glass.emission = Color("#ff9836")
	mat_lamp_glass.emission_energy_multiplier = 2.1

	mat_ember = StandardMaterial3D.new()
	mat_ember.albedo_color = Color(1.0, 0.42, 0.10)
	mat_ember.emission_enabled = true
	mat_ember.emission = Color(1.0, 0.38, 0.08)
	mat_ember.emission_energy_multiplier = 2.2

	mat_fountain_water = StandardMaterial3D.new()
	mat_fountain_water.albedo_color = Color(0.16, 0.42, 0.58, 0.88)
	mat_fountain_water.roughness = 0.08
	mat_fountain_water.specular_mode = BaseMaterial3D.SPECULAR_SCHLICK_GGX

	var wind_shader: Shader = load("res://shaders/wind_foliage.gdshader") as Shader
	mat_foliage_wind = ShaderMaterial.new()
	mat_foliage_wind.shader = wind_shader
	mat_foliage_wind.set_shader_parameter("albedo_tex", load("res://assets/textures/foliage_leaves.png"))
	mat_foliage_wind.set_shader_parameter("normal_tex", load("res://assets/textures/foliage_leaves_normal.png"))
	mat_foliage_wind.set_shader_parameter("tint_color", Vector3(0.88, 0.96, 0.88))
	mat_foliage_wind.set_shader_parameter("uv_scale", Vector2(1.0, 1.0))

	mat_arena_sand = _make_pbr("arena_sand", Vector2(0.32, 0.32), Color(0.92, 0.86, 0.76), 0.22, true)
	mat_arena_sand.roughness = 0.92

	mat_banner_red = StandardMaterial3D.new()
	mat_banner_red.albedo_color = Color("#8f1e24")
	mat_banner_red.roughness = 0.88
	mat_banner_blue = StandardMaterial3D.new()
	mat_banner_blue.albedo_color = Color("#1f4488")
	mat_banner_blue.roughness = 0.88


func _make_potion_mat(col: Color, energy: float) -> StandardMaterial3D:
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.albedo_color = col
	m.emission_enabled = true
	m.emission = col
	m.emission_energy_multiplier = energy
	m.roughness = 0.20
	return m


func _make_pbr(tex_name: String, uv_scale: Vector2, tint: Color, n_scale: float, triplanar: bool = false) -> StandardMaterial3D:
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.albedo_color = tint
	m.albedo_texture = load("res://assets/textures/%s.png" % tex_name) as Texture2D
	m.normal_enabled = true
	m.normal_texture = load("res://assets/textures/%s_normal.png" % tex_name) as Texture2D
	m.normal_scale = n_scale
	m.roughness_texture = load("res://assets/textures/%s_roughness.png" % tex_name) as Texture2D
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	if triplanar:
		m.uv1_triplanar = true
		m.uv1_world_triplanar = true
		m.uv1_scale = Vector3(uv_scale.x, uv_scale.y, uv_scale.x)
	else:
		m.uv1_scale = Vector3(uv_scale.x, uv_scale.y, 1.0)
	return m


func _resolve_material_for_name(nlow: String) -> Material:
	# The two plaza slabs already have a wet paving shader assigned in MainWorld.
	if nlow in ["cobblestonewestplazamesh", "cobblestoneeastcanalmesh"]:
		return null
	if "levercrystal" in nlow or "sealgem" in nlow or "conduit_glow" in nlow or "crystalcore" in nlow or "godray" in nlow:
		return null
	elif "overhang" in nlow or "dioramaframe" in nlow:
		return mat_cutaway_frame
	elif "cutaway" in nlow:
		return mat_cutaway_cap
	elif "colosseumexit_tunnel" in nlow:
		return mat_colosseum_exit_arch
	elif "lightslit" in nlow:
		return mat_door_light
	elif "doormat" in nlow or "rug" in nlow:
		return mat_rug
	elif "board_parchment" in nlow or "board_posters" in nlow:
		return mat_parchment_board
	elif "windows" in nlow:
		return mat_window_glow
	elif "lamp_glass" in nlow:
		return mat_lamp_glass
	elif "flameglow" in nlow or "candleglow" in nlow or "brazierflame" in nlow:
		return mat_flame
	elif "coalember" in nlow or "ember" in nlow:
		return mat_ember
	elif "watertrough" in nlow or "fountain_water" in nlow:
		return mat_fountain_water
	elif "potionemerald" in nlow:
		return mat_potion_emerald
	elif "potioncobalt" in nlow:
		return mat_potion_cobalt
	elif "potionruby" in nlow:
		return mat_potion_ruby
	elif "bookred" in nlow or "ribbonred" in nlow or "shieldred" in nlow:
		return mat_book_red
	elif "bookblue" in nlow:
		return mat_book_blue
	elif "bookbrown" in nlow or "bookshelf_books" in nlow:
		return mat_book_brown
	elif "parchment" in nlow:
		return mat_parchment
	elif "quill" in nlow:
		return mat_quill
	elif "wax" in nlow:
		return mat_wax
	elif "ceramic" in nlow:
		return mat_ceramic
	elif "fern" in nlow:
		return mat_foliage_wind
	elif "brass" in nlow or "counter_props" in nlow:
		return mat_brass
	elif "steel" in nlow:
		return mat_steel
	elif "ruinsfloor" in nlow:
		return mat_ruins_floor
	elif "ruinsstone" in nlow:
		return mat_ruins_stone
	elif "obsidian" in nlow:
		return mat_obsidian
	elif "crystalshard" in nlow:
		return mat_crystal_arcane
	elif "conduitcyan" in nlow or "runecyan" in nlow:
		return mat_conduit_cyan
	elif "bronze" in nlow:
		return mat_magitek_bronze
	elif "iron" in nlow or "lamp_post" in nlow or "shopsign_post" in nlow or "props_props" in nlow:
		return mat_iron
	elif "brick" in nlow:
		return mat_brick_wall
	elif "plaster" in nlow:
		return mat_plaster_wall
	elif "arenasand" in nlow:
		return mat_arena_sand
	elif "colosseumwall" in nlow or "colosseumbleachers" in nlow or "colosseumgate_stone" in nlow or "colosseumstatue_stone" in nlow or "colosseumexit_stone" in nlow:
		return mat_colosseum_stone
	elif "bannercloth_red" in nlow:
		return mat_banner_red
	elif "bannercloth_blue" in nlow:
		return mat_banner_blue
	elif "stone" in nlow or "body" in nlow:
		return mat_stone_wall
	elif "fabric" in nlow:
		return mat_fabric
	elif "roof" in nlow:
		return mat_roof_slate
	elif "floorflagstone" in nlow:
		return mat_interior_flagstone
	elif "floor" in nlow:
		return mat_interior_wood
	elif "door" in nlow:
		return mat_door_wood
	elif "timber" in nlow or "barrel" in nlow or "board" in nlow or "wood" in nlow or "chest_" in nlow or "ladder" in nlow or "basket" in nlow:
		return mat_wood_planks
	elif "bridge" in nlow:
		return mat_bridge_stone
	elif "trunk" in nlow:
		return mat_bark
	elif "canopy" in nlow:
		return mat_foliage_wind
	return null


func apply_recursive(node: Node) -> void:
	if node is MeshInstance3D or node is MultiMeshInstance3D:
		var gi: GeometryInstance3D = node as GeometryInstance3D
		var resolved: Material = _resolve_material_for_name(gi.name.to_lower())
		if resolved != null:
			gi.material_override = resolved
	for child: Node in node.get_children():
		apply_recursive(child)
