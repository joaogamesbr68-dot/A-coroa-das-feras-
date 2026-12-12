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

## Regras de design derivadas da validação (G1b → G3)
- Puzzle de blocos em **bolsão fechado**: a abertura do bolsão faz curva (corredor em L) para que nenhum bloco saia para a área aberta; ≤ 2–3 blocos por bolsão e `reset` dentro do bolsão. Blocos livres em campo aberto tornam o espaço de estados combinatório (sondagem `POS_SCALE_3BLOCKS`: INCONCLUSIVE) — proibido em sala da VS01.
- Não colocar porta de placa `latch:false` adjacente à própria placa (fechar sobre o jogador).
- Espinhos são tratados como parede pelo solver (conservador); travessia temporizada/esquiva é validada no engine (`combat_lab`).
