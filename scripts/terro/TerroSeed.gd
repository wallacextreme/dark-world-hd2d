class_name TerroSeed
extends RefCounted

const U31_MASK: int = 0x7FFFFFFF


static func _mix31(acc: int, val: int) -> int:
	var x: int = (acc ^ (val & U31_MASK)) & U31_MASK
	x = ((x * 1103515245) + 12345) & U31_MASK
	x = (x ^ (x >> 13)) & U31_MASK
	x = (x * 48271) & U31_MASK
	return x


static func hash_string_64(text: String) -> int:
	var lo: int = 0x13572468
	var hi: int = 0x24681357
	var bytes: PackedByteArray = text.to_utf8_buffer()
	for i: int in range(bytes.size()):
		var b: int = int(bytes[i])
		lo = _mix31(lo, b + (i * 17))
		hi = _mix31(hi, (b << 5) ^ lo ^ (i * 31))
	var combined: int = ((hi & U31_MASK) << 31) | (lo & U31_MASK)
	if combined == 0:
		combined = 1
	return combined


static func derive_floor_seed(
	master_seed: int,
	expedition_id: String,
	structure: TerroTypes.Structure,
	region_idx: int,
	floor_num: int,
	attempt: int = 0
) -> int:
	var lo: int = int(master_seed & U31_MASK)
	var hi: int = int((master_seed >> 31) & U31_MASK)
	var exp_hash: int = hash_string_64(expedition_id)
	lo = _mix31(lo, int(exp_hash & U31_MASK))
	hi = _mix31(hi, int((exp_hash >> 31) & U31_MASK))
	lo = _mix31(lo, int(structure) * 7919 + region_idx * 104729 + floor_num * 31337)
	hi = _mix31(hi, floor_num * 65537 + attempt * 997 + int(structure) * 131)
	var out: int = ((hi & U31_MASK) << 31) | (lo & U31_MASK)
	if out == 0:
		out = 1
	return out


static func derive_sub_seed(floor_seed: int, salt: String) -> int:
	var salt_hash: int = hash_string_64(salt)
	var lo: int = _mix31(int(floor_seed & U31_MASK), int(salt_hash & U31_MASK))
	var hi: int = _mix31(int((floor_seed >> 31) & U31_MASK), int((salt_hash >> 31) & U31_MASK) ^ lo)
	var out: int = ((hi & U31_MASK) << 31) | (lo & U31_MASK)
	if out == 0:
		out = 1
	return out


static func create_rng(seed_val: int) -> RandomNumberGenerator:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = maxi(1, seed_val)
	return rng


static func generate_master_seed() -> int:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.randomize()
	var lo: int = int(rng.randi()) & U31_MASK
	var hi: int = int(rng.randi()) & U31_MASK
	var out: int = (hi << 31) | lo
	if out == 0:
		out = 918273645
	return out
