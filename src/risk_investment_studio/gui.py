"""Tkinter desktop application for Risk & Investment Studio.

Copyright (c) 2026 S M Nazmuz Sakib <sakibpedia@gmail.com>
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import json
from pathlib import Path
from tkinter import Tk, filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from .analysis import analyze, explain, load_data, modules, render_html, self_test


def build_app(root: Tk) -> dict:
    """Build the UI and return its widgets and actions (usable in tests)."""
    root.title("Risk & Investment Studio — S M Nazmuz Sakib")
    root.geometry("960x720")
    root.configure(bg="#0c1830")

    frame = ttk.Frame(root, padding=12)
    frame.pack(fill="both", expand=True)
    ttk.Label(frame, text="Risk & Investment Studio", font=("Segoe UI", 18, "bold")).pack(anchor="w")
    ttk.Label(frame, text="Offline economic analysis · Copyright (c) 2026 S M Nazmuz Sakib",
              foreground="#8fb3dc").pack(anchor="w", pady=(0, 10))

    row = ttk.Frame(frame)
    row.pack(fill="x", pady=6)
    ttk.Label(row, text="Analysis module:").pack(side="left")
    module = ttk.Combobox(row, values=modules(), state="readonly", width=34)
    module.current(0)
    module.pack(side="left", padx=8)
    status = ttk.Label(row, text="Ready", foreground="#40d6ac")
    status.pack(side="right")

    ttk.Label(frame, text="Input JSON or CSV").pack(anchor="w")
    editor = ScrolledText(frame, height=12, bg="#102244", fg="#f0f7ff", insertbackground="#f0f7ff")
    editor.pack(fill="both", pady=4)
    editor.insert("1.0", "{}")

    ttk.Label(frame, text="Result").pack(anchor="w")
    output = ScrolledText(frame, height=13, bg="#102244", fg="#40d6ac", insertbackground="#f0f7ff")
    output.pack(fill="both", pady=4)

    def run() -> None:
        try:
            data = load_data_from_text()
            report = analyze(module.get(), data)
        except Exception as exc:  # noqa: BLE001 - the GUI must show the error to the user
            status.configure(text="Error", foreground="#ffb74d")
            messagebox.showerror("Analysis failed", str(exc))
            return
        output.delete("1.0", "end")
        output.insert("1.0", json.dumps(report, indent=2))
        status.configure(text="Analysis complete", foreground="#40d6ac")

    def load_data_from_text():
        text = editor.get("1.0", "end").strip()
        if text.startswith("{"):
            return json.loads(text)
        import csv
        import io

        return {key: [row[key] for row in csv.DictReader(io.StringIO(text))]
                for key in (csv.DictReader(io.StringIO(text)).fieldnames or [])}

    def run_all() -> None:
        try:
            data = load_data_from_text()
        except Exception as exc:  # noqa: BLE001 - show errors to the user
            messagebox.showerror("Input error", str(exc))
            return
        reports, failures = [], []
        for name in modules():
            try:
                reports.append(analyze(name, data))
            except Exception:  # noqa: BLE001 - incompatible modules are skipped
                failures.append(name)
        output.delete("1.0", "end")
        output.insert("1.0", json.dumps(reports, indent=2))
        status.configure(text=f"{len(reports)} ran, {len(failures)} skipped", foreground="#8fb3dc")

    def load() -> None:
        path = filedialog.askopenfilename(filetypes=[("Data", "*.json *.csv")])
        if path:
            editor.delete("1.0", "end")
            editor.insert("1.0", Path(path).read_text(encoding="utf-8"))
            status.configure(text=f"loaded {Path(path).name}")

    def save() -> None:
        try:
            data = load_data_from_text()
            report = analyze(module.get(), data)
        except Exception as exc:  # noqa: BLE001 - show errors to the user
            messagebox.showerror("Analysis failed", str(exc))
            return
        path = filedialog.asksaveasfilename(defaultextension=".html", filetypes=[("HTML", "*.html")])
        if path:
            Path(path).write_text(render_html([report]), encoding="utf-8")
            status.configure(text="report saved")
            messagebox.showinfo("Saved", path)

    def batch() -> None:
        directory = filedialog.askdirectory()
        if not directory:
            return
        from .analysis import batch as run_batch

        reports = run_batch(directory)
        output.delete("1.0", "end")
        output.insert("1.0", json.dumps(reports, indent=2))
        status.configure(text=f"batch: {len(reports)} files")

    def diagnose() -> None:
        results = self_test()
        output.delete("1.0", "end")
        output.insert("1.0", "\n".join(f"{s} {n}: {d}" for n, s, d in results))
        status.configure(text=f"{sum(s == 'PASS' for _, s, _ in results)}/{len(results)} passed")

    buttons = ttk.Frame(frame)
    buttons.pack(pady=10)
    for text, action in (("Run analysis", run), ("Run all", run_all), ("Load file", load),
                        ("Save HTML", save), ("Batch folder", batch), ("Self-test", diagnose)):
        ttk.Button(buttons, text=text, command=action).pack(side="left", padx=4)
    ttk.Label(frame, text=explain(modules()[0]), foreground="#8fb3dc", wraplength=900).pack(anchor="w")

    return {"module": module, "editor": editor, "output": output, "status": status,
            "run": run, "run_all": run_all, "save": save, "diagnose": diagnose}


def launch() -> None:
    root = Tk()
    build_app(root)
    root.mainloop()
