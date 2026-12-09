"""Misi Terminal interaktif, diakhiri layar Review Materi."""
import tkinter as tk
from tkinter import ttk

from Frontend.Layout import theme
from .base import ModalDialog


class TerminalDialog(ModalDialog):
    def __init__(self, parent, session, term, on_done):
        super().__init__(parent, "Misi Terminal", 700, 560)
        self._s, self._term, self._done = session, term, on_done
        self.heading(f"Misi Terminal: {term.mission.title}")
        self.para("Ketik command Linux sungguhan untuk menangani insiden. Ketik help untuk bantuan.", muted=True)
        self._out = tk.Text(self._text, height=12, width=76, bg=theme.TERM_BG, fg=theme.OK, font=theme.MONO,
                            relief="flat", wrap="word", state="disabled", padx=8, pady=6)
        self._out.tag_configure("tg", foreground=theme.WARN)
        self._out.tag_configure("tc", foreground=theme.TEXT)
        self._out.tag_configure("te", foreground=theme.BAD)
        self.widget(self._out)
        row = tk.Frame(self._text, bg=theme.TERM_BG)
        tk.Label(row, text="soc@arunika:~$", bg=theme.TERM_BG, fg=theme.OK, font=theme.MONO).pack(side="left")
        self._entry = tk.Entry(row, bg=theme.TERM_BG, fg=theme.TEXT, insertbackground=theme.TEXT, font=theme.MONO,
                               relief="flat", width=52)
        self._entry.pack(side="left", padx=6)
        self.widget(row)
        self._entry.bind("<Return>", self._submit)
        self._hint_btn = self.add_button("Hint", self._hint, ghost=True)
        self.add_button("Lewati", self._skip, ghost=True)
        self.lock()
        self._say(term.goal_text(), "tg")
        self.after(60, self._entry.focus_set)

    def _say(self, text, tag=None):
        self._out.configure(state="normal")
        self._out.insert("end", text + "\n", tag or ())
        self._out.see("end")
        self._out.configure(state="disabled")

    def _hint(self):
        self._say(self._term.hint().text, "tg")
        if self._term.hints >= 2:
            self._hint_btn.configure(state="disabled")

    def _skip(self):
        self._term.skip()
        self._review()

    def _submit(self, _e=None):
        raw = self._entry.get().strip()
        self._entry.delete(0, "end")
        if not raw:
            return
        self._say("$ " + raw, "tc")
        res = self._term.submit(raw)
        if res.kind == "wrong":
            self._say(res.text, "te")
        elif res.kind == "skip":
            self._review()
        elif res.kind == "ok":
            self._say(res.text)
            if res.finished:
                self._review()
            else:
                self._say(res.next_goal, "tg")
        elif res.text:
            self._say(res.text, "tg" if res.kind == "hint" else None)
            if self._term.hints >= 2:
                self._hint_btn.configure(state="disabled")

    def _review(self):
        t = self._term
        bonus = self._s.finish_terminal(t)
        self.reset()
        self.heading("Review Materi")
        if t.completed:
            extra = f" (memakai {t.hints} hint)" if t.hints else ""
            self.para(f"Misi selesai! +{bonus} credits{extra}.")
        else:
            self.para("Misi dilewati. Ini jawaban yang tepat:")
        for goal, code, why in t.review():
            self.review_item(goal, code, why)
        self.card("Intinya", t.mission.summary)
        self.lock()
        self.add_button("Lanjutkan Hari", lambda: (self.close(), self._done()))
