import tkinter as tk

from Frontend.Layout import theme
from Backend.AI.waves import DAY_LENGTH

TERMINAL_MARK = 12


class TimelineBar(tk.Canvas):
    def __init__(self, parent, session, width=600):
        super().__init__(parent, width=width, height=24, bg=theme.CARD, highlightthickness=0)
        self._s, self._bar_w = session, width
        self.bind("<Configure>", self._on_resize)

    def _on_resize(self, e):
        if e.width > 40 and e.width != self._bar_w:
            self._bar_w = e.width
            self.refresh()

    def refresh(self):
        s = self._s
        self.delete("all")
        fill_w = self._bar_w * s.t / DAY_LENGTH
        if fill_w > 0:
            self.create_rectangle(0, 2, fill_w, 22, fill="#155e75", outline="")
        tx = TERMINAL_MARK / DAY_LENGTH * self._bar_w
        self.create_line(tx, 2, tx, 22, fill=theme.LINE, dash=(2, 2), width=1)
        show_all = s.defenses.ids.level >= 2
        for w in s.schedule:
            if w.start <= s.t or show_all:
                x = w.start / DAY_LENGTH * self._bar_w
                self.create_rectangle(x - 2, 4, x + 2, 20, fill=theme.KIND_COLOR[w.type], outline="")
        self.create_text(
            self._bar_w - 8, 12, text=f"{s.t}/{DAY_LENGTH}s", anchor="e", fill=theme.TEXT, font=("Segoe UI", 9, "bold")
        )
