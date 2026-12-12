class_name Room
extends Node2D
## Sala/área carregada de .lvl.json. Fonte única de colisão: grade + objetos sólidos dinâmicos.

const TILE := 64
const C_FLOOR := 0
const C_SOLID := 1
const C_WATER := 2

var data: Dictionary = {}
var level_id: String = ""
var w: int = 0
var h: int = 0
var cells: PackedByteArray = PackedByteArray()
var grid_rows: Array = []
var terrain_rows: Array = []
var dyn: Dictionary = {}          ## Vector2i -> Entity sólido
var bridge_cells: Dictionary = {} ## Vector2i -> flag exigida ("" = sempre)
var entities: Array[Entity] = []
var by_id: Dictionary = {}
var ground: Node2D
var ysort: Node2D
var overlay: Node2D
var flipped: bool = false
var sockets: Dictionary = {}      ## lado -> Vector2i
var socket_links: Dictionary = {} ## lado -> {to, state}
var clear_type: String = "none"
var clear_flag: String = ""
var flag_prefix: String = ""

func _init() -> void:
	ground = Node2D.new()
	ground.name = "Ground"
	ground.z_index = -20  ## chão sempre abaixo de objetos planos (z -1) e do Y-sort (z 0)
	add_child(ground)
	ysort = Node2D.new()
	ysort.name = "YSort"
	ysort.y_sort_enabled = true
	add_child(ysort)
	overlay = Node2D.new()
	overlay.name = "Overlay"
	overlay.z_index = 50
	add_child(overlay)

func idx(x: int, y: int) -> int:
	return y * w + x

func in_bounds(x: int, y: int) -> bool:
	return x >= 0 and y >= 0 and x < w and y < h

func cell_at(p: Vector2) -> Vector2i:
	return Vector2i(floori(p.x / TILE), floori(p.y / TILE))

func cell_center(c: Vector2i) -> Vector2:
	return Vector2((c.x + 0.5) * TILE, (c.y + 0.5) * TILE)

func static_kind(x: int, y: int) -> int:
	if not in_bounds(x, y):
		return C_SOLID
	return cells[idx(x, y)]

func bridge_active(c: Vector2i) -> bool:
	if not bridge_cells.has(c):
		return false
	var f: String = bridge_cells[c]
	return f == "" or has_flag(f)

## Bloqueio para corpos terrestres (flyer ignora água).
func blocked(x: int, y: int, flyer: bool = false, ignore: Entity = null) -> bool:
	var k := static_kind(x, y)
	if k == C_SOLID:
		return true
	if k == C_WATER and not flyer and not bridge_active(Vector2i(x, y)):
		return true
	var e: Entity = dyn.get(Vector2i(x, y), null)
	if e != null and e != ignore and e.solid_object:
		return true
	return false

## Movimento AABB separado por eixo contra a grade, em sub-passos de no máx. 16 px (sem túnel).
## Retorna [nx, ny, bateu_x, bateu_y].
func move_box(px: float, py: float, hx: float, hy: float, dx: float, dy: float, flyer: bool = false, ignore: Entity = null) -> Array:
	var n := maxi(1, ceili(maxf(absf(dx), absf(dy)) / 16.0))
	if n == 1:
		return _move_box_step(px, py, hx, hy, dx, dy, flyer, ignore)
	var cx := px
	var cy := py
	var hxx := false
	var hyy := false
	var sx := dx / n
	var sy := dy / n
	for i in range(n):
		var r := _move_box_step(cx, cy, hx, hy, 0.0 if hxx else sx, 0.0 if hyy else sy, flyer, ignore)
		cx = r[0]
		cy = r[1]
		hxx = hxx or bool(r[2])
		hyy = hyy or bool(r[3])
	return [cx, cy, hxx, hyy]

func _move_box_step(px: float, py: float, hx: float, hy: float, dx: float, dy: float, flyer: bool, ignore: Entity) -> Array:
	var hit_x := false
	var hit_y := false
	var nx := px
	var ny := py
	if dx != 0.0:
		nx = px + dx
		var top := floori((ny - hy) / TILE)
		var bot := floori((ny + hy - 0.0001) / TILE)
		if dx > 0.0:
			var cx := floori((nx + hx - 0.0001) / TILE)
			for cy in range(top, bot + 1):
				if blocked(cx, cy, flyer, ignore):
					nx = cx * TILE - hx
					hit_x = true
					break
		else:
			var cx2 := floori((nx - hx) / TILE)
			for cy in range(top, bot + 1):
				if blocked(cx2, cy, flyer, ignore):
					nx = (cx2 + 1) * TILE + hx
					hit_x = true
					break
	if dy != 0.0:
		ny = py + dy
		var left := floori((nx - hx) / TILE)
		var right := floori((nx + hx - 0.0001) / TILE)
		if dy > 0.0:
			var cy3 := floori((ny + hy - 0.0001) / TILE)
			for cx in range(left, right + 1):
				if blocked(cx, cy3, flyer, ignore):
					ny = cy3 * TILE - hy
					hit_y = true
					break
		else:
			var cy4 := floori((ny - hy) / TILE)
			for cx in range(left, right + 1):
				if blocked(cx, cy4, flyer, ignore):
					ny = (cy4 + 1) * TILE + hy
					hit_y = true
					break
	return [nx, ny, hit_x, hit_y]

func box_free(px: float, py: float, hx: float, hy: float, flyer: bool = false, ignore: Entity = null) -> bool:
	for cy in range(floori((py - hy) / TILE), floori((py + hy - 0.0001) / TILE) + 1):
		for cx in range(floori((px - hx) / TILE), floori((px + hx - 0.0001) / TILE) + 1):
			if blocked(cx, cy, flyer, ignore):
				return false
	return true

func register_solid(e: Entity, c: Vector2i) -> void:
	dyn[c] = e

func unregister_solid(c: Vector2i, e: Entity) -> void:
	if dyn.get(c, null) == e:
		dyn.erase(c)

## Flags persistentes da sala (namespaced) via GameState.
func flag_key(f: String) -> String:
	if f.begins_with("@"):
		return f.substr(1)  ## flag global (ex.: @insignia)
	return flag_prefix + f

func has_flag(f: String) -> bool:
	if f == "":
		return true
	return GameState.has_flag(flag_key(f))

func set_flag(f: String) -> void:
	GameState.set_flag(flag_key(f))

func clear_flag_local(f: String) -> void:
	GameState.clear_flag(flag_key(f))

func is_clear() -> bool:
	match clear_type:
		"none":
			return true
		"flag":
			## G1c (D4): travado — vale a flag room_clear (setada na 1ª vez) ou a própria flag de clear.
			return has_flag("room_clear") or has_flag(clear_flag)
		_:
			return has_flag("room_clear")

func add_entity(e: Entity) -> void:
	entities.append(e)
	by_id[e.eid] = e
	ysort.add_child(e)

func remove_entity(e: Entity) -> void:
	entities.erase(e)
	if e.solid_object:
		unregister_solid(e.cell, e)
	e.queue_free()

func living_enemies() -> Array[Entity]:
	var out: Array[Entity] = []
	for e: Entity in entities:
		if e.team == 1 and e.alive:
			out.append(e)
	return out

func pixel_size() -> Vector2:
	return Vector2(w * TILE, h * TILE)
