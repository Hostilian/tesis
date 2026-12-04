"""Offline regression for the research citation collector and evidence ledger."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2] / "docs" / "research-convergence"


def test_research_ledger_and_html_agree():
    ledger = json.loads((ROOT / "ledger.json").read_text(encoding="utf-8"))
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    marker = '<script id="seed" type="application/json">'
    assert marker in html
    embedded = html.split(marker, 1)[1].split("</script>", 1)[0]
    assert json.loads(embedded) == ledger
    task_ids = [item["id"] for item in ledger["tasks"]]
    paper_ids = {item["id"] for item in ledger["papers"]}
    assert len(task_ids) == len(set(task_ids)) == 138
    assert len(paper_ids) == 19
    assert len(ledger["datasets"]) == 18
    assert len(ledger["claims"]) == 9
    assert all(
        edge["from"] in paper_ids and edge["to"] in paper_ids
        for edge in ledger["edges"]
    )


def test_citation_collector_offline_fixture():
    spec = importlib.util.spec_from_file_location(
        "research_citations", ROOT / "citations.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.self_test()
