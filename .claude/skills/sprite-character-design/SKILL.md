---
name: sprite-character-design
description: "Produzir herói, NPC, inimigo ou Cerva em A Coroa das Feras (ACF)."
---
# sprite-character-design — A Coroa das Feras
## Quando usar
Produzir herói, NPC, inimigo ou Cerva. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Três silhuetas 1x; preservar CA01/05; J8 com pivô, baseline e hitbox; pose-base colorida e 4 vistas; contato com chão; auditor independente antes de lotes.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
art/specs/; art/sprites/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Sem alterar galhada, capa ou proporções sem decisão. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Produzir herói, NPC, inimigo ou Cerva" → herói 128 px; Cerva 320 px inicial. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
