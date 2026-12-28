class_name TerroRoomModule
extends Node3D

const ROOM_STEP: float = 14.0
const ROOM_SPAN: float = 10.8
const HALF_SPAN: float = 5.4
const DOOR_WIDTH: float = 3.2
const WALL_HEIGHT: float = 3.6
const WALL_THICK: float = 0.7

var room_id: String = ""
var room_kind: int = TerroTypes.RoomKind.MEDIUM
var grid_pos: Vector2i = Vector2i.ZERO
var _seal_nodes: Dictionary = {}


func build_from_data(
	room_data: Dictionary,
	region: TerroRegionData,
	locked_dirs: Dictionary,
	mat_cache: Dictionary
) -> void:
	room_id = str(room_data.get("id", "r_0"))
	room_kind = int(room_data.get("kind", TerroTypes.RoomKind.MEDIUM))
	var gp_var: Variant = room_data.get("grid_pos", Vector2i.ZERO)
	grid_pos = gp_var as Vector2i if gp_var is Vector2i else Vector2i.ZERO
	name = "Room_%s" % room_id
	position = Vector3(float(grid_pos.x) * ROOM_STEP, 0.0, float(grid_pos.y) * ROOM_STEP)

	var is_torre: bool = region.structure == TerroTypes.Structure.TORRE
	var kit: Dictionary = _resolve_kit_profile(region)
	var mat_floor: StandardMaterial3D = _get_or_make_pbr_mat(
		mat_cache,
		"floor_%s" % region.id,
		str(kit["floor_tex"]),
		region.palette_primary.lerp(Color(0.85, 0.85, 0.90), 0.30 if is_torre else 0.16),
		float(kit["floor_rough"]),
		0.04
	)
	var mat_inlay: StandardMaterial3D = _get_or_make_pbr_mat(
		mat_cache,
		"inlay_%s" % region.id,
		str(kit["inlay_tex"]),
		region.palette_secondary.lerp(region.palette_accent, 0.28),
		0.76,
		0.10
	)
	var mat_wall: StandardMaterial3D = _get_or_make_pbr_mat(
		mat_cache,
		"wall_%s" % region.id,
		str(kit["wall_tex"]),
		region.palette_secondary,
		0.82,
		0.08 if is_torre else 0.04
	)
	var mat_cutaway: StandardMaterial3D = _get_or_make_mat(
		mat_cache,
		"cutaway_%s" % region.id,
		region.palette_primary.darkened(0.45),
		0.90,
		0.0
	)

	# 1. Room Floor slab + StaticBody3D collider (top sits cleanly at y = 0)
	_create_box_with_col("FloorSlab", Vector3(0.0, -0.25, 0.0), Vector3(ROOM_SPAN, 0.50, ROOM_SPAN), mat_floor, true)

	# Subtle recessed center rug/inlay on special rooms (NON-emissive so zero blowout!)
	if room_kind in [TerroTypes.RoomKind.ENTRANCE, TerroTypes.RoomKind.EXIT, TerroTypes.RoomKind.BOSS_CHAMBER, TerroTypes.RoomKind.REST, TerroTypes.RoomKind.TREASURE]:
		_create_box_with_col("CenterInlay", Vector3(0.0, 0.012, 0.0), Vector3(4.0, 0.024, 4.0), mat_inlay, false)

	var connectors: Dictionary = {}
	for c_var: Variant in (room_data.get("connectors", []) as Array):
		connectors[int(c_var)] = true

	preload("res://scripts/world/DistrictDetails.gd").new(self).room(
		region, room_kind, grid_pos, connectors.has(TerroTypes.Direction.NORTH)
	)
	var arch_path: String = str(kit["arch_glb"])
	var pillar_path: String = str(kit["pillar_glb"])
	var accent_path: String = str(kit["accent_glb"])
	var side_prop_path: String = str(kit["side_prop_glb"])

	# 2. Build 4 walls / doorways matching connector contract (South uses low cutaway so HD-2D camera is never occluded!)
	for d: int in [TerroTypes.Direction.NORTH, TerroTypes.Direction.EAST, TerroTypes.Direction.SOUTH, TerroTypes.Direction.WEST]:
		var connected: bool = connectors.has(d)
		_build_edge_side(d as TerroTypes.Direction, connected, locked_dirs.get(d, ""), mat_wall, mat_cutaway, mat_floor, arch_path)

	# 3. Corner pillars (keep North corners tall; South corners uncluttered to preserve camera view) & budgeted light
	for corner: Vector3 in [
		Vector3(-HALF_SPAN + 0.75, 0.0, -HALF_SPAN + 0.75),
		Vector3(HALF_SPAN - 0.75, 0.0, -HALF_SPAN + 0.75),
	]:
		_spawn_glb_local(pillar_path, "CornerPillar_%d_%d" % [int(signf(corner.x)), int(signf(corner.z))], corner)

	# Place room-type accent props clear of center walkways & varied by kit/region
	if room_kind in [TerroTypes.RoomKind.ENTRANCE, TerroTypes.RoomKind.REST, TerroTypes.RoomKind.BOSS_CHAMBER, TerroTypes.RoomKind.TREASURE, TerroTypes.RoomKind.MECHANISM]:
		_spawn_glb_local(accent_path, "AccentPropL", Vector3(-3.3, 0.0, -3.3))
		_spawn_glb_local(accent_path, "AccentPropR", Vector3(3.3, 0.0, -3.3))
	elif room_kind in [TerroTypes.RoomKind.LARGE, TerroTypes.RoomKind.SECRET, TerroTypes.RoomKind.HAZARD] and not side_prop_path.is_empty():
		var side_x: float = -3.6 if (region.region_index % 2 == 0) else 3.6
		_spawn_glb_local(side_prop_path, "KitFeatureProp", Vector3(side_x, 0.0, -3.6))

	if room_data.get("on_main_path", false) or room_kind in [TerroTypes.RoomKind.TREASURE, TerroTypes.RoomKind.BOSS_CHAMBER, TerroTypes.RoomKind.REST]:
		var l: OmniLight3D = OmniLight3D.new()
		l.name = "RoomLight"
		l.position = Vector3(0.0, 2.8, -0.4)
		l.light_color = region.palette_accent.lerp(Color.WHITE, 0.45)
		l.light_energy = 1.05 if is_torre else 0.90
		l.omni_range = 9.0
		l.shadow_enabled = false
		add_child(l)
	preload("res://scripts/world/Relief.gd").apply(self,connectors,has_node("AccentPropL"),is_torre)


static func _resolve_kit_profile(region: TerroRegionData) -> Dictionary:
	var kid: String = region.kit_id
	var sub_rot: int = region.region_index % 2
	match kid:
		"fosso_kit_fungal":
			return {
				"floor_tex": "dirt_road" if sub_rot == 0 else "cobblestone",
				"wall_tex": "bark",
				"inlay_tex": "foliage_leaves",
				"floor_rough": 0.90,
				"arch_glb": "res://assets/models/terro/fosso_cavern_arch.glb",
				"pillar_glb": "res://assets/models/terro/fosso_rock_pillar.glb",
				"accent_glb": "res://assets/models/interiors/potted_fern.glb",
				"side_prop_glb": "res://assets/models/terro/fosso_crystal_cluster.glb",
			}
		"fosso_kit_forge":
			return {
				"floor_tex": "interior_flagstone",
				"wall_tex": "brick_wall" if sub_rot == 1 else "stone_wall",
				"inlay_tex": "magitek_bronze",
				"floor_rough": 0.78,
				"arch_glb": "res://assets/models/ruins/broken_archway.glb",
				"pillar_glb": "res://assets/models/ruins/magitek_pillar.glb",
				"accent_glb": "res://assets/models/interiors/anvil.glb" if sub_rot == 1 else "res://assets/models/ruins/steam_vent.glb",
				"side_prop_glb": "res://assets/models/ruins/steam_vent.glb",
			}
		"fosso_kit_crypt":
			return {
				"floor_tex": "ruins_floor_tile",
				"wall_tex": "ruins_stone",
				"inlay_tex": "cobblestone",
				"floor_rough": 0.84,
				"arch_glb": "res://assets/models/ruins/broken_archway.glb",
				"pillar_glb": "res://assets/models/terro/fosso_rock_pillar.glb",
				"accent_glb": "res://assets/models/ruins/stone_tablet.glb" if sub_rot == 0 else "res://assets/models/terro/fosso_crystal_cluster.glb",
				"side_prop_glb": "res://assets/models/interiors/stone_fountain.glb",
			}
		"fosso_kit_abyss":
			return {
				"floor_tex": "ruins_stone",
				"wall_tex": "stone_wall",
				"inlay_tex": "magitek_bronze",
				"floor_rough": 0.80,
				"arch_glb": "res://assets/models/terro/fosso_cavern_arch.glb",
				"pillar_glb": "res://assets/models/ruins/magitek_pillar.glb",
				"accent_glb": "res://assets/models/terro/fosso_crystal_cluster.glb",
				"side_prop_glb": "res://assets/models/ruins/steam_vent.glb",
			}
		"torre_kit_library":
			return {
				"floor_tex": "wood_planks",
				"wall_tex": "brick_wall",
				"inlay_tex": "rug_fabric",
				"floor_rough": 0.74,
				"arch_glb": "res://assets/models/terro/torre_celestial_arch.glb",
				"pillar_glb": "res://assets/models/terro/torre_marble_pillar.glb",
				"accent_glb": "res://assets/models/interiors/bookshelf.glb",
				"side_prop_glb": "res://assets/models/interiors/study_desk.glb",
			}
		"torre_kit_skybridge":
			return {
				"floor_tex": "bridge_stone",
				"wall_tex": "colosseum_stone",
				"inlay_tex": "interior_flagstone",
				"floor_rough": 0.80,
				"arch_glb": "res://assets/models/terro/torre_celestial_arch.glb",
				"pillar_glb": "res://assets/models/terro/torre_marble_pillar.glb",
				"accent_glb": "res://assets/models/interiors/potted_fern.glb" if sub_rot == 0 else "res://assets/models/terro/torre_brass_brazier.glb",
				"side_prop_glb": "res://assets/models/interiors/stone_fountain.glb",
			}
		"torre_kit_clockwork":
			return {
				"floor_tex": "interior_flagstone",
				"wall_tex": "magitek_bronze",
				"inlay_tex": "cobblestone",
				"floor_rough": 0.72,
				"arch_glb": "res://assets/models/ruins/broken_archway.glb",
				"pillar_glb": "res://assets/models/ruins/magitek_pillar.glb",
				"accent_glb": "res://assets/models/terro/torre_brass_brazier.glb",
				"side_prop_glb": "res://assets/models/ruins/steam_vent.glb",
			}
		"torre_kit_celestial":
			return {
				"floor_tex": "colosseum_stone",
				"wall_tex": "plaster_wall",
				"inlay_tex": "magitek_bronze",
				"floor_rough": 0.76,
				"arch_glb": "res://assets/models/terro/torre_celestial_arch.glb",
				"pillar_glb": "res://assets/models/terro/torre_marble_pillar.glb",
				"accent_glb": "res://assets/models/colosseum/colosseum_statue.glb" if sub_rot == 1 else "res://assets/models/colosseum/colosseum_brazier.glb",
				"side_prop_glb": "res://assets/models/colosseum/colosseum_brazier.glb",
			}
		"torre_kit_marble":
			return {
				"floor_tex": "colosseum_stone",
				"wall_tex": "plaster_wall" if sub_rot == 0 else "colosseum_stone",
				"inlay_tex": "rug_fabric",
				"floor_rough": 0.80,
				"arch_glb": "res://assets/models/terro/torre_celestial_arch.glb",
				"pillar_glb": "res://assets/models/terro/torre_marble_pillar.glb",
				"accent_glb": "res://assets/models/terro/torre_brass_brazier.glb",
				"side_prop_glb": "res://assets/models/colosseum/colosseum_statue.glb",
			}
		_:
			# Default fosso_kit_cavern
			return {
				"floor_tex": "cobblestone" if sub_rot == 0 else "ruins_floor_tile",
				"wall_tex": "ruins_stone",
				"inlay_tex": "stone_wall",
				"floor_rough": 0.86,
				"arch_glb": "res://assets/models/terro/fosso_cavern_arch.glb",
				"pillar_glb": "res://assets/models/terro/fosso_rock_pillar.glb",
				"accent_glb": "res://assets/models/terro/fosso_crystal_cluster.glb",
				"side_prop_glb": "res://assets/models/ruins/steam_vent.glb",
			}


func _build_edge_side(
	dir: TerroTypes.Direction,
	connected: bool,
	lock_key: String,
	mat_wall: StandardMaterial3D,
	mat_cutaway: StandardMaterial3D,
	mat_floor_bridge: StandardMaterial3D,
	arch_path: String
) -> void:
	var half_door: float = DOOR_WIDTH * 0.5
	var wing_len: float = (ROOM_SPAN - DOOR_WIDTH) * 0.5  # (10.8 - 3.2)/2 = 3.8
	var offset_wing: float = half_door + wing_len * 0.5
	var bridge_len: float = (ROOM_STEP - ROOM_SPAN) * 0.5  # (14.0 - 10.8)/2 = 1.6

	var pos_center: Vector3
	var rot_y: float = 0.0
	var is_ns: bool = (dir == TerroTypes.Direction.NORTH or dir == TerroTypes.Direction.SOUTH)
	var is_south: bool = (dir == TerroTypes.Direction.SOUTH)
	var vis_h: float = 0.44 if is_south else WALL_HEIGHT
	var vis_mat: StandardMaterial3D = mat_cutaway if is_south else mat_wall
	match dir:
		TerroTypes.Direction.NORTH:
			pos_center = Vector3(0.0, 0.0, -HALF_SPAN)
			rot_y = 0.0
		TerroTypes.Direction.SOUTH:
			pos_center = Vector3(0.0, 0.0, HALF_SPAN)
			rot_y = 180.0
		TerroTypes.Direction.EAST:
			pos_center = Vector3(HALF_SPAN, 0.0, 0.0)
			rot_y = -90.0
		TerroTypes.Direction.WEST:
			pos_center = Vector3(-HALF_SPAN, 0.0, 0.0)
			rot_y = 90.0

	if not connected:
		var wsize_vis: Vector3 = Vector3(ROOM_SPAN, vis_h, WALL_THICK) if is_ns else Vector3(WALL_THICK, vis_h, ROOM_SPAN)
		_create_box_with_col("Wall_%d" % int(dir), pos_center + Vector3(0.0, vis_h * 0.5, 0.0), wsize_vis, vis_mat, not is_south)
		if is_south:
			_create_invisible_col("SouthStop_%d" % int(dir), pos_center + Vector3(0.0, WALL_HEIGHT * 0.5, 0.0), Vector3(ROOM_SPAN, WALL_HEIGHT, WALL_THICK))
		return

	# Connected edge: 2 flanked wall wings + sculpted doorway arch (skipped on South for unobstructed view) + bridge floor
	if is_ns:
		var wing_s: Vector3 = Vector3(wing_len, vis_h, WALL_THICK)
		_create_box_with_col("WingL_%d" % int(dir), pos_center + Vector3(-offset_wing, vis_h * 0.5, 0.0), wing_s, vis_mat, not is_south)
		_create_box_with_col("WingR_%d" % int(dir), pos_center + Vector3(offset_wing, vis_h * 0.5, 0.0), wing_s, vis_mat, not is_south)
		if is_south:
			_create_invisible_col("WingColL_%d" % int(dir), pos_center + Vector3(-offset_wing, WALL_HEIGHT * 0.5, 0.0), Vector3(wing_len, WALL_HEIGHT, WALL_THICK))
			_create_invisible_col("WingColR_%d" % int(dir), pos_center + Vector3(offset_wing, WALL_HEIGHT * 0.5, 0.0), Vector3(wing_len, WALL_HEIGHT, WALL_THICK))
		var out_sign: float = -1.0 if dir == TerroTypes.Direction.NORTH else 1.0
		_create_box_with_col(
			"BridgeFloor_%d" % int(dir),
			pos_center + Vector3(0.0, -0.25, out_sign * bridge_len * 0.5),
			Vector3(DOOR_WIDTH + 0.6, 0.50, bridge_len),
			mat_floor_bridge,
			true
		)
		var rail_h: float = 0.44 if is_south else 2.2
		_create_box_with_col("BridgeRailL_%d" % int(dir), pos_center + Vector3(-half_door - 0.25, rail_h * 0.5, out_sign * bridge_len * 0.5), Vector3(0.4, rail_h, bridge_len), vis_mat, true)
		_create_box_with_col("BridgeRailR_%d" % int(dir), pos_center + Vector3(half_door + 0.25, rail_h * 0.5, out_sign * bridge_len * 0.5), Vector3(0.4, rail_h, bridge_len), vis_mat, true)
	else:
		var wing_s_ew: Vector3 = Vector3(WALL_THICK, WALL_HEIGHT, wing_len)
		_create_box_with_col("WingL_%d" % int(dir), pos_center + Vector3(0.0, WALL_HEIGHT * 0.5, -offset_wing), wing_s_ew, mat_wall, true)
		_create_box_with_col("WingR_%d" % int(dir), pos_center + Vector3(0.0, WALL_HEIGHT * 0.5, offset_wing), wing_s_ew, mat_wall, true)
		var out_sign_ew: float = 1.0 if dir == TerroTypes.Direction.EAST else -1.0
		_create_box_with_col(
			"BridgeFloor_%d" % int(dir),
			pos_center + Vector3(out_sign_ew * bridge_len * 0.5, -0.25, 0.0),
			Vector3(bridge_len, 0.50, DOOR_WIDTH + 0.6),
			mat_floor_bridge,
			true
		)
		_create_box_with_col("BridgeRailL_%d" % int(dir), pos_center + Vector3(out_sign_ew * bridge_len * 0.5, 1.1, -half_door - 0.25), Vector3(bridge_len, 2.2, 0.4), mat_wall, true)
		_create_box_with_col("BridgeRailR_%d" % int(dir), pos_center + Vector3(out_sign_ew * bridge_len * 0.5, 1.1, half_door + 0.25), Vector3(bridge_len, 2.2, 0.4), mat_wall, true)

	if not is_south:
		_spawn_glb_local(arch_path, "Arch_%d" % int(dir), pos_center, Vector3(0.0, rot_y, 0.0))

	if not lock_key.is_empty():
		var seal_mat: StandardMaterial3D = StandardMaterial3D.new()
		seal_mat.albedo_color = Color(1.0, 0.45, 0.25, 0.72)
		seal_mat.emission_enabled = true
		seal_mat.emission = Color("#ff7042")
		seal_mat.emission_energy_multiplier = 2.4
		seal_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		var seal_size: Vector3 = Vector3(DOOR_WIDTH - 0.2, 2.8, 0.25) if is_ns else Vector3(0.25, 2.8, DOOR_WIDTH - 0.2)
		var seal_node: Node3D = _create_box_with_col("Seal_%s_%d" % [lock_key, int(dir)], pos_center + Vector3(0.0, 1.4, 0.0), seal_size, seal_mat, true)
		if not _seal_nodes.has(lock_key):
			_seal_nodes[lock_key] = []
		(_seal_nodes[lock_key] as Array).append(seal_node)


func unlock_seal(key_id: String) -> void:
	if not _seal_nodes.has(key_id):
		return
	for n: Variant in (_seal_nodes[key_id] as Array):
		if n is Node and is_instance_valid(n):
			(n as Node).queue_free()
	_seal_nodes.erase(key_id)


func get_player_spawn_pos() -> Vector3:
	return global_position + Vector3(0.0, 0.08, 0.6)


func get_enemy_spawn_positions() -> Array[Vector3]:
	return [
		global_position + Vector3(0.0, 0.08, 0.0),
		global_position + Vector3(-1.8, 0.08, -1.2),
		global_position + Vector3(1.8, 0.08, -1.2),
	]


func get_connector_world_pos(dir: TerroTypes.Direction) -> Vector3:
	var d_vec: Vector2i = TerroTypes.dir_to_grid_delta(dir)
	return global_position + Vector3(float(d_vec.x) * HALF_SPAN, 0.0, float(d_vec.y) * HALF_SPAN)


func _create_box_with_col(node_name: String, pos: Vector3, box_size: Vector3, mat: Material, with_col: bool) -> Node3D:
	var holder: Node3D = StaticBody3D.new() if with_col else Node3D.new()
	holder.name = node_name
	holder.position = pos

	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.name = "Mesh"
	var bm: BoxMesh = BoxMesh.new()
	bm.size = box_size
	mi.mesh = bm
	mi.material_override = mat
	holder.add_child(mi)

	if with_col:
		var cs: CollisionShape3D = CollisionShape3D.new()
		cs.name = "Col"
		var bs: BoxShape3D = BoxShape3D.new()
		bs.size = box_size
		cs.shape = bs
		holder.add_child(cs)

	add_child(holder)
	return holder


func _create_invisible_col(node_name: String, pos: Vector3, box_size: Vector3) -> void:
	var sb: StaticBody3D = StaticBody3D.new()
	sb.name = node_name
	sb.position = pos
	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "Col"
	var bs: BoxShape3D = BoxShape3D.new()
	bs.size = box_size
	cs.shape = bs
	sb.add_child(cs)
	add_child(sb)


func _get_or_make_pbr_mat(
	cache: Dictionary,
	key: String,
	tex_name: String,
	tint: Color,
	roughness: float,
	metallic: float
) -> StandardMaterial3D:
	if cache.has(key):
		return cache[key] as StandardMaterial3D
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.albedo_color = tint
	m.roughness = roughness
	m.metallic = metallic
	var tex_p: String = "res://assets/textures/%s.png" % tex_name
	if ResourceLoader.exists(tex_p):
		m.albedo_texture = load(tex_p) as Texture2D
		m.uv1_triplanar = true
		m.uv1_world_triplanar = true
		m.uv1_scale = Vector3(0.42, 0.42, 0.42)
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	var n_p: String = "res://assets/textures/%s_normal.png" % tex_name
	if ResourceLoader.exists(n_p):
		m.normal_enabled = true
		m.normal_texture = load(n_p) as Texture2D
		m.normal_scale = 0.45
	cache[key] = m
	return m


func _spawn_glb_local(path: String, node_name: String, pos: Vector3, rot_deg: Vector3 = Vector3.ZERO) -> void:
	if not ResourceLoader.exists(path):
		return
	var packed: PackedScene = load(path) as PackedScene
	if packed == null:
		return
	var inst: Node3D = packed.instantiate() as Node3D
	if inst != null:
		inst.name = node_name
		inst.position = pos
		inst.rotation_degrees = rot_deg
		add_child(inst)


func _get_or_make_mat(
	cache: Dictionary,
	key: String,
	albedo: Color,
	roughness: float,
	metallic: float,
	emission: Color = Color.BLACK,
	emission_energy: float = 0.0
) -> StandardMaterial3D:
	if cache.has(key):
		return cache[key] as StandardMaterial3D
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.albedo_color = albedo
	m.roughness = roughness
	m.metallic = metallic
	if emission_energy > 0.0:
		m.emission_enabled = true
		m.emission = emission
		m.emission_energy_multiplier = emission_energy
	cache[key] = m
	return m
