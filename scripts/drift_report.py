from html import escape
from pathlib import Path
from string import Template

ROOT = Path(__file__).parent


def score(label, data):
    count = data["sinais"]
    status = "Drift detectado" if data["alerta"] else "Sem alerta"
    color = "#ffd061" if data["alerta"] else "#63e5b0"
    bars = '<i class="ativo"></i>' * count + "<i></i>" * (4 - count)
    return (
        f'<div style="--tom:{color}"><div class="linha">{label}'
        f"<strong>{status} · {count}/4</strong></div>"
        f'<div class="barra" aria-hidden="true">{bars}</div></div>'
    )


def table_row(title, values):
    cells = "".join(f"<td>{v.replace('.', ',')}</td>" for v in values)
    return f'<tr><th scope="row">{title}</th>{cells}</tr>'


def render(snapshot, summary):
    batches = [summary[k] for k in ("referencia", "controle", "simulacao")]
    rows = [
        table_row("Caracteres por chamado", [f"{b['medias']['caracteres']:.2f}" for b in batches]),
        table_row("Palavras por chamado", [f"{b['medias']['palavras']:.2f}" for b in batches]),
        table_row(
            "Fração média de dígitos", [f"{b['medias']['fracao_digitos']:.2%}" for b in batches]
        ),
        table_row(
            "Previsões de suporte técnico",
            [f"{b['categorias'].get('suporte_tecnico', 0) / b['total']:.2%}" for b in batches],
        ),
    ]
    header = Template((ROOT / "report_header.html").read_text(encoding="utf8")).substitute(
        seed=summary["semente"],
        version=escape(summary["evidently"]),
        changed=summary["substituicoes"],
        size=batches[1]["total"],
        baseline=batches[0]["total"],
        scores=score("Controle", batches[1]) + score("Simulação", batches[2]),
        rows="".join(rows),
        zero=summary["codigos_sem_termos"],
        threshold=f"{summary['limiar_global']:.0%}",
        alpha=f"{summary['alfa']:.0%}",
    )
    css = (ROOT / "report_style.css").read_text(encoding="utf8")
    html = snapshot.get_html_str(as_iframe=False)
    if "<body>" not in html or "</head>" not in html:
        raise ValueError("Estrutura do relatório Evidently incompatível.")
    title = "<title>Drift nos chamados · Copiloto de suporte</title>"
    html = html.replace("</head>", f"{title}<style>{css}</style></head>", 1)
    return html.replace("<body>", "<body>" + header, 1)
