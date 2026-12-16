"""Warna, font, dan komponen CustomTkinter bersama untuk antarmuka NETWATCH."""
from __future__ import annotations

import tkinter as tk
import customtkinter as ctk

from .sound import sound

BG, PANEL, CARD = "#0b1220", "#111a2e", "#16213a"
CARD_HOVER, FIELD_BG = "#1f2e4f", "#0d1626"
TEXT, MUTED = "#e6edf7", "#8b9ab8"
ACCENT, ACCENT_HOVER = "#22d3ee", "#67e8f9"
OK, WARN, BAD = "#34d399", "#fbbf24", "#f87171"
DANGER_HOVER, ON_DANGER = "#fca5a5", "#2a0707"
LINE, LINE_SOFT, ON_ACCENT = "#2b3a5c", "#1d2d4a", "#04202a"
DISABLED_BG, DISABLED_BORDER = "#151f36", "#22304d"
TERM_BG = "#070d18"

BTN_RADIUS = 10
CARD_RADIUS = 12
PANEL_RADIUS = 16

FONT = ("Segoe UI", 12)
FONT_B = ("Segoe UI", 12, "bold")
FONT_H = ("Segoe UI", 15, "bold")
FONT_BIG = ("Segoe UI", 18, "bold")
FONT_S = ("Segoe UI", 11)
MONO = ("Consolas", 12)

KIND_COLOR = {"scan": WARN, "brute": BAD, "ddos": ACCENT, "legit": OK}
EVENT_COLOR = {"scan": "#ffd23f", "brute": "#ff3b3b", "ddos": "#ff4fd8", "legit": "#ff4fd8"}
SHORT = {"scan": "Scan", "brute": "Brute", "ddos": "DDoS", "legit": "Warga"}

_VARIANTS = {
    "primary": {
        "fg_color": ACCENT,
        "hover_color": ACCENT_HOVER,
        "text_color": ON_ACCENT,
        "border_width": 0,
        "border_color": ACCENT,
    },
    "ghost": {
        "fg_color": CARD,
        "hover_color": CARD_HOVER,
        "text_color": TEXT,
        "border_width": 1,
        "border_color": LINE,
    },
    "danger": {
        "fg_color": BAD,
        "hover_color": DANGER_HOVER,
        "text_color": ON_DANGER,
        "border_width": 0,
        "border_color": BAD,
    },
    "subtle": {
        "fg_color": "transparent",
        "hover_color": CARD,
        "text_color": MUTED,
        "border_width": 0,
        "border_color": LINE_SOFT,
    },
    "option": {
        "fg_color": CARD,
        "hover_color": CARD_HOVER,
        "text_color": TEXT,
        "border_width": 1,
        "border_color": LINE,
    },
}


def apply_style(_root=None) -> None:
    """Setel mode tampilan gelap CustomTkinter."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")


def maximize_window(window: tk.Tk) -> None:
    """Paksa jendela CustomTkinter langsung maximized setelah mainloop() mengatur titlebar Windows."""
    def _do():
        try:
            window.state("zoomed")
        except tk.TclError:
            pass
    _do()
    window.after(30, _do)
    window.after(120, _do)


def destroy_clean(window: tk.Misc, super_destroy) -> None:
    """Tutup jendela dengan bersih agar mainloop selalu keluar tanpa layar kosong maupun error after."""
    if isinstance(window, tk.Tk):
        try:
            window.withdraw()
        except tk.TclError:
            pass
        try:
            window.quit()
        except tk.TclError:
            pass
        try:
            for aid in window.tk.call("after", "info"):
                try:
                    window.after_cancel(aid)
                except tk.TclError:
                    pass
        except tk.TclError:
            pass
    try:
        super_destroy()
    except tk.TclError:
        if isinstance(window, tk.Tk):
            try:
                window.tk.call("destroy", ".")
            except tk.TclError:
                pass
    finally:
        if isinstance(window, tk.Tk) and getattr(tk, "_default_root", None) is window:
            tk._default_root = None


class SmoothButton(ctk.CTkButton):
    """Tombol CustomTkinter dengan sudut membulat, varian warna konsisten, dan state nonaktif redup."""

    def __init__(
        self,
        parent,
        text: str = "",
        command=None,
        variant: str = "primary",
        corner_radius: int = BTN_RADIUS,
        height: int = 34,
        font=None,
        click_sound: str | None = "click",
        **kw,
    ):
        self._variant = variant if variant in _VARIANTS else "primary"
        spec = _VARIANTS[self._variant]
        self._base_fg = kw.pop("fg_color", spec["fg_color"])
        self._base_hover = kw.pop("hover_color", spec["hover_color"])
        self._base_text = kw.pop("text_color", spec["text_color"])
        self._base_border = kw.pop("border_color", spec["border_color"])
        self._base_border_w = kw.pop("border_width", spec["border_width"])
        state = kw.pop("state", "normal")
        wrapped_cmd = command
        if command is not None and click_sound:
            def _with_sound(_cmd=command, _sfx=click_sound):
                sound.play(_sfx)
                return _cmd()
            wrapped_cmd = _with_sound
        super().__init__(
            parent,
            text=text,
            command=wrapped_cmd,
            corner_radius=corner_radius,
            height=height,
            font=font or (FONT if self._variant == "option" else FONT_B),
            fg_color=self._base_fg,
            hover_color=self._base_hover,
            text_color=self._base_text,
            text_color_disabled=MUTED,
            border_color=self._base_border,
            border_width=self._base_border_w,
            cursor="hand2" if state == "normal" else "",
            state=state,
            **kw,
        )
        if state == "disabled":
            self._apply_disabled_visual(True)

    def _apply_disabled_visual(self, disabled: bool) -> None:
        if disabled:
            super().configure(
                fg_color="transparent" if self._base_fg == "transparent" else DISABLED_BG,
                border_color=DISABLED_BORDER,
                cursor="",
            )
        else:
            super().configure(
                fg_color=self._base_fg,
                border_color=self._base_border,
                cursor="hand2",
            )

    def set_variant(self, variant: str) -> None:
        self._variant = variant if variant in _VARIANTS else "primary"
        spec = _VARIANTS[self._variant]
        self._base_fg = spec["fg_color"]
        self._base_hover = spec["hover_color"]
        self._base_text = spec["text_color"]
        self._base_border = spec["border_color"]
        self._base_border_w = spec["border_width"]
        super().configure(
            fg_color=self._base_fg,
            hover_color=self._base_hover,
            text_color=self._base_text,
            border_color=self._base_border,
            border_width=self._base_border_w,
        )

    def configure(self, require_redraw=False, **kwargs):
        if "state" in kwargs:
            self._apply_disabled_visual(kwargs["state"] == "disabled")
        super().configure(require_redraw=require_redraw, **kwargs)
