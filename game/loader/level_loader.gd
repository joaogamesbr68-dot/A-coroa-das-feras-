class_name LevelLoader
extends RefCounted
## Loader único: lê o mesmo .lvl.json usado por tools/level_lab.py e monta a sala.

const SOLID_CHARS := "#TRWH"
const WATER_CHARS := "~"

static func read_level(level_id: String) -> Dictionary:
	for base: String in ["res://levels/", "res://levels/world/", "res://levels/temple/", "res://levels/lab/", "res://levels/fixtures/"]:
		var p := base + level_id + ".lvl.json"
		if FileAccess.file_exists(p):
			var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(p))
			if typeof(d) == TYPE_DICTIONARY:
				return d
	if FileAccess.file_exists(level_id):
		var d2: Variant = JSON.parse_string(FileAccess.get_file_as_string(level_id))
		if typeof(d2) == TYPE_DICTIONARY:
			return d2
	push_error("nível não encontrado: %s" % level_id)
	return {}

## Espelho horizontal — mesma regra de tools/dungeon_forge.py:flip_level.
static func flip_level(src: Dictionary) -> Dictionary:
	var d: Dictionary = src.duplicate(true)
	var w: int = int(d["size_tiles"]["w"])
	var rows: Array = []
	for row: String in d["grid"]:
		var r := ""
		for i in range(row.length() - 1, -1, -1):
			r += row[i]
		rows.append(r)
	d["grid"] = rows
	if d.has("terrain"):
		var trows: Array = []
		for row2: String in d["terrain"]:
			var r2 := ""
			for i2 in range(row2.length() - 1, -1, -1):
				r2 += row2[i2]
			trows.append(r2)
		d["terrain"] = trows
	for e: Dictionary in d["entities"]:
		e["x"] = w - 1 - int(e["x"])
		var p: Dictionary = e.get("params", {})
		if p.has("cells"):
			var nc: Array = []
			for c: Array in p["cells"]:
				nc.append([w - 1 - int(c[0]), int(c[1])])
			p["cells"] = nc
		if p.has("facing"):
			p["facing"] = {"E": "W", "W": "E"}.get(str(p["facing"]), p["facing"])
	if d.has("sockets"):
		var ns: Dictionary = {}
		for side: String in d["sockets"]:
			var c2: Array = d["sockets"][side]
			var nside: String = {"E": "W", "W": "E"}.get(side, side)
			var nx: int = (w - 2 - int(c2[0])) if (side == "N" or side == "S") else (w - 1 - int(c2[0]))
			ns[nside] = [nx, int(c2[1])]
		d["sockets"] = ns
	return d

## opts: {flip: bool, socket_links: {lado: {to, state:"open"|"locked"|"wall"}}, flag_prefix}
static func build(world: World, src: Dictionary, opts: Dictionary = {}) -> Room:
	var d: Dictionary = flip_level(src) if opts.get("flip", false) else src
	var room := Room.new()
	room.name = "Room_" + str(d.get("id", "?"))
	room.data = d
	room.level_id = str(d.get("id", "?"))
	room.flipped = bool(opts.get("flip", false))
	room.flag_prefix = str(opts.get("flag_prefix", room.level_id + ":"))
	room.w = int(d["size_tiles"]["w"])
	room.h = int(d["size_tiles"]["h"])
	room.grid_rows = d["grid"]
	room.terrain_rows = d.get("terrain", [])
	room.cells.resize(room.w * room.h)
	for y in range(room.h):
		var row: String = d["grid"][y]
		for x in range(room.w):
			var ch := row[x]
			var k := Room.C_FLOOR
			if SOLID_CHARS.contains(ch):
				k = Room.C_SOLID
			elif WATER_CHARS.contains(ch):
				k = Room.C_WATER
			room.cells[room.idx(x, y)] = k
	var layer := str(d.get("art_layer", "greybox"))
	if layer == "world" or layer == "temple":
		var ta := TerrainArt.new()
		ta.room = room
		ta.temple = layer == "temple"
		room.ground.add_child(ta)
	else:
		var gg := GroundGreybox.new()
		gg.room = room
		room.ground.add_child(gg)
	var clear: Dictionary = d.get("clear", {"type": "none"})
	room.clear_type = str(clear.get("type", "none"))
	room.clear_flag = str(clear.get("flag", ""))
	# sockets do templo
	var links: Dictionary = opts.get("socket_links", {})
	if d.has("sockets"):
		for side: String in d["sockets"]:
			var sc: Array = d["sockets"][side]
			room.sockets[side] = Vector2i(int(sc[0]), int(sc[1]))
		room.socket_links = links
		for side2: String in room.sockets:
			var link: Dictionary = links.get(side2, {"state": "wall"})
			var c: Vector2i = room.sockets[side2]
			for oc: Vector2i in socket_cells(room, side2, c):
				if link.get("state", "wall") == "wall":
					room.cells[room.idx(oc.x, oc.y)] = Room.C_SOLID
	# entidades
	for e: Dictionary in d["entities"]:
		var ent := EntityFactory.create(e)
		if ent == null:
			continue
		ent.setup(world, room, e)
		room.add_entity(ent)
		if e["type"] == "bridge":
			var cells_arr: Array = e.get("params", {}).get("cells", [[e["x"], e["y"]]])
			for cc: Array in cells_arr:
				room.bridge_cells[Vector2i(int(cc[0]), int(cc[1]))] = str(e.get("params", {}).get("requires", ""))
	# portas de socket (geradas pelo layout)
	for side3: String in room.sockets:
		var link2: Dictionary = links.get(side3, {"state": "wall"})
		if link2.get("state", "wall") == "wall":
			continue
		var door := WorldObject.new()
		var c3: Vector2i = room.sockets[side3]
		var dd := {"id": "socket_" + side3, "type": "socket_door", "x": c3.x, "y": c3.y,
			"params": {"side": side3, "state": link2.get("state", "open"), "to": link2.get("to", "")}}
		door.setup(world, room, dd)
		room.add_entity(door)
	return room

## Células da abertura do socket (N/S: 2 colunas; E/W: 3 linhas) — ver levels/FORMAT.md.
static func socket_cells(room: Room, side: String, c: Vector2i) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	match side:
		"N", "S":
			out.append(c)
			out.append(c + Vector2i(1, 0))
		_:
			out.append(c + Vector2i(0, -1))
			out.append(c)
			out.append(c + Vector2i(0, 1))
	return out
