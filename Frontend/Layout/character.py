"""Avatar karakter prosedural (Sasha, Pak Darma, MANTIS, Player 1/2) berbasis Canvas."""
from __future__ import annotations

import tkinter as tk
import customtkinter as ctk

from . import theme

PROFILES = {
    "Sasha": {"role": "Lead SOC Analyst", "accent": theme.ACCENT, "bg": "#0b2238", "kind": "sasha"},
    "Pak Darma": {"role": "Kepala Dinas Kota", "accent": theme.WARN, "bg": "#2b2110", "kind": "darma"},
    "MANTIS": {"role": "Ancaman Siber", "accent": theme.BAD, "bg": "#2b1018", "kind": "mantis"},
}


class CharacterAvatar(ctk.CTkFrame):
    """Kartu potret karakter kecil dengan bingkai neon sesuai identitas pembicara."""

    def __init__(self, parent, character: str = "Sasha", size: int = 56):
        prof = PROFILES.get(character, PROFILES["Sasha"])
        super().__init__(
            parent,
            width=size + 6,
            height=size + 6,
            fg_color=prof["bg"],
            corner_radius=12,
            border_width=2,
            border_color=prof["accent"],
        )
        self.pack_propagate(False)
        self._size = size
        self._char = ""
        self._canvas = tk.Canvas(self, width=size, height=size, bg=prof["bg"], highlightthickness=0)
        self._canvas.pack(expand=True)
        self.set_character(character)

    def set_character(self, character: str) -> None:
        if character == self._char:
            return
        self._char = character
        prof = PROFILES.get(character, PROFILES["Sasha"])
        self.configure(fg_color=prof["bg"], border_color=prof["accent"])
        c = self._canvas
        c.configure(bg=prof["bg"])
        c.delete("all")
        s = self._size
        u = s / 64.0
        kind = prof["kind"]

        # Ring latar belakang
        c.create_oval(6 * u, 6 * u, 58 * u, 58 * u, fill="#0e1a2e", outline=prof["accent"], width=max(1, int(1.5 * u)))

        if kind == "sasha":
            # Bahu & hoodie SOC
            c.create_arc(10 * u, 42 * u, 54 * u, 74 * u, start=0, extent=180, fill="#164e63", outline="")
            # Rambut belakang
            c.create_oval(16 * u, 12 * u, 48 * u, 44 * u, fill="#1e293b", outline="")
            # Wajah
            c.create_oval(20 * u, 18 * u, 44 * u, 43 * u, fill="#f3c6a5", outline="")
            # Poni rambut
            c.create_arc(18 * u, 14 * u, 46 * u, 34 * u, start=0, extent=180, fill="#0f172a", outline="")
            # Headset SOC cyan
            c.create_arc(16 * u, 12 * u, 48 * u, 40 * u, start=0, extent=180, style="arc", outline=theme.ACCENT, width=max(2, int(2.5 * u)))
            c.create_rectangle(15 * u, 25 * u, 20 * u, 34 * u, fill=theme.ACCENT, outline="")
            c.create_rectangle(44 * u, 25 * u, 49 * u, 34 * u, fill=theme.ACCENT, outline="")
            # Mata & senyum
            c.create_oval(25 * u, 28 * u, 28.5 * u, 31.5 * u, fill="#0f172a", outline="")
            c.create_oval(35.5 * u, 28 * u, 39 * u, 31.5 * u, fill="#0f172a", outline="")
            c.create_arc(27 * u, 34 * u, 37 * u, 39 * u, start=200, extent=140, style="arc", outline="#7c2d12", width=max(1, int(1.5 * u)))
        elif kind == "darma":
            # Jas & dasi
            c.create_arc(10 * u, 42 * u, 54 * u, 74 * u, start=0, extent=180, fill="#334155", outline="")
            c.create_polygon(29 * u, 44 * u, 35 * u, 44 * u, 32 * u, 56 * u, fill=theme.WARN, outline="")
            # Wajah & rambut rapi
            c.create_oval(20 * u, 18 * u, 44 * u, 43 * u, fill="#e7b690", outline="")
            c.create_arc(19 * u, 14 * u, 45 * u, 31 * u, start=0, extent=180, fill="#475569", outline="")
            # Kacamata
            c.create_rectangle(22 * u, 26 * u, 30 * u, 32 * u, outline="#e2e8f0", width=max(1, int(1.4 * u)))
            c.create_rectangle(34 * u, 26 * u, 42 * u, 32 * u, outline="#e2e8f0", width=max(1, int(1.4 * u)))
            c.create_line(30 * u, 29 * u, 34 * u, 29 * u, fill="#e2e8f0", width=max(1, int(1.4 * u)))
            # Kumis tipis
            c.create_line(27 * u, 36 * u, 37 * u, 36 * u, fill="#475569", width=max(1, int(2 * u)))
        else:
            # MANTIS: tudung gelap & visor merah menyala
            c.create_arc(10 * u, 40 * u, 54 * u, 74 * u, start=0, extent=180, fill="#3f121d", outline="")
            c.create_polygon(32 * u, 10 * u, 14 * u, 46 * u, 50 * u, 46 * u, fill="#1f1018", outline=theme.BAD, width=max(1, int(1.5 * u)))
            c.create_oval(21 * u, 21 * u, 43 * u, 42 * u, fill="#090d16", outline="")
            # Mata visor menyala
            c.create_polygon(24 * u, 28 * u, 30 * u, 30 * u, 25 * u, 32 * u, fill=theme.BAD, outline="")
            c.create_polygon(40 * u, 28 * u, 34 * u, 30 * u, 39 * u, 32 * u, fill=theme.BAD, outline="")
            c.create_line(27 * u, 36 * u, 37 * u, 36 * u, fill="#fca5a5", width=max(1, int(1.3 * u)))


class CharacterBanner(ctk.CTkFrame):
    """Spanduk karakter lengkap (potret + nama/peran + balon dialog) untuk dialog seperti Terminal."""

    def __init__(self, parent, character: str, quote: str, size: int = 56):
        prof = PROFILES.get(character, PROFILES["Sasha"])
        super().__init__(
            parent,
            fg_color=theme.CARD,
            corner_radius=12,
            border_width=1,
            border_color=prof["accent"],
        )
        self._avatar = CharacterAvatar(self, character=character, size=size)
        self._avatar.pack(side="left", padx=(10, 10), pady=8)
        txt_box = ctk.CTkFrame(self, fg_color="transparent")
        txt_box.pack(side="left", fill="both", expand=True, padx=(0, 12), pady=8)
        self._name = ctk.CTkLabel(
            txt_box,
            text=f"{character} · {prof['role']}",
            text_color=prof["accent"],
            font=theme.FONT_B,
            anchor="w",
        )
        self._name.pack(fill="x")
        self._quote = ctk.CTkLabel(
            txt_box,
            text=quote,
            text_color=theme.TEXT,
            font=theme.FONT_S,
            anchor="w",
            justify="left",
            wraplength=520,
        )
        self._quote.pack(fill="x", pady=(2, 0))

    def update_speech(self, character: str, quote: str) -> None:
        prof = PROFILES.get(character, PROFILES["Sasha"])
        self.configure(border_color=prof["accent"])
        self._avatar.set_character(character)
        self._name.configure(text=f"{character} · {prof['role']}", text_color=prof["accent"])
        self._quote.configure(text=quote)
