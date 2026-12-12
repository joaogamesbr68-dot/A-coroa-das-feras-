# Ambiente do estúdio ACF — reconstrução reprodutível (PCM01)

Plataforma validada: Linux x86_64 (Ubuntu 24.04 em container), Python 3.13.18, Godot 4.4.1-stable oficial.
Nenhuma API externa de IA, imagem ou áudio é necessária. Toda arte/áudio é gerada por código local.

## 1. Um comando
```bash
git clone https://github.com/joaogamesbr68-dot/a-coroa-das-feras- acf && cd acf
git checkout desenvolvimento
tools/setup_env.sh            # cria .venv, instala requirements.lock.txt, verifica sistema, baixa Godot se faltar
tools/setup_env.sh --check    # só verifica (exit 0 = pronto para G0–G6)
tools/setup_env.sh --with-templates   # + export templates 4.4.1 (só para o G7; download grande)
```
Se o Godot for baixado para `~/.local/opt/godot-4.4.1`, o script cria `~/.local/bin/godot`. Se esse diretório
não estiver no PATH, exporte `GODOT=~/.local/opt/godot-4.4.1/Godot_v4.4.1-stable_linux.x86_64`. Todas as
ferramentas aceitam `$GODOT`; sem ele usam `godot` do PATH.

## 2. Versões fixadas
| Componente | Versão | Origem / verificação |
|---|---|---|
| Godot | 4.4.1.stable.official.49a5bc7b6 | github.com/godotengine/godot/releases/tag/4.4.1-stable; zip verificado por SHA-512 (SHA512-SUMS.txt do release); binário SHA-256 `54215149d52efb1d653a3dec39d0993587bdf5daa2c56e787b5ee88417fb1339` |
| Renderer | gl_compatibility (OpenGL 3) | roda em llvmpipe/Xvfb e PCs modestos |
| Export templates | 4.4.1.stable | `Godot_v4.4.1-stable_export_templates.tpz` → `~/.local/share/godot/export_templates/4.4.1.stable/` (G7) |
| Python | 3.13.18 (mínimo 3.11) | `requirements.txt` (diretas) e `requirements.lock.txt` (freeze completo) |
| jsonschema / PyYAML / CairoSVG / pillow / numpy | 4.26.0 / 6.0.4 / 2.9.1 / 13.0.0 / 2.5.5 | PyPI |
| libcairo2 (apt) | 1.18 | requerido por CairoSVG |
| xvfb (apt) | 21.1.12 | capturas da engine sem tela (`xvfb-run`) |
| fonts-dejavu-core (apt) | 2.37 | rótulos das pranchas (fallback: fonte padrão do Pillow) |

Sistema (Debian/Ubuntu): `sudo apt-get install -y libcairo2 xvfb fonts-dejavu-core git curl unzip`.

## 3. Comandos de verificação (exit 0 esperado)
```bash
P=.venv/bin/python
$P tools/pcm.py verify                       # integridade do estúdio + kit validate + testes unitários
$P tools/kit.py validate && $P tools/kit.py challenges lint && $P tools/kit.py task check
$P -m unittest discover -s tests/tools -v    # 41 testes das ferramentas
tools/godot_test.sh                          # --import + 6 testes de engine (clone limpo: ~10 s)
$P tools/level_lab.py check levels/temple/T0*.lvl.json
$P tools/dungeon_forge.py validate --count 200 --out reports/level_validation/dungeon_200_rooms.json   # ~2 min
tools/g2_movement_run.sh                     # paridade engine×modelo 11/11 + perfil medido
$P tools/combat_lab.py run                   # 14 cenários de combate na engine
```
Capturas reais da engine (precisam de Xvfb):
`xvfb-run -a -s "-screen 0 1920x1080x24" godot --path game --rendering-driver opengl3 --audio-driver Dummy --resolution 1920x1080 --fixed-fps 60 -- <args>`.

## 4. Particularidades conhecidas do ambiente
- "ALSA ... ERR_CANT_OPEN" no stdout do Godot só indica ausência de placa de som; o Godot cai no driver Dummy. Não é falha.
- Num clone limpo, rode sempre `--import` antes dos testes de engine: sem o cache de `class_name` o `--test` trava. `tools/godot_test.sh` já faz isso (lição L4).
- `game/.godot/` (cache de import) e `.venv/` nunca são versionados.
- Saída de `bash` pode mudar de diretório se um comando falhar dentro de `game/`. Prefira `cd <raiz> && ...` nos scripts.
- As imagens de referência BRV01 (The Swords of Ditto) **não** são versionadas (`references/BRV01/imagens/` no .gitignore). No ambiente original o download delas foi bloqueado pelo proxy (reports/qa/brv01_download_report.json). As concept arts CA01–06 são do usuário, homologadas e versionadas.
- Os subagentes compartilham a cota de uso da conta. Em 2026-12-12 as revisões QA-G1b e QA-G2 foram interrompidas por limite de uso (HTTP 429). Revisões longas devem gravar evidência parcial em disco (reports/qa/independent/<gate>/) para poderem ser retomadas.
