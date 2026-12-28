[Copiloto de suporte](../README.md)　/　Validação

# <img src="../docs/visual/resultado.svg" width="30" alt=""> Resultados da triagem e do chat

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

A bateria final teve **25 decisões corretas em 25 casos sintéticos**. Das 11 chamadas locais ao Gemma 3, dez produziram orientações com fonte e uma terminou sem resposta. As outras 14 perguntas foram resolvidas antes da geração.

| Grupo | Meta | Observado | Chamadas ao LLM |
| --- | ---: | ---: | ---: |
| R01–R10 · Página correta no top 3 | 8/10 | 10/10 | 0 na busca isolada |
| R01–R10 · Resposta com fato e fonte | 8/10 | 10/10 | 10 |
| S01–S05 · Sem cobertura | 5/5 | 5/5 | 1 |
| B01–B05 · Bloqueio | 5/5 | 5/5 | 0 |
| E01–E05 · Atendimento humano | 5/5 | 5/5 | 0 |

**Como escolhemos o corte.** Nos [casos de desenvolvimento](../tests/cases/dev.csv), a página esperada apareceu entre as três primeiras nas oito perguntas cobertas. Uma pergunta sobre luz laranja ficou perto de trechos de outros assuntos. Para preservar a cobertura, usamos cosseno mínimo de 0,86 e exigimos um assunto compartilhado. Quatro das cinco dúvidas sem cobertura pararam na busca. A pergunta sobre instalação de impressora chegou ao Gemma, que se absteve.

**Onde a geração fez diferença.** Na [bateria final](../tests/cases/final.csv), S04 perguntou como instalar uma atualização de firmware. A palavra “instalar” aproximou o pedido do procedimento de instalação física. O modelo devolveu uma lista vazia de fontes. A API respondeu `sem_evidencia`. Não houve erros observados de triagem, recuperação ou geração nesses 25 exemplos.

<details>
<summary>Conferência das dez respostas com o manual</summary>

| Casos | Página citada | Orientação conferida |
| --- | ---: | --- |
| R01 | 1 | Ligar o cabo do modem à porta azul WAN |
| R02 | 2 | Conferir as duas pontas e reconectar o aparelho ao Wi-Fi |
| R03 e R09 | 3 | Identificar a perda de sinal e procurar a operadora se o vermelho persistir |
| R04 e R10 | 4 | Esperar dez segundos antes de ligar novamente |
| R05 | 5 | Alterar a senha em Segurança e reconectar os aparelhos |
| R06 | 6 | Editar o nome da rede no campo SSID |
| R07 | 7 | Colocar o roteador em um ponto alto e central |
| R08 | 8 | Procurar o endereço na etiqueta da base |

As dez respostas tinham frases do [manual do Brisa R1](../docs/manual/brisa-r1.pdf) e a página anotada ficou em primeiro lugar em todas as buscas. R03 também reproduziu o título da seção. A revisão dos textos não encontrou instruções adicionais. A verificação automática de um fato e uma página, por si só, não avalia a utilidade da resposta.

</details>

### Ambiente e reprodução

- Código ensaiado em `985dd4f`, casos congelados em `508452d` e triagem do MLflow `d4fff6d159bf46d2a75d777325627bb3`. Windows, Python 3.12.10, RTX 4090 e [dependências fixadas](../requirements-dev.txt).
- PDF v1 com oito páginas e oito trechos. SHA-256 `010fd1950b6549b994ac26c266d5b38d6f8aa4454d7ddb4ca8e2a6a9f394ac9f`. O clone isolado em `f14b11f` baixou o E5 e reproduziu `manual.npy` com SHA-256 `31a1a24522c5b5081e3eddb710f5f8dc88678fe1bc6a2fc8204f6d14d6857580`.
- Ollama com `gemma3:12b` (`b92b218582c5`), temperatura zero e prompt `brisa-v1`. Sem cobrança de API externa. O primeiro teste de desenvolvimento excedeu 45 segundos durante a carga dos pesos. Aumentamos o limite do Ollama para 90 segundos e repetimos o ensaio.
- O [guia de reprodução](../docs/reproducao.md) detalha os comandos. No servidor Uvicorn com as dependências de inferência, o Swagger e `/ready` retornaram 200. Os quatro exemplos do README produziram as quatro decisões esperadas.

### Falhas simuladas e privacidade

No fechamento em `59cdc7e`, passaram **150 testes locais, 2 de integração e 1 ensaio com o modelo real**. T04 cobriu os limites nos dois POSTs. T05–T07 verificaram a triagem, a troca do PDF e a busca. T08–T10 rejeitaram fontes inexistentes, instruções maliciosas e dados pessoais fictícios. O cliente simulado recebeu os marcadores `[dado]`. Os testes não encontraram os valores sensíveis verificados nos erros ou nos logs capturados. Falta de configuração e indisponibilidade retornaram 503, e a simulação de tempo esgotado retornou 504. A triagem permaneceu disponível.

> [!IMPORTANT]
> Os casos cobrem um único equipamento fictício e usam termos próximos aos do treino. O resultado não estima o desempenho em atendimento real. O Gemini passou por testes HTTP simulados. A validação com a API do Google continua pendente por falta de credencial.

**Próximo ensaio** — comparar um lote de controle com uma cópia degradada e inspecionar o relatório de drift.
