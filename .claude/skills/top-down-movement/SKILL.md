---
name: top-down-movement
description: "Programar deslocamento e esquiva do herói em A Coroa das Feras (ACF)."
---
# top-down-movement — A Coroa das Feras
## Quando usar
Programar deslocamento e esquiva do herói. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Use input normalizado, física fixa 60, aceleração/fricção expostas, CharacterBody2D ou controlador com paridade; colisão pelos pés; medir cardinal/diagonal, distância, cooldown e i-frames; registrar trace.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
game/player/ e data/mechanics_profile.json. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Diagonal não pode ser mais rápida; esquiva não atravessa parede. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Programar deslocamento e esquiva do herói" → 320 px/s e 160 px esquiva são estimativas G2. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
