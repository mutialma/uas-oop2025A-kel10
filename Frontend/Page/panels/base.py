"""Kelas dasar semua panel: Panel (frame bertema) dengan kontrak refresh()."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from Frontend.Layout import theme


class Panel(ttk.Frame):
    """Frame kartu dengan judul. Turunan mengisi `self.body` dan meng-override refresh()."""

    def __init__(self, parent, session, title: str = "", **kw):
        super().__init__(parent, style="Card.TFrame", padding=10, **kw)
        self._session = session
        if title:
            ttk.Label(self, text=title.upper(), style="Head.TLabel").pack(anchor="w", pady=(0, 6))
        self.body = ttk.Frame(self, style="Card.TFrame")
        self.body.pack(fill="both", expand=True)

    @property
    def session(self):
        return self._session

    def clear_body(self) -> None:
        for w in self.body.winfo_children():
            w.destroy()

    def refresh(self) -> None:  # pragma: no cover - diisi turunan
        raise NotImplementedError
