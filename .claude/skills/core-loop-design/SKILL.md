---
name: core-loop-design
description: "Revisar fluxo vila bosque templo e retorno em A Coroa das Feras (ACF)."
---
# core-loop-design — A Coroa das Feras
## Quando usar
Revisar fluxo vila bosque templo e retorno. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Descreva loops de segundos, minutos e sessão; associe risco, feedback e recompensa; ensaie sequência completa sem debug e registre duração real.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
docs/GDD.md e docs/playtest/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não medir diversão apenas por duração. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Revisar fluxo vila bosque templo e retorno" → retorno ao bosque demonstra poder. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
