"""Grafik Rekap Analitik: uptime/kepercayaan di atas, garis waktu serangan di bawah."""
import tkinter as tk

from Frontend.Layout import theme
from Frontend.Page.panels.map_canvas import NAMES

DAY_LENGTH = 30


class RecapChart(tk.Canvas):
    def __init__(self, parent, session):
        rec = session.recorder
        n = len(rec.records)
        h = 112 + n * 14 + 26
        super().__init__(parent, width=520, height=h, bg=theme.PANEL, highlightthickness=0)
        self._draw(session, rec, h)

    def _draw(self, s, rec, h):
        X0, X1, Y0 = 96, 510, 112
        xx = lambda t: X0 + (X1 - X0) * min(t, DAY_LENGTH) / DAY_LENGTH
        yy = lambda v: 84 - 72 * v / 100
        muted = {"fill": theme.MUTED, "font": ("Segoe UI", 8)}
        self.create_rectangle(X0, 12, X1, 84, fill=theme.CARD, outline="")
        self.create_line(X0, yy(70), X1, yy(70), fill=theme.BAD, dash=(4, 3))
        self.create_text(X0 - 4, yy(70), text="SLA 70", anchor="e", **muted)
        self.create_text(X0 - 4, 22, text="100%", anchor="e", **muted)
        self.create_text(X0 - 4, 84, text="0%", anchor="e", **muted)
        st = rec.stats
        for series, col, w, dash in ((st.trust_series, theme.WARN, 1.5, (3, 2)), (st.uptime_series, theme.ACCENT, 2.2, ())):
            if len(series) > 1:
                pts = [c for i, v in enumerate(series) for c in (xx(i + 1), yy(v))]
                self.create_line(*pts, fill=col, width=w, dash=dash)
        self.create_text(X0, 4, text="Uptime dan kepercayaan publik sepanjang hari", anchor="w", **muted)
        self.create_text(X0, Y0 - 8, text="Garis waktu serangan", anchor="w", **muted)
        cap = max(s.t, 1)
        for i, r in enumerate(rec.records):
            y = Y0 + i * 14
            end = r.ended_at if r.ended_at is not None else (r.blocked_at if r.blocked_at is not None
                                                             else min(r.start + r.duration, cap))
            w = max(4, xx(end) - xx(r.start))
            self.create_rectangle(X0, y, X1, y + 12, fill=theme.CARD, outline="")
            short = theme.SHORT[r.kind]
            self.create_text(X0 - 4, y + 6, text=f"{short}→{r.target}", anchor="e", **muted)
            self.create_rectangle(xx(r.start), y + 2, xx(r.start) + w, y + 10, fill=theme.KIND_COLOR[r.kind], outline="")
            if r.detected_at is not None:
                cx = xx(r.detected_at)
                self.create_oval(cx - 3, y + 3, cx + 3, y + 9, fill=theme.TEXT, outline=theme.PANEL)
            if r.blocked_at is not None:
                x = xx(r.blocked_at)
                col = theme.BAD if r.legit else theme.TEXT
                self.create_line(x - 3, y + 3, x + 3, y + 9, x, y + 6, x - 3, y + 9, x + 3, y + 3, fill=col, width=2)
        for t in (0, 10, 20, 30):
            self.create_text(xx(t), h - 8, text=f"{t}s", **muted)
