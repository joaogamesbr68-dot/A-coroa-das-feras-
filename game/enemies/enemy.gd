class_name Enemy
extends Entity
## Base de inimigos: FSM (ocioso/alerta/aviso/ataque/recuperação), dano, knockback, enraizar,
## tokens de agressão (máx. 2 atacando ao mesmo tempo), dano de contato. Determinístico.

enum E { IDLE, CHASE, TELEGRAPH, ATTACK, RECOVER, HURT, ROOTED, DYING, DEAD }

var est: E = E.IDLE
var et: int = 0
var vx: float = 0.0
var vy: float = 0.0
var speed: float = 120.0
var aggro: float = 420.0
var contact_dmg: int = 1
var kb_x: float = 0.0
var kb_y: float = 0.0
var rooted_t: int = 0
var flyer: bool = false
var has_token: bool = false
var home: Vector2 = Vector2.ZERO
var color: Color = Color("#79335F")
var rng: XorShift32
var engaged: bool = false
var dying_t: int = 0
var aim: Vector2 = Vector2.DOWN
var art: Node2D = null

func setup(p_world: World, p_room: Room, d: Dictionary) -> void:
	super.setup(p_world, p_room, d)
	team = 1
	home = Vector2(px, py)
	rng = XorShift32.new(hash(eid) & 0xFFFFFF)
	configure()
	hp = max_hp

func configure() -> void:
	pass

func set_state(s: E) -> void:
	if est in [E.TELEGRAPH, E.ATTACK] and not (s in [E.TELEGRAPH, E.ATTACK]):
		release_token()
	est = s
	et = 0

func player() -> Player:
	return world.player

func to_player() -> Vector2:
	return Vector2(player().px - px, player().py - py)

func dist_player() -> float:
	return to_player().length()

func request_token() -> bool:
	if has_token:
		return true
	var holders := 0
	for e: Entity in room.entities:
		if e is Enemy and (e as Enemy).has_token:
			holders += 1
	if holders >= 2:
		return false
	has_token = true
	return true

func release_token() -> void:
	has_token = false

func move(dx: float, dy: float) -> Array:
	var res: Array = room.move_box(px, py, hx, hy, dx, dy, flyer, self)
	px = res[0]
	py = res[1]
	return res

func tick() -> void:
	et += 1
	if invuln > 0: invuln -= 1
	if flash > 0: flash -= 1
	match est:
		E.DYING:
			dying_t += 1
			if dying_t >= 24:
				alive = false
				est = E.DEAD
				on_dead()
			return
		E.ROOTED:
			rooted_t -= 1
			if rooted_t <= 0:
				set_state(E.RECOVER)
			return
		E.HURT:
			move(kb_x / 60.0, kb_y / 60.0)
			kb_x *= 0.8
			kb_y *= 0.8
			if et >= 12:
				set_state(E.RECOVER)
			return
	think()
	if contact_dmg > 0 and est != E.DYING and est != E.ROOTED and player().alive:
		var d := Vector2(player().px - px, player().py - py)
		if absf(d.x) < hx + player().hx - 4 and absf(d.y) < hy + player().hy + 6:
			world.hit_player(contact_dmg, Vector2(px, py), kind)

## sobrescrever: comportamento por espécie
func think() -> void:
	pass

func root(frames: int) -> void:
	if not alive or est == E.DYING:
		return
	rooted_t = frames
	set_state(E.ROOTED)

func knock_resist() -> float:
	return 1.0

func take_hit(dmg: int, from: Vector2, src: String) -> bool:
	if not alive or est == E.DYING or invuln > 0:
		return false
	if not accepts_hit(from, src):
		return false
	hp -= dmg
	flash = 8
	invuln = 6
	engaged = true
	var away := Vector2(px, py) - from
	away = away.normalized() if away.length() > 0.01 else Vector2.DOWN
	## velocidade inicial tal que o deslocamento total (decaimento 0.8/tick) = knockback em px do golpe
	## soma geométrica dos 12 ticks de HURT: v/60 * (1-0.8^12)/(1-0.8)
	var kb_speed := world.hit_kb_px * 60.0 / ((1.0 - pow(0.8, 12)) / 0.2) * knock_resist()
	kb_x = away.x * kb_speed
	kb_y = away.y * kb_speed
	if hp <= 0:
		release_token()
		est = E.DYING
		dying_t = 0
		Sfx.play("enemy_down")
		world.spawn_vfx("dust", Vector2(px, py), {})
		world._log("enemy_down", {"id": eid, "kind": str(params.get("kind", ""))})
	elif est != E.ROOTED and knock_resist() > 0.0:
		set_state(E.HURT)
	return true

## sobrescrever para escudo frontal etc.
func accepts_hit(_from: Vector2, _src: String) -> bool:
	return true

func on_dead() -> void:
	room.remove_entity(self)

func snapshot() -> Dictionary:
	var d := super.snapshot()
	d["state"] = E.keys()[est]
	return d

## ------------------------------------------------------------------ visual greybox
func sync_visual() -> void:
	position = Vector2(px, py)
	queue_redraw()

func _draw() -> void:
	if art != null:
		return
	var a := 1.0 - (float(dying_t) / 24.0 if est == E.DYING else 0.0)
	draw_circle(Vector2.ZERO, hurt_r * 0.9, Color(0, 0, 0, 0.22 * a))
	var c := color
	if flash > 0:
		c = Color("#FFF0CB")
	if est == E.ROOTED:
		c = c.lerp(Color("#7A4E3A"), 0.5)
	draw_circle(Vector2(0, -body_h), hurt_r, Color(c, a))
	draw_arc(Vector2(0, -body_h), hurt_r, 0, TAU, 24, Color("#302A32", a), 3)
	draw_greybox_extra(a)
	if est == E.ROOTED:
		for i in range(4):
			var ang := i * TAU / 4.0 + 0.4
			draw_line(Vector2.from_angle(ang) * 30, Vector2.from_angle(ang) * 8 + Vector2(0, -body_h * 0.5), Color("#7A4E3A"), 6)

func draw_greybox_extra(_a: float) -> void:
	pass
