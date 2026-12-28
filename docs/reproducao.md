# Como reproduzir a entrega

Este documento especifica a interface de execução que o desenvolvimento deve implementar. **Os comandos de aplicação ainda não estão disponíveis.** Ao fechar cada etapa, testar os comandos correspondentes em um ambiente novo e promover os validados para o README.

## Ambiente planejado

- Python 3.12, Git e Docker. Fixar a versão de correção do Python e a imagem base após o primeiro teste de compatibilidade.
- Manter `requirements.txt` com versões resolvidas da aplicação e `requirements-dev.txt` incluindo o primeiro arquivo, treino, MLflow, Evidently e testes. Validar os dois ambientes em Linux e o fluxo local no Windows.
- Versionar `.env.example` somente com nomes e exemplos inertes. Injetar `GEMINI_API_KEY` em tempo de execução e fixar o identificador do modelo em `LLM_MODEL`. Acesso à rede é necessário para obter dados, dependências, embeddings e usar o LLM real.
- Separar `data/`, `artifacts/` e `mlruns/` locais de `reports/` público. Excluir material privado no `.gitignore` e no `.dockerignore`. Manter apenas arquivos explicitamente revisados nos relatórios.

## Sequência planejada no PowerShell

**1. Criar um ambiente novo na raiz do clone e iniciar o MLflow no primeiro terminal.** Na entrega, selecionar o commit documentado antes de instalar as dependências.

```powershell
git clone https://github.com/primodeckers/datathon-five-phase.git
Set-Location datathon-five-phase
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\mlflow.exe server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --artifacts-destination ./mlruns
```

**2. Em outro terminal na raiz, testar e gerar os artefatos.** Os módulos abaixo representam tarefas a implementar na ordem do roteiro.

```powershell
$python = ".\.venv\Scripts\python.exe"
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
& $python -m pytest -m "not live and not integration"
& $python -m scripts.prepare_data --seed 42
& $python -m scripts.train --seed 42
& $python -m scripts.build_index
& $python -m scripts.drift --seed 42 --output reports/drift.html
& $python -m pytest -m integration
& $python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Antes de iniciar a API com geração real, fornecer as variáveis do provedor por meio do ambiente local. Reservar a marca `live` para testes com cobrança potencial e casos sintéticos. Os testes `integration` usam dependências locais e provedor simulado. Não combinar as duas marcas no mesmo teste.

**3. Verificar a API em outro terminal.** Conferir o painel em `http://127.0.0.1:5000`, o Swagger em `http://127.0.0.1:8000/docs` e o relatório no navegador.

```powershell
$api = "http://127.0.0.1:8000"
Invoke-RestMethod "$api/ready"
$body = @{texto="Como reiniciar o roteador?"} | ConvertTo-Json
Invoke-RestMethod "$api/triagem" -Method Post -ContentType "application/json" -Body $body
Invoke-RestMethod "$api/chat" -Method Post -ContentType "application/json" -Body $body
.\.venv\Scripts\python.exe -m pytest -m live
```

**4. Parar a API local e repetir a verificação no contêiner.** Usar os artefatos gerados no passo 2. A aplicação deve ler o diretório configurado por `ARTIFACT_DIR`. Preparar também os pesos dos embeddings para que o contêiner não precise de downloads na inicialização.

```powershell
docker build -t datathon-api:local .
docker run --rm -p 127.0.0.1:8000:8000 --env-file .env -e ARTIFACT_DIR=/app/artifacts --mount "type=bind,source=$($PWD.Path)\artifacts,target=/app/artifacts,readonly" datathon-api:local
```

O `.env` local do contêiner deve conter somente a configuração necessária para inferência. Expor o servidor em `0.0.0.0:8000` dentro da imagem. Conferir se o README explica como gerar e montar os artefatos antes do `docker run`.

## O que precisa se repetir

| Componente | Registrar e comparar |
| --- | --- |
| Dados | Fonte, licença, revisão imutável, SHA-256, colunas, filtros, semente e contagens por classe e divisão. Interromper se o arquivo mudar inesperadamente. |
| Classificador | Versões do código e das bibliotecas, hiperparâmetros, limiar, execução MLflow e hash do pipeline exportado. Repetir as classes dos casos fixos e comparar métricas com tolerância absoluta de 0,001 no ambiente fixado. |
| Índice | Fonte e hash do PDF, versão do extrator, tamanho e sobreposição, modelo de embeddings e revisão, IDs, páginas e limiar. Reconstruir ao mudar qualquer entrada. |
| LLM | Modelo, versão do prompt, parâmetros e IDs dos casos. Comparar decisão, fatos e fontes. A redação pode variar. |
| Drift | Mesmas colunas, lotes, tamanho, semente, transformação, versão do Evidently, teste estatístico e limiares. Verificar colunas sinalizadas e decisão global, desconsiderando datas e IDs do HTML. |
| Entrega | Commit testado, versão do Docker e resultado de cada comando. Publicar as contagens e a localização das evidências revisadas. |

Uma segunda execução deve partir de outra pasta, sem reutilizar o ambiente virtual, banco do MLflow, modelo ou índice anteriores. Se falhar, registrar o comando e corrigir a causa antes de marcar a etapa como concluída.
