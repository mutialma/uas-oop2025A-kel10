"""Baris atas: bab, hari, credits, uptime, kepercayaan, skor."""
import tkinter as tk
from tkinter import ttk

from Frontend.Layout import theme


class HudPanel(ttk.Frame):
    def __init__(self, parent, session):
        super().__init__(parent, style="Card.TFrame", padding=(12, 8))
        self._s = session
        ttk.Label(self, text="NETWATCH · Operation Blackout", style="Head.TLabel",
                  font=theme.FONT_H).pack(side="left", padx=(0, 18))
        self._chap = self._chip("Bab", 16)
        self._cr = self._chip("Security Credits", 6)
        self._up_title, self._up, self._upb = self._chip("Uptime", 6, bar=True)
        self._tr_title, self._tr, self._trb = self._chip("Kepercayaan Publik", 6, bar=True)
        self._sc = self._chip("Security Score", 5)

    def _chip(self, title, width, bar=False):
        f = ttk.Frame(self, style="Card.TFrame")
        f.pack(side="left", padx=10)
        t = ttk.Label(f, text=title, style="Muted.TLabel")
        t.pack(anchor="w")
        v = ttk.Label(f, text="-", style="Card.TLabel", font=theme.FONT_BIG, width=width)
        v.pack(anchor="w")
        if bar:
            pb = ttk.Progressbar(f, maximum=100, length=120, style="Up.Horizontal.TProgressbar")
            pb.pack(anchor="w")
            return t, v, pb
        return v if title != "Bab" else v

    def refresh(self):
        s = self._s
        self._chap.configure(text=f"{s.chapter.name}  ·  Hari {s.day}/7")
        self._cr.configure(text=str(s.treasury.balance))
        up = s.uptime
        self._up.configure(text=f"{up}%")
        self._upb["value"] = up
        if up >= 80:
            label, style = "Uptime · aman", "Up.Horizontal.TProgressbar"
        elif up >= 70:
            label, style = "Uptime · waspada", "Warn.Horizontal.TProgressbar"
        else:
            label, style = "Uptime · SLA dilanggar", "Bad.Horizontal.TProgressbar"
        self._up_title.configure(text=label)
        self._upb.configure(style=style)
        self._tr.configure(text=f"{round(s.trust)}%")
        self._trb["value"] = s.trust
        self._sc.configure(text=str(s.score))
