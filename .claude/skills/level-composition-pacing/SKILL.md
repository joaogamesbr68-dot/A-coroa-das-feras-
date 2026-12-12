---
name: level-composition-pacing
description: "Ordenar T01–T08 e bosque em A Coroa das Feras (ACF)."
---
# level-composition-pacing — A Coroa das Feras
## Quando usar
Ordenar T01–T08 e bosque. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Mapear intensidade 1–5; ensinar antes de combinar; alternar combate e puzzle; marcar pontos de descanso e retorno; revisar similaridade e variedade real.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
docs/level_plan.md; reports/level_validation/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Sem dois encontros idênticos seguidos sem intenção. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Ordenar T01–T08 e bosque" → T01 ensina switch, T04 varia ponte. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
