---
name: gdd-minimo
description: "Atualizar regras da Cerva, Insígnia ou progressão em A Coroa das Feras (ACF)."
---
# gdd-minimo — A Coroa das Feras
## Quando usar
Atualizar regras da Cerva, Insígnia ou progressão. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Mapeie fantasia → pilares → verbos → objetivo → recompensa; confira que cada sala tem função e que Insígnia é pós-chefe; mantenha GDD breve.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
docs/GDD.md. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não adicionar crafting/loja funcional. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Atualizar regras da Cerva, Insígnia ou progressão" → portão de raízes pós-chefe abre atalho. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
