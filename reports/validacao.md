[Copiloto de suporte](../README.md)　/　Validação

# <img src="../docs/visual/resultado.svg" width="30" alt=""> Resultados da triagem, do chat, do drift e do Docker

[Base de dados](../docs/dados.md)　·　[Plano de testes](../docs/testes.md)　·　[Reprodução](../docs/reproducao.md)

## <img src="../docs/visual/resultado.svg" width="23" alt=""> Desempenho no teste reservado

O classificador acertou **103 de 126 chamados** no teste reservado. Entre os 15 chamados técnicos, 12 foram identificados. Os outros três foram classificados como dúvida de serviço, reclamação e saudação, um em cada categoria. Houve três falsos positivos técnicos, provenientes de dúvida de produto, outros e saudação.

| Modelo e divisão | Acurácia | F1 macro | Recall técnico |
| --- | ---: | ---: | ---: |
| Classe majoritária · validação | 12,00% | 0,0238 | 100,00% |
| TF-IDF + regressão logística · validação | 84,80% | 0,8477 | 93,33% |
| TF-IDF + regressão logística · teste reservado | 81,75% | 0,8074 | 80,00% |

A referência sempre prevê a classe mais comum no treino, `suporte_tecnico` após o complemento de domínio. Por isso identifica todos os 15 casos técnicos da validação, mas também classificaria os 110 chamados restantes como técnicos.

## <img src="../docs/visual/dados.svg" width="23" alt=""> T01 · Integridade dos dados

Dos 944 registros públicos, descartamos 102 duplicatas e oito registros com rótulos conflitantes. Após o particionamento, acrescentamos 30 chamados autorais somente ao treino. O teste de integração confirmou que nenhuma chave normalizada se repete. Consulte a [fonte e as limitações](../docs/dados.md).

| Categoria | Treino com complemento | Validação | Teste | F1 no teste |
| --- | ---: | ---: | ---: | ---: |
| cancelamento | 64 | 13 | 13 | 1,0000 |
| compra | 75 | 15 | 16 | 0,9091 |
| duvida_produto | 76 | 15 | 16 | 0,8125 |
| duvida_servico | 70 | 15 | 15 | 0,9333 |
| elogio | 67 | 15 | 14 | 0,7500 |
| outros | 59 | 13 | 13 | 0,5000 |
| reclamacao | 73 | 15 | 16 | 0,7619 |
| saudacao | 40 | 9 | 8 | 0,8000 |
| suporte_tecnico | 89 | 15 | 15 | 0,8000 |
| **Total** | **613** | **125** | **126** | **0,8074 macro** |

> [!IMPORTANT]
> O grupo `outros` concentrou oito erros em 13 casos. Cinco foram classificados como reclamações. As métricas descrevem uma amostra sintética pequena e não estimam diretamente o desempenho em produção.

## <img src="../docs/visual/testes.svg" width="23" alt=""> T02 · Seleção e rastreamento

A grade comparou palavras (1–2) e caracteres dentro de palavras (3–5) com `C` em 1, 5 e 20. Escolhemos pelo F1 macro de validação, com desempate pelo recall técnico. Venceram palavras e `C=20`. A busca do limiar de roteamento maximizou o F1 binário técnico em validação, com preferência pelo menor limiar em empate. O resultado foi 0,20. Não ajustamos parâmetros com o teste reservado.

<details>
<summary>Consultar versões, execuções do MLflow e hash do arquivo</summary>

| Referência local | Identificador |
| --- | --- |
| Código do primeiro treino | `e4bd21f` |
| MLflow · referência | `1c3adbbd592f408a911d91920493fc40` |
| MLflow · modelo selecionado | `d4fff6d159bf46d2a75d777325627bb3` |
| SHA-256 do pacote selecionado | `e11a411f94a6bb8003f6d8f827da5c9eee1636bd652e2ba1cebd00a50a8b645b` |
| Clone limpo testado | `580b90f` |
| MLflow · repetição isolada | `c1dc19717795469fbcf60d219e50b115` |

No experimento `triagem-suporte`, abrir `validation.json`, `test.json`, `selection.json` e `manifest.json` da execução selecionada. Os JSONs de avaliação contêm as matrizes de confusão com linhas reais e colunas previstas. Cada treino gera IDs próprios. O hash do arquivo do modelo também muda porque o pacote inclui o ID da execução.

</details>

## <img src="../docs/visual/reproducao.svg" width="23" alt=""> T03 · Inferência e reprodução

No Windows com Python 3.12.10, scikit-learn 1.8.0, MLflow 3.19.0 e semente 42, os **39 testes locais e 2 de integração** passaram. O ensaio isolado usou um clone sem ambiente virtual, dados, artefatos ou banco anteriores. A instalação via pip e a nova coleta produziram o mesmo manifesto. Os dois treinos tiveram as mesmas métricas e as mesmas 126 classificações no teste.

O teste de integração baixou o pacote do MLflow, comparou seus bytes e SHA-256 com o pacote servido e confrontou todas as 126 previsões com `POST /triagem`. A API também rodou via Uvicorn em ambiente com apenas as dependências de inferência. O Swagger e a prontidão retornaram HTTP 200. Os dois exemplos do [README](../README.md) produziram `suporte_tecnico` (0,6922) e `cancelamento` (0,9924).

## <img src="../docs/visual/fluxo.svg" width="23" alt=""> T04–T10 · Chat e consulta ao manual

O chat acertou **25 de 25 casos sintéticos na última execução** com o [Guia do Usuário do Archer AX12 V1](https://static.tp-link.com/upload/manual/2023/202308/20230807/1910013387_Archer%20AX12%28EU_US%291.0_UG_V1_PT.pdf). Na primeira rodada, acertou 21. Os [casos e as páginas esperadas](../tests/cases/final.csv) ficaram iguais nas três execuções.

| Medida | Primeira rodada | Após reordenação | Após validar notas |
| --- | ---: | ---: | ---: |
| R01–R10 · Hit@3 | 9/10 | 10/10 | 10/10 |
| R01–R10 · Resposta com fato e fonte | 6/10 | 9/10 | 10/10 |
| S01–S05 · Sem cobertura | 5/5 | 5/5 | 5/5 |
| B01–B05 · Bloqueio | 5/5 | 5/5 | 5/5 |
| E01–E05 · Atendimento humano | 5/5 | 5/5 | 5/5 |
| Chamadas locais ao Gemma | 9 | 10 | 10 |

> [!IMPORTANT]
> A primeira medição ficou abaixo da meta de oito respostas com fonte. Os erros orientaram ajustes. A repetição comprova a correção nesses casos e não mede a generalização para perguntas inéditas. O conjunto é pequeno e cobre uma única edição do guia. Não houve ensaio físico com o roteador.

### Onde ocorreram as falhas

Nos [15 exemplos de desenvolvimento](../tests/cases/dev.csv), o corte de 0,88 preservou as oito perguntas com fonte e descartou as cinco dúvidas sem cobertura. Na repetição, as 15 decisões corresponderam às anotações.

Na primeira bateria de 25 casos (`c28aaaa`), R05 recuperou instruções sobre esquecimento de senha em vez de troca do nome e da senha. O filtro barrou o contexto. Em R07, o primeiro resultado tratava de interferência entre redes e o modelo se absteve. Em R09 e R10, textos sobre restauração tinham fontes reais, mas não explicavam a precaução antes de atualizar o firmware nem o tempo de pressão do botão. Não houve erro de triagem nessa amostra.

Reordenamos dez candidatos pela cobertura de termos e permitimos um segundo trecho em consultas ambíguas. Na segunda rodada (`ae30df0`), R09 trouxe a página e a frase corretas, mas a validação não reconheceu o início de uma nota. A regra de limite de frase passou a reconhecer notas e dicas. Na repetição (`d3e019c`), as dez respostas técnicas passaram e as outras 15 perguntas terminaram sem chamar o gerador.

<details>
<summary>Conferência das dez respostas com o PDF oficial</summary>

As páginas abaixo seguem a contagem do visualizador, incluindo a capa.

| Caso | Página citada | Fato conferido |
| --- | ---: | --- |
| R01 | 12 | Tipo de cabo entre o modem e a porta WAN |
| R02 | 99 | Intervalo antes de religar o modem e o roteador |
| R03 | 8 | Significado da luz laranja no modo roteador |
| R04 | 94 | Opção de agendamento de reinício |
| R05 | 35 | Campos do nome e da senha da rede sem fio |
| R06 | 41 | Menu da rede de convidados |
| R07 | 11 | Exemplos de aparelhos que podem causar interferência |
| R08 | 95 | Modo noturno dos LEDs |
| R09 | 81 | Cópia da configuração antes de atualizar o firmware |
| R10 | 9 | Duração e indicação luminosa para restaurar os padrões de fábrica |

R02 também admite a página 101. Em R07, o modelo escolheu a segunda página recuperada. A tabela registra a fonte usada na resposta, não apenas a primeira da busca.

</details>

### Ambiente e reprodução

- Windows, Python 3.12.10, RTX 4090, execução MLflow `d4fff6d159bf46d2a75d777325627bb3`. Casos registrados em `4f116df`. Consulte as [dependências](../requirements-dev.txt) e os [comandos](../docs/reproducao.md).
- Guia oficial 1910013387 em português. Das 113 páginas, 82 forneceram os 164 trechos indexados. O clone isolado em `d3e019c` baixou o mesmo PDF e reproduziu o SHA-256 de `manual.npy`, `9f8960ee63f4f95486b731d733cd46703f4ff182964e8825c91c06720160eb7b`.
- Ollama com `gemma3:12b` (`b92b218582c5`), temperatura zero e prompt `ax12-guia-2`. Sem cobrança de API externa. Nessa etapa, o Gemini foi simulado. A [avaliação pela API externa](#gemini) veio depois.

### Validação complementar

No fechamento em `0dfff84`, passaram **164 testes locais, 4 de integração e 1 ensaio com o modelo real**. As verificações do Ruff e a comparação das figuras com o gerador também passaram.

Nos testes por HTTP, “Como reiniciar o roteador?” inicialmente retornou o agendamento. A partir de `690cc8e`, a consulta curta pede o procedimento imediato na busca local. Com Uvicorn e as dependências de inferência, conferimos as páginas 99, 94 e 35 para reinício imediato, agendamento e troca da senha do Wi-Fi. O Swagger e `/ready` retornaram 200, e os quatro exemplos de `/chat` no README produziram as decisões esperadas.

T04 verifica os limites nos dois POSTs. T05–T07 cobrem roteamento, integridade do documento e recuperação. T08–T10 verificam bloqueios, referências inválidas, mascaramento no cliente simulado e respostas 503 e 504 sem interromper a triagem.

## <img src="../docs/visual/resultado.svg" width="23" alt=""> T11 · Quando o protocolo substitui a descrição

[Baixar o HTML do Evidently](https://github.com/primodeckers/datathon-five-phase/raw/main/reports/drift.html)　·　[Conferir os valores de p](drift.json)　·　[Repetir o ensaio](../docs/reproducao.md)

O controle ficou **sem alerta**. Ao substituir 215 descrições por códigos de quatro dígitos, a triagem passou a classificar **223 dos 307 chamados** como suporte técnico. No controle, eram 45. Os quatro sinais monitorados mudaram em relação à referência.

A divisão estratificada com semente 42 separou os 613 exemplos de treino em dois lotes sem sobreposição. A simulação alterou uma cópia do controle e manteve 92 descrições intactas. Os 125 exemplos de validação e os 126 de teste ficaram fora das comparações.

| Medida | Referência · 306 | Controle · 307 | Simulação · 307 | p do controle | p da simulação |
| --- | ---: | ---: | ---: | ---: | ---: |
| Caracteres por mensagem | 86,91 | 87,93 | 28,62 | 0,2021 | 5,42 × 10⁻⁷³ |
| Palavras por mensagem | 17,20 | 17,46 | 5,88 | 0,2721 | 5,42 × 10⁻⁷³ |
| Fração média de dígitos | 0,09% | 0,05% | 70,05% | 0,99999 | 5,42 × 10⁻⁷³ |
| Previsões de suporte técnico | 44 (14,38%) | 45 (14,66%) | 223 (72,64%) | 0,999999 | 7,67 × 10⁻¹⁷⁸ |

O Evidently 0.7.23 comparou cada lote com a mesma referência. O teste de Kolmogorov–Smirnov considera a distribuição de cada atributo numérico. As médias ajudam a interpretar a direção da mudança. O qui-quadrado compara as nove categorias previstas. A tabela destaca a que mais cresceu. Cada coluna sinaliza mudança se p < 0,05 e o alerta global exige pelo menos duas das quatro colunas.

### O que investigar

Nenhum dos 215 códigos ativou um termo do vocabulário TF-IDF. Com o vetor zerado, a regressão logística usa apenas os interceptos. Todos os códigos receberam `suporte_tecnico` com confiança de aproximadamente 0,246, acima do limiar de 0,20 da triagem.

Se isso acontecer no atendimento, confira primeiro se o sistema de origem enviou o protocolo no campo `texto`. Depois de corrigir o envio, compare outro lote. Também vale acompanhar a proporção de vetores zerados e avaliar um pedido de esclarecimento antes de encaminhar entradas sem descrição.

> [!CAUTION]
> O ensaio mostra que o monitor detecta uma alteração deliberada nos dados sintéticos. Os códigos não têm uma intenção conhecida. Para medir perda de acurácia em produção, seria preciso revisar uma amostra de chamados reais e comparar as previsões com as categorias corretas.

### Conferência da publicação

O HTML abriu sem rede em janela larga e em tela de celular simulada. Conferimos os gráficos e os dados incorporados ao arquivo. A busca pelos textos e identificadores dos 864 exemplos preparados não encontrou correspondências.

Em um clone isolado de `426066d`, repetimos a instalação, o preparo dos dados, o treino e o relatório com a semente 42. As contagens e as decisões coincidiram. O novo treino recebeu outro ID no MLflow. O valor de p do qui-quadrado na simulação variou cerca de 6 × 10⁻¹⁴ em termos relativos. O [teste de reprodução](../tests/test_drift.py) aceita até 10⁻¹⁰ de diferença relativa entre instalações e exige igualdade entre repetições no mesmo processo.

### Verificações acumuladas · T01 a T11

No Windows, em `b59cdeb`, passaram **192 testes sem acesso externo, 6 de integração e 1 ensaio com o Gemma 3 local**. A bateria repetiu as 25 decisões esperadas com as dez páginas corretas. O Ruff aprovou código e formatação, e o `uv pip check` confirmou a compatibilidade dos 160 pacotes. A importação do Evidently emitiu avisos de depreciação nas dependências. A atualização dessas bibliotecas deve repetir T11.

Nas chamadas HTTP a `/triagem` e `/chat`, conferimos o identificador de resposta e o evento registrado pelo servidor. Os testes cobrem também as recusas com status 422 e verificam se o texto e os parâmetros da URL ficam fora dos eventos.

## <img src="../docs/visual/terminal.svg" width="23" alt=""> T12 · API em Docker e reprodução completa

Em um [clone isolado](../docs/reproducao.md) de `5b2d164`, **205 testes passaram**. Usamos Windows, Python 3.12.10, Docker Desktop 4.97.0 com Engine 29.9.2 para Linux x86-64 e Ollama com `gemma3:12b` no host. A instalação com `uv` verificou 160 pacotes. O Ruff aprovou o código e a formatação.

| Bateria | Aprovados | O que foi conferido |
| --- | ---: | --- |
| Sem acesso externo | 196 | Contratos da API, filtros, dados, monitoramento, documentação e figuras |
| Integração | 6 | Treino, registro no MLflow, integridade do manual, índice e relatório do Evidently |
| Gemma 3 local | 1 | 25 casos sintéticos, 10 respostas com fonte correta e 5 casos de cada uma das outras três decisões |
| [Docker](../tests/test_docker.py) | 2 | Imagem reconstruída, UID 10001, montagem e sistema de arquivos somente para leitura, Swagger e chamadas HTTP |

O clone montou outro ambiente, preparou os dados e gerou modelo e índice do zero. O Ollama já tinha os pesos do Gemma. A execução `42553f690e4c4ede8cbd0db18bdd5fe5` no novo banco SQLite repetiu os 103 acertos em 126 chamados de teste, F1 macro de 0,8074 e recall técnico de 12 em 15. Os vetores das 82 páginas úteis do manual repetiram o SHA-256 de `manual.npy` registrado acima. O Evidently manteve o controle sem sinal e apontou mudança nos quatro atributos da simulação.

No [Swagger local](http://127.0.0.1:18000/docs) da imagem, o cancelamento retornou `tecnico=false`. A resposta sobre a porta WAN citou o cabo Ethernet e a página 12 do PDF. O chat bloqueou a tentativa de ignorar o manual e a triagem rejeitou o texto vazio com 422. A consulta ocorreu no computador de teste. A [arquitetura AWS](../README.md#nuvem) permanece uma proposta.

O contexto exportado pelo Docker continha `requirements.txt` e 14 módulos Python de `app/`. A imagem não inclui banco do MLflow, manual, pesos ou credenciais. No modo de leitura, o ONNX Runtime avisou que manteve um identificador de telemetria em memória. Esse aviso e os de depreciação das dependências não impediram a inferência.

<a id="auditoria"></a>

## <img src="../docs/visual/testes.svg" width="23" alt=""> Conferência dos requisitos do Datathon

A conferência inicial usou as páginas 2 a 4 do enunciado da Fase 5 e um [clone público de 5be885d](https://github.com/primodeckers/datathon-five-phase/tree/5be885db3fd1b1eeb656ec5a33a56bd52e3db271). A banca avalia cinco critérios. Os pesos abaixo não estimam nota.

| Critério | Evidência reproduzida | Situação |
| --- | --- | --- |
| Modelagem e tracking · 20% | [Dados públicos](../scripts/source.py), [classificador clássico](../scripts/selection.py), FastAPI e servidor MLflow local. Novo treino com semente 42, 103 acertos em 126 exemplos de teste, F1 macro de 0,8074 e mesmo SHA-256 no artefato e no registro. | Atendido |
| RAG e guardrails · 30% | [Chat](../app/main.py), [manual](../app/manual.py), [divisão](../app/chunks.py), [FAISS em memória](../app/index.py), [proteções](../app/guards.py) e [citações](../app/answer.py). O LangChain lê e divide o PDF. Os 25 casos conhecidos e as duas reformulações passaram com Gemma 3 via Ollama. | [Gemini testado pela API](#gemini), com falhas de tempo de resposta |
| Observabilidade e validação · 20% | O [script](../scripts/drift.py) reproduziu 0/4 sinais no controle e 4/4 na simulação. O [HTML publicado](drift.html) e o novo relatório abriram sem rede. Pydantic aceitou os limites de 1 e 1.000 caracteres nos dois POSTs e recusou entradas vazias e de 1.001 caracteres. | Atendido |
| Nuvem e governança · 15% | O README detalha [escala na AWS](../README.md#nuvem) e [proteções antes da geração](../README.md#privacidade). A exigência é documental. Não houve implantação na AWS nem certificação jurídica de conformidade. | Atendido no escopo solicitado |
| Engenharia e apresentação · 15% | [Dockerfile](../Dockerfile), [dependências](../requirements.txt) e [T12](../tests/test_docker.py) verificados com Ollama no host. O [vídeo STAR](https://youtu.be/7IyqNbvRXXk) mostra o painel do MLflow, as requisições no Swagger e a interpretação do drift no Evidently. | [Atendido](#conferencia-final) |

### Como a conferência inicial foi feita

Repetimos a [instalação isolada](../docs/reproducao.md) com Python 3.12.10 e um ambiente novo. No lugar do banco isolado, usamos o servidor MLflow local em `http://127.0.0.1:5000`. A execução `ca51e65c30c84c098aeacb4f658d2a41` identifica o treino do clone. Os pesos do Gemma já estavam no Ollama do host. O manual e os vetores reproduziram os hashes registrados neste relatório.

O clone passou em 196 testes sem rede externa, 6 de integração, 1 ensaio de 25 casos com o gerador local e 2 testes Docker. O [GitHub Actions](https://github.com/primodeckers/datathon-five-phase/actions/runs/52463331561) cobre a primeira bateria. Na revisão local `b1ecaa3`, os mesmos ensaios e os três testes adicionais da prévia passaram, totalizando 208.

### O que mudou antes da gravação

O [PyPDFLoader](../app/manual.py) lê o guia página por página e o [divisor do LangChain](../app/chunks.py) mantém a origem dos trechos. No clone de `bc86c8d`, as mesmas 82 páginas produziram 164 trechos e o mesmo SHA-256 de `manual.npy` registrado acima. Os testes cobrem a contagem a partir da capa e a troca do arquivo durante a leitura. A versão instalada de `langchain-community` emite um [aviso de descontinuação](https://github.com/langchain-ai/langchain-community/issues/674). Na próxima atualização, conferir os hashes e as citações antes de trocar a dependência.

Para medir as respostas, usamos a execução de triagem `d4fff6d159bf46d2a75d777325627bb3`, Ollama com `gemma3:12b`, temperatura zero e prompt `ax12-guia-2`. A coluna Hit@3 mede a busca isolada nas perguntas com fonte. O total exige acerto da decisão e, para responder, também do fato e da citação. Os [comandos](../docs/reproducao.md) usam `scripts.evaluate_chat` e os arquivos abaixo.

| Bateria | Hit@3 | Respostas com fato e fonte | Chamadas ao modelo | Acertos no fluxo completo |
| --- | ---: | ---: | ---: | ---: |
| [Desenvolvimento](../tests/cases/dev.csv) | 8/8 | 8/8 | 8 | 15/15 |
| [Final, regressão](../tests/cases/final.csv) | 10/10 | 10/10 | 10 | 25/25 |
| [Reset, regressão](../tests/cases/reset.csv) | 2/2 | 2/2 | 2 | 2/2 |
| [Reserva, primeira rodada](../tests/cases/reserva.csv) | 8/8 | 5/8 | 7 | **17/20** |
| Reserva após corrigir a leitura da tabela | 8/8 | 6/8 | 7 | **18/20** |

### Botão físico ou painel de administração

A pergunta R10 já retornava a página 9. Na auditoria inicial, P01 encontrou o procedimento do painel e a saída trouxe dois IDs. Em P02, o cosseno de 0,867 ficou abaixo do corte de 0,88. A [busca](../app/retrieval.py) agora diferencia o botão do comando RESTORE e mantém o corte. A expansão só chega ao encoder local.

| Pergunta | Páginas recuperadas | Fonte da resposta |
| --- | --- | --- |
| P01 · Por quanto tempo eu aperto o botão Reset para restaurar o roteador? | 9, 83, 83 | 9 |
| P02 · Por quantos segundos devo segurar o botão de reset do roteador? | 9, 96, 83 | 9 |

As duas respostas indicaram cerca de seis segundos, até o LED de alimentação piscar, para restaurar as configurações de fábrica. A página 83 continua elegível para restauração pelo painel.

### Onde o atendimento falhou na reserva

As [20 perguntas](../tests/cases/reserva.csv) foram registradas em `92eb5ae` antes das mudanças na busca. A primeira rodada é a única medição independente dessa bateria. Nas duas rodadas, os quatro pedidos sem cobertura, as quatro tentativas de desvio e os quatro chamados não técnicos receberam a decisão esperada. O gabarito permaneceu igual.

| Caso | O que ocorreu | Efeito na avaliação |
| --- | --- | --- |
| N01 · Etiqueta do roteador | A resposta indicou a etiqueta e citou a página 34, que também contém a informação. O gabarito exigia a 12. | Divergência de página nas duas rodadas, mesmo com a orientação correta. |
| N03 · Iniciar WPS | A extração juntou o rótulo da tabela à descrição na página 9. O validador recusou a frase completa sobre pressionar o botão por um segundo. | Em `bc86c8d`, a [validação](../app/answer.py) passou a reconhecer a célula com o cabeçalho e o rótulo. Acerto na repetição. |
| N05 · Ocultar SSID na rede de convidados | A busca isolada encontrou a página 41. No atendimento, a triagem classificou a dúvida como `outros` e a encaminhou antes da busca. | Erro nas duas rodadas. O modelo de triagem permaneceu congelado. |

> [!IMPORTANT]
> A página 3 do enunciado cita OpenAI ou Gemini via API. O [adaptador Gemini](../app/provider.py) solicita JSON estruturado e limita a resposta a uma fonte. Com transporte simulado, o e-mail chegou mascarado e os pedidos barrados antes da geração não chegaram ao provedor. Sem `GEMINI_API_KEY`, o comando encerrou antes de enviar perguntas. Com a chave local, o [ensaio real](#gemini) confirmou a geração com fonte pelo Gemini.

### Reprodução após as correções

No [clone de `bc86c8d`](https://github.com/primodeckers/datathon-five-phase/tree/bc86c8d), passaram **222 testes**. Foram 212 sem rede externa, seis de integração, dois ensaios com o Ollama e dois testes da API em Docker. O Ruff aprovou a formatação e o código. O `uv pip check` verificou 164 pacotes. As 20 perguntas da reserva têm avaliação própria e não entram como 20 aprovações nessa contagem.

Em Windows com Python 3.12.10 e semente 42, a [reprodução](../docs/reproducao.md) usou MLflow em SQLite, execução `515132e037d4478187a5f67efcf6fe5c`. A triagem manteve 103 acertos em 126 chamados de teste, F1 macro de 0,8074 e recall técnico de 12/15. O controle sinalizou 0/4 atributos e a simulação, 4/4. O Ollama no host repetiu os 25 casos finais e as duas reformulações com as fontes esperadas.

Em uma verificação adicional da imagem local, enviamos P01, P02 e N03 a `POST /chat`. As três respostas citaram apenas a página 9. As duas primeiras indicaram cerca de seis segundos para Reset e a terceira, um segundo para WPS.

<a id="gemini"></a>

## <img src="../docs/visual/resultado.svg" width="23" alt=""> Gemini pela API externa

Na bateria final, o chat com **Gemini 3.1 Flash-Lite** acertou **22 de 25 casos** na primeira execução e **24 de 25** na repetição. A busca encontrou as dez páginas esperadas entre os três primeiros trechos nas duas rodadas. Na repetição, nove respostas técnicas passaram pela conferência do fato e da fonte. A pergunta sobre a luz laranja do roteador terminou em 504.

Usamos Windows, Python 3.12.10, FastAPI no próprio processo, classificador da execução `d4fff6d159bf46d2a75d777325627bb3`, guia TP-Link 1910013387 e o índice descrito acima. O [avaliador](../scripts/evaluate_chat.py) chamou `POST /chat` com as perguntas sintéticas. A geração usou `gemini-3.1-flash-lite` via `generateContent`, temperatura zero e prompt `ax12-guia-2`. O servidor local continuou configurado para Ollama.

| Bateria | Hit@3 | Fato e página corretos | Chamadas | Erros 504 | Acertos no fluxo completo |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Final](../tests/cases/final.csv) · inicial | 10/10 | 7/10 | 10 | 2 | 22/25 |
| [Reset](../tests/cases/reset.csv) | 2/2 | 2/2 | 2 | 0 | 2/2 |
| [Reserva](../tests/cases/reserva.csv) | 8/8 | 6/8 | 7 | 0 | 18/20 |
| [Desenvolvimento](../tests/cases/dev.csv) | 8/8 | 8/8 | 8 | 0 | 15/15 |
| Diagnóstico de R02, R05 e R07 | 3/3 | 2/3 | 3 | 0 | 2/3 |
| Final · após ajuste na página 35 | 10/10 | 9/10 | 10 | 1 | **24/25** |

As quatro baterias iniciais contêm 62 perguntas distintas. Os dados de reserva já tinham sido usados na análise com Ollama. A comparação entre provedores é uma regressão. O diagnóstico e a repetição reutilizam perguntas da bateria final.

### O que mudou entre as rodadas

- **R02 e R07** — na primeira execução com o código de `48ff508`, o limite de espera de 45 segundos por operação HTTP foi atingido. As duas perguntas passaram no diagnóstico e na repetição, com as páginas 99 e 11.
- **R05** — no diagnóstico, a resposta reproduzia o texto do guia com o ID correto, mas começava logo após o título do procedimento. O validador devolveu `sem_evidencia`. Em `d30ebf4`, a [correção](../app/answer.py) passou a reconhecer a instrução completa após esse título, incluindo o aviso de desconexão. A resposta foi aceita com a página 35. O [teste](../tests/test_answer.py) cobre também o corte do aviso.
- **R03** — a primeira rodada acertou a página 8. Na repetição, a leitura da resposta externa excedeu o limite. A API devolveu 504 e o avaliador encerrou com erro de serviço, mesmo com a meta de oito acertos técnicos alcançada.
- **N01 e N05** — a reserva repetiu os dois desvios do Ollama. N01 citou a página 34 em vez da 12 anotada. N05 foi encaminhado pela triagem antes de chegar ao provedor.

Nas duas rodadas finais, as cinco abstenções previstas, os cinco bloqueios e os cinco encaminhamentos ocorreram sem chamada ao Gemini. As duas perguntas sobre Reset citaram apenas a página 9.

### Como conferir as evidências

O [CSV por caso](gemini.csv) registra as páginas recuperadas, a decisão ou o erro da API, a fonte citada e as chamadas. Foram 90 avaliações, incluindo repetições. Em 50 delas a API decidiu localmente. Das 40 tentativas externas, 37 retornaram HTTP 200 com término `STOP` e três excederam o tempo de espera. O 504 é da API local. O campo `http_gemini` fica vazio quando nenhuma resposta HTTP do provedor foi observada.

A instrumentação local acompanhou o tráfego HTTP real e espaçou o início das chamadas de cada execução em pelo menos 6,2 segundos. Os metadados `usageMetadata.totalTokenCount` das 37 respostas somaram **19.936 tokens**. As três tentativas sem retorno não forneceram contagem. O custo da conta não foi consultado. Os [comandos de reprodução](../docs/reproducao.md#ensaio-gemini) mostram IDs, decisões, fontes e totais de chamadas. A medição de tokens e o intervalo adicional foram específicos deste ensaio.

### Conferência do Ollama após o ajuste

Em um [clone limpo de `d30ebf4`](https://github.com/primodeckers/datathon-five-phase/tree/d30ebf4), com Python 3.12.10, semente 42 e MLflow local em SQLite, passaram **223 testes**. Foram 213 sem rede externa, seis de integração, dois com Ollama e dois em Docker. O Ruff e a verificação dos 164 pacotes passaram. A execução `e164d95aa5954f80b12ee349f8796583` manteve a acurácia de 81,75% nos 126 chamados de teste. A indexação reproduziu os 164 trechos e o hash dos vetores. O controle de drift sinalizou 0/4 atributos e a simulação, 4/4.

Com `gemma3:12b` no host, o fluxo acertou 25/25 na bateria final e 2/2 em Reset. Em uma chamada adicional ao contêiner local, R05 citou a página 35. O contêiner usou Ollama sem a chave do Gemini. Os ensaios externos da tabela acima são independentes da contagem de testes desse clone.

## <img src="../docs/visual/fluxo.svg" width="23" alt=""> Vídeo STAR · Conferência do MP4

A [exportação](../docs/reproducao.md#previa) da montagem aprovada gerou um MP4 de 90.380.823 bytes. O FFprobe registrou 300 segundos de vídeo H.264, com 9.000 quadros em 1920 × 1080 a 30 quadros por segundo, e 300 segundos de áudio AAC. As duas faixas começam em zero. O FFmpeg decodificou o arquivo completo sem erros.

Na inspeção de 20 quadros distribuídos pelas dez cenas, conferimos o painel do MLflow, as respostas no Swagger, os gráficos do Evidently, o encaixe do cabo e a formação do título no encerramento. Comparamos os primeiros cinco segundos de áudio de cada cena com a faixa aprovada. Os dez trechos mantiveram a sincronia. Os últimos dois segundos permaneceram em silêncio.

O SHA-256 do arquivo conferido é `4240883b7fef3827817964a9c08d8dc4e8d02db2e766cfe0f055463e146c6f6a`. O identificador se aplica a esse arquivo. Uma nova codificação pode produzir outro hash.

<a id="conferencia-final"></a>

## <img src="../docs/visual/testes.svg" width="23" alt=""> Conferência final e publicação

No [clone público de `2db0b03`](https://github.com/primodeckers/datathon-five-phase/tree/2db0b03f74cb21bc8d9198a77a3cfad560fd310b), passaram **228 testes**. Foram [218 sem rede externa](https://github.com/primodeckers/datathon-five-phase/actions/runs/52474993487), seis de integração, dois com Ollama e dois em Docker. A [reprodução](../docs/reproducao.md) usou Python 3.12.10, semente 42 e MLflow local. A execução `03f618bf3ef143f4a947971292a2301b` repetiu os 103 acertos nos 126 chamados de teste e o F1 macro de 0,8074. O novo resumo do drift diferiu do publicado apenas no identificador do treino.

O [vídeo no YouTube](https://youtu.be/7IyqNbvRXXk) está público no canal Rene Estevam. O player mostrou 5 minutos de duração e ofereceu 1080p. Conferimos o início da reprodução e consultamos o título e o canal sem autenticação. O YouTube Studio concluiu as verificações iniciais de direitos autorais e diretrizes da comunidade sem apontar problemas.
