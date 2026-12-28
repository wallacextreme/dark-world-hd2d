extends RefCounted

# Four distinct atlas cells. A blink lasts 100 ms every second breath.
const SHEETS := {
	"vael": preload("res://assets/sprites/poses/vael.res"),
	"lyra": preload("res://assets/sprites/poses/lyra.res"),
	"kael": preload("res://assets/sprites/poses/kael.res"),
	"sera": preload("res://assets/sprites/poses/sera.res"),
	"npc_villager": preload("res://assets/sprites/poses/npc_villager.res"),
	"npc_guard": preload("res://assets/sprites/poses/npc_guard.res"),
}

# Keep field-only inbetweens out of the battle atlas and its auxiliary maps.
const STRIDES := {
	"vael": preload("res://assets/sprites/poses/performance_vael.res"),
	"lyra": preload("res://assets/sprites/poses/performance_lyra.res"),
	"kael": preload("res://assets/sprites/poses/performance_kael.res"),
	"sera": preload("res://assets/sprites/poses/performance_sera.res"),
	"wallace": preload("res://assets/sprites/poses/performance_wallace.res"),
}
var has_stride := false
var clock := 0.0
var period := 2.1
var active := false
var walking := false
var distance := 0.0
var stride := 1.04
var settling := 0.0
var support := 0


func bind(key: String, identity: String = "") -> void:
	has_stride = STRIDES.has(key)
	active = SHEETS.has(key)
	var phase := (key + identity).hash()
	period = 1.82 + float(phase % 53) / 100.0
	clock = float(phase % 421) * 0.01
	stride = {"lyra":.93,"kael":1.07,"sera":.98,"wallace":1.12}.get(key,1.04)
	distance = stride * float(phase%17)/10.0 if has_stride else 0.0
	settling = 0.0
	walking = false


func rest(delta: float) -> int:
	clock = fmod(clock + delta, period * 2.0)
	if clock < 0.10:
		return 3
	var t := fmod(clock, period) / period
	if t < 0.29 or t >= 0.88:
		return 0
	return 2 if t >= 0.49 and t < 0.67 else 1


func setup_field(sprite: Sprite3D, key: String, entry: Dictionary) -> void:
	bind(key)
	sprite.frame = 0
	sprite.texture = STRIDES[key] if has_stride else AssetManifest.load_sprite_texture(key)
	sprite.hframes = 4 if has_stride else int(entry.get("hframes", 4))
	sprite.vframes = 4 if has_stride else int(entry.get("vframes", 5))


func advance(delta: float, moving: bool, step: float, frames: int) -> int:
	if has_stride:
		if moving:
			settling = 0.0
			walking = true
			distance = fmod(distance + minf(step,stride),stride*2.0)
			var phase := fmod(distance,stride)/stride
			support = 0 if distance < stride else 1
			var index := 0 if phase < .27 else (1 if phase < .49 else (2 if phase < .76 else 3))
			return index + 4*support
		if walking:
			walking = false
			settling = .16
			clock = period*.94
			distance = stride*(1-support+.52)
		# Idle row is zero. Last row contains two recovery cells per supporting foot.
		if settling > 0.0:
			settling -= delta
			return 12 + 2*support + (1 if settling < .09 else 0)
	if moving != walking:
		walking = moving
		distance = 0.0
	if moving:
		distance = fmod(distance + minf(step,1.04),0.52*frames)
		# Longer foot plants, shorter passing poses.
		if frames == 4:
			var half_cycle := fmod(distance,1.04)
			return (2 if distance >= 1.04 else 0) + (1 if half_cycle > 0.58 else 0)
		return int(distance / 0.52) % frames
	if active:
		return rest(delta)
	clock = fmod(clock + delta,frames/3.2)
	return int(clock*3.2) % frames
