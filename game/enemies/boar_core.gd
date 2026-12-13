extends Enemy
## Javali-Cerne (data/enemies/boar_core.json): mini-chefe de M01. Investida tripla com retelegrafia;
## fase 2 (hp <= 7) acrescenta chuva de pedras. Ao cair: cena "miniboss_down" (concede @miniboss_clear).

var dir: Vector2 = Vector2.RIGHT
var charges_left: int = 0
var phase: int = 1
var pattern: String = ""
var rocks: Array = []  ## posições das pedras
var stunned: bool = false
var charge_px: float = 0.0
var pause_t: int = 0
var started: bool = false

func configure() -> void:
	max_hp = int(params.get("hp", 14))
	contact_dmg = 0
	hx = 38.0
	hy = 26.0
	hurt_r = 44.0
	body_h = 40.0
	color = Color("#75442F")

func knock_resist() -> float:
	return 0.0

func is_boss() -> bool:
	return true

func root(_frames: int) -> void:
	pass

func take_hit(dmg: int, from: Vector2, src: String) -> bool:
	if not started:
		return false
	var ok := super.take_hit(dmg, from, src)
	if ok and phase == 1 and hp <= 7 and hp > 0:
		phase = 2
		world.toast.emit("O Javali-Cerne se enfurece!")
	if ok and hp <= 0:
		room.set_flag("room_clear")
		world.start_cutscene("miniboss_down", {"length": 90})
	return ok

func think() -> void:
	if not started and GameState.has_flag("miniboss_clear"):
		alive = false
		room.set_flag("room_clear")
		room.remove_entity(self)
		return
	if not started:
		if dist_player() < 7.0 * 64.0:
			started = true
			engaged = true
			pause_t = 60
			world.toast.emit("Javali-Cerne")
		return
	match est:
		E.IDLE, E.CHASE:
			pause_t -= 1
			aim = to_player().normalized()
			if pause_t <= 0:
				if phase == 2 and rng.randi_n(3) == 0:
					pattern = "rocks"
					rocks = []
					for i in range(3):
						var off := Vector2.from_angle(rand01() * TAU) * (rng.randi_n(80) as float)
						rocks.append(Vector2(player().px, player().py) + off)
				else:
					pattern = "charge"
					charges_left = 3
				set_state(E.TELEGRAPH)
		E.TELEGRAPH:
			var tel := 50 if pattern == "rocks" else (40 if charges_left == 3 else 30)
			if pattern == "charge" and et < tel - 6:
				dir = to_player().normalized() if to_player().length() > 1.0 else dir
				aim = dir
			if et >= tel:
				charge_px = 0.0
				if pattern == "charge":
					Sfx.play("swing3")
				set_state(E.ATTACK)
		E.ATTACK:
			if pattern == "rocks":
				if et == 1:
					world.shake(6.0, 10)
					Sfx.play("clank")
				for r: Vector2 in rocks:
					hit_circle(r, 48.0, 1)
				if et >= 10:
					pause_t = (45 + rng.randi_n(16)) if phase == 2 else (60 + rng.randi_n(21))
					set_state(E.RECOVER)
			else:
				var step := 600.0 / 60.0
				var rr := move(dir.x * step, dir.y * step)
				charge_px += step
				hit_body(1)
				if bool(rr[2]) or bool(rr[3]) or et >= 60:
					charges_left -= 1
					if bool(rr[2]) or bool(rr[3]):
						world.shake(5.0, 8)
						world.spawn_vfx("dust", Vector2(px, py), {})
						Sfx.play("clank")
					if charges_left > 0:
						set_state(E.TELEGRAPH)
					else:
						stunned = true
						set_state(E.RECOVER)
		E.RECOVER:
			var dur := 90 if stunned else 40
			if et >= dur:
				stunned = false
				pause_t = (45 + rng.randi_n(16)) if phase == 2 else (60 + rng.randi_n(21))
				set_state(E.IDLE)

func _draw() -> void:
	if est == E.TELEGRAPH and pattern == "rocks":
		for r: Vector2 in rocks:
			draw_ground_ring(r, 48.0, Color("#E53C9D"), 0.1 + 0.3 * float(et) / 50.0)
	if est == E.ATTACK and pattern == "rocks":
		for r: Vector2 in rocks:
			draw_ground_ring(r, 48.0, Color("#9A9892"), 0.8)
	super._draw()

func draw_greybox_extra(a: float) -> void:
	var c := Vector2(0, -body_h)
	var f := aim.normalized() if aim.length() > 0.1 else Vector2.RIGHT
	var glow := 0.5 + 0.5 * sin(float(world.tick_count) * (0.3 if est == E.TELEGRAPH else 0.08))
	draw_circle(c + Vector2(0, -hurt_r * 0.5), 12, Color("#EFC15A", a * (0.5 + 0.5 * glow)))
	var tip := c + f * (hurt_r + 4)
	draw_line(tip + f.orthogonal() * 12, tip + f * 16 + f.orthogonal() * 16, Color("#F4E4BB", a), 6)
	draw_line(tip - f.orthogonal() * 12, tip + f * 16 - f.orthogonal() * 16, Color("#F4E4BB", a), 6)
	if est == E.TELEGRAPH and pattern == "charge":
		draw_line(Vector2.ZERO, dir * 1152.0, Color("#E53C9D", 0.3 + 0.4 * float(et) / 40.0), 10)
	if est == E.RECOVER and stunned:
		for i in range(3):
			var ang := float(et) * 0.15 + i * TAU / 3.0
			draw_circle(c + Vector2(0, -hurt_r - 14) + Vector2.from_angle(ang) * 18, 5, Color("#EFC15A", a))
