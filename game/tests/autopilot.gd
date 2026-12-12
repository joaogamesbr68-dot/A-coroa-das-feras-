extends RefCounted
## Autopiloto de testes: executa no ENGINE uma rota em grade do level_lab (move_/push_/interact_)
## dirigindo a entrada SCRIPTED (mesmo caminho de código do jogador humano). Termina quando uma
## saída dispara (world.transition), quando a rota acaba sem saída (FAIL) ou por timeout (FAIL).
## Uso: godot --path game -- --level ID [--entry E] --autopilot --route ROTA.json [--record R.json]

const T := 64
const ACTION_TIMEOUT := 240

var route: Array = []
var i: int = 0
var t: int = 0
var cell: Vector2i = Vector2i.ZERO
var target: Vector2i = Vector2i.ZERO
var started: bool = false
var done: bool = false
var ok: bool = false
var result: String = ""
var max_ticks: int = 20000
var assume_items: Array = []

const DIRV := {"N": Vector2i(0, -1), "S": Vector2i(0, 1), "E": Vector2i(1, 0), "W": Vector2i(-1, 0)}

func load_route(path: String) -> bool:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if typeof(d) != TYPE_DICTIONARY or not (d as Dictionary).has("route"):
		return false
	route = d["route"]
	assume_items = d.get("assume_items", [])
	return true

func _finish(w: World, success: bool, why: String) -> void:
	done = true
	ok = success
	result = why
	w.input.scripted_mx = 0.0
	w.input.scripted_my = 0.0
	w.input.scripted_bits = 0

func drive(w: World) -> void:
	var inp := w.input
	inp.scripted_mx = 0.0
	inp.scripted_my = 0.0
	inp.scripted_bits = 0
	if done:
		return
	var p := w.player
	if not started:
		started = true
		cell = w.room.cell_at(Vector2(p.px, p.py))
	if not w.transition.is_empty():
		_finish(w, true, "saída -> %s após %d ações" % [w.transition.get("to", "?"), i])
		return
	if w.tick_count > max_ticks:
		_finish(w, false, "timeout global")
		return
	if not w.dialog.is_empty():
		## diálogo/placa aberta: avança com interagir (borda a cada 8 ticks)
		if w.tick_count % 8 == 0:
			inp.scripted_bits = InputSource.B_INTERACT
		return
	if i >= route.size():
		t += 1
		_steer(w, cell, 1.0)
		if t > 90:
			_finish(w, false, "rota terminou sem disparar saída (célula %s)" % [cell])
		return
	var act: String = route[i]
	if t == 0:
		_begin(act)
	t += 1
	if t > ACTION_TIMEOUT:
		_finish(w, false, "ação %d '%s' não concluiu em %d ticks (jogador em %s)" % [i, act, ACTION_TIMEOUT, w.room.cell_at(Vector2(p.px, p.py))])
		return
	if act.begins_with("move_") or act.begins_with("push_"):
		var pushing := act.begins_with("push_")
		if _steer(w, target, 0.25 if pushing else 1.0):
			cell = target
			_next()
	elif act.begins_with("interact_"):
		var dv: Vector2i = DIRV[act.substr(9, 1)]
		if t <= 6:
			_steer(w, cell, 1.0)  # alinha no centro
		elif t <= 10:
			inp.scripted_mx = dv.x * 0.5  # vira para o objeto (sólido: não anda)
			inp.scripted_my = dv.y * 0.5
		elif t == 11:
			inp.scripted_bits = InputSource.B_INTERACT
		elif t >= 24:
			_next()
	elif act == "assume_defeat_enemies":
		_finish(w, false, "combate suposto: autopiloto de combate ainda não implementado")
	else:
		_finish(w, false, "ação desconhecida '%s'" % act)

func _begin(act: String) -> void:
	if act.begins_with("move_") or act.begins_with("push_"):
		var dv: Vector2i = DIRV[act.substr(5, 1)]
		target = cell + dv

func _next() -> void:
	i += 1
	t = 0

## Dirige os pés do herói ao centro da célula c. perp_max limita o eixo perpendicular
## (empurrar exige |perp| < 0.3). Retorna true ao chegar (±3 px).
func _steer(w: World, c: Vector2i, perp_max: float) -> bool:
	var p := w.player
	var dx := (c.x * T + T * 0.5) - p.px
	var dy := (c.y * T + T * 0.5) - p.py
	if absf(dx) < 3.0 and absf(dy) < 3.0 and absf(p.vx) < 40.0 and absf(p.vy) < 40.0:
		return true
	var mx := clampf(dx / 28.0, -1.0, 1.0)
	var my := clampf(dy / 28.0, -1.0, 1.0)
	if absf(dx) >= absf(dy):
		my = clampf(my, -perp_max, perp_max)
	else:
		mx = clampf(mx, -perp_max, perp_max)
	w.input.scripted_mx = mx
	w.input.scripted_my = my
	return false
