extends Enemy
## Broto saltador (data/enemies/sprout.json): marca o ponto de pouso, salta e fere em raio 40 ao aterrissar.

var land: Vector2 = Vector2.ZERO
var start: Vector2 = Vector2.ZERO
const HOP_FRAMES := 20

func configure() -> void:
	max_hp = int(params.get("hp", 2))
	contact_dmg = 0
	hx = 16.0
	hy = 14.0
	hurt_r = 20.0
	body_h = 22.0
	aggro = 5.0 * 64.0
	color = Color("#8DB65B")

func knock_resist() -> float:
	return 0.0

func think() -> void:
	if cooldown > 0:
		cooldown -= 1
	match est:
		E.IDLE, E.CHASE:
			if cooldown == 0 and dist_player() <= aggro and player().alive and request_token():
				engaged = true
				var v := to_player()
				land = Vector2(px, py) + (v.normalized() * minf(v.length(), 128.0) if v.length() > 1.0 else Vector2.ZERO)
				set_state(E.TELEGRAPH)
		E.TELEGRAPH:
			if et >= 33:
				start = Vector2(px, py)
				Sfx.play("dodge")
				set_state(E.ATTACK)
		E.ATTACK:
			if et <= HOP_FRAMES:
				var t := float(et) / HOP_FRAMES
				var tgt := start.lerp(land, t)
				move(tgt.x - px, tgt.y - py)
			else:
				if et == HOP_FRAMES + 1:
					world.spawn_vfx("dust", Vector2(px, py), {})
					world.shake(2.0, 4)
				hit_circle(Vector2(px, py), 40.0, 1)
				if et >= HOP_FRAMES + 6:
					set_state(E.RECOVER)
		E.RECOVER:
			if et >= 30:
				cooldown = 70
				set_state(E.IDLE)

func _draw() -> void:
	if est == E.TELEGRAPH:
		draw_ground_ring(land, 40.0, Color("#E53C9D"), 0.10 + 0.25 * float(et) / 33.0)
	if est == E.ATTACK and et <= HOP_FRAMES:
		draw_ground_ring(land, 40.0, Color("#E53C9D"), 0.35)
	super._draw()

func draw_greybox_extra(a: float) -> void:
	var lift := 0.0
	if est == E.ATTACK and et <= HOP_FRAMES:
		lift = sin(PI * float(et) / HOP_FRAMES) * 40.0
	var top := Vector2(0, -body_h - hurt_r - lift)
	draw_colored_polygon(PackedVector2Array([top, top + Vector2(-22, -14), top + Vector2(-6, 4)]), Color("#BCD16C", a))
	draw_colored_polygon(PackedVector2Array([top, top + Vector2(22, -14), top + Vector2(6, 4)]), Color("#BCD16C", a))
	if est == E.TELEGRAPH:
		draw_arc(Vector2(0, -body_h), hurt_r + 6, 0, TAU, 20, Color("#E53C9D", 0.8), 3)
