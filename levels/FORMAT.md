# Fonte de níveis
JSON `.lvl.json` conforme `schemas/level.schema.json`, grid ortogonal com `grid` array de strings de tamanho `size_tiles`; legenda # sólido, . piso, S spawn, E saída, C checkpoint, K chave, D porta, B bloco, L alavanca, P placa, ~ água. Entidades são IDs estáveis com x/y em tiles e params; links de portas por IDs recíprocos; colisão por dados, arte separada. O exemplo é fixture de validação, não sala aprovada. Godot e solver devem ler a mesma fonte. Colisor contínuo e alcance de interação medidos em G2; grid conservador não prova combate. Reset de puzzles nunca apaga progresso permanente.

## Extensões G1 (contrato do loader único `game/loader/level_loader.gd` e de `tools/level_lab.py`)
- Grade: `#` parede, `T` mata/árvores (sólido), `R` rocha, `W` muro, `H` casa (sólidos), `~` água (sólida exceto sob `bridge` ativa), `.` piso; letras de marcador (S,E,L,D,B,P,K,C) só se presentes em `legend`.
- `terrain` (opcional, mesmas dimensões): chão para arte — `g` grama, `p` trilha, `s` laje, `c` calçamento, `d` terra, `m` musgo.
- `clear`: `{"type":"none"|"flag"|"enemies"|"boss","flag":...}` → produz a flag local `room_clear`.
- Flags são persistentes e prefixadas pelo id da sala (`T03:room_clear`); `@nome` = flag global (ex.: `@miniboss_clear`).
- Entidades: `spawn`, `exit{to,entry,cells?,requires?,locked_text?}`, `door{requires|requires_item,cells?}`, `lever{sets,toggle?}`, `plate{sets,by:block|any,latch}`, `block`, `reset`, `key`, `chest{item}`, `checkpoint`, `npc{name,lines,lines_after?{flag,lines},color}`, `sign{lines}`, `seal{sets}`, `root_gate{cells?,sets?}`, `bridge{requires,cells}`, `hazard{period?,offset?}`, `enemy{kind}`, `boss{kind}`, `prop{art,...}`, `portal`.
- Salas do templo: `sockets` `{N:[x,y],S:[x,y],E:[x,y],W:[x,y]}`; abertura N/S = 2 colunas (x, x+1), E/W = 3 linhas (y-1..y+1). O layout por seed define cada socket como `open` (entrada/volta), `locked` (abre com `room_clear`) ou `wall`. Espelho horizontal: E↔W, x' = w-1-x (N/S: x' = w-2-x).
- Solver: célula = 64 px, colisor 36×28 cabe em corredores de 1 tile; combate é suposição registrada (`assume_defeat_enemies`) validada por replay em engine.

## Semântica G1b (fonte única: `game/systems/world_object.gd`/`world.gd`; espelhada em `tools/level_lab.py`)
- `exit.requires`/`portal`: a saída só dispara com a flag (portal: só com `room_clear`); `check` exige produtor na sala, em `external_flags` ou flag global `@nome`. Destino: `params.to` ou, se ausente, o `to` de `exits[]` com o mesmo id.
- `cells` em `door`/`root_gate`/`exit`/`portal`: TODAS as células bloqueiam/disparam, não só a âncora.
- `plate{latch:false}`: a flag existe só enquanto um bloco (ou o jogador, se `by:any`) ocupa a placa; `latch:true` (padrão) trava na primeira pressão. `room_clear` trava ao ser obtido.
- Combate suposto (`assume_defeat_enemies`) só é permitido se todo inimigo andante está na região do jogador (ou numa região contígua); voadores (`flyer`) contam como alcançáveis. O stdout imprime `SUPOSIÇÕES`.
- Solver: estado normalizado por região livre do jogador (posições na mesma região são equivalentes), sucessores por objeto; a rota reconstruída é reexecutada num passo concreto (`route_verified`) e, para fixtures, no ENGINE via autopiloto (`tools/route_engine.py`). Limites: tempo, 1 M estados e 3 GB → INCONCLUSIVE (informa se uma rota foi encontrada); nunca PASS sem análise completa de softlock.

## Semântica G1c (alinhamento solver × engine a partir da re-revisão QA-G1b; regressões em tests/tools/test_g1c_regressions.py, game/tests test_g1c_* e tools/g1c_engine_proof.sh)
- `room_clear` é uma flag **travada para todos os tipos de clear**: `none` trava no primeiro tick; `flag` trava na primeira vez que a flag de clear vale (placa sem trava que solta depois não reabre nada); `enemies`/`boss` como antes. Engine e solver concordam (D2–D4).
- Porta/portão nunca fecha sobre o herói: se a condição cai enquanto o colisor do herói toca uma célula do portão, ele fecha no primeiro tick em que o herói sair (D1). A regra de design "não encostar porta de placa sem trava na placa" continua valendo por leitura, mas deixou de ser softlock.
- `key` é pega ao pisar na célula (`picked:<id>`); `door{requires_item:"key"}` só abre ao interagir tendo chave da sala ainda não usada, consome a chave e trava `door:<id>`. Outros itens (`requires_item: X`) exigem a flag global `item:X` (o solver também consome: mais conservador). Uma `door` sem `requires` nem `requires_item` é decorativa (aberta) (D7).
- Sala de **1 socket** sem `goal`: o solver verifica entrar, cumprir o clear e voltar pelo mesmo socket, com análise de softlock; nenhuma verificação gerada = FAIL, nunca PASS vazio (D6).
- Voador (`params.flyer` ou `movement: flyer` em `data/enemies/<kind>.json`) atravessa água e espinhos, mas não paredes, raízes (`T`) nem objetos sólidos: o combate só pode ser suposto se o espaço aéreo dele encosta na região do jogador (D5).
- Guarda perceptual de referências: 8 simetrias, recortes 90/75/50% da referência e janelas de 1/2 e 1/3 do candidato (atlas sem sidecar). Fora da cobertura (auditoria humana no G5): recortes < 50%, colagem fora da grade 1/2–1/3 e mudança de cor/estilo (D8/D9).

## Regras de design derivadas da validação (G1b → G3)
- Puzzle de blocos em **bolsão fechado**: a abertura do bolsão faz curva (corredor em L) para que nenhum bloco saia para a área aberta; ≤ 2–3 blocos por bolsão e `reset` dentro do bolsão. Blocos livres em campo aberto tornam o espaço de estados combinatório (sondagem `POS_SCALE_3BLOCKS`: INCONCLUSIVE) — proibido em sala da VS01.
- Não colocar porta de placa `latch:false` adjacente à própria placa (fechar sobre o jogador).
- Espinhos são tratados como parede pelo solver (conservador); travessia temporizada/esquiva é validada no engine (`combat_lab`).
