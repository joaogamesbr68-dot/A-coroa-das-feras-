class_name GroundGreybox
extends Node2D
## Desenho greybox da grade (G1–G4). Substituído pela arte de terreno no G5 (TerrainArt).

var room: Room

const GROUND := {"g": Color("#95B04A"), "p": Color("#C8A66E"), "s": Color("#A39488"), "c": Color("#D9C7B4"),
	"d": Color("#8A6A4A"), "m": Color("#A9A83A")}

func _draw() -> void:
	var T := float(Room.TILE)
	for y in range(room.h):
		var row: String = room.grid_rows[y]
		var trow: String = room.terrain_rows[y] if y < room.terrain_rows.size() else ""
		for x in range(room.w):
			var ch := row[x]
			var r := Rect2(x * T, y * T, T, T)
			var k := room.static_kind(x, y)
			var base: Color = GROUND.get(trow[x] if x < trow.length() else "g", GROUND["g"])
			if k == Room.C_SOLID:
				match ch:
					"T": base = Color("#355E55")
					"R": base = Color("#7E746A")
					"H": base = Color("#C45D43")
					_: base = Color("#5E544B")
			elif k == Room.C_WATER:
				base = Color("#42B9BE")
			draw_rect(r, base)
			if k == Room.C_SOLID:
				draw_rect(Rect2(x * T, y * T + T * 0.75, T, T * 0.25), base.darkened(0.25))
			else:
				draw_rect(r, Color(0, 0, 0, 0.06), false, 1.0)
