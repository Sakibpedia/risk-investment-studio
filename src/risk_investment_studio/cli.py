"""Command line interface for Risk & Investment Studio.

Copyright (c) 2026 S M Nazmuz Sakib <sakibpedia@gmail.com>
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .analysis import analyze, batch, explain, load_data, modules, render_html, self_test, validate

VERSION = "1.1.1"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="risk-investment-studio", description="Project appraisal, market risk, portfolio optimisation and stress testing in one application.")
    parser.add_argument("--version", action="version", version=f"risk-investment-studio {VERSION}")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("list", help="list analysis modules")
    sub.add_parser("self-test", help="run every engine against its example")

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

    val = sub.add_parser("validate", help="check a dataset for a module")
    val.add_argument("module")
    val.add_argument("input", type=Path)

    expl = sub.add_parser("explain", help="describe a module and its required keys")
    expl.add_argument("module")

    sub.add_parser("gui", help="open the desktop application")
    return parser


def _fail(message: str) -> int:
    print(f"error: {message}", file=sys.stderr)
    return 2


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command in (None, "gui"):
        from .gui import launch
        launch()
        return 0
    try:
        if args.command == "list":
            print("\n".join(modules()))
            return 0
        if args.command == "self-test":
            failures = 0
            for name, status, detail in self_test():
                print(f"{status} {name}: {detail}")
                failures += status == "FAIL"
            return 1 if failures else 0
        if args.command == "explain":
            print(explain(args.module))
            return 0
        if args.command == "validate":
            data = load_data(args.input)
            validate(args.module, data)
            analyze(args.module, data)
            print(f"{args.module}: input is valid and analysed")
            return 0
        if args.command == "run":
            data = load_data(args.input)
            validate(args.module, data)
            report = analyze(args.module, data)
            if args.json:
                print(json.dumps(report, indent=2))
            else:
                print(f"{report['title']} — {report['module']}")
                print(json.dumps(report["result"], indent=2))
                print(report["insight"])
            if args.report:
                args.report.parent.mkdir(parents=True, exist_ok=True)
                args.report.write_text(render_html([report]), encoding="utf-8")
                print(f"report written to {args.report}")
            return 0
        if args.command == "batch":
            reports = batch(args.directory, args.outdir)
            print(f"processed {len(reports)} files")
            return 0
        if args.command == "report":
            data = load_data(args.input)
            validate(args.module, data)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(render_html([analyze(args.module, data)]), encoding="utf-8")
            print(f"report written to {args.output}")
            return 0
    except Exception as exc:  # noqa: BLE001 - a CLI must never dump a traceback
        return _fail(str(exc))
    return _fail(f"unknown command {args.command!r}")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
