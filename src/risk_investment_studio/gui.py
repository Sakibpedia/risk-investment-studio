"""Tkinter desktop application for Risk & Investment Studio.

Copyright (c) 2026 S M Nazmuz Sakib <sakibpedia@gmail.com>
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import json
from pathlib import Path
from tkinter import Tk, filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from .analysis import analyze, modules, render_html


def launch() -> None:
    root = Tk()
    root.title("Risk & Investment Studio — S M Nazmuz Sakib")
    root.geometry("900x680")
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

    ttk.Label(frame, text="Input JSON").pack(anchor="w")
    editor = ScrolledText(frame, height=12, bg="#102244", fg="#f0f7ff", insertbackground="#f0f7ff")
    editor.pack(fill="both", pady=4)
    editor.insert("1.0", "{}")

    ttk.Label(frame, text="Result").pack(anchor="w")
    output = ScrolledText(frame, height=12, bg="#102244", fg="#40d6ac", insertbackground="#f0f7ff")
    output.pack(fill="both", pady=4)

    def run() -> None:
        try:
            data = json.loads(editor.get("1.0", "end"))
            report = analyze(module.get(), data)
        except Exception as exc:  # noqa: BLE001 - the GUI must show the error to the user
            messagebox.showerror("Analysis failed", str(exc))
            return
        output.delete("1.0", "end")
        output.insert("1.0", json.dumps(report, indent=2))

    def load() -> None:
        path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if path:
            editor.delete("1.0", "end")
            editor.insert("1.0", Path(path).read_text(encoding="utf-8"))

    def save() -> None:
        try:
            data = json.loads(editor.get("1.0", "end"))
            report = analyze(module.get(), data)
        except Exception as exc:  # noqa: BLE001 - the GUI must show the error to the user
            messagebox.showerror("Analysis failed", str(exc))
            return
        path = filedialog.asksaveasfilename(defaultextension=".html", filetypes=[("HTML", "*.html")])
        if path:
            Path(path).write_text(render_html([report]), encoding="utf-8")
            messagebox.showinfo("Saved", path)

    buttons = ttk.Frame(frame)
    buttons.pack(pady=10)
    ttk.Button(buttons, text="Run analysis", command=run).pack(side="left", padx=5)
    ttk.Button(buttons, text="Load JSON", command=load).pack(side="left", padx=5)
    ttk.Button(buttons, text="Save HTML report", command=save).pack(side="left", padx=5)
    root.mainloop()
