from .base import ModalDialog


class BriefingDialog(ModalDialog):
    def __init__(self, parent, session, on_start, on_levels):
        super().__init__(parent, "Briefing", 660, 640, closable=True)
        c, ch = session.content, session.chapter
        self.heading(f"Hari {session.day}: {ch.name}")
        if session.day == 1:
            self.para("Prolog. Kota Arunika baru meluncurkan Arunika Grid, jaringan yang menghubungkan portal "
                      "warga, data kependudukan, dan lampu lalu lintas. Kamu adalah Lead Defender di SOC kota. "
                      "Kelompok peretas MANTIS berencana mematikan kota dalam 7 hari, tepat saat Festival Arunika.")
        self.para(ch.lesson_intro)
        for label, txt in zip(("Apa ini?", "Cara mengenali", "Cara bertahan"), ch.lesson_points):
            self.card(label, txt)
        self.card("Misi Terminal", "di tengah hari permainan berhenti sebentar dan kamu mengetik command Linux "
                  "sungguhan. Setelah itu ada review materi.")
        self.card("★ Tantangan opsional", f"{session.challenge.text} (+{session.challenge.reward} credits)")
        self.subheading("Misi Hari Ini")
        for q in session.quests:
            self.card("○", f"{q.text}  +{q.reward}")
        self.lock()
        self.add_button("Mulai Misi", lambda: (self.close(), on_start()))
        self.add_button("Pilih Level", lambda: (self.close(), on_levels()), ghost=True)
