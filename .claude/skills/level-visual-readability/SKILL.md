---
name: level-visual-readability
description: "Auditar CP01–03 ou arena em escala real em A Coroa das Feras (ACF)."
---
# level-visual-readability — A Coroa das Feras
## Quando usar
Auditar CP01–03 ou arena em escala real. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Abrir capturas engine 1x, cinza e com HUD; marcar coordenadas de oclusão, contraste e destino; aplicar rubrica; conferir que área de combate permanece livre.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
reports/visual_audit/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não aprovar arte só em zoom ou concept. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Auditar CP01–03 ou arena em escala real" → copa oculta herói → fade ou reposicionar. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
