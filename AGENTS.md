# Como trabalhar neste repositório

- Antes de começar, confira `git status -sb` e identifique a etapa e o próximo item aberto do roteiro. Preserve as alterações alheias.
- Faça um commit local assim que a menor mudança funcional estiver verificável. Inclua o teste correspondente. Separe refatorações independentes, ajustes de infraestrutura e documentação que tenham objetivos próprios. Evite acumular o trabalho até o fim da etapa.
- Use assuntos curtos em português, como `feat(api): valida o chamado`, `test(rag): cobre pergunta sem fonte` e `fix(drift): estabiliza a amostra`. Cada commit deve poder ser revisado e revertido isoladamente.
- Selecione caminhos ou trechos explicitamente com `git add -- <arquivo>` ou `git add -p`. Revise `git diff --cached` e `git diff --cached --check`. Rode o teste focado antes de cada commit. Em documentação, revise vínculos, exemplos e critérios.
- O repositório é público. Preserve a exclusão de `docs/intuctions/`. Mantenha fora do Git e da imagem Docker as credenciais, os materiais do curso, dados brutos, registros locais do MLflow e artefatos temporários. Revise o conteúdo do HTML do Evidently antes de publicá-lo.
- No fim de **cada etapa do roteiro**, rode as verificações acumuladas, registre as evidências e atualize a lista de tarefas. Revise `git log --oneline @{upstream}..HEAD` e o diff completo da etapa. No PowerShell, use aspas simples em `'@{upstream}..HEAD'`.
- Faça um push por etapa concluída para o ramo de trabalho, inicialmente `git push origin main`. Confira a sincronização com `git fetch origin` e `git status -sb`. Se houver divergência, examine o histórico antes de integrar. Preserve os commits intermediários, sem squash ou push forçado.

## Documentação

- Atualize sempre a documentação afetada por cada mudança. No mesmo ciclo de trabalho, revise README, roteiro, contratos, comandos, testes, resultados e diagramas. Antes do push, confira se exemplos e indicadores de progresso refletem o comportamento testado.

- Escreva em português brasileiro, com frases diretas e exemplos de atendimento. Comece pelo que o leitor quer descobrir. Descreva decisões e limites com dados, sem slogans, elogios ao projeto ou fórmulas de apresentação.
- Separe o que já funciona das propostas das próximas etapas. Ao publicar uma métrica, informe a divisão, o tamanho da amostra e como reproduzir o resultado.
- Nos guias em `docs/` e `reports/`, inclua um link de volta ao README e identifique o assunto no cabeçalho. Reutilize os ícones de `docs/visual/` com 30 px no título e 23 px nas seções. Use `alt=""` para ícones decorativos. Reserve os destaques do GitHub para decisões, limitações e próximos passos.
- Mantenha as tags de tecnologias e técnicas logo abaixo da capa do README. Atualize os vetores em `docs/visual/tags/` e os textos alternativos juntos. Centralize as linhas e a navegação. Use tags retangulares de largura natural, com rótulos cinza e valores coloridos. Separe as tecnologias previstas das atuais sem numerar fases ou etapas. Os ícones de marcas vêm do [Simple Icons](https://github.com/simple-icons/simple-icons/tree/16.42.0).
- Use a capa centralizada nos guias principais. Nos diagramas, agrupe os processos em faixas azuis, use setas amarelas tracejadas e pontos luminosos que seguem as rotas. Marque componentes implementados em verde e previstos em cinza. Mantenha ícones animados dentro das caixas e os textos fixos. O fluxo começa no próprio documento, sem links de reprodução ou cliques. Com movimento reduzido, use um ritmo mais lento.
- Edite os fluxos e o gráfico de dados em `scripts/gerar_diagramas.py`. Rode `python -m scripts.gerar_diagramas` e versione o gerador junto com os SVGs resultantes. As figuras devem ser autônomas e ter descrição alternativa. Não inclua scripts ou recursos externos nos SVGs.
- Antes de publicar, confira a renderização, o tamanho dos textos e o sentido das setas. Rode `python -m pytest tests/test_docs.py` para testar os vínculos locais e os vetores.
