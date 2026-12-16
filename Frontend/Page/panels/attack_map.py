"""Peta kota isometrik 3D untuk Mode Attack (Capture The Flag), bergaya sama dengan Arunika Grid."""
from __future__ import annotations

import tkinter as tk

from Backend.Controller.attack_mode import AttackCitySession
from Frontend.Layout import theme

W, H = 640, 390
CANVAS_BG = "#0a1324"

NODES = {
    "attacker": (0, 2),
    "gw": (1, 2),
    "router": (3, 2),
    "web": (3, 0),
    "files": (3, 4),
    "vault": (5, 2),
}
NODE_H = {"attacker": 38, "gw": 34, "router": 52, "web": 48, "files": 58, "vault": 46}
NODE_LABELS = {
    "attacker": "Terminal Anda",
    "gw": "Gateway Target",
    "router": "Router Inti",
    "web": "Web Portal",
    "files": "Server Berkas",
    "vault": "FLAG Vault",
}


def X(a, b):
    return 320 + (a - b - 0.5) * 52


def Y(a, b):
    return 86 + (a + b) * 26


def pt(a, b, h=0):
    return (X(a, b), Y(a, b) - h)


class AttackMapCanvas(tk.Canvas):
    """Peta isometrik kota target yang bereaksi terhadap progres Web, File, Terminal, dan Flag."""

    def __init__(self, parent, session: AttackCitySession):
        super().__init__(parent, width=W, height=H, bg=CANVAS_BG, highlightthickness=0)
        self._s = session
        self._scale = 1.0
        self._ox = 0.0
        self._oy = 0.0
        self._resize_job = None
        self.bind("<Configure>", self._on_resize)

    def set_session(self, session: AttackCitySession) -> None:
        self._s = session
        self.refresh()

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

    def _poly(self, pts, fill, outline="", width=1):
        self.create_polygon(*self._pts(pts), fill=fill, outline=outline, width=width)

    def _oval(self, x0, y0, x1, y1, **kw):
        p0, p1 = self._tr(x0, y0), self._tr(x1, y1)
        self.create_oval(p0[0], p0[1], p1[0], p1[1], **kw)

    def _line(self, x0, y0, x1, y1, **kw):
        p0, p1 = self._tr(x0, y0), self._tr(x1, y1)
        self.create_line(p0[0], p0[1], p1[0], p1[1], **kw)

    def _rect(self, x0, y0, x1, y1, **kw):
        p0, p1 = self._tr(x0, y0), self._tr(x1, y1)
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

    def _shadow(self, a, b, sx=0.36, sy=0.36):
        self._poly(
            [pt(a - sx + 0.1, b - sy + 0.1), pt(a + sx + 0.1, b - sy + 0.1),
             pt(a + sx + 0.1, b + sy + 0.1), pt(a - sx + 0.1, b + sy + 0.1)],
            fill="#192638",
        )

    def _box(self, a, b, h, c, sx=0.34, sy=0.34, z=0):
        A, B = (a - sx, b - sy), (a + sx, b - sy)
        C, D = (a + sx, b + sy), (a - sx, b + sy)
        self._poly([pt(*D, z), pt(*C, z), pt(*C, z + h), pt(*D, z + h)], c[1])
        self._poly([pt(*C, z), pt(*B, z), pt(*B, z + h), pt(*C, z + h)], c[2])
        self._poly([pt(*A, z + h), pt(*B, z + h), pt(*C, z + h), pt(*D, z + h)], c[0])

    def _wins(self, a, b, h, s=0.34, n=3, m=3, z=0, lit="#e0f2fe", dim="#bae6fd"):
        L = lambda u: (a - s + 2 * s * u, b + s)
        R = lambda u: (a + s, b + s - 2 * s * u)
        for i in range(n):
            for j in range(m):
                u0, u1 = (i + 0.2) / n, (i + 0.75) / n
                v0, v1 = z + h * (j + 0.22) / m, z + h * (j + 0.72) / m
                for f, col in ((L, lit), (R, dim)):
                    self._poly([pt(*f(u0), v0), pt(*f(u1), v0), pt(*f(u1), v1), pt(*f(u0), v1)], col)

    def refresh(self):
        s = self._s
        self.delete("all")
        self._backdrop()
        self._ground()

        prog = s.breach_progress
        captured = s.captured
        web_hit = bool(s.web_visited) or captured
        file_hit = bool(s.files_opened) or bool(getattr(s, "photo_scanned", None)) or captured

        items = []
        for a, b in [(0, 0), (1, 0), (5, 0), (0, 4), (1, 4), (5, 4), (4, 0)]:
            items.append((a + b, lambda a=a, b=b: self._tree(a, b)))

        # Dekorasi turret pertahanan kota target
        for a, b in [(1, 1), (1, 3), (4, 1), (4, 3)]:
            col = ("#6ee7b7", "#10b981", "#047857") if captured else ("#ffb86c", "#e67e22", "#b3540a")
            items.append((a + b, lambda a=a, b=b, col=col: (self._shadow(a, b, 0.2, 0.2), self._box(a, b, 10, col, 0.18, 0.18), self._box(a, b, 7, col, 0.08, 0.08, 10))))

        items += [
            (2, self._draw_attacker),
            (3, lambda: self._draw_gateway(prog >= 0.35 or captured)),
            (5, lambda: self._draw_router(prog >= 0.5 or captured)),
            (3, lambda: self._draw_web(web_hit)),
            (7, lambda: self._draw_files(file_hit)),
            (7, lambda: self._draw_vault(captured, s.flag_revealed)),
        ]
        for _, draw in sorted(items, key=lambda it: it[0]):
            draw()

        self._draw_beam()

        # HP tiap node kota target: 100% (penuh) sebelum diserang, berkurang saat diserang/ditembus
        step_ratio = s.step_idx / max(1, s.total_steps)
        if captured:
            node_hp = {"attacker": None, "gw": 0, "router": 0, "web": 0, "files": 0, "vault": 0}
        else:
            gw_hp = max(0, int(100 - step_ratio * 85 - (15 if web_hit or file_hit else 0)))
            rt_hp = max(0, int(100 - step_ratio * 90))
            web_hp = 45 if web_hit else 100
            file_hp = 45 if file_hit else 100
            vault_hp = 20 if s.flag_revealed else max(35, int(100 - step_ratio * 70))
            node_hp = {
                "attacker": None,
                "gw": gw_hp,
                "router": rt_hp,
                "web": web_hp,
                "files": file_hp,
                "vault": vault_hp,
            }
        for nid in NODES:
            self._label(nid, node_hp[nid], captured)

    def _backdrop(self):
        for i in range(-2, 14):
            self._line(i * 60, 0, i * 60 - 120, H, fill="#0f1c33", width=1)
        for j in range(1, 9):
            self._line(0, j * 50, W, j * 50, fill="#0f1c33", width=1)

    def _ground(self):
        self._poly([pt(-0.5, 4.5, -22), pt(5.5, 4.5, -22), pt(5.5, -0.5, -22), pt(-0.5, -0.5, -22)], fill="#060b16")
        self._poly([pt(-0.5, 4.5), pt(5.5, 4.5), pt(5.5, 4.5, -9), pt(-0.5, 4.5, -9)], "#283852")
        self._poly([pt(5.5, 4.5), pt(5.5, -0.5), pt(5.5, -0.5, -9), pt(5.5, 4.5, -9)], "#1c283d")
        self._poly([pt(-0.5, 4.5, -9), pt(5.5, 4.5, -9), pt(5.5, 4.5, -18), pt(-0.5, 4.5, -18)], "#5c432c")
        self._poly([pt(5.5, 4.5, -9), pt(5.5, -0.5, -9), pt(5.5, -0.5, -18), pt(5.5, 4.5, -18)], "#432f1e")

        for a in range(6):
            for b in range(5):
                road = b == 2 or a == 3
                if road:
                    col = "#2b364a" if (a + b) % 2 else "#323f56"
                    edge = "#3d4d68"
                else:
                    col = "#367b56" if (a + b) % 2 else "#3e8b62"
                    edge = "#479c6f"
                self._poly([pt(a - 0.5, b - 0.5), pt(a + 0.5, b - 0.5), pt(a + 0.5, b + 0.5), pt(a - 0.5, b + 0.5)],
                           fill=col, outline=edge)

        line_col = theme.OK if self._s.captured else "#f87171"
        self._line(*pt(0, 2), *pt(5, 2), fill=line_col, width=2, dash=(6, 5))
        self._line(*pt(3, 0), *pt(3, 4), fill="#22d3ee", width=2, dash=(6, 5))

    def _tree(self, a, b):
        x, y = X(a, b), Y(a, b)
        self._oval(x - 10, y - 4, x + 12, y + 5, fill="#224c36", outline="")
        self._rect(x - 2, y - 13, x + 2, y, fill="#6b4c35", outline="")
        self._oval(x - 12, y - 30, x + 12, y - 8, fill="#1f7a44", outline="")
        self._oval(x - 9, y - 34, x + 9, y - 15, fill="#2fb364", outline="")

    def _draw_attacker(self):
        self._shadow(0, 2, 0.26, 0.44)
        self._box(0, 2, 34, ("#ff8b8b", "#dc3e3e", "#a82424"), 0.22, 0.42)
        self._wins(0, 2, 26, 0.20, 2, 3, z=4, lit="#ffd6d6", dim="#fca5a5")
        self._box(0, 2, 5, ("#fca5a5", "#ef4444", "#b91c1c"), 0.12, 0.20, 34)

    def _draw_gateway(self, breached: bool):
        pal = ("#7ee8fa", "#22d3ee", "#0e7490") if breached else ("#ffb86c", "#e67e22", "#b3540a")
        self._shadow(1, 2, 0.20, 0.46)
        self._box(1, 2, 30, pal, 0.15, 0.44)
        self._box(1, 2, 4, ("#e0f2fe", "#38bdf8", "#0284c7") if breached else ("#fef3c7", "#fbbf24", "#d97706"), 0.16, 0.45, 30)

    def _draw_router(self, breached: bool):
        pal = ("#6ee7b7", "#10b981", "#047857")
        self._shadow(3, 2, 0.34, 0.34)
        self._box(3, 2, 26, pal, 0.32, 0.32)
        self._wins(3, 2, 24, 0.32, 3, 2, z=2, lit="#ccfbf1", dim="#99f6e4")
        self._box(3, 2, 22, pal, 0.12, 0.12, 26)
        x, y = X(3, 2), Y(3, 2) - 54
        ring = theme.OK if breached else theme.ACCENT
        self._oval(x - 7, y - 7, x + 7, y + 7, fill="#134e4a", outline=ring, width=1.5)
        self._oval(x - 4, y - 4, x + 4, y + 4, fill="#a7f3d0", outline="")

    def _draw_web(self, inspected: bool):
        pal = ("#93c5fd", "#3b82f6", "#1d4ed8")
        self._shadow(3, 0, 0.38, 0.38)
        self._box(3, 0, 44, pal, 0.34, 0.34)
        self._wins(3, 0, 42, 0.34, 3, 4, z=2, lit="#fef08a" if inspected else "#e0f2fe", dim="#bae6fd")
        self._box(3, 0, 8, ("#f8fafc", "#cbd5e1", "#94a3b8"), 0.20, 0.20, 44)

    def _draw_files(self, inspected: bool):
        top_c = theme.OK if inspected else "#38bdf8"
        self._shadow(3, 4, 0.20, 0.20)
        self._box(3, 4, 44, ("#cbd5e1", "#94a3b8", "#64748b"), 0.10, 0.10)
        self._box(3, 4, 14, (top_c, "#334155", "#1e293b"), 0.18, 0.18, 44)
        x, y = X(3, 4), Y(3, 4) - 54
        self._oval(x - 10, y - 6, x + 10, y + 6, outline=top_c, width=1.5)

    def _draw_vault(self, captured: bool, revealed: bool):
        pal = ("#6ee7b7", "#10b981", "#047857") if captured else ("#c49bff", "#7c3aed", "#5b21b6")
        self._shadow(5, 2, 0.38, 0.38)
        self._box(5, 2, 22, pal, 0.34, 0.34)
        self._wins(5, 2, 20, 0.34, 4, 2, z=2, lit="#d1fae5" if captured else "#ede9fe", dim="#ddd6fe")
        self._box(5, 2, 18, pal, 0.26, 0.26, 22)
        self._wins(5, 2, 16, 0.26, 3, 2, z=23, lit="#fde047" if revealed else "#34d399", dim="#22d3ee")
        if captured:
            # Bendera hijau kemenangan di atas FLAG Vault
            x, y = X(5, 2), Y(5, 2) - 42
            self._line(x, y, x, y - 22, fill="#f8fafc", width=2)
            self._poly([(x, y - 22), (x + 18, y - 16), (x, y - 10)], fill=theme.OK, outline="#f8fafc")

    def _draw_beam(self):
        target = self._s.last_beam_target
        if not target or target not in NODES:
            return
        a0, b0 = NODES["attacker"]
        a1, b1 = NODES[target]
        sx, sy = X(a0, b0), Y(a0, b0) - 24
        tx, ty = X(a1, b1), Y(a1, b1) - 22
        col = theme.OK if self._s.captured else "#f97316"
        self._line(sx, sy, tx, ty, fill="#ef4444", width=5)
        self._line(sx, sy, tx, ty, fill="#fde047", width=2)
        self._oval(tx - 22, ty - 14, tx + 22, ty + 14, outline=col, width=3)

    def _label(self, nid: str, hp: int | None, captured: bool):
        a, b = NODES[nid]
        x, y = X(a, b), Y(a, b) - NODE_H[nid] - 16
        name = f"⚑ {self._s.city.name}" if (nid == "vault" and captured) else NODE_LABELS[nid]
        pad_w = max(44, len(name) * 3.5 + 12)
        h_box = 16 if hp is not None else 11
        if nid == "attacker":
            border = theme.BAD
        elif captured:
            border = theme.OK
        elif hp is None:
            border = theme.ACCENT
        else:
            border = "#34d399" if hp > 60 else "#fbbf24" if hp > 30 else "#f87171"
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
