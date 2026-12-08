"""Toko upgrade pertahanan."""
from tkinter import ttk

from .base import Panel


class ShopPanel(Panel):
    def __init__(self, parent, session, on_buy):
        super().__init__(parent, session, "Upgrade Pertahanan")
        self._on_buy = on_buy
        self._rows = {}
        for d in session.defenses:
            f = ttk.Frame(self.body, style="Card.TFrame")
            f.pack(fill="x", pady=3)
            lbl = ttk.Label(f, style="Card.TLabel", justify="left")
            lbl.pack(side="left")
            btn = ttk.Button(f, width=9, command=lambda k=d.key: self._on_buy(k))
            btn.pack(side="right")
            self._rows[d.key] = (lbl, btn)

    def refresh(self):
        s = self.session
        for d in s.defenses:
            lbl, btn = self._rows[d.key]
            lbl.configure(text=f"{d.name}\n{'●' * d.level}{'○' * (d.max_level - d.level)}")
            cost = d.next_cost
            if cost is None:
                btn.configure(text="Maks", state="disabled")
            else:
                ok = s.treasury.can_afford(cost) and s.phase == "running" or \
                    (s.treasury.can_afford(cost) and s.phase in ("brief",))
                btn.configure(text=f"Beli {cost}", state="normal" if ok else "disabled")
