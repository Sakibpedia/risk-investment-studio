"""Command line interface for Risk & Investment Studio.

Copyright (c) 2026 S M Nazmuz Sakib <sakibpedia@gmail.com>
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .analysis import analyze, batch, modules, render_html


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="risk-investment-studio", description="Project appraisal, market risk, portfolio optimisation and stress testing in one application.")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("list", help="list analysis modules")

    run = sub.add_parser("run", help="run one analysis module")
    run.add_argument("module")
    run.add_argument("input", type=Path)
    run.add_argument("--json", action="store_true")
    run.add_argument("--report", type=Path, help="write an HTML report")

    bat = sub.add_parser("batch", help="run every JSON file in a directory")
    bat.add_argument("directory", type=Path)
    bat.add_argument("--outdir", type=Path)

    rep = sub.add_parser("report", help="write one HTML report")
    rep.add_argument("module")
    rep.add_argument("input", type=Path)
    rep.add_argument("output", type=Path)

    sub.add_parser("gui", help="open the desktop application")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command in (None, "gui"):
        from .gui import launch
        launch()
        return 0
    if args.command == "list":
        print("\n".join(modules()))
        return 0
    if args.command == "run":
        data = json.loads(args.input.read_text(encoding="utf-8"))
        report = analyze(args.module, data)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(f"{report['title']} — {report['module']}")
            print(json.dumps(report["result"], indent=2))
            print(report["insight"])
        if args.report:
            args.report.write_text(render_html([report]), encoding="utf-8")
            print(f"report written to {args.report}")
        return 0
    if args.command == "batch":
        reports = batch(args.directory, args.outdir)
        print(f"processed {len(reports)} files")
        return 0
    if args.command == "report":
        data = json.loads(args.input.read_text(encoding="utf-8"))
        args.output.write_text(render_html([analyze(args.module, data)]), encoding="utf-8")
        print(f"report written to {args.output}")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
