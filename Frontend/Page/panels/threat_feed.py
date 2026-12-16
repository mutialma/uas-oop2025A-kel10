"""Threat Feed: daftar alert beserta tombol Selidiki dan Blokir."""
import customtkinter as ctk

from Backend.Controller.session import INVESTIGATE_COST
from Frontend.Layout import theme
from .base import Panel
from .map_canvas import NAMES


class ThreatFeedPanel(Panel):
    def __init__(self, parent, session, on_block, on_investigate):
        super().__init__(parent, session, "Threat Feed")
        self._on_block, self._on_inv = on_block, on_investigate
        self._sig = None
        self._list = ctk.CTkScrollableFrame(
            self.body,
            fg_color="transparent",
            width=310,
            scrollbar_button_color=theme.LINE,
            scrollbar_button_hover_color=theme.ACCENT,
        )
        self._list.pack(fill="both", expand=True)

    def _clear_list(self) -> None:
        for w in self._list.winfo_children():
            w.destroy()

    def refresh(self):
        s = self.session
        sig = tuple((a.id, a.blocked, a.done, a.investigated) for a in s.alerts) + (s.modifier.free_inv,)
        if sig == self._sig:
            return
        self._sig = sig
        self._clear_list()
        if not s.alerts:
            empty = ctk.CTkFrame(
                self._list,
                fg_color=theme.CARD,
                corner_radius=10,
                border_width=1,
                border_color=theme.LINE_SOFT,
            )
            empty.pack(fill="x", padx=(0, 4), pady=4)
            ctk.CTkLabel(
                empty,
                text="Belum ada alert aktif.\nMulai hari untuk memantau trafik jaringan.",
                text_color=theme.MUTED,
                font=theme.FONT_S,
                wraplength=260,
                justify="left",
                anchor="w",
            ).pack(anchor="w", padx=12, pady=10)
            return
        for a in s.alerts:
            self._row(a)

    def _row(self, a):
        s = self.session
        if a.blocked and not a.hostile:
            border = "#6b2839"
        elif a.blocked:
            border = "#1e4d3b"
        elif a.done:
            border = theme.LINE_SOFT
        else:
            border = theme.LINE
        row = ctk.CTkFrame(
            self._list,
            fg_color=theme.CARD,
            corner_radius=10,
            border_width=1,
            border_color=border,
        )
        row.pack(fill="x", pady=3, padx=(0, 4))
        ctk.CTkLabel(
            row, text=a.alert_title(), text_color=theme.TEXT, font=theme.FONT_B, anchor="w"
        ).pack(fill="x", padx=10, pady=(7, 0))
        ctk.CTkLabel(
            row,
            text=f"{a.ip} → {NAMES[a.target]} · yakin {a.confidence}%",
            text_color=theme.MUTED,
            font=theme.FONT_S,
            anchor="w",
        ).pack(fill="x", padx=10)
        if a.investigated:
            ctk.CTkLabel(
                row,
                text=f"Bukti: {a.evidence}",
                text_color=theme.WARN,
                font=theme.FONT_S,
                anchor="w",
                justify="left",
                wraplength=275,
            ).pack(fill="x", padx=10, pady=(2, 0))
        if a.blocked:
            state = "Salah blok" if not a.hostile else "Diblokir"
            state_col = theme.BAD if not a.hostile else theme.OK
        elif a.done:
            state = "Selesai"
            state_col = theme.MUTED
        else:
            state = ""
            state_col = theme.MUTED
        if state:
            ctk.CTkLabel(
                row,
                text=state,
                text_color=state_col,
                font=theme.FONT_S,
            ).pack(anchor="e", padx=10, pady=(2, 7))
            return
        bar = ctk.CTkFrame(row, fg_color="transparent")
        bar.pack(fill="x", padx=10, pady=(5, 8))
        theme.SmoothButton(
            bar,
            text="Blokir",
            command=lambda i=a.id: self._on_block(i),
            variant="danger",
            width=82,
            height=28,
            corner_radius=8,
            font=theme.FONT_S,
            click_sound=None,
        ).pack(side="right")
        if not a.investigated:
            cost = 0 if s.modifier.free_inv else INVESTIGATE_COST
            theme.SmoothButton(
                bar,
                text=f"Selidiki {cost}",
                command=lambda i=a.id: self._on_inv(i),
                variant="ghost",
                width=96,
                height=28,
                corner_radius=8,
                font=theme.FONT_S,
                click_sound=None,
            ).pack(side="right", padx=(0, 6))
