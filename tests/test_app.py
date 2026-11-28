"""Tests for Risk & Investment Studio.

Copyright (c) 2026 S M Nazmuz Sakib <sakibpedia@gmail.com>
SPDX-License-Identifier: MIT
"""

import json

import pytest

from risk_investment_studio.analysis import analyze, batch, explain, load_data, modules, render_html, self_test, validate
from risk_investment_studio.cli import main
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
            json.dumps(ENGINES[name]["sample"]), encoding="utf-8"
        )
    reports = batch(tmp_path, tmp_path / "out")
    assert len(reports) == 2
    assert len(list((tmp_path / "out").glob("*.html"))) == 2


def test_validation_reports_missing_keys():
    name = modules()[0]
    with pytest.raises(ValueError, match="requires"):
        validate(name, {})
    assert validate(name, ENGINES[name]["sample"]) is True


def test_self_test_passes_for_every_engine():
    results = self_test()
    assert len(results) == len(ENGINES)
    assert all(status == "PASS" for _, status, _ in results)


def test_csv_loading(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("x,y\n1,3\n2,5\n", encoding="utf-8")
    assert load_data(path) == {"x": ["1", "2"], "y": ["3", "5"]}


def test_cli_self_test_and_validation(tmp_path, capsys):
    assert main(["self-test"]) == 0
    assert "PASS" in capsys.readouterr().out
    name = modules()[0]
    path = tmp_path / "input.json"
    path.write_text(json.dumps(ENGINES[name]["sample"]), encoding="utf-8")
    assert main(["validate", name, str(path)]) == 0
    assert main(["run", name, str(path), "--json"]) == 0
    assert "AI analyst" in capsys.readouterr().out


def test_explain_mentions_required_keys():
    text = explain(modules()[0])
    assert "Required keys" in text


def test_cli_never_dumps_a_traceback(tmp_path, capsys):
    name = modules()[0]
    sample = ENGINES[name]["sample"]
    bad_key = next(iter(sample))
    broken = dict(sample)
    broken[bad_key] = "not-a-number"
    path = tmp_path / "broken.json"
    import json as _json

    path.write_text(_json.dumps(broken), encoding="utf-8")

    assert main(["run", name, str(path)]) == 2
    captured = capsys.readouterr()
    assert "error:" in captured.err
    assert "Traceback" not in captured.err


def test_gui_builds_and_runs_an_analysis():
    tkinter = pytest.importorskip("tkinter")
    from risk_investment_studio.gui import build_app

    root = tkinter.Tk()
    root.withdraw()
    app = build_app(root)
    name = modules()[0]
    app["module"].set(name)
    app["editor"].delete("1.0", "end")
    app["editor"].insert("1.0", json.dumps(ENGINES[name]["sample"]))
    app["run"]()
    assert "AI analyst" in app["output"].get("1.0", "end")
    root.update()
    root.destroy()
