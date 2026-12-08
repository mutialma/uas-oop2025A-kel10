"""Misi harian, tantangan opsional, dan catatan MANTIS/keputusan."""
from tkinter import ttk

from Backend.Controller.analytics import LABEL
from Frontend.Layout import theme
from .base import Panel


class MissionPanel(Panel):
    def __init__(self, parent, session):
        super().__init__(parent, session, "Misi Hari Ini")
        self._sig = None

    def refresh(self):
        s = self.session
        lines = [(f"{'✔' if q.check(s) else '○'} {q.text}", f"+{q.reward}", theme.TEXT) for q in s.quests]
        if s.modifier.label:
            lines.append((f"Keputusan: {s.modifier.label}", "", theme.ACCENT))
        if s.adapt:
            lines.append((f"⚠ MANTIS beradaptasi: fokus ke {LABEL[s.adapt.weak]}", "", theme.BAD))
        c = s.challenge
        lines.append((f"{'★' if c.check(s) else '☆'} Tantangan: {c.text}", f"+{c.reward}", theme.TEXT))
        if lines == self._sig:
            return
        self._sig = lines
        self.clear_body()
        for text, tag, col in lines:
            f = ttk.Frame(self.body, style="Card.TFrame")
            f.pack(fill="x", pady=2)
            ttk.Label(f, text=tag, style="Muted.TLabel").pack(side="right")
            l = ttk.Label(f, text=text, style="Card.TLabel", wraplength=270, justify="left")
            l.configure(foreground=col)
            l.pack(side="left", fill="x")
