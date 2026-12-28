# ![Copiloto de suporte · MLET Datathon](docs/visual/capa.svg)

<img src="docs/visual/tags/api.svg" width="402" alt="API · Python 3.12 · FastAPI · Pydantic · Uvicorn"> <img src="docs/visual/tags/modelo.svg" width="402" alt="ML · scikit-learn · NumPy · joblib · MLflow · SQLite"><br>
<img src="docs/visual/tags/dev.svg" width="402" alt="DEV · Git · uv · Ruff · pytest · pytest-socket · HTTPX2"> <img src="docs/visual/tags/nlp.svg" width="402" alt="NLP · TF-IDF · N-gramas · Regressão logística · Classificação"><br>
<img src="docs/visual/tags/dados.svg" width="402" alt="DADOS · Deduplicação · Mascaramento · Estratificação"> <img src="docs/visual/tags/metricas.svg" width="402" alt="MÉTRICAS · Acurácia · F1 macro · Recall · Matriz de confusão"><br>
<img src="docs/visual/tags/mlops.svg" width="402" alt="MLOps · Tracking · CI · GitHub Actions · SHA-256"> <img src="docs/visual/tags/testes.svg" width="402" alt="TESTES · Unitários · Integração · Reprodutibilidade"><br>
<img src="docs/visual/tags/rag.svg" width="402" alt="ETAPA 2 · RAG · LangChain · FAISS · Gemini"> <img src="docs/visual/tags/busca.svg" width="402" alt="ETAPA 2 · Chunking · Embeddings · Busca vetorial · Guardrails"><br>
<img src="docs/visual/tags/drift.svg" width="402" alt="ETAPA 3 · Evidently AI · Data drift · Observabilidade"> <img src="docs/visual/tags/nuvem.svg" width="402" alt="ETAPA 4 · Docker · AWS · ECS Fargate · S3 · LGPD">

<p align="center">
  <a href="docs/roteiro.md">Roteiro</a> •
  <a href="docs/especificacao.md">Arquitetura</a> •
  <a href="docs/dados.md">Dados</a> •
  <a href="docs/testes.md">Testes</a> •
  <a href="reports/validacao.md">Resultados</a> •
  <a href="docs/reproducao.md">Reprodução</a>
</p>

## <img src="docs/visual/arquitetura.svg" width="23" alt=""> Como a triagem funciona

![O treino registra o modelo no MLflow e salva uma cópia local. A API carrega essa cópia para classificar os chamados.](docs/visual/fluxo-triagem.svg)

“Como reiniciar o roteador?” e “Quero cancelar meu plano de internet” chegam pelo mesmo canal. A primeira pergunta pede uma orientação técnica. A segunda precisa ir para a equipe que cuida do contrato.

A API separa esses pedidos em nove categorias. Hoje, a triagem roda localmente e devolve a categoria, a confiança e a versão do modelo. Na [próxima etapa](docs/roteiro.md), os chamados técnicos poderão receber uma resposta com a página do manual que sustenta a orientação.

O treino salva o modelo em `artifacts/triagem.joblib` e registra uma cópia no MLflow. A API lê o arquivo uma vez, na inicialização. Assim, cada pedido pode ser classificado mesmo com o servidor de experimentos desligado.

## <img src="docs/visual/resultado.svg" width="23" alt=""> Desempenho da triagem

No teste reservado, a regressão logística com TF-IDF acertou **103 de 126** chamados (81,75%). O F1 macro foi **0,8074** e o recall de suporte técnico foi **80%** (12 de 15). A base é sintética. Consulte as [decisões de dados](docs/dados.md) antes de extrapolar os resultados.

## <img src="docs/visual/terminal.svg" width="23" alt=""> Execução no Windows

Use Git, Python 3.12.10 e dois terminais na raiz do clone. As dependências e os dados públicos requerem internet no primeiro uso. O download é verificado por SHA-256. O treinamento gera os artefatos locais que a API carrega ao iniciar.

### 01 · Instale as dependências e inicie o MLflow

```powershell
git clone https://github.com/primodeckers/datathon-five-phase.git
Set-Location datathon-five-phase
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
$env:MLFLOW_ENABLE_TELEMETRY = "false"
.\.venv\Scripts\python.exe -m mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --artifacts-destination ./mlruns --workers 1
```

### 02 · Treine o modelo e inicie a API

Quando o [MLflow local](http://127.0.0.1:5000) abrir no navegador, execute os comandos em um segundo terminal, na pasta do projeto.

```powershell
$py = ".\.venv\Scripts\python.exe"
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
$env:MLFLOW_ENABLE_TELEMETRY = "false"
& $py -m pytest -q --allow-hosts=127.0.0.1,::1,localhost --allow-unix-socket -m "not integration and not live"
& $py -m scripts.prepare_data --seed 42
& $py -m scripts.train --seed 42
& $py -m pytest -q -m integration
& $py -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### 03 · Compare dois chamados no Swagger

No [Swagger](http://127.0.0.1:8000/docs), abra `POST /triagem`, clique em **Try it out** e execute um exemplo de cada vez. Para conferir qual modelo respondeu, procure o valor de `modelo_versao` no experimento `triagem-suporte` do MLflow.

| Corpo JSON | Categoria esperada | `tecnico` |
| --- | --- | --- |
| `{"texto":"Como reiniciar o roteador?"}` | `suporte_tecnico` | `true` |
| `{"texto":"Quero cancelar meu plano de internet."}` | `cancelamento` | `false` |

A entrada aceita apenas `texto`, com até 1.000 caracteres e conteúdo não vazio. Dados inválidos retornam 422. A confiança é a probabilidade estimada pelo classificador. Para seguir ao futuro RAG, a classe vencedora deve ser técnica e a confiança deve alcançar 0,20.

`GET /health` verifica o processo e `GET /ready` informa a versão ou retorna 503 se o modelo não estiver disponível. Em caso de 503, confira `ARTIFACT_DIR` (padrão `artifacts`), gere `triagem.joblib` e reinicie a API. Use somente artefatos locais de origem confiável. O serviço de inferência requer apenas `requirements.txt` e o modelo gerado. O MLflow pode ficar desligado durante a inferência.

> [!TIP]
> Para comparar os modelos no MLflow, selecione `majoritaria` e `tfidf-logistica`. Use `validation_f1_macro` para dar o mesmo peso a cada uma das nove categorias.

## <img src="docs/visual/guia.svg" width="23" alt=""> Guia de leitura

| Para consultar | Documento |
| --- | --- |
| Ordem das tarefas, estimativas, critérios de conclusão e vídeo STAR | [Roteiro](docs/roteiro.md) |
| Pesos da avaliação, contratos HTTP e arquitetura | [Especificação](docs/especificacao.md) |
| Distribuição, métricas por classe e reprodução do treino | [Validação da etapa 1](reports/validacao.md) |
| Cenários, métricas, metas internas e evidências | [Plano de testes](docs/testes.md) |
| Ambiente, comandos previstos e verificação em clone limpo | [Reprodutibilidade](docs/reproducao.md) |
| Commits pequenos e push ao final de cada etapa | [Fluxo de trabalho](AGENTS.md) |

O [roteiro de entrega](docs/roteiro.md) também cobre a simulação de drift, o empacotamento com Docker, a proposta de nuvem, a proteção de dados e o vídeo de cinco minutos.
