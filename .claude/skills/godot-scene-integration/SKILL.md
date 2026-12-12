---
name: godot-scene-integration
description: "Integrar loader, sinais e export em A Coroa das Feras (ACF)."
---
# godot-scene-integration — A Coroa das Feras
## Quando usar
Integrar loader, sinais e export. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Loader único lê JSON; separar entidades e arte, sinais de eventos, camadas e input; testar scene reload, salvar/carregar; export preset local, executar binário e registrar evidências.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
game/loader/; game/scenes/; game/export_presets.cfg. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não declarar export quando templates ausentes. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Integrar loader, sinais e export" → abrir FIX01 pela mesma fonte do validador. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
