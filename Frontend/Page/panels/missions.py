"""Misi harian, tantangan opsional, dan catatan MANTIS/keputusan."""
import customtkinter as ctk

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
            f = ctk.CTkFrame(
                self.body,
                fg_color=theme.CARD,
                corner_radius=9,
                border_width=1,
                border_color=theme.LINE_SOFT,
            )
            f.pack(fill="x", pady=2)
            if tag:
                ctk.CTkLabel(
                    f, text=tag, text_color=theme.ACCENT, font=theme.FONT_S, anchor="e"
                ).pack(side="right", padx=(6, 10), pady=5)
            ctk.CTkLabel(
                f,
                text=text,
                text_color=col,
                font=theme.FONT_S,
                wraplength=255,
                justify="left",
                anchor="w",
            ).pack(side="left", fill="x", expand=True, padx=(10, 4), pady=5)
