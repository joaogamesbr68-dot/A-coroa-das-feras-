class_name Entity
extends Node2D
## Base de tudo que vive na sala. Posição de simulação em float64 (px, py) = ponto dos pés.
## A posição do Node2D é apenas visual (sincronizada após o tick) e serve ao Y-sort.

var world: World = null
var room: Room = null
var eid: String = ""
var kind: String = ""
var params: Dictionary = {}
var px: float = 0.0
var py: float = 0.0
var hx: float = 18.0   ## meia largura do colisor (pés)
var hy: float = 14.0   ## meia altura do colisor (pés)
var hurt_r: float = 24.0
var body_h: float = 48.0  ## altura do centro do corpo acima dos pés (hurtbox)
var team: int = 2          ## 0 jogador, 1 inimigo, 2 neutro
var hp: int = 1
var max_hp: int = 1
var alive: bool = true
var invuln: int = 0
var flash: int = 0
var solid_object: bool = false  ## ocupa a célula (bloqueia movimento)
var cell: Vector2i = Vector2i.ZERO

func setup(p_world: World, p_room: Room, d: Dictionary) -> void:
	world = p_world
	room = p_room
	eid = str(d.get("id", ""))
	kind = str(d.get("type", ""))
	params = d.get("params", {})
	cell = Vector2i(int(d.get("x", 0)), int(d.get("y", 0)))
	px = (cell.x + 0.5) * Room.TILE
	py = (cell.y + 0.5) * Room.TILE
	sync_visual()

func tick() -> void:
	pass

func sync_visual() -> void:
	position = Vector2(px, py)

func body_center() -> Vector2:
	return Vector2(px, py - body_h)

func take_hit(_dmg: int, _from: Vector2, _src: String) -> bool:
	return false

func interact(_by: Entity) -> bool:
	return false

func can_interact() -> bool:
	return false

func interact_prompt() -> String:
	return ""

func is_boss() -> bool:
	return false

func snapshot() -> Dictionary:
	return {"id": eid, "type": kind, "x": snappedf(px, 0.001), "y": snappedf(py, 0.001), "hp": hp, "alive": alive}
