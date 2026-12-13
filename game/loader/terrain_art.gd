class_name TerrainArt
extends Node2D
## MP01 — arte de terreno PROVISÓRIA desenhada por código (sem assets externos), na linguagem da bíblia
## artística: top-down oblíqua, formas arredondadas, contorno escuro orgânico (ink), rampas de 2–3 tons da
## paleta art/palette.txt. Substitui o GroundGreybox nas áreas "world" e "temple". Não é a arte do G5
## (que exige SVG autoral + auditoria + aprovação humana); serve para o protótipo jogável ser legível e coerente.

var room: Room
var temple: bool = false

const INK := Color("#302A32")
const GRASS := Color("#95B04A")
const GRASS_L := Color("#B9C95A")
const GRASS_D := Color("#6F8E3A")
const FOREST := Color("#355E55")
const FOREST_L := Color("#4E7F5E")
const FOREST_D := Color("#2B4A44")
const BARK := Color("#7A4E3A")
const PATH := Color("#C8A66E")
const PATH_D := Color("#A8844F")
const COBBLE := Color("#D9C7B4")
const STONE := Color("#A39488")
const STONE_L := Color("#C9BBAA")
const STONE_D := Color("#5E544B")
const WATER := Color("#42B9BE")
const WATER_D := Color("#2E95A3")
const FOAM := Color("#B6ECE6")
const ROOF := Color("#C45D43")
const ROOF_D := Color("#933F31")
const CREAM := Color("#F4E4BB")
const LEATHER := Color("#985D38")
const MOSS := Color("#A9A83A")
const FLOWERS := [Color("#F4E4BB"), Color("#EFC15A"), Color("#E9AB76"), Color("#70E4D8")]

func _h(x: int, y: int, k: int) -> float:
	var v := sin(float(x) * 12.9898 + float(y) * 78.233 + float(k) * 37.719) * 43758.5453
	return v - floorf(v)

func _ch(x: int, y: int) -> String:
	if y < 0 or y >= room.h or x < 0 or x >= room.w:
		return "#" if temple else "T"
	return room.grid_rows[y][x]

func _ter(x: int, y: int) -> String:
	if y < 0 or y >= room.terrain_rows.size():
		return "g"
	var r: String = room.terrain_rows[y]
	return r[x] if x < r.length() else "g"

func _floor(x: int, y: int) -> bool:
	return room.in_bounds(x, y) and room.static_kind(x, y) != Room.C_SOLID and room.static_kind(x, y) != Room.C_WATER

func _draw() -> void:
	if temple:
		_draw_temple()
	elif ArtTest.on():
		_draw_world_t01()
	else:
		_draw_world()

## ------------------------------------------------------------------ TESTE01 (arte gerada, chave --arte-teste01)
## Chão: texturas de grama e terra repetidas no espaço do mundo. Árvores, arbustos e pedras: sprites no Y-sort
## (o herói passa atrás da copa). Casas e água continuam as do MP01 (fora do teste).
var _t01: Dictionary = {}

func _ready() -> void:
	if temple or not ArtTest.on():
		return
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	for n in ["grama", "terra", "arvore", "arbusto", "pedra_grande", "pedra_pequena", "flores"]:
		_t01[n] = ArtTest.tex(n)
	var T := float(Room.TILE)
	for y in range(room.h):
		for x in range(room.w):
			var ch := _ch(x, y)
			var base := Vector2((x + 0.5) * T, (y + 1.0) * T)
			if ch == "T":
				var front := _floor(x, y + 1) or room.static_kind(x, y + 1) == Room.C_WATER
				## árvores em quincôncio (linha sim, linha não, deslocadas) e sempre na borda da frente
				var pick := ((x + (y % 2) * 1) % 2 == 0 and y % 2 == 0) or (front and x % 2 == 0)
				if pick:
					var jit := Vector2(_h(x, y, 90) - 0.5, _h(x, y, 91) - 0.5) * 20.0
					_t01_sprite("arvore", base + jit + Vector2(0, -6), 0.9 + 0.2 * _h(x, y, 92), _h(x, y, 93) > 0.5)
				elif front:
					_t01_sprite("arbusto", base + Vector2(0, -2), 0.9 + 0.25 * _h(x, y, 94), _h(x, y, 95) > 0.5)
			elif ch == "R":
				var big := _h(x, y, 80) > 0.3
				_t01_sprite("pedra_grande" if big else "pedra_pequena", base + Vector2(0, -8), 1.0, _h(x, y, 81) > 0.5)

func _t01_sprite(n: String, at: Vector2, sc: float, flip: bool) -> void:
	var tex: Texture2D = _t01[n]
	var sh := Sprite2D.new()
	sh.texture = tex
	sh.centered = false
	sh.offset = Vector2(-tex.get_width() * 0.5, -tex.get_height() + 4.0)
	sh.scale = Vector2(-sc if flip else sc, sc)
	sh.position = at
	sh.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	room.ysort.add_child.call_deferred(sh)

func _tex_poly(pts: PackedVector2Array, tex: Texture2D, scale_px: float) -> void:
	var uv := PackedVector2Array()
	for p in pts:
		uv.append(p / scale_px)
	draw_colored_polygon(pts, Color.WHITE, uv, tex)

func _circle_pts(c: Vector2, r: float, n: int = 20) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for k in range(n):
		pts.append(c + Vector2.from_angle(k * TAU / n) * r)
	return pts

func _draw_world_t01() -> void:
	var T := float(Room.TILE)
	var grama: Texture2D = _t01["grama"]
	var terra: Texture2D = _t01["terra"]
	var TS := float(grama.get_width())
	draw_texture_rect(grama, Rect2(0, 0, room.w * T, room.h * T), true)
	## sombra sob a mata (os vãos entre as copas ficam escuros, não grama clara)
	for y in range(room.h):
		for x in range(room.w):
			if _ch(x, y) == "T":
				## manchas redondas que se fundem: borda orgânica, sem quinas de bloco
				var cc := Vector2((x + 0.5) * T, (y + 0.42) * T) + Vector2(_h(x, y, 96) - 0.5, _h(x, y, 97) - 0.5) * 14.0
				draw_circle(cc, 38.0 + 8.0 * _h(x, y, 98), Color("#3E6B33"))
	## trilhas: borda escura e miolo com a textura de terra, nas mesmas formas orgânicas do MP01
	for pass_i in range(2):
		for y in range(room.h):
			for x in range(room.w):
				if not _floor(x, y):
					continue
				var t := _ter(x, y)
				if not t in ["p", "d", "c", "s"]:
					continue
				var c2 := Vector2((x + 0.5) * T, (y + 0.5) * T)
				var r := 42.0 if pass_i == 0 else 37.0
				for d: Vector2i in [Vector2i(1, 0), Vector2i(0, 1)]:
					if _floor(x + d.x, y + d.y) and _ter(x + d.x, y + d.y) == t:
						var mid := c2 + Vector2(d) * T * 0.5
						var half := Vector2(T * 0.5, r) if d.x == 1 else Vector2(r, T * 0.5)
						var q := PackedVector2Array([mid - half, mid + Vector2(half.x, -half.y), mid + half, mid + Vector2(-half.x, half.y)])
						if pass_i == 0:
							draw_colored_polygon(q, Color("#B08254"))
						else:
							_tex_poly(q, terra, TS)
				if pass_i == 0:
					draw_colored_polygon(_circle_pts(c2, r), Color("#B08254"))
				else:
					_tex_poly(_circle_pts(c2, r), terra, TS)
	## flores soltas na grama (planas, no chão)
	var fl: Texture2D = _t01["flores"]
	for y in range(room.h):
		for x in range(room.w):
			if not _floor(x, y) or _ter(x, y) in ["p", "d", "c", "s"] or _ch(x, y) != ".":
				continue
			if _h(x, y, 60) > 0.955:
				var fp := Vector2(x * T, y * T) + Vector2(_h(x, y, 61), _h(x, y, 62)) * (T - 40.0)
				draw_texture(fl, fp)
	## água e casas: as do MP01 (fora do teste)
	for y in range(room.h):
		for x in range(room.w):
			if room.static_kind(x, y) != Room.C_WATER:
				continue
			var rw := Rect2(x * T, y * T, T, T)
			draw_rect(rw, WATER)
			for d: Vector2i in [Vector2i(0, -1), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(1, 0)]:
				if room.static_kind(x + d.x, y + d.y) != Room.C_WATER:
					var c3 := rw.get_center()
					var a := c3 + Vector2(d) * 30 - Vector2(d.y, d.x) * 32
					var b := c3 + Vector2(d) * 30 + Vector2(d.y, d.x) * 32
					draw_line(a, b, FOAM, 6)
					draw_line(a + Vector2(d) * 4, b + Vector2(d) * 4, INK, 3)
	_draw_houses()

## ------------------------------------------------------------------ mundo (vila, bosque)
func _draw_world() -> void:
	var T := float(Room.TILE)
	# 1) chão de grama com manchas claras
	draw_rect(Rect2(0, 0, room.w * T, room.h * T), GRASS)
	for y in range(room.h):
		for x in range(room.w):
			var c := Vector2((x + 0.5) * T, (y + 0.5) * T)
			if _h(x, y, 1) > 0.62:
				draw_circle(c + Vector2(_h(x, y, 2) - 0.5, _h(x, y, 3) - 0.5) * 30, 26 + 14 * _h(x, y, 4), Color(GRASS_L, 0.55))
	# 2) trilhas e calçamento (blobs que se fundem em formas orgânicas)
	for pass_i in range(2):
		for y in range(room.h):
			for x in range(room.w):
				if not _floor(x, y):
					continue
				var t := _ter(x, y)
				if t in ["p", "d", "c", "s"]:
					var c2 := Vector2((x + 0.5) * T, (y + 0.5) * T)
					var col := PATH if t in ["p", "d"] else (COBBLE if t == "c" else STONE_L)
					var edge := PATH_D if t in ["p", "d"] else STONE
					for d: Vector2i in [Vector2i(1, 0), Vector2i(0, 1)]:
						if _floor(x + d.x, y + d.y) and _ter(x + d.x, y + d.y) == t:
							var mid := c2 + Vector2(d) * T * 0.5
							var w := 42.0 if pass_i == 0 else 37.0
							var half := Vector2(T * 0.5, w) if d.x == 1 else Vector2(w, T * 0.5)
							draw_rect(Rect2(mid - half, half * 2.0), edge if pass_i == 0 else col)
					if pass_i == 0:
						draw_circle(c2, 42, edge)
					else:
						draw_circle(c2, 37, col)
						if t == "c" or t == "s":
							for k in range(3):
								var o := Vector2(_h(x, y, 10 + k) - 0.5, _h(x, y, 20 + k) - 0.5) * 44
								draw_arc(c2 + o, 9, 0, TAU, 10, Color(STONE, 0.9), 2)
						elif _h(x, y, 7) > 0.7:
							draw_circle(c2 + Vector2(_h(x, y, 8) - 0.5, _h(x, y, 9) - 0.5) * 40, 4, PATH_D)
	# 3) tufos e flores na grama
	for y in range(room.h):
		for x in range(room.w):
			if not _floor(x, y) or _ter(x, y) in ["p", "d", "c", "s"]:
				continue
			var base := Vector2(x * T, y * T)
			for k in range(2):
				if _h(x, y, 30 + k) > 0.45:
					var p := base + Vector2(_h(x, y, 40 + k), _h(x, y, 50 + k)) * T
					draw_line(p, p + Vector2(-5, -9), GRASS_D, 3)
					draw_line(p, p + Vector2(0, -12), GRASS_D, 3)
					draw_line(p, p + Vector2(5, -9), GRASS_D, 3)
			if _h(x, y, 60) > 0.86:
				var fp := base + Vector2(_h(x, y, 61), _h(x, y, 62)) * T
				var fc: Color = FLOWERS[int(_h(x, y, 63) * FLOWERS.size()) % FLOWERS.size()]
				for k2 in range(5):
					draw_circle(fp + Vector2.from_angle(k2 * TAU / 5.0) * 5, 4, fc)
				draw_circle(fp, 3, Color("#EFC15A"))
	# 4) água (lagoas e fontes)
	for y in range(room.h):
		for x in range(room.w):
			if room.static_kind(x, y) != Room.C_WATER:
				continue
			var r := Rect2(x * T, y * T, T, T)
			draw_rect(r, WATER)
			var c3 := r.get_center()
			if _h(x, y, 70) > 0.55:
				var o3 := Vector2(_h(x, y, 71) - 0.5, _h(x, y, 72) - 0.5) * 30
				draw_line(c3 + o3 + Vector2(-12, 0), c3 + o3 + Vector2(10, 0), Color(FOAM, 0.8), 3)
				draw_line(c3 + o3 + Vector2(-4, 8), c3 + o3 + Vector2(14, 8), Color(WATER_D, 0.7), 3)
			for d: Vector2i in [Vector2i(0, -1), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(1, 0)]:
				if room.static_kind(x + d.x, y + d.y) != Room.C_WATER:
					var a := c3 + Vector2(d) * 30 - Vector2(d.y, d.x) * 32
					var b := c3 + Vector2(d) * 30 + Vector2(d.y, d.x) * 32
					draw_line(a, b, FOAM, 6)
					draw_line(a + Vector2(d) * 4, b + Vector2(d) * 4, INK, 3)
	# 5) casas (blocos H)
	_draw_houses()
	# 6) rochas
	for y in range(room.h):
		for x in range(room.w):
			if _ch(x, y) == "R":
				_boulder(Vector2((x + 0.5) * T, (y + 0.62) * T), 30 + 6 * _h(x, y, 80), x, y)
	# 7) mata: copas arredondadas por linha (as de baixo cobrem as de cima)
	for y in range(room.h):
		for x in range(room.w):
			if _ch(x, y) != "T":
				continue
			var c4 := Vector2((x + 0.5) * T, (y + 0.5) * T)
			var front := _floor(x, y + 1) or room.static_kind(x, y + 1) == Room.C_WATER
			if front:
				draw_circle(c4 + Vector2(0, 40), 30, Color(0, 0, 0, 0.18))
				draw_rect(Rect2(c4.x - 9, c4.y + 4, 18, 30), BARK)
				draw_rect(Rect2(c4.x - 9, c4.y + 4, 18, 30), INK, false, 2)
	for y in range(room.h):
		for x in range(room.w):
			if _ch(x, y) != "T":
				continue
			var c5 := Vector2((x + 0.5) * T, (y + 0.5) * T) + Vector2(_h(x, y, 90) - 0.5, _h(x, y, 91) - 0.5) * 18
			var rr := 40.0 + 10.0 * _h(x, y, 92)
			draw_circle(c5 + Vector2(0, -6), rr + 3, INK)
			draw_circle(c5 + Vector2(0, -6), rr, FOREST)
			draw_circle(c5 + Vector2(-rr * 0.25, -rr * 0.35), rr * 0.55, FOREST_L)
			draw_circle(c5 + Vector2(rr * 0.3, rr * 0.25), rr * 0.4, Color(FOREST_D, 0.55))
			if _h(x, y, 93) > 0.8:
				draw_circle(c5 + Vector2(-rr * 0.35, -rr * 0.5), 5, Color("#BCD16C"))

func _boulder(c: Vector2, r: float, x: int, y: int) -> void:
	draw_circle(c + Vector2(0, r * 0.55), r * 0.9, Color(0, 0, 0, 0.18))
	var pts := PackedVector2Array()
	for k in range(9):
		var ang := k * TAU / 9.0
		var rad := r * (0.85 + 0.2 * _h(x, y, 100 + k))
		pts.append(c + Vector2(cos(ang) * rad, sin(ang) * rad * 0.8 - r * 0.2))
	draw_colored_polygon(pts, STONE)
	pts.append(pts[0])
	draw_polyline(pts, INK, 3)
	draw_circle(c + Vector2(-r * 0.3, -r * 0.45), r * 0.35, STONE_L)
	if _h(x, y, 120) > 0.5:
		draw_circle(c + Vector2(r * 0.25, -r * 0.6), r * 0.22, MOSS)

func _draw_houses() -> void:
	var T := float(Room.TILE)
	var seen := {}
	for y in range(room.h):
		for x in range(room.w):
			if _ch(x, y) != "H" or seen.has(Vector2i(x, y)):
				continue
			var x1 := x
			while _ch(x1 + 1, y) == "H":
				x1 += 1
			var y1 := y
			while _ch(x, y1 + 1) == "H":
				y1 += 1
			for yy in range(y, y1 + 1):
				for xx in range(x, x1 + 1):
					seen[Vector2i(xx, yy)] = true
			var r := Rect2(x * T, y * T, (x1 - x + 1) * T, (y1 - y + 1) * T)
			var wall_h := T * 1.25
			var wall := Rect2(r.position.x + 6, r.end.y - wall_h, r.size.x - 12, wall_h)
			draw_rect(Rect2(r.position.x + 10, r.end.y - 6, r.size.x - 4, 16), Color(0, 0, 0, 0.2))
			draw_rect(wall, CREAM)
			draw_rect(wall, INK, false, 3)
			for k in range(1, 4):
				var vx := wall.position.x + wall.size.x * k / 4.0
				draw_line(Vector2(vx, wall.position.y), Vector2(vx, wall.end.y), LEATHER, 4)
			var door := Rect2(wall.get_center().x - 18, wall.end.y - 58, 36, 58)
			draw_rect(door, LEATHER)
			draw_rect(door, INK, false, 3)
			for wx: float in [wall.position.x + wall.size.x * 0.18, wall.end.x - wall.size.x * 0.18 - 26]:
				draw_rect(Rect2(wx, wall.position.y + 20, 26, 22), Color("#70E4D8"))
				draw_rect(Rect2(wx, wall.position.y + 20, 26, 22), INK, false, 2)
			var roof := PackedVector2Array([Vector2(r.position.x - 8, wall.position.y + 6), Vector2(r.position.x + 18, r.position.y - 10),
				Vector2(r.end.x - 18, r.position.y - 10), Vector2(r.end.x + 8, wall.position.y + 6)])
			draw_colored_polygon(roof, ROOF)
			for k2 in range(1, 5):
				var yy2 := lerpf(r.position.y - 10, wall.position.y + 6, k2 / 5.0)
				draw_line(Vector2(r.position.x + 4, yy2), Vector2(r.end.x - 4, yy2), ROOF_D, 3)
			roof.append(roof[0])
			draw_polyline(roof, INK, 4)
			draw_rect(Rect2(r.end.x - 52, r.position.y - 30, 20, 34), STONE_D)

## ------------------------------------------------------------------ templo
func _draw_temple() -> void:
	var T := float(Room.TILE)
	for y in range(room.h):
		for x in range(room.w):
			var r := Rect2(x * T, y * T, T, T)
			var k := room.static_kind(x, y)
			if k == Room.C_WATER:
				draw_rect(r, WATER_D)
				draw_rect(r.grow(-6), WATER)
				if _h(x, y, 3) > 0.6:
					draw_line(r.get_center() + Vector2(-12, 0), r.get_center() + Vector2(10, 0), FOAM, 3)
				continue
			if k == Room.C_SOLID and _ch(x, y) != "R":
				continue
			var shade := 0.92 + 0.12 * _h(x, y, 1)
			draw_rect(r, Color(STONE.r * shade, STONE.g * shade, STONE.b * shade))
			draw_rect(r.grow(-3), Color(STONE_L, 0.35))
			draw_rect(r, Color(STONE_D, 0.55), false, 2)
			if _h(x, y, 2) > 0.85:
				var c := r.get_center()
				draw_line(c + Vector2(-16, -8), c + Vector2(2, 4), STONE_D, 2)
				draw_line(c + Vector2(2, 4), c + Vector2(14, 0), STONE_D, 2)
			if _h(x, y, 4) > 0.9:
				draw_circle(r.position + Vector2(10, 52), 8, Color(MOSS, 0.8))
	# paredes: topo escuro + face frontal de blocos
	for y in range(room.h):
		for x in range(room.w):
			if room.static_kind(x, y) != Room.C_SOLID or _ch(x, y) == "R":
				continue
			var r2 := Rect2(x * T, y * T, T, T)
			draw_rect(r2, STONE_D)
			draw_rect(Rect2(r2.position, Vector2(T, 10)), Color("#7E746A"))
			if _floor(x, y + 1) or room.static_kind(x, y + 1) == Room.C_WATER:
				var face := Rect2(r2.position.x, r2.position.y + T * 0.45, T, T * 0.55)
				draw_rect(face, Color("#8A7D70"))
				draw_line(Vector2(face.position.x, face.get_center().y), Vector2(face.end.x, face.get_center().y), STONE_D, 2)
				draw_line(Vector2(face.position.x + (T * 0.5 if (x + y) % 2 == 0 else 0.0), face.position.y), Vector2(face.position.x + (T * 0.5 if (x + y) % 2 == 0 else 0.0), face.get_center().y), STONE_D, 2)
				draw_line(face.position + Vector2(0, face.size.y), face.end, INK, 3)
	# pilares
	for y in range(room.h):
		for x in range(room.w):
			if _ch(x, y) != "R":
				continue
			var c2 := Vector2((x + 0.5) * T, (y + 0.5) * T)
			draw_rect(Rect2(c2.x - 30, c2.y - 4, 60, 34), Color(0, 0, 0, 0.18))
			var col := Rect2(c2.x - 26, c2.y - 44, 52, 68)
			draw_rect(col, STONE_L)
			draw_rect(Rect2(col.position.x + 34, col.position.y, 18, col.size.y), STONE)
			draw_rect(Rect2(col.position.x - 4, col.position.y - 10, 60, 14), Color("#E6DACB"))
			draw_rect(col, INK, false, 3)
			draw_rect(Rect2(col.position.x - 4, col.position.y - 10, 60, 14), INK, false, 3)
			if _h(x, y, 9) > 0.5:
				draw_circle(col.position + Vector2(12, 30), 7, Color(MOSS, 0.9))
