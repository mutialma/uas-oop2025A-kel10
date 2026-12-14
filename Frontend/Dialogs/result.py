from Backend.Database.data.content_repository import DAYS
from .base import ModalDialog


class FailDialog(ModalDialog):
    def __init__(self, parent, session, on_retry, on_restart, on_levels):
        super().__init__(parent, "Misi Gagal", 700, 640)
        self.configure(fg_color="#2a131c")
        self.heading("Misi Gagal")
        why = "Layanan kota padam total." if session.uptime <= 10 else "Kepercayaan publik habis."
        self.para(f"{why} MANTIS menang kali ini.")
        from .recap import RecapChart
        self.subheading("Rekap Analitik")
        self.widget(RecapChart(self.content_parent, session))
        for line in session.recorder.insights({n.service_id: n.name for n in session.network}):
            self.card("", line)
        self.lock()
        self.add_button(f"Ulangi Hari {session.day}", lambda: (self.close(), on_retry()))
        self.add_button("Mulai dari Awal", lambda: (self.close(), on_restart()), ghost=True)
        self.add_button("Pilih Level", lambda: (self.close(), on_levels()), ghost=True)


class EndingDialog(ModalDialog):
    def __init__(self, parent, session, on_again, on_levels):
        super().__init__(parent, "Tamat", 700, 700)
        s, c = session, session.campaign
        end = s.ending()
        self.heading(f"Tamat: {end.title}")
        self.para(f"Festival Arunika usai. MANTIS gagal mematikan kota dalam {DAYS} hari.", muted=True)
        for d in range(1, DAYS + 1):
            k = c.stars.get(d, 0)
            self.row(f"Hari {d} · {s.content.chapter(d).name}", ("★" * k + "☆" * (3 - k)) if k else "–")
        self.row("Uptime / Kepercayaan / Score", f"{s.uptime}% / {round(s.trust)}% / {s.score}")
        for who, txt in end.lines:
            self.card(who, txt)
        name, line = c.leaning()
        if name:
            self.card(name, line)
        self.mantis(end.mantis)
        self.subheading("Yang Kamu Pelajari (10 Bab)")
        for i, ch in enumerate(s.content.chapters, start=1):
            self.card(f"Bab {i} · {ch.name}", ch.concept)
        self.lock()
        self.add_button("Main Lagi", lambda: (self.close(), on_again()))
        self.add_button("Pilih Level", lambda: (self.close(), on_levels()), ghost=True)


class LevelMenuDialog(ModalDialog):
    def __init__(self, parent, session, best, can_resume, on_level, on_resume):
        super().__init__(parent, "Pilih Level", 600, 600, closable=True)
        self.heading(f"Pilih Level ({DAYS} Hari)")
        self.para("Pilih hari mana pun dari 10 bab kurikulum. Level yang lebih tinggi dimulai dengan credits dan pertahanan awal yang lebih besar.", muted=True)
        if can_resume:
            self.option_button("Lanjutkan Campaign Terakhir", lambda: (self.close(), on_resume()))
        last_bab = -1
        for d in range(1, DAYS + 1):
            bab = session.content.chapter_index(d)
            ch = session.content.chapter(d)
            if bab != last_bab:
                last_bab = bab
                self.subheading(f"Bab {bab + 1} · {ch.name}")
            k = best.get(d, 0)
            stars_txt = f"{'★' * k}{'☆' * (3 - k)}"
            self.option_button(
                f"Hari {d} · {ch.name}    {stars_txt}",
                lambda d=d: (self.close(), on_level(d)),
            )
        self.lock()
        self.add_button("Kembali", self.close, ghost=True)


class HistoryDialog(ModalDialog):
    def __init__(self, parent, session, best: dict, history: list, player: str = "Tamu"):
        super().__init__(parent, "Riwayat Permainan", 660, 620, closable=True)
        self.heading(f"Riwayat Permainan · {player}")
        self.subheading(f"Rekor Terbaik per Hari (1-{DAYS})")
        for d in range(1, DAYS + 1):
            k = best.get(d, 0)
            stars_txt = ("★" * k + "☆" * (3 - k)) if k else "Belum selesai"
            self.row(f"Hari {d} · {session.content.chapter(d).name}", stars_txt, "good" if k else "muted")
        self.subheading("Catatan Sesi Terakhir")
        if not history:
            self.para("Belum ada riwayat permainan. Selesaikan atau mainkan satu hari untuk melihat riwayat.", muted=True)
        else:
            for item in history:
                st = item.get("status", "-")
                k = int(item.get("stars", 0))
                stars_txt = "★" * k + "☆" * (3 - k)
                left = f"[{item.get('time', '-')}] Hari {item.get('day', '?')} · {item.get('chapter', '')}"
                right = f"{st} ({stars_txt}) | Up {item.get('uptime', 0)}% | Trust {item.get('trust', 0)}% | Score {item.get('score', 0)}"
                self.row(left, right, "good" if st == "Selesai" else "bad")
        self.lock()
        self.add_button("Tutup", self.close, ghost=True)
