"""Avaliação com o provedor configurado. Só imprime IDs, páginas e decisões."""

import argparse
import csv
import os
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from dotenv import load_dotenv
from fastapi.testclient import TestClient

from app.main import app
from app.provider import PROMPT_VERSION, configured
from app.text import clean_text, mask


def expected_pages(case):
    return {int(p) for p in case["pagina"].split("|") if p}


def correct(case, answer, chunks, calls):
    status = case["status"]
    if answer["status"] != status:
        return False
    if status != "respondido":
        return not answer["fontes"] and (status == "sem_evidencia" or calls == 0)
    return (
        calls == 1
        and len(answer["fontes"]) == 1
        and any(
            c.pagina in expected_pages(case)
            and answer["fontes"][0]
            == dict(manual_id=c.manual_id, pagina=c.pagina, trecho_id=c.trecho_id)
            and case["fato"].casefold() in answer["resposta"].casefold()
            and answer["resposta"] in mask(c.text)
            for c in chunks
        )
    )


def evaluate(group):
    with Path(f"tests/cases/{group}.csv").open(encoding="utf8") as f:
        cases = list(csv.DictReader(f, delimiter=";"))
    counts = Counter()
    with TestClient(app) as client:
        ready = client.get("/ready")
        if ready.status_code != 200:
            raise RuntimeError("Verifique o modelo, o índice e a configuração do provedor")
        state = app.state
        provider = state.provider
        print(ready.json()["modelo_versao"], state.index.manual_id)
        print(provider.name, provider.model, PROMPT_VERSION, flush=True)
        print("ID | top 3 | decisão | fonte | chamadas | resultado")
        for case in cases:
            top = []
            if case["pagina"]:
                hits = state.index.search(clean_text(case["texto"]))
                top = [c.pagina for c, _ in hits]
                counts["hit@3"] += bool(expected_pages(case).intersection(top))
            with patch.object(state, "provider", wraps=provider) as spy:
                res = client.post("/chat", json={"texto": case["texto"]})
                calls = spy.call_count
            counts["chamadas"] += calls
            answer = (
                res.json()
                if res.status_code == 200
                else {"status": str(res.status_code), "fontes": []}
            )
            page = [f["pagina"] for f in answer["fontes"]]
            if correct(case, answer, state.index.chunks, calls):
                counts[case["status"]] += 1
                stage = "ok"
            elif res.status_code != 200:
                stage = "serviço"
                counts["erros_servico"] += 1
            elif "encaminhado" in (case["status"], answer["status"]):
                stage = "triagem"
            elif "bloqueado" in (case["status"], answer["status"]):
                stage = "segurança"
            else:
                stage = "geração" if calls else "busca"
            print(case["id"], top, answer["status"], page, calls, stage, sep=" | ", flush=True)
    print(dict(counts))
    return counts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=["dev", "final", "reserva", "reset"])
    parser.add_argument("--provider", choices=["ollama", "gemini"])
    parser.add_argument("--model")
    args = parser.parse_args(argv)
    if bool(args.provider) != bool(args.model):
        parser.error("Use --provider e --model juntos.")
    load_dotenv(".env")
    if args.provider:
        os.environ.update(LLM_PROVIDER=args.provider, LLM_MODEL=args.model)
    if configured() is None:
        parser.error("Confira provedor, modelo e, para o Gemini, GEMINI_API_KEY no .env.")
    result = evaluate(args.group)
    if result["erros_servico"]:
        raise SystemExit("Falha ao consultar o serviço. Verifique o modelo, o acesso e a cota.")


if __name__ == "__main__":
    main()
