---
name: camera-2d
description: "Ajustar câmera do bosque/templo em A Coroa das Feras (ACF)."
---
# camera-2d — A Coroa das Feras
## Quando usar
Ajustar câmera do bosque/templo. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Viewport 1920×1080, eixo X horizontal, follow com deadzone e limites; sem horizonte; travar arena, testar transições e shake reduzível; oclusão de copas não pode esconder herói.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
game/systems/ e reports/visual_audit/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não usar perspectiva cinematográfica dos concepts como câmera real. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Ajustar câmera do bosque/templo" → porta de saída permanece visível na aproximação. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
