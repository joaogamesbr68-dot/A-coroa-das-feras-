---
name: game-feel-juice
description: "Polir impacto de espada, coleta e libertação em A Coroa das Feras (ACF)."
---
# game-feel-juice — A Coroa das Feras
## Quando usar
Polir impacto de espada, coleta e libertação. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Para cada evento mapear som, arco, flash, partículas e tempo; hit-stop local inicial 3 frames; limitar partículas e desacoplar input; testar com opções de acessibilidade.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
game/vfx/; docs/feedback_events.md. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não mascarar hitbox ruim com efeito. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Polir impacto de espada, coleta e libertação" → acerto tem arco creme, perigo magenta. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
