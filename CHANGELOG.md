# Changelog

All notable changes to Risk & Investment Studio are documented here.

## [1.1.1]

### Added
- Unified multi-engine application with 11 analytical modules.
- Tkinter desktop GUI with Run, Run all, Load file, Save HTML, Batch folder and Self-test.
- CLI subcommands: `list`, `run`, `batch`, `report`, `validate`, `explain`, `self-test`, `gui`, plus `--version`.
- Self-contained HTML/SVG reports with inline styling and provenance.
- CSV input support, key validation with actionable errors, and batch processing.
- Detailed `USE_CASES.md` guide with ten workflows.
- Hardened CLI error handling so malformed numbers produce a clean exit-2 diagnostic instead of a traceback.

### Changed
- Merged the earlier single-purpose tools into one auditable application framework.

Copyright (c) 2026 S M Nazmuz Sakib <sakibpedia@gmail.com> — MIT License.
