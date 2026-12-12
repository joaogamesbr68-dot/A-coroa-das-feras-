# Handoff
Estado detalhado e próximo procedimento: **docs/pcm/CHECKPOINT.md** (PCM01). Resumo:
- Gates: G0 NEEDS_HUMAN_REVIEW (paleta v1.1/escala); G1 FAIL aguardando re-revisão (remediação G1b feita, QA-G1b interrompida por limite de uso); G2 técnico feito (paridade 11/11, combate 14/14), QA-G2 interrompida, falta relatório + humano; G3 WIP (T01–T08 validados no solver, 200/200 seeds com salas); G4–G7 NOT_RUN.
- Repositório: github.com/joaogamesbr68-dot/a-coroa-das-feras-, branch `desenvolvimento` (posse em docs/pcm/lock.json via tools/pcm.py).
- Ambiente: `tools/setup_env.sh` (Godot 4.4.1-stable oficial verificado por SHA, .venv com requirements.lock.txt); detalhes em docs/pcm/AMBIENTE.md. Capturas engine: `xvfb-run -a -s "-screen 0 1920x1080x24" godot --path game --rendering-driver opengl3`.
- Comandos: `.venv/bin/python tools/pcm.py verify`, `.venv/bin/python tools/kit.py validate`, `.venv/bin/python -m unittest discover -s tests/tools -v`, `tools/godot_test.sh`.
- Próxima ação: relançar QA-G1b e QA-G2 (revisores independentes) e concluir G3 (catálogo de inimigos/desafios, level_plan, revisão fria).
