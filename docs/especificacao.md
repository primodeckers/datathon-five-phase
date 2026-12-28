# Especificação do copiloto de suporte

O enunciado do Datathon da Fase 5 (pp. 2–4) define o que será avaliado. As tecnologias escolhidas entre as alternativas, os contratos HTTP, os parâmetros e os critérios internos abaixo são propostas do projeto.

## Critérios da banca

| Critério | Peso | Evidência a entregar |
| --- | ---: | --- |
| Modelagem e tracking | 20% | Script de treino com dados públicos, modelo clássico, inferência pela FastAPI e execuções no servidor MLflow local com acurácia e F1 |
| RAG e guardrails | 30% | `/chat`, leitura e divisão do PDF, busca vetorial, geração por LLM via API limitada ao manual e bloqueio de instruções inseguras |
| Observabilidade e validação | 20% | Validação dos chamados na API, script de simulação e relatório HTML do Evidently com drift visível |
| Nuvem e governança | 15% | README explicando como escalar o contêiner na nuvem e proteger dados pessoais antes do envio ao LLM |
| Engenharia e apresentação | 15% | Código completo, `Dockerfile`, `requirements.txt`, API local em execução e vídeo STAR de 5 minutos com API, MLflow e interpretação do drift |

A proposta de nuvem é teórica. Interface própria, agentes autônomos, ajuste fino de LLM e infraestrutura multicloud ficam fora do escopo inicial. O Swagger da API atende à demonstração.

## Fluxo de uma solicitação

```mermaid
flowchart TD
    A["POST /chat"] --> B{"Entrada válida?"}
    B -->|Não| C["422 sem eco do texto"]
    B -->|Sim| D["Redação local de dados pessoais e filtro de instruções"]
    D -->|Bloqueada| E["Recusa padronizada"]
    D -->|Permitida| F["Classificador local"]
    F -->|Não técnico ou incerto| G["Encaminhar sem LLM"]
    F -->|Técnico| H["Buscar no manual com FAISS"]
    H -->|Sem evidência| I["Informar ausência de fonte"]
    H -->|Com evidência| J["Revisar contexto e consultar LLM"]
    J --> K{"Saída segura com fonte válida?"}
    K -->|Sim| L["Resposta com página"]
    K -->|Não| E
```

O treinamento e a simulação de drift são processos separados da API. O drift compara **lotes** de entradas com uma referência. A geração do HTML não deve bloquear uma solicitação individual.

## Contrato planejado da FastAPI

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

## Dados e treino

1. Avaliar primeiro a base [Brazilian Customer Service Conversations](https://huggingface.co/datasets/RichardSakaguchiMS/brazilian-customer-service-conversations). A ficha descreve conversas sintéticas em português com intenção `suporte_tecnico`. Simular o chamado a partir da primeira mensagem do cliente e usar `metadata.intent` como alvo. Verificar nos arquivos se a mensagem inicial contém o problema e se os rótulos são utilizáveis.
2. Conferir licença, revisão, contagens, distribuição, duplicatas e exemplos de erros de rótulo. Se predominarem saudações ou faltar cobertura técnica, avaliar [Customer Support Tickets](https://huggingface.co/datasets/Tobi-Bueck/customer-support-tickets) com `subject` e `body` como entrada e `queue` como alvo. Nesse caso alinhar idioma, manual e exemplos antes de prosseguir. Registrar a decisão e as limitações.
3. Usar a mesma limpeza local no treino e na API. Excluir respostas do atendente, metadados de classificação e identificadores das variáveis de entrada. Preservar as divisões originais se forem independentes. Caso contrário, separar por grupos de textos equivalentes, buscando 70/15/15 e preservando classes, com semente 42.
4. Comparar `DummyClassifier` majoritário com `Pipeline` de TF-IDF e regressão logística do scikit-learn. Ajustar vocabulário e pesos apenas no treino. Usar validação para escolher parâmetros e limiar de confiança, observando F1 macro, recall da classe técnica e custo de acionar o RAG indevidamente. Abrir teste reservado uma vez após congelar as escolhas.
5. Registrar no MLflow local a versão do código e dos dados, semente, parâmetros, acurácia, F1 macro, métricas por classe, matriz de confusão e pipeline completo. Associar a inferência ao identificador da execução selecionada.

## RAG, segurança e privacidade

- Começar com um manual autoral em português para um roteador fictício, com páginas numeradas sobre instalação, conexão, LEDs e reinício. Gerar o PDF de fonte versionada e conferir o texto extraído. Usar um PDF independente dos materiais didáticos.
- Com LangChain, dividir **por página** em trechos de até 800 caracteres, com sobreposição inicial de 120. Indexar embeddings multilíngues locais normalizados em FAISS em memória. Comparar os três vizinhos mais próximos por similaridade de cosseno. Ajustar tamanho e limiar em exemplos de desenvolvimento. Guardar versão do manual, página e ID em cada trecho.
- Aplicar filtros locais à entrada, aos trechos e à saída. Mascarar e-mail, CPF e telefone, bloquear credenciais e tentativas de substituir instruções. Em caso de dúvida, recusar. Tratar o texto recuperado como dado. Bloquear trechos que tentem comandar o modelo.
- Propor Gemini via API, configurável por ambiente. Enviar somente pergunta tratada e trechos necessários. Limitar tempo e tamanho da resposta. Pedir uma resposta estruturada com IDs de evidência e permitir abstenção. Resolver as páginas no servidor, rejeitar IDs desconhecidos e conferir suporte textual. Avaliar também a fidelidade por revisão humana.
- Registrar apenas ID aleatório, versão dos componentes, decisão, duração e contagens. Desabilitar captura do corpo em logs, exceções e rastreamento. Prever no README finalidade, acesso, retenção, descarte, limitações dos filtros e tratamento de incidentes.

## Drift e desenho de nuvem

**Drift.** Extrair comprimento do texto, número de palavras, fração de dígitos e categoria prevista. Comparar no Evidently uma referência com um controle independente e com uma cópia degradada do controle. Simular mensagens curtas e códigos numéricos em uma fração declarada do lote. Mostrar a mudança das distribuições e explicar o que investigar. Uma mudança de distribuição isolada não comprova perda de acurácia.

**Nuvem proposta.** Desenhar no README um balanceador na AWS, réplicas da API em ECS Fargate e artefatos versionados no S3. Carregar modelo e índice por réplica antes de aceitar tráfego. Prever escala por carga, limites de chamadas externas, Secrets Manager, permissões mínimas, métricas sem conteúdo e retorno à imagem e aos artefatos anteriores. Explicar o custo de memória por réplica e onde executar a análise de drift em lote.
