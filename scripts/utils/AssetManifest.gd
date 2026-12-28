class_name AssetManifest
extends RefCounted

const MANIFEST_PATH: String = "res://assets/asset_manifest.json"

static var _cache: Dictionary = {}


static func _ensure_loaded() -> void:
	if not _cache.is_empty():
		return
	if not FileAccess.file_exists(MANIFEST_PATH):
		push_error("AssetManifest: missing %s" % MANIFEST_PATH)
		return
	var file: FileAccess = FileAccess.open(MANIFEST_PATH, FileAccess.READ)
	var text: String = file.get_as_text()
	var parsed: Variant = JSON.parse_string(text)
	if parsed is Dictionary:
		_cache = parsed
	else:
		push_error("AssetManifest: invalid JSON in %s" % MANIFEST_PATH)


static func get_entry(key: String) -> Dictionary:
	_ensure_loaded()
	if _cache.has(key):
		return _cache[key] as Dictionary
	push_warning("AssetManifest: unknown key '%s'" % key)
	return {}


static func has_entry(key: String) -> bool:
	_ensure_loaded()
	return _cache.has(key)


static func get_all_keys() -> Array[String]:
	_ensure_loaded()
	var keys: Array[String] = []
	for k: Variant in _cache.keys():
		keys.append(str(k))
	return keys


static func load_sprite_texture(key: String) -> Texture2D:
	const POSES = preload("res://scripts/world/ActorMotion.gd").SHEETS
	if POSES.has(key):
		return POSES[key]
	var entry: Dictionary = get_entry(key)
	var path: String = str(entry.get("path", ""))
	if path.is_empty() or not ResourceLoader.exists(path):
		return null
	return load(path) as Texture2D


static func load_emissive_texture(key: String) -> Texture2D:
	var entry: Dictionary = get_entry(key)
	var path: String = str(entry.get("emissive_path", ""))
	if path.is_empty() or not ResourceLoader.exists(path):
		return null
	return load(path) as Texture2D


static func load_normal_texture(key: String) -> Texture2D:
	var entry: Dictionary = get_entry(key)
	var path: String = str(entry.get("normal_path", ""))
	if path.is_empty():
		var sprite_path: String = str(entry.get("path", ""))
		if sprite_path.ends_with("_sheet_v2.png"):
			path = sprite_path.replace("_sheet_v2.png", "_normal_v2.png")
		else:
			path = "res://assets/sprites/%s_normal_v2.png" % key
	if path.is_empty() or not ResourceLoader.exists(path):
		return null
	return load(path) as Texture2D
