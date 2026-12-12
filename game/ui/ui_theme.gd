class_name UiTheme
extends RefCounted
## Fonte e cores de UI. Fonte OFL empacotada em res://assets/fonts (se existir), senão fonte padrão.

static var _font: Font = null

static func font() -> Font:
	if _font != null:
		return _font
	for p: String in ["res://assets/fonts/ui_font.ttf", "res://assets/fonts/ui_font.otf"]:
		if ResourceLoader.exists(p):
			_font = load(p)
			return _font
	_font = ThemeDB.fallback_font
	return _font
