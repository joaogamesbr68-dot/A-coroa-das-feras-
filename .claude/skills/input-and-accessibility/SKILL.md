---
name: input-and-accessibility
description: "Configurar teclado e gamepad, opções de conforto em A Coroa das Feras (ACF)."
---
# input-and-accessibility — A Coroa das Feras
## Quando usar
Configurar teclado e gamepad, opções de conforto. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. InputMap move/attack/dodge/interact/power/pause por device/player_id; normalizar diagonais; remapear e salvar preferências; reduzir tremor/flash, volumes separados e assistência.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
game/project.godot; game/ui/; game/systems/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não implementar coop ativa ou bloquear menu sem mouse. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Configurar teclado e gamepad, opções de conforto" → controle navega menu e volta ao jogo. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
