class_name WorldObject
extends Entity
## Objetos de sala: saída, porta, porta de socket, alavanca, placa, bloco, reset, baú, checkpoint,
## NPC, placa de texto, selo, portão de raízes, ponte, perigo, prop, portal.

const COL := {
	"ink": Color("#302A32"), "cream": Color("#F4E4BB"), "stone": Color("#A39488"), "stone_light": Color("#D9C7B4"),
	"stone_dark": Color("#5E544B"), "leather": Color("#985D38"), "bark": Color("#7A4E3A"), "loot": Color("#EFC15A"),
	"safe": Color("#70E4D8"), "danger": Color("#E53C9D"), "danger_dark": Color("#79335F"), "cape": Color("#356B58"),
	"water": Color("#42B9BE"), "roof": Color("#C45D43"), "forest": Color("#355E55"), "moss": Color("#A9A83A"),
}

var active: bool = false      ## estado on/off (alavanca puxada, porta aberta, placa pressionada...)
var origin: Vector2i
var push_timer: int = 0
var slide_from: Vector2 = Vector2.ZERO
var slide_to: Vector2 = Vector2.ZERO
var slide_t: int = 0
var anim: int = 0
var art: Node2D = null        ## nó de arte (G5); se nulo desenha greybox

const SOLID_KINDS := ["lever", "reset", "chest", "checkpoint", "npc", "sign", "seal", "block", "statue"]

func setup(p_world: World, p_room: Room, d: Dictionary) -> void:
	super.setup(p_world, p_room, d)
	origin = cell
	team = 2
	z_index = 0
	match kind:
		"plate", "exit", "spawn", "bridge", "hazard", "key", "portal", "trigger":
			z_index = -1
		"socket_door":
			_socket_offset()
	solid_object = kind in SOLID_KINDS
	if solid_object:
		room.register_solid(self, cell)
	if kind == "door" or kind == "root_gate" or kind == "socket_door":
		_refresh_gate(true)
	if kind == "lever":
		active = room.has_flag(str(params.get("sets", "")))
	if kind == "chest":
		active = room.has_flag("opened:" + eid)
	if kind == "key":
		active = room.has_flag("picked:" + eid)
	if kind == "plate":
		active = room.has_flag(str(params.get("sets", ""))) and bool(params.get("latch", true))
	queue_redraw()

func _socket_offset() -> void:
	var side := str(params.get("side", "S"))
	match side:
		"N", "S":
			px = (cell.x + 1.0) * Room.TILE
		_:
			pass

## --------------------------------------------------------------- portões
func gate_should_open() -> bool:
	match kind:
		"door":
			if params.get("open", false):
				return true
			if params.has("requires_item"):
				## G1c (D7): porta de item só abre depois de destrancada (flag door:<id>), como no solver.
				return room.has_flag("door:" + eid)
			var req := str(params.get("requires", ""))
			if req == "room_clear":
				return room.is_clear()
			return room.has_flag(req)
		"root_gate":
			return room.has_flag("gate:" + eid)
		"socket_door":
			var st := str(params.get("state", "open"))
			if st == "open":
				return not world.arena_locked()
			if st == "locked":
				return room.is_clear()
	return false

func _gate_cells() -> Array[Vector2i]:
	if kind == "socket_door":
		return LevelLoader.socket_cells(room, str(params.get("side", "S")), cell)
	var out: Array[Vector2i] = [cell]
	for c: Array in params.get("cells", []):
		var v := Vector2i(int(c[0]), int(c[1]))
		if v != cell:
			out.append(v)
	return out

func _refresh_gate(force: bool = false) -> void:
	var should := gate_should_open()
	if should == active and not force:
		return
	if not force and active and not should and _player_overlaps_cells():
		## G1c (D1): o portão não fecha sobre o herói; fecha no primeiro tick em que ele sair das células.
		return
	var was := active
	active = should
	solid_object = not active
	for c: Vector2i in _gate_cells():
		if solid_object:
			room.register_solid(self, c)
		else:
			room.unregister_solid(c, self)
	if not force and active and not was:
		world.on_gate_opened(self)
	queue_redraw()

func _player_overlaps_cells() -> bool:
	var p := world.player
	if p == null or not p.alive:
		return false
	var T := float(Room.TILE)
	var box := Rect2(p.px - p.hx, p.py - p.hy, p.hx * 2.0, p.hy * 2.0)
	for c: Vector2i in _gate_cells():
		if box.intersects(Rect2(c.x * T, c.y * T, T, T)):
			return true
	return false

## Chaves desta sala ainda não usadas: chaves pegas menos portas de chave destrancadas (estado derivado das flags).
func room_keys_available() -> int:
	var n := 0
	for e: Entity in room.entities:
		if not (e is WorldObject):
			continue
		var w := e as WorldObject
		if w.kind == "key" and room.has_flag("picked:" + w.eid):
			n += 1
		elif w.kind == "door" and str(w.params.get("requires_item", "")) == "key" and room.has_flag("door:" + w.eid):
			n -= 1
	return n

## --------------------------------------------------------------- tick
func tick() -> void:
	anim += 1
	match kind:
		"door", "root_gate", "socket_door":
			_refresh_gate()
		"block":
			_tick_block()
		"plate":
			_tick_plate()
		"hazard":
			_tick_hazard()
		"key":
			_tick_key()
		"trigger":
			_tick_trigger()
	if anim % 4 == 0 and kind in ["checkpoint", "seal", "portal", "lever", "plate", "chest", "trigger", "root_gate", "npc"]:
		queue_redraw()

## MP01: gatilho de cena ao pisar (ex.: final em P01). Dispara uma vez por carga de sala.
func _tick_trigger() -> void:
	if active or not world.player.alive or not world.cutscene.is_empty():
		return
	var req := str(params.get("requires", ""))
	if req != "" and not room.has_flag(req):
		return
	var pc := room.cell_at(Vector2(world.player.px, world.player.py))
	var cells: Array = [[cell.x, cell.y]]
	cells.append_array(params.get("cells", []))
	for c: Array in cells:
		if pc == Vector2i(int(c[0]), int(c[1])):
			active = true
			world.start_cutscene(str(params.get("cutscene", "ending")), {"length": int(params.get("length", 150))})
			return

func _tick_key() -> void:
	if active or world.player == null or not world.player.alive:
		return
	if room.cell_at(Vector2(world.player.px, world.player.py)) == cell:
		active = true
		room.set_flag("picked:" + eid)
		world.on_key(self)
		queue_redraw()

func _tick_plate() -> void:
	var pressed := false
	for e: Entity in room.entities:
		if e is WorldObject and e.kind == "block" and e.cell == cell and e.slide_t == 0:
			pressed = true
	if str(params.get("by", "block")) == "any" and world.player and room.cell_at(Vector2(world.player.px, world.player.py)) == cell:
		pressed = true
	var latch := bool(params.get("latch", true))
	var f := str(params.get("sets", ""))
	if pressed and not active:
		active = true
		room.set_flag(f)
		world.on_plate(self)
		queue_redraw()
	elif not pressed and active and not latch:
		active = false
		room.clear_flag_local(f)
		queue_redraw()

func _tick_block() -> void:
	if slide_t > 0:
		slide_t -= 1
		var t := 1.0 - float(slide_t) / 12.0
		px = lerpf(slide_from.x, slide_to.x, t)
		py = lerpf(slide_from.y, slide_to.y, t)
		return

## chamado pelo jogador ao empurrar contra o bloco na direção dir (cardinal)
func push(dir: Vector2i) -> bool:
	if slide_t > 0:
		return false
	push_timer += 1
	if push_timer < 10:
		return false
	push_timer = 0
	var dest := cell + dir
	if room.blocked(dest.x, dest.y) or room.static_kind(dest.x, dest.y) == Room.C_WATER:
		return false
	for e: Entity in room.entities:
		if e is WorldObject and e.kind in ["hazard", "chest", "lever"] and e.cell == dest:
			return false
	room.unregister_solid(cell, self)
	slide_from = Vector2(px, py)
	cell = dest
	room.register_solid(self, cell)
	slide_to = room.cell_center(cell)
	slide_t = 12
	world.on_block_moved(self)
	return true

func reset_block() -> void:
	if kind != "block":
		return
	room.unregister_solid(cell, self)
	cell = origin
	room.register_solid(self, cell)
	px = room.cell_center(cell).x
	py = room.cell_center(cell).y
	slide_t = 0

func _tick_hazard() -> void:
	var period := int(params.get("period", 0))
	if period > 0:
		var phase := (world.tick_count + int(params.get("offset", 0))) % period
		var up := phase < period / 2
		if up != active:
			active = up
			queue_redraw()
	else:
		active = true
	if active and world.player and world.player.alive:
		var pc := room.cell_at(Vector2(world.player.px, world.player.py))
		if pc == cell:
			world.player.take_hit(1, Vector2(px, py), "hazard")

func hazard_warning() -> bool:
	var period := int(params.get("period", 0))
	if period <= 0:
		return false
	var phase := (world.tick_count + int(params.get("offset", 0))) % period
	return phase >= period - 30

## --------------------------------------------------------------- interação
func can_interact() -> bool:
	match kind:
		"lever":
			return not active or bool(params.get("toggle", false))
		"chest":
			return not active
		"checkpoint", "npc", "sign", "reset":
			return true
		"seal":
			return not room.has_flag(str(params.get("sets", "")))
		"root_gate":
			return not active
		"door":
			return params.has("requires_item") and not active
	return false

func interact_prompt() -> String:
	match kind:
		"lever": return "Puxar"
		"chest": return "Abrir"
		"checkpoint": return "Descansar"
		"npc": return "Conversar"
		"sign": return "Ler"
		"reset": return "Reiniciar blocos"
		"seal": return "Tocar o selo"
		"root_gate": return "Examinar"
		"door": return "Destrancar"
	return ""

func interact(by: Entity) -> bool:
	match kind:
		"lever":
			var f := str(params.get("sets", ""))
			if bool(params.get("toggle", false)) and active:
				active = false
				room.clear_flag_local(f)
			else:
				active = true
				room.set_flag(f)
			world.on_lever(self)
			queue_redraw()
			return true
		"chest":
			active = true
			room.set_flag("opened:" + eid)
			world.on_chest(self, str(params.get("item", "")))
			queue_redraw()
			return true
		"checkpoint":
			world.on_checkpoint(self)
			return true
		"npc", "sign":
			world.show_dialog(self)
			return true
		"reset":
			for e: Entity in room.entities:
				if e is WorldObject and e.kind == "block":
					(e as WorldObject).reset_block()
			world.on_reset(self)
			return true
		"seal":
			room.set_flag(str(params.get("sets", "")))
			world.on_seal(self)
			queue_redraw()
			return true
		"door":
			return _try_unlock_door()
		"root_gate":
			if GameState.has_insignia():
				open_root_gate()
			else:
				world.show_text(str(params.get("locked_text", "Raízes corrompidas e espinhosas fecham a passagem. Algum poder da floresta poderia acalmá-las.")))
			return true
	return false

## G1c (D7): mesma semântica do solver — a chave da sala é consumida ao destrancar; outro item
## (ex.: de baú) é exigido como flag global item:<nome> (o solver o consome: mais conservador).
func _try_unlock_door() -> bool:
	if active:
		return false
	var item := str(params.get("requires_item", ""))
	var ok := false
	if item == "key":
		ok = room_keys_available() > 0
	elif item != "":
		ok = GameState.has_flag("item:" + item)
	if not ok:
		world.show_text(str(params.get("locked_text", "Trancada. Precisa de uma chave." if item == "key" else "Trancada.")))
		return true
	room.set_flag("door:" + eid)
	_refresh_gate()
	return true

func open_root_gate() -> void:
	room.set_flag("gate:" + eid)
	if params.has("sets"):
		room.set_flag(str(params["sets"]))
	_refresh_gate()

## --------------------------------------------------------------- visual greybox
func _draw() -> void:
	if art != null:
		return
	var T := float(Room.TILE)
	var ink: Color = COL.ink
	match kind:
		"spawn":
			pass
		"exit":
			## greybox: tapete de caminho + seta para a borda mais próxima (saída legível)
			var dists := [cell.x, room.w - 1 - cell.x, cell.y, room.h - 1 - cell.y]
			var dirs := [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]
			var best := 0
			for i in range(4):
				if dists[i] < dists[best]:
					best = i
			var dv: Vector2 = dirs[best]
			var locked := params.has("requires") and not room.has_flag(str(params["requires"]))
			draw_rect(Rect2(-T * 0.5, -T * 0.5, T, T), Color(COL.danger_dark if locked else COL.stone_light, 0.55))
			var tip := dv * 22.0
			var side_v := Vector2(-dv.y, dv.x) * 14.0
			draw_colored_polygon(PackedVector2Array([tip, -dv * 6.0 + side_v, -dv * 6.0 - side_v]), Color(ink, 0.75))
		"door":
			if not active:
				_draw_cells_rect(COL.leather, ink)
				if params.has("requires_item"):
					draw_circle(Vector2(0, -6), 8, COL.loot)
					draw_rect(Rect2(-4, -2, 8, 14), COL.loot)
		"key":
			if not active:
				draw_circle(Vector2(-8, 0), 10, COL.loot)
				draw_circle(Vector2(-8, 0), 10, ink, false, 2.0)
				draw_rect(Rect2(0, -3, 22, 6), COL.loot)
				draw_rect(Rect2(14, 3, 4, 7), COL.loot)
		"socket_door":
			if not active:
				var side := str(params.get("side", "S"))
				var sz := Vector2(2 * T, T) if side in ["N", "S"] else Vector2(T, 3 * T)
				var r := Rect2(-sz / 2.0, sz)
				draw_rect(r, COL.stone_dark if params.get("state") == "open" else COL.danger_dark)
				draw_rect(r, ink, false, 3.0)
				draw_circle(Vector2.ZERO, 10, COL.safe if params.get("state") == "locked" else COL.stone)
		"root_gate":
			if not active:
				## portão de raízes corrompidas: troncos retorcidos escuros com veios magenta (perigo/bloqueio)
				for c: Vector2i in _gate_cells():
					var off := Vector2((c.x - cell.x) * T, (c.y - cell.y) * T)
					for k in range(4):
						var x0 := off.x - 24 + k * 16
						var pts := PackedVector2Array()
						for s in range(7):
							pts.append(Vector2(x0 + sin(s * 1.1 + k + anim * 0.02) * 7, off.y + 34 - s * 16))
						draw_polyline(pts, ink, 14)
						draw_polyline(pts, COL.bark, 9)
						draw_polyline(pts, Color(COL.danger, 0.55 + 0.25 * sin(anim * 0.05 + k)), 2)
			else:
				for c2: Vector2i in _gate_cells():
					var off2 := Vector2((c2.x - cell.x) * T, (c2.y - cell.y) * T)
					draw_circle(off2 + Vector2(-20, 26), 10, COL.bark)
					draw_circle(off2 + Vector2(20, 26), 10, COL.bark)
		"lever":
			draw_rect(Rect2(-18, -10, 36, 20), COL.stone, true)
			draw_rect(Rect2(-18, -10, 36, 20), ink, false, 2)
			var ang := -0.7 if active else 0.7
			draw_line(Vector2(0, 0), Vector2(sin(ang) * 26, -26), ink, 5)
			draw_circle(Vector2(sin(ang) * 26, -26), 7, COL.loot)
		"plate":
			draw_rect(Rect2(-28, -28, 56, 56), COL.loot if active else COL.stone_dark)
			draw_rect(Rect2(-28, -28, 56, 56), COL.loot, false, 3)
		"block":
			draw_rect(Rect2(-30, -46, 60, 60), COL.stone_light)
			draw_rect(Rect2(-30, -46, 60, 60), ink, false, 3)
			draw_rect(Rect2(-30, 2, 60, 12), COL.stone)
		"reset":
			draw_circle(Vector2(0, -12), 18, COL.stone_dark)
			draw_arc(Vector2(0, -12), 10, 0.3, 5.5, 12, COL.safe, 3)
		"chest":
			draw_circle(Vector2(0, 8), 30, Color(0, 0, 0, 0.18))
			if active:
				draw_rect(Rect2(-28, -30, 56, 34), COL.bark)
				draw_rect(Rect2(-28, -30, 56, 34), ink, false, 3)
				draw_rect(Rect2(-28, -52, 56, 14), COL.leather)
				draw_rect(Rect2(-28, -52, 56, 14), ink, false, 3)
			else:
				draw_rect(Rect2(-28, -40, 56, 44), COL.leather)
				draw_rect(Rect2(-28, -40, 56, 16), Color("#B07045"))
				for gx: float in [-22.0, 16.0]:
					draw_rect(Rect2(gx, -40, 6, 44), COL.loot)
				draw_rect(Rect2(-28, -40, 56, 44), ink, false, 3)
				draw_rect(Rect2(-7, -28, 14, 14), COL.loot)
				draw_rect(Rect2(-7, -28, 14, 14), ink, false, 2)
				if anim % 90 < 12:
					draw_circle(Vector2(18, -44), 4, Color("#FFF0CB"))
		"checkpoint":
			## pedra de descanso: menir com musgo e runa ciano (interativo seguro = ciano + símbolo)
			draw_circle(Vector2(0, 6), 30, Color(0, 0, 0, 0.2))
			var men := PackedVector2Array([Vector2(-24, 4), Vector2(-26, -40), Vector2(-14, -70), Vector2(10, -74), Vector2(24, -46), Vector2(24, 4)])
			draw_colored_polygon(men, COL.stone)
			draw_colored_polygon(PackedVector2Array([Vector2(8, -72), Vector2(24, -46), Vector2(24, 4), Vector2(10, 4)]), Color("#8A7D70"))
			men.append(men[0])
			draw_polyline(men, ink, 3)
			draw_circle(Vector2(-14, -58), 9, COL.moss)
			draw_circle(Vector2(-20, -2), 8, COL.moss)
			var pulse := 0.55 + 0.45 * sin(anim * 0.08)
			draw_circle(Vector2(-2, -34), 16, Color(COL.safe, 0.25 * pulse))
			draw_arc(Vector2(-2, -34), 9, 0, TAU, 16, Color(COL.safe, pulse), 3)
			draw_line(Vector2(-2, -46), Vector2(-2, -22), Color(COL.safe, pulse), 3)
		"npc":
			_draw_npc()
		"sign":
			draw_circle(Vector2(0, 6), 18, Color(0, 0, 0, 0.18))
			draw_rect(Rect2(-4, -30, 8, 34), COL.bark)
			draw_rect(Rect2(-26, -56, 52, 30), COL.leather)
			draw_rect(Rect2(-26, -56, 52, 30), ink, false, 3)
			for ly in [-48, -40, -32]:
				draw_line(Vector2(-18, ly), Vector2(16, ly), Color("#C8A66E"), 2)
		"seal":
			var lit := room.has_flag(str(params.get("sets", "")))
			draw_circle(Vector2(0, -8), 26, COL.stone_dark)
			draw_circle(Vector2(0, -8), 18, COL.safe if lit else Color(COL.safe, 0.3 + 0.2 * sin(anim * 0.1)))
		"bridge":
			for c: Array in params.get("cells", [[cell.x, cell.y]]):
				var off := Vector2((int(c[0]) - cell.x) * T, (int(c[1]) - cell.y) * T)
				if room.has_flag(str(params.get("requires", ""))):
					draw_rect(Rect2(off - Vector2(T, T) / 2.0, Vector2(T, T)), COL.bark)
					draw_rect(Rect2(off - Vector2(T, T) / 2.0, Vector2(T, T)), ink, false, 2)
				else:
					draw_rect(Rect2(off - Vector2(T, T) / 2.0 + Vector2(4, 24), Vector2(T - 8, 16)), Color(COL.bark, 0.35))
		"hazard":
			var c2: Color = COL.danger if active else (COL.danger_dark if hazard_warning() else Color(COL.danger_dark, 0.5))
			for i in range(3):
				for j in range(3):
					var p := Vector2(-20 + i * 20, -20 + j * 20)
					if active:
						draw_colored_polygon(PackedVector2Array([p + Vector2(-7, 6), p + Vector2(0, -10), p + Vector2(7, 6)]), c2)
					else:
						draw_circle(p, 4, c2)
		"trigger":
			## arco do portão desfeito (P01): pilares de pedra e raízes recolhidas, brilho dourado = objetivo
			var glow := 0.5 + 0.5 * sin(anim * 0.06)
			draw_circle(Vector2(32, -20), 90, Color(COL.loot, 0.12 + 0.1 * glow))
			for sx: float in [-70.0, 134.0]:
				draw_rect(Rect2(sx - 20, -150, 40, 170), COL.stone)
				draw_rect(Rect2(sx - 20, -150, 40, 170), ink, false, 3)
				draw_circle(Vector2(sx, -150), 26, COL.moss)
			draw_arc(Vector2(32, -150), 102, PI, TAU, 24, ink, 18)
			draw_arc(Vector2(32, -150), 102, PI, TAU, 24, COL.bark, 12)
			for k in range(5):
				draw_circle(Vector2(-60 + k * 46, -232 + abs(k - 2) * 18), 7, COL.safe)
		"portal":
			if not room.is_clear():
				draw_arc(Vector2(0, -10), 34, 0, TAU, 32, Color(COL.stone_dark, 0.6), 3)
				return
			var pul := 0.5 + 0.5 * sin(anim * 0.1)
			draw_circle(Vector2(0, -10), 34, Color(COL.safe, 0.35 + 0.3 * pul))
			draw_arc(Vector2(0, -10), 34, 0, TAU, 32, COL.safe, 4)
		"prop", "statue":
			_draw_prop()

## NPC provisório: corpo arredondado com roupa (params.color), cabelo por id, contorno ink, respiração leve
func _draw_npc() -> void:
	var ink: Color = COL.ink
	var cloth := Color(str(params.get("color", "#C45D43")))
	var hairs := [Color("#75442F"), Color("#C8C4AB"), Color("#302A32"), Color("#B5643A")]
	var hair: Color = hairs[abs(hash(eid)) % hairs.size()]
	var bob := sin(anim * 0.06 + float(abs(hash(eid)) % 7)) * 1.5
	draw_circle(Vector2(0, 2), 20, Color(0, 0, 0, 0.2))
	draw_rect(Rect2(-12, -14, 9, 14), Color("#5E544B"))
	draw_rect(Rect2(3, -14, 9, 14), Color("#5E544B"))
	var body := PackedVector2Array([Vector2(-20, -10), Vector2(-16, -46 + bob), Vector2(16, -46 + bob), Vector2(20, -10)])
	draw_colored_polygon(body, cloth)
	draw_rect(Rect2(-18, -24 + bob, 36, 5), cloth.darkened(0.3))
	body.append(body[0])
	draw_polyline(body, ink, 3)
	var head := Vector2(0, -64 + bob)
	draw_circle(head, 21, ink)
	draw_circle(head, 18, Color("#E9AB76"))
	draw_arc(head + Vector2(0, -3), 18, PI * 1.05, TAU * 0.98, 14, hair, 10)
	draw_circle(head + Vector2(-6, 3), 2.5, ink)
	draw_circle(head + Vector2(6, 3), 2.5, ink)
	if world != null and world.interact_target == self:
		draw_colored_polygon(PackedVector2Array([Vector2(-8, -104), Vector2(8, -104), Vector2(0, -94)]), COL.safe)

func _draw_cells_rect(fill: Color, ink: Color) -> void:
	var T := float(Room.TILE)
	for c: Vector2i in _gate_cells():
		var off := Vector2((c.x - cell.x) * T, (c.y - cell.y) * T)
		draw_rect(Rect2(off - Vector2(T, T) / 2.0, Vector2(T, T)), fill)
		draw_rect(Rect2(off - Vector2(T, T) / 2.0, Vector2(T, T)), ink, false, 3)

func _draw_prop() -> void:
	var t := str(params.get("art", "rock"))
	var ink: Color = COL.ink
	match t:
		"tree":
			draw_circle(Vector2(0, 0), 30, Color(0, 0, 0, 0.2))
			draw_rect(Rect2(-12, -70, 24, 70), COL.bark)
			draw_circle(Vector2(0, -120), 70, COL.forest)
			draw_arc(Vector2(0, -120), 70, 0, TAU, 32, ink, 3)
		"house":
			var fw := float(params.get("fw", 4)) * 64.0
			draw_rect(Rect2(-fw / 2, -150, fw, 150), COL.stone_light)
			draw_rect(Rect2(-fw / 2 - 10, -230, fw + 20, 90), COL.roof)
			draw_rect(Rect2(-fw / 2, -150, fw, 150), ink, false, 3)
		"fountain":
			draw_circle(Vector2(0, -10), 90, COL.stone)
			draw_circle(Vector2(0, -10), 70, COL.water)
		_:
			draw_circle(Vector2(0, -16), 24, COL.stone)
			draw_arc(Vector2(0, -16), 24, 0, TAU, 20, ink, 2)
