"""Peta isometrik Arunika Grid pada Canvas (desain kota cyber-smart-city responsif)."""
from __future__ import annotations

import math
import tkinter as tk

from Frontend.Layout import theme

GP = {"net": (0, 2), "fw": (1, 2), "rt": (3, 2), "portal": (3, 0), "db": (5, 2), "lamp": (3, 4)}
HH = {"net": 38, "fw": 34, "rt": 54, "portal": 50, "db": 46, "lamp": 66}
NAMES = {"net": "Internet", "fw": "Gateway Firewall", "rt": "Router Pusat", "portal": "Portal Warga",
         "db": "DB Kependudukan", "lamp": "Lampu Lalu Lintas"}
PATH = {"portal": [(0, 2), (3, 2), (3, 0)], "db": [(0, 2), (5, 2)], "lamp": [(0, 2), (3, 2), (3, 4)]}
SLOT = {"fw": [(1, 1), (1, 3), (2, 1)], "rl": [(2, 3), (4, 1), (4, 3)], "ids": [(2, 0), (2, 4), (4, 4)]}
TC = {"fw": ("#ffb86c", "#e67e22", "#b3540a"), "rl": ("#7ee8fa", "#1eb8e6", "#1282a8"),
      "ids": ("#dfa8ff", "#9b51e0", "#6e2ea8")}
BODY = {"portal": ("#8cc8ff", "#3b82f6", "#1d4ed8"), "db": ("#c49bff", "#7c3aed", "#5b21b6")}
DEAD = ("#ff9e96", "#dc2626", "#991b1b")
RT = ("#6ee7b7", "#10b981", "#047857")
W, H = 640, 410
CANVAS_BG = "#0a1324"


def X(a, b):
    return 320 + (a - b - 0.5) * 52


def Y(a, b):
    return 92 + (a + b) * 27


def pt(a, b, h=0):
    return (X(a, b), Y(a, b) - h)


def along(path, p):
    segs = [math.hypot(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1]) for i in range(len(path) - 1)]
    m = max(0, min(1, p)) * sum(segs)
    for i, L in enumerate(segs):
        if m <= L or i == len(segs) - 1:
            f = min(1, m / L)
            return (path[i][0] + (path[i + 1][0] - path[i][0]) * f,
                    path[i][1] + (path[i + 1][1] - path[i][1]) * f)
        m -= L


class MapCanvas(tk.Canvas):
    """Peta kota isometrik dengan penskalaan otomatis mengikuti ukuran jendela."""

    def __init__(self, parent, session):
        super().__init__(parent, width=W, height=H, bg=CANVAS_BG, highlightthickness=0)
        self._s = session
        self._prev = {}
        self._flash = 0
        self._scale = 1.0
        self._ox = 0.0
        self._oy = 0.0
        self._resize_job = None
        self.bind("<Configure>", self._on_resize)

    def _on_resize(self, e):
        cw, ch = max(e.width, 200), max(e.height, 160)
        s = min(cw / W, ch / H)
        if abs(s - self._scale) < 0.002 and abs((cw - W * s) / 2 - self._ox) < 1 and abs((ch - H * s) / 2 - self._oy) < 1:
            return
        self._scale = s
        self._ox = (cw - W * s) / 2
        self._oy = (ch - H * s) / 2
        if self._resize_job is not None:
            try:
                self.after_cancel(self._resize_job)
            except tk.TclError:
                pass
        self._resize_job = self.after(25, self._do_resize_refresh)

    def _do_resize_refresh(self):
        self._resize_job = None
        self.refresh()

    def _tr(self, x, y):
        return (self._ox + x * self._scale, self._oy + y * self._scale)

    def _pts(self, pts):
        return [c for p in pts for c in self._tr(p[0], p[1])]

    # --- primitif ---
    def _poly(self, pts, fill, outline="", width=1):
        self.create_polygon(*self._pts(pts), fill=fill, outline=outline, width=width)

    def _oval(self, x0, y0, x1, y1, **kw):
        p0 = self._tr(x0, y0)
        p1 = self._tr(x1, y1)
        self.create_oval(p0[0], p0[1], p1[0], p1[1], **kw)

    def _line(self, x0, y0, x1, y1, **kw):
        p0 = self._tr(x0, y0)
        p1 = self._tr(x1, y1)
        self.create_line(p0[0], p0[1], p1[0], p1[1], **kw)

    def _rect(self, x0, y0, x1, y1, **kw):
        p0 = self._tr(x0, y0)
        p1 = self._tr(x1, y1)
        self.create_rectangle(p0[0], p0[1], p1[0], p1[1], **kw)

    def _round_rect(self, x0, y0, x1, y1, r=6, **kw):
        x0, y0 = self._tr(x0, y0)
        x1, y1 = self._tr(x1, y1)
        r = min(r * self._scale, (x1 - x0) / 2, (y1 - y0) / 2)
        pts = [
            x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r,
            x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1,
            x0, y1, x0, y1 - r, x0, y0 + r, x0, y0,
        ]
        self.create_polygon(*pts, smooth=True, **kw)

    def _shadow(self, a, b, sx=0.38, sy=0.38):
        ox, oy = 0.10, 0.10
        self._poly(
            [pt(a - sx + ox, b - sy + oy), pt(a + sx + ox, b - sy + oy),
             pt(a + sx + ox, b + sy + oy), pt(a - sx + ox, b + sy + oy)],
            fill="#192638",
        )

    def _box(self, a, b, h, c, sx=.34, sy=.34, z=0, outline=""):
        A, B = (a - sx, b - sy), (a + sx, b - sy)
        C, D = (a + sx, b + sy), (a - sx, b + sy)
        self._poly([pt(*D, z), pt(*C, z), pt(*C, z + h), pt(*D, z + h)], c[1], outline=outline)
        self._poly([pt(*C, z), pt(*B, z), pt(*B, z + h), pt(*C, z + h)], c[2], outline=outline)
        self._poly([pt(*A, z + h), pt(*B, z + h), pt(*C, z + h), pt(*D, z + h)], c[0], outline=outline)

    def _wins(self, a, b, h, s=.34, n=3, m=3, z=0, lit="#e0f2fe", dim="#bae6fd"):
        L = lambda u: (a - s + 2 * s * u, b + s)
        R = lambda u: (a + s, b + s - 2 * s * u)
        for i in range(n):
            for j in range(m):
                u0, u1 = (i + .2) / n, (i + .75) / n
                v0, v1 = z + h * (j + .22) / m, z + h * (j + .72) / m
                for f, col in ((L, lit), (R, dim)):
                    self._poly([pt(*f(u0), v0), pt(*f(u1), v0), pt(*f(u1), v1), pt(*f(u0), v1)], col)

    # --- gambar ---
    def refresh(self):
        s = self._s
        self.delete("all")
        self._backdrop()
        lv, hp = s.defenses.levels(), s.network.health_map()
        self._ground()
        items = []
        for a, b in [(0, 0), (1, 0), (5, 0), (0, 4), (1, 4), (5, 4), (4, 0)]:
            items.append((a + b, lambda a=a, b=b: self._tree(a, b)))
        for k, slots in SLOT.items():
            for i, (a, b) in enumerate(slots):
                if i < lv[k]:
                    items.append((a + b, lambda k=k, a=a, b=b: self._turret(a, b, k)))
                else:
                    self._poly(
                        [pt(a - .28, b - .28), pt(a + .28, b - .28), pt(a + .28, b + .28), pt(a - .28, b + .28)],
                        fill="#2d6349", outline="#499b72",
                    )
        if lv["auto"]:
            self._oval(X(1, 2) - 54, Y(1, 2) - 8 - 28, X(1, 2) + 54, Y(1, 2) - 8 + 28,
                       outline="#22d3ee", width=2, dash=(6, 4))
        pal = lambda i: DEAD if hp[i] < 30 else BODY[i]
        lc = "#ff3b3b" if hp["lamp"] < 30 else "#ffc233" if hp["lamp"] < 60 else "#34d399"
        items += [
            (2, lambda: self._draw_internet()),
            (3, lambda: self._draw_firewall()),
            (5, lambda: self._draw_router()),
            (3, lambda: self._draw_portal(pal("portal"))),
            (7, lambda: self._draw_db(pal("db"))),
            (7, lambda: self._draw_lamp(lc)),
        ]
        for _, draw in sorted(items, key=lambda it: it[0]):
            draw()
        self._rings()
        self._enemies()
        self._zap()
        self._counter_beam()
        for nid in GP:
            self._label(nid, hp.get(nid))

    def _backdrop(self):
        # Garis kisi cyber halus di latar langit malam
        for i in range(-2, 14):
            self._line(i * 60, 0, i * 60 - 120, H, fill="#0f1c33", width=1)
        for j in range(1, 9):
            self._line(0, j * 52, W, j * 52, fill="#0f1c33", width=1)

    def _ground(self):
        # Bayangan pulau kota
        self._poly(
            [pt(-.5, 4.5, -22), pt(5.5, 4.5, -22), pt(5.5, -.5, -22), pt(-.5, -.5, -22)],
            fill="#060b16",
        )
        # Fondasi tech-slate + tanah
        self._poly([pt(-.5, 4.5), pt(5.5, 4.5), pt(5.5, 4.5, -9), pt(-.5, 4.5, -9)], "#283852")
        self._poly([pt(5.5, 4.5), pt(5.5, -.5), pt(5.5, -.5, -9), pt(5.5, 4.5, -9)], "#1c283d")
        self._poly([pt(-.5, 4.5, -9), pt(5.5, 4.5, -9), pt(5.5, 4.5, -18), pt(-.5, 4.5, -18)], "#5c432c")
        self._poly([pt(5.5, 4.5, -9), pt(5.5, -.5, -9), pt(5.5, -.5, -18), pt(5.5, 4.5, -18)], "#432f1e")

        for a in range(6):
            for b in range(5):
                road = b == 2 or a == 3
                if road:
                    col = "#2b364a" if (a + b) % 2 else "#323f56"
                    edge = "#3d4d68"
                else:
                    col = "#367b56" if (a + b) % 2 else "#3e8b62"
                    edge = "#479c6f"
                self._poly([pt(a - .5, b - .5), pt(a + .5, b - .5), pt(a + .5, b + .5), pt(a - .5, b + .5)],
                           fill=col, outline=edge)

        # Jalur serat optik menyala di sepanjang jalan utama jaringan
        self._line(*pt(0, 2), *pt(5, 2), fill="#22d3ee", width=2, dash=(6, 5))
        self._line(*pt(3, 0), *pt(3, 4), fill="#22d3ee", width=2, dash=(6, 5))

    def _turret(self, a, b, k):
        self._shadow(a, b, 0.22, 0.22)
        self._box(a, b, 10, TC[k], .20, .20)
        self._box(a, b, 9, TC[k], .09, .09, 10)
        x, y = X(a, b), Y(a, b) - 21
        self._oval(x - 3, y - 3, x + 3, y + 3, fill="#e0f2fe", outline=TC[k][1])

    def _draw_internet(self):
        self._shadow(0, 2, 0.26, 0.44)
        self._box(0, 2, 34, ("#ff8b8b", "#dc3e3e", "#a82424"), .22, .42)
        self._wins(0, 2, 26, .20, 2, 3, z=4, lit="#ffd6d6", dim="#fca5a5")
        self._box(0, 2, 5, ("#fca5a5", "#ef4444", "#b91c1c"), .12, .20, 34)

    def _draw_firewall(self):
        self._shadow(1, 2, 0.20, 0.46)
        self._box(1, 2, 30, TC["fw"], .15, .44)
        self._box(1, 2, 4, ("#fef3c7", "#fbbf24", "#d97706"), .16, .45, 30)

    def _draw_router(self):
        self._shadow(3, 2, 0.34, 0.34)
        self._box(3, 2, 26, RT, .32, .32)
        self._wins(3, 2, 24, .32, 3, 2, z=2, lit="#ccfbf1", dim="#99f6e4")
        self._box(3, 2, 22, RT, .12, .12, 26)
        x, y = X(3, 2), Y(3, 2) - 54
        self._oval(x - 7, y - 7, x + 7, y + 7, fill="#134e4a", outline="#22d3ee", width=1.5)
        self._oval(x - 4, y - 4, x + 4, y + 4, fill="#a7f3d0", outline="")

    def _draw_portal(self, pal):
        self._shadow(3, 0, 0.38, 0.38)
        self._box(3, 0, 44, pal, .34, .34)
        self._wins(3, 0, 42, .34, 3, 4, z=2)
        self._box(3, 0, 8, ("#f8fafc", "#cbd5e1", "#94a3b8"), .20, .20, 44)

    def _draw_db(self, pal):
        self._shadow(5, 2, 0.38, 0.38)
        self._box(5, 2, 22, pal, .34, .34)
        self._wins(5, 2, 20, .34, 4, 2, z=2, lit="#ede9fe", dim="#ddd6fe")
        self._box(5, 2, 18, pal, .26, .26, 22)
        self._wins(5, 2, 16, .26, 3, 2, z=23, lit="#34d399", dim="#22d3ee")

    def _draw_lamp(self, lc):
        self._shadow(3, 4, 0.18, 0.18)
        self._box(3, 4, 48, ("#cbd5e1", "#94a3b8", "#64748b"), .06, .06)
        self._box(3, 4, 16, (lc, "#334155", "#1e293b"), .15, .15, 48)
        x, y = X(3, 4), Y(3, 4) - 58
        self._oval(x - 10, y - 6, x + 10, y + 6, outline=lc, width=1.5)

    def _tree(self, a, b):
        x, y = X(a, b), Y(a, b)
        self._oval(x - 10, y - 4, x + 12, y + 5, fill="#224c36", outline="")
        self._rect(x - 2, y - 13, x + 2, y, fill="#6b4c35", outline="")
        self._oval(x - 12, y - 30, x + 12, y - 8, fill="#1f7a44", outline="")
        self._oval(x - 9, y - 34, x + 9, y - 15, fill="#2fb364", outline="")

    def _rings(self):
        hit = {e.target for e in self._s.active_events if e.hostile and not e.blocked}
        for t in hit:
            x, y = X(*GP[t]), Y(*GP[t])
            w = 3 if self._flash % 2 else 2
            self._oval(x - 40, y - 20, x + 40, y + 20, outline="#ff4d4f", width=w)
        self._flash += 1

    def _enemies(self):
        ec = theme.EVENT_COLOR
        alive = set()
        for e in self._s.active_events:
            alive.add(e.id)
            q1 = along(PATH[e.target], e.progress)
            q0 = self._prev.get(e.id, q1)
            q = ((q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2) if q0 != q1 else q1
            self._prev[e.id] = q1
            col = ec[e.kind] if e.detected else "#cbd5e1"
            x, y = X(*q), Y(*q) - 7
            self._oval(x - 10, y - 10, x + 10, y + 10, outline=col, width=1.5)
            self._oval(x - 6, y - 6, x + 6, y + 6, fill=col, outline="white", width=1.5,
                       stipple="" if e.detected else "gray75")
        for k in list(self._prev):
            if k not in alive:
                del self._prev[k]

    def _zap(self):
        e = self._s.last_block
        if e is None or self._s.phase != "running":
            return
        self._s.last_block = None
        lv = self._s.defenses.levels()
        own = next((k for k in ("fw", "rl", "ids") if lv[k] > 0), None)
        a, b = SLOT[own][lv[own] - 1] if own else (1, 2)
        c, d = along(PATH[e.target], e.progress)
        self._line(X(a, b), Y(a, b) - 20, X(c, d), Y(c, d) - 7, fill="#0891b2", width=5)
        self._line(X(a, b), Y(a, b) - 20, X(c, d), Y(c, d) - 7, fill="#67e8f9", width=2)
        self._oval(X(c, d) - 16, Y(c, d) - 23, X(c, d) + 16, Y(c, d) + 9, outline="#22d3ee", width=3)

    def _counter_beam(self):
        op = getattr(self._s, "last_attack", None)
        if op is None or self._s.phase != "running":
            return
        self._s.last_attack = None
        sx, sy = X(3, 2), Y(3, 2) - 48
        tx, ty = X(0, 2), Y(0, 2) - 22
        self._line(sx, sy, tx, ty, fill="#ef4444", width=6)
        self._line(sx, sy, tx, ty, fill="#fde047", width=2)
        self._oval(tx - 24, ty - 16, tx + 24, ty + 16, outline="#f97316", width=3)
        self._oval(tx - 14, ty - 10, tx + 14, ty + 10, outline="#fde047", width=2)

    def _label(self, nid, hp):
        a, b = GP[nid]
        x, y = X(a, b), Y(a, b) - HH[nid] - 16
        name = NAMES[nid]
        pad_w = max(44, len(name) * 3.4 + 12)
        h_box = 16 if hp is not None else 11
        border = "#22d3ee" if hp is None else ("#34d399" if hp > 60 else "#fbbf24" if hp > 30 else "#f87171")
        self._round_rect(x - pad_w, y - 9, x + pad_w, y + h_box, r=6, fill="#0b1526", outline=border, width=1)
        tx, ty = self._tr(x, y - 1)
        fsize = max(7, min(11, int(8.5 * self._scale)))
        self.create_text(tx, ty, text=name, fill="#f1f5f9", font=("Segoe UI", fsize, "bold"))
        if hp is not None:
            col = "#34d399" if hp > 60 else "#fbbf24" if hp > 30 else "#f87171"
            bw = pad_w - 8
            self._rect(x - bw, y + 7, x + bw, y + 12, fill="#1e293b", outline="")
            if hp > 0:
                self._rect(x - bw, y + 7, x - bw + (2 * bw) * max(0, min(100, hp)) / 100, y + 12, fill=col, outline="")
