---
name: level-design-hub
description: "Planejar região ou sala do templo em A Coroa das Feras (ACF)."
---
# level-design-hub — A Coroa das Feras
## Quando usar
Planejar região ou sala do templo. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Consulte perfil medido; escolher função teach/reinforce/combine/twist/rest/boss/secret; use challenge-grammar e pacing; submeter ao validador.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
docs/level_plan.md. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não construir oito salas iguais ou antes de G2. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Planejar região ou sala do templo" → T05 descanso antes da Cerva. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
