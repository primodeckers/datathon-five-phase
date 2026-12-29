<p align="center">
  <img src="visual/copiloto.svg" width="100%" alt="Copiloto de suporte">
</p>

# <img src="visual/fluxo.svg" width="30" alt=""> Roteiro STAR · Cinco minutos

[Início](../README.md)　·　[▶ Assistir no YouTube](https://youtu.be/7IyqNbvRXXk)　·　[Montagem da prévia](reproducao.md#previa)　·　[Conferência dos resultados](../reports/validacao.md)

**Por que o suporte ganhou 178 classificações técnicas sem receber mais chamados?** A simulação começa e termina no mesmo lote. Na volta, já sabemos qual campo conferir.

A voz de Rafael, do ElevenLabs, conduz dez cenas. As 40 falas estão em ordem de reprodução. Os tempos abaixo são aproximados ao segundo. O [roteiro do player](../scripts/star/roteiro.json) registra as entradas em milissegundos de precisão. Cada arquivo `cena-NN.mp3` corresponde a uma cena. As gravações de tela mostram a execução local e têm o tempo ajustado à fala.

> [!NOTE]
> A pergunta sobre o cabo usa o Gemma via Ollama. O resultado do Gemini na última cena vem da [repetição de 25 casos](../reports/validacao.md#gemini). A simulação de drift usa o lote de controle. São medições diferentes.

## <img src="visual/fluxo.svg" width="23" alt=""> 01 · Como 45 chamados viraram 223?

**Situação　00:00–00:35**

| Início | Narração | Movimento e demonstração |
| --- | --- | --- |
| 00:00 | Imagine abrir o painel do suporte e ver 45 chamados técnicos. Na atualização seguinte, aparecem 223. O que você investigaria primeiro? | Começar com 45 pontos verdes. A primeira onda amarela leva o contador a 223. |
| 00:11 | Cada ponto aqui representa uma das 307 mensagens do nosso teste. Em verde, estão as que o modelo classificou como suporte técnico. | Voltar ao lote de controle. Uma faixa de luz percorre os 307 pontos. |
| 00:20 | Agora, veja o que acontece quando uma integração muda o que envia. O total de mensagens continua igual. | Repetir a onda. A quantidade de pontos fica constante enquanto a cor muda. |
| 00:26 | De onde vieram essas 178 classificações técnicas a mais? Para descobrir, vamos seguir dois pedidos desde a entrada na API. | Destacar o acréscimo de 178 e aproximar a câmera dos dois pedidos. |

## <img src="visual/arquitetura.svg" width="23" alt=""> 02 · Quem deve receber cada pedido?

**Tarefa　00:35–00:59**

| Início | Narração | Movimento e demonstração |
| --- | --- | --- |
| 00:35 | Um cliente escreve “Quero cancelar meu plano”. O outro pergunta “Qual cabo liga o modem ao roteador?” | Fazer os dois cartões chegarem ao mesmo classificador. |
| 00:42 | Imagine receber um passo a passo de instalação quando tudo que você quer é cancelar o contrato. | Desviar o cancelamento pela seta azul até contratos. |
| 00:47 | O nosso desafio foi separar os pedidos em nove categorias e consultar o manual só nas dúvidas técnicas. | Abrir o caminho verde da instalação até o suporte técnico. |
| 00:53 | E tem uma condição. Se o guia não sustentar a resposta, o assistente precisa parar. | Manter a pergunta sobre a fonte na saída do suporte. |

## <img src="visual/guia.svg" width="23" alt=""> 03 · O modelo já conhecia a pergunta?

**Ação　00:59–01:32**

| Início | Narração | Movimento e demonstração |
| --- | --- | --- |
| 00:59 | Partimos de 944 conversas sintéticas em português. Encontramos mensagens repetidas até em partes diferentes da base. | Acender os 944 pontos na mesma grade. |
| 01:08 | Se uma pergunta do treino reaparece no teste, como saber se o modelo aprendeu a reconhecer a intenção? | Pintar de vermelho os registros que precisam sair. |
| 01:14 | Retiramos 102 repetições e oito exemplos com rótulos conflitantes. Reservamos 125 conversas para validação e 126 para teste. | Dissolver 110 pontos e deslocar os demais para três grupos. |
| 01:24 | As outras 583 foram para o treino. Só ali acrescentamos 30 exemplos de atendimento, chegando a 613. | Fazer 30 pontos amarelos entrarem só no treino. Parar o contador em 613. |

## <img src="visual/resultado.svg" width="23" alt=""> 04 · Acertar os 15 técnicos bastava?

**Ação　01:32–02:10**

| Início | Narração | Movimento e demonstração |
| --- | --- | --- |
| 01:32 | Na validação, um modelo bem simples encontrou todos os 15 chamados técnicos. O segredo? Ele mandava todo mundo para o suporte. | Mostrar os 15 técnicos entre 125 mensagens de validação. |
| 01:41 | Assim, errou os outros 110 pedidos. Escolhemos o F1 macro para dar o mesmo peso às nove categorias. | Acender em vermelho as outras 110 mensagens. Comparar a referência com o segundo modelo. |
| 01:48 | Aqui no MLflow, a regressão logística com TF-IDF alcançou quase 0,85 nessa métrica. A referência mal passou de 0,02. | Abrir a execução real no MLflow. Destacar o F1 macro de validação de 0,8477. |
| 02:00 | No teste reservado, acertamos 103 de 126 chamados. Dos 15 casos técnicos, reconhecemos 12. Um dos três erros virou reclamação. | Rolar até as métricas de teste. Voltar aos pontos com 103 acertos e 23 erros. |

## <img src="visual/terminal.svg" width="23" alt=""> 05 · O pedido de cancelamento para aqui

**Ação　02:10–02:34**

| Início | Narração | Movimento e demonstração |
| --- | --- | --- |
| 02:10 | Vamos testar o cancelamento. A API está rodando em um contêiner Docker. | Animar a entrada do pedido no contêiner. |
| 02:16 | No Swagger, envio a frase do cliente para a triagem e clico em executar. | No Swagger, digitar o pedido e executar `POST /triagem`. |
| 02:20 | A categoria veio certa. O indicador técnico está desligado. O identificador liga a resposta à execução registrada no MLflow. | Ler `cancelamento`, `tecnico = false` e o ID do treino na resposta. |
| 02:29 | O chat encaminha o cliente para a equipe. Nenhuma mensagem precisa sair para o gerador. | Voltar ao diagrama e destacar as zero chamadas ao gerador. |

## <img src="visual/guia.svg" width="23" alt=""> 06 · Que cabo entra na porta WAN?

**Ação　02:34–03:07**

| Início | Narração | Movimento e demonstração |
| --- | --- | --- |
| 02:34 | Agora o cliente quer instalar o roteador. Qual cabo vai do modem até a porta WAN? | Separar as pontas do cabo entre o modem e o roteador. |
| 02:40 | O LangChain lê o guia da TP-Link em português. Das 82 páginas úteis, saem 164 trechos com a origem registrada. | Transformar o guia em 164 blocos. Selecionar dez candidatos. |
| 02:49 | A busca encontra dez candidatos. Depois de reordenar e filtrar os trechos, o sistema escolhe a página 12. | Abrir a pilha de páginas na 12 e iniciar a consulta no Swagger. |
| 02:56 | Veja o retorno do chat. O Gemma roda localmente. A API confere a frase e a fonte. | Mostrar a resposta real de `POST /chat`. Destacar a fonte e o cabo Ethernet. |
| 03:02 | A orientação é ligar o modem à porta WAN do roteador com um cabo Ethernet. | Encaixar a ponta na porta WAN. O cabo acende em verde. |

## <img src="visual/testes.svg" width="23" alt=""> 07 · O que pode chegar ao gerador?

**Ação　03:07–03:34**

| Início | Narração | Movimento e demonstração |
| --- | --- | --- |
| 03:07 | E se o cliente incluir o e-mail na pergunta? Antes da busca, a aplicação troca o endereço por um marcador. | Passar o e-mail pelo filtro até virar `[dado]`. |
| 03:14 | Ao pedir que o chat ignore o manual, recebo um bloqueio. Um texto vazio gera o erro 422. | Mostrar a recusa no chat e a resposta HTTP 422 para texto vazio. |
| 03:20 | O filtro tem limites. Um nome escrito por extenso pode passar. Por isso usamos exemplos fictícios. | Voltar ao diagrama e sinalizar o limite da proteção. |
| 03:27 | Agora troque a descrição por quatro dígitos. O campo continua preenchido. Mas o que sobrou da intenção do cliente? | Fazer o código 4831 atravessar o filtro de entrada. |

## <img src="visual/fluxo.svg" width="23" alt=""> 08 · Quando a descrição vira protocolo

**Resultado　03:34–04:10**

| Início | Narração | Movimento e demonstração |
| --- | --- | --- |
| 03:34 | Essa foi a mudança. Na simulação, substituímos 215 descrições por números de protocolo. As outras 92 mensagens ficaram intactas. | Converter 215 pontos em dígitos e deixar 92 intactos. |
| 03:44 | Nenhum desses códigos apareceu no vocabulário. Todos chegaram à regressão com o mesmo vetor zerado. | Reduzir as barras do vetor até zero. |
| 03:50 | Sem palavras para diferenciar os pedidos, os termos constantes do modelo decidiram. Os 215 protocolos foram classificados como suporte técnico. | Acender a saída `suporte_tecnico` com 24,59% de confiança no exemplo. |
| 04:00 | Como o modelo já classificava parte dessas mensagens como técnicas, o total passou de 45 para 223. Aí estão os 178 a mais. | Recompor a conta de 45 mais 178. O placar volta a 223. |

## <img src="visual/resultado.svg" width="23" alt=""> 09 · O alerta mostra onde investigar

**Resultado　04:10–04:40**

| Início | Narração | Movimento e demonstração |
| --- | --- | --- |
| 04:10 | No Evidently, comparamos os dois lotes com as mesmas 306 mensagens de referência. No controle, nenhum indicador disparou. | Mostrar o controle sem alerta, ao lado das quatro medidas. |
| 04:19 | Na simulação, veja como as mensagens encurtaram. A proporção de dígitos subiu e a distribuição das categorias mudou. | Abrir o relatório real do Evidently. Passar pelo quadro de distribuições. |
| 04:26 | O relatório marcou mudança nas quatro colunas. Eu começaria conferindo se a integração colocou o protocolo no lugar da descrição. | Expandir `fracao_digitos` e comparar as séries. Voltar ao campo `texto`. |
| 04:33 | Esse alerta mostra que os dados mudaram. Para medir os erros em produção, precisamos conferir os rótulos reais. | Manter as quatro barras e distinguir mudança nos dados de perda de acurácia. |

## <img src="visual/arquitetura.svg" width="23" alt=""> 10 · O que conferir antes de retreinar?

**Resultado　04:40–05:00**

| Início | Narração | Movimento e demonstração |
| --- | --- | --- |
| 04:40 | Em 25 casos, o fluxo com Ollama acertou todos. Com Gemini, acertou 24 na repetição. Uma chamada expirou. | Preencher as duas barras. Marcar o tempo de espera excedido em R03. |
| 04:48 | Testamos em Docker. Na AWS, a proposta é distribuir a carga entre réplicas da mesma versão. | Desenhar o balanceador e as duas réplicas da proposta AWS. |
| 04:55 | Antes de retreinar, confira o que chegou no campo de texto. | Os pontos se agrupam nas letras do título. A legenda acompanha a última frase. |

### Encerramento · 04:50–05:00

- **04:50–04:53** — As réplicas da proposta AWS ficam em primeiro plano. Os 307 pontos da abertura passam por trás delas e entram em órbita.
- **04:53–04:56** — O diagrama se dissolve. Os pontos desenham as letras de **Copiloto de suporte** enquanto o balão de conversa aparece.
- **04:56–04:58** — A assinatura mostra o nome do Datathon e o [repositório](https://github.com/primodeckers/datathon-five-phase). Rafael conclui a frase sobre o campo de texto.
- **04:58–05:00** — A legenda desaparece. A tela permanece em silêncio e escurece no último segundo.
