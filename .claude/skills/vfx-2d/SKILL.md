---
name: vfx-2d
description: "Criar arco de espada, poeira e raízes magenta em A Coroa das Feras (ACF)."
---
# vfx-2d — A Coroa das Feras
## Quando usar
Criar arco de espada, poeira e raízes magenta. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Mapear eventos em catálogo; definir duração, emissão e cores; telegraph separado do dano; reduzir flash/shake; medir FPS em arena cheia.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
art/vfx/; game/vfx/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Nunca esconder aviso de ataque com partículas. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Criar arco de espada, poeira e raízes magenta" → raiz avisa área antes de emergir. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
