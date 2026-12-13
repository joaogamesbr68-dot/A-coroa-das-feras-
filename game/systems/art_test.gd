class_name ArtTest
extends RefCounted
## TESTE01 — arte gerada pelo proprietário (caminho B), ligada só por chave e reversível.
## Liga com "--arte-teste01" na linha de comando ou com acf/arte_teste01=true num override.cfg ao lado do executável.

const DIR := "res://assets/teste01/"

static func on() -> bool:
	if "--arte-teste01" in OS.get_cmdline_user_args() or "--arte-teste01" in OS.get_cmdline_args():
		return ResourceLoader.exists(DIR + "grama.png")
	return bool(ProjectSettings.get_setting("acf/arte_teste01", false)) and ResourceLoader.exists(DIR + "grama.png")

static func tex(name: String) -> Texture2D:
	return load(DIR + name + ".png")
