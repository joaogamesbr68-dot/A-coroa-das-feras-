class_name HeroVisual
extends Node2D
## AP01 V4.0 — apresentação animada do herói (atlas gerado por art/src/ap01_v4/build.py).
## Só lê o estado do Player; não altera simulação, colisão, dano nem tempos.
## Direções: side (direita; esquerda = espelho), front (baixo), back (cima).
## Camadas: sombra (_draw deste nó) → corpo (Sprite2D) → rastro do golpe (SlashFX, camada própria).

const ATLAS_V4 := "res://assets/hero/hero_v4.png"
const META_V4 := "res://assets/hero/hero_v4.json"
## TESTE01: com a chave de teste ligada, usa o atlas montado das imagens geradas (art/src/teste01/process.py)
const ATLAS_T01 := "res://assets/teste01/hero_teste01.png"
const META_T01 := "res://assets/teste01/hero_teste01.json"

var meta: Dictionary = {}
var anims: Dictionary = {}
var cell := Vector2i(208, 176)
var pivot := Vector2(104, 156)
var run_cycle_px := 96.0
var sprite: Sprite2D
var slash: HeroSlashFX
var idle_t: int = 0
var idle_loops: int = 0
var run_dist: float = 0.0
var cur_key: String = ""
var cur_frame: int = 0
var flip: bool = false

static func _paths() -> Array:
	if ArtTest.on() and ResourceLoader.exists(ATLAS_T01):
		return [ATLAS_T01, META_T01]
	return [ATLAS_V4, META_V4]

static func available() -> bool:
	var pth := _paths()
	return ResourceLoader.exists(pth[0]) and FileAccess.file_exists(pth[1])

func _init() -> void:
	var pth := _paths()
	var f := FileAccess.open(pth[1], FileAccess.READ)
	meta = JSON.parse_string(f.get_as_text())
	anims = meta["anims"]
	cell = Vector2i(int(meta["cell"][0]), int(meta["cell"][1]))
	pivot = Vector2(float(meta["pivot"][0]), float(meta["pivot"][1]))
	run_cycle_px = float(meta.get("run_cycle_px", 96.0))
	sprite = Sprite2D.new()
	sprite.texture = load(pth[0])
	sprite.centered = false
	sprite.region_enabled = true
	sprite.position = -pivot
	add_child(sprite)
	slash = HeroSlashFX.new()
	add_child(slash)

## ------------------------------------------------------------ seleção de animação a partir do estado
func _view(p: Player) -> Array:
	match p.facing4():
		0: return ["front", false]
		1: return ["back", false]
		2: return ["side", false]
		_: return ["side", true]

func _frame_by_ticks(ticks: Array, t: int) -> int:
	var acc := 0
	for i in ticks.size():
		acc += int(ticks[i])
		if t < acc:
			return i
	return ticks.size() - 1

func update_from(p: Player) -> void:
	var v: Array = _view(p)
	var view: String = v[0]
	flip = v[1]
	var key := ""
	var frame := 0
	var speed := sqrt(p.vx * p.vx + p.vy * p.vy)
	match p.state:
		Player.S.ATTACK:
			key = ("attack1_" if p.attack_idx == 0 else "attack2_") + view
			frame = _frame_by_ticks(anims[key]["ticks"], p.st_t - 1)
		Player.S.DODGE:
			key = "dodge_" + view
			frame = _frame_by_ticks(anims[key]["ticks"], p.st_t - 1)
		Player.S.HURT:
			key = "hurt_" + view
			frame = _frame_by_ticks(anims[key]["ticks"], p.st_t - 1)
		Player.S.CAST:
			key = "cast_" + view
			frame = _frame_by_ticks(anims[key]["ticks"], p.st_t - 1)
		Player.S.DEAD:
			key = "dead_side"
			flip = p.facing_vec().x < -0.1
			frame = _frame_by_ticks(anims[key]["ticks"], p.st_t - 1)
		Player.S.FROZEN:
			key = "idle_" + view
			frame = 0
		_:
			if speed > 24.0:
				## corrida por distância percorrida: o pé de apoio acompanha o chão em qualquer velocidade
				run_dist += speed / 60.0
				key = "run_" + view
				var nr := int(anims[key]["frames"])
				frame = int(floor(run_dist / (run_cycle_px / float(nr)))) % nr
				idle_t = 0
				idle_loops = 0
			else:
				key = "idle_" + view
				var per := int(anims[key]["ticks"][0])
				var n := mini(8, int(anims[key]["frames"]))
				frame = (idle_t / per) % n
				if idle_t > 0 and idle_t % (per * n) == 0:
					idle_loops += 1
				## piscada a cada terceiro ciclo (quadro 8 = quadro 5 de olhos fechados)
				if frame == 5 and idle_loops % 3 == 2 and anims[key]["frames"] > 8:
					frame = 8
				idle_t += 1
	if p.state != Player.S.NORMAL:
		idle_t = 0
	cur_key = key
	cur_frame = frame
	var row := int(anims[key]["row"])
	sprite.region_rect = Rect2(frame * cell.x, row * cell.y, cell.x, cell.y)
	sprite.flip_h = flip
	## i-frames após dano: pisca (mesma regra do herói provisório)
	var blink := p.invuln > 0 and (p.invuln / 4) % 2 == 0
	sprite.modulate = Color(1, 1, 1, 0.45 if blink else 1.0)
	slash.update_from(p, view, flip)
	queue_redraw()

func _draw() -> void:
	## sombra de contato no chão (fica no chão durante o rolamento)
	draw_set_transform(Vector2(0, -1), 0.0, Vector2(1.0, 0.32))
	draw_circle(Vector2.ZERO, 27.0, Color(0.08, 0.06, 0.1, 0.28))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
