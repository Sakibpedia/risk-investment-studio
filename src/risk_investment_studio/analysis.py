"""Orchestration, batch processing and HTML reporting for Risk & Investment Studio.

Copyright (c) 2026 S M Nazmuz Sakib <sakibpedia@gmail.com>
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .engines import ENGINES


def modules() -> list[str]:
    """Return the available analysis module names."""
    return sorted(ENGINES)


def analyze(module: str, data: dict[str, Any]) -> dict[str, Any]:
    """Run one module and return its result plus narrative insight."""
    validate(module, data)
    engine = ENGINES[module]
    result = engine["analyze"](data)
    return {"module": module, "title": engine["title"], "result": result,
            "insight": engine["insight"](result)}


def batch(directory: str | Path, outdir: str | Path | None = None) -> list[dict[str, Any]]:
    """Read a directory of JSON files named <module>.json or <name>.<module>.json."""
    root = Path(directory)
    output = Path(outdir) if outdir else root / "reports"
    output.mkdir(parents=True, exist_ok=True)
    reports = []
    for path in sorted(root.glob("*.json")):
        parts = path.stem.split(".")
        module = parts[-1]
        if module not in ENGINES:
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        report = analyze(module, data)
        report["source"] = path.name
        (output / f"{path.stem}-result.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        (output / f"{path.stem}-report.html").write_text(render_html([report]), encoding="utf-8")
        reports.append(report)
    return reports


def _chart(result: dict[str, Any]) -> str:
    values = [(k, float(v)) for k, v in result.items() if isinstance(v, (int, float)) and not isinstance(v, bool)]
    if not values:
        return "<p>No numeric fields to chart.</p>"
    peak = max(abs(v) for _, v in values) or 1.0
    rows = []
    for i, (key, value) in enumerate(values[:10]):
        width = int(abs(value) / peak * 420)
        colour = "#40d6ac" if i % 2 == 0 else "#ffb74d"
        y = 14 + i * 30
        rows.append(f'<text x="10" y="{y + 12}" fill="#c8dcf5" font-size="12">{key}</text>')
        rows.append(f'<rect x="210" y="{y}" width="{max(width, 1)}" height="16" fill="{colour}" rx="4"/>')
        rows.append(f'<text x="640" y="{y + 12}" fill="#c8dcf5" font-size="12">{value:.4g}</text>')
    return f'<svg width="760" height="{14 + len(values[:10]) * 30}" role="img">' + "".join(rows) + "</svg>"


def render_html(reports: list[dict[str, Any]]) -> str:
    """Build a self-contained HTML report with inline styling and an SVG chart."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    sections = []
    for report in reports:
        result = report["result"]
        rows = "".join(
            f"<tr><th>{key}</th><td>{value}</td></tr>" for key, value in result.items()
        )
        sections.append(
            f"<section><h2>{report['title']} <small>({report['module']})</small></h2>"
            f"<table>{rows}</table><div class='chart'>{_chart(result)}</div>"
            f"<p class='insight'>{report['insight']}</p></section>"
        )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Risk & Investment Studio report</title>
<style>
body{{background:#0c1830;color:#f0f7ff;font-family:Segoe UI,Arial,sans-serif;margin:0;padding:32px}}
header{{border-bottom:2px solid #40d6ac;padding-bottom:16px;margin-bottom:24px}}
h1{{margin:0 0 8px;font-size:30px}} section{{background:#102244;border:1px solid #40d6ac;
border-radius:14px;padding:20px;margin-bottom:20px}} h2{{font-size:20px;margin-top:0}}
table{{width:100%;border-collapse:collapse;margin-bottom:16px}}
th,td{{text-align:left;padding:6px 8px;border-bottom:1px solid #1d355f}} th{{color:#8fb3dc}}
.insight{{color:#40d6ac;font-size:16px}} .chart{{overflow:auto}}
small{{color:#8fb3dc;font-weight:normal}}
</style></head><body><header><h1>Risk & Investment Studio</h1><p>Generated {now} · offline · auditable</p></header>
{''.join(sections)}<footer>Copyright (c) 2026 S M Nazmuz Sakib · sakibpedia@gmail.com · MIT</footer></body></html>"""


def validate(module: str, data: dict[str, Any]) -> bool:
    """Check that a dataset carries every key the module needs."""
    if module not in ENGINES:
        raise ValueError(f"unknown module {module!r}; choose from {', '.join(modules())}")
    missing = [key for key in ENGINES[module]["sample"] if key not in data]
    if missing:
        raise ValueError(f"{module} requires {', '.join(missing)}")
    return True


def load_data(path: str | Path) -> dict[str, Any]:
    """Load JSON, or a CSV whose columns become lists of values."""
    source = Path(path)
    if source.suffix.lower() == ".csv":
        import csv

        with source.open(newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
        return {key: [row[key] for row in rows] for key in rows[0]} if rows else {}
    return json.loads(source.read_text(encoding="utf-8"))


def explain(module: str) -> str:
    """Describe a module, its input keys and its analytical engine."""
    if module not in ENGINES:
        raise ValueError(f"unknown module {module!r}; choose from {', '.join(modules())}")
    engine = ENGINES[module]
    keys = ", ".join(engine["sample"])
    return f"{engine['title']}: {engine['desc']} Required keys: {keys}."


def self_test() -> list[tuple[str, str, str]]:
    """Run every bundled engine against its example and report PASS/FAIL."""
    results = []
    for name, engine in ENGINES.items():
        try:
            analyze(name, engine["sample"])
            results.append((name, "PASS", "example analysed"))
        except Exception as exc:  # noqa: BLE001 - a self-test must report every failure
            results.append((name, "FAIL", str(exc)))
    return results

