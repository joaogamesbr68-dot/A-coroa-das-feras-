# QA-G1b — Re-revisão independente do G1 (qa-regressao)

**Status: EM ANDAMENTO** (iniciado 2026-12-12; revisor novo, instância sem autoria)

Commit do contrato: `2729776` (cópia limpa em `reports/qa/independent/G1b/tmp/clean`, via `git archive`).
Logs desta revisão: `reports/qa/independent/G1b/logs/r2/` (os logs em `logs/` na raiz são da tentativa interrompida e NÃO foram usados como evidência).

## Etapas
- [x] 0. Preparação da cópia limpa (`logs/r2/00_prep.log`)
- [~] 1. Pirâmide básica (kit, unittest, godot_test.sh, level_lab check, dungeon_forge validate)
- [ ] 2. Achados anteriores (B1–B3, R1, R2, R5, R6, R7, R10, R11, R13)
- [ ] 3. Divergências D1–D9
- [ ] 4. Novos negativos (inclui mudanças G3 do solver)
- [ ] 5. Veredito

## Resultados parciais
### Etapa 1 (parcial) — pirâmide na cópia limpa 2729776
| Comando (cwd = tmp/clean) | Exit | Resultado | Log |
|---|---|---|---|
| `python tools/kit.py validate` / `challenges lint` / `task check` | 0/0/0 | PASS | logs/r2/01_piramide_kit_unittest.log |
| `python -m unittest discover -s tests/tools -q` | 0 | PASS 46/46 (18,7 s) | idem |
| `tools/godot_test.sh` (sem `game/.godot`, = clone novo) | 0 | PASS 6/6 em 7 s | logs/r2/02_godot_test_clean.log |
| `tools/godot_test.sh --only nao_existe_xyz` | 1 | NOT_RUN (correto) | logs/r2/03_R2_R6_engine_negativos.log |
| cópia mutante com erro de sintaxe no autoload `game_state.gd` → `tools/godot_test.sh` | 1 | "FAIL: erro de script no import" (correto, não trava) | idem |

| `python tools/level_lab.py check levels/lab/* levels/temple/* examples/*` | 0 | PASS 11/11 (inclui T01–T08) | logs/r2/04_level_lab_check.log |
| `check` nas cópias de runtime `game/levels/*/*` | 1 | esperado: 2 negativos NEG_QA_* sincronizados reprovam; demais PASS | idem |
| `python tools/dungeon_forge.py validate --count 200 --start-seed 0` | 0 | PASS [estrutural+salas] 200/200, 200 layouts, 12 ordens, T07 95 / T03 105, 1m46s | logs/r2/05_dungeon_validate_200.log |

### Etapa 2/3 (parcial) — solver nas fixtures próprias r2 (`fixtures/r2/`, gerador `gen_fixtures.py`)
Log: logs/r2/06_level_lab_fixtures_r2.log. B1, B1b, B2, B3 e R1 (emparedado) reprovam com exit 1; R1 alcançável passa com `SUPOSIÇÕES` no stdout.
Solver PASS (exit 0) em D1, D2, D2n, D3, D4, D5 e D6: contraprova na engine em andamento.

### Contraprova na engine (cópia `tmp/clean_raw` = 2729776 + fixtures r2 em `game/levels/fixtures`)
Logs: logs/r2/08_engine_contraprova.log (fixtures) e logs/r2/09_engine_templo_T01.log (sala de templo T01, seed 1, flip=1). Script: fixtures/r2/run_engine.sh. Eventos: tmp/events_r2/.
| Caso | Solver | Engine (autopiloto) | Leitura |
|---|---|---|---|
| D1 placa sem trava adjacente à porta (rota do solver) | PASS exit 0 | FAIL exit 1: "move_E não concluiu (jogador em (3,2))"; 30 eventos plate/gate_open (porta abre e fecha, jogador oscila) | divergência confirmada |
| D2 clear=flag + saída `requires: room_clear` | PASS 0 | FAIL 1: "rota terminou sem disparar saída (5,2)" | confirmada |
| D2c controle: porta (não saída) `requires: room_clear` | PASS 0 | PASS 0 | porta usa `room.is_clear()`; saída e ponte usam `has_flag("room_clear")` |
| D2n clear ausente + saída `room_clear` | PASS 0 | FAIL 1 | confirmada (none também) |
| D3 clear ausente + ponte `room_clear` | PASS 0 | FAIL 1: preso em (2,2) diante da água | confirmada |
| D4 portal + clear por placa sem trava | PASS 0 | FAIL 1: chega ao portal (7,2) sem disparo | confirmada |
| B1 saída com flag sem produtor (rota manual) | FAIL 1 | FAIL 1 | coerente |
| B2 porta de 2 células (rota manual pela 2ª célula) | FAIL 1 | FAIL 1: bloqueado em (4,3) | coerente |
| D7 chave atrás da porta, 1 célula (rota manual sem chave) | FAIL 1 | **PASS 0**, nenhum `gate_open`: a porta nunca esteve fechada | engine sem mecânica de chave |
| D7b idem, 2 células | FAIL 1 | **PASS 0** | idem: não depende da 2ª célula |
| N4 alavanca em bolsão selado, vizinha diagonal (quina) | FAIL 1 | **PASS 0**: evento `lever` no tick 77 a partir de (4,2), atravessando a quina | engine interage através de parede |
| T01 controle (original: alavanca e depois socket W) | — | PASS 0: "saída -> T04" | rota válida |
| D4b T01 com clear por placa by:any latch:false | (abaixo) | FAIL 1: preso em (1,8) diante do socket W trancado | D4 também afeta sockets do G3 |
| N1 T01 com socket E em x=27 (fora da borda) | (abaixo) | FAIL 1: chega a (0,8) e (2,8) sem transição | socket fora da borda não dispara |

### Achados anteriores — reexecução (parcial; tabela final na seção de veredito)
- B1/B1b/B2/B3/R1: solver reprova as reconstruções próprias (log 06); engine coerente em B1/B2 (log 08).
- R2: `tools/godot_test.sh` 6/6 a partir de cópia sem `.godot`; autoload quebrado → exit 1 sem travar (logs 02, 03).
- R5: RGBA, JPEG, cinza, brilho, 50%, miniatura 64×80, espelho horizontal, atlas com sidecar e `asset_forge atlas` de cópia reduzida reprovam (log 11). Continuam passando: espelho vertical, rot180, rot90, recortes centrais (até 95% escapa em 5/6 CAs; dist 40–51 > limiar 40) e atlas sem sidecar → D8/D9.
- R6: `replay-all` vazio/0 rotas → NOT_RUN exit 1; `--count 0` → exit 2; `verify` pasta inexistente → 2, vazia → NOT_RUN 1; `--only` → NOT_RUN 1 (logs 03, 11, 13). `replay-all` agora é recursivo (rota em subpasta contada).
- R7: Insígnia em V01, reward_node sem trava e P01 aberto reprovam; grafo sem `nodes` → exit 1 com mensagem (log 13). `save_reload_keeps_victory` continua sendo serialização JSON (limite declarado no docstring; o save real é testado no engine).
- R10: nível incompleto → exit 1 com erros de schema; SVG malformado → FAIL tratado exit 1 (log 13).
- R11: `reports/qa/g1b_cli.log` tem 35 comandos/35 exits, sem truncamento; porém foi gerado em 98936e7 + árvore suja (pré-G3) e está desatualizado para 2729776 (ex.: diz "salas NOT_RUN").
- R13: órfãos em `game/levels` e `game/data` detectados; CA re-encodada em `game/assets` detectada; CA espelhada na vertical passa (D8) (log 12).
- preview/replay/redundancy funcionam (log 14; preview aberto: legenda e letras por tipo).

### Etapa 3 (parcial) — D1–D9 com reprodução própria
| D | Status | Reprodução mínima (fixture r2) | Solver | Engine/ferramenta |
|---|---|---|---|---|
| D1 | CONFIRMADA | R2_D1_PLATE_ADJ_DOOR: placa by:any latch:false em (3,2), porta em (4,2) | PASS 0 | FAIL 1 (porta abre/fecha 30×, jogador oscila em (3,2)) |
| D2 | CONFIRMADA | R2_D2_EXIT_RC_FLAG: clear=flag por alavanca, saída `requires: room_clear`; R2_D2n (clear ausente) | PASS 0 / PASS 0 | FAIL 1 / FAIL 1; controle R2_D2c (porta) PASS |
| D3 | CONFIRMADA | R2_D3_BRIDGE_RC_NONE: ponte `requires: room_clear`, sem clear | PASS 0 | FAIL 1 (parado diante da água) |
| D4 | CONFIRMADA (+ variante G3) | R2_D4_PORTAL_PLATE; tpl_D4b/T01 (clear por placa sem trava) | PASS 0; T01 12/12 pares PASS; dungeon_forge `--templates` 20/20 PASS | FAIL 1 nos dois (portal sem disparo; socket W trancado) |
| D5 | CONFIRMADA (só solver; engine NOT_RUN) | R2_D5_FLYER_WALLED: `flyer:true` cercado por paredes | PASS 0 com SUPOSIÇÕES | NOT_RUN: em 2729776 só existe `dummy.gd`; `flyer` da engine é variável do script, nunca lida de `params` |
| D6 | CONFIRMADA | R2_D6_ONE_SOCKET: 1 socket SOBRE parede, spawn isolado, sem saída/goal | PASS 0 `states=-` (nenhum solve executado) | — |
| D7 | CONFIRMADA, causa mais ampla | R2_D7_KEY_1CELL e R2_D7b_KEY_2CELL | FAIL 1 (correto) | PASS 0 sem chave, nenhum `gate_open`: a engine não implementa `key`/`requires_item` |
| D8 | CONFIRMADA | CA01 espelhada na vertical (e rot180) | asset_forge/asset_sync verify PASS 0 | dist dHash 112–122 (limiar 40) |
| D9 | CONFIRMADA (mais grave que o anotado) | crop 90/75/50, rot90, atlas sem sidecar; recorte de 95% escapa em 5/6 CAs | verify PASS 0 | risco G5 parcialmente registrado em decisions.md (só "recorte dentro de imagem maior") |

### Etapa 4 (parcial) — novos negativos independentes
| N | Alvo | Fixture | Resultado |
|---|---|---|---|
| N1 | G3 sockets (check/solve_level/dungeon_forge) | tpl_N1/T01: socket E em x=27 (fora da borda) | check PASS; solve 12/12 PASS; dungeon_forge `--templates` 20/20 PASS; engine FAIL (nenhuma transição em (2,8)/(0,8)) |
| N2 | G3 goal+return | tpl_N2/T08: baú emparedado + `goal: {"flag": [...]}` (typo); tpl_N2b: `goal.flags: []` | solve PASS nos 3 `goal+return`; controle tpl_N2c (goal correto) FAIL |
| N3 | G3 `--templates` | tpl_N3/t08.lvl.json (minúsculo); pasta-mãe `tests/fixtures/temple_neg` | (em execução) |
| N4 | solver×engine: interação | R2_N4_LEVER_CORNER: alavanca em bolsão selado, vizinha só na diagonal | solver FAIL 1; engine PASS 0 (alavanca puxada através da quina) |
| N5 | solver×engine: legenda | R2_N5_LEGEND_SOLID: parede `X` com `legend {"X":"solid"}` | solver FAIL 1; engine PASS 0 (loader só conhece `#TRWH`) |
