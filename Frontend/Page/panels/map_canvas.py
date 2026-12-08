"""Peta isometrik Arunika Grid pada Canvas (porting iso() dari v5)."""
from __future__ import annotations

import math
import tkinter as tk
from tkinter import ttk

from Frontend.Layout import theme

GP = {"net": (0, 2), "fw": (1, 2), "rt": (3, 2), "portal": (3, 0), "db": (5, 2), "lamp": (3, 4)}
HH = {"net": 34, "fw": 30, "rt": 48, "portal": 44, "db": 44, "lamp": 62}
NAMES = {"net": "Internet", "fw": "Gateway Firewall", "rt": "Router Pusat", "portal": "Portal Warga",
         "db": "DB Kependudukan", "lamp": "Lampu Lalu Lintas"}
PATH = {"portal": [(0, 2), (3, 2), (3, 0)], "db": [(0, 2), (5, 2)], "lamp": [(0, 2), (3, 2), (3, 4)]}
SLOT = {"fw": [(1, 1), (1, 3), (2, 1)], "rl": [(2, 3), (4, 1), (4, 3)], "ids": [(2, 0), (2, 4), (4, 4)]}
TC = {"fw": ("#ffc27a", "#f08a24", "#c96a10"), "rl": ("#9be8ff", "#2bb4e6", "#1b8dbb"),
      "ids": ("#e3b8ff", "#a65be8", "#7f3fc0")}
BODY = {"portal": ("#9fd4ff", "#4a9bea", "#2f78c4"), "db": ("#d3b8ff", "#8b5cf6", "#6d3fd1")}
DEAD = ("#ffaaa0", "#d9473d", "#a82a22")
RT = ("#8ff0d2", "#2fc9a0", "#20a37f")
W, H = 600, 380


def X(a, b):
    return 300 + (a - b - .5) * 50


def Y(a, b):
    return 74 + (a + b) * 26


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
    """Menggambar ulang seluruh peta tiap refresh (cukup ringan untuk 800 ms/tick)."""

    def __init__(self, parent, session):
        super().__init__(parent, width=W, height=H, bg="#a9d6f5", highlightthickness=0)
        self._s = session
        self._prev = {}          # posisi sebelumnya per event id (interpolasi gerak)
        self._flash = 0

    # --- primitif ---
    def _poly(self, pts, fill, outline=""):
        flat = [c for p in pts for c in p]
        self.create_polygon(*flat, fill=fill, outline=outline)

    def _box(self, a, b, h, c, sx=.34, sy=.34, z=0):
        A, B = (a - sx, b - sy), (a + sx, b - sy)
        C, D = (a + sx, b + sy), (a - sx, b + sy)
        self._poly([pt(*D, z), pt(*C, z), pt(*C, z + h), pt(*D, z + h)], c[1])
        self._poly([pt(*C, z), pt(*B, z), pt(*B, z + h), pt(*C, z + h)], c[2])
        self._poly([pt(*A, z + h), pt(*B, z + h), pt(*C, z + h), pt(*D, z + h)], c[0])

    def _wins(self, a, b, h, s=.34, n=3, m=3):
        L = lambda u: (a - s + 2 * s * u, b + s)
        R = lambda u: (a + s, b + s - 2 * s * u)
        for i in range(n):
            for j in range(m):
                u0, u1 = (i + .2) / n, (i + .7) / n
                v0, v1 = h * (j + .25) / m, h * (j + .7) / m
                for f, col in ((L, "#f4f9ff"), (R, "#dbe9fb")):
                    self._poly([pt(*f(u0), v0), pt(*f(u1), v0), pt(*f(u1), v1), pt(*f(u0), v1)], col)

    # --- gambar ---
    def refresh(self):
        s = self._s
        self.delete("all")
        lv, hp = s.defenses.levels(), s.network.health_map()
        self._ground()
        items = []
        for a, b in [(0, 0), (1, 0), (5, 0), (0, 4), (1, 4), (5, 4), (4, 0)]:
            items.append((a + b, lambda a=a, b=b: self._tree(a, b)))
        for k, slots in SLOT.items():
            for i, (a, b) in enumerate(slots):
                if i < lv[k]:
                    items.append((a + b, lambda k=k, a=a, b=b: (self._box(a, b, 12, TC[k], .18, .18),
                                                              self._box(a, b, 8, TC[k], .07, .07, 12))))
                else:
                    self._poly([pt(a - .3, b - .3), pt(a + .3, b - .3), pt(a + .3, b + .3), pt(a - .3, b + .3)],
                               "#b9e5a8")
        if lv["auto"]:
            self.create_oval(X(1, 2) - 50, Y(1, 2) - 8 - 26, X(1, 2) + 50, Y(1, 2) - 8 + 26,
                             outline="#22d3ee", width=2, dash=(6, 4))
        pal = lambda i: DEAD if hp[i] < 30 else BODY[i]
        lc = "#ff3b3b" if hp["lamp"] < 30 else "#ffc233" if hp["lamp"] < 60 else "#3ddc84"
        items += [
            (2, lambda: self._box(0, 2, 34, ("#ff9a9a", "#d94a4a", "#b83838"), .2, .42)),
            (3, lambda: self._box(1, 2, 30, TC["fw"], .14, .44)),
            (5, lambda: (self._box(3, 2, 26, RT, .3, .3), self._box(3, 2, 22, RT, .1, .1, 26),
                         self.create_oval(X(3, 2) - 4, Y(3, 2) - 56, X(3, 2) + 4, Y(3, 2) - 48, fill="white", outline=""))),
            (3, lambda: (self._box(3, 0, 44, pal("portal")), self._wins(3, 0, 44, .34, 3, 4),
                         self._box(3, 0, 8, ("#fff", "#e8f1ff", "#cfe0ff"), .2, .2, 44))),
            (7, lambda: (self._box(5, 2, 22, pal("db")), self._wins(5, 2, 22, .34, 4, 2),
                         self._box(5, 2, 18, pal("db"), .26, .26, 22))),
            (7, lambda: (self._box(3, 4, 48, ("#c0c6d0", "#9aa2b0", "#7c8493"), .06, .06),
                         self._box(3, 4, 16, (lc, "#39414f", "#2b323d"), .14, .14, 48))),
        ]
        for _, draw in sorted(items, key=lambda it: it[0]):
            draw()
        self._rings()
        self._enemies()
        self._zap()
        for nid in GP:
            self._label(nid, hp.get(nid))

    def _ground(self):
        self._poly([pt(-.5, 4.5), pt(5.5, 4.5), pt(5.5, 4.5, -14), pt(-.5, 4.5, -14)], "#7a5a3c")
        self._poly([pt(5.5, 4.5), pt(5.5, -.5), pt(5.5, -.5, -14), pt(5.5, 4.5, -14)], "#5e4329")
        for a in range(6):
            for b in range(5):
                road = b == 2 or a == 3
                col = (("#8d97a8" if (a + b) % 2 else "#9aa4b4") if road
                       else ("#7ccf6b" if (a + b) % 2 else "#8fdc7a"))
                self._poly([pt(a - .5, b - .5), pt(a + .5, b - .5), pt(a + .5, b + .5), pt(a - .5, b + .5)], col)

    def _tree(self, a, b):
        x, y = X(a, b), Y(a, b)
        self.create_rectangle(x - 2, y - 12, x + 2, y, fill="#7a5a3c", outline="")
        self.create_oval(x - 11, y - 31, x + 11, y - 9, fill="#2f9e4f", outline="")

    def _rings(self):
        hit = {e.target for e in self._s.active_events if e.hostile and not e.blocked}
        for t in hit:
            x, y = X(*GP[t]), Y(*GP[t])
            w = 3 if self._flash % 2 else 2
            self.create_oval(x - 38, y - 19, x + 38, y + 19, outline="#ff3b3b", width=w)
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
            col = ec[e.kind] if e.detected else "#c3cad6"
            x, y = X(*q), Y(*q) - 7
            self.create_oval(x - 7, y - 7, x + 7, y + 7, fill=col, outline="white", width=2,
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
        self.create_line(X(a, b), Y(a, b) - 20, X(c, d), Y(c, d) - 7, fill="#22d3ee", width=3)
        self.create_oval(X(c, d) - 16, Y(c, d) - 23, X(c, d) + 16, Y(c, d) + 9, outline="#22d3ee", width=3)

    def _label(self, nid, hp):
        a, b = GP[nid]
        x, y = X(a, b), Y(a, b) - HH[nid] - 10
        self.create_text(x, y, text=NAMES[nid], fill="#0b2a4a", font=("Segoe UI", 9, "bold"))
        if hp is not None:
            col = "#3ddc84" if hp > 60 else "#ffc233" if hp > 30 else "#ff3b3b"
            self.create_rectangle(x - 27, y + 6, x + 27, y + 12, fill="#10243d", outline="")
            self.create_rectangle(x - 27, y + 6, x - 27 + .54 * hp, y + 12, fill=col, outline="")
