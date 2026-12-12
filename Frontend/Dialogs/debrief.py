import customtkinter as ctk

from Backend.Controller.analytics import LABEL
from Backend.Controller.session import NEED
from Frontend.Layout import theme
from .base import ModalDialog
from .recap import RecapChart


class DebriefDialog(ModalDialog):
    def __init__(self, parent, session, on_next):
        super().__init__(parent, "Debrief", 700, 720)
        s, r, st = session, session.result, session.stats
        self._s, self._next = s, on_next
        ch = s.chapter
        self.heading("Kota Arunika Selamat!" if r.won_campaign else f"Debrief Hari {s.day}: {ch.name}")
        self.stars(r.stars)
        self.row("Serangan", st.attacks)
        self.row("Diblokir", st.stopped)
        self.row("Lolos / dimitigasi", st.mitigated)
        self.row("Salah blokir", st.false_blocks)
        self.row("Uptime / Kepercayaan", f"{r.uptime}% / {r.trust}%")
        self.row("SLA uptime 70%", f"{'Terpenuhi' if st.min_uptime >= 70 else 'Dilanggar'} (terendah {st.min_uptime}%)")
        self.subheading("Rekap Analitik")
        self.widget(RecapChart(self.content_parent, s))
        self.para("Lingkaran putih: alert terdeteksi. Tanda silang: kamu atau Auto-Block memblokir. "
                  "Garis tebal: uptime. Garis putus-putus: kepercayaan.", muted=True)
        for line in r.insights:
            self.card("", line)
        self.subheading("Hasil Misi")
        for text, ok in r.quests:
            self.card("✔" if ok else "✘", text, "good" if ok else "bad")
        self.card("★" if r.challenge_ok else "☆",
                  f"Tantangan: {r.challenge_text} " + (f"+{r.challenge_reward} credits" if r.challenge_ok else "(belum tercapai)"))
        self.para(f"Bonus misi: +{r.quest_bonus} credits")
        self.card("Sasha", ch.concept)
        if s.adapt:
            a = s.adapt
            self.card("MANTIS beradaptasi", f"karena {LABEL[a.strong]} sudah rapat, {a.shifted} serangan dialihkan ke "
                      f"{LABEL[a.weak]}. Pelajaran: satu lapis pertahanan tidak cukup. Tambahkan {NEED[a.weak]} "
                      "agar tidak ada celah yang bisa dibidik.", "bad")
        elif s.day >= 2 and not ch.sequential:
            self.card("Pertahanan seimbang", "MANTIS tidak menemukan celah untuk dialihkan hari ini.")
        verdict = ("Layanan kota mulus, terima kasih." if r.stars == 3 else
                   "Cukup baik, tapi warga sempat mengeluh." if r.stars == 2 else
                   "Ini tidak bisa terus begini. Perkuat pertahanan kita.")
        self.card("Pak Darma", verdict + ("" if r.won_campaign else f" Anggaran besok: +{r.next_budget} credits."))
        self.subheading("Kuis Cepat")
        self.para(s.quiz.question)
        self._quiz_buttons = [
            self.option_button(o, lambda i=i: self._answer(i), click_sound=None)
            for i, o in enumerate(s.quiz.options)
        ]
        self._fb_slot = ctk.CTkFrame(self.content_parent, fg_color="transparent")
        self._fb_slot.pack(fill="x", pady=(4, 6))
        self.add_button("Lihat Akhir Cerita" if r.won_campaign else f"Lanjut ke Hari {s.day + 1}", on_next)
        self.lock()

    def _answer(self, i):
        if self._s.quiz_answer is not None:
            return
        ok = self._s.answer_quiz(i)
        theme.sound.play("quiz_ok" if ok else "quiz_bad")
        correct_idx = self._s.quiz.answer
        for idx, b in enumerate(self._quiz_buttons):
            b.configure(state="disabled")
            if idx == correct_idx:
                b.configure(border_color="#34d399")
            elif idx == i and not ok:
                b.configure(border_color="#f87171")
        msg = ("Benar! +10 credits. " if ok else "Belum tepat. ") + self._s.quiz.explanation
        self.card("", msg, "good" if ok else "warn", parent=self._fb_slot)
