<p align="center">
  <img src="visual/copiloto.svg" width="100%" alt="Copiloto de suporte · Datathon de Machine Learning Engineering">
</p>

<h1 align="center">Arquitetura e contratos da API</h1>

<p align="center">
  <a href="../README.md">Início</a> •
  <a href="roteiro.md">Roteiro</a> •
  <a href="dados.md">Dados</a> •
  <a href="testes.md">Testes</a>
</p>

> [!NOTE]
> Nos diagramas, o ponto 🟢 identifica o que já passou pelos testes. O ponto ⚪ indica trabalho previsto. As setas amarelas mostram o caminho dos dados.

---

## <img src="visual/roteiro.svg" width="23" alt=""> Critérios da banca

Os pesos seguem o enunciado do Datathon da Fase 5 (pp. 2–4). Os contratos HTTP, os parâmetros e a escolha das ferramentas são decisões do projeto.

| Critério | Peso | Evidência a entregar |
| --- | ---: | --- |
| Modelagem e tracking | 20% | Script de treino com dados públicos, modelo clássico, inferência pela FastAPI e execuções no servidor MLflow local com acurácia e F1 |
| RAG e guardrails | 30% | `/chat`, leitura e divisão do PDF, busca vetorial, geração por LLM via API limitada ao manual e bloqueio de instruções inseguras |
| Observabilidade e validação | 20% | Validação dos chamados na API, script de simulação e relatório HTML do Evidently com drift visível |
| Nuvem e governança | 15% | README explicando como escalar o contêiner na nuvem e proteger dados pessoais antes do envio ao LLM |
| Engenharia e apresentação | 15% | Código completo, `Dockerfile`, `requirements.txt`, API local em execução e vídeo STAR de 5 minutos com API, MLflow e interpretação do drift |

A proposta de nuvem é teórica. Interface própria, agentes autônomos, ajuste fino de LLM e infraestrutura multicloud ficam fora do escopo inicial. O Swagger da API atende à demonstração.

---

## <img src="visual/fluxo.svg" width="23" alt=""> Caminho de um chamado

### Em operação · Triagem local

<p align="center">
  <img src="visual/pipeline.svg" width="100%" alt="A API usa o modelo treinado localmente. O MLflow armazena a execução, o modelo e as métricas.">
</p>

O campo `modelo_versao` liga a previsão à execução do MLflow. O [relatório de validação](../reports/validacao.md) mostra como verificamos essa ligação nos 126 chamados de teste.

### Etapa 2 · Consulta ao manual

<p align="center">
  <img src="visual/consulta.svg" width="100%" alt="O chat filtra a entrada, classifica o pedido, busca no PDF e só devolve uma resposta validada com fonte.">
</p>

O fluxo termina cedo se a pergunta violar uma regra de segurança, se exigir atendimento humano ou se faltar evidência no PDF. Mesmo depois da geração, uma fonte inválida impede o envio da orientação. A tabela abaixo detalha cada saída.

> [!NOTE]
> A análise de drift compara lotes de chamados. Ela roda fora do caminho de atendimento, sem atrasar cada resposta.

---

## <img src="visual/terminal.svg" width="23" alt=""> Contrato HTTP

`POST /triagem`, `GET /health` e `GET /ready` já estão disponíveis. A descrição de `/chat` e as verificações do índice e do provedor em `/ready` antecipam a etapa 2.

Ambos os POSTs aceitam JSON como `{"texto":"Meu roteador perdeu a conexão. Como reconectar?"}`. Usar Pydantic com string estrita, limite bruto de 1.000 caracteres, pelo menos um caractere após remover espaços externos e rejeição de campos extras. O cliente não pode escolher a categoria, substituir o prompt ou fornecer o caminho do PDF.

| Rota | Comportamento verificável |
| --- | --- |
| `POST /triagem` | Responde `200` com `categoria`, `confianca`, `tecnico` e `modelo_versao`. Executa só a inferência local. |
| `POST /chat` | Aplica as mesmas regras de entrada e reutiliza internamente a triagem. Responde com `status`, `categoria`, `resposta` e `fontes`. |
| `GET /health` | Informa se o processo está ativo. Não chama o provedor. |
| `GET /ready` | Indica disponibilidade do modelo, índice e configuração do provedor. Responde `503` se faltar uma dependência, sem exibir valores secretos. |

| Resultado de `/chat` | HTTP | Regra |
| --- | ---: | --- |
| `respondido` | 200 | Incluir pelo menos uma fonte com `manual_id`, `pagina` (a partir de 1) e `trecho_id` recuperado nessa consulta. |
| `encaminhado` | 200 | Categoria não técnica ou confiança insuficiente. Orientar atendimento humano. |
| `sem_evidencia` | 200 | A busca não encontrou suporte suficiente ou a resposta não se sustenta nos trechos. |
| `bloqueado` | 200 | Política de entrada ou saída acionada. Mensagem fixa, sem reproduzir conteúdo do usuário ou do gerador. |
| Entrada inválida | 422 | Informar campo e motivo, omitindo o valor recebido. |
| Dependência indisponível ou tempo esgotado | 503 / 504 | Erro controlado, sem pilha de execução, segredos ou resposta inventada. |

Nos resultados sem solução, `fontes` é uma lista vazia. A categoria pode ser nula quando o bloqueio antecede o classificador. A ausência de chave de LLM não impede `/triagem`. Não repetir a classificação por chamada HTTP interna.

---

## <img src="visual/dados.svg" width="23" alt=""> Dados e treino

Usamos a primeira mensagem de cada conversa para prever a intenção do cliente. Separar os dados exigiu um cuidado extra. Havia perguntas repetidas em conjuntos diferentes, por isso removemos duplicatas antes de dividir a base.

- [Origem, licença e critérios de limpeza](dados.md)
- [Comparação de modelos e análise dos erros](../reports/validacao.md)
- [Como repetir o treino](reproducao.md)

---

## <img src="visual/guia.svg" width="23" alt=""> RAG, segurança e privacidade

- Começar com um manual autoral em português para um roteador fictício, com páginas numeradas sobre instalação, conexão, LEDs e reinício. Gerar o PDF de fonte versionada e conferir o texto extraído. Usar um PDF independente dos materiais didáticos.
- Com LangChain, dividir **por página** em trechos de até 800 caracteres, com sobreposição inicial de 120. Indexar embeddings multilíngues locais normalizados em FAISS em memória. Comparar os três vizinhos mais próximos por similaridade de cosseno. Ajustar tamanho e limiar em exemplos de desenvolvimento. Guardar versão do manual, página e ID em cada trecho.
- Aplicar filtros locais à entrada, aos trechos e à saída. Mascarar e-mail, CPF e telefone, bloquear credenciais e tentativas de substituir instruções. Em caso de dúvida, recusar. Tratar o texto recuperado como dado. Bloquear trechos que tentem comandar o modelo.
- Propor Gemini via API, configurável por ambiente. Enviar somente pergunta tratada e trechos necessários. Limitar tempo e tamanho da resposta. Pedir uma resposta estruturada com IDs de evidência e permitir abstenção. Resolver as páginas no servidor, rejeitar IDs desconhecidos e conferir suporte textual. Avaliar também a fidelidade por revisão humana.
- Registrar apenas ID aleatório, versão dos componentes, decisão, duração e contagens. Desabilitar captura do corpo em logs, exceções e rastreamento. Prever no README finalidade, acesso, retenção, descarte, limitações dos filtros e tratamento de incidentes.

---

## <img src="visual/resultado.svg" width="23" alt=""> Drift e desenho de nuvem

**Drift.** Extrair comprimento do texto, número de palavras, fração de dígitos e categoria prevista. Comparar no Evidently uma referência com um controle independente e com uma cópia degradada do controle. Simular mensagens curtas e códigos numéricos em uma fração declarada do lote. Mostrar a mudança das distribuições e explicar o que investigar. Uma mudança de distribuição isolada não comprova perda de acurácia.

**Nuvem proposta.** Desenhar no README um balanceador na AWS, réplicas da API em ECS Fargate e artefatos versionados no S3. Carregar modelo e índice por réplica antes de aceitar tráfego. Prever escala por carga, limites de chamadas externas, Secrets Manager, permissões mínimas, métricas sem conteúdo e retorno à imagem e aos artefatos anteriores. Explicar o custo de memória por réplica e onde executar a análise de drift em lote.
