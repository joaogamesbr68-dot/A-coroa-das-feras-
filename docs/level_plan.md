# VS01 — plano de níveis (G3)

Vila V01 → bosque B01 → mini-chefe M01 → templo (6 salas por seed) → retorno a B01 → portão P01. Segredos opcionais: B02 no bosque e T08 no templo. T07 substitui T03 conforme a seed. Não construir mapas R2–R5 (escopo VS01).

Fontes de verdade: `data/world_graph.json` (mundo), `data/dungeon_blueprint.json` (regras de ordem), `levels/temple/T01–T08.lvl.json` (templates), `data/challenges/*.json` (desafios, com geometria medida por `tools/level_metrics.py`), `data/enemies/*.json` + `data/encounter_rules.json` (inimigos, verificados por `tools/enemy_catalog.py`). Os números abaixo vêm dessas fontes e dos relatórios citados; se divergirem, vale a fonte.

## 1. Mundo (fixo)
| Nó | Papel | Requer | Concede | Estado |
|---|---|---|---|---|
| V01 Vila | início, 5 NPCs, promessa do portão | — | — | greybox no G4 |
| B01 Bosque | hub; portão de raízes P01 visível desde a 1ª passagem | — | — | greybox no G4 |
| B02 Segredo do bosque | opcional, baú heart_container | — | — | greybox no G4 |
| M01 Clareira do Javali-Cerne | mini-chefe (`data/enemies/boar_core.json`); saída norte só com `@miniboss_clear` | — | `miniboss_clear` | greybox no G4 |
| TEMPLE | 6 salas por seed (abaixo) | `miniboss_clear` | `insignia_passagem` (só na libertação, T06) | templates prontos |
| P01 Portão de raízes | fim da VS01 | `insignia_passagem` | — | greybox no G4 |

`world_validator check` PASS (`reports/level_validation/world.json`): P01 bloqueado antes e alcançável depois; recompensa só na libertação.

## 2. Templos: templates (30×17 tiles, sockets N/S/E/W)
| Sala | Função | Desafio | Intensidade | Clear | Inimigos | Quadrado livre | Medidas-chave (passos de tile da entrada S) | Solver |
|---|---|---|---|---|---|---|---|---|
| T01 Vestíbulo | teach | switch_intro | 1 | flag `lever_vestibulo` | — | 8 | alavanca 10 | PASS 12 pares |
| T02 Câmara de pressão | reinforce | block_plate | 2 | flag `plate_main` (latch) | — | 8 | placa 26; reset_in 14; reset_out 9 | PASS 12 pares (52 s) |
| T03 Galeria de espinhos | combine | mixed_encounter | 3 | enemies | 2 javalis, 1 broto | 7 | 14 espinhos (período 120, fases alternadas, aviso 30 q) | PASS 12 pares (combate suposto) |
| T04 Ponte do santuário | twist | switch_bridge | 2 | flag `selo_santuario` | — | 7 | alavanca 13; selo 35 só com ponte (inalcançável com ponte baixada) | PASS 12 pares |
| T05 Recanto de repouso | rest | checkpoint | 1 | none | — | 9 | checkpoint 7; placa 10 | PASS 12 pares |
| T06 Santuário da Cerva | boss | guardian | 4 | boss | Cerva | 12 | Cerva 8; portal 11 | PASS 16 (12 pares + 4 →portal; combate suposto) |
| T07 Sala de raízes | combine (alt. de T03) | mixed_encounter | 3 | enemies | 2 mariposas, 1 guardião | 6 | 3 faixas de raízes | PASS 12 pares (combate suposto) |
| T08 Câmara de oferendas | secret (opcional) | optional_chest | 1 | none | — | 6 | baú 12; só sockets S/E/W | PASS 9 (6 pares + 3 objetivo+retorno) |

Evidência: `reports/level_validation/temple/solve/temple_solve.log` (8/8 exit 0) e `T0x.json`; pranchas `reports/level_validation/temple/temple_templates{,_flip}.png`; geometria `reports/level_validation/challenges_check.json`; negativos `tests/fixtures/temple_neg/` (4 reprovam). Uma ideia por sala: cada template tem um único desafio do catálogo.

## 3. Ordem por seed e curva de intensidade
Regras (`data/dungeon_blueprint.json`): T01 primeiro; T06 último; T05 imediatamente antes de T06; T01 antes de T02 e de T04; T03 **ou** T07 (alternativa); T08 opcional, acoplado a uma sala do meio e sempre retornável.

`dungeon_forge validate --count 200` (`reports/level_validation/dungeon_200_rooms.log`): 200/200 PASS, 200 layouts distintos, 12 ordens; T03 em 105 seeds e T07 em 95; T08 hospedado por T04 (69), T02 (63), T07 (36), T03 (32).

| Formato da curva | Seeds | Leitura |
|---|---|---|
| 1 · 2 · 2 · 3 · 1 · 4 | 79 | sobe devagar, combate logo antes do descanso |
| 1 · 2 · 3 · 2 · 1 · 4 | 74 | pico de combate no meio, puzzle de alívio |
| 1 · 3 · 2 · 2 · 1 · 4 | 47 | combate logo após o vestíbulo (combate já foi ensinado no bosque e no M01) |

Toda seed termina em descanso (1) → chefe (4). O pico nunca precede outra sala de combate: só há uma sala de combate comum por seed.

## 4. Inimigos e encontros
Catálogo e regras: `data/enemies/*.json`, `data/encounter_rules.json`; `enemy_catalog lint` PASS (`reports/level_validation/enemy_catalog_lint.json`). Todo ataque tem fuga verificada contra o herói medido no G2 (320 px/s, aceleração 2400 px/s², esquiva 160 px, 12 i-frames, colisor 36×28) com 15 q de reação.
- Fichas de agressão: no máximo 2 inimigos em telegrafia/ataque ao mesmo tempo (guardião e chefes custam 2).
- Inimigos a ≥ 5 tiles (Chebyshev) de todas as entradas da sala.
- Telegrafia: básicos 18–36 q (0,3–0,6 s); elite, mini-chefe e chefe até 60 q.
- Dano só em quadros ativos (sem dano por contato fora do ataque).
- A raiz da Insígnia afeta só básicos; nunca mini-chefe nem chefe.
- A Cerva é libertada, não morta; o pisão do centro exige esquiva (decisão registrada em `docs/decisions.md`).

Valores são **hipóteses** (status HIPOTESE). Medição e ajuste na engine com `combat_lab` no G4, quando os scripts `game/enemies/*.gd` existirem.

## 5. Ritmo e duração (hipótese a medir no G4/G7)
| Trecho | Estimativa |
|---|---|
| V01 vila (NPCs, saída) | 3–5 min |
| B01 bosque + B02 opcional | 3–5 min |
| M01 Javali-Cerne | 2–3 min |
| Templo (6 salas + T08 opcional) | 10–13 min |
| Retorno B01 → P01 | 2 min |
| **Total** | **20–28 min** (alvo 20–30, medido por humano) |

## 6. Pendências para o G4 (não são do G3)
- Greybox de V01, B01, B02, M01 e P01; desafio `root_gate` (status PLANEJADO) em B01.
- Scripts de inimigos e autopiloto de combate; percorrer na engine os pares de sockets dos templates (hoje provados só no solver).
- Replay real do percurso V01→P01 e 200 seeds com salas na engine.
- Ensinar a raiz da Insígnia no retorno ao B01 (javalis enraizáveis antes do portão), sem novo desafio fora do escopo.
