"""ModalDialog: jendela modal CustomTkinter dengan isi bergulir dan tombol membulat."""
from __future__ import annotations

import textwrap
import tkinter as tk
import customtkinter as ctk

from Frontend.Layout import theme

_TAG_COLORS = {"good": theme.OK, "bad": theme.BAD, "warn": theme.WARN}


class ModalDialog(ctk.CTkToplevel):
    def __init__(self, parent, title: str, width: int = 640, height: int = 600, closable: bool = False):
        super().__init__(parent)
        self.title(title)
        self.configure(fg_color=theme.PANEL)
        self.transient(parent)
        self.resizable(False, True)
        px = parent.winfo_rootx() if parent.winfo_width() > 1 else 0
        py = parent.winfo_rooty() if parent.winfo_height() > 1 else 0
        pw = parent.winfo_width() if parent.winfo_width() > 1 else self.winfo_screenwidth()
        ph = parent.winfo_height() if parent.winfo_height() > 1 else self.winfo_screenheight()
        self.geometry(f"{width}x{height}+{px + max(0, (pw - width) // 2)}+{py + max(0, (ph - height) // 3)}")
        self.protocol("WM_DELETE_WINDOW", self.close if closable else (lambda: None))
        self._width = width
        self._wrap = max(260, width - 96)

        self._buttons = ctk.CTkFrame(
            self,
            fg_color=theme.CARD,
            corner_radius=12,
            border_width=1,
            border_color=theme.LINE_SOFT,
        )
        self._buttons.pack(side="bottom", fill="x", padx=14, pady=(4, 12))

        self._scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=theme.LINE,
            scrollbar_button_hover_color=theme.ACCENT,
        )
        self._scroll.pack(fill="both", expand=True, padx=14, pady=(12, 6))
        self.after(20, self._grab)

    @property
    def content_parent(self):
        return self._scroll

    def _grab(self):
        try:
            self.lift()
            self.grab_set()
            self.focus_set()
        except tk.TclError:
            pass

    # --- builder ---
    def heading(self, text: str):
        ctk.CTkLabel(
            self._scroll,
            text=text,
            text_color=theme.TEXT,
            font=("Segoe UI", 18, "bold"),
            anchor="w",
            justify="left",
            wraplength=self._wrap,
        ).pack(fill="x", padx=4, pady=(2, 8))

    def subheading(self, text: str):
        ctk.CTkLabel(
            self._scroll,
            text=text.upper(),
            text_color=theme.ACCENT,
            font=theme.FONT_B,
            anchor="w",
        ).pack(fill="x", padx=4, pady=(12, 4))

    def para(self, text: str, muted: bool = False):
        ctk.CTkLabel(
            self._scroll,
            text=text,
            text_color=theme.MUTED if muted else theme.TEXT,
            font=theme.FONT_S if muted else theme.FONT,
            anchor="w",
            justify="left",
            wraplength=self._wrap,
        ).pack(fill="x", padx=4, pady=(2, 6))

    def card(self, label: str, text: str, tag: str | None = None, parent=None):
        host = parent or self._scroll
        border = _TAG_COLORS.get(tag, theme.LINE_SOFT)
        box = ctk.CTkFrame(
            host,
            fg_color=theme.CARD,
            corner_radius=10,
            border_width=1,
            border_color=border,
        )
        box.pack(fill="x", padx=2, pady=3)
        col = _TAG_COLORS.get(tag, theme.TEXT)
        if label and len(label) <= 2:
            ctk.CTkLabel(
                box,
                text=f"{label}  {text}",
                text_color=col,
                font=theme.FONT,
                anchor="w",
                justify="left",
                wraplength=self._wrap - 28,
            ).pack(fill="x", padx=12, pady=8)
        elif label:
            ctk.CTkLabel(
                box,
                text=label,
                text_color=_TAG_COLORS.get(tag, theme.ACCENT),
                font=theme.FONT_B,
                anchor="w",
            ).pack(fill="x", padx=12, pady=(8, 1))
            ctk.CTkLabel(
                box,
                text=text,
                text_color=col,
                font=theme.FONT,
                anchor="w",
                justify="left",
                wraplength=self._wrap - 28,
            ).pack(fill="x", padx=12, pady=(0, 8))
        else:
            ctk.CTkLabel(
                box,
                text=text,
                text_color=col,
                font=theme.FONT,
                anchor="w",
                justify="left",
                wraplength=self._wrap - 28,
            ).pack(fill="x", padx=12, pady=8)
        return box

    def mantis(self, text: str):
        box = ctk.CTkFrame(
            self._scroll,
            fg_color="#1a1324",
            corner_radius=10,
            border_width=1,
            border_color="#6b2839",
        )
        box.pack(fill="x", padx=2, pady=5)
        ctk.CTkLabel(
            box,
            text="TRANSMISI MANTIS",
            text_color=theme.BAD,
            font=theme.FONT_B,
            anchor="w",
        ).pack(fill="x", padx=12, pady=(8, 2))
        ctk.CTkLabel(
            box,
            text=text,
            text_color=theme.TEXT,
            font=("Segoe UI", 12, "italic"),
            anchor="w",
            justify="left",
            wraplength=self._wrap - 28,
        ).pack(fill="x", padx=12, pady=(0, 8))

    def row(self, left: str, right: str, tag: str | None = None):
        box = ctk.CTkFrame(
            self._scroll,
            fg_color=theme.CARD,
            corner_radius=9,
            border_width=1,
            border_color=theme.LINE_SOFT,
        )
        box.pack(fill="x", padx=2, pady=2)
        ctk.CTkLabel(
            box, text=str(left), text_color=theme.TEXT, font=theme.FONT, anchor="w"
        ).pack(side="left", padx=12, pady=7)
        ctk.CTkLabel(
            box,
            text=str(right),
            text_color=_TAG_COLORS.get(tag, theme.MUTED if tag == "muted" else theme.ACCENT),
            font=theme.FONT_B,
            anchor="e",
        ).pack(side="right", padx=12, pady=7)

    def stars(self, n: int):
        ctk.CTkLabel(
            self._scroll,
            text="★" * n + "☆" * (3 - n),
            text_color=theme.WARN,
            font=("Segoe UI", 30),
            anchor="center",
        ).pack(fill="x", pady=(2, 8))

    def widget(self, w):
        w.pack(fill="x", padx=2, pady=6)

    def review_item(self, goal: str, code: str, why: str):
        box = ctk.CTkFrame(
            self._scroll,
            fg_color=theme.CARD,
            corner_radius=10,
            border_width=1,
            border_color=theme.LINE_SOFT,
        )
        box.pack(fill="x", padx=2, pady=4)
        ctk.CTkLabel(
            box,
            text=goal,
            text_color=theme.ACCENT,
            font=theme.FONT_B,
            anchor="w",
            justify="left",
            wraplength=self._wrap - 28,
        ).pack(fill="x", padx=12, pady=(8, 4))
        code_pill = ctk.CTkFrame(box, fg_color=theme.TERM_BG, corner_radius=8)
        code_pill.pack(fill="x", padx=12, pady=(0, 4))
        ctk.CTkLabel(
            code_pill,
            text=code,
            text_color=theme.OK,
            font=theme.MONO,
            anchor="w",
            justify="left",
            wraplength=self._wrap - 48,
        ).pack(fill="x", padx=10, pady=6)
        ctk.CTkLabel(
            box,
            text=why,
            text_color=theme.TEXT,
            font=theme.FONT,
            anchor="w",
            justify="left",
            wraplength=self._wrap - 28,
        ).pack(fill="x", padx=12, pady=(0, 8))

    def add_button(self, text: str, command, ghost: bool = False, danger: bool = False):
        variant = "danger" if danger else "ghost" if ghost else "primary"
        b = theme.SmoothButton(
            self._buttons,
            text=text,
            command=command,
            variant=variant,
            height=36,
            corner_radius=10,
        )
        b.pack(side="right", padx=6, pady=8)
        return b

    def lock(self):
        pass

    def unlock(self):
        pass

    def reset(self):
        for w in self._buttons.winfo_children():
            w.destroy()
        for w in self._scroll.winfo_children():
            w.destroy()
        try:
            self._scroll._parent_canvas.yview_moveto(0)
        except (AttributeError, tk.TclError):
            pass

    def option_button(self, text: str, command, sub: str = "", enabled: bool = True, click_sound: str | None = "click"):
        chars = max(42, (self._wrap - 36) // 7)
        wrapped_main = textwrap.fill(text, width=chars)
        label = wrapped_main + (f"\n{textwrap.fill(sub, width=chars)}" if sub else "")
        b = theme.SmoothButton(
            self._scroll,
            text=label,
            command=command,
            variant="option",
            anchor="w",
            height=44,
            corner_radius=10,
            border_spacing=8,
            click_sound=click_sound,
            state="normal" if enabled else "disabled",
        )
        b.pack(fill="x", padx=2, pady=3)
        return b

    def close(self):
        try:
            self.grab_release()
        except tk.TclError:
            pass
        theme.destroy_clean(self, super().destroy)
