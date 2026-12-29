"""Gera as figuras do README e da especificação. Execute python -m scripts.gerar_diagramas."""

import json
from html import escape
from pathlib import Path

PASTA = Path(__file__).resolve().parents[1] / "docs" / "visual"
OURO = "#F2C14E"
VERDE = "#4CC38A"
CINZA = "#99ACCC"
TEXTO = "#CDDCF7"

# Cada ícone ocupa uma grade de 24 unidades. A animação fica separada das legendas.
ICONES = {
    "pacote": "M3 7l9-5 9 5v10l-9 5-9-5zM3 7l9 5 9-5M12 12v10M7.5 4.5l9 5",
    "rede": "M9 2h6v5H9zM12 7v5M5 17v-5h14v5M2 17h6v5H2zM16 17h6v5h-6z",
    "servidor": "M2 3h20v7H2zM2 14h20v7H2zM6 6h1M6 17h1M15 6h4M15 17h4",
    "base": "M4 6a8 3 0 1 0 16 0a8 3 0 1 0-16 0v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0",
    "filtro": "M2 4h20l-8 9v6l-4 2v-8z",
    "modelo": "M3 5h8v14h9M11 5h9M11 12h9M18 3l2 2-2 2m0 3 2 2-2 2m0 3 2 2-2 2",
    "grafico": "M3 20h18M6 16v-6m6 6V3m6 13V7",
    "arquivo": "M4 3h11l5 5v13H4zM14 3v6h6M8 12h8M8 16h5",
    "chamado": "M3 4h18v13H9l-5 4v-4H3zM7 9h10M7 13h6",
    "api": "m7 6-5 6 5 6m10-12 5 6-5 6M14 3l-4 18",
    "mascara": "M12 2 3 6v5q0 7 9 11 9-4 9-11V6zM8 12l3 3 5-6",
    "resposta": "M3 4h18v13H9l-5 4v-4H3zM8 10l3 3 5-5",
    "busca": "M17 10a7 7 0 1 1-14 0a7 7 0 1 1 14 0m-2 5 6 6",
    "livro": "M3 4q5-2 9 1 4-3 9-1v15q-5-2-9 1-4-3-9-1zM12 5v15",
    "pessoa": "M16 7a4 4 0 1 1-8 0a4 4 0 1 1 8 0M4 21a8 8 0 0 1 16 0",
    "bloqueio": "M21 12a9 9 0 1 1-18 0a9 9 0 1 1 18 0M6 6l12 12",
}

ESTILO = """  <defs>
    <linearGradient id="azul" x2="1" y2="1">
      <stop stop-color="#14254A"/><stop offset="1" stop-color="#1D3870"/>
    </linearGradient>
    <marker id="seta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6"
            markerHeight="6" orient="auto">
      <path d="M0 0L10 5 0 10Z" fill="#F2C14E"/>
    </marker>
    <filter id="luz" x="-120%" y="-120%" width="340%" height="340%">
      <feGaussianBlur stdDeviation="3"/>
      <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <style>
    text { font-family: "Segoe UI", Helvetica, Arial, sans-serif }
    .rota { stroke: #F2C14E; stroke-width: 2.3; stroke-dasharray: 7 6;
            fill: none; animation: avancar .8s linear infinite }
    @keyframes avancar { to { stroke-dashoffset: -13 } }
    .icone { transform-origin: center; transform-box: fill-box;
             animation: pulso 3s ease-in-out infinite; animation-delay: var(--inicio) }
    .busca { animation-name: procurar }
    .grafico { transform-origin: center bottom; animation-name: barras }
    @keyframes pulso { 50% { transform: translateY(-2px) scale(1.12); stroke: #F2C14E } }
    @keyframes procurar { 50% { transform: translate(4px,-2px) rotate(-12deg) } }
    @keyframes barras { 50% { transform: scaleY(.65) } }
    @media (prefers-reduced-motion: reduce) {
      .icone { animation-duration: 5s }
      .rota { animation-duration: 1.6s }
    }
  </style>"""


def texto(x, y, valor, tamanho=15, cor=TEXTO, peso=400, ancora="start"):
    return (
        f'<text x="{x}" y="{y}" text-anchor="{ancora}" font-size="{tamanho}" '
        f'font-weight="{peso}" fill="{cor}">{escape(valor)}</text>'
    )


def figura(titulo, explicacao, altura, elementos):
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {altura}" '
            f'width="1200" height="{altura}" role="img" aria-labelledby="titulo descricao">',
            f'  <title id="titulo">{escape(titulo)}</title>',
            f'  <desc id="descricao">{escape(explicacao)}</desc>',
            ESTILO,
            f'  <rect width="1200" height="{altura}" rx="18" fill="url(#azul)"/>',
            "  " + texto(40, 46, titulo, 26, "white", 700),
            "  " + texto(40, 73, explicacao, 16),
            *["  " + item for item in elementos],
            "</svg>",
            "",
        ]
    )


def faixa(y, titulo):
    return (
        f'<rect x="20" y="{y}" width="1160" height="195" rx="14" fill="white" '
        'fill-opacity=".04" stroke="white" stroke-opacity=".16"/>\n  '
        f'<g letter-spacing="1.5">{texto(40, y + 29, titulo, 14, OURO, 700)}</g>'
    )


def legenda(x, cor, descricao):
    return f'<circle cx="{x}" cy="40" r="6" fill="{cor}"/>' + texto(x + 14, 45, descricao, 14)


def bloco(x, y, titulo, linha1, linha2, icone, *, largura=192, pronto=True):
    centro = largura // 2
    cor = VERDE if pronto else CINZA
    atraso = -((x + y) % 27) / 10
    return f"""<g class="bloco" transform="translate({x} {y})">
    <rect width="{largura}" height="118" rx="12" fill="#1E3A6E"
          stroke="#547EC3" stroke-width="1.6"/>
    <circle cx="{largura - 17}" cy="0" r="6.5" fill="{cor}" stroke="#14254A" stroke-width="2.5"/>
    <g transform="translate({centro - 12} 11)" fill="none" stroke-linecap="round"
       stroke-linejoin="round" stroke-width="2" stroke="#E8F1FF">
      <path class="icone {icone}" style="--inicio:{atraso}s" d="{ICONES[icone]}"/>
    </g>
    {texto(centro, 58, titulo, 17, "white", 700, "middle")}
    {texto(centro, 81, linha1, 14, TEXTO, 400, "middle")}
    {texto(centro, 100, linha2, 14, TEXTO, 400, "middle")}
  </g>"""


def ligar(caminho, atraso, duracao=1.5):
    """O ponto luminoso percorre exatamente o mesmo caminho da seta."""
    return f"""<path class="rota" d="{caminho}" marker-end="url(#seta)"/>
  <circle r="4.5" fill="{OURO}" filter="url(#luz)">
    <animateMotion path="{caminho}" begin="-{atraso}s" dur="{duracao}s" repeatCount="indefinite"/>
  </circle>"""


def triagem():
    treino = [
        ("Base pública", "944 conversas", "em português", "base"),
        ("Preparação", "834 após limpeza", "+ 30 só no treino", "filtro"),
        ("Treino", "TF-IDF e regressão", "logística", "modelo"),
        ("Validação", "Seis configurações", "F1 macro e recall", "grafico"),
        ("MLflow", "Métricas de teste", "e modelo escolhido", "arquivo"),
    ]
    api = [
        ("Chamado", "Primeira mensagem", "do cliente", "chamado"),
        ("FastAPI", "POST /triagem", "1 a 1.000 caracteres", "api"),
        ("Limpeza", "Normalização e", "mascaramento", "mascara"),
        ("Classificador", "Nove categorias", "de atendimento", "modelo"),
        ("Decisão", "Categoria, confiança", "e versão do modelo", "resposta"),
    ]
    partes = [
        legenda(1010, VERDE, "implementado"),
        faixa(94, "TREINO E REGISTRO"),
        faixa(312, "INFERÊNCIA LOCAL  ·  UM CHAMADO POR VEZ"),
    ]
    for y, grupo in [(144, treino), (362, api)]:
        for i, dados in enumerate(grupo):
            x = 40 + i * 232
            partes.append(bloco(x, y, *dados))
            if i:
                partes.append(ligar(f"M{x - 39} {y + 59}h37", round(i * 0.4, 1)))
    partes.extend(
        [
            ligar("M1064 263V301H832V360", 0.7, 4.4),
            texto(848, 330, "triagem.joblib", 14, OURO, 600),
            texto(848, 349, "cópia local do modelo", 13),
        ]
    )
    return figura(
        "Como o copiloto classifica um chamado",
        "O treino salva o modelo. A API carrega o arquivo uma vez, quando inicia.",
        528,
        partes,
    )


def consulta():
    entradas = [
        ("Entrada", "POST /chat", "Validação e filtros", "mascara"),
        ("Triagem", "A classe é técnica", "e a confiança basta?", "modelo"),
        ("Guia do Archer AX12", "A busca no FAISS trouxe", "evidência suficiente?", "busca"),
        ("Geração", "O LLM usou só os trechos", "e citou uma fonte válida?", "arquivo"),
    ]
    saidas = [
        ("Recusa segura", "A pergunta fica retida", "antes da geração.", "bloqueio"),
        ("Atendimento humano", "O chat orienta o cliente", "a procurar a equipe.", "pessoa"),
        ("Sem evidência", "O chat informa que o manual", "não cobre a dúvida.", "livro"),
        ("Resposta", "O cliente recebe a orientação", "com a página do manual.", "resposta"),
    ]
    partes = [
        legenda(1000, VERDE, "implementado"),
        faixa(94, "CONSULTA  ·  CAMINHO DA PERGUNTA"),
        faixa(312, "SAÍDAS"),
    ]
    for i, (entrada, saida) in enumerate(zip(entradas, saidas, strict=True)):
        x = 40 + 294 * i
        partes.append(bloco(x, 144, *entrada, largura=238))
        partes.append(bloco(x, 362, *saida, largura=238))
        if i:
            partes.append(ligar(f"M{x - 55} 203h53", i * 0.5))
            partes.append(texto(x - 28, 188, "OK" if i == 1 else "Sim", 14, OURO, 700, "middle"))
        partes.append(ligar(f"M{x + 119} 263V360", i * 0.5, 2.6))
        partes.append(texto(x + 133, 305, ["Bloqueio", "Não", "Não", "Sim"][i], 14, OURO, 700))
    partes.append(
        texto(
            40,
            531,
            "Se o texto gerado não confere com a fonte, o chat se abstém. "
            "Instruções inseguras geram bloqueio.",
            15,
        )
    )
    return figura(
        "Quando o chat consulta o guia da TP-Link",
        "A triagem decide se é preciso buscar evidências antes de chamar o modelo generativo.",
        556,
        partes,
    )


def manual():
    faixas = [
        [
            ("Guia do Archer AX12", "PDF oficial em português", "SHA-256 verificado", "arquivo"),
            ("PyPDFLoader", "LangChain lê o PDF", "82 páginas de suporte", "livro"),
            ("Divisão em trechos", "164 trechos com ID", "e página de origem", "filtro"),
            ("Índice local", "E5 em 384 dimensões", "FAISS em memória", "base"),
        ],
        [
            ("Pergunta técnica", "Por quanto tempo seguro", "o botão Reset?", "chamado"),
            ("Busca local", "Distinguir botão físico", "e restauração pelo painel", "busca"),
            ("Seleção de fonte", "10 candidatos → 3 trechos", "Botão físico · página 9", "filtro"),
            ("Resposta verificada", "Cerca de 6 segundos", "Fonte conferida pela API", "resposta"),
        ],
    ]
    partes = [
        legenda(985, VERDE, "testado localmente"),
        faixa(94, "01   /   PREPARO DO GUIA"),
        faixa(312, "02   /   CONSULTA SOBRE O BOTÃO RESET"),
    ]
    for y, cards in zip((144, 362), faixas, strict=True):
        for i, card in enumerate(cards):
            x = 40 + 294 * i
            partes.append(bloco(x, y, *card, largura=238))
            if i:
                partes.append(ligar(f"M{x - 55} {y + 59}h53", i * 0.5))
    partes.extend(
        [
            ligar("M1041 263V300H747V360", 1.1, 4.5),
            texto(775, 331, "Vetores do manual", 14, OURO, 700),
            texto(
                40,
                530,
                "O gerador recebe o trecho selecionado. "
                "A API confere o identificador e a frase antes de citar o PDF.",
                15,
            ),
        ]
    )
    return figura(
        "Como a pergunta encontra a página certa",
        "O exemplo acompanha a restauração de fábrica pelo botão WPS/Reset do roteador.",
        556,
        partes,
    )


def amostra():
    grupos = [
        ("Treino", 583, "#5079BC", "Ajuste do modelo"),
        ("Validação", 125, "#A78BFA", "Escolha dos parâmetros"),
        ("Teste", 126, OURO, "Avaliação final"),
    ]
    total = sum(contagem for _, contagem, _, _ in grupos)
    elementos = []
    inicio = 40
    for i, (nome, n, cor, uso) in enumerate(grupos):
        largura = round(1112 * n / total)
        meio = inicio + largura // 2
        elementos.extend(
            [
                f'<rect x="{inicio}" y="103" width="{largura}" height="55" rx="8" fill="{cor}">'
                f'<animate attributeName="width" from="0" to="{largura}" '
                f'dur="{0.65 + i * 0.25}s" fill="freeze"/></rect>',
                texto(
                    meio, 138, f"{nome} · {n}", 18, "white" if i == 0 else "#14254A", 700, "middle"
                ),
                texto(meio, 185, uso, 14, TEXTO, 400, "middle"),
            ]
        )
        inicio += largura + 4
    elementos.append(
        texto(
            40,
            226,
            "Os 30 exemplos autorais entraram depois da divisão. "
            "O treino passou de 583 para 613 chamados.",
            15,
        )
    )
    return figura(
        "Como dividimos os dados públicos",
        f"Das 944 conversas, {total} ficaram após a limpeza. "
        "Mantivemos a proporção das nove categorias em cada conjunto.",
        250,
        elementos,
    )


def drift():
    dados = json.loads((PASTA.parents[1] / "reports/drift.json").read_bytes())
    ref = dados["referencia"]["total"]
    controle = dados["controle"]
    sim = dados["simulacao"]
    n = controle["total"]
    trocas = dados["substituicoes"]

    def resultado(lote):
        return (
            "Drift detectado" if lote["alerta"] else "Sem alerta",
            f"{lote['sinais']} de 4 sinais com drift",
            f"{lote['categorias']['suporte_tecnico']} previsões de suporte",
            "grafico",
        )

    grupos = [
        [
            ("Treino", f"{ref + n} chamados", "Divisão por categoria", "base"),
            ("Lotes separados", f"Referência · {ref}", f"Controle · {n}", "filtro"),
            ("Evidently AI", "Referência × controle", "Quatro distribuições", "busca"),
            resultado(controle),
        ],
        [
            ("Cópia do controle", f"{n} chamados", f"Semente {dados['semente']}", "arquivo"),
            (
                "Códigos curtos",
                f"{trocas} textos substituídos",
                f"{n - trocas} textos preservados",
                "chamado",
            ),
            ("Evidently AI", "Referência × simulação", "Mesmos testes e limites", "busca"),
            resultado(sim),
        ],
    ]
    partes = [
        legenda(1000, VERDE, "implementado"),
        faixa(94, "01   /   CONTROLE"),
        faixa(312, "02   /   SIMULAÇÃO"),
    ]
    for y, grupo in zip([144, 362], grupos, strict=True):
        for i, dados_bloco in enumerate(grupo):
            x = 40 + 294 * i
            partes.append(bloco(x, y, *dados_bloco, largura=238))
            if i:
                partes.append(ligar(f"M{x - 55} {y + 59}h53", i * 0.45))
    partes.extend(
        [
            ligar("M453 263V300H212V360", 1.2, 4.4),
            texto(470, 305, "O controle original permanece intacto.", 14, OURO, 700),
            texto(
                40,
                530,
                "O alerta global exige drift em pelo menos dois dos quatro sinais. "
                "A classificação roda localmente, sem consultar o chat.",
                15,
            ),
        ]
    )
    return figura(
        "Como o monitor detecta mudanças nos chamados",
        "O mesmo modelo classifica os três lotes. A referência é comum aos dois cenários.",
        556,
        partes,
    )


def nuvem():
    partes = [
        legenda(868, VERDE, "testado localmente"),
        legenda(1050, CINZA, "proposto"),
        faixa(94, "01   /   PUBLICAÇÃO DE UMA VERSÃO"),
        faixa(312, "02   /   ATENDIMENTO"),
    ]
    componentes = [
        (40, 144, "Imagem Docker", "API e dependências", "sem dados nem chaves", "pacote", True),
        (334, 144, "Amazon ECR", "Imagem identificada", "pelo digest", "arquivo", False),
        (
            628,
            144,
            "ECS Fargate",
            "Início da tarefa",
            "e verificação dos arquivos",
            "servidor",
            False,
        ),
        (922, 144, "Amazon S3", "Modelo, guia e índice", "com versões fixadas", "base", False),
        (40, 362, "Cliente", "Chamado enviado", "por HTTPS", "chamado", False),
        (334, 362, "Balanceador", "ALB verifica /ready", "antes de enviar tráfego", "rede", False),
        (628, 362, "FastAPI", "Triagem e busca local", "em cada réplica", "api", True),
        (922, 362, "Gemini", "Pergunta tratada", "e trechos selecionados", "mascara", False),
    ]
    for x, y, titulo, a, b, icone, pronto in componentes:
        partes.append(bloco(x, y, titulo, a, b, icone, largura=238, pronto=pronto))
    for i, rota in enumerate(
        [
            "M279 203h53",
            "M573 203h53",
            "M921 203h-53",
            "M747 263V360",
            "M279 421h53",
            "M573 421h53",
            "M867 421h53",
        ]
    ):
        partes.append(ligar(rota, i * 0.4))
    partes.append(
        texto(
            40,
            530,
            "A triagem termina na API. Só perguntas técnicas com evidência seguem para o gerador.",
        )
    )
    return figura(
        "Como a API poderia escalar na AWS",
        "Cada réplica inicia com a mesma versão da imagem, do classificador e do índice.",
        556,
        partes,
    )


def gerar():
    return {
        "pipeline.svg": triagem(),
        "consulta.svg": consulta(),
        "manual-rag.svg": manual(),
        "amostra.svg": amostra(),
        "drift.svg": drift(),
        "nuvem.svg": nuvem(),
    }


if __name__ == "__main__":
    for nome, conteudo in gerar().items():
        (PASTA / nome).write_bytes(conteudo.encode("utf-8"))
