extends Node
## Preferências do jogador + InputMap (teclado/gamepad, remapeável) + acessibilidade.
## Arquivo: user://settings.json (escrita temporária + rename).

const PATH := "user://settings.json"
const ACTIONS: Array[String] = ["move_left", "move_right", "move_up", "move_down", "attack", "dodge", "interact", "power", "pause"]

var music_volume: float = 0.7
var sfx_volume: float = 0.8
var reduce_shake: bool = false
var reduce_flash: bool = false
var assist_mode: bool = false      ## dano recebido reduzido pela metade (arredondado p/ cima a cada 2 golpes)
var show_hints: bool = true
var fullscreen: bool = false
var key_overrides: Dictionary = {}  ## action -> physical keycode (int)

const DEFAULT_KEYS: Dictionary = {
	"move_left": [KEY_A, KEY_LEFT], "move_right": [KEY_D, KEY_RIGHT],
	"move_up": [KEY_W, KEY_UP], "move_down": [KEY_S, KEY_DOWN],
	"attack": [KEY_J, KEY_Z], "dodge": [KEY_K, KEY_X], "interact": [KEY_E, KEY_C],
	"power": [KEY_L, KEY_V], "pause": [KEY_ESCAPE, KEY_P],
}
const DEFAULT_PADS: Dictionary = {
	"attack": [JOY_BUTTON_X], "dodge": [JOY_BUTTON_B], "interact": [JOY_BUTTON_A],
	"power": [JOY_BUTTON_Y, JOY_BUTTON_RIGHT_SHOULDER], "pause": [JOY_BUTTON_START],
	"move_left": [JOY_BUTTON_DPAD_LEFT], "move_right": [JOY_BUTTON_DPAD_RIGHT],
	"move_up": [JOY_BUTTON_DPAD_UP], "move_down": [JOY_BUTTON_DPAD_DOWN],
}
const DEFAULT_AXES: Dictionary = {
	"move_left": [JOY_AXIS_LEFT_X, -1.0], "move_right": [JOY_AXIS_LEFT_X, 1.0],
	"move_up": [JOY_AXIS_LEFT_Y, -1.0], "move_down": [JOY_AXIS_LEFT_Y, 1.0],
}

func _ready() -> void:
	load_settings()
	apply_input_map()
	apply_audio()

func apply_input_map() -> void:
	for action: String in ACTIONS:
		if InputMap.has_action(action):
			InputMap.erase_action(action)
		InputMap.add_action(action, 0.25)
		var keys: Array = DEFAULT_KEYS[action].duplicate()
		if key_overrides.has(action):
			keys[0] = int(key_overrides[action])
		for k: int in keys:
			var ev := InputEventKey.new()
			ev.physical_keycode = k as Key
			InputMap.action_add_event(action, ev)
		for b: int in DEFAULT_PADS.get(action, []):
			var jb := InputEventJoypadButton.new()
			jb.button_index = b as JoyButton
			InputMap.action_add_event(action, jb)
		if DEFAULT_AXES.has(action):
			var jm := InputEventJoypadMotion.new()
			jm.axis = DEFAULT_AXES[action][0] as JoyAxis
			jm.axis_value = DEFAULT_AXES[action][1]
			InputMap.action_add_event(action, jm)

func key_name(action: String) -> String:
	var k: int = int(key_overrides.get(action, DEFAULT_KEYS[action][0]))
	return OS.get_keycode_string(k as Key)

func rebind(action: String, physical_keycode: int) -> void:
	key_overrides[action] = physical_keycode
	apply_input_map()
	save_settings()

func reset_bindings() -> void:
	key_overrides.clear()
	apply_input_map()
	save_settings()

func apply_audio() -> void:
	for bus_name: String in ["Music", "SFX"]:
		if AudioServer.get_bus_index(bus_name) == -1:
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, bus_name)
			AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Music"), linear_to_db(maxf(music_volume, 0.0001)))
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("SFX"), linear_to_db(maxf(sfx_volume, 0.0001)))

func apply_window() -> void:
	if DisplayServer.get_name() == "headless":
		return
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)

func to_dict() -> Dictionary:
	return {"version": 1, "music_volume": music_volume, "sfx_volume": sfx_volume, "reduce_shake": reduce_shake,
		"reduce_flash": reduce_flash, "assist_mode": assist_mode, "show_hints": show_hints,
		"fullscreen": fullscreen, "key_overrides": key_overrides}

func save_settings() -> void:
	var tmp := PATH + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return
	f.store_string(JSON.stringify(to_dict(), "  "))
	f.close()
	DirAccess.rename_absolute(tmp, PATH)

func load_settings() -> void:
	if not FileAccess.file_exists(PATH):
		return
	var txt := FileAccess.get_file_as_string(PATH)
	var d: Variant = JSON.parse_string(txt)
	if typeof(d) != TYPE_DICTIONARY:
		push_warning("settings.json corrompido; usando padrões")
		return
	music_volume = clampf(float(d.get("music_volume", music_volume)), 0.0, 1.0)
	sfx_volume = clampf(float(d.get("sfx_volume", sfx_volume)), 0.0, 1.0)
	reduce_shake = bool(d.get("reduce_shake", reduce_shake))
	reduce_flash = bool(d.get("reduce_flash", reduce_flash))
	assist_mode = bool(d.get("assist_mode", assist_mode))
	show_hints = bool(d.get("show_hints", show_hints))
	fullscreen = bool(d.get("fullscreen", fullscreen))
	var ko: Variant = d.get("key_overrides", {})
	if typeof(ko) == TYPE_DICTIONARY:
		key_overrides = ko
