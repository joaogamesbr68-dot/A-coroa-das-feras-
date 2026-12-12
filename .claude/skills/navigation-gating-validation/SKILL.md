---
name: navigation-gating-validation
description: "Validar porta, bloco, Insígnia ou softlock em A Coroa das Feras (ACF)."
---
# navigation-gating-validation — A Coroa das Feras
## Quando usar
Validar porta, bloco, Insígnia ou softlock. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Grid conservador com colisor, BFS/A* sobre célula, inventário, flags e posições de blocos; verificar estados mortos e reset; solver + replay real; se orçamento estourar INCONCLUSIVE.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
reports/level_validation/; tests/routes/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Conectividade simples não prova puzzle ou combate. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Validar porta, bloco, Insígnia ou softlock" → portão raiz falha sem poder, passa com poder. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
