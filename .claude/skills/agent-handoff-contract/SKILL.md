---
name: agent-handoff-contract
description: "Delegar trabalho sobre arquivos ACF em A Coroa das Feras (ACF)."
---
# agent-handoff-contract — A Coroa das Feras
## Quando usar
Delegar trabalho sobre arquivos ACF. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Crie contrato J3 com paths, entradas, dependências, critérios e iterações; execute kit.py task check; limite 3 simultâneos e aguarde dependências; encerre com evidências.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
data/tasks/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Rejeitar paths sobrepostos ou glob fora da posse. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Delegar trabalho sobre arquivos ACF" → cenários e animação em diretórios distintos. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
