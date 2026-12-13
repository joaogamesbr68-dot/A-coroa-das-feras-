class_name Player
extends Entity
## Herói: 8 direções, combo de 2 golpes, esquiva com i-frames, interação, Insígnia (raiz).
## Simulação em float64 (px, py, vx, vy) — espelhada por tools/movement_lab.py (paridade exata).

enum S { NORMAL, ATTACK, DODGE, HURT, DEAD, CAST, FROZEN }

const DT := 1.0 / 60.0
const DIR8: Array[Vector2] = [Vector2(1, 0), Vector2(0.70710678, 0.70710678), Vector2(0, 1), Vector2(-0.70710678, 0.70710678),
	Vector2(-1, 0), Vector2(-0.70710678, -0.70710678), Vector2(0, -1), Vector2(0.70710678, -0.70710678)]

var P: Dictionary = {}
var state: S = S.NORMAL
var st_t: int = 0            ## frames no estado
var vx: float = 0.0
var vy: float = 0.0
var facing8: int = 2         ## índice em DIR8 (2 = baixo)
var attack_idx: int = 0
var attack_buffer: bool = false
var hit_set: Dictionary = {}
var dodge_dx: float = 0.0
var dodge_dy: float = 0.0
var dodge_cd: int = 0
var power_cd: int = 0
var kb_x: float = 0.0
var kb_y: float = 0.0
var assist_toggle: bool = false
var last_move: Vector2 = Vector2.ZERO
var step_count: int = 0
var visual: Node2D = null

func _init() -> void:
	team = 0
	kind = "player"
	eid = "player"
	body_h = 44.0
	hurt_r = 22.0

func configure(params_dict: Dictionary) -> void:
	P = params_dict
	var col: Array = P.get("collider", [36, 28])
	hx = float(col[0]) / 2.0
	hy = float(col[1]) / 2.0
	max_hp = GameState.hp_max
	hp = max_hp
	attach_hero_visual()

## AP01 V4.0: herói animado (atlas). Reversível: "--hero-mp01" na linha de comando mantém o herói provisório do MP01.
func attach_hero_visual() -> void:
	if visual != null or "--hero-mp01" in OS.get_cmdline_user_args() or not HeroVisual.available():
		return
	visual = HeroVisual.new()
	add_child(visual)

func place(p: Vector2) -> void:
	px = p.x
	py = p.y
	vx = 0.0
	vy = 0.0
	sync_visual()

func facing_vec() -> Vector2:
	return DIR8[facing8]

## direção visual 4 (0 baixo, 1 cima, 2 direita, 3 esquerda)
func facing4() -> int:
	match facing8:
		0: return 2
		4: return 3
		6, 5, 7: return 1
		_: return 0 if facing8 in [1, 2, 3] else 1

static func dir8_index(v: Vector2) -> int:
	var a := atan2(v.y, v.x)
	return posmod(roundi(a / (PI / 4.0)), 8)

func attack_spec() -> Dictionary:
	return P["attacks"][attack_idx]

func is_invulnerable() -> bool:
	if invuln > 0:
		return true
	if state == S.DODGE and st_t <= int(P.get("dodge_iframes", 12)):
		return true
	return state == S.DEAD or state == S.FROZEN

## --------------------------------------------------------------- tick
func tick() -> void:
	var inp: InputSource = world.input
	if invuln > 0: invuln -= 1
	if flash > 0: flash -= 1
	if dodge_cd > 0: dodge_cd -= 1
	if power_cd > 0: power_cd -= 1
	st_t += 1
	var mv := inp.move_vec()
	var l := sqrt(mv.x * mv.x + mv.y * mv.y)
	var dx := 0.0
	var dy := 0.0
	if l > 0.0:
		var s := 1.0 / l if l > 1.0 else 1.0
		dx = mv.x * s
		dy = mv.y * s
	match state:
		S.FROZEN:
			vx = 0.0
			vy = 0.0
			return
		S.DEAD:
			_friction(float(P["friction"]))
			_move()
			if st_t >= 90:
				world.on_player_dead()
			return
		S.NORMAL:
			if inp.pressed(InputSource.B_DODGE) and dodge_cd == 0:
				_start_dodge(dx, dy)
			elif inp.pressed(InputSource.B_ATTACK):
				_start_attack(0, dx, dy)
			elif inp.pressed(InputSource.B_POWER) and GameState.has_insignia() and power_cd == 0:
				_cast_power()
			elif inp.pressed(InputSource.B_INTERACT):
				world.try_interact(self)
			if state == S.NORMAL:
				_locomotion(dx, dy)
				if l > 0.2:
					facing8 = dir8_index(Vector2(dx, dy))
				_try_push(dx, dy)
		S.ATTACK:
			_tick_attack(inp, dx, dy)
		S.DODGE:
			_tick_dodge()
		S.HURT:
			vx = kb_x
			vy = kb_y
			kb_x *= 0.82
			kb_y *= 0.82
			_move()
			if st_t >= 14:
				_set_state(S.NORMAL)
		S.CAST:
			_friction(float(P["friction"]))
			_move()
			if st_t >= 18:
				_set_state(S.NORMAL)

func _set_state(s: S) -> void:
	state = s
	st_t = 0

func _move_toward(cur_x: float, cur_y: float, tx: float, ty: float, step: float) -> Array:
	var ddx := tx - cur_x
	var ddy := ty - cur_y
	var d := sqrt(ddx * ddx + ddy * ddy)
	if d <= step or d == 0.0:
		return [tx, ty]
	return [cur_x + ddx / d * step, cur_y + ddy / d * step]

func _locomotion(dx: float, dy: float) -> void:
	var speed := float(P["speed"])
	var moving := dx != 0.0 or dy != 0.0
	var rate := float(P["accel"]) if moving else float(P["friction"])
	var r := _move_toward(vx, vy, dx * speed, dy * speed, rate * DT)
	vx = r[0]
	vy = r[1]
	_move(true)

func _friction(rate: float) -> void:
	var r := _move_toward(vx, vy, 0.0, 0.0, rate * DT)
	vx = r[0]
	vy = r[1]

func _move(corner_assist: bool = false) -> void:
	var res: Array = room.move_box(px, py, hx, hy, vx * DT, vy * DT)
	var nx: float = res[0]
	var ny: float = res[1]
	var nudged := false
	if corner_assist:
		if res[2] and absf(vy) < 1.0 and vx != 0.0:
			var n_y := _corner_nudge(nx, ny, signf(vx), true)
			ny += n_y
			nudged = n_y != 0.0
		elif res[3] and absf(vx) < 1.0 and vy != 0.0:
			var n_x := _corner_nudge(nx, ny, signf(vy), false)
			nx += n_x
			nudged = n_x != 0.0
	## na quina assistida o impulso é preservado (sem "engasgo" ao contornar)
	if res[2] and not nudged: vx = 0.0
	if res[3] and not nudged: vy = 0.0
	if px != nx or py != ny:
		step_count += 1
	px = nx
	py = ny

## desliza em quinas: se deslocar até 18 px no eixo perpendicular libera o caminho,
## empurra até 4 px/tick nessa direção (sem ultrapassar o necessário).
func _corner_nudge(nx: float, ny: float, s: float, horizontal: bool) -> float:
	for k in range(2, 20, 2):
		for sign_: float in [-1.0, 1.0]:
			var ox := nx + (s * 2.0 if horizontal else sign_ * k)
			var oy := ny + (sign_ * k if horizontal else s * 2.0)
			if room.box_free(ox, oy, hx, hy):
				var step := minf(4.0, float(k))
				var test_x := nx + (0.0 if horizontal else sign_ * step)
				var test_y := ny + (sign_ * step if horizontal else 0.0)
				if room.box_free(test_x, test_y, hx, hy):
					return sign_ * step
				return 0.0
	return 0.0

func _try_push(dx: float, dy: float) -> void:
	var dir := Vector2i.ZERO
	if absf(dx) > 0.7 and absf(dy) < 0.3:
		dir = Vector2i(int(signf(dx)), 0)
	elif absf(dy) > 0.7 and absf(dx) < 0.3:
		dir = Vector2i(0, int(signf(dy)))
	if dir == Vector2i.ZERO:
		return
	var probe := Vector2(px + dir.x * (hx + 3.0), py + dir.y * (hy + 3.0))
	var c := room.cell_at(probe)
	var e: Entity = room.dyn.get(c, null)
	if e is WorldObject and (e as WorldObject).kind == "block":
		(e as WorldObject).push(dir)

## --------------------------------------------------------------- ataque
func _start_attack(i: int, dx: float, dy: float) -> void:
	attack_idx = i
	attack_buffer = false
	hit_set = {}
	if dx != 0.0 or dy != 0.0:
		facing8 = dir8_index(Vector2(dx, dy))
	_set_state(S.ATTACK)
	world.on_player_swing(self, i)
	## o primeiro quadro da ação roda no mesmo tick do aperto (sem latência extra)
	st_t = 1
	_tick_attack(world.input, dx, dy)

func _tick_attack(inp: InputSource, dx: float, dy: float) -> void:
	var a := attack_spec()
	var su := int(a["startup"])
	var ac := int(a["active"])
	var rc := int(a["recovery"])
	var f := st_t - 1
	if inp.pressed(InputSource.B_ATTACK) and attack_idx == 0 and f >= 2:
		attack_buffer = true
	if inp.pressed(InputSource.B_DODGE) and dodge_cd == 0 and f >= su + ac:
		_start_dodge(dx, dy)  ## cancelar recuperação em esquiva
		return
	# avanço curto no início do ativo
	if f >= su and f < su + ac:
		var lunge := 2.4 if attack_idx == 0 else 3.0
		vx = facing_vec().x * lunge * 60.0
		vy = facing_vec().y * lunge * 60.0
		_move()
		world.player_attack_hits(self, a)
	else:
		_friction(float(P["friction"]) * 2.0)
		_move()
	if attack_buffer and attack_idx == 0 and f >= su + ac + 3:
		_start_attack(1, dx, dy)
		return
	if f >= su + ac + rc - 1:
		_set_state(S.NORMAL)

func attack_phase() -> String:
	if state != S.ATTACK:
		return ""
	var a := attack_spec()
	var f := st_t - 1
	if f < int(a["startup"]): return "startup"
	if f < int(a["startup"]) + int(a["active"]): return "active"
	return "recovery"

## --------------------------------------------------------------- esquiva
func _start_dodge(dx: float, dy: float) -> void:
	var d := Vector2(dx, dy)
	if d == Vector2.ZERO:
		d = facing_vec()
	else:
		d = d.normalized()
		facing8 = dir8_index(d)
	dodge_dx = d.x
	dodge_dy = d.y
	dodge_cd = int(P.get("dodge_cooldown_frames", 36))
	_set_state(S.DODGE)
	world.on_player_dodge(self)
	st_t = 1
	_tick_dodge()

func _tick_dodge() -> void:
	var frames := int(P.get("dodge_frames", 24))
	var spd := float(P.get("dodge_distance", 160)) / frames * 60.0
	vx = dodge_dx * spd
	vy = dodge_dy * spd
	_move()
	if st_t >= frames:
		vx = dodge_dx * float(P["speed"]) * 0.5
		vy = dodge_dy * float(P["speed"]) * 0.5
		_set_state(S.NORMAL)

## --------------------------------------------------------------- poder (Insígnia)
func _cast_power() -> void:
	power_cd = int(P.get("root_cooldown_frames", 360))
	_set_state(S.CAST)
	var at := Vector2(px, py) + facing_vec() * 72.0
	world.cast_root_power(self, at)

## --------------------------------------------------------------- dano
func take_hit(dmg: int, from: Vector2, src: String) -> bool:
	if not alive or is_invulnerable():
		return false
	if Settings.assist_mode:
		assist_toggle = not assist_toggle
		if assist_toggle and dmg == 1:
			dmg = 0
		elif dmg > 1:
			dmg = int(ceil(dmg / 2.0))
	hp = maxi(0, hp - dmg)
	invuln = 60
	flash = 20
	var away := Vector2(px, py) - from
	away = away.normalized() if away.length() > 0.01 else -facing_vec()
	kb_x = away.x * 520.0
	kb_y = away.y * 520.0
	world.on_player_hurt(self, dmg, src)
	if hp <= 0:
		_set_state(S.DEAD)
		world.on_player_dying(self)
	else:
		_set_state(S.HURT)
	return true

func heal_full() -> void:
	max_hp = GameState.hp_max
	hp = max_hp

func freeze(on: bool) -> void:
	if on:
		_set_state(S.FROZEN)
	elif state == S.FROZEN:
		_set_state(S.NORMAL)

func state_name() -> String:
	return S.keys()[state]

## --------------------------------------------------------------- visual greybox
func sync_visual() -> void:
	position = Vector2(px, py)
	if visual != null:
		(visual as HeroVisual).update_from(self)
	queue_redraw()

func _draw() -> void:
	if visual != null:
		return
	var blink := invuln > 0 and (invuln / 4) % 2 == 0
	var a := 0.45 if blink else 1.0
	draw_circle(Vector2(0, 0), 20, Color(0, 0, 0, 0.22))
	## herói provisório (MP01, por código): capa verde, cabelo castanho, roupa creme, bolsa e espada (CA01).
	var ink := Color("#302A32", a)
	var body := Color("#F4E4BB", a)
	var cape := Color("#356B58", a)
	var cape_l := Color("#4E8A6E", a)
	var hair := Color("#75442F", a)
	var skin := Color("#E9AB76", a)
	var f := facing_vec()
	var walk := sin(float(step_count) * 0.5) * 4.0 if absf(vx) + absf(vy) > 20.0 else 0.0
	if state == S.DODGE:
		draw_circle(Vector2(0, -26), 25, ink)
		draw_circle(Vector2(0, -26), 22, cape)
		draw_arc(Vector2(0, -26), 14, st_t * 0.6, st_t * 0.6 + 4.0, 12, cape_l, 5)
		draw_circle(Vector2(0, -26) + f * 10, 9, hair)
	else:
		var back := f.y < -0.5
		# pés
		draw_rect(Rect2(-11, -12 + walk * 0.5, 9, 12), Color("#5E544B", a))
		draw_rect(Rect2(2, -12 - walk * 0.5, 9, 12), Color("#5E544B", a))
		# capa atrás do corpo (ou por cima, de costas)
		var cape_poly := PackedVector2Array([Vector2(-20, -16), Vector2(-15, -52), Vector2(15, -52), Vector2(20, -16)])
		if not back:
			draw_colored_polygon(cape_poly, cape)
		# corpo
		var torso := PackedVector2Array([Vector2(-14, -12), Vector2(-13, -50), Vector2(13, -50), Vector2(14, -12)])
		draw_colored_polygon(torso, body)
		draw_rect(Rect2(-14, -28, 28, 5), Color("#985D38", a))
		draw_rect(Rect2(6 if f.x >= 0 else -14, -26, 8, 10), Color("#985D38", a))
		torso.append(torso[0])
		draw_polyline(torso, ink, 3)
		if back:
			draw_colored_polygon(cape_poly, cape)
			draw_line(Vector2(0, -50), Vector2(0, -18), cape_l, 3)
			cape_poly.append(cape_poly[0])
			draw_polyline(cape_poly, ink, 3)
		# cabeça
		var head := Vector2(f.x * 3.0, -66)
		draw_circle(head, 21, ink)
		draw_circle(head, 18, skin)
		if back:
			draw_circle(head, 18, hair)
		else:
			draw_arc(head + Vector2(0, -2), 18, PI * 1.0, TAU, 16, hair, 12)
			if absf(f.x) > 0.5:
				draw_circle(head + Vector2(-f.x * 12, -2), 9, hair)
				draw_circle(head + Vector2(f.x * 8, 2), 2.5, ink)
			else:
				draw_circle(head + Vector2(-6, 3), 2.5, ink)
				draw_circle(head + Vector2(6, 3), 2.5, ink)
		# gola da capa
		draw_arc(Vector2(0, -50), 15, 0.2, PI - 0.2, 10, cape_l, 6)
	# espada na direção do olhar
	var hand := Vector2(0, -38) + f.orthogonal() * (-10.0)
	if state != S.ATTACK:
		draw_line(hand, hand + f * 28, Color("#C8C4AB"), 5)
		draw_line(hand, hand + f * 28, ink, 1)
	if state == S.ATTACK and attack_phase() == "active":
		var reach := float(attack_spec()["reach_px"])
		var ang := atan2(f.y, f.x)
		draw_arc(Vector2(0, -40), reach * 0.8, ang - 1.1, ang + 1.1, 18, Color("#EFC15A", 0.9), 10)
	if state == S.ATTACK and attack_phase() == "startup":
		draw_line(Vector2(0, -40), Vector2(0, -40) + f.rotated(-1.0) * 40, Color("#C8C4AB"), 5)
