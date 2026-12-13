extends Enemy
## Javali do bosque (data/enemies/boar.json): investida em linha, atordoa ao bater na parede.
## Valores-hipótese do catálogo; dano só durante a investida.

var dir: Vector2 = Vector2.RIGHT
var wander_t: int = 0
var wander_v: Vector2 = Vector2.ZERO
var stunned: bool = false
var charge_px: float = 0.0

func configure() -> void:
	max_hp = int(params.get("hp", 3))
	contact_dmg = 0
	hx = 24.0
	hy = 16.0
	hurt_r = 28.0
	body_h = 26.0
	speed = 90.0
	aggro = 6.0 * 64.0
	color = Color("#985D38")

func knock_resist() -> float:
	return 0.3

func think() -> void:
	if cooldown > 0:
		cooldown -= 1
	match est:
		E.IDLE:
			_wander()
			if cooldown == 0 and player_visible(aggro) and request_token():
				engaged = true
				dir = to_player().normalized()
				set_state(E.TELEGRAPH)
		E.CHASE:
			set_state(E.IDLE)
		E.TELEGRAPH:
			if et < 30:
				dir = to_player().normalized() if to_player().length() > 1.0 else dir
			aim = dir
			if et >= 36:
				charge_px = 0.0
				Sfx.play("swing1")
				set_state(E.ATTACK)
		E.ATTACK:
			var step := 520.0 / 60.0
			var r := move(dir.x * step, dir.y * step)
			charge_px += step
			hit_body(1)
			if bool(r[2]) or bool(r[3]):
				stunned = true
				world.shake(4.0, 8)
				world.spawn_vfx("dust", Vector2(px, py), {})
				Sfx.play("clank")
				set_state(E.RECOVER)
			elif et >= 52 or charge_px >= 448.0:
				stunned = false
				set_state(E.RECOVER)
		E.RECOVER:
			var dur := 60 if stunned else 40
			if et >= dur:
				stunned = false
				cooldown = 90
				set_state(E.IDLE)

func _wander() -> void:
	wander_t -= 1
	if wander_t <= 0:
		wander_t = 40 + rng.randi_n(60)
		if rng.randi_n(3) == 0 or Vector2(px, py).distance_to(home) > 160.0:
			var back := (home - Vector2(px, py))
			wander_v = back.normalized() if back.length() > 8.0 else Vector2.ZERO
		else:
			var a := rand01() * TAU
			wander_v = Vector2.from_angle(a)
	move(wander_v.x * speed / 60.0 * 0.6, wander_v.y * speed / 60.0 * 0.6)
	if wander_v.length() > 0.1:
		aim = wander_v

func draw_greybox_extra(a: float) -> void:
	var f := aim.normalized() if aim.length() > 0.1 else Vector2.RIGHT
	# presas
	var tip := Vector2(0, -body_h) + f * (hurt_r + 4)
	draw_line(tip + f.orthogonal() * 8, tip + f * 10 + f.orthogonal() * 10, Color("#F4E4BB", a), 4)
	draw_line(tip - f.orthogonal() * 8, tip + f * 10 - f.orthogonal() * 10, Color("#F4E4BB", a), 4)
	if est == E.TELEGRAPH:
		var col := Color("#E53C9D", 0.25 + 0.5 * float(et) / 36.0)
		draw_line(Vector2.ZERO, dir * 448.0, col, 8)
		draw_line(dir * 448.0 + dir.orthogonal() * 18, dir * 448.0 - dir.orthogonal() * 18, col, 6)
	if est == E.RECOVER and stunned:
		for i in range(3):
			var ang := float(et) * 0.15 + i * TAU / 3.0
			draw_circle(Vector2(0, -body_h - hurt_r - 10) + Vector2.from_angle(ang) * 14, 4, Color("#EFC15A", a))
