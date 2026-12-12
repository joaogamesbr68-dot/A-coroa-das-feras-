---
name: sprite-animation
description: "Animar herói ou fera em A Coroa das Feras (ACF)."
---
# sprite-animation — A Coroa das Feras
## Quando usar
Animar herói ou fera. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Definir idle, walk, slash1/2, dodge, hurt, death/respawn, interact, root; 4 direções mínimas; rig SVG/partes e poses desenhadas, pivôs fixos; tags e durações; abrir GIF e testar na engine.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
art/specs/; art/sprites/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Sem deriva de pés ou arma trocando lado sem intenção. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Animar herói ou fera" → walk 6–8 poses iniciais; ajustar fps à velocidade. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
