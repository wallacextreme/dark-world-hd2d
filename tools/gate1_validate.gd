extends SceneTree


func _init() -> void:
	var errors: int = 0

	# Check GLB models
	var glbs: Array[String] = [
		"house_a.glb", "house_b.glb", "stone_bridge.glb",
		"street_lamp.glb", "props_barrel_crate.glb", "shop_sign.glb", "tree_stylized.glb"
	]
	for g: String in glbs:
		var path: String = "res://assets/models/%s" % g
		var packed: PackedScene = load(path) as PackedScene
		if packed == null:
			push_error("GATE 1 FAIL: Could not load %s" % path)
			errors += 1
		else:
			var inst: Node = packed.instantiate()
			var col_count: int = _count_collisions(inst)
			print("[GLB] %s -> static_bodies=%d" % [g, col_count])
			inst.free()

	# Check AssetManifest + Sprites
	for k: String in AssetManifest.get_all_keys():
		var entry: Dictionary = AssetManifest.get_entry(k)
		var tex: Texture2D = AssetManifest.load_sprite_texture(k)
		if tex == null:
			push_error("GATE 1 FAIL: Missing sprite for key %s" % k)
			errors += 1
		else:
			var tw: int = int(tex.get_width())
			var th: int = int(tex.get_height())
			if tw != int(entry.get("width", 0)) or th != int(entry.get("height", 0)):
				push_error("GATE 1 FAIL: Dimension mismatch for %s" % k)
				errors += 1
			print("[SPRITE] %s -> %dx%d (%dx%d frames)" % [k, tw, th, int(entry.get("hframes", 0)), int(entry.get("vframes", 0))])

	# Check 11 WAV files
	var wavs: Array[String] = [
		"rain_loop", "ui_move", "ui_confirm", "ui_cancel", "hit_normal",
		"hit_weakness", "shield_break", "magic_fire", "magic_thunder", "magic_heal", "limit_break"
	]
	for w: String in wavs:
		var wp: String = "res://assets/audio/%s.wav" % w
		if load(wp) == null:
			push_error("GATE 1 FAIL: Could not load %s" % wp)
			errors += 1
	print("[AUDIO] Verified %d/11 WAV streams." % wavs.size())

	# Check CharacterData & EnemyData .tres
	var vael: CharacterData = load("res://resources/characters/vael.tres") as CharacterData
	var lyra: CharacterData = load("res://resources/characters/lyra.tres") as CharacterData
	var soldado: EnemyData = load("res://resources/enemies/soldado_imperial.tres") as EnemyData
	var lobo: EnemyData = load("res://resources/enemies/lobo_magitek.tres") as EnemyData
	if vael == null or lyra == null or soldado == null or lobo == null:
		push_error("GATE 1 FAIL: Missing .tres character/enemy resources")
		errors += 1
	else:
		print("[CHAR] Vael ATK=%d MAG=%d DEF=%d VEL=%d ELEM=%s" % [
			vael.get_total_ataque(), vael.get_total_magia(), vael.get_total_defesa(),
			vael.get_total_velocidade(), EquipmentData.element_to_name(vael.get_attack_element())
		])
		print("[CHAR] Lyra ATK=%d MAG=%d DEF=%d VEL=%d ELEM=%s" % [
			lyra.get_total_ataque(), lyra.get_total_magia(), lyra.get_total_defesa(),
			lyra.get_total_velocidade(), EquipmentData.element_to_name(lyra.get_attack_element())
		])
		print("[ENEMY] %s HP=%d Shields=%d" % [soldado.nome, soldado.max_hp, soldado.max_shields])
		print("[ENEMY] %s HP=%d Shields=%d" % [lobo.nome, lobo.max_hp, lobo.max_shields])

	if errors == 0:
		print("GATE 1 PASSED WITH 0 ERRORS.")
	else:
		print("GATE 1 FAILED WITH %d ERRORS." % errors)
	quit(errors)


func _count_collisions(node: Node) -> int:
	var c: int = 1 if node is StaticBody3D else 0
	for child: Node in node.get_children():
		c += _count_collisions(child)
	return c
