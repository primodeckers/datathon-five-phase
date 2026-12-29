[Copiloto de suporte](../README.md)　/　Triagem e monitoramento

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

O alvo é a intenção da conversa inteira e uma saudação inicial pode trazer sinal insuficiente. Dos 88 exemplos técnicos no treino original, apenas dez são de telecomunicações. O teste dessa base mede triagem geral. Na [avaliação do roteador](../reports/validacao.md#auditoria), a triagem encaminhou uma dúvida sobre a rede de convidados mesmo com a resposta no guia.

## <img src="visual/resultado.svg" width="23" alt=""> Ajuste para perguntas sobre roteadores

O modelo inicial confundiu uma pergunta sobre reinício com elogio. Acrescentamos [30 exemplos autorais](../scripts/domain.json) só aos 583 itens do treino, incluindo 18 técnicos e 12 comerciais ou de reclamação. A preparação rejeita colisões com qualquer divisão. O F1 macro de validação geral caiu de 0,8630 para 0,8477, mas as perguntas de desenvolvimento sobre reinício e reconexão passaram a seguir para suporte técnico. Priorizamos esse comportamento para o caso de uso. Esses exemplos exploratórios não medem a generalização para outros roteadores.

## <img src="visual/guia.svg" width="23" alt=""> Fonte das respostas

A única fonte de orientação é o [Guia do Usuário do TP-Link Archer AX12 V1](https://static.tp-link.com/upload/manual/2023/202308/20230807/1910013387_Archer%20AX12%28EU_US%291.0_UG_V1_PT.pdf), edição em português de 2023, REV1.0.0, documento 1910013387. O [suporte da TP-Link](https://www.tp-link.com/br/support/download/archer-ax12/v1/) identifica a versão de hardware. Confira o modelo e a versão na etiqueta antes de aplicar qualquer procedimento.

As referências contam a partir da capa. A página 12 do PDF, por exemplo, traz o número 9 no rodapé. Das 113 páginas, o [carregador PyPDFLoader do LangChain](../app/manual.py) lê o texto página a página. O filtro de suporte examina os capítulos e a seção de perguntas frequentes entre as páginas 7 e 104. Exclui aberturas e páginas sem conteúdo de suporte. Os números originais permanecem nos trechos. Imagens e telas sem texto extraível ficam fora da busca.

Os 62 casos estão separados em [15 exemplos de desenvolvimento](../tests/cases/dev.csv), [25 casos finais](../tests/cases/final.csv), [duas reformulações sobre Reset](../tests/cases/reset.csv) e [20 perguntas de reserva](../tests/cases/reserva.csv). As duas reformulações reproduzem falhas conhecidas. A reserva foi registrada antes da revisão da busca. Os casos têm perguntas autorais, decisão esperada, página e um fato verificável quando há resposta. Não entram no treino. As perguntas usam vocabulário próximo ao dos exemplos de domínio, o que limita a interpretação dos [resultados](../reports/validacao.md).

## <img src="visual/resultado.svg" width="23" alt=""> Amostragem para medir drift

O [simulador](../scripts/batches.py) lê apenas o treino preparado, com os 583 chamados públicos e os 30 exemplos autorais. A semente 42 e a estratificação pela intenção original separam 306 registros de referência e 307 de controle. A verificação de grupos impede que mensagens equivalentes apareçam nos dois lotes. Os 125 casos de validação e os 126 de teste do classificador ficam fora dessa simulação.

Para isolar o efeito da degradação, copiamos o controle e trocamos 215 mensagens por códigos de quatro dígitos. As outras 92 mantêm a posição e o conteúdo. Comparar os dois cenários com a mesma referência ajuda a distinguir o efeito da troca da variação entre amostras.

O [extrator de sinais](../scripts/signals.py) aplica a limpeza da triagem. Conta caracteres, incluindo espaços internos, separa palavras por espaços e divide a quantidade de dígitos pelo comprimento de cada texto. A quarta coluna é a categoria prevista pelo classificador local. Os rótulos usados para estratificar os lotes ficam fora do relatório.

> [!NOTE]
> A referência vem do próprio treino. Este ensaio mede a reação a uma alteração conhecida. Para acompanhar tráfego real, seria preciso estabelecer uma referência operacional e avaliar os alertas ao longo do tempo.
