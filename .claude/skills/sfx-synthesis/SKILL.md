---
name: sfx-synthesis
description: "Criar efeitos originais locais em A Coroa das Feras (ACF)."
---
# sfx-synthesis — A Coroa das Feras
## Quando usar
Criar efeitos originais locais. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. JSON editável com envelope, ondas, ruído e seed; gerar WAV PCM, variar pitch e testar pico/duração; eventos espada, impacto, esquiva, raiz, vitória e UI.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
audio/sfx/; out/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Sem copiar música/sons de Ditto; sem clipping. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Criar efeitos originais locais" → impacto curto com 3 variantes por seed. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
