"""Baris atas: brand, bab, hari, credits, uptime, kepercayaan, skor."""
import customtkinter as ctk

from Backend.Database.data.content_repository import DAYS
from Frontend.Layout import theme


class HudPanel(ctk.CTkFrame):
    def __init__(self, parent, session):
        super().__init__(
            parent,
            fg_color=theme.PANEL,
            corner_radius=theme.CARD_RADIUS,
            border_width=1,
            border_color=theme.LINE,
        )
        self._s = session
        self._sig = None
        brand = ctk.CTkFrame(
            self,
            fg_color=theme.FIELD_BG,
            corner_radius=10,
            border_width=1,
            border_color=theme.LINE,
        )
        brand.pack(side="left", padx=(12, 10), pady=8)
        ctk.CTkLabel(
            brand, text="NETWATCH", text_color=theme.ACCENT, font=("Segoe UI", 15, "bold"), anchor="w"
        ).pack(anchor="w", padx=12, pady=(6, 0))
        ctk.CTkLabel(
            brand, text=f"OPERATION BLACKOUT · {DAYS}D", text_color=theme.MUTED, font=("Segoe UI", 9, "bold"), anchor="w"
        ).pack(anchor="w", padx=12, pady=(0, 6))

        self._chap = self._chip("Bab", 170)
        self._cr = self._chip("Security Credits", 96)
        self._up_title, self._up, self._upb = self._chip("Uptime", 126, bar=True, bar_color=theme.OK)
        self._tr_title, self._tr, self._trb = self._chip("Kepercayaan Publik", 126, bar=True, bar_color=theme.WARN)
        self._sc = self._chip("Security Score", 92)

    def _chip(self, title: str, min_w: int, bar: bool = False, bar_color: str = theme.OK):
        f = ctk.CTkFrame(
            self,
            fg_color=theme.CARD,
            corner_radius=10,
            border_width=1,
            border_color=theme.LINE_SOFT,
        )
        f.pack(side="left", padx=5, pady=8)
        t = ctk.CTkLabel(f, text=title, text_color=theme.MUTED, font=theme.FONT_S, anchor="w")
        t.pack(anchor="w", padx=10, pady=(6, 0))
        v = ctk.CTkLabel(f, text="-", text_color=theme.TEXT, font=theme.FONT_BIG, anchor="w", width=min_w)
        v.pack(anchor="w", padx=10, pady=(0, 4 if bar else 6))
        if bar:
            pb = ctk.CTkProgressBar(
                f,
                width=max(110, min_w),
                height=8,
                corner_radius=5,
                fg_color=theme.FIELD_BG,
                progress_color=bar_color,
            )
            pb.set(1.0)
            pb.pack(anchor="w", padx=10, pady=(0, 7))
            return t, v, pb
        return v

    def refresh(self):
        s = self._s
        up = s.uptime
        tr = round(s.trust)
        sc = s.score
        sig = (s.day, s.chapter.name, s.treasury.balance, up, tr, sc)
        if sig == self._sig:
            return
        self._sig = sig
        self._chap.configure(text=f"{s.chapter.name} · {s.day}/{DAYS}")
        self._cr.configure(text=str(s.treasury.balance))
        self._up.configure(text=f"{up}%")
        self._upb.set(max(0.0, min(1.0, up / 100.0)))
        if up >= 80:
            label, col = "Uptime · aman", theme.OK
        elif up >= 70:
            label, col = "Uptime · waspada", theme.WARN
        else:
            label, col = "Uptime · SLA dilanggar", theme.BAD
        self._up_title.configure(text=label)
        self._upb.configure(progress_color=col)
        self._tr.configure(text=f"{tr}%")
        self._trb.set(max(0.0, min(1.0, s.trust / 100.0)))
        self._sc.configure(text=str(sc))
