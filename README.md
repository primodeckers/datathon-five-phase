# Datathon · Fase 5 — Copiloto de suporte

Uma API para classificar chamados, consultar um manual em PDF quando o problema for técnico e responder com a página usada como evidência. Um experimento em lote deve mostrar quando os dados recebidos mudam de perfil.

**Estado atual** — planejamento concluído. A implementação começa na tarefa 1.01 do [roteiro de desenvolvimento](docs/roteiro.md). O repositório ainda não contém a API, modelos treinados ou resultados de avaliação.

## Como vamos demonstrar o projeto

1. Um pedido de cancelamento segue para atendimento sem usar o modelo generativo.
2. Uma dúvida sobre o roteador aciona a busca no manual. A resposta identifica a página que sustenta a orientação.
3. Uma pergunta sem evidência recebe uma mensagem de limite. Uma tentativa de ignorar o manual é bloqueada.
4. Uma simulação compara chamados de referência com um lote degradado. O relatório HTML do Evidently mostra quais distribuições mudaram.

## Documentação

| Para consultar | Documento |
| --- | --- |
| Ordem das tarefas, estimativas, critérios de conclusão e vídeo STAR | [Roteiro](docs/roteiro.md) |
| Pesos da avaliação, dados candidatos, contratos HTTP e arquitetura | [Especificação](docs/especificacao.md) |
| Cenários, métricas, metas internas e evidências | [Plano de testes](docs/testes.md) |
| Ambiente, comandos previstos e verificação em clone limpo | [Reprodutibilidade](docs/reproducao.md) |
| Commits pequenos e push ao final de cada etapa | [Fluxo de trabalho](AGENTS.md) |

## Entrega planejada

O código deverá incluir treino com MLflow local, API FastAPI, pipeline RAG com guardrails, simulação de drift, Dockerfile e requirements.txt. Antes da entrega, este README receberá os comandos verificados, os resultados, o link do relatório HTML, o desenho de nuvem e as medidas de proteção de dados. O vídeo de cinco minutos deverá mostrar a API local, o painel do MLflow e a interpretação do relatório.
