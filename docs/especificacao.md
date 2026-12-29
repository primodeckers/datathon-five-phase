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

> [!IMPORTANT]
> O LangChain carrega o PDF e divide as páginas. O Ollama continua como provedor local. O Gemini 3.1 Flash-Lite foi avaliado pela API externa com o mesmo contrato de resposta. A [conferência dos requisitos](../reports/validacao.md#auditoria) distingue os testes com transporte simulado das execuções com um modelo real.

A proposta de nuvem é teórica. Interface própria, agentes autônomos, ajuste fino de LLM e infraestrutura multicloud ficam fora do escopo inicial. O Swagger da API atende à demonstração.

---

## <img src="visual/fluxo.svg" width="23" alt=""> Caminho de um chamado

### Em operação · Triagem local

<p align="center">
  <img src="visual/pipeline.svg" width="100%" alt="A API usa o modelo treinado localmente. O MLflow armazena a execução, o modelo e as métricas.">
</p>

O campo `modelo_versao` liga a previsão à execução do MLflow. O [relatório de validação](../reports/validacao.md) mostra como verificamos essa ligação nos 126 chamados de teste.

### Em operação · Consulta ao manual

<p align="center">
  <img src="visual/consulta.svg" width="100%" alt="O chat filtra a entrada, classifica o pedido, busca no PDF e só devolve uma resposta validada com fonte.">
</p>

O fluxo termina cedo se a pergunta violar uma regra de segurança, se exigir atendimento humano ou se faltar evidência no PDF. Mesmo depois da geração, uma fonte inválida impede o envio da orientação. A tabela abaixo detalha cada saída.

> [!NOTE]
> A análise de drift compara lotes de chamados. Ela roda fora do caminho de atendimento, sem atrasar cada resposta.

---

## <img src="visual/terminal.svg" width="23" alt=""> Contrato HTTP

As quatro rotas estão disponíveis no [Swagger local](http://127.0.0.1:8000/docs). A prontidão verifica a configuração do gerador sem testar a conexão ou consumir uma chamada.

Ambos os POSTs aceitam JSON como `{"texto":"Meu roteador perdeu a conexão. Como reconectar?"}`. O Pydantic exige uma string com até 1.000 caracteres antes da limpeza e rejeita campos extras. O valor normalizado deve conter algo além de espaços e caracteres de controle ou formatação. O cliente não pode escolher a categoria, substituir o prompt ou fornecer o caminho do PDF.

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

### Como o chat escolhe a fonte

<p align="center">
  <img src="visual/manual-rag.svg" width="100%" alt="O PyPDFLoader preserva a origem dos trechos. Para a pergunta sobre o botão Reset, o índice recupera a página 9 e a API confere a citação.">
</p>

1. O [PyPDFLoader do LangChain](https://reference.langchain.com/python/langchain-community/document_loaders/pdf/PyPDFLoader) usa pypdf para ler o [Guia do Usuário do Archer AX12 V1](https://static.tp-link.com/upload/manual/2023/202308/20230807/1910013387_Archer%20AX12%28EU_US%291.0_UG_V1_PT.pdf). O carregador gera um documento por página e conta a capa como página 1 ao converter o índice do LangChain. O código verifica o hash antes da leitura e confere se o arquivo mudou até o fim da extração. As 82 páginas de suporte geram 164 trechos. O divisor do LangChain prioriza seções e frases dentro de cada página, com limite de 800 caracteres e sobreposição de até 120.
2. O E5 multilíngue usa os prefixos `query:` e `passage:`. Calculamos a média dos vetores dos tokens sem o preenchimento e normalizamos o resultado. O FAISS compara os vetores de 384 dimensões por produto interno em memória.
3. Para perguntas curtas sobre reinício imediato ou troca da senha do Wi-Fi, o encoder local recebe termos adicionais do vocabulário do guia. O texto enviado ao gerador continua sendo a pergunta tratada. O FAISS retorna dez candidatos. Ao cosseno somamos 0,07 vezes a fração de termos da pergunta presentes em cada trecho. A [busca](../app/retrieval.py) compara prefixos de até seis caracteres, aproxima verbos de alteração e descarta termos genéricos. Entre os três primeiros após a reordenação, exigimos cosseno original de pelo menos 0,88 e um termo em comum. Se o melhor candidato elegível cobrir menos da metade dos termos, enviamos também o próximo elegível. Para perguntas sobre a duração do Reset físico, a consulta recebe termos sobre a pressão do botão, sem indicar a resposta nem a página. Só aceitamos o primeiro candidato elegível que mencione botão, Reset e segundos. Isso evita confundir o procedimento com um clique em RESTORE no painel.
4. O [prompt ax12-guia-2](../app/provider.py) pede frases consecutivas de um único trecho ou uma resposta vazia. O servidor confere o ID, o texto literal e os limites das frases. A verificação reconhece notas, dicas, descrições da tabela de LEDs e o início da descrição do botão WPS/Reset na tabela do painel traseiro. Nessa tabela, um segundo inicia o WPS. Segurar por cerca de seis segundos restaura a configuração de fábrica. Na página 35, a resposta pode omitir o título do procedimento de troca de nome e senha do Wi-Fi se reproduzir todo o texto que o segue, incluindo o aviso de desconexão. A página vem do índice e corresponde à contagem do visualizador, incluindo a capa. A resposta está limitada a 800 caracteres, com até 512 tokens de geração.
5. Nos [ensaios publicados](../reports/validacao.md#auditoria), o Ollama serviu o Gemma 3 localmente e o Gemini respondeu pela API `generateContent`. O [adaptador Gemini](../app/provider.py) envia o esquema de resposta em `responseJsonSchema` e recusa gerações interrompidas. O servidor mantém a exigência de uma única fonte para uma resposta técnica nos dois provedores. Os limites de espera por operação HTTP são 90 segundos no Ollama e 45 no Gemini.

### O que sai da API

A [análise de privacidade](../README.md#privacidade) separa controles locais de decisões de governança para uso com clientes reais. O [T09](../tests/test_context.py) inspeciona exatamente o que chega ao gerador simulado.

O filtro procura tentativas de mudar instruções e padrões de credenciais. Antes da geração, a aplicação substitui e-mail, CPF e telefone por `[dado]`. O provedor recebe a pergunta tratada e o ID e o texto de até dois trechos, além das instruções fixas. A aplicação rejeita respostas com padrões de dados pessoais ou instruções bloqueadas.

> [!WARNING]
> As regras podem deixar passar nomes, dados escritos por extenso ou instruções disfarçadas. Use apenas dados fictícios. A conferência literal evita passos inventados, mas uma frase verdadeira ainda pode ser inadequada à pergunta.

## <img src="visual/terminal.svg" width="23" alt=""> Eventos de atendimento

O [middleware](../app/observability.py) atribui um UUID aleatório a cada POST de triagem e de chat. O cabeçalho `X-Request-ID` permite localizar o evento correspondente, inclusive em rejeições 422. A duração vai da entrada na aplicação até a resposta estar disponível, antes da transferência do corpo.

| Campo do evento | Conteúdo |
| --- | --- |
| `id` e `rota` | Identificador criado pelo servidor e caminho sem parâmetros |
| `http` e `decisao` | Código HTTP e resultado do chat, `classificado`, `invalido`, `indisponivel`, `tempo_esgotado` ou `erro` |
| `modelo_versao` | Execução do classificador carregado ou `null` se ausente |
| `duracao_ms` | Duração medida com relógio monotônico em milissegundos |

O evento não inclui o texto, a resposta, cabeçalhos ou detalhes de exceções. O comando do README desativa o log de acesso do Uvicorn para que a URL completa não seja registrada em paralelo. O relatório de drift é calculado em lote com dados sintéticos e não lê esses eventos.


---

## <img src="visual/resultado.svg" width="23" alt=""> Drift e desenho de nuvem

<p align="center">
  <img src="visual/drift.svg" width="100%" alt="A referência é comparada primeiro ao controle e depois à cópia com 215 códigos curtos. As quatro colunas mudam na simulação.">
</p>

O [experimento](../scripts/drift.py) calcula os [quatro sinais](dados.md) localmente. O [Evidently](https://docs.evidentlyai.com/metrics/preset_data_drift) compara cada cenário com a referência. Fixamos Kolmogorov–Smirnov para os três sinais numéricos e qui-quadrado para as categorias previstas. Cada teste sinaliza mudança com p abaixo de 0,05. O alerta global exige pelo menos duas das quatro colunas.

Os limiares servem para esta demonstração. Os indicadores se relacionam entre si e as contagens têm valores repetidos. Consulte a [análise do controle e da simulação](../reports/validacao.md) antes de interpretar um alerta como mudança de qualidade.

### Da execução local à proposta de nuvem

O [Dockerfile](../Dockerfile) serve a FastAPI na porta 8000, com UID 10001 e verificação de processo em `/health`. O [T12](../tests/test_docker.py) monta os artefatos em modo somente leitura e testa o Ollama do host. Treino, criação do índice, MLflow e relatório de drift rodam fora da imagem.

A [proposta na AWS](../README.md#nuvem) separa distribuição de tráfego, preparação da tarefa e inferência. O manifesto da implantação teria de vir de uma origem confiável e incluir o SHA-256 do classificador antes de `joblib.load`. Essa verificação de implantação e a coleta de sinais em produção ficam fora do protótipo.
