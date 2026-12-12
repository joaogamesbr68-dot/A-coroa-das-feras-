---
name: enemy-ai-behaviors
description: "Criar javali, broto, mariposa, guardião ou Cerva em A Coroa das Feras (ACF)."
---
# enemy-ai-behaviors — A Coroa das Feras
## Quando usar
Criar javali, broto, mariposa, guardião ou Cerva. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. FSM patrulha/alerta/aviso/ataque/recuperação; papéis distintos; aviso 0,3–0,6s inicial, tokens de agressão; Cerva 3 padrões e duas fases; libertar em vez de matar.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
data/enemies/ e game/enemies/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Sem ataque inevitável ou todos atacando simultaneamente. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Criar javali, broto, mariposa, guardião ou Cerva" → javali avisa e investe, mariposa zoneia. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
