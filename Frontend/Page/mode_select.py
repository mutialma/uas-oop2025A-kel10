"""Layar pemilihan mode utama: DEFEND (30 Hari) atau ATTACK (30 Kota CTF)."""
from __future__ import annotations

import tkinter as tk
import customtkinter as ctk

from Frontend.Layout import theme
from Frontend.Layout.character import CharacterAvatar


class ModeSelectWindow(ctk.CTk):
    """Menu utama setelah login untuk memilih Mode Defend atau Mode Attack (CTF)."""

    def __init__(self, player: str = "Tamu", defend_stars: int = 0, attack_flags: int = 0):
        theme.apply_style()
        super().__init__()
        self.title("NETWATCH · Pilih Mode Permainan")
        self.configure(fg_color=theme.BG)
        self.minsize(820, 540)
        theme.maximize_window(self)
        self.selected_mode: str | None = None
        self.logged_out: bool = False

        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=28, pady=22)

        # Header
        hdr = ctk.CTkFrame(
            wrap, fg_color=theme.PANEL, corner_radius=14, border_width=1, border_color=theme.LINE
        )
        hdr.pack(fill="x", pady=(0, 18))
        left_h = ctk.CTkFrame(hdr, fg_color="transparent")
        left_h.pack(side="left", padx=18, pady=14)
        ctk.CTkLabel(
            left_h, text="NETWATCH · OPERATION BLACKOUT", text_color=theme.ACCENT, font=theme.FONT_BIG, anchor="w"
        ).pack(anchor="w")
        ctk.CTkLabel(
            left_h,
            text=f"Halo, {player}! Pilih peran operasi siber yang ingin dimainkan hari ini.",
            text_color=theme.MUTED,
            font=theme.FONT,
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        theme.SmoothButton(
            hdr,
            text=f"Keluar ({player})",
            command=self._logout,
            variant="ghost",
            width=128,
            height=36,
            corner_radius=10,
        ).pack(side="right", padx=16, pady=14)

        # Dua kartu mode: DEFEND vs ATTACK
        cards = ctk.CTkFrame(wrap, fg_color="transparent")
        cards.pack(fill="both", expand=True)

        # Kartu DEFEND
        def_card = ctk.CTkFrame(
            cards, fg_color=theme.PANEL, corner_radius=16, border_width=2, border_color=theme.ACCENT
        )
        def_card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        CharacterAvatar(def_card, "Sasha", size=78).pack(pady=(26, 10))
        ctk.CTkLabel(def_card, text="MODE DEFEND", text_color=theme.ACCENT, font=theme.FONT_BIG).pack()
        ctk.CTkLabel(
            def_card, text="Blue Team · Kampanye 30 Hari", text_color=theme.OK, font=theme.FONT_B
        ).pack(pady=(2, 10))
        ctk.CTkLabel(
            def_card,
            text="Pertahankan jaringan Kota Arunika dari gelombang serangan MANTIS.\n"
                 "Upgrade Firewall, Rate Limiter, IDS, lancarkan serangan balik,\n"
                 "dan selesaikan 30 misi terminal & kuis harian.",
            text_color=theme.TEXT,
            font=theme.FONT_S,
            justify="center",
            wraplength=340,
        ).pack(padx=20, pady=(0, 14))
        ctk.CTkLabel(
            def_card,
            text=f"Progres Anda: {defend_stars} ★ terkumpul",
            fg_color=theme.CARD,
            text_color=theme.WARN,
            corner_radius=8,
            font=theme.FONT_S,
            padx=12,
            pady=5,
        ).pack(pady=(0, 18))
        theme.SmoothButton(
            def_card,
            text="Masuk Mode Defend",
            command=lambda: self._pick("defend"),
            variant="primary",
            width=220,
            height=42,
            corner_radius=10,
        ).pack(pady=(0, 24))

        # Kartu ATTACK
        atk_card = ctk.CTkFrame(
            cards, fg_color=theme.PANEL, corner_radius=16, border_width=2, border_color=theme.BAD
        )
        atk_card.pack(side="right", fill="both", expand=True, padx=(10, 0))
        CharacterAvatar(atk_card, "MANTIS", size=78).pack(pady=(26, 10))
        ctk.CTkLabel(atk_card, text="MODE ATTACK (CTF)", text_color=theme.BAD, font=theme.FONT_BIG).pack()
        ctk.CTkLabel(
            atk_card, text="Capture The Flag · 30 Kota Target", text_color=theme.WARN, font=theme.FONT_B
        ).pack(pady=(2, 10))
        ctk.CTkLabel(
            atk_card,
            text="Uji keterampilan keamanan ofensif & audit pada 30 kota berbeda!\n"
                 "Materi beragam (Jaringan, Web, Linux, Log, Encoding, Hash, Biner)\n"
                 "dari tingkat Mudah hingga Ahli untuk merebut FLAG{...} tiap kota.",
            text_color=theme.TEXT,
            font=theme.FONT_S,
            justify="center",
            wraplength=340,
        ).pack(padx=20, pady=(0, 14))
        ctk.CTkLabel(
            atk_card,
            text=f"Progres Anda: {attack_flags}/30 Flag direbut",
            fg_color=theme.CARD,
            text_color=theme.OK if attack_flags else theme.MUTED,
            corner_radius=8,
            font=theme.FONT_S,
            padx=12,
            pady=5,
        ).pack(pady=(0, 18))
        theme.SmoothButton(
            atk_card,
            text="Masuk Mode Attack",
            command=lambda: self._pick("attack"),
            variant="danger",
            width=220,
            height=42,
            corner_radius=10,
        ).pack(pady=(0, 24))

        self.protocol("WM_DELETE_WINDOW", self.destroy)

    def _pick(self, mode: str) -> None:
        self.selected_mode = mode
        theme.sound.play("start_day")
        self.after(10, self.destroy)

    def _logout(self) -> None:
        self.logged_out = True
        self.after(10, self.destroy)

    def destroy(self):
        theme.destroy_clean(self, super().destroy)
