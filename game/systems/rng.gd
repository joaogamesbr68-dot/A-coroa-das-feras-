class_name XorShift32
extends RefCounted
## PRNG determinístico espelhado de tools/acf_common.py (paridade bit a bit).

var state: int = 0

func _init(seed: int = 0) -> void:
	var s: int = (seed * 2654435761 + 0x9E3779B9) & 0xFFFFFFFF
	state = s if s != 0 else 0x6D2B79F5

func next_u32() -> int:
	var x: int = state
	x ^= (x << 13) & 0xFFFFFFFF
	x ^= x >> 17
	x ^= (x << 5) & 0xFFFFFFFF
	state = x & 0xFFFFFFFF
	return state

func randi_n(n: int) -> int:
	assert(n > 0)
	return next_u32() % n

func shuffle(items: Array) -> Array:
	var i: int = items.size() - 1
	while i > 0:
		var j: int = randi_n(i + 1)
		var tmp: Variant = items[i]
		items[i] = items[j]
		items[j] = tmp
		i -= 1
	return items
