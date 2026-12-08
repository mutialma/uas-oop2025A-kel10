from .base import ModalDialog


class StoryDialog(ModalDialog):
    """Cerita antar-hari. Bila ada keputusan tertunda, pemain wajib memilih dulu."""

    def __init__(self, parent, session, on_pick, on_continue):
        super().__init__(parent, "Cerita", 660, 600)
        self._s, self._pick, self._cont = session, on_pick, on_continue
        self._render()

    def _render(self, reward: str = ""):
        s = self._s
        self.reset()
        beat = s.content.story_for(s.day)
        self.heading(beat.title)
        for who, txt in beat.lines:
            self.card(who, txt)
        self.mantis(beat.mantis)
        dec = s.current_decision()
        if dec and not reward:
            self.subheading("Keputusan")
            self.card(dec.speaker, dec.question)
            for i, o in enumerate(dec.options):
                ok = s.treasury.balance >= -o.credits
                self.option_button(o.text, lambda i=i: self._choose(i), o.effect + ("" if ok else " (credits kurang)"), ok)
        else:
            if reward:
                self.card("", reward)
            self.add_button(f"Lanjut ke Briefing Hari {s.day}", lambda: (self.close(), self._cont()))
        self.lock()

    def _choose(self, i):
        reward = self._pick(i)
        self._render(reward)
