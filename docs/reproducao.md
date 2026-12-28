[Copiloto de suporte](../README.md)　/　Operação

# <img src="visual/reproducao.svg" width="30" alt=""> Como reproduzir o projeto

Para repetir a triagem e o chat em um clone limpo, siga o [passo a passo do README](../README.md). Depois, compare os números com o [relatório de validação](../reports/validacao.md).

## <img src="visual/terminal.svg" width="23" alt=""> Ambiente local

- Git e Python 3.12.10. Docker e a escolha da imagem base entram na etapa 4.
- `requirements.txt` contém as versões da API. `requirements-dev.txt` inclui o primeiro arquivo, treino, MLflow e testes. Evidently entra na etapa 3. As dependências diretas estão nos arquivos `.in`. Para atualizar, executar `uv pip compile --universal --no-annotate --no-header requirements.in -o requirements.txt`, repetir para `requirements-dev.in` e `requirements-dev.txt` e reinserir `-r requirements.txt` no início do arquivo de desenvolvimento.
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

O hash esperado é `20c93199620aef5ab613d8aa9e666418e0476ac5d81785b887d256f522214540`. A indexação produz 164 trechos em 82 páginas úteis. Se já havia um índice de outra edição, rode o comando e reinicie a API. Se a cópia local falhar na verificação, mova o PDF afetado para fora de `artifacts/` e repita. Se a origem mudar, revise a edição e as anotações antes de atualizar o hash.

O primeiro preparo também baixa o [E5 quantizado](https://huggingface.co/Xenova/multilingual-e5-small/tree/761b726dd34fb83930e26aab4e9ac3899aa1fa78) e o tokenizador para `artifacts/e5/`. O [encoder](../app/embeddings.py) confere os dois hashes. O manifesto vincula `manual.npy` ao PDF, aos trechos e à revisão do E5. Ao mudar o manual, gere o índice de novo e reinicie a API. Se um peso estiver corrompido, remova apenas o arquivo afetado e repita a indexação.

### Escolha do provedor

Copie `.env.example` para `.env` na primeira execução. Variáveis já definidas no processo têm prioridade. Reinicie a API depois de mudar a configuração.

| Opção | Configuração |
| --- | --- |
| [Ollama local](https://docs.ollama.com/api/chat) | `LLM_PROVIDER=ollama` e `LLM_MODEL=gemma3:12b`. Execute `ollama pull gemma3:12b` e confira com `ollama list`. A API acessa `127.0.0.1:11434`. |
| [Gemini](https://ai.google.dev/api/generate-content) | `LLM_PROVIDER=gemini`, `LLM_MODEL` com o identificador do modelo habilitado e `GEMINI_API_KEY` apenas no ambiente local. Selecione um modelo compatível com JSON. |

> [!IMPORTANT]
> O Gemini recebe a pergunta tratada e os trechos selecionados. Pode haver cobrança. O ensaio publicado usou o Ollama local. Não há troca automática de provedor.

### Avaliação com o modelo escolhido

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m scripts.evaluate_chat dev
& $python -m pytest -q -s -m live
```

A bateria `live` usa a FastAPI no próprio processo, o classificador salvo, o FAISS e a API real do modelo. A saída mostra IDs, páginas, decisões e contagens. Para repetir a chamada pelo servidor com o corpo do exemplo anterior, use `Invoke-RestMethod "$api/chat" -Method Post -ContentType "application/json" -Body $body`.

## <img src="visual/roteiro.svg" width="23" alt=""> Comandos previstos para as próximas etapas

<details>
<summary>Etapa 3 · Relatório de drift</summary>

```powershell
.\.venv\Scripts\python.exe -m scripts.drift --seed 42 --output reports/drift.html
```

</details>

<details>
<summary>Etapa 4 · Contêiner de inferência</summary>

**Parar a API local e repetir a verificação no contêiner.** Usar os artefatos gerados pelo treino e pela indexação. A aplicação deve ler o diretório configurado por `ARTIFACT_DIR`. Preparar também os pesos dos embeddings para que o contêiner não precise de downloads na inicialização.

```powershell
docker build -t datathon-api:local .
docker run --rm -p 127.0.0.1:8000:8000 --env-file .env -e ARTIFACT_DIR=/app/artifacts --mount "type=bind,source=$($PWD.Path)\artifacts,target=/app/artifacts,readonly" datathon-api:local
```

O `.env` local do contêiner deve conter somente a configuração necessária para inferência. Expor o servidor em `0.0.0.0:8000` dentro da imagem. Conferir se o README explica como gerar e montar os artefatos antes do `docker run`.

</details>

## <img src="visual/resultado.svg" width="23" alt=""> O que precisa se repetir

| Componente | Registrar e comparar |
| --- | --- |
| Dados | Fonte, licença, revisão imutável, SHA-256, colunas, filtros, semente e contagens por classe e divisão. Interromper se o arquivo mudar inesperadamente. |
| Classificador | Versões do código e das bibliotecas, hiperparâmetros, limiar, execução MLflow e hash do pipeline exportado. Repetir as classes dos casos fixos e comparar métricas com tolerância absoluta de 0,001 no ambiente fixado. |
| Índice | Fonte e hash do PDF, versão do extrator, tamanho e sobreposição, modelo de embeddings e revisão, IDs, páginas e limiar. Reconstruir ao mudar qualquer entrada. |
| LLM | Modelo, versão do prompt, parâmetros e IDs dos casos. Comparar decisão, fatos e fontes. A redação pode variar. |
| Drift | Mesmas colunas, lotes, tamanho, semente, transformação, versão do Evidently, teste estatístico e limiares. Verificar colunas sinalizadas e decisão global, desconsiderando datas e IDs do HTML. |
| Entrega | Commit testado, versão do Docker e resultado de cada comando. Publicar as contagens e a localização das evidências revisadas. |

Uma segunda execução deve partir de outra pasta, sem reutilizar o ambiente virtual, banco do MLflow, modelo ou índice anteriores. Se falhar, registrar o comando e corrigir a causa antes de marcar a etapa como concluída.
