---
name: checkpoint-save-system
description: "Salvar depois de libertar a Cerva e reabrir jogo em A Coroa das Feras (ACF)."
---
# checkpoint-save-system — A Coroa das Feras
## Quando usar
Salvar depois de libertar a Cerva e reabrir jogo. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Save JSON versionado, escrita temporária + rename e backup; guardar HP/checkpoint, seed, layout, flags de vitória e raízes; morte restaura checkpoint sem apagar conquista; testar arquivo corrompido e transições.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
game/systems/; tests/integration/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não regenerar dungeon após load nem perder Insígnia. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Salvar depois de libertar a Cerva e reabrir jogo" → salvar pós-chefe, reiniciar e abrir portão. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
