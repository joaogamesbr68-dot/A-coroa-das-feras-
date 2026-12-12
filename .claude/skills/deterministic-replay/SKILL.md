---
name: deterministic-replay
description: "Reproduzir rota, combate ou regressão em A Coroa das Feras (ACF)."
---
# deterministic-replay — A Coroa das Feras
## Quando usar
Reproduzir rota, combate ou regressão. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Gravar tick, input, seed, estado e posição; reexecutar no mesmo build; comparar trace com tolerância registrada; paridade solver/engine e resultado final; manter regressões por seed.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
tests/routes/; reports/qa/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não alegar determinismo cross-platform sem teste. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Reproduzir rota, combate ou regressão" → replay atravessa T01 com alavanca acionada. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
