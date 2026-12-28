[Copiloto de suporte](../README.md)　/　Etapa 1  ·  Validação

# <img src="../docs/visual/resultado.svg" width="30" alt=""> Resultados da triagem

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

**Próximo ensaio** — medir separadamente recuperação de páginas, abstenção e roteamento em perguntas independentes na etapa 2. As respostas generativas ainda não foram avaliadas.
