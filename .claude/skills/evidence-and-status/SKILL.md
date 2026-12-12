---
name: evidence-and-status
description: "Relatar qualquer teste ou gate em A Coroa das Feras (ACF)."
---
# evidence-and-status — A Coroa das Feras
## Quando usar
Relatar qualquer teste ou gate. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Registre comando, cwd, commit, exit code, arquivo de log e limitações; diferencie PASS/FAIL/BLOCKED/NOT_RUN/NEEDS_HUMAN_REVIEW; nunca promover INCONCLUSIVE.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
reports/ e data/gate_status.json. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Sem alegação de sucesso sem execução. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Relatar qualquer teste ou gate" → Godot ausente → NOT_RUN para replay. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
