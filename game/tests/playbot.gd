extends RefCounted
## MP01 — playbot de aceitação: joga a partida inteira no ENGINE pela entrada SCRIPTED (mesmo código do humano).
## Segue um plano por trechos (tests/mp01/plan_playthrough.py: rotas do solver por área) e LUTA de verdade
## nas ações "fight" (esquiva telegrafias, ataca quando seguro). Não altera regras do jogo.
## Uso: godot --path game -- --new-game --seed S --playbot PLANO.json [--capture-seq DIR ...]
## Termina: PASS ao chegar ao final (world.ended); FAIL em morte, área inesperada ou timeout.

const T := 64
const ACTION_TIMEOUT := 300
const FIGHT_TIMEOUT := 60 * 240
const DIRV := {"N": Vector2i(0, -1), "S": Vector2i(0, 1), "E": Vector2i(1, 0), "W": Vector2i(-1, 0)}

var legs: Array = []
var li: int = 0
var leg_started: bool = false
var area: String = ""
var route: Array = []
var i: int = 0
var t: int = 0
var cell: Vector2i = Vector2i.ZERO
var target: Vector2i = Vector2i.ZERO
var done: bool = false
var ok: bool = false
var result: String = ""
var max_ticks: int = 60 * 60 * 25
var assume_items: Array = []
var home: Vector2i = Vector2i(-1, -1)
var path: Array = []
var phase: String = ""
var deaths0: int = 0
var report: Array = []
var leg_t0: int = 0
var hp_lost: int = 0
var last_hp: int = -1
var stuck_t: int = 0
var last_pos: Vector2 = Vector2.ZERO
var jitter: float = 1.0
var hurt: Dictionary = {}

func load_plan(p: String) -> bool:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(p))
	if typeof(d) != TYPE_DICTIONARY or not (d as Dictionary).has("legs"):
		return false
	legs = d["legs"]
	return true

func _finish(w: World, success: bool, why: String) -> void:
	done = true
	ok = success
	result = why
	_clear(w)
	report.append({"area": area, "end": why, "tick": w.tick_count, "dano_por_fonte": hurt})
	print("PLAYBOT_REPORT ", JSON.stringify(report))

func _clear(w: World) -> void:
	w.input.scripted_mx = 0.0
	w.input.scripted_my = 0.0
	w.input.scripted_bits = 0

func drive(w: World) -> void:
	_clear(w)
	if done:
		return
	var p := w.player
	if last_hp < 0:
		last_hp = p.hp
		deaths0 = GameState.deaths
	if p.hp < last_hp:
		hp_lost += last_hp - p.hp
		var src := "?"
		for k in range(w.events.size() - 1, -1, -1):
			if str(w.events[k].get("ev", "")) == "player_hurt":
				src = str(w.events[k].get("src", "?"))
				break
		var key := "%s@%s" % [src, w.current_area]
		hurt[key] = int(hurt.get(key, 0)) + (last_hp - p.hp)
	last_hp = p.hp
	if w.ended:
		_finish(w, true, "final alcançado (vs01_complete=%s, quedas=%d, dano sofrido=%d)" % [GameState.has_flag("vs01_complete"), GameState.deaths, hp_lost])
		return
	if GameState.deaths > deaths0:
		_finish(w, false, "herói caiu em %s (trecho %d, ação %d)" % [area, li, i])
		return
	if w.tick_count > max_ticks:
		_finish(w, false, "timeout global")
		return
	if not w.transition.is_empty() or not w.cutscene.is_empty():
		return
	if not w.dialog.is_empty():
		if w.tick_count % 8 == 0:
			w.input.scripted_bits = InputSource.B_INTERACT
		return
	if w.current_area != area:
		if leg_started:
			report.append({"area": area, "ticks": w.tick_count - leg_t0, "hp": p.hp})
			li += 1
		area = w.current_area
		if li >= legs.size() or str(legs[li]["area"]) != area:
			_finish(w, false, "área inesperada %s (plano: %s)" % [area, legs[li]["area"] if li < legs.size() else "fim"])
			return
		route = legs[li]["route"]
		i = 0
		t = 0
		phase = ""
		leg_started = true
		leg_t0 = w.tick_count
		cell = w.room.cell_at(Vector2(p.px, p.py))
		var st: Array = legs[li].get("start", [])
		path = []
		if st.size() == 2 and Vector2i(int(st[0]), int(st[1])) != cell:
			path = _bfs(w, cell, Vector2i(int(st[0]), int(st[1])))
			if path.is_empty():
				_finish(w, false, "sem caminho até o início da rota em %s" % area)
				return
	if not path.is_empty() and phase == "":
		if _follow(w):
			cell = w.room.cell_at(Vector2(p.px, p.py))
		return
	if i >= route.size():
		t += 1
		_steer(w, cell, 1.0)
		if t > 120:
			_finish(w, false, "rota de %s terminou sem saída (célula %s)" % [area, cell])
		return
	var act: String = route[i]
	if t == 0:
		_begin(act)
	t += 1
	var limit := FIGHT_TIMEOUT if act == "fight" or act == "wait_end" or act == "rest" else ACTION_TIMEOUT
	if t > limit:
		var left: Array = []
		for e: Entity in _foes(w):
			left.append("%s@%s:%s hp=%d" % [(e as Enemy).kind_name(), w.room.cell_at(Vector2(e.px, e.py)), Enemy.E.keys()[(e as Enemy).est], e.hp])
		_finish(w, false, "ação %d '%s' em %s não concluiu (jogador em %s; restam %s)" % [i, act, area, w.room.cell_at(Vector2(p.px, p.py)), left])
		return
	if act.begins_with("move_") or act.begins_with("push_"):
		if _danger_cell(w, target, 40) and w.room.cell_at(Vector2(p.px, p.py)) != target:
			_steer(w, cell, 1.0)
			t = mini(t, ACTION_TIMEOUT - 130)
			return
		if _steer(w, target, 0.25 if act.begins_with("push_") else 1.0):
			cell = target
			_next()
	elif act.begins_with("interact_") or act.begins_with("power_"):
		var dv: Vector2i = DIRV[act.split("_")[1].substr(0, 1)]
		if t <= 6:
			_steer(w, cell, 1.0)
		elif t <= 10:
			w.input.scripted_mx = dv.x * 0.5
			w.input.scripted_my = dv.y * 0.5
		elif t == 11:
			w.input.scripted_bits = InputSource.B_INTERACT if act.begins_with("interact_") else InputSource.B_POWER
		elif t >= 40:
			_next()
	elif act == "fight":
		_tick_fight(w)
	elif act == "rest":
		_tick_rest(w)
	elif act == "wait_end":
		pass
	else:
		_finish(w, false, "ação desconhecida '%s'" % act)

func _begin(act: String) -> void:
	if act.begins_with("move_") or act.begins_with("push_"):
		target = cell + DIRV[act.substr(5, 1)]
	phase = ""

func _next() -> void:
	i += 1
	t = 0

## --------------------------------------------------------------- navegação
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

func _bfs(w: World, from: Vector2i, goal: Vector2i) -> Array:
	var r := w.room
	var prev := {from: from}
	var q: Array = [from]
	while not q.is_empty():
		var c: Vector2i = q.pop_front()
		if c == goal:
			var out: Array = []
			while c != from:
				out.push_front(c)
				c = prev[c]
			return out
		for d: Vector2i in DIRV.values():
			var n: Vector2i = c + d
			if prev.has(n) or not r.in_bounds(n.x, n.y) or r.blocked(n.x, n.y, false, w.player):
				continue
			if _hazard_at(w, n) and n != goal:
				continue
			prev[n] = c
			q.append(n)
	return []

## espinho ativo, em aviso ou que sobe nos próximos `lead` ticks
func _danger_cell(w: World, c: Vector2i, lead: int) -> bool:
	for e: Entity in w.room.entities:
		if e is WorldObject and e.kind == "hazard" and e.cell == c:
			var per := int(e.params.get("period", 0))
			if per <= 0:
				return true
			var ph := (w.tick_count + int(e.params.get("offset", 0))) % per
			return ph < per / 2 + 6 or ph >= per - lead
	return false

func _hazard_at(w: World, c: Vector2i) -> bool:
	for e: Entity in w.room.entities:
		if e is WorldObject and e.kind == "hazard" and e.cell == c:
			return true
	return false

## segue path (lista de células); true ao terminar
func _follow(w: World) -> bool:
	if path.is_empty():
		return true
	if _steer(w, path[0], 1.0):
		path.pop_front()
	return path.is_empty()

## --------------------------------------------------------------- descanso (pedra de checkpoint da sala)
func _tick_rest(w: World) -> void:
	var p := w.player
	if phase == "":
		home = cell
		var cp: Entity = null
		for e: Entity in w.room.entities:
			if e is WorldObject and e.kind == "checkpoint":
				cp = e
		if cp == null:
			_next()
			return
		var best: Array = []
		for d: Vector2i in DIRV.values():
			var pth := _bfs(w, cell, cp.cell + d)
			if not pth.is_empty() and (best.is_empty() or pth.size() < best.size()):
				best = pth
		path = best
		phase = "go"
	elif phase == "go":
		if _follow(w):
			phase = "use"
			t = 1
	elif phase == "use":
		var cpc := Vector2i.ZERO
		for e: Entity in w.room.entities:
			if e is WorldObject and e.kind == "checkpoint":
				cpc = e.cell
		var here := w.room.cell_at(Vector2(p.px, p.py))
		var dv := cpc - here
		if t < 6:
			w.input.scripted_mx = dv.x * 0.5
			w.input.scripted_my = dv.y * 0.5
		elif t == 6:
			w.input.scripted_bits = InputSource.B_INTERACT
		elif t > 30:
			path = _bfs(w, here, home)
			phase = "back"
	elif phase == "back":
		if _follow(w):
			cell = home
			_next()

## --------------------------------------------------------------- combate
func _foes(w: World) -> Array:
	var out: Array = []
	for e: Entity in w.room.entities:
		if e.team == 1 and e.alive:
			out.append(e)
	return out

func _tick_fight(w: World) -> void:
	var p := w.player
	if phase == "":
		home = cell
		phase = "fight"
	if phase == "fight":
		var foes := _foes(w)
		var boss_room := w.room.clear_type == "boss"
		if foes.is_empty() and (not boss_room or w.room.has_flag("room_clear")):
			path = _bfs(w, w.room.cell_at(Vector2(p.px, p.py)), home)
			phase = "back"
			return
		if foes.is_empty():
			return
		_combat(w, foes)
	elif phase == "back":
		if _follow(w):
			cell = home
			_next()

func _combat(w: World, foes: Array) -> void:
	var p := w.player
	var pp := Vector2(p.px, p.py)
	var evade := Vector2.ZERO
	var dodge := false
	for e: Entity in foes:
		var en := e as Enemy
		var ep := Vector2(e.px, e.py)
		var rel := pp - ep
		var k := en.kind_name()
		var pat := str(en.get("pattern")) if en.get("pattern") != null else ""
		# linhas de raízes da Cerva: sair da faixa para o vão mais próximo
		var lines: Variant = en.get("lines")
		if lines is Array:
			for l: Dictionary in lines:
				var vert: bool = l["vertical"]
				var at: float = float(l["at"])
				var coord := p.px if vert else p.py
				if absf(coord - at) < 32.0 + (p.hx if vert else p.hy) + 14.0:
					var s := 1.0 if coord >= at else -1.0
					evade += (Vector2(s, 0) if vert else Vector2(0, s)) * 3.0
		match en.est:
			Enemy.E.TELEGRAPH:
				if k == "boar" or (k in ["boar_core", "cerva"] and pat == "charge"):
					var d: Vector2 = en.get("dir")
					var along := rel.dot(d)
					var perp := rel - d * along
					if along > -40.0 and perp.length() < 90.0:
						var side := perp.normalized() if perp.length() > 1.0 else d.orthogonal()
						evade += side * 2.0
						if en.et > 30 and perp.length() < 60.0 and along < 260.0:
							dodge = true
				elif k == "sprout":
					var land: Vector2 = en.get("land")
					var rl := pp - land
					if rl.length() < 100.0:
						evade += (rl.normalized() if rl.length() > 1.0 else Vector2.RIGHT) * 2.0
				elif k == "stone_guardian" and rel.length() < 160.0:
					evade += rel.normalized() * 2.0
				elif pat == "stomp" and rel.length() < 250.0:
					evade += rel.normalized() * 2.0
					if en.et > 32 and rel.length() < 215.0:
						dodge = true
				elif pat == "rocks":
					for r: Vector2 in en.get("rocks"):
						var rr := pp - r
						if rr.length() < 95.0:
							evade += (rr.normalized() if rr.length() > 1.0 else Vector2.UP) * 2.0
			Enemy.E.ATTACK:
				if k == "boar" or (k in ["boar_core", "cerva"] and pat == "charge"):
					var d2: Vector2 = en.get("dir")
					var along2 := rel.dot(d2)
					var perp2 := rel - d2 * along2
					if along2 > -30.0 and along2 < 200.0 and perp2.length() < 80.0:
						dodge = true
						evade += (perp2.normalized() if perp2.length() > 1.0 else d2.orthogonal()) * 2.0
				elif pat == "stomp" and rel.length() < 215.0:
					dodge = true
		# esporos da mariposa
		var spores: Variant = en.get("spores")
		if spores is Array:
			for s2: Dictionary in spores:
				var sp: Vector2 = s2["p"]
				var sv: Vector2 = s2["v"]
				var rs := pp - sp
				if rs.length() < 160.0 and rs.dot(sv) > 0.0:
					var side2 := rs - sv.normalized() * rs.dot(sv.normalized())
					evade += (side2.normalized() if side2.length() > 1.0 else sv.orthogonal().normalized()) * 2.0
	if evade.length() > 0.1:
		var v := evade.normalized()
		v = _safe_dir(w, _unstick(w, v))
		w.input.scripted_mx = v.x
		w.input.scripted_my = v.y
		if dodge and p.dodge_cd == 0 and w.tick_count % 2 == 0:
			w.input.scripted_bits = InputSource.B_DODGE
		return
	# ataque: alvo mais próximo (guardião: pelas costas ou vulnerável)
	var best: Entity = null
	var bd := 1e9
	for e2: Entity in foes:
		var dd := Vector2(e2.px, e2.py).distance_to(pp)
		if dd < bd:
			bd = dd
			best = e2
	var tgt := Vector2(best.px, best.py)
	var en2 := best as Enemy
	if en2.kind_name() == "stone_guardian" and not bool(en2.get("vulnerable")) and en2.est != Enemy.E.RECOVER:
		tgt = tgt - en2.aim.normalized() * 90.0
	var to := tgt - pp
	var reach := 60.0 + best.hurt_r
	if en2.kind_name() == "cerva" and en2.est in [Enemy.E.IDLE, Enemy.E.CHASE]:
		reach = 90.0 + best.hurt_r
	if to.length() > reach - 20.0 or (en2.kind_name() == "stone_guardian" and to.length() > 30.0 and not bool(en2.get("vulnerable"))):
		var v2 := _safe_dir(w, _unstick(w, _chase_dir(w, tgt, best)))
		w.input.scripted_mx = v2.x
		w.input.scripted_my = v2.y
	else:
		var face := (Vector2(best.px, best.py) - pp).normalized()
		if w.tick_count % 12 < 2:
			w.input.scripted_mx = face.x * 0.3
			w.input.scripted_my = face.y * 0.3
		elif w.tick_count % 12 == 3:
			w.input.scripted_bits = InputSource.B_ATTACK

## direção de perseguição: reta se o caminho em grade é curto; senão segue o BFS (contorna raízes e paredes)
var chase_path: Array = []
func _chase_dir(w: World, tgt: Vector2, foe: Entity) -> Vector2:
	var pp := Vector2(w.player.px, w.player.py)
	var pc := w.room.cell_at(pp)
	var tc := w.room.cell_at(tgt)
	if not w.room.in_bounds(tc.x, tc.y) or w.room.blocked(tc.x, tc.y, false, w.player):
		tc = w.room.cell_at(Vector2(foe.px, foe.py))
	if w.tick_count % 15 == 0 or chase_path.is_empty():
		chase_path = _bfs(w, pc, tc)
	while not chase_path.is_empty() and chase_path[0] == pc:
		chase_path.pop_front()
	if chase_path.size() <= 1:
		return (tgt - pp).normalized()
	var nc: Vector2i = chase_path[0]
	var d := Vector2((nc.x + 0.5) * T, (nc.y + 0.5) * T) - pp
	return d.normalized() if d.length() > 1.0 else (tgt - pp).normalized()

## direção mais próxima de v que não leva a espinho nem parede nos próximos ~40 px
func _safe_dir(w: World, v: Vector2) -> Vector2:
	var pp := Vector2(w.player.px, w.player.py)
	for ang: float in [0.0, 0.6, -0.6, 1.2, -1.2, 1.8, -1.8, PI]:
		var d := v.rotated(ang)
		var ok2 := true
		for dist: float in [20.0, 44.0]:
			var c := w.room.cell_at(pp + d * dist)
			if _hazard_at(w, c) or w.room.blocked(c.x, c.y, false, w.player):
				ok2 = false
		if ok2:
			return d
	return v

## se o herói não sai do lugar por 20 ticks, gira a direção 90° por um tempo
func _unstick(w: World, v: Vector2) -> Vector2:
	var pp := Vector2(w.player.px, w.player.py)
	if pp.distance_to(last_pos) < 0.5:
		stuck_t += 1
	else:
		stuck_t = maxi(0, stuck_t - 1)
	last_pos = pp
	if stuck_t > 20:
		stuck_t = -30
		jitter = -jitter
	if stuck_t < 0:
		return (v + v.orthogonal() * 1.5 * jitter).normalized()
	return v
