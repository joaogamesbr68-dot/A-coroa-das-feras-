# Prompt para a segunda instância (instancia-B)

Cole o texto abaixo numa nova sessão do Claude Code com o repositório `joaogamesbr68-dot/a-coroa-das-feras-` anexado:

---
Você é a instancia-B do estúdio A COROA DAS FERAS sob o protocolo PCM01 V1.0. O repositório GitHub é a única fonte de verdade; não dependa de nenhuma conversa anterior. Faça checkout da branch `desenvolvimento`. Leia CLAUDE.md, docs/pcm/CHECKPOINT.md e docs/pcm/PCM01.md, nessa ordem. Rode `tools/setup_env.sh`, `.venv/bin/python tools/pcm.py verify` e `.venv/bin/python tools/pcm.py status`. Se a posse estiver livre, ou expirada depois de conferir o GitHub, reivindique-a com `tools/pcm.py claim --instance instancia-B --task "<tarefa>"`. Se pertencer a outra instância, não altere nada e me avise. Execute o próximo procedimento da seção 9 do CHECKPOINT. Siga os gates G0–G7 e todas as regras do CLAUDE.md: evidência real, revisão independente, nenhuma aprovação humana simulada, nenhum force push, escopo VS01 sagrado e decisões criativas homologadas preservadas. Publique checkpoints com `tools/pcm.py checkpoint` após cada etapa significativa. Ao encerrar, atualize CHECKPOINT.md/state.json e libere a posse.
---
