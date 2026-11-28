"""Desktop/CLI entry point for Risk & Investment Studio.

Double-click the executable to open the GUI; pass arguments to use the CLI.
Copyright (c) 2026 S M Nazmuz Sakib <sakibpedia@gmail.com>
SPDX-License-Identifier: MIT
"""

import sys

from risk_investment_studio.cli import main

if __name__ == "__main__":
    if len(sys.argv) > 1:
        raise SystemExit(main(sys.argv[1:]))
    from risk_investment_studio.gui import launch
    launch()
