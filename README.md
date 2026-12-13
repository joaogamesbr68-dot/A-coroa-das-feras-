# A Coroa das Feras — VS01 (em desenvolvimento)

Aventura de ação 2D top-down em Godot 4.4.1 (GDScript tipado). A arte e o áudio são originais e gerados por código a partir de fontes editáveis (SVG/JSON).
Desenvolvimento conduzido pelo estúdio **ACF_KIT_GAME_AI_2D_V1.0** (Claude Code), com gates G0–G7.

**Estado atual:** **MP01 — mínimo protótipo jogável** disponível (vila → bosque → mini-chefe → templo por seed → Cerva → portão; vitória, derrota e reinício), com arte provisória por código. A fatia vertical VS01 segue em produção.

## Jogar agora (MP01)
- **Pelo Godot 4.4.1:** importe `game/project.godot` e pressione F5 (ou `godot --path game`).
- **Executável:** `godot --headless --path game --export-release "Windows Desktop" ../build/windows/ACoroaDasFeras.exe` (presets em `game/export_presets.cfg`; requer os export templates 4.4.1: `tools/setup_env.sh --with-templates`).
- Controles, percurso, vitória/derrota e limitações: [`docs/MP01_COMO_JOGAR.md`](docs/MP01_COMO_JOGAR.md) · teste de aceitação (partida completa jogada por bot no engine): `tests/mp01/run_playthrough.sh 7`.
Gates e evidências: [`data/gate_status.json`](data/gate_status.json) · checkpoint operacional: [`docs/pcm/CHECKPOINT.md`](docs/pcm/CHECKPOINT.md).

## Retomar o desenvolvimento (PCM01)
Branch de trabalho: **`desenvolvimento`**. Protocolo: [`docs/pcm/PCM01.md`](docs/pcm/PCM01.md).
```bash
git clone https://github.com/joaogamesbr68-dot/a-coroa-das-feras- acf && cd acf && git checkout desenvolvimento
tools/setup_env.sh                       # .venv + Godot 4.4.1 oficial (verificado por SHA)
.venv/bin/python tools/pcm.py verify     # integridade do estúdio
.venv/bin/python tools/pcm.py status     # posse da branch, gates, próximo passo
```
Ambiente e versões: [`docs/pcm/AMBIENTE.md`](docs/pcm/AMBIENTE.md). Regras do estúdio: [`CLAUDE.md`](CLAUDE.md).

## Estrutura
`game/` projeto Godot · `tools/` CLIs (validador de níveis, solver, gerador do templo, laboratórios de movimento/combate, forja de assets) · `levels/` salas em JSON · `data/` parâmetros, gates, contratos · `docs/` GDD, art bible, decisões, lições, PCM01 · `tests/` testes e fixtures · `reports/` logs e evidências · `references/CA/` concept arts homologadas do projeto · `.claude/` 15 agentes e 40 skills do estúdio.
