---
name: originality-check
description: "Revisar semelhança com Ditto ou recurso de terceiros em A Coroa das Feras (ACF)."
---
# originality-check — A Coroa das Feras
## Quando usar
Revisar semelhança com Ditto ou recurso de terceiros. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Compare silhuetas, nomes, mapas, UI, fonte, música, código; registre origem e licença; rejeite traçado e cópia; proponha alternativa autoral.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
docs/decisions.md e art/asset_manifest.json. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Referência externa nunca em game/assets. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Revisar semelhança com Ditto ou recurso de terceiros" → galhada original e capa CA01 preservadas. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
