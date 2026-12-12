---
name: procedural-generation-constraints
description: "Gerar templo por seed em A Coroa das Feras (ACF)."
---
# procedural-generation-constraints — A Coroa das Feras
## Quando usar
Gerar templo por seed. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Usar blueprint autoral e conectores recíprocos; seis obrigatórias, T03/T07 alternativas, T08 opcional; gerar 200 sementes, checar ordem, retorno e recompensas; persistir layout/version.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
game/dungeon/; reports/level_validation/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Sem chave atrás da porta que abre; seed falho vira regressão. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Gerar templo por seed" → T05 imediatamente antes de T06. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
