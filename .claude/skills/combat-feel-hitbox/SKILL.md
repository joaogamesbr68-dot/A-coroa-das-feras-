---
name: combat-feel-hitbox
description: "Ajustar espada, dano e janela da esquiva em A Coroa das Feras (ACF)."
---
# combat-feel-hitbox — A Coroa das Feras
## Quando usar
Ajustar espada, dano e janela da esquiva. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Separe hitbox/hurtbox; tabela startup/active/recovery, um acerto por alvo/golpe, buffer e knockback; telegraph e hit-stop local; grave sequência 60 Hz.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
game/player/; data/controller_params.json; reports/mechanics/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Sem acerto fora da janela ou dano duplo. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Ajustar espada, dano e janela da esquiva" → slash1 5/5/12 frames como hipótese. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
