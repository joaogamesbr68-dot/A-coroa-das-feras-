---
name: sprite-qa-export
description: "Validar sprite, atlas e preview em A Coroa das Feras (ACF)."
---
# sprite-qa-export — A Coroa das Feras
## Quando usar
Validar sprite, atlas e preview. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Verificar canvas, alpha, pivô, baseline, frames vazios/duplicados, área, contraste e emendas; contact sheet 1x e ampliada; abrir preview e manifesto; importar e testar engine.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
reports/visual_audit/; out/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Antialias não é erro de cor; paleta por rampas; sem PASS por heurística apenas. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Validar sprite, atlas e preview" → defeito de pivô plantado deve ser detectado. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
