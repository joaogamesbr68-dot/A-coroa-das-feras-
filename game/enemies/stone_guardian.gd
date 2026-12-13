extends Enemy
## Guardião de pedra (data/enemies/stone_guardian.json): escudo frontal de 120°, pancada em área,
## fica vulnerável por 50 q depois do golpe. Não é enraizável.

var vulnerable: bool = false

func configure() -> void:
	max_hp = int(params.get("hp", 6))
	contact_dmg = 0
	hx = 28.0
	hy = 22.0
	hurt_r = 34.0
	body_h = 50.0
	speed = 60.0
	aggro = 5.0 * 64.0
	color = Color("#9A9892")

func knock_resist() -> float:
	return 0.1

func root(_frames: int) -> void:
	pass

func accepts_hit(from: Vector2, _src: String) -> bool:
	if vulnerable or est == E.RECOVER:
		return true
	var to_from := (from - Vector2(px, py))
	if to_from.length() < 0.01:
		return true
	# frente = aim; escudo cobre ±60°
	if to_from.normalized().dot(aim.normalized()) > cos(deg_to_rad(60.0)):
		Sfx.play("clank")
		return false
	return true

func think() -> void:
	if cooldown > 0:
		cooldown -= 1
	match est:
		E.IDLE, E.CHASE:
			vulnerable = false
			if player_visible(aggro) or (engaged and dist_player() < 8.0 * 64.0):
				engaged = true
				var v := to_player()
				aim = aim.lerp(v.normalized(), 0.08).normalized()
				if v.length() > 80.0:
					move(aim.x * speed / 60.0, aim.y * speed / 60.0)
				if v.length() < 110.0 and cooldown == 0 and request_token():
					set_state(E.TELEGRAPH)
		E.TELEGRAPH:
			if et >= 45:
				world.shake(6.0, 10)
				world.spawn_vfx("dust", Vector2(px, py), {})
				Sfx.play("clank")
				set_state(E.ATTACK)
		E.ATTACK:
			hit_circle(Vector2(px, py), 96.0, 1)
			if et >= 8:
				vulnerable = true
				set_state(E.RECOVER)
		E.RECOVER:
			if et >= 50:
				vulnerable = false
			if et >= 70:
				cooldown = 120
				set_state(E.IDLE)

func _draw() -> void:
	if est == E.TELEGRAPH:
		draw_ground_ring(Vector2(px, py), 96.0, Color("#E53C9D"), 0.08 + 0.3 * float(et) / 45.0)
	if est == E.ATTACK:
		draw_ground_ring(Vector2(px, py), 96.0, Color("#FFF0CB"), 0.4)
	super._draw()

func draw_greybox_extra(a: float) -> void:
	var c := Vector2(0, -body_h)
	var f := aim.normalized() if aim.length() > 0.1 else Vector2.DOWN
	# escudo frontal (arco claro); some quando vulnerável
	if not vulnerable:
		draw_arc(c, hurt_r + 8, f.angle() - deg_to_rad(60), f.angle() + deg_to_rad(60), 16, Color("#C8C4AB", a), 10)
	else:
		draw_arc(c, hurt_r + 6, 0, TAU, 24, Color("#EFC15A", 0.4 + 0.4 * sin(float(et) * 0.4)), 3)
	if est == E.TELEGRAPH:
		draw_rect(Rect2(c + Vector2(-hurt_r, -hurt_r - 26 - et * 0.3), Vector2(hurt_r * 2, 10)), Color("#79335F", a))
