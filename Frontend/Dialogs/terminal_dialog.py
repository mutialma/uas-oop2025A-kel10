"""Misi Terminal interaktif, diakhiri layar Review Materi."""
import customtkinter as ctk

from Frontend.Layout import theme
from Frontend.Layout.character import CharacterBanner
from .base import ModalDialog


class TerminalDialog(ModalDialog):
    def __init__(self, parent, session, term, on_done):
        super().__init__(parent, "Misi Terminal", 720, 620)
        theme.sound.play("terminal")
        self._s, self._term, self._done = session, term, on_done
        self.heading(f"Misi Terminal: {term.mission.title}")
        self._banner = CharacterBanner(
            self.content_parent,
            "Sasha",
            f"Akses darurat terbuka! Jalankan command Linux untuk mengamankan {term.ip}. Ketik 'help' bila perlu panduan.",
            size=54,
        )
        self.widget(self._banner)
        self.para("Ketik command Linux sungguhan untuk menangani insiden. Ketik help untuk bantuan.", muted=True)

        self._out = ctk.CTkTextbox(
            self.content_parent,
            height=240,
            fg_color=theme.TERM_BG,
            text_color=theme.OK,
            font=theme.MONO,
            corner_radius=10,
            border_width=1,
            border_color=theme.LINE,
            wrap="word",
            state="disabled",
        )
        self._out.tag_config("tg", foreground=theme.WARN)
        self._out.tag_config("tc", foreground=theme.TEXT)
        self._out.tag_config("te", foreground=theme.BAD)
        self.widget(self._out)

        row = ctk.CTkFrame(
            self.content_parent,
            fg_color=theme.TERM_BG,
            corner_radius=10,
            border_width=1,
            border_color=theme.LINE,
        )
        ctk.CTkLabel(
            row, text="soc@arunika:~$", text_color=theme.OK, font=theme.MONO
        ).pack(side="left", padx=(12, 6), pady=6)
        self._entry = ctk.CTkEntry(
            row,
            fg_color="transparent",
            border_width=0,
            text_color=theme.TEXT,
            font=theme.MONO,
            height=34,
        )
        self._entry.pack(side="left", fill="x", expand=True, padx=(0, 6), pady=4)
        theme.SmoothButton(
            row,
            text="Jalankan",
            command=self._submit,
            variant="primary",
            width=84,
            height=28,
            corner_radius=8,
            font=theme.FONT_S,
            click_sound=None,
        ).pack(side="right", padx=(0, 8), pady=4)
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
            theme.sound.play("term_err")
            self._say(res.text, "te")
        elif res.kind == "skip":
            self._review()
        elif res.kind == "ok":
            theme.sound.play("term_ok")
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
        theme.sound.play("win" if t.completed else "term_err")
        self.reset()
        self.heading("Review Materi")
        review_quote = (
            f"Kerja bagus! Insiden berhasil ditangani langsung dari terminal (+{bonus} credits)."
            if t.completed
            else "Tidak apa-apa, pelajari command yang tepat di bawah ini agar siap di serangan berikutnya."
        )
        self.widget(CharacterBanner(self.content_parent, "Sasha", review_quote, size=54))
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
