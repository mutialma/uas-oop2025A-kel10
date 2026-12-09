"""ModalDialog: jendela modal dengan isi bergulir dan baris tombol."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from Frontend.Layout import theme


class ModalDialog(tk.Toplevel):
    def __init__(self, parent, title: str, width: int = 640, height: int = 600, closable: bool = False):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=theme.PANEL)
        self.transient(parent)
        self.resizable(False, True)
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        self.geometry(f"{width}x{height}+{px + max(0, (pw - width) // 2)}+{py + max(0, (ph - height) // 3)}")
        if closable:
            self.protocol("WM_DELETE_WINDOW", self.close)
        else:
            self.protocol("WM_DELETE_WINDOW", lambda: None)
        self._width = width
        self._text = tk.Text(self, bg=theme.PANEL, fg=theme.TEXT, relief="flat", wrap="word", padx=16, pady=12,
                             font=theme.FONT, cursor="arrow", highlightthickness=0, spacing3=4)
        sb = ttk.Scrollbar(self, command=self._text.yview)
        self._buttons = ttk.Frame(self, style="Card.TFrame", padding=(14, 8))
        self._buttons.pack(side="bottom", fill="x")
        sb.pack(side="right", fill="y")
        self._text.pack(side="left", fill="both", expand=True)
        self._text.configure(yscrollcommand=sb.set)
        t = self._text
        t.tag_configure("h", font=theme.FONT_H, foreground=theme.TEXT, spacing1=4, spacing3=6)
        t.tag_configure("h2", font=theme.FONT_B, foreground=theme.ACCENT, spacing1=12, spacing3=4)
        t.tag_configure("muted", foreground=theme.MUTED)
        t.tag_configure("b", font=theme.FONT_B, foreground=theme.ACCENT)
        t.tag_configure("star", font=("Segoe UI", 26), foreground=theme.WARN, justify="center")
        t.tag_configure("card", background=theme.CARD, lmargin1=8, lmargin2=8, rmargin=8, spacing1=4, spacing3=4)
        t.tag_configure("mantis", background=theme.CARD, foreground=theme.TEXT, lmargin1=8, lmargin2=8,
                        font=("Segoe UI", 10, "italic"))
        t.tag_configure("mantis_h", background=theme.CARD, foreground=theme.BAD, font=theme.FONT_B,
                        lmargin1=8, lmargin2=8)
        t.tag_configure("code", font=theme.MONO, foreground=theme.OK, background=theme.TERM_BG)
        t.tag_configure("good", foreground=theme.OK)
        t.tag_configure("bad", foreground=theme.BAD)
        t.tag_configure("warn", foreground=theme.WARN)
        self.after(10, self._grab)

    def _grab(self):
        try:
            self.grab_set()
            self.focus_set()
        except tk.TclError:
            pass

    # --- builder ---
    def heading(self, text):
        self._text.insert("end", text + "\n", "h")

    def subheading(self, text):
        self._text.insert("end", text + "\n", "h2")

    def para(self, text, muted=False):
        self._text.insert("end", text + "\n", "muted" if muted else ())

    def card(self, label, text, tag=None):
        t = self._text
        t.insert("end", f"{label}: " if label else "", ("card", "b"))
        t.insert("end", text + "\n", ("card",) + ((tag,) if tag else ()))

    def mantis(self, text):
        self._text.insert("end", "Transmisi MANTIS\n", "mantis_h")
        self._text.insert("end", text + "\n", "mantis")

    def row(self, left, right, tag=None):
        t = self._text
        t.insert("end", f"{left}", "card")
        t.insert("end", f"   {right}\n", ("card", "b") + ((tag,) if tag else ()))

    def stars(self, n):
        self._text.insert("end", "★" * n + "☆" * (3 - n) + "\n", "star")

    def widget(self, w):
        self._text.window_create("end", window=w)
        self._text.insert("end", "\n")

    def review_item(self, goal, code, why):
        t = self._text
        t.insert("end", goal + "\n", ("card", "b"))
        t.insert("end", " " + code + " \n", "code")
        t.insert("end", why + "\n", "card")

    def add_button(self, text, command, ghost=False, danger=False):
        style = "Danger.TButton" if danger else "Ghost.TButton" if ghost else "TButton"
        b = ttk.Button(self._buttons, text=text, style=style, command=command)
        b.pack(side="right", padx=4)
        return b

    def lock(self):
        self._text.configure(state="disabled")

    def unlock(self):
        self._text.configure(state="normal")

    def reset(self):
        for w in self._buttons.winfo_children():
            w.destroy()
        self.unlock()
        self._text.delete("1.0", "end")

    def option_button(self, text, command, sub="", enabled=True):
        label = text + (f"\n{sub}" if sub else "")
        b = tk.Button(self._text, text=label, command=command, anchor="w", justify="left", bg=theme.CARD,
                      fg=theme.TEXT, activebackground=theme.LINE, activeforeground=theme.TEXT, relief="flat",
                      font=theme.FONT, padx=10, pady=6, wraplength=self._width - 110,
                      state="normal" if enabled else "disabled", disabledforeground=theme.MUTED)
        self._text.window_create("end", window=b)
        self._text.insert("end", "\n")
        return b

    def close(self):
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()
