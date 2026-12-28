# Como trabalhar neste repositório

- Antes de começar, confira `git status -sb` e identifique a etapa e o próximo item aberto do roteiro. Preserve as alterações alheias.
- Faça um commit local assim que a menor mudança funcional estiver verificável. Inclua o teste correspondente. Separe refatorações independentes, ajustes de infraestrutura e documentação que tenham objetivos próprios. Evite acumular o trabalho até o fim da etapa.
- Use assuntos curtos em português, como `feat(api): valida o chamado`, `test(rag): cobre pergunta sem fonte` e `fix(drift): estabiliza a amostra`. Cada commit deve poder ser revisado e revertido isoladamente.
- Selecione caminhos ou trechos explicitamente com `git add -- <arquivo>` ou `git add -p`. Revise `git diff --cached` e `git diff --cached --check`. Rode o teste focado antes de cada commit. Em documentação, revise vínculos, exemplos e critérios.
- O repositório é público. Preserve a exclusão de `docs/intuctions/`. Mantenha fora do Git e da imagem Docker as credenciais, os materiais do curso, dados brutos, registros locais do MLflow e artefatos temporários. Revise o conteúdo do HTML do Evidently antes de publicá-lo.
- No fim de **cada etapa do roteiro**, rode as verificações acumuladas, registre as evidências e atualize a lista de tarefas. Revise `git log --oneline @{upstream}..HEAD` e o diff completo da etapa. No PowerShell, use aspas simples em `'@{upstream}..HEAD'`.
- Faça um push por etapa concluída para o ramo de trabalho, inicialmente `git push origin main`. Confira a sincronização com `git fetch origin` e `git status -sb`. Se houver divergência, examine o histórico antes de integrar. Preserve os commits intermediários, sem squash ou push forçado.
