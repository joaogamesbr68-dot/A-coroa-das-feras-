---
name: tool-building-standards
description: "Construir ou revisar MovementLab, DungeonForge e AssetForge em A Coroa das Feras (ACF)."
---
# tool-building-standards — A Coroa das Feras
## Quando usar
Construir ou revisar MovementLab, DungeonForge e AssetForge. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Ler TOOLS_SPEC; implementar CLI --help, saída determinística, validação, códigos 0/1/2, fixtures e logs; documentar dependências; não alegar compatibilidade Faroleira sem fontes.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
tools/; tests/tools/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Sem placeholder funcional ou saída fake. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Construir ou revisar MovementLab, DungeonForge e AssetForge" → seed igual gera layout com mesmo hash. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
