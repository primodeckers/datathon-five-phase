[Copiloto de suporte](../README.md)　/　Etapa 1  ·  Triagem

# <img src="visual/dados.svg" width="30" alt=""> Dados de atendimento

A unidade de análise é a primeira mensagem do cliente. É tudo o que a equipe tem em mãos quando precisa decidir para onde enviar o chamado.

## <img src="visual/guia.svg" width="23" alt=""> Fonte e licença

Escolhemos [Brazilian Customer Service Conversations, de Richard Sakaguchi](https://huggingface.co/datasets/RichardSakaguchiMS/brazilian-customer-service-conversations), conversas sintéticas em português brasileiro. O repositório declara licença Apache-2.0. O código baixa os [arquivos da revisão fixa](https://huggingface.co/datasets/RichardSakaguchiMS/brazilian-customer-service-conversations/tree/5e95288bd3152d9bb86056dcc53e1b492727563e/data) e verifica os SHA-256 antes de usá-los. Os dados ficam locais.

| Arquivo de origem | Conversas | Suporte técnico |
| --- | ---: | ---: |
| train.jsonl | 755 | 88 |
| validation.jsonl | 94 | 10 |
| test.jsonl | 95 | 10 |
| Total | 944 | 108 |

Contamos os três arquivos uma vez e deixamos de fora a cópia consolidada. O campo `metadata.intent` identifica a categoria correta entre as nove possíveis. As respostas do atendente, o setor e as demais mensagens ficam fora das entradas do modelo. Exemplos de treino incluem erros de conexão e acesso, falhas de aplicativos e pedidos de cancelamento.

## <img src="visual/fluxo.svg" width="23" alt=""> Por que refizemos a divisão da base?

Os 944 IDs são distintos, mas há mensagens equivalentes dentro e entre conjuntos. A inspeção por letras e dígitos sem acentos encontrou 837 chaves e três grupos com rótulos conflitantes. Excluímos os oito registros desses grupos e 102 repetições. Com a semente 42, distribuímos os 834 chamados restantes entre treino (583), validação (125) e teste (126), preservando a proporção das classes. Os resultados valem para essa divisão.

<p align="center">
  <img src="visual/amostra.svg" width="100%" alt="Dos 834 chamados públicos, 583 foram para treino, 125 para validação e 126 para teste. Os 30 exemplos adicionais entraram só no treino.">
</p>

## <img src="visual/testes.svg" width="23" alt=""> O que a base consegue medir

O alvo é a intenção da conversa inteira e uma saudação inicial pode trazer sinal insuficiente. Dos 88 exemplos técnicos no treino original, apenas dez são de telecomunicações. O teste dessa base mede triagem geral. Para o caso específico de roteadores, avaliar também perguntas independentes, inclusive frases curtas sem vocabulário típico de atendimento.

## <img src="visual/resultado.svg" width="23" alt=""> Ajuste para perguntas sobre roteadores

O modelo inicial confundiu uma pergunta sobre reinício com elogio. Acrescentamos [30 exemplos autorais](../scripts/domain.json) só aos 583 itens do treino, incluindo 18 técnicos e 12 comerciais ou de reclamação. A preparação rejeita colisões com qualquer divisão. O F1 macro de validação geral caiu de 0,8630 para 0,8477, mas as perguntas de desenvolvimento sobre reinício e reconexão passaram a seguir para suporte técnico. Priorizamos esse comportamento para o caso de uso. Esses exemplos exploratórios não medem a generalização para outros roteadores.

> [!NOTE]
> Na etapa 2, vamos criar no próprio projeto um manual fictício de roteador em português e gerar o PDF localmente. O provedor previsto é Gemini, com [acesso por chave do Google AI Studio](https://ai.google.dev/gemini-api/docs/api-key). Disponibilizar `GEMINI_API_KEY` apenas no ambiente da execução real. A etapa 1 funciona inteiramente sem chave de LLM.
