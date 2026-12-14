"""Kelas dasar semua panel: Panel (frame kartu CustomTkinter) dengan kontrak refresh()."""
from __future__ import annotations

import customtkinter as ctk

from Frontend.Layout import theme


class Panel(ctk.CTkFrame):
    """Frame kartu membulat dengan judul. Turunan mengisi `self.body` dan meng-override refresh()."""

    def __init__(self, parent, session, title: str = "", **kw):
        super().__init__(
            parent,
            fg_color=theme.PANEL,
            corner_radius=theme.CARD_RADIUS,
            border_width=1,
            border_color=theme.LINE,
            **kw,
        )
        self._session = session
        if title:
            ctk.CTkLabel(
                self,
                text=title.upper(),
                text_color=theme.ACCENT,
                font=theme.FONT_B,
                anchor="w",
            ).pack(anchor="w", padx=12, pady=(10, 6))
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=12, pady=(0, 10))

    @property
    def session(self):
        return self._session

    def clear_body(self) -> None:
        for w in self.body.winfo_children():
            w.destroy()

    def refresh(self) -> None:  # pragma: no cover - diisi turunan
        raise NotImplementedError
