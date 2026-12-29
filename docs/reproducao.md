[Copiloto de suporte](../README.md)　/　Operação

# <img src="visual/reproducao.svg" width="30" alt=""> Como reproduzir o projeto

Para repetir a triagem, o chat e a simulação de drift em um clone limpo, siga o [passo a passo do README](../README.md). Depois, compare os números com o [relatório de validação](../reports/validacao.md).

## <img src="visual/terminal.svg" width="23" alt=""> Ambiente local

- Git e Python 3.12.10. Para o T12, use Docker Desktop com contêineres Linux em x86-64 e Ollama com `gemma3:12b` no Windows.
- `requirements.txt` contém as versões da API. `requirements-dev.txt` inclui o primeiro arquivo, treino, MLflow, testes e Evidently 0.7.23. Mantemos pandas 2.3.3 porque o Evidently importa uma função removida no pandas 3. As dependências diretas estão nos arquivos `.in`. Para atualizar, executar `uv pip compile --universal --no-annotate --no-header requirements.in -o requirements.txt`, repetir para `requirements-dev.in` e `requirements-dev.txt` e reinserir `-r requirements.txt` no início do arquivo de desenvolvimento.
- Para o chat local, mantenha o Ollama em execução. A instalação inicial busca bibliotecas, dados públicos e pesos pela internet. Depois disso, a consulta ao guia do Archer AX12 com o Gemma roda localmente.
- Separar `data/`, `artifacts/` e `mlruns/` locais de `reports/` público. Excluir material privado no `.gitignore` e no `.dockerignore`. Manter apenas arquivos explicitamente revisados nos relatórios.

## <img src="visual/testes.svg" width="23" alt=""> Conferência da triagem

Com a API rodando, abra um terceiro terminal no diretório do projeto.

```powershell
$api = "http://127.0.0.1:8000"
Invoke-RestMethod "$api/health"
Invoke-RestMethod "$api/ready"
$body = @{texto="Como reiniciar o roteador?"} | ConvertTo-Json
Invoke-RestMethod "$api/triagem" -Method Post -ContentType "application/json" -Body $body
```

O valor de `modelo_versao` deve coincidir nas duas últimas respostas. Procure esse identificador no MLflow e compare as métricas. O comando `.\.venv\Scripts\python.exe -m pytest -m integration` faz a conferência dos artefatos e das previsões de todo o conjunto de teste.

## <img src="visual/arquitetura.svg" width="23" alt=""> Como atualizar as figuras

Os diagramas da API e do chat e o gráfico de divisão dos dados saem de [um gerador em Python](../scripts/gerar_diagramas.py). Se mudar uma rota ou a quantidade de chamados, ajuste os valores no gerador e execute na raiz do projeto.

```powershell
.\.venv\Scripts\python.exe -m scripts.gerar_diagramas
.\.venv\Scripts\python.exe -m pytest tests/test_docs.py -q
```

Confira se cada ponto luminoso segue a seta correspondente e se a legenda representa o estado atual do código. O teste compara as figuras salvas com a saída do gerador.

## <img src="visual/guia.svg" width="23" alt=""> Manual, índice e chat

O comando abaixo baixa o [Guia do Usuário do Archer AX12 V1 em português](https://static.tp-link.com/upload/manual/2023/202308/20230807/1910013387_Archer%20AX12%28EU_US%291.0_UG_V1_PT.pdf) diretamente da TP-Link. O PDF fica em `artifacts/archer-ax12-v1-pt.pdf` no diretório padrão, fora do Git. A [fonte do download](../app/source.py) fixa a edição 1910013387 e valida o SHA-256 antes da indexação e na abertura da API.

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m scripts.build_index
Get-FileHash artifacts/archer-ax12-v1-pt.pdf -Algorithm SHA256
Get-Content artifacts/index.json
```

O [PyPDFLoader](../app/manual.py) do LangChain lê uma página por vez. O primeiro documento recebe o número 1, que corresponde à capa no leitor de PDF. Se o ambiente já existia antes dessa mudança, instale as dependências com `& $python -m pip install -r requirements-dev.txt`, repita a indexação e reinicie a API. Para Docker, [reconstrua a imagem](../README.md#docker).

O hash esperado é `20c93199620aef5ab613d8aa9e666418e0476ac5d81785b887d256f522214540`. A indexação produz 164 trechos em 82 páginas úteis. Se já havia um índice de outra edição, rode o comando e reinicie a API. Se a cópia local falhar na verificação, mova o PDF afetado para fora de `artifacts/` e repita. Se a origem mudar, revise a edição e as anotações antes de atualizar o hash.

O primeiro preparo também baixa o [E5 quantizado](https://huggingface.co/Xenova/multilingual-e5-small/tree/761b726dd34fb83930e26aab4e9ac3899aa1fa78) e o tokenizador para `artifacts/e5/`. O [encoder](../app/embeddings.py) confere os dois hashes. O manifesto vincula `manual.npy` ao PDF, aos trechos e à revisão do E5. Ao mudar o manual, gere o índice de novo e reinicie a API. Se um peso estiver corrompido, remova apenas o arquivo afetado e repita a indexação.

### Escolha do provedor

Copie `.env.example` para `.env` na primeira execução. Variáveis já definidas no processo têm prioridade. Reinicie a API depois de mudar a configuração.

| Opção | Configuração |
| --- | --- |
| [Ollama local](https://docs.ollama.com/api/chat) | `LLM_PROVIDER=ollama` e `LLM_MODEL=gemma3:12b`. Execute `ollama pull gemma3:12b` e confira com `ollama list`. A API nativa acessa `127.0.0.1:11434`. A imagem usa `host.docker.internal:11434`. |
| [Gemini](https://ai.google.dev/api/generate-content) | `LLM_PROVIDER=gemini`, `LLM_MODEL` com o identificador do modelo habilitado e `GEMINI_API_KEY` apenas no ambiente local. Use um modelo com [saída estruturada](https://ai.google.dev/gemini-api/docs/structured-output). |

> [!IMPORTANT]
> O Gemini recebe a pergunta tratada e os trechos selecionados. Pode haver cobrança. A avaliação usou perguntas sintéticas e trechos do manual público. Não há troca automática de provedor.

<a id="ensaio-gemini"></a>

### Como testar o Gemini mantendo o Ollama como padrão

Preencha apenas `GEMINI_API_KEY` no `.env` local. Mantenha os valores de `LLM_PROVIDER` e `LLM_MODEL` do [exemplo](../.env.example). Escolha um modelo habilitado na conta. Os dois argumentos abaixo valem só para esta execução.

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m scripts.evaluate_chat final --provider gemini --model gemini-3.1-flash-lite
& $python -m scripts.evaluate_chat reset --provider gemini --model gemini-3.1-flash-lite
& $python -m scripts.evaluate_chat reserva --provider gemini --model gemini-3.1-flash-lite
& $python -m scripts.evaluate_chat dev --provider gemini --model gemini-3.1-flash-lite
```

Cada comando é independente. Na avaliação com o classificador e o índice publicados, as quatro baterias somaram 62 casos e 27 tentativas de geração antes de qualquer repetição. O restante foi resolvido localmente. Execute um grupo de cada vez e confira a cota disponível antes de repetir.

Confira na segunda linha o provedor, o modelo e a versão do prompt. Guarde as contagens, os IDs dos erros e as páginas citadas. Sem chave, o comando para antes da primeira chamada. Uma falha de serviço aparece na linha do caso e o processo termina com erro. Uma resposta incorreta aparece na avaliação por caso, mesmo quando o processo termina com sucesso. Para usar o Gemini no servidor, altere também as duas variáveis da tabela e reinicie a API. Mantenha o arquivo com a chave fora do Git e da imagem Docker.

Para investigar um 504, registre o ID e confira se o erro se repete. O limite do cliente Gemini é de 45 segundos por operação HTTP. Se aparecer `sem_evidencia` com uma chamada, confira se a saída contém um único ID e frases literais completas. Com zero chamadas, verifique primeiro a recuperação dos trechos. Veja os exemplos de R02, R05 e R07 na [avaliação real](../reports/validacao.md#auditoria).

### Avaliação com o modelo escolhido

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m scripts.evaluate_chat dev
& $python -m scripts.evaluate_chat reserva
& $python -m pytest -q -s -m live
```

Os dois testes `live` cobrem `final` (25 casos) e `reset` (duas reformulações). Para inspecionar somente o botão, use `& $python -m scripts.evaluate_chat reset`. A bateria `reserva` tem 20 perguntas separadas. Compare a primeira medição com as repetições no [relatório](../reports/validacao.md#auditoria).

A bateria `live` usa a FastAPI no próprio processo, o classificador salvo, o FAISS e a API real do modelo. A saída mostra IDs, páginas, decisões e contagens. Para repetir a chamada pelo servidor com o corpo do exemplo anterior, use `Invoke-RestMethod "$api/chat" -Method Post -ContentType "application/json" -Body $body`.

## <img src="visual/terminal.svg" width="23" alt=""> Como conferir um evento da API

Inicie o Uvicorn com `--no-access-log` conforme o README. No terceiro terminal, envie um chamado inválido e compare `X-Request-ID` com `id` no terminal da API. No PowerShell 7, use o comando abaixo.

```powershell
$r = Invoke-WebRequest "$api/chat" -Method Post -ContentType "application/json" -Body '{"texto":" "}' -SkipHttpErrorCheck
$r.StatusCode
$r.Headers["X-Request-ID"]
```

O status esperado é 422 e a decisão é `invalido`. Para repetir com sucesso, use a pergunta do exemplo de triagem e confira o novo identificador.

## <img src="visual/resultado.svg" width="23" alt=""> Como repetir a simulação de drift

Com o conjunto de treino e o classificador já preparados, o script roda localmente, sem iniciar a API, o Ollama ou o servidor MLflow. Para comparar com a versão publicada sem sobrescrevê-la, grave a nova saída na pasta temporária.

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m scripts.drift --seed 42 --output tmp/drift.html
& $python -m pytest -q -m integration tests/test_drift.py tests/test_published_drift.py
Invoke-Item .\tmp\drift.html
```

Compare `tmp/drift.json` com o [resumo publicado](../reports/drift.json). Confira as decisões, os tamanhos dos lotes e os valores de p. O teste exige contagens e decisões idênticas. Entre instalações, aceita uma diferença relativa de até `1e-10` nos valores de p e ignora o identificador `modelo_versao`, que muda a cada treino. Na aba **Metrics**, expanda uma linha para comparar as distribuições. Em **Tests**, a falha dos testes de estabilidade confirma a mudança simulada. O [relatório de validação](../reports/validacao.md) explica os números.

Para atualizar os artefatos públicos, rode `python -m scripts.drift --seed 42 --output reports/drift.html` e depois `python -m scripts.gerar_diagramas`. O diagrama usa as contagens de `reports/drift.json`. Abra o HTML sem rede e repita os testes de publicação e das figuras antes do commit.

## <img src="visual/roteiro.svg" width="23" alt=""> Conferência do contêiner

Siga a seção [API em Docker](../README.md#docker) na raiz do clone. O [Dockerfile](../Dockerfile) fixa a imagem Python 3.12.10 slim Bookworm pelo digest, instala `libgomp1` e as versões de [execução](../requirements.txt) e inicia o Uvicorn com UID 10001. A imagem usa um processo por contêiner. O [contexto](../.dockerignore) permite apenas os módulos Python de `app/` e o arquivo de dependências. Nenhum download de dados é necessário ao subir a API.

```powershell
docker inspect datathon-api --format '{{.State.Health.Status}}'
docker logs --tail 10 datathon-api
Invoke-RestMethod http://127.0.0.1:18000/ready
.\.venv\Scripts\python.exe -m pytest -q -m docker tests/test_docker.py
```

| Sintoma | Conferência |
| --- | --- |
| `healthy` com `/ready` em 503 | O Docker consulta `/health`, que verifica o processo. Veja os três indicadores de `/ready`. Use `ARTIFACT_DIR` com o caminho interno da montagem, por padrão `/app/artifacts`. |
| `classificador` ou `indice` falso | Refaça o treino ou a indexação no host e recrie o contêiner. Use só arquivos de origem confiável. O carregamento de um `joblib` de terceiros pode executar código. |
| `/ready` em 200 e resposta técnica em 503 ou 504 | A prontidão confere a configuração. Verifique o serviço Ollama, `ollama list` e a conexão via `host.docker.internal`, selecionada por `OLLAMA_VIA_DOCKER=1` na imagem. |
| Porta 18000 ocupada | Mude apenas a porta do host no comando `-p` e nos endereços de consulta. O T12 escolhe uma porta livre no endereço local. |

A execução usa duas variáveis explícitas para o gerador. Evite passar o `.env` inteiro à imagem. O teste T12 reconstrói a imagem, inicia seu próprio contêiner e o remove ao terminar. A pasta local de artefatos permanece intacta.

## <img src="visual/resultado.svg" width="23" alt=""> O que precisa se repetir

| Componente | Registrar e comparar |
| --- | --- |
| Dados | Fonte, licença, revisão imutável, SHA-256, colunas, filtros, semente e contagens por classe e divisão. Interromper se o arquivo mudar inesperadamente. |
| Classificador | Versões do código e das bibliotecas, hiperparâmetros, limiar, execução MLflow e hash do pipeline exportado. Repetir as classes dos casos fixos e comparar métricas com tolerância absoluta de 0,001 no ambiente fixado. |
| Índice | Fonte e hash do PDF, versão do extrator, tamanho e sobreposição, modelo de embeddings e revisão, IDs, páginas e limiar. Reconstruir ao mudar qualquer entrada. |
| LLM | Modelo, versão do prompt, parâmetros e IDs dos casos. Comparar decisão, fatos e fontes. A redação pode variar. |
| Drift | Mesmas colunas, lotes, tamanho, semente, transformação, versão do Evidently, teste estatístico e limiares. Verificar colunas sinalizadas e decisão global, desconsiderando datas e IDs do HTML. |
| Entrega | Commit testado, versão do Docker e resultado de cada comando. Publicar as contagens e a localização das evidências revisadas. |

### Clone isolado · T01 a T12

Para repetir a [validação técnica](../reports/validacao.md), faça outro clone em uma pasta nova. A sequência abaixo usa o SQLite local do MLflow nessa pasta. Para abrir a interface do MLflow em vez de trabalhar só com o banco, siga os passos 01 e 02 do README. O teste do Docker precisa do Docker Desktop e do Ollama no host. O projeto não requer os arquivos das aulas.

```powershell
git clone https://github.com/primodeckers/datathon-five-phase.git validacao-datathon
Set-Location validacao-datathon
uv venv --python 3.12.10
uv pip install -r requirements-dev.txt
uv pip check
$python = ".\.venv\Scripts\python.exe"
$env:MLFLOW_TRACKING_URI = "sqlite:///mlflow.db"
$env:MLFLOW_ENABLE_TELEMETRY = "false"
Copy-Item .env.example .env
ollama pull gemma3:12b
& $python -m ruff check .
& $python -m ruff format --check .
& $python -m pytest -q --allow-hosts=127.0.0.1,::1,localhost --allow-unix-socket
& $python -m scripts.prepare_data --seed 42
& $python -m scripts.train --seed 42
& $python -m scripts.build_index
& $python -m scripts.drift --seed 42 --output tmp/drift.html
& $python -m pytest -q -m integration
& $python -m pytest -q -s -m live
& $python -m pytest -q -m docker tests/test_docker.py
git status -sb
```

Execute cada comando após o anterior terminar com sucesso. A seleção padrão do pytest exclui as três baterias que exigem artefatos ou serviços. Ao terminar, feche o terminal de validação para descartar a configuração de tracking dessa sessão.

<a id="previa"></a>

## <img src="visual/fluxo.svg" width="23" alt=""> Prévia animada do roteiro STAR

Na raiz do projeto, gere um HTML local com Python 3.12. O player abre sem rede e sem serviços da API. Por padrão a prévia usa as legendas e o relógio do navegador.

```powershell
.\.venv\Scripts\python.exe -m scripts.gerar_previa
Invoke-Item .\tmp\previa-star.html
```

Clique em **Reproduzir**. A barra permite escolher um instante. As setas laterais mudam de cena e o menu vai direto ao capítulo. Para conferir o encaixe do cabo na porta WAN, procure 3:04. Para rever a troca das descrições por códigos, vá para 3:37.

O [roteiro narrado](../scripts/star/roteiro.json) usa segundos desde o começo da apresentação em `start`. Cada valor em `cues` indica o início da fala em relação à cena. Para trocar a narração, ajuste os tempos à gravação e forneça um MP3 de cinco minutos. O [gerador](../scripts/gerar_previa.py) incorpora o áudio ao HTML. O player lê a posição do próprio áudio ao pausar, avançar e voltar.

```powershell
.\.venv\Scripts\python.exe -m scripts.gerar_previa --audio tmp/locucao.mp3 --output tmp/previa-narrada.html
.\.venv\Scripts\python.exe -m pytest -q tests/test_star.py tests/test_docs.py
```

O MP3 é opcional e fica fora do repositório. A prévia serve para ensaiar a [narrativa](roteiro.md). A exportação do vídeo fica para depois da revisão.
