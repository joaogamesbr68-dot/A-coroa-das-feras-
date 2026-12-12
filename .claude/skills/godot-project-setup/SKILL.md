---
name: godot-project-setup
description: "Inicializar Godot 4 local em A Coroa das Feras (ACF)."
---
# godot-project-setup — A Coroa das Feras
## Quando usar
Inicializar Godot 4 local. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Confirmar versão instalada e comandos; criar projeto tipado, viewport 1920×1080, linear para cartoon, 60 Hz, InputMap, camadas e y-sort; smoke headless e abrir cena.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
game/project.godot; docs/decisions.md. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Smoke não é teste de gameplay; versão ausente BLOCKED. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Inicializar Godot 4 local" → godot --headless --path game --quit. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
