---
name: project-intake-brief
description: "Consolidar pedido novo ou mudança de escopo VS01 em A Coroa das Feras (ACF)."
---
# project-intake-brief — A Coroa das Feras
## Quando usar
Consolidar pedido novo ou mudança de escopo VS01. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Leia brief e decisões; classifique pedido como aprovado, hipótese ou fora do escopo; confira J1 com kit.py; altere só após autoridade definida.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
docs/project_brief.json. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não transformar a aventura contínua em roguelite com reset. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Consolidar pedido novo ou mudança de escopo VS01" → pedido de coop agora → adiar para depois da VS01. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
