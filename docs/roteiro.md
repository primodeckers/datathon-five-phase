<p align="center">
  <img src="visual/copiloto.svg" width="100%" alt="Copiloto de suporte · Datathon de Machine Learning Engineering">
</p>

<h1 align="center">Roteiro de desenvolvimento</h1>

<p align="center">
  <a href="../README.md">Início</a> •
  <a href="especificacao.md">Arquitetura</a> •
  <a href="testes.md">Testes</a> •
  <a href="../reports/validacao.md">Resultados</a>
</p>

> [!IMPORTANT]
> A triagem acertou **103 de 126 chamados** no teste reservado. Na repetição dos casos do Archer AX12, o chat com o Gemma local acertou as **25 decisões** da bateria sintética e citou a página correta nas dez respostas técnicas. A reserva teve **17 acertos em 20** na primeira medição e 18 na repetição. O Evidently sinalizou **0 de 4 atributos no controle e 4 de 4 na simulação**. Consulte os [resultados e limites](../reports/validacao.md).

> [!TIP]
> **Antes de gravar o item 4.07**, confira as [respostas dos dois provedores](../reports/validacao.md#gemini) e as [ressalvas do RAG](../reports/validacao.md#auditoria). O vídeo deve incluir a execução real da API, os registros do MLflow e a interpretação do drift.

## 📋 Entregas e dependências

Cada item da lista inclui o teste do comportamento que introduz. Faça um commit por mudança verificável e **um push no fechamento de cada etapa**. Os códigos T01 a T12 remetem ao [plano de testes](testes.md).

| Etapa | Situação ou estimativa | Resultado que libera a próxima etapa |
| --- | ---: | --- |
| 0. Planejamento | 🟢 Concluída | Escopo, especificação, testes, reprodução e estratégia Git publicados juntos |
| 1. Triagem, API e tracking | 🟢 Concluída | Mesmo classificador no MLflow e na API |
| 2. IA generativa e RAG | 🟢 Concluída | Resposta técnica fundamentada e recusa segura demonstradas |
| 3. Observabilidade e validação | 🟢 Concluída | Eventos sem conteúdo do chamado e drift demonstrado no HTML |
| 4. Docker, nuvem e governança | 🟡 6 de 7 itens | T01–T12 aprovados em clone limpo. Falta o vídeo STAR |

Reservar mais um dia para imprevistos. A estimativa inicial de 12–15 dias úteis incluía essa reserva. O enunciado consultado não informa data de entrega. Conferir o prazo e a forma de envio na plataforma do curso antes de fechar o calendário.

---

## <img src="visual/guia.svg" width="23" alt=""> Etapa 0 · Planejamento

- [x] Registrar [regras de commits e publicação](../AGENTS.md).
- [x] Mapear os cinco critérios para [contratos e decisões técnicas](especificacao.md).
- [x] Definir [testes](testes.md) e [reprodução](reproducao.md).
- [x] Ordenar o trabalho, as verificações e os entregáveis.

---

## <img src="visual/dados.svg" width="23" alt=""> Etapa 1 · Triagem, API e tracking

**Objetivo** — classificar um chamado enviado pelo Swagger e localizar no MLflow a execução que gerou a previsão.

- [x] **1.01** `chore: protege arquivos locais` — excluir credenciais, dados, ambientes, pesos, índices, bancos e logs. Conferir com `git check-ignore` e preservar o HTML de entrega.
- [x] **1.02** `build: fixa o ambiente Python` — criar dependências de execução e desenvolvimento, ambiente de exemplo e teste de importação.
- [x] **1.03** `ci: executa testes locais no GitHub` — automatizar a suíte sem rede externa durante os testes e sem credenciais.
- [x] **1.04** `docs(dados): registra a fonte escolhida` — confrontar a base candidata com os critérios da especificação. Conferir licença, idioma, classes, volume e mensagens técnicas. Registrar também o manual e o provedor pretendidos e verificar como obter acesso.
- [x] **1.05** `feat(dados): verifica a base pública` — implementar obtenção em revisão fixa, conferência de hash e validação do esquema.
- [x] **1.06** `feat(dados): prepara o texto do chamado` — extrair a entrada, normalizar e remover dados pessoais sem incluir a resposta do atendente.
- [x] **1.07** `feat(dados): separa os conjuntos` — tratar duplicatas e gerar um manifesto reproduzível das divisões. Verificar T01.
- [x] **1.08** `feat(treino): mede a classe majoritária` — criar a referência com as métricas comuns.
- [x] **1.09** `feat(treino): treina a triagem textual` — ajustar TF-IDF e regressão logística. Selecionar os parâmetros na validação.
- [x] **1.10** `feat(mlflow): registra os experimentos` — executar os dois modelos com a mesma divisão e comparar os resultados no painel local.
- [x] **1.11** `feat(treino): exporta o modelo selecionado` — congelar o limiar, avaliar no teste reservado e salvar o pipeline associado à execução. Verificar T02.
- [x] **1.12** `feat(api): expõe a triagem` — carregar o modelo, validar o corpo básico e implementar `POST /triagem`. Verificar T03.
- [x] **1.13** `feat(api): informa a saúde do serviço` — disponibilizar `/health` e `/ready`, inicialmente para o classificador.
- [x] **1.14** `docs: registra resultados da triagem` — documentar comandos testados, distribuição, comparação, erros por classe e execução escolhida.

**Fechamento da etapa 1** — T01 a T03 passaram nos dois ambientes locais. O [relatório](../reports/validacao.md) reúne as métricas, os erros e os exemplos do Swagger.

---

## <img src="visual/arquitetura.svg" width="23" alt=""> Etapa 2 · IA generativa, RAG e guardrails

**Objetivo** — resolver apenas o que o manual sustenta. Priorizar esta etapa porque concentra 30% da avaliação.

- [x] **2.01** `docs(rag): prepara o manual de suporte` — fixar a edição e o hash do PDF oficial em português e automatizar o download da TP-Link.
- [x] **2.02** `test(rag): anota perguntas e fontes` — separar exemplos de desenvolvimento e bateria final com páginas e comportamentos esperados.
- [x] **2.03** `feat(rag): extrai páginas do PDF` — validar arquivo, texto e metadados de origem.
- [x] **2.04** `feat(rag): divide o manual em trechos` — aplicar a divisão por página com IDs estáveis. Verificar T06.
- [x] **2.05** `feat(rag): indexa o manual no FAISS` — gerar embeddings locais e guardar o manifesto do índice.
- [x] **2.06** `feat(rag): recupera evidências` — medir Hit@3 em desenvolvimento e calibrar a abstenção. Verificar T07.
- [x] **2.07** `feat(seguranca): filtra instruções indevidas` — validar pergunta e contexto antes da geração.
- [x] **2.08** `feat(privacidade): restringe o envio externo` — reutilizar a limpeza local e testar o conteúdo exato enviado ao cliente simulado.
- [x] **2.09** `feat(rag): integra o gerador` — criar o adaptador do provedor, prompt versionado, limites e tratamento de indisponibilidade.
- [x] **2.10** `feat(rag): valida as fontes da resposta` — rejeitar saída insegura e citações incompatíveis. Verificar T08–T09.
- [x] **2.11** `feat(api): roteia o chat pela triagem` — conectar `/chat` ao classificador, à busca e ao gerador, com encaminhamento e abstenção. Verificar T05.
- [x] **2.12** `feat(api): verifica dependências do chat` — atualizar `/ready` e cobrir falhas sem afetar `/triagem`. Verificar T10.
- [x] **2.13** `test(rag): avalia o fluxo completo` — executar os 25 casos finais e separar erros de classificação, recuperação e geração.
- [x] **2.14** `docs: registra evidências do chat` — salvar contagens, fontes conferidas e limitações do ensaio real.

**Fechamento 2** — T05–T10 passaram. O [guia do Archer AX12 V1](https://static.tp-link.com/upload/manual/2023/202308/20230807/1910013387_Archer%20AX12%28EU_US%291.0_UG_V1_PT.pdf), a [bateria final](../tests/cases/final.csv) e a [reprodução](reproducao.md) estão disponíveis. O Ollama com Gemma 3 permanece como padrão. A [avaliação pela API do Gemini](../reports/validacao.md#gemini) registrou 22/25 casos corretos na primeira rodada e 24/25 na repetição, com um erro 504 nessa última execução.

---

## <img src="visual/resultado.svg" width="23" alt=""> Etapa 3 · Observabilidade, drift e validação

**Objetivo** — impedir entradas inválidas e mostrar, com um experimento controlado, como uma mudança nos chamados aparece no relatório.

- [x] **3.01** `feat(api): aplica limites aos chamados` — compartilhar o esquema estrito dos POSTs e sanitizar os erros 422. Verificar T04.
- [x] **3.02** `feat(obs): registra decisões sem conteúdo` — medir duração, status e versão com um identificador de requisição. Repetir T09.
- [x] **3.03** `feat(drift): extrai sinais da triagem` — gerar somente os atributos agregáveis definidos na especificação.
- [x] **3.04** `feat(drift): constrói o lote de controle` — dividir dados de referência e controle em grupos disjuntos, preservando o teste reservado do classificador.
- [x] **3.05** `feat(drift): simula degradação` — copiar o controle e substituir 70% das mensagens por códigos curtos com semente fixa. Registrar as contagens.
- [x] **3.06** `feat(drift): gera o relatório Evidently` — aplicar a mesma configuração ao controle e ao lote alterado. Registrar testes, limiares e colunas sinalizadas. Verificar T11.
- [x] **3.07** `docs(drift): publica o HTML revisado` — entregar `reports/drift.html` do lote alterado e uma comparação com o controle. Revisar o HTML inclusive dados incorporados.

**Fechamento 3** — T01–T11 passaram. Os dois POSTs rejeitam entradas inválidas e registram eventos com o identificador da resposta. Ao substituir 215 das 307 mensagens por códigos curtos, os quatro sinais dispararam. O controle permaneceu sem alerta. A repetição em clone limpo confirmou as contagens e as decisões. Consulte o [relatório do Evidently](../reports/drift.html), o [resumo em JSON](../reports/drift.json) e a [interpretação dos resultados](../reports/validacao.md).

---

## <img src="visual/terminal.svg" width="23" alt=""> Etapa 4 · Docker, nuvem, governança e entrega

**Objetivo** — permitir que outra pessoa execute o projeto e confira cada item da avaliação.

- [x] **4.01** `build: restringe o contexto Docker` — criar `.dockerignore` e conferir arquivos que entram na construção.
- [x] **4.02** `build: empacota a FastAPI` — criar `Dockerfile` com dependências fixadas, usuário sem privilégios e diretório de artefatos configurável.
- [x] **4.03** `test(docker): verifica a API empacotada` — iniciar o contêiner do zero, montar artefatos somente para leitura e validar as rotas. Verificar T12.
- [x] **4.04** `docs: desenha a arquitetura de nuvem` — explicar no README o tráfego, as réplicas, o carregamento dos artefatos, a escala, os segredos e a reversão.
- [x] **4.05** `docs: descreve privacidade por design` — mostrar no README quais dados entram, o que sai para o LLM, retenção, acesso e riscos residuais. Vincular a T09.
- [x] **4.06** `docs: valida a instalação do zero` — usar um clone local limpo do commit candidato e registrar resultados T01–T12. Corrigir falhas em commits individuais.
- [ ] **4.07** `docs: finaliza a demonstração STAR` — ensaiar, gravar e conferir vídeo e permissões. Registrar a referência conforme o canal de entrega da turma.

**Fechamento técnico** — os [223 testes](../reports/validacao.md#gemini) passaram em um clone limpo. O README inclui a [execução em Docker](../README.md#docker), o [desenho de nuvem](../README.md#nuvem) e a [análise de privacidade](../README.md#privacidade). A entrega final depende do vídeo, da conferência do canal de envio e do registro do SHA submetido.

---

## <img src="visual/fluxo.svg" width="23" alt=""> Vídeo de 5 minutos

**Como o suporte ganhou 178 classificações técnicas sem receber mais chamados?** Essa pergunta abre a prévia. O espectador acompanha dois pedidos e descobre a causa quando vê as descrições virarem números de protocolo.

O [texto das 40 falas](../scripts/star/roteiro.json) define a duração e o início de cada intervenção. O [player](../scripts/star/palco.html) aproxima o mapa da cena ativa. As [animações](../scripts/star/cenas.js) desenham cada quadro a partir do tempo decorrido. Veja [como executar a prévia](reproducao.md#previa).

| Tempo | STAR | Ação em cena |
| --- | --- | --- |
| 0:00–0:31 | Situação | Surgem 307 pontos. A contagem de previsões técnicas passa de 45 para 223 sem aumentar o lote. |
| 0:31–0:58 | Tarefa | Dois pedidos atravessam o classificador. O cancelamento segue para contratos e a dúvida de instalação precisa de uma fonte. |
| 0:58–1:28 | Ação | Dos 944 exemplos, somem duplicatas e conflitos. Os pontos se reagrupam por divisão. Trinta exemplos entram só no treino. |
| 1:28–2:06 | Ação | A referência acerta os 15 técnicos e erra os outros 110 pedidos de validação. Duas barras comparam o F1 macro. Depois entra o lote de teste. |
| 2:06–2:32 | Ação | O pedido de cancelamento atravessa a API em Docker. A resposta destaca a versão do classificador e o fim do caminho sem geração. |
| 2:32–3:07 | Ação | A busca parte de 164 trechos, destaca a página 12 do guia do Archer AX12 e liga o modem à porta WAN com um cabo Ethernet. |
| 3:07–3:37 | Ação | Um filtro mascara o e-mail e bloqueia uma instrução. A API rejeita texto vazio, mas aceita um protocolo de quatro dígitos. |
| 3:37–4:09 | Resultado | 215 descrições viram códigos. Os pesos do vetor caem a zero. Todos os códigos recebem a mesma categoria. |
| 4:09–4:40 | Resultado | Quatro indicadores mudam de direção ou magnitude. Volta a pergunta inicial. Qual campo a integração enviou no lugar da descrição? |
| 4:40–5:00 | Resultado | A bateria de 25 casos se separa por decisão. A proposta de réplicas na AWS antecede a volta aos 307 pontos. |

> [!IMPORTANT]
> A prévia é uma proposta de narrativa. Para a entrega, integrar à animação a execução real do [Swagger](http://127.0.0.1:18000/docs), os registros do [MLflow](http://127.0.0.1:5000) e o [relatório de drift](../reports/drift.html). A ideia é abrir cada interface em movimento dentro do mapa, com destaque na resposta, na métrica ou no gráfico correspondente. Os desenhos da prévia são ilustrativos.

Ensaiar com dados fictícios e ocultar contas, caminhos pessoais, chaves e notificações. Conferir no MP4 final o tempo, a sincronia, a leitura das telas e o acesso ao link de entrega em uma janela sem login.

---

## <img src="visual/testes.svg" width="23" alt=""> Conferência da entrega

- [x] Código de preparação, treino, API, RAG e drift presente no repositório público.
- [x] `reports/drift.html` abre no navegador depois do download e mostra o drift detectado.
- [x] `Dockerfile` e `requirements.txt` funcionam a partir das instruções publicadas.
- [x] README traz execução, resultados, arquitetura de nuvem e proteção de dados antes do provedor.
- [x] Manter o Ollama como padrão e testar o [contrato do Gemini](../tests/test_provider.py), inclusive a proteção da entrada no [chat](../tests/test_chat.py).
- [x] Registrar o modelo, as chamadas e os resultados do [ensaio real com Gemini](../reports/validacao.md#gemini), incluindo as [páginas e falhas por caso](../reports/gemini.csv).
- [x] Ler o guia com o PyPDFLoader do LangChain, conferir as páginas e reproduzir o índice.
- [x] Repetir as [duas perguntas sobre Reset](../tests/cases/reset.csv) e conferir a distinção entre WPS e restauração de fábrica.
- [x] Registrar a [reserva de 20 perguntas](../tests/cases/reserva.csv), o primeiro resultado e os erros antes de repetir a avaliação.
- [x] Reproduzir os testes, o treino, a indexação, o drift e o Docker em [clone limpo](../reports/validacao.md#auditoria).
- [ ] Vídeo STAR de 5 minutos tem áudio legível, telas visíveis, links acessíveis e nenhuma credencial exposta.
- [x] A reprodução funciona sem a pasta privada de aulas. O histórico e os arquivos técnicos foram revisados.
- [ ] Confirmar prazo, canal de envio, acesso ao vídeo e SHA da entrega final.
