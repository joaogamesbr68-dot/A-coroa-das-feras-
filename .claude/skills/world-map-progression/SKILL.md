---
name: world-map-progression
description: "Planejar mundo permanente e desbloqueio da Insígnia em A Coroa das Feras (ACF)."
---
# world-map-progression — A Coroa das Feras
## Quando usar
Planejar mundo permanente e desbloqueio da Insígnia. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Grafo V01→B01→M01→templo→B01→P01; modelar flags e portões; testar caminhos antes/depois da vitória, retorno e save; regiões futuras somente lore.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
data/world_graph.json; reports/level_validation/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Sem caminho obrigatório que demande poder ainda não adquirido. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Planejar mundo permanente e desbloqueio da Insígnia" → P01 antes FAIL, depois PASS. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
