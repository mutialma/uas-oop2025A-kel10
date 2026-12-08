import tkinter as tk

from Frontend.Layout import theme
from Backend.AI.waves import DAY_LENGTH


class TimelineBar(tk.Canvas):
    def __init__(self, parent, session, width=600):
        super().__init__(parent, width=width, height=20, bg=theme.CARD, highlightthickness=0)
        self._s, self._bar_w = session, width

    def refresh(self):
        s = self._s
        self.delete("all")
        self.create_rectangle(0, 0, self._bar_w * s.t / DAY_LENGTH, 20, fill="#1e4a63", outline="")
        show_all = s.defenses.ids.level >= 2
        for w in s.schedule:
            if w.start <= s.t or show_all:
                x = w.start / DAY_LENGTH * self._bar_w
                self.create_rectangle(x - 2, 4, x + 2, 16, fill=theme.KIND_COLOR[w.type], outline="")
        self.create_text(self._bar_w - 4, 10, text=f"{s.t}/{DAY_LENGTH}s", anchor="e", fill=theme.MUTED, font=theme.FONT_S)
