# Datathon · Fase 5 — Copiloto de suporte

Uma API para classificar chamados, consultar um manual em PDF quando o problema for técnico e responder com a página usada como evidência. Um experimento em lote deve mostrar quando os dados recebidos mudam de perfil.

**Etapa 1 · Triagem local** — a API classifica chamados em nove intenções e indica quando encaminhar para suporte técnico. A geração de respostas com PDF começa na [etapa 2](docs/roteiro.md). A triagem não depende de uma chave de LLM.

## Resultados da triagem

No teste reservado, a regressão logística com TF-IDF acertou **103 de 126** chamados (81,75%). O F1 macro foi **0,8074** e o recall de suporte técnico foi **80%** (12 de 15). A base é sintética. Consulte as [decisões de dados](docs/dados.md) antes de extrapolar os resultados.

## Executar no Windows com PowerShell

Use Git, Python 3.12.10 e dois terminais na raiz do clone. As dependências e os dados públicos requerem internet no primeiro uso. O download é verificado por SHA-256. O treinamento gera os artefatos locais que a API carrega ao iniciar.

**Terminal 1 — instalar e iniciar o [MLflow local](http://127.0.0.1:5000).**

```powershell
git clone https://github.com/primodeckers/datathon-five-phase.git
Set-Location datathon-five-phase
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
$env:MLFLOW_ENABLE_TELEMETRY = "false"
.\.venv\Scripts\python.exe -m mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --artifacts-destination ./mlruns --workers 1
```

**Terminal 2 — preparar dados, treinar, validar e iniciar a API.** Aguarde o servidor do primeiro terminal ficar disponível.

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

No [Swagger](http://127.0.0.1:8000/docs), abra `POST /triagem`, clique em **Try it out** e execute os exemplos abaixo. O campo `modelo_versao` corresponde ao ID da execução `tfidf-logistica` no experimento `triagem-suporte`. Compare com `majoritaria` usando as métricas de validação.

| Corpo JSON | Categoria esperada | `tecnico` |
| --- | --- | --- |
| `{"texto":"Como reiniciar o roteador?"}` | `suporte_tecnico` | `true` |
| `{"texto":"Quero cancelar meu plano de internet."}` | `cancelamento` | `false` |

A entrada aceita apenas `texto`, com até 1.000 caracteres e conteúdo não vazio. Dados inválidos retornam 422. A confiança é a probabilidade estimada pelo classificador. Para seguir ao futuro RAG, a classe vencedora deve ser técnica e a confiança deve alcançar 0,20.

`GET /health` verifica o processo e `GET /ready` informa a versão ou retorna 503 se o modelo não estiver disponível. Em caso de 503, confira `ARTIFACT_DIR` (padrão `artifacts`), gere `triagem.joblib` e reinicie a API. Use somente artefatos locais de origem confiável. O serviço de inferência requer apenas `requirements.txt` e o modelo gerado. O MLflow pode ficar desligado durante a inferência.

## Como vamos demonstrar o projeto

1. Um pedido de cancelamento segue para atendimento sem usar o modelo generativo.
2. Uma dúvida sobre o roteador aciona a busca no manual. A resposta identifica a página que sustenta a orientação.
3. Uma pergunta sem evidência recebe uma mensagem de limite. Uma tentativa de ignorar o manual é bloqueada.
4. Uma simulação compara chamados de referência com um lote degradado. O relatório HTML do Evidently mostra quais distribuições mudaram.

## Documentação

| Para consultar | Documento |
| --- | --- |
| Ordem das tarefas, estimativas, critérios de conclusão e vídeo STAR | [Roteiro](docs/roteiro.md) |
| Pesos da avaliação, contratos HTTP e arquitetura | [Especificação](docs/especificacao.md) |
| Distribuição, métricas por classe e reprodução do treino | [Validação da etapa 1](reports/validacao.md) |
| Cenários, métricas, metas internas e evidências | [Plano de testes](docs/testes.md) |
| Ambiente, comandos previstos e verificação em clone limpo | [Reprodutibilidade](docs/reproducao.md) |
| Commits pequenos e push ao final de cada etapa | [Fluxo de trabalho](AGENTS.md) |

## Entrega planejada

As próximas etapas incluem pipeline RAG com guardrails, simulação de drift e relatório HTML, Dockerfile, arquitetura de nuvem, proteção de dados e vídeo STAR de cinco minutos.
