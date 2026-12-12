# QA-G1 — Revisão técnica independente do gate G1 (ferramentas)

- Agente: `qa-regressao` (não é autor do código; nenhum arquivo de produção foi alterado; sem commit; sem rede)
- Contrato: `data/tasks/QA-G1.json` (commit-alvo `2e9c5ed`, max_iterations 1)
- Data: 2026-12-12, 17:26–17:45 UTC. Python `.venv` 3.13.18, Godot 4.4.1.stable.official.49a5bc7b6
- Logs brutos (comando, saída e exit real de cada execução): `reports/qa/independent/logs/01_kit.log` … `09_negativos_qa.log`
- Artefatos: `FIX01_preview.png`, `FIX01_preview_route.png`, `POS_BLOCK_RESET_preview_route.png`, `blob.png` (todos abertos e inspecionados), `FIX01_solve.json`, `POS_BLOCK_RESET_solve.json`, `dungeon_200_qa.json`, `gen_1234_a.json`/`gen_1234_b.json`/`gen_1235.json`, `world_qa.json`

## 0. Condições da revisão (leia antes da tabela)

1. **Árvore de trabalho alterada durante a revisão por agentes G2 concorrentes.** Entre 17:27 e 17:43 surgiram ou mudaram: `game/player/player.gd`, `game/enemies/*.gd`, `game/systems/world.gd`, `game/systems/input_source.gd`, `game/scenes/main.gd`, `data/controller_params.json`, `data/mechanics_profile.json` (+ cópias em `game/data`), `levels/lab/LAB01.lvl.json`, `tools/movement_lab.py`, `tools/combat_lab.py`, `tools/contact_sheet.py`, `tests/routes/lab|combat/*`, `reports/mechanics/*`. Nenhum desses arquivos foi escrito por mim. A prova é a comparação de SHA-256 de todos os arquivos (exceto `.git`, `.venv`, `game/.godot` e esta pasta) antes e depois: todas as diferenças são desses caminhos e têm mtime de outros processos.
2. **As ferramentas G1 ficaram intactas.** `git diff 2e9c5ed` sobre `tools/{level_lab,dungeon_forge,world_validator,asset_forge,asset_sync,acf_common,kit}.py`, `tests/`, `levels/`, `examples/` e `schemas/` deu vazio.
3. **O resultado de referência vem de uma cópia limpa.** Como `game/` estava em fluxo, extraí `git archive 2e9c5ed` para `reports/qa/independent/tmp/clean` e reexecutei ali os testes unitários, o engine e o asset_sync. É essa execução que vale para o G1. A pasta tmp foi apagada no fim.
4. **Efeito colateral inevitável:** rodar `godot --path game` atualiza o cache `game/.godot/` (gitignored) e grava `user://test_save.json` (fora do repo). Não gravei nada em `reports/level_validation/`: o dump de paridade foi para a minha pasta e comparado byte a byte com o oficial.

## 1. Tabela de verificações

Legenda do resultado: PASS = comportamento observado igual ao esperado. FAIL = divergência. LACUNA = negativo não detectado (falso PASS da ferramenta).

### 1.1 kit / testes Python / engine

| # | Comando (raiz `/home/user/acf`) | Exit | Esperado | Resultado |
|---|---|---|---|---|
| 1 | `.venv/bin/python tools/kit.py validate` | 0 | 0 | PASS (15 agents, 40 skills, 6 hashes, 17 contratos) |
| 2 | `.venv/bin/python tools/kit.py challenges lint` | 0 | 0 | PASS (8 challenges, sem ciclos) |
| 3 | `.venv/bin/python tools/kit.py task check` (extra) | 0 | 0 | PASS (1 tarefa ativa, sem colisão) |
| 4 | `.venv/bin/python tools/kit.py nope` | 2 | 2 | PASS |
| 5 | `.venv/bin/python -m unittest discover -s tests/tools -v` (árvore) | 0 | 0 | PASS, 21/21 |
| 6 | idem, na cópia limpa `2e9c5ed` | 0 | 0 | PASS, 21/21 |
| 7 | `tools/dungeon_parity.py dump --count 200 --out reports/qa/independent/...` + `cmp` com `reports/level_validation/dungeon_python_layouts.json` | 0 | idêntico | PASS: byte-idêntico, sha256 `c63f064b…e51a`; o dump oficial está atualizado |
| 8 | `cd game && godot --headless --path . -- --test` (árvore às 17:29, já com WIP G2) | 0 | 0 | PASS 6/6 (o `ERROR: Parse JSON` é esperado: o teste corrompe o save de propósito) |
| 9 | **cópia limpa 2e9c5ed**: `godot --headless --path game --import`, depois `cd game && godot --headless --path . -- --test` | 0 / 0 | 0 | **PASS 6/6 (resultado de referência)** |
| 10 | cópia limpa **sem** `.godot` (= clone recém-feito), `godot --headless --path game -- --test` | **124** (timeout 45–300 s) | sair ≠0 rápido, ou 0 | **FAIL**: parse error `Identifier "DungeonGen" not declared`, autoload `GameState` não instancia, `main.gd` não carrega e o Godot **fica parado sem sair** |
| 11 | cópia de `game/` sem `tests/routes` nem `reports/` ao lado (após `--import`) | 1 | 1 | PASS: runner propaga a falha (4/6; prng e paridade FAIL) |
| 12 | `godot ... -- --test --only nao_existe_xyz` | 0 | ≠0 | FAIL: `TESTS PASS: 0/0`, PASS vazio |
| 13 | reexecução informativa na árvore atual às 17:43 | 0 | 0 | PASS 6/6 (o WIP G2 ainda não quebra os testes G1) |

### 1.2 level_lab

| # | Comando | Exit | Esperado | Resultado |
|---|---|---|---|---|
| 14 | `level_lab.py --help` | 0 | 0 | PASS |
| 15 | `check examples/FIX01.lvl.json levels/lab/FIX01.lvl.json` | 0 | 0 | PASS |
| 16 | `solve examples/FIX01.lvl.json --profile data/mechanics_profile.json --mode topdown --budget 60 --out …` | 0 | 0 | PASS: 18 estados, rota `move_E, interact_N:lever, move_E×3` |
| 17 | `solve tests/fixtures/levels/NEG_BLOCK_SOFTLOCK.lvl.json` | 1 | 1 | PASS: "softlock: estado alcançável sem rota" (883 estados) |
| 18 | `solve …/NEG_KEY_BEHIND_DOOR.lvl.json` | 1 | 1 | PASS: "objetivo inalcançável" |
| 19 | `solve …/NEG_NO_EXIT.lvl.json` | 1 | 1 | PASS: "nenhuma saída" |
| 20 | `solve …/NEG_SPAWN_DANGER.lvl.json` | 1 | 1 | PASS: "spawn perigoso: enemy boar a 1 tiles (mín 5)" |
| 21 | `solve …/POS_BLOCK_RESET.lvl.json` | 0 | 0 | PASS: 801 estados, rota de 8 passos |
| 22 | `preview examples/FIX01.lvl.json --out reports/qa/independent/FIX01_preview.png --scale 32` | 0 | 0 + PNG | PASS: 224×160, aberto; paredes, spawn (1,2), alavanca (2,1), porta (4,2) e saída (5,2) batem com a grade |
| 23 | `preview … --route FIX01_solve.json` e `POS_BLOCK_RESET` com rota | 0 | 0 | PASS: abertos; a linha da rota (spawn → empurra bloco até a placa → porta → saída) é coerente com a rota do solver |
| 24 | `level_lab.py bogus` | 2 | 2 | PASS |
| 25 | `solve` sem argumento / `--mode sidescroll` / arquivo inexistente | 2 / 2 / 2 | 2 | PASS |
| 26 | `check` com JSON malformado | 2 | 1 ou 2 | aceitável |
| 27 | `check` com nível `{"id":"X"}` (faltam campos do schema) | **2** (`ERROR: 'size_tiles'`) | 1 (falha de validação) | FAIL leve de contrato: o `KeyError` em `Level.__init__` acontece antes da validação de schema |
| 28 | `solve POS_BLOCK_RESET --budget 0` | 1 | 1 | PASS: INCONCLUSIVE, não vira PASS |
| 29 | `replay examples/FIX01.lvl.json <rota do solve>` / mesma rota sem a alavanca | 0 / 1 | 0 / 1 | PASS |
| 30 | `replay-all` (`tests/routes` sem `*.route.json`) | **0** | ≠0 ou NOT_RUN | FAIL: "PASS: 0/0 rotas", PASS vazio |
| 31 | sondagem de escala: sala 30×17 (`room_size_tiles` do blueprint), 3 blocos, 1 placa, 1 porta, reset, `--budget 60` | 1 | INCONCLUSIVE ≠ PASS | PASS no contrato, mas é **risco**: 3.729.922 estados, 61 s, INCONCLUSIVE numa sala trivialmente resolvível |

### 1.3 dungeon_forge

| # | Comando | Exit | Esperado | Resultado |
|---|---|---|---|---|
| 32 | `dungeon_forge.py --help` | 0 | 0 | PASS |
| 33 | `validate --count 200 --start-seed 0 --out reports/qa/independent/dungeon_200_qa.json` | 0 | 0 | PASS **só estrutural**: 200/200 seeds, 200 layouts distintos, 12 ordens, T03=105/T07=95, T08 presente nas 200 (hosts T02 63, T04 69, T07 36, T03 32), **`salas=NOT_RUN`** (`levels/temple` não existe) |
| 34 | `validate --count 200 --start-seed 0 --blueprint tests/fixtures/dungeon/BAD_shuffle_T05.json --no-rooms` | 1 | 1 | PASS: 143 seeds com "T05 não está imediatamente antes de T06" (o resumo diz "FAIL: 57/200", que conta as **aprovadas**: texto ambíguo) |
| 35 | `generate --seed 1234 --out a.json` duas vezes + `cmp` | 0 / 0 | idênticos | PASS: byte-idênticos, sha256 `6fd8f8f7…ca` |
| 36 | `generate --seed 1235` | 0 | diferente de 1234 | PASS: ordem e hash diferentes (`1dfa10d5…` vs `a7a0a5d6…`) |
| 37 | `validate --count 0 --no-rooms` | **0** | ≠0 | FAIL: "PASS: 0/0 seeds", PASS vazio |
| 38 | `generate --seed abc` / `validate --blueprint nao_existe.json` / `bogus` | 2 / 2 / 2 | 2 | PASS |

### 1.4 world_validator

| # | Comando | Exit | Esperado | Resultado |
|---|---|---|---|---|
| 39 | `world_validator.py --help` | 0 | 0 | PASS |
| 40 | `check data/world_graph.json --out reports/qa/independent/world_qa.json` | 0 | 0 | PASS nos 6 checks (goal_blocked_before, goal_reachable_after, no_circular, return_to_start, save_reload, reward_node) |
| 41 | `check tests/fixtures/world/NEG_circular.json` | 1 | 1 | PASS (goal_reachable_after, no_circular, save_reload e reward_node em FAIL) |
| 42 | `check tests/fixtures/world/NEG_goal_open.json` | 1 | 1 | PASS (goal_blocked_before FAIL) |
| 43 | `check nao_existe.json` / `bogus` | 2 / 2 | 2 | PASS |
| 44 | `check` em grafo sem `nodes` | 1 (traceback `KeyError: 'nodes'`) | 1 ou 2 com mensagem | FAIL leve: não há schema nem mensagem tratada |

### 1.5 asset_forge / asset_sync

| # | Comando | Exit | Esperado | Resultado |
|---|---|---|---|---|
| 45 | `asset_forge.py --help` | 0 | 0 | PASS |
| 46 | `render tests/fixtures/art/blob.svg --out reports/qa/independent/blob.png` (2×, com `cmp`) | 0 | 0, determinístico | PASS: sha256 `8122bb376455…`, byte-idêntico; aberto: 128×128 RGBA, blob verde com contorno e cantos transparentes |
| 47 | `render references/CA/CA01.png --out tmp/x.png` | 1 | 1 | PASS: "referência não pode ser fonte de runtime", nenhum arquivo gerado |
| 48 | `render references/BRV01/README.md --out tmp/x2.png` | 1 | 1 | PASS |
| 49 | `verify tmp/verify_ca` (cópia exata de `references/CA/CA01.png`) | 1 | 1 | PASS: "é concept art de referência (proibido em runtime)" |
| 50 | `render` de SVG malformado | 1 (traceback `ParseError`) | 1 ou 2 com mensagem | FAIL leve |
| 51 | `asset_sync.py --help` / `verify` (árvore, 6 arquivos) / `verify` (cópia limpa, 5) / `bogus` | 0 / 0 / 0 / 2 | 0/0/0/2 | PASS |
| 52 | cópia limpa: `game/levels/lab/FIX01` alterado → `verify` | 1 | 1 | PASS: "divergente" |
| 53 | cópia limpa: cópia exata de CA02 em `game/assets` → `verify` | 1 | 1 | PASS: "referência em runtime" |
| 54 | cópia limpa: `sync`, `sync`, `verify` (com `world_graph` removido antes) | 0 | 0, idempotente | PASS: 1 alterado, depois 0 alterados |

### 1.6 Teste negativo independente (item 9) e sondagens adicionais

**Teste formal `NEG_QA_FLAG_TYPO`**: porta que exige uma flag sem produtor. É o erro realista de digitação: a alavanca produz `ponte_ativada` e a porta exige `ponte_ativa`. A fixture ficou em `tmp/` e foi apagada; conteúdo integral para reprodução:

```json
{"id":"NEG_QA_FLAG_TYPO","title":"NEG_QA_FLAG_TYPO","function":"teach","challenges":["switch_intro"],"size_tiles":{"w":7,"h":5},"tile_px":64,"camera":{"mode":"fixed","limits":[0,0,448,320]},"spawn":"spawn","exits":[{"id":"exit","to":"END_FIXTURE"}],"checkpoints":[],"entities":[{"id":"spawn","type":"spawn","x":1,"y":2,"params":{}},{"id":"lever","type":"lever","x":2,"y":1,"params":{"sets":"ponte_ativada"}},{"id":"door","type":"door","x":4,"y":2,"params":{"requires":"ponte_ativa"}},{"id":"exit","type":"exit","x":5,"y":2,"params":{}}],"legend":{"#":"solid",".":"floor"},"art_layer":"fixture","intended_route_notes":"QA-G1 fixture negativa independente","difficulty":1,"grid":["#######","#.L##.#","#S..DE#","#...#.#","#######"]}
```

| # | Comando | Exit | Esperado | Resultado |
|---|---|---|---|---|
| 55 | `level_lab.py check tmp/NEG_QA_FLAG_TYPO.lvl.json` | 1 | 1 | **PASS: detectado** ("door door requer 'ponte_ativa' sem produtor na sala") |
| 56 | `level_lab.py solve tmp/NEG_QA_FLAG_TYPO.lvl.json --budget 60` | 1 | 1 | **PASS: detectado** |

**Sondagens adicionais**, desenhadas a partir da leitura de `levels/FORMAT.md` (extensões G1, declaradas como "contrato do loader único e de `tools/level_lab.py`") e do engine em `2e9c5ed`:

| # | Fixture (tmp, apagada) | Exit | Esperado | Resultado |
|---|---|---|---|---|
| 57 | `NEG_QA_EXIT_REQUIRES`: sala aberta 7×5, a saída tem `params.requires:"selo_quebrado"` e nada produz essa flag | **0** (PASS, rota `move_E×4`) | 1 | **LACUNA: falso PASS.** No engine, `world.gd` (~L253–263 em 2e9c5ed) bloqueia a transição e mostra `locked_text` |
| 58 | `NEG_QA_PLATE_NOLATCH`: placa `by:any, latch:false` em (4,1) abre a porta em (5,3), sem bloco na sala | **0** (PASS, 7 passos) | 1 | **LACUNA: falso PASS.** No engine, `_tick_plate` limpa a flag quando o jogador sai da placa, e a porta fecha antes de ele chegar |
| 59 | `NEG_QA_DOOR_CELLS`: porta de 2 células (`cells:[[4,3],[5,3]]`) cuja alavanca fica atrás dela | **0** (PASS, atravessa (5,3)) | 1 | **LACUNA: falso PASS.** O engine registra todas as `cells` como sólidas (`_gate_cells`); o solver só bloqueia a célula-âncora |
| 60 | `NEG_QA_ENEMY_WALLED`: `clear:enemies`, javali emparedado e inalcançável em (7,4), porta exige `room_clear` | **0** (PASS, rota com `assume_defeat_enemies`) | 1 | **LACUNA: falso PASS.** O solver "vence" um inimigo que não alcança. O stdout mostra só `PASS … route_len=9`; a suposição de combate aparece apenas no JSON de `--out` |
| 61 | `NEG_QA_world_insignia_at_start`: `world_graph` com `grants:{"V01":["insignia_passagem"],…}` (Insígnia na vila inicial) | **0** (6/6 PASS) | 1 | **LACUNA: falso PASS.** Viola "Insígnia só após libertação"; o campo `reward_at:"T06"` é ignorado |
| 62 | `asset_forge verify` em pasta com CA01 convertida para RGBA (pixels RGB idênticos, só os bytes mudam) | **0** | 1 | **LACUNA.** Sem a conversão, falha só por "sem canal alpha", ou seja, pelo motivo errado |
| 63 | `asset_forge atlas` com manifesto apontando para CA01 reduzida 50% fora de `references/`, e depois `verify` na saída | **0 / 0** | 1 | **LACUNA.** Abri o atlas: é a concept art CA01 inteira (563×701). Há caminho de "lavagem" de referência até o runtime |
| 64 | `asset_sync verify` (cópia limpa) com CA02 re-encodada RGBA em `game/assets` | **0** | 1 | **LACUNA** (detecção só por SHA-256 exato) |
| 65 | `asset_sync verify` (cópia limpa) com `game/levels/lab/ORFAO99.lvl.json` sem fonte em `levels/` | **0** | 1 | **LACUNA**: órfãos no runtime não são detectados |
| 66 | `asset_forge verify reports/qa/independent/pasta_que_nao_existe` | **0** ("0 imagens") | 2 | **LACUNA**: PASS vazio |
| 67 | `asset_forge render` de SVG com `<image xlink:href="file:///…/references/CA/CA01.png">` | 0 | 1 | Não vazou: o cairosvg não embutiu e o PNG saiu 100% transparente. Mesmo assim reporta PASS sem aviso para uma imagem vazia (menor) |

## 2. Lacunas e riscos (críticos e específicos)

### 2.1 Bloqueadores (falso PASS do validador central do G1)
- **B1. `level_lab` ignora `exit.requires`.** `solve()` monta `goal_cells` só pela posição (`level_lab.py` L294, `is_goal` L300–305). `check_level` só verifica produtores de `door` e `bridge` (L116–122). Uma saída trancada por flag inexistente passa (#57). Isso atinge diretamente o tipo de trava que a VS01 usa no mundo (P01 exige a Insígnia).
- **B2. `level_lab` ignora `door.params.cells`.** `Model.objs` indexa entidades só pela célula-âncora (L148–150), e `passable` (L191–196) não vê as outras células. Uma porta larga fechada é atravessável no modelo (#59). O `flip_level` do dungeon_forge espelha `cells`, mas o solver não as usa.
- **B3. `level_lab` trata placa `latch:false` como travada.** `apply_plates` (L203–209) só adiciona flags; a flag só é removida no `reset` (L247–251). Toda placa não travada vira permanente no modelo (#58). O engine faz o contrário (`_tick_plate`).
- Os três são semânticas que `levels/FORMAT.md` declara como contrato G1 do `level_lab` e que o engine implementa. Não são "limitações registradas". O TOOLS_SPEC proíbe converter incerteza em PASS, e aqui a ferramenta emite PASS errado com exit 0.

### 2.2 Riscos altos
- **R1. A suposição de combate não tem guarda nem aparece no stdout.** `assume_defeat_enemies` (L277–279) está disponível em qualquer estado, sem exigir que algum inimigo seja alcançável (#60). O CLI (L526) não imprime `assumptions`, então um PASS que depende de combate é visualmente igual a um PASS puro. Como o combate é só suposição, todo PASS com `clear: enemies/boss` precisa ser lido como "navegação condicional", e o replay em engine (G2) ainda não existe.
- **R2. O teste de engine não é reproduzível a partir de um clone limpo.** Sem `game/.godot` (gitignored), o comando documentado trava indefinidamente (#10): não há watchdog e o runner nunca chama `quit` quando o autoload falha. Em CI isso vira hang, não FAIL. É preciso rodar `godot --headless --path game --import` antes e envolver tudo em `timeout`.
- **R3. Escala do solver.** Ele explora o espaço de estados inteiro antes de responder, porque a análise de softlock precisa do grafo completo (L316–333). Mesmo achando o objetivo cedo, uma sala 30×17 com 3 blocos deu INCONCLUSIVE em 60 s com 3,7 M estados (#31). O orçamento é em tempo de relógio (L317), então o resultado depende da máquina. Os templates reais do templo (T02 `block_plate`, 30×17) correm risco concreto de INCONCLUSIVE permanente. INCONCLUSIVE também não informa se uma rota chegou a ser encontrada.
- **R4. O PASS de 200 seeds do dungeon é só estrutural.** `room_solvability = NOT_RUN` porque `levels/temple/` não existe (#33). "Optional retornável" só confere a porta de volta no grafo, não a sala. `tests/routes/dungeon_regressions.json` tem `seeds: []`. `validate_layout` fixa T01/T05/T06 no código (L143–151) em vez de ler `constraints` do blueprint. O check de "progressão com travas" (L180–191) é tautológico: marca a próxima sala como alcançável sem modelar trava. Os estados de socket `open/locked/wall` do FORMAT não são validados.
- **R5. A proteção contra referências é só caminho + SHA-256 exato da CA.** `_forbidden_hashes` (asset_forge L28–33) e `forbidden()` (asset_sync) leem só `references/CA/manifest.json`, então a BRV01 fica sem hash nenhum. `atlas` só aplica `guard_source` por caminho (L138). Re-encode ou redimensionamento passam (#62–64). A comparação perceptual está prevista para G5 (`visual_qa`), mas hoje o caminho cópia → atlas → `verify` PASS existe.

### 2.3 Riscos médios e baixos
- **R6. PASS vazio em vários lugares:** `replay-all` com 0 rotas (#30), `--only` sem correspondência no Godot (#12), `validate --count 0` (#37), `verify` em pasta inexistente (#66). Uma execução com 0 itens deveria sair como NOT_RUN/≠0. O `replay-all` também não é recursivo, então não vê `tests/routes/lab/` criado pelo G2.
- **R7. O world_validator é fraco em semântica.** Aceita a Insígnia na vila (#61) e ignora `reward_at`. O check "save_reload_keeps_victory" (L97–101) é tautológico: só faz `json.dumps`/`loads` de uma lista Python e não exercita o save real do jogo (o save real é testado à parte no engine, sem o grafo). Não há schema do grafo (#44).
- **R8. O `--profile` do solver é decorativo.** Só copia `speed.source` para o relatório (L520–522). O modelo é sempre 1 tile por passo, interação ortogonal, `hazard` como parede permanente (conservador, pode dar falso FAIL), spawn seguro por distância Chebyshev ignorando paredes e patrulha, e `exit.cells` ignorado (falso FAIL possível). O `profile_source` reportado mudou de `estimate` (2e9c5ed) para `measured` durante a revisão porque o G2 reescreveu `data/mechanics_profile.json`: o relatório do solver depende de arquivo em fluxo.
- **R9. A cobertura de engine é pequena.** São 6 testes. `lever_opens_door` chama `interact()` direto, sem alcance nem colisão. Não há teste de bloco, placa, chave, ponte ou saída no engine, nem replay de rota do solver no engine: o item "rota replay em engine" do TOOLS_SPEC para o `level_lab` está **NOT_RUN** (replay_runner é G2). A paridade exclui o campo `hash` e depende de um dump pré-gerado; conferi que ele está atual (#7), mas nada impede que fique velho.
- **R10. Contrato de exit codes:** um nível sem campos obrigatórios sai com 2 em vez de 1 (#27), porque o `KeyError` em `acf_common.Level.__init__` vira 2 (L563–565). Grafo malformado (#44) e SVG malformado (#50) geram traceback com exit 1, sem mensagem tratada.
- **R11. O log oficial está truncado sem aviso.** Em `reports/qa/g1_cli.log`, as execuções do world_validator e do BAD blueprint aparecem cortadas (efeito de `tail -4`). Faltam a linha de status, os checks `goal_blocked_before`/`goal_reachable_after` (justamente os principais) e a seed 0 e o resumo do BAD. Nada foi falsificado (reproduzi tudo), mas a evidência estava incompleta.
- **R12. Preview ambíguo.** spawn, alavanca, checkpoint e selo têm a mesma cor ciana; saída, placa, chave e baú o mesmo amarelo; não há legenda e a posição final dos blocos não aparece. Funciona como conferência de geometria, não como leitura de puzzle.
- **R13. Fonte duplicada.** `game/levels` e `game/data` são cópias (asset_sync). O hash do `verify` mitiga a divergência, mas órfãos passam (#65), e o FORMAT pede "mesma fonte".

### 2.4 O que foi confirmado como sólido
Determinismo do gerador (mesma seed, bytes idênticos) e do render (bytes idênticos). Paridade Python↔Godot em 200/200 seeds e do PRNG, na cópia limpa. INCONCLUSIVE nunca vira PASS. As 4 fixtures negativas do kit falham pelo motivo correto e a POS passa. O softlock de bloco é detectado e o `reset` o resolve. Exit 2 para erro de uso e `--help` = 0 em todas as CLIs. O `sync` é idempotente. O runner Godot propaga falha com exit 1 (#11). O `gate_status.json` em 2e9c5ed mantém o G1 como NOT_RUN: não houve autoaprovação.

## 3. Veredito

**G1 técnico: FAIL**

Justificativa: os itens obrigatórios 1–8 reproduzem os resultados declarados, com exit codes reais, e o teste negativo formal (item 9) foi detectado. Mesmo assim, o validador central do G1 (`level_lab solve`) emite **PASS com exit 0 em salas impossíveis** para três semânticas que `levels/FORMAT.md` define como contrato G1 do próprio `level_lab` e que o engine já implementa: `exit.requires`, `door.cells` e `plate latch:false` (B1–B3, #57–59). Some-se a isso a suposição de combate sem guarda de alcançabilidade (#60). Falso PASS é a pior falha que um validador de navegação pode ter, e o projeto proíbe transformar incerteza em PASS. Além disso, o teste de engine trava em clone limpo (#10) em vez de falhar. Isso não é ausência de feature, é defeito de correção reproduzível com fixtures de 5–8 linhas.

Para reabrir como PASS (sugestão; a correção cabe ao dono das ferramentas, não ao QA):
1. Modelar `exit.requires` no solver e no `check` (produtor obrigatório), `door.cells`/`exit.cells` em todas as células, e `latch:false` com remoção da flag quando a placa é liberada.
2. Exigir pelo menos um inimigo alcançável antes de `assume_defeat_enemies`, e imprimir as suposições no stdout.
3. Promover as sondagens #57–61 (e a #55) a fixtures permanentes em `tests/fixtures/` com testes unitários.
4. Documentar e automatizar `godot --headless --path game --import` + `timeout` antes de `--test`, e fazer o runner sair ≠0 quando um autoload ou script falhar.
5. Fazer execuções com 0 itens saírem como NOT_RUN/≠0 (`replay-all`, `--only`, `--count 0`, `verify` em pasta inexistente).
6. Regenerar `reports/qa/g1_cli.log` sem truncar.

R3 (escala), R4 (salas NOT_RUN), R5 (detecção perceptual de referências) e R7 podem virar riscos registrados com dono e gate (G3/G4/G5), desde que constem em `docs/decisions.md`.
