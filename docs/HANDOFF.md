# Handoff
Gate atual: G1 (G0 = NEEDS_HUMAN_REVIEW: técnico concluído; paleta v1.1 e escala aguardam aprovação humana).
Ambiente: Godot 4.4.1 em /opt/godot (symlink /usr/local/bin/godot), templates em ~/.local/share/godot/export_templates/4.4.1.stable, venv em .venv (`python -m venv .venv && .venv/bin/pip install -r requirements.txt cairosvg pillow numpy`). Capturas engine: `xvfb-run -a godot --path game --rendering-driver opengl3`.
Comandos: `.venv/bin/python tools/kit.py validate`, `... challenges lint`, `.venv/bin/python -m unittest discover -s tests/tools -v`.
Próxima ação: implementar CLIs G1 (level_lab, dungeon_forge, world_validator, asset_forge) + projeto Godot base.
