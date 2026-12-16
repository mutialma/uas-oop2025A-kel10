"""Toko upgrade pertahanan (Mode Defend)."""
import customtkinter as ctk

from Frontend.Layout import theme
from .base import Panel


class ShopPanel(Panel):
    def __init__(self, parent, session, on_buy, _on_attack=None):
        super().__init__(parent, session, "Upgrade Pertahanan")
        self._on_buy = on_buy
        self._sig = None
        self._rows = {}
        for d in session.defenses:
            f = ctk.CTkFrame(
                self.body,
                fg_color=theme.CARD,
                corner_radius=10,
                border_width=1,
                border_color=theme.LINE_SOFT,
            )
            f.pack(fill="x", pady=2)
            lbl = ctk.CTkLabel(f, text="", text_color=theme.TEXT, font=theme.FONT_S, justify="left", anchor="w")
            lbl.pack(side="left", padx=10, pady=5)
            btn = theme.SmoothButton(
                f,
                text="",
                command=lambda k=d.key: self._on_buy(k),
                variant="primary",
                width=92,
                height=28,
                corner_radius=9,
                font=theme.FONT_S,
                click_sound=None,
            )
            btn.pack(side="right", padx=8, pady=5)
            self._rows[d.key] = (lbl, btn)

    def refresh(self):
        s = self.session
        sig = (s.phase, s.treasury.balance, tuple(d.level for d in s.defenses))
        if sig == self._sig:
            return
        self._sig = sig
        for d in s.defenses:
            lbl, btn = self._rows[d.key]
            lbl.configure(text=f"{d.name}\n{'●' * d.level}{'○' * (d.max_level - d.level)}")
            cost = d.next_cost
            if cost is None:
                btn.configure(text="Maks", state="disabled")
            else:
                ok = s.treasury.can_afford(cost) and s.phase in ("running", "brief")
                btn.configure(text=f"Beli {cost}", state="normal" if ok else "disabled")
