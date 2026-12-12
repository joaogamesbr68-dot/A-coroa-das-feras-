# CHECKPOINT OPERACIONAL — A Coroa das Feras (PCM01)

Checkpoint: **PCM01-migracao** · 2026-12-12 · branch `desenvolvimento` · autor: instancia-A
O hash do commit deste checkpoint está em `docs/pcm/transfer_report.md` e em `git log -1 origin/desenvolvimento`.
O desenvolvimento foi **pausado em ponto seguro** para a migração. Nenhum trabalho foi descartado.

> Retomada: leia este arquivo inteiro e depois `docs/pcm/PCM01.md`. Em seguida rode `tools/setup_env.sh` e
> `.venv/bin/python tools/pcm.py status`. O próximo procedimento executável está na seção 9.

## 1. Estado dos gates (fonte: data/gate_status.json)
| Gate | Status | Resumo honesto |
|---|---|---|
| G0 | NEEDS_HUMAN_REVIEW | Técnico concluído (preflight, kit validate, CA01–06 analisadas, prancha `art/boards/G0_paleta_escala.png`). **Falta o humano** aprovar a paleta v1.1 e a escala/câmera. |
| G1 | FAIL (aguardando re-revisão) | QA-G1 reprovou (falsos PASS). A remediação G1b foi feita (commit 47e002a). A re-revisão independente **QA-G1b foi interrompida** por limite de uso, sem parecer, e os logs parciais trazem novos achados (seção 5). G1 continua FAIL até um revisor independente aprovar. |
| G2 | NOT_RUN no registro / trabalho técnico feito | Laboratório medido: paridade 11/11, combate 14/14 e capturas. **A revisão QA-G2 foi interrompida** sem parecer. Falta: relatório G2, parecer QA-G2 e aprovação humana do feel. Status-alvo: NEEDS_HUMAN_REVIEW, depois do QA. |
| G3 | NOT_RUN no registro / WIP | 8 templates do templo feitos e validados (check, solver e 200 seeds). Faltam o catálogo de inimigos, a atualização do catálogo de desafios e do level_plan, e a revisão fria independente. |
| G4–G7 | NOT_RUN | Ainda não iniciados. |

## 2. Concluído (com evidência)
- **G0**: `reports/qa/preflight.log`, `reports/qa/g0_kit_cli.log`, `reports/visual_audit/G0_analise_referencias.md`, prancha de paleta/escala.
- **G1 + G1b**: CLIs `level_lab` (check/solve/preview/replay/replay-all/redundancy), `dungeon_forge`, `world_validator`, `asset_forge`, `asset_sync`, `route_engine` e `kit`. Base Godot: loader único, simulação determinística, save, autopiloto e 6 testes de engine. 41 testes unitários. Logs: `reports/qa/g1b_cli.log` (35 comandos, 0 divergentes), `reports/qa/g1b_unittests.log`, `reports/qa/g1b_engine_tests.log`, `reports/level_validation/engine_routes.log` (5/5 rotas na engine e contraprova dos negativos).
- **G2 (técnico)**:
  - `tools/g2_movement_run.sh`: exit 0, paridade engine×modelo 11/11, max_diff 0.
  - `tools/combat_lab.py run`: 14/14.
  - Perfil medido em `data/mechanics_profile.json` e pranchas em `reports/mechanics/captures/` (combo, dodge_spikes, root, corner).
- **G3 (parcial)**:
  - `levels/temple/T01–T08.lvl.json`.
  - `level_lab solve` PASS em todos os pares socket→socket com retorno, mais socket→portal (T06) e objetivo+retorno (T08). T02 leva ~56 s.
  - `dungeon_forge validate --count 200`: 200/200 com salas verificadas (`reports/level_validation/dungeon_200_rooms.{json,log}`).
  - 4 negativos de template reprovam com exit 1 (`tests/fixtures/temple_neg/*`).
  - Pranchas `reports/level_validation/temple/temple_templates{,_flip}.png`, abertas e conferidas.
- **PCM01**: repositório publicado, `tools/setup_env.sh`, `tools/pcm.py`, documentação `docs/pcm/*` e teste de recuperação em clone limpo (`docs/pcm/transfer_report.md`).

## 3. Em andamento (estado exato)
| Item | Estado | Onde |
|---|---|---|
| QA-G1b (re-revisão independente do G1) | interrompida por HTTP 429 (limite de uso) durante a etapa "rodo o level_lab". Fez 18 fixtures, 8 logs e rotas, **sem review.md** | `reports/qa/independent/G1b/`, contrato `data/tasks/QA-G1b.json` (in_progress) |
| QA-G2 (revisão técnica do G2 com mutação) | interrompida por HTTP 429 depois de reproduzir a base. Ia montar o harness de mutação. **Sem review.md** | `reports/qa/independent/G2/`, contrato `data/tasks/QA-G2.json` (in_progress) |
| G3 | templates prontos. Faltam itens da seção 4 | `levels/temple/`, `tools/temple_sheet.py` |

As cópias limpas dos revisores (`tmp/clean*`, `tmp/r5`) **não** foram versionadas. São regeneráveis com `git archive <commit>`.

## 4. Pendente (ordem recomendada)
1. **QA-G1b de novo**, com um revisor independente novo (agente `qa-regressao`, contrato existente). Pode partir dos artefatos parciais, mas deve reproduzir tudo. Achados confirmados → remediação G1c → nova revisão. G1 só vira PASS com parecer independente.
2. **QA-G2 de novo**. Depois escrever `reports/mechanics/G2_relatorio.md` e marcar G2 = NEEDS_HUMAN_REVIEW (feel), com evidências. `data/controller_params.json` ainda declara `source: "estimate"`; trocar para medido só depois da revisão.
3. **G3**:
   - `data/enemies/*.json` com schema: boar, sprout, moth (flyer), stone_guardian, boar_core e cerva. Valores-hipótese na seção 10.
   - Atualizar `data/challenges/*.json` (salas que usam cada desafio, geometria medida, status) e `docs/level_plan.md` (curva de intensidade T01=1, T02=2, T03/T07=3, T04=2, T05=1, T06=4, T08=1).
   - **Revisão fria de design** independente.
   - Marcar o G3 (aprovação humana opcional).
4. **G4**:
   - Greybox de V01 (5 NPCs), B01, B02 (baú heart_container), M01 (Javali-Cerne, saída norte requer @miniboss_clear) e P01.
   - Scripts dos inimigos (`game/enemies/*.gd`; hoje caem no dummy) e autopiloto de combate.
   - Replay real do percurso V01→P01 e 200 seeds. Validar na engine as salas T0x com sockets (hoje só no solver).
   - Excluir `res://levels/fixtures` do export.
5. **G5** arte SVG autoral (auditoria ≥ 24/30, humano). **G6** áudio, VFX, HUD e acessibilidade. **G7** testes, save/reload, export Linux/Windows aberto, README e relatório.

## 5. Problemas identificados (abertos)
**Achados parciais da QA-G1b, não confirmados pelo revisor (logs em `reports/qa/independent/G1b/logs/`):**
| Fixture (reports/qa/independent/G1b/fixtures) | Solver | Engine (autopiloto) | Leitura provável |
|---|---|---|---|
| NEG_QB_PLATE_ADJ_DOOR | PASS | FAIL (preso em (3,2)) | porta de placa `latch:false` adjacente à placa: o solver não modela a porta fechando sobre o jogador (já é regra de design em FORMAT.md, mas o solver deveria reprovar) |
| NEG_QB_EXIT_ROOMCLEAR_FLAG | PASS | FAIL (saída não dispara) | `exit.requires: room_clear` com `clear.type=flag`: semântica divergente entre solver e engine |
| NEG_QB_BRIDGE_ROOMCLEAR_NONE | PASS | FAIL | ponte que requer `room_clear` com `clear.type=none`: divergência |
| NEG_QB_PORTAL_FLAG_NOLATCH | PASS | FAIL | portal + clear por flag de placa sem trava: divergência de latch de `room_clear` |
| NEG_QB_FLYER_WALLED | PASS (combate suposto) | NOT_RUN (sem autopiloto de combate) | voador emparedado tratado como sempre alcançável |
| NEG_QB_KEY_2CELL_DOOR | FAIL | PASS | **falso FAIL**: porta de chave com `cells` de 2 células — o solver é mais restrito que a engine |
| NEG_QB_BLOCK_WATER | FAIL | — | bloco empurrado para a água: verificar semântica da engine |
| R5 (`08_R5_referencias.log`) | — | — | a guarda perceptual pega RGBA/JPEG/cinza/brilho, mas **não** pega espelho vertical nem recortes de 90/75/50% da CA |
| R13 (`05_asset_sync_engine_prep.log`) | — | — | órfãos detectados corretamente (comportamento esperado, não é defeito) |

Impacto nos templates do templo:
- T06 usa portal com `clear.type=boss`.
- T01, T02 e T04 usam `clear.type=flag` com alavanca, placa travante e selo; os sockets trancados abrem por `room.is_clear()`.
- Revalidar todos na engine depois de alinhar a semântica.

**Outros problemas:**
- Salas do templo: sincronizadas em `game/levels/temple/` (faltavam; o teste de recuperação detectou) e carregam na engine (fumaça de 60 ticks, 8/8 REPLAY PASS). Os pares socket→socket ainda não foram percorridos na engine; isso fica para o G4.
- Inimigos boar/sprout/moth/stone_guardian/boar_core/cerva ainda não existem em `game/enemies/` (fallback para dummy).
- `dungeon_forge validate` com salas leva ~2 min (o T02 domina: 24 buscas de ~2,3 s). Aceitável; pode virar cache por hash de template.
- `tools/level_lab.py redundancy` só compara salas da mesma `function`. A semelhança T03/T05/T06 (pilares de canto) foi pega no olho e corrigida. Considerar comparação entre funções.

## 6. Soluções já experimentadas (o que funcionou e o que não)
- **Solver**:
  - O cache de conjuntos de região por estado estourou a memória (morto aos 4m20s) e a versão anterior rodava a ~300 estados/s.
  - Reescrito como **region-normalized/2**: rotulagem `array('i')` com LRU de 4096, base estática de passabilidade, sucessores O(objetos), `route_verified` em passo concreto e guardas de tempo, 1 M estados e 3 GB.
  - Resultado: POS_BLOCK_RESET 801→40 estados.
- **Blocos em campo aberto**: 3 blocos livres em 30×17 dá INCONCLUSIVE (`POS_SCALE_3BLOCKS`). Bolsão fechado com entrada em L e ≤ 2–3 blocos resolve em ~2 s. Virou regra de design (levels/FORMAT.md).
- **Feel e combate**:
  - 1 quadro de latência por ação: corrigido executando o 1º quadro no tick do aperto.
  - 2º golpe do combo perdido no hitstop: corrigido retendo as bordas de entrada.
  - Knockback fixo de 420 px/s ignorava o parâmetro: agora usa `knockback_px`.
  - slash1 36→20 px: com 36 o combo não conecta no alcance máximo (`reports/mechanics/combat/combo_edge_kb36_FAIL.json`).
- **Medição**: cenários de quina que não tocavam a geometria mediam nada (L6). O LAB01 foi redesenhado com vãos reais de 1 tile e o herói é posicionado pelo modelo.
- **Visual**: objetos planos com z abaixo do chão ficavam invisíveis (chão em z -20) e a saída era invisível (desenho greybox adicionado). Lição L7: abrir capturas reais.
- **Engine em clone limpo**: `--test` trava sem `--import`. Resolvido em `tools/godot_test.sh` (L4).
- **Templates do templo**:
  - Pares socket→socket rodam com orçamento de 240 s por template (o antigo de 20 s dava 1,25 s por busca, insuficiente para o T02).
  - T03/T05/T06 nasceram quase iguais: T03 virou galeria com naves e T06 arena octogonal.

## 7. Decisões técnicas e justificativas
Fonte completa: `docs/decisions.md` (todas datadas, com autor e alternativa). As principais:
- Godot 4.4.1 com gl_compatibility.
- Simulação própria determinística em float64, em vez de CharacterBody2D (paridade bit a bit com o modelo Python e replays).
- Salas do templo 30×17 com sockets N/S/E/W, saída trancada até `room_clear` e caminho N/E/W por seed.
- PRNG xorshift32 com paridade Python/GDScript em 200 layouts.
- Guarda perceptual dHash de 256 bits com limiar 40.
- `reward_node` no grafo do mundo.
- Escolhas de G2: 1º quadro no aperto, quina assistida até 4 px/tick, latch no hitstop, slash1 com 20 px.
- PCM01: repositório público oficial, branch `desenvolvimento` e trava otimista de posse.

## 8. Auditorias
- **QA-G1** (`reports/qa/independent/G1_review.md`): **FAIL**. B1–B3 falsos PASS e R1–R13 (exit codes, log truncado, órfãos, Insígnia na vila etc.). Tudo remediado no G1b, com testes de regressão em `tests/tools/test_g1b_regressions.py`.
- **QA-G1b**: interrompida, parcial (seção 5). **QA-G2**: interrompida, só reproduziu a base.
- Auditorias humanas pendentes: paleta/escala (G0), feel (G2), greybox (G4), arte (G5), playtest (G7).

## 9. PRÓXIMO PROCEDIMENTO EXECUTÁVEL
```bash
git clone https://github.com/joaogamesbr68-dot/a-coroa-das-feras- acf && cd acf && git checkout desenvolvimento
tools/setup_env.sh && .venv/bin/python tools/pcm.py verify
.venv/bin/python tools/pcm.py status
.venv/bin/python tools/pcm.py claim --instance instancia-B --task "QA-G1b/QA-G2 + G3 catálogo" --paths reports/qa/independent data/enemies data/challenges schemas docs levels tools tests
tools/godot_test.sh && .venv/bin/python -m unittest discover -s tests/tools -q   # linha de base
```
Depois:
- (a) Lançar **duas revisões independentes**, no máximo 3 subagentes: QA-G1b e QA-G2, com os contratos existentes, em cópia limpa via `git archive HEAD` **fora** de `reports/` ou em `tmp/` ignorado. Instruir cada revisor a gravar evidência parcial a cada etapa.
- (b) Enquanto revisam, fazer o G3: catálogo de inimigos e desafios e o level_plan.
- (c) Confirmar os achados da seção 5 e abrir a remediação G1c (alinhar solver e engine em latch/room_clear/cells; adicionar à guarda perceptual a invariância a espelho vertical e a recorte, se confirmadas).
- (d) `tools/pcm.py checkpoint` a cada etapa.

## 10. Conhecimento de sessão preservado
- **Perfil medido (G2)**:
  - Velocidade 320 px/s (5 tiles/s), aceleração em 8 quadros, parada em 15,7 px / 7 quadros, diagonal normalizada, analógico 50% = 160 px/s.
  - Esquiva 160 px / 24 quadros, i-frames 12, latência 0; contra parede limita a 82 px.
  - Combo de 38 quadros (slash1 22, avanço 12,8 px), alcance 100 px, hitstop de 3 quadros.
  - Morte→controle 95 quadros (1,58 s). Raiz com cooldown de 362 quadros (~6 s), enraíza só menores.
  - Colisor 36×28: cabe em corredor de 1 tile.
- **Replay**:
  - Formato: `{"version":1,"start":{level,entry,seed,flags,hp_max,checkpoint,assist?},"frames":[[tick,mx100,my100,bits]],"expect":{...}}`.
  - Bits: ATTACK=1, DODGE=2, INTERACT=4, POWER=8, PAUSE=16. O quadro k do replay é o tick k+1 do mundo.
  - O replay força `assist` do arquivo.
- **Autopiloto**:
  - Centra no tile e encara o objeto por 4 ticks antes de interagir.
  - Ao empurrar, limita a componente perpendicular a 0,25.
  - Interface: `--autopilot [--route R.json]` imprime `AUTOPILOT PASS/FAIL` e sai 0/1.
- **Engine**:
  - O destino da saída usa `params.to` ou, na falta, o `to` de `exits[]`.
  - `socket_door`: aberto na entrada (fecha com a arena travada) e `locked` nos demais lados até `room.is_clear()`.
  - `clear.type=none` conta como sempre limpa. `flag` usa `has_flag(clear.flag)`. `enemies`/`boss` usam a flag `room_clear` com trava.
- **Templates (intenção de design)**:
  - T01: alavanca no eixo da entrada S, entre colunatas.
  - T02: bolsão com entrada em L (blocos confinados), 2 blocos, placa travante e reset dentro e fora.
  - T03: galeria com naves e espinhos temporizados (período 120 e fases alternadas); 2 javalis e 1 broto.
  - T04: fosso em anel com ilha; a alavanca **não alternável** no anel ergue a ponte norte e o selo na ilha abre os sockets.
  - T05: checkpoint, espelho d'água e placa com humor.
  - T06: arena octogonal com 4 pilares; Cerva em (14,7); portal B01 em (14–15,4) após a libertação.
  - T07: raízes (`T`) formando 3 faixas; 2 mariposas e 1 guardião de pedra.
  - T08: câmara oval só com sockets S/E/W; baú de sementes douradas (`seeds`). O agricultor pode reagir a `item:seeds` no G4.
  - Inimigos a ≥ 5 tiles (Chebyshev) de toda entrada de socket.
- **Hipóteses de inimigos (G3, ainda não gravadas em data/enemies)**:
  | Inimigo | HP | Comportamento | Telegrafia | Dano | knock_resist |
  |---|---|---|---|---|---|
  | javali | 3 | patrulha 90 px/s; investida 520 px/s até 7 tiles; atordoado 60 q ao bater na parede | 36 q | 1 | 0,3 |
  | broto | 2 | salto de 2 tiles a cada 70 q | 24 q | 1 | 0 |
  | mariposa (voadora) | 2 | esporo a 220 px/s a cada 150 q | 40 q | 1 | — |
  | guardião de pedra | 6 | 60 px/s; golpe em área de raio 1,5 tile; frente blindada; vulnerável por 50 q após golpear | 45 q | 1 | 0,9 |
  | Javali-Cerne | 14 | investidas ×3; fase 2 a 50% | — | 1 | — |
  | Cerva | 24 (2×12) | investida avisada 45 q; pisão radial de raio 3 tiles com aviso de 40 q; linhas de raízes com aviso de 50 q | — | — | boss |

  A Cerva faz pausas de 70–90 q entre ataques; na fase 2 as pausas caem para 50 q e as linhas de raízes vêm em dobro.
- **Ambiente**:
  - Mensagens ALSA no Godot são benignas.
  - O cwd do bash pode "derivar" para `game/`.
  - O proxy da sessão bloqueou o download das imagens BRV01 (403); não contornar.
  - Subagentes compartilham a cota e podem cair por 429.
