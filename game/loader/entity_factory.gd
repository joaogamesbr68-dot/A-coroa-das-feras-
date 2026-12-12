class_name EntityFactory
extends RefCounted
## Cria a entidade de runtime para cada registro do .lvl.json.

const ENEMY_SCRIPTS := {
	"boar": "res://enemies/boar.gd",
	"sprout": "res://enemies/sprout.gd",
	"moth": "res://enemies/moth.gd",
	"stone_guardian": "res://enemies/stone_guardian.gd",
	"boar_core": "res://enemies/boar_core.gd",
	"cerva": "res://enemies/cerva.gd",
	"dummy": "res://enemies/dummy.gd",
}

static func create(d: Dictionary) -> Entity:
	var t := str(d.get("type", ""))
	match t:
		"enemy", "boss":
			var k := str(d.get("params", {}).get("kind", "dummy"))
			var path: String = ENEMY_SCRIPTS.get(k, ENEMY_SCRIPTS["dummy"])
			if not ResourceLoader.exists(path):
				path = ENEMY_SCRIPTS["dummy"]
			var scr: GDScript = load(path)
			return scr.new() as Entity
		"":
			return null
		_:
			return WorldObject.new()
