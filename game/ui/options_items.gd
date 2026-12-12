class_name OptionsItems
extends RefCounted
## Itens de opções compartilhados entre título e pausa.

static func _onoff(b: bool) -> String:
	return "Ligado" if b else "Desligado"

static func build() -> Array:
	return [
		{"label": "Música", "value": func() -> String: return "%d%%" % roundi(Settings.music_volume * 100),
			"adjust": func(d: int) -> void: Settings.music_volume = clampf(Settings.music_volume + d * 0.1, 0.0, 1.0); Settings.apply_audio()},
		{"label": "Efeitos sonoros", "value": func() -> String: return "%d%%" % roundi(Settings.sfx_volume * 100),
			"adjust": func(d: int) -> void: Settings.sfx_volume = clampf(Settings.sfx_volume + d * 0.1, 0.0, 1.0); Settings.apply_audio()},
		{"label": "Reduzir tremor de tela", "value": func() -> String: return _onoff(Settings.reduce_shake),
			"adjust": func(_d: int) -> void: Settings.reduce_shake = not Settings.reduce_shake,
			"action": func() -> void: Settings.reduce_shake = not Settings.reduce_shake},
		{"label": "Reduzir flashes", "value": func() -> String: return _onoff(Settings.reduce_flash),
			"adjust": func(_d: int) -> void: Settings.reduce_flash = not Settings.reduce_flash,
			"action": func() -> void: Settings.reduce_flash = not Settings.reduce_flash},
		{"label": "Assistência (metade do dano)", "value": func() -> String: return _onoff(Settings.assist_mode),
			"adjust": func(_d: int) -> void: Settings.assist_mode = not Settings.assist_mode,
			"action": func() -> void: Settings.assist_mode = not Settings.assist_mode},
		{"label": "Tela cheia (F11)", "value": func() -> String: return _onoff(Settings.fullscreen),
			"action": func() -> void: Settings.fullscreen = not Settings.fullscreen; Settings.apply_window(),
			"adjust": func(_d: int) -> void: Settings.fullscreen = not Settings.fullscreen; Settings.apply_window()},
	]
