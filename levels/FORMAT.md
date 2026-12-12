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
