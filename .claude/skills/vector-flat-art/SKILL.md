---
name: vector-flat-art
description: "Desenhar árvores, ruínas e casas ilustradas em A Coroa das Feras (ACF)."
---
# vector-flat-art — A Coroa das Feras
## Quando usar
Desenhar árvores, ruínas e casas ilustradas. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Criar SVG com curvas Bézier, massas assimétricas, 2–3 valores por material e textura determinística; rasterizar em escala alvo; revisar contra CA e Ditto.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
art/props/; art/backgrounds/; art/tilesets/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Não usar círculos/retângulos puros como arte final. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Desenhar árvores, ruínas e casas ilustradas" → copa em grupos curvos, tronco em camada própria. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
