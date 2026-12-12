---
name: gameplay-qa-regression
description: "Executar testes do gate ou release em A Coroa das Feras (ACF)."
---
# gameplay-qa-regression — A Coroa das Feras
## Quando usar
Executar testes do gate ou release. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Estrutural, unitário, integração, engine, visual e humano; guardar comando, exit e log; negativos de softlock, colisão, save, dano e import; retestar após alterações.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
reports/qa/; docs/playtest/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Nunca desligar teste; humano indisponível NEEDS_HUMAN_REVIEW. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Executar testes do gate ou release" → save pós-Cerva preserva poder e portão. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
