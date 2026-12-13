extends Enemy
## Mariposa de esporos (data/enemies/moth.json): voadora, mantém 4–6 tiles e dispara esporo lento.

var spores: Array = []  ## [{p:Vector2, v:Vector2, t:int}]
var drift_a: float = 0.0

func configure() -> void:
	max_hp = int(params.get("hp", 2))
	contact_dmg = 0
	flyer = true
	hx = 20.0
	hy = 16.0
	hurt_r = 22.0
	body_h = 64.0
	speed = 70.0
	aggro = 7.0 * 64.0
	color = Color("#C8A6D6")

func knock_resist() -> float:
	return 0.2

func think() -> void:
	if cooldown > 0:
		cooldown -= 1
	_tick_spores()
	drift_a += 0.05
	match est:
		E.IDLE, E.CHASE:
			var v := to_player()
			var d := v.length()
			var want := Vector2.ZERO
			if player_visible(aggro):
				engaged = true
				if d < 4.0 * 64.0:
					want = -v.normalized()
				elif d > 6.0 * 64.0:
					want = v.normalized()
				want += v.normalized().orthogonal() * 0.5 * sin(drift_a)
				if cooldown == 0 and request_token():
					set_state(E.TELEGRAPH)
			else:
				want = Vector2(cos(drift_a), sin(drift_a * 0.7)) * 0.4
			move(want.x * speed / 60.0, want.y * speed / 60.0)
		E.TELEGRAPH:
			aim = to_player().normalized()
			if et >= 36:
				var o := Vector2(px, py)
				spores.append({"p": o, "v": aim * 220.0 / 60.0, "t": 0})
				Sfx.play("swing2")
				set_state(E.RECOVER)
		E.RECOVER:
			if et >= 24:
				cooldown = 150
				set_state(E.IDLE)

func tick() -> void:
	super.tick()
	if est in [E.ROOTED, E.HURT, E.DYING]:
		_tick_spores()

func _tick_spores() -> void:
	for s: Dictionary in spores.duplicate():
		s["p"] = (s["p"] as Vector2) + (s["v"] as Vector2)
		s["t"] = int(s["t"]) + 1
		var c := room.cell_at(s["p"])
		if int(s["t"]) > 140 or room.static_kind(c.x, c.y) == Room.C_SOLID:
			spores.erase(s)
			continue
		if hit_circle(s["p"], 12.0, 1):
			spores.erase(s)

func _draw() -> void:
	for s: Dictionary in spores:
		var l: Vector2 = (s["p"] as Vector2) - Vector2(px, py)
		draw_circle(l + Vector2(0, 8), 10, Color(0, 0, 0, 0.18))
		draw_circle(l - Vector2(0, 30), 13, Color("#E53C9D"))
		draw_circle(l - Vector2(0, 30), 7, Color("#FFF0CB"))
	super._draw()

func draw_greybox_extra(a: float) -> void:
	var c := Vector2(0, -body_h)
	var flap := 0.6 + 0.4 * sin(drift_a * 6.0)
	var wc := Color("#E8D9F0", a) if est != E.TELEGRAPH else Color("#E53C9D", a)
	draw_colored_polygon(PackedVector2Array([c, c + Vector2(-46, -30 * flap), c + Vector2(-40, 18)]), wc)
	draw_colored_polygon(PackedVector2Array([c, c + Vector2(46, -30 * flap), c + Vector2(40, 18)]), wc)
	draw_line(c + Vector2(-6, -18), c + Vector2(-14, -36), Color("#302A32", a), 3)
	draw_line(c + Vector2(6, -18), c + Vector2(14, -36), Color("#302A32", a), 3)
