---
name: level-format-and-greybox
description: "Criar sala em JSON grid antes da arte em A Coroa das Feras (ACF)."
---
# level-format-and-greybox — A Coroa das Feras
## Quando usar
Criar sala em JSON grid antes da arte. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Usar schema J5 e FORMAT; IDs estáveis e colisão única; coordenadas x/y; executar level_lab check/preview/solve; abrir PNG; só então integrar loader.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
levels/*.lvl.json. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não duplicar colisão manualmente em cena. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Criar sala em JSON grid antes da arte" → examples/FIX01.lvl.json é fixture. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
