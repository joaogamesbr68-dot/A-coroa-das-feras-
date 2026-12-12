extends Node
## Estado persistente da campanha. Save JSON versionado; escrita .tmp + rename e backup .bak.
## Morte restaura checkpoint com HP cheio sem apagar conquistas (flags permanecem).

const SAVE_VERSION := 1
const GEN_VERSION := "dungeon_forge/1"

var save_path: String = "user://save_slot1.json"
var flags: Dictionary = {}
var hp_max: int = 5
var checkpoint: Dictionary = {"level": "V01", "entry": "spawn"}
var temple_seed: int = -1
var temple_layout: Dictionary = {}
var play_ticks: int = 0
var deaths: int = 0
var new_game_ticks: int = 0
var session_flags: Dictionary = {}  ## flags não persistentes (ex.: diálogos vistos na sessão)

signal flag_changed(name: String)

func reset_new_game(seed: int) -> void:
	flags = {}
	hp_max = 5
	checkpoint = {"level": "V01", "entry": "spawn"}
	temple_seed = seed
	temple_layout = DungeonGen.generate(seed, load_blueprint())
	play_ticks = 0
	deaths = 0
	session_flags = {}

func load_blueprint() -> Dictionary:
	var txt := FileAccess.get_file_as_string("res://data/dungeon_blueprint.json")
	var d: Variant = JSON.parse_string(txt)
	return d if typeof(d) == TYPE_DICTIONARY else {}

func has_flag(f: String) -> bool:
	return flags.has(f)

func set_flag(f: String) -> void:
	if not flags.has(f):
		flags[f] = true
		flag_changed.emit(f)

func clear_flag(f: String) -> void:
	if flags.has(f):
		flags.erase(f)
		flag_changed.emit(f)

func has_insignia() -> bool:
	return flags.has("insignia")

func to_dict() -> Dictionary:
	var fl: Array = flags.keys()
	fl.sort()
	return {"version": SAVE_VERSION, "generator_version": GEN_VERSION, "temple_seed": temple_seed,
		"temple_layout_hash": str(temple_layout.get("hash", "")), "temple_layout": temple_layout,
		"flags": fl, "hp_max": hp_max, "checkpoint": checkpoint, "play_ticks": play_ticks, "deaths": deaths}

func save_game() -> bool:
	var txt := JSON.stringify(to_dict(), "  ")
	var tmp := save_path + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		push_error("save: não abriu %s" % tmp)
		return false
	f.store_string(txt)
	f.close()
	if FileAccess.file_exists(save_path):
		DirAccess.copy_absolute(save_path, save_path + ".bak")
	var err := DirAccess.rename_absolute(tmp, save_path)
	return err == OK

func has_save() -> bool:
	return FileAccess.file_exists(save_path) or FileAccess.file_exists(save_path + ".bak")

## Carrega save; se corrompido tenta o backup. Retorna "" ou mensagem de erro.
func load_game() -> String:
	for p: String in [save_path, save_path + ".bak"]:
		if not FileAccess.file_exists(p):
			continue
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(p))
		var err := _apply(d)
		if err == "":
			return ""
		push_warning("save inválido em %s: %s" % [p, err])
	return "nenhum save válido"

func _apply(d: Variant) -> String:
	if typeof(d) != TYPE_DICTIONARY:
		return "não é objeto JSON"
	if int(d.get("version", -1)) != SAVE_VERSION:
		return "versão incompatível"
	if not d.has("flags") or not d.has("checkpoint"):
		return "campos ausentes"
	var seed := int(d.get("temple_seed", 0))
	var lay: Dictionary = d.get("temple_layout", {})
	## layout persistido: se versão do gerador mudar, mantém o layout salvo (mundo persistente)
	if lay.is_empty() or str(lay.get("generator_version", "")) == "":
		lay = DungeonGen.generate(seed, load_blueprint())
	flags = {}
	for f: Variant in d["flags"]:
		flags[str(f)] = true
	hp_max = int(d.get("hp_max", 5))
	checkpoint = d["checkpoint"]
	temple_seed = seed
	temple_layout = lay
	play_ticks = int(d.get("play_ticks", 0))
	deaths = int(d.get("deaths", 0))
	return ""

func delete_save() -> void:
	for p: String in [save_path, save_path + ".bak", save_path + ".tmp"]:
		if FileAccess.file_exists(p):
			DirAccess.remove_absolute(p)
