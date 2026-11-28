"""Tests for Risk & Investment Studio.

Copyright (c) 2026 S M Nazmuz Sakib <sakibpedia@gmail.com>
SPDX-License-Identifier: MIT
"""

from risk_investment_studio.analysis import analyze, batch, modules, render_html
from risk_investment_studio.engines import ENGINES


def test_every_module_has_a_working_example():
    for name, engine in ENGINES.items():
        result = analyze(name, engine["sample"])
        assert result["module"] == name
        assert result["result"]
        assert "AI analyst" in result["insight"]


def test_modules_list_matches_engines():
    assert modules() == sorted(ENGINES)


def test_html_report_contains_results(tmp_path):
    name = modules()[0]
    report = analyze(name, ENGINES[name]["sample"])
    html = render_html([report])
    assert "<html" in html and report["title"] in html
    assert "S M Nazmuz Sakib" in html
    assert "<svg" in html


def test_batch_processes_json_files(tmp_path):
    for name in modules()[:2]:
        (tmp_path / f"case.{name}.json").write_text(
            __import__("json").dumps(ENGINES[name]["sample"]), encoding="utf-8"
        )
    reports = batch(tmp_path, tmp_path / "out")
    assert len(reports) == 2
    assert len(list((tmp_path / "out").glob("*.html"))) == 2
