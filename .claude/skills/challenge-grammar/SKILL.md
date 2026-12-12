---
name: challenge-grammar
description: "Criar desafio de alavanca, bloco, combate ou raiz em A Coroa das Feras (ACF)."
---
# challenge-grammar — A Coroa das Feras
## Quando usar
Criar desafio de alavanca, bloco, combate ou raiz. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Escrever J4 com ação, pré-requisito, geometria, risco, pista, estados e critérios; separar introdução/combinação; rodar kit.py challenges lint.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
data/challenges/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Nenhuma dependência circular ou mecânica ausente. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Criar desafio de alavanca, bloco, combate ou raiz" → root_gate depende de guardian. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
