---
name: audio-mix-and-feedback
description: "Integrar eventos de áudio e música de vila/templo em A Coroa das Feras (ACF)."
---
# audio-mix-and-feedback — A Coroa das Feras
## Quando usar
Integrar eventos de áudio e música de vila/templo. Não use para tarefas fora deste domínio; carregue somente 2–3 skills necessárias.
## Pré-requisitos
Leia `docs/project_brief.json`, `docs/GDD.md`, `docs/decisions.md` e o contrato da tarefa se delegado. Verifique o gate e a existência das ferramentas necessárias em `tools/TOOLS_SPEC.md`; se ausentes, construa/teste no gate apropriado, não invente saídas.
## Procedimento
1. Confirme autoridade, arquivo de entrada e condição atual.
2. Tabela eventos com prioridade, volume e limite de vozes; buses música/SFX; loop original por notas/ambiente, verificar emenda e picos; fallback ambiente.
3. Execute a verificação aplicável descrita em TOOLS_SPEC ou teste de engine, registre comando, exit code e evidência; se bloqueado, identifique a causa.
4. Devolva arquivos e status ao orquestrador; mantenha revisão independente quando aplicável.
## Saídas
audio/; game/audio/. Não escreva fora do task_contract.
## Aceite, rejeição e recuperação
Sem música que encobre aviso de ataque. Em falha, isole reprodução mínima e corrija a causa, não o teste; rode regressão.
## Exemplo e teste de acionamento
Positivo: "Integrar eventos de áudio e música de vila/templo" → telegraph da Cerva prevalece sobre passos. Negativo: "Alterar o título do README apenas" → não acionar esta skill.
