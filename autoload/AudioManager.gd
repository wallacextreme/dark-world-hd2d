extends Node

const SFX_POOL_SIZE: int = 8
const SETTINGS_PATH: String = "user://settings.cfg"

var _sfx_players: Array[AudioStreamPlayer] = []
var _closing := false
var _sfx_cursor: int = 0
var _ambience_player: AudioStreamPlayer = null
var _bgm_player_a: AudioStreamPlayer = null
var _bgm_player_b: AudioStreamPlayer = null
var _active_bgm_idx: int = 0
var _current_bgm_id: String = ""
var _last_area_bgm_id: String = "bgm_village"
var _bgm_tween: Tween = null
var _stream_cache: Dictionary = {}

var master_volume_db: float = -4.0
var ambience_volume_db: float = -12.0

var bus_volumes_linear: Dictionary = {
	"Master": 0.90,
	"BGM": 0.80,
	"SFX": 0.90,
}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().auto_accept_quit = false
	for i: int in range(SFX_POOL_SIZE):
		var player: AudioStreamPlayer = AudioStreamPlayer.new()
		player.name = "SFX_%d" % i
		player.bus = &"SFX"
		player.volume_db = master_volume_db
		add_child(player)
		_sfx_players.append(player)

	_ambience_player = AudioStreamPlayer.new()
	_ambience_player.name = "AmbiencePlayer"
	_ambience_player.bus = &"SFX"
	_ambience_player.volume_db = ambience_volume_db
	add_child(_ambience_player)

	_bgm_player_a = AudioStreamPlayer.new()
	_bgm_player_a.name = "BGMPlayerA"
	_bgm_player_a.bus = &"BGM"
	_bgm_player_a.volume_db = 0.0
	add_child(_bgm_player_a)

	_bgm_player_b = AudioStreamPlayer.new()
	_bgm_player_b.name = "BGMPlayerB"
	_bgm_player_b.bus = &"BGM"
	_bgm_player_b.volume_db = -40.0
	add_child(_bgm_player_b)

	call_deferred("load_settings")


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and is_inside_tree():
		quit_game()


func quit_game() -> void:
	if _closing: return
	_closing = true
	var tree := get_tree()
	if _release_audio():
		# Allow both the mixer and main thread to retire the last voices.
		var deadline := Time.get_ticks_msec() + 120
		var previous := AudioServer.get_time_since_last_mix()
		var buffers := 0
		while buffers < 2 and Time.get_ticks_msec() < deadline:
			await tree.process_frame
			var elapsed := AudioServer.get_time_since_last_mix()
			if elapsed < previous: buffers += 1
			previous = elapsed
		await tree.process_frame
	tree.quit()


func _release_audio() -> bool:
	# Stop both sides of a crossfade as well as ambient and one-shot voices.
	if _bgm_tween != null and _bgm_tween.is_valid():
		_bgm_tween.kill()
	_bgm_tween = null
	for child in get_children():
		if child is AudioStreamPlayer:
			child.stop()
			child.stream = null
	var had_audio := not _stream_cache.is_empty()
	_stream_cache.clear()
	return had_audio


func _exit_tree() -> void:
	# Direct SceneTree.quit() from tests leaves no process frames to await.
	if _release_audio():
		# The mixer retires stopped playbacks on its next buffers. Bound the
		# wait even when an audio device has already disconnected.
		var deadline := Time.get_ticks_msec() + 120
		var previous := AudioServer.get_time_since_last_mix()
		var buffers := 0
		while buffers < 2 and Time.get_ticks_msec() < deadline:
			OS.delay_msec(1)
			var elapsed := AudioServer.get_time_since_last_mix()
			if elapsed < previous: buffers += 1
			previous = elapsed


func play_sfx(sfx_name: String, pitch_scale: float = 1.0, volume_offset_db: float = 0.0) -> void:
	if _closing: return
	var path: String = "res://assets/audio/%s.wav" % sfx_name
	var stream: AudioStream = _get_stream(path)
	if stream == null:
		return
	var player: AudioStreamPlayer = _sfx_players[_sfx_cursor]
	_sfx_cursor = (_sfx_cursor + 1) % SFX_POOL_SIZE
	player.stream = stream
	player.pitch_scale = pitch_scale
	player.volume_db = master_volume_db + volume_offset_db
	player.play()


func start_ambience(track_name: String = "rain_loop") -> void:
	if _closing: return
	var path: String = "res://assets/audio/%s.wav" % track_name
	var stream: AudioStream = _get_stream(path)
	if stream == null:
		return
	_configure_wav_loop(stream)
	if _ambience_player.stream != stream or not _ambience_player.playing:
		_ambience_player.stream = stream
		_ambience_player.volume_db = ambience_volume_db
		_ambience_player.play()


func stop_ambience() -> void:
	if _ambience_player != null:
		_ambience_player.stop()


func set_ambience_volume(db: float) -> void:
	ambience_volume_db = db
	if _ambience_player != null:
		_ambience_player.volume_db = db


func play_bgm(track_id: String, crossfade_duration: float = 0.9, remember_as_area: bool = false) -> void:
	if _closing: return
	if track_id.is_empty():
		return
	if remember_as_area or track_id in ["bgm_village", "bgm_interior", "bgm_ruins", "bgm_terro_sanctuary", "bgm_terro_fosso", "bgm_terro_torre"]:
		_last_area_bgm_id = track_id

	var active_player: AudioStreamPlayer = _bgm_player_a if _active_bgm_idx == 0 else _bgm_player_b
	if _current_bgm_id == track_id and active_player != null and active_player.playing:
		return

	var path: String = "res://assets/audio/music/%s.wav" % track_id
	var stream: AudioStream = _get_stream(path)
	if stream == null:
		return
	_configure_wav_loop(stream)

	var incoming_idx: int = 1 if _active_bgm_idx == 0 else 0
	var incoming: AudioStreamPlayer = _bgm_player_a if incoming_idx == 0 else _bgm_player_b
	var outgoing: AudioStreamPlayer = active_player

	_current_bgm_id = track_id
	_active_bgm_idx = incoming_idx

	if _bgm_tween != null and _bgm_tween.is_valid():
		_bgm_tween.kill()

	incoming.stream = stream
	var target_db: float = -3.0 if track_id == "bgm_victory" else -2.0
	if crossfade_duration <= 0.05 or outgoing == null or not outgoing.playing:
		if outgoing != null:
			outgoing.stop()
		incoming.volume_db = target_db
		incoming.play()
		return

	incoming.volume_db = -40.0
	incoming.play()
	_bgm_tween = create_tween().set_parallel(true)
	_bgm_tween.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_bgm_tween.tween_property(incoming, "volume_db", target_db, crossfade_duration).set_trans(Tween.TRANS_SINE)
	_bgm_tween.tween_property(outgoing, "volume_db", -42.0, crossfade_duration).set_trans(Tween.TRANS_SINE)
	_bgm_tween.chain().tween_callback(func() -> void:
		if is_instance_valid(outgoing) and outgoing != (_bgm_player_a if _active_bgm_idx == 0 else _bgm_player_b):
			outgoing.stop()
	)


func restore_area_bgm(crossfade_duration: float = 0.8) -> void:
	if not _last_area_bgm_id.is_empty():
		play_bgm(_last_area_bgm_id, crossfade_duration, false)


func stop_bgm(fade_duration: float = 0.5) -> void:
	_current_bgm_id = ""
	if _bgm_tween != null and _bgm_tween.is_valid():
		_bgm_tween.kill()
	if fade_duration <= 0.05:
		_bgm_player_a.stop()
		_bgm_player_b.stop()
		return
	_bgm_tween = create_tween().set_parallel(true)
	_bgm_tween.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_bgm_tween.tween_property(_bgm_player_a, "volume_db", -42.0, fade_duration)
	_bgm_tween.tween_property(_bgm_player_b, "volume_db", -42.0, fade_duration)
	_bgm_tween.chain().tween_callback(func() -> void:
		_bgm_player_a.stop()
		_bgm_player_b.stop()
	)


func get_current_bgm_id() -> String:
	return _current_bgm_id


func get_active_bgm_stream() -> AudioStream:
	var active_player: AudioStreamPlayer = _bgm_player_a if _active_bgm_idx == 0 else _bgm_player_b
	return active_player.stream if active_player != null else null


func is_bgm_playing() -> bool:
	var active_player: AudioStreamPlayer = _bgm_player_a if _active_bgm_idx == 0 else _bgm_player_b
	return active_player != null and active_player.playing


func set_bus_volume(bus_name: String, linear_value: float) -> void:
	var clamped: float = clampf(linear_value, 0.0, 1.0)
	bus_volumes_linear[bus_name] = clamped
	var idx: int = AudioServer.get_bus_index(bus_name)
	if idx >= 0:
		AudioServer.set_bus_mute(idx, clamped <= 0.005)
		AudioServer.set_bus_volume_db(idx, linear_to_db(maxf(clamped, 0.001)))


func get_bus_volume(bus_name: String) -> float:
	return float(bus_volumes_linear.get(bus_name, 0.85))


func save_settings() -> void:
	var cfg: ConfigFile = ConfigFile.new()
	cfg.set_value("audio", "master_volume", get_bus_volume("Master"))
	cfg.set_value("audio", "bgm_volume", get_bus_volume("BGM"))
	cfg.set_value("audio", "sfx_volume", get_bus_volume("SFX"))
	var gm: Node = get_node_or_null("/root/GameManager")
	if gm != null:
		cfg.set_value("graphics", "ultra_graphics", bool(gm.get("ultra_graphics")))
		cfg.set_value("camera", "default_camera_mode", int(gm.get("camera_mode")))
	cfg.save(SETTINGS_PATH)


func load_settings() -> void:
	var cfg: ConfigFile = ConfigFile.new()
	var err: Error = cfg.load(SETTINGS_PATH)
	if err != OK:
		set_bus_volume("Master", 0.90)
		set_bus_volume("BGM", 0.80)
		set_bus_volume("SFX", 0.90)
		return
	set_bus_volume("Master", float(cfg.get_value("audio", "master_volume", 0.90)))
	set_bus_volume("BGM", float(cfg.get_value("audio", "bgm_volume", 0.80)))
	set_bus_volume("SFX", float(cfg.get_value("audio", "sfx_volume", 0.90)))
	var gm: Node = get_node_or_null("/root/GameManager")
	if gm != null:
		gm.set("ultra_graphics", bool(cfg.get_value("graphics", "ultra_graphics", true)))
		var cam_mode_int: int = int(cfg.get_value("camera", "default_camera_mode", 0))
		if gm.has_method("set_camera_mode"):
			gm.call("set_camera_mode", clampi(cam_mode_int, 0, 2), int(gm.get("isometric_yaw_step")))


func _configure_wav_loop(stream: AudioStream) -> void:
	if stream is AudioStreamWAV:
		var wav: AudioStreamWAV = stream as AudioStreamWAV
		var bytes_per_sample: int = 2 if wav.format == AudioStreamWAV.FORMAT_16_BITS else 1
		var channels: int = 2 if wav.stereo else 1
		var frame_bytes: int = maxi(1, bytes_per_sample * channels)
		wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
		wav.loop_begin = 0
		wav.loop_end = int(wav.data.size() / frame_bytes)


func _get_stream(path: String) -> AudioStream:
	if _stream_cache.has(path):
		return _stream_cache[path] as AudioStream
	if not ResourceLoader.exists(path):
		push_warning("AudioManager: missing stream %s" % path)
		return null
	var loaded: AudioStream = load(path) as AudioStream
	if loaded != null:
		_stream_cache[path] = loaded
	return loaded
