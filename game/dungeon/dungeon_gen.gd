class_name DungeonGen
extends RefCounted
## Espelho de tools/dungeon_forge.py (GEN_VERSION dungeon_forge/1). Mesma sequência de chamadas ao PRNG.

const GEN_VERSION := "dungeon_forge/1"
const STEP := {"N": Vector2i(0, -1), "S": Vector2i(0, 1), "E": Vector2i(1, 0), "W": Vector2i(-1, 0)}
const OPP := {"N": "S", "S": "N", "E": "W", "W": "E"}

static func generate(seed: int, bp: Dictionary) -> Dictionary:
	var rng := XorShift32.new(seed)
	var order: Array = []
	for item: Variant in bp.get("mandatory", []):
		if typeof(item) == TYPE_ARRAY:
			var arr: Array = item
			order.append(str(arr[rng.randi_n(arr.size())]))
		else:
			order.append(str(item))
	var sr: Array = bp.get("shuffle_range", [1, 3])
	var a: int = int(sr[0])
	var b: int = int(sr[1])
	var mid: Array = order.slice(a, b + 1)
	rng.shuffle(mid)
	for i in range(mid.size()):
		order[a + i] = mid[i]
	var rooms: Dictionary = {}
	var occupied: Dictionary = {}
	var cur := Vector2i.ZERO
	rooms[order[0]] = {"cell": [0, 0], "doors": {"S": "ENTRANCE"}}
	occupied[cur] = order[0]
	for i in range(1, order.size()):
		var prev: String = order[i - 1]
		var r: String = order[i]
		var opts: Array = []
		for d: String in ["N", "E", "W"]:
			var c: Vector2i = cur + STEP[d]
			if not occupied.has(c) and c != Vector2i(0, 1):
				opts.append(d)
		var dsel: String = opts[rng.randi_n(opts.size())]
		var nxt: Vector2i = cur + STEP[dsel]
		rooms[prev]["doors"][dsel] = r
		rooms[r] = {"cell": [nxt.x, nxt.y], "doors": {OPP[dsel]: prev}}
		occupied[nxt] = r
		cur = nxt
	rooms[order[-1]]["exit"] = "PORTAL_B01"
	for r: String in order:
		rooms[r]["flip"] = rng.randi_n(2)
	var optional: Dictionary = {}
	for opt: Variant in bp.get("optional", []):
		var cands: Array = []
		for k in range(a, b + 1):
			var host: String = order[k]
			var hc := Vector2i(int(rooms[host]["cell"][0]), int(rooms[host]["cell"][1]))
			for side: String in ["E", "W", "N"]:
				var c2: Vector2i = hc + STEP[side]
				if not occupied.has(c2) and c2 != Vector2i(0, 1) and not rooms[host]["doors"].has(side):
					cands.append([host, side, c2])
		if cands.size() > 0:
			var pick: Array = cands[rng.randi_n(cands.size())]
			var hs: String = pick[0]
			var sd: String = pick[1]
			var cc: Vector2i = pick[2]
			rooms[hs]["doors"][sd] = str(opt)
			rooms[str(opt)] = {"cell": [cc.x, cc.y], "doors": {OPP[sd]: hs}, "flip": rng.randi_n(2)}
			occupied[cc] = str(opt)
			optional[str(opt)] = {"attached_to": hs, "side": sd}
	var out := {"generator_version": GEN_VERSION, "seed": seed, "order": order, "rooms": rooms, "optional": optional}
	out["hash"] = JSON.stringify(out, "", true).sha256_text()
	return out

## Porta de entrada da sala r (lado pelo qual se chega vindo da sala anterior na ordem).
static func entry_side(layout: Dictionary, r: String) -> String:
	var order: Array = layout["order"]
	var i := order.find(r)
	if i == 0:
		return "S"
	if i < 0:
		var doors: Dictionary = layout["rooms"][r]["doors"]
		return doors.keys()[0]
	var prev: String = order[i - 1]
	var dd: Dictionary = layout["rooms"][r]["doors"]
	for s: String in dd:
		if dd[s] == prev:
			return s
	return "S"
