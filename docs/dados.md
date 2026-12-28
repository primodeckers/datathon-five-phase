# Decisão de dados da etapa 1

Escolhemos [Brazilian Customer Service Conversations, de Richard Sakaguchi](https://huggingface.co/datasets/RichardSakaguchiMS/brazilian-customer-service-conversations), conversas sintéticas em português brasileiro. O repositório declara licença Apache-2.0. O código baixa os [arquivos da revisão fixa](https://huggingface.co/datasets/RichardSakaguchiMS/brazilian-customer-service-conversations/tree/5e95288bd3152d9bb86056dcc53e1b492727563e/data) e verifica os SHA-256 antes de usá-los. Os dados ficam locais.

| Arquivo de origem | Conversas | Suporte técnico |
| --- | ---: | ---: |
| train.jsonl | 755 | 88 |
| validation.jsonl | 94 | 10 |
| test.jsonl | 95 | 10 |
| Total | 944 | 108 |

O volume acima foi contado nos três arquivos, sem somar a cópia consolidada. Há nove intenções. Usamos só a primeira mensagem do cliente como chamado e `metadata.intent` como alvo. As respostas do atendente, o setor e as demais mensagens ficam fora das entradas do modelo. Exemplos de treino incluem erros de conexão e acesso, falhas de aplicativos e pedidos de cancelamento.

**Por que refazer as divisões?** Os 944 IDs são distintos, mas há mensagens equivalentes dentro e entre conjuntos. A inspeção por letras e dígitos sem acentos encontrou 837 chaves e três grupos com rótulos conflitantes. Remover grupos ambíguos, manter um exemplo por chave restante e estratificar em aproximadamente 70/15/15 com semente 42. O manifesto gerado deve registrar os números efetivos após a limpeza. Alterar a divisão impede comparação direta com resultados da partição original.

**Limite de uso.** O alvo é a intenção da conversa inteira e uma saudação inicial pode trazer sinal insuficiente. Dos 88 exemplos técnicos no treino original, apenas dez são de telecomunicações. O teste dessa base mede triagem geral. Para o caso específico de roteadores, avaliar também perguntas independentes, inclusive frases curtas sem vocabulário típico de atendimento.

**Dependências da etapa 2.** Criar no próprio projeto um manual fictício de roteador em português e gerar o PDF localmente. O provedor previsto é Gemini, com [acesso por chave do Google AI Studio](https://ai.google.dev/gemini-api/docs/api-key). Disponibilizar `GEMINI_API_KEY` apenas no ambiente da execução real. A etapa 1 funciona inteiramente sem chave de LLM.
