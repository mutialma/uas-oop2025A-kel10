"""Threat Feed: daftar alert beserta tombol Selidiki dan Blokir."""
import tkinter as tk
from tkinter import ttk

from Backend.Controller.session import INVESTIGATE_COST
from Backend.Controller.analytics import LABEL
from Frontend.Layout import theme
from .base import Panel
from .map_canvas import NAMES


class ThreatFeedPanel(Panel):
    def __init__(self, parent, session, on_block, on_investigate):
        super().__init__(parent, session, "Threat Feed")
        self._on_block, self._on_inv = on_block, on_investigate
        self._sig = None

    def refresh(self):
        s = self.session
        sig = tuple((a.id, a.blocked, a.done, a.investigated) for a in s.alerts) + (s.treasury.balance,)
        if sig == self._sig:
            return
        self._sig = sig
        self.clear_body()
        if not s.alerts:
            ttk.Label(self.body, text="Belum ada alert. Mulai hari untuk memantau trafik.",
                      style="Muted.TLabel", wraplength=300).pack(anchor="w")
            return
        for a in s.alerts:
            self._row(a)

    def _row(self, a):
        s = self.session
        row = tk.Frame(self.body, bg=theme.CARD, padx=8, pady=6)
        row.pack(fill="x", pady=3)
        title = a.alert_title()
        tk.Label(row, text=title, bg=theme.CARD, fg=theme.TEXT, font=theme.FONT_B, anchor="w").pack(fill="x")
        tk.Label(row, text=f"{a.ip} → {NAMES[a.target]} · yakin {a.confidence}%", bg=theme.CARD,
                 fg=theme.MUTED, font=theme.FONT_S, anchor="w").pack(fill="x")
        if a.investigated:
            tk.Label(row, text=f"Bukti: {a.evidence}", bg=theme.CARD, fg=theme.WARN, font=theme.FONT_S,
                     anchor="w", justify="left", wraplength=290).pack(fill="x")
        if a.blocked:
            state = "Salah blok" if not a.hostile else "Diblokir"
        elif a.done:
            state = "Selesai"
        else:
            state = ""
        if state:
            tk.Label(row, text=state, bg=theme.CARD, fg=theme.BAD if a.blocked and not a.hostile else theme.MUTED,
                     font=theme.FONT_S).pack(anchor="e")
            return
        bar = tk.Frame(row, bg=theme.CARD)
        bar.pack(fill="x", pady=(4, 0))
        ttk.Button(bar, text="Blokir", style="Danger.TButton", command=lambda i=a.id: self._on_block(i)).pack(side="right")
        if not a.investigated:
            cost = 0 if s.modifier.free_inv else INVESTIGATE_COST
            ttk.Button(bar, text=f"Selidiki {cost}", style="Ghost.TButton",
                       command=lambda i=a.id: self._on_inv(i)).pack(side="right", padx=4)
