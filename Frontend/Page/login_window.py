"""Layar Masuk / Daftar: panel hero jaringan di kiri, formulir CustomTkinter di kanan."""
from __future__ import annotations

import math
import tkinter as tk
import customtkinter as ctk

from Frontend.exceptions import AuthError, InvalidCredentialsError, InvalidInputError, UsernameTakenError
from Frontend.Layout import theme

W, H = 920, 650
HERO_W = 420
FORM_BG = theme.PANEL
FIELD_BG = theme.FIELD_BG


class Field(ctk.CTkFrame):
    """Kolom isian membulat dengan sorotan fokus, pesan galat, dan opsi tampil/sembunyi."""

    def __init__(self, parent, label: str, secret: bool = False):
        super().__init__(parent, fg_color="transparent")
        ctk.CTkLabel(self, text=label, text_color=theme.MUTED, font=theme.FONT_S).pack(anchor="w")
        self._box = ctk.CTkFrame(
            self,
            fg_color=FIELD_BG,
            corner_radius=theme.BTN_RADIUS,
            border_width=1,
            border_color=theme.LINE,
        )
        self._box.pack(fill="x", pady=(4, 0))
        self._secret = secret
        self._hidden = secret
        self.entry = ctk.CTkEntry(
            self._box,
            show="•" if secret else "",
            fg_color="transparent",
            border_width=0,
            text_color=theme.TEXT,
            font=("Segoe UI", 13),
            height=38,
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(10, 4), pady=2)
        self.entry.bind("<FocusIn>", lambda _e: self._box.configure(border_color=theme.ACCENT))
        self.entry.bind("<FocusOut>", lambda _e: self._box.configure(
            border_color=theme.BAD if self._err.cget("text") else theme.LINE
        ))
        if secret:
            self._eye = theme.SmoothButton(
                self._box,
                text="Tampilkan",
                command=self._toggle,
                variant="subtle",
                width=82,
                height=28,
                corner_radius=8,
                font=theme.FONT_S,
            )
            self._eye.pack(side="right", padx=(0, 6))
        self._err = ctk.CTkLabel(self, text="", text_color=theme.BAD, font=theme.FONT_S, anchor="w", height=16)
        self._err.pack(fill="x", pady=(2, 0))

    def _toggle(self):
        self._hidden = not self._hidden
        self.entry.configure(show="•" if self._hidden else "")
        self._eye.configure(text="Tampilkan" if self._hidden else "Sembunyikan")

    def get(self) -> str:
        return self.entry.get()

    def set(self, value: str) -> None:
        self.entry.delete(0, "end")
        self.entry.insert(0, value)

    def clear(self) -> None:
        self.entry.delete(0, "end")

    def error(self, msg: str = "") -> None:
        self._err.configure(text=msg)
        self._box.configure(border_color=theme.BAD if msg else theme.LINE)


class StrengthMeter(ctk.CTkFrame):
    LEVELS = [("", theme.LINE), ("Lemah", theme.BAD), ("Cukup", theme.WARN), ("Baik", "#a3e635"), ("Kuat", theme.OK)]

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        bars = ctk.CTkFrame(self, fg_color="transparent")
        bars.pack(side="left", fill="x", expand=True)
        self._segs = []
        for i in range(4):
            seg = ctk.CTkFrame(bars, height=6, corner_radius=4, fg_color=theme.LINE)
            seg.pack(side="left", fill="x", expand=True, padx=(0 if i == 0 else 6, 0))
            self._segs.append(seg)
        self._lbl = ctk.CTkLabel(self, text="", text_color=theme.MUTED, font=theme.FONT_S, width=48, anchor="e")
        self._lbl.pack(side="right", padx=(8, 0))

    @staticmethod
    def score(pw: str) -> int:
        if not pw:
            return 0
        pts = (len(pw) >= 6) + (len(pw) >= 10) + (any(c.isdigit() for c in pw) and any(c.isalpha() for c in pw)) \
            + (any(not c.isalnum() for c in pw) or (pw.lower() != pw and pw.upper() != pw))
        return max(1, min(4, pts))

    def update_for(self, pw: str) -> None:
        sc = self.score(pw)
        label, col = self.LEVELS[sc]
        for i, seg in enumerate(self._segs):
            seg.configure(fg_color=col if i < sc else theme.LINE)
        self._lbl.configure(text=label, text_color=col if sc else theme.MUTED)


class HeroCanvas(tk.Canvas):
    """Ilustrasi jaringan bernyala dengan paket data yang bergerak (responsif saat diperbesar)."""

    BASE_NODES = {"net": (70, 280), "fw": (150, 280), "rt": (240, 280), "p": (330, 190), "d": (340, 280), "l": (330, 370)}
    LINKS = [("net", "fw"), ("fw", "rt"), ("rt", "p"), ("rt", "d"), ("rt", "l")]

    def __init__(self, parent):
        super().__init__(parent, width=HERO_W, height=H, bg="#08101f", highlightthickness=0)
        self._t = 0
        self._jobs = None
        self._cw = HERO_W
        self._ch = H
        self.NODES = dict(self.BASE_NODES)
        self._pkts = []
        self._redraw(HERO_W, H)
        self.bind("<Configure>", self._on_resize)

    def _on_resize(self, e):
        if abs(e.width - self._cw) < 4 and abs(e.height - self._ch) < 4:
            return
        self._cw, self._ch = max(HERO_W, e.width), max(H, e.height)
        self._redraw(self._cw, self._ch)

    def _redraw(self, cw: int, ch: int):
        self.delete("all")
        ox = (cw - HERO_W) / 2
        oy = (ch - H) / 2
        self.NODES = {k: (x + ox, y + oy) for k, (x, y) in self.BASE_NODES.items()}
        for x in range(0, cw + 30, 30):
            self.create_line(x, 0, x, ch, fill="#0e1a30")
        for y in range(0, ch + 30, 30):
            self.create_line(0, y, cw, y, fill="#0e1a30")
        for a, b in self.LINKS:
            self.create_line(*self.NODES[a], *self.NODES[b], fill="#1e3a5f", width=2)
        cols = {"net": theme.MUTED, "fw": theme.WARN, "rt": theme.OK, "p": "#4a9bea", "d": "#8b5cf6", "l": theme.WARN}
        for k, (x, y) in self.NODES.items():
            self.create_oval(x - 14, y - 14, x + 14, y + 14, outline=cols[k], width=1)
            self.create_oval(x - 7, y - 7, x + 7, y + 7, fill=cols[k], outline="")
        self.create_text(36 + ox, 62 + oy, text="NETWATCH", anchor="w", fill=theme.ACCENT, font=("Segoe UI", 30, "bold"))
        self.create_text(38 + ox, 100 + oy, text="OPERATION BLACKOUT · 30 HARI", anchor="w", fill=theme.MUTED, font=("Segoe UI", 10, "bold"))
        self.create_text(38 + ox, 446 + oy, anchor="nw", fill=theme.TEXT, font=("Segoe UI", 12), width=HERO_W - 70,
                         text="Lindungi Kota Arunika selama 30 hari.\nBaca pola serangan, blokir MANTIS, jaga layanan warga tetap hidup.")
        self.create_text(38 + ox, ch - 28, anchor="w", fill=theme.MUTED, font=("Segoe UI", 9), text="PBO UNESA · Simulator pertahanan siber 30 hari")
        self._pkts = [self.create_oval(0, 0, 0, 0, fill=c, outline="") for c in (theme.BAD, theme.WARN, theme.ACCENT)]

    def start(self):
        self._tick()

    def stop(self):
        if self._jobs:
            try:
                self.after_cancel(self._jobs)
            except tk.TclError:
                pass
            self._jobs = None

    def _tick(self):
        self._t += 1
        routes = [("net", "fw", "rt", "p"), ("net", "fw", "rt", "d"), ("net", "fw", "rt", "l")]
        for pk, (i, route) in zip(self._pkts, enumerate(routes)):
            pts = [self.NODES[n] for n in route]
            segs = [math.dist(pts[j], pts[j + 1]) for j in range(len(pts) - 1)]
            m = ((self._t * 3 + i * 90) % 330) / 330 * sum(segs)
            for j, L in enumerate(segs):
                if m <= L or j == len(segs) - 1:
                    f = min(1, m / L)
                    x = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f
                    y = pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f
                    break
                m -= L
            self.coords(pk, x - 4, y - 4, x + 4, y + 4)
        self._jobs = self.after(40, self._tick)


class LoginWindow(ctk.CTk):
    """Hasil: self.account (Account) atau self.guest=True; keduanya kosong bila ditutup.
    self.remember berisi True bila 'ingat username' dicentang."""

    def __init__(self, auth, last_user: str = ""):
        theme.apply_style()
        super().__init__()
        self.title("NETWATCH · Masuk")
        self.configure(fg_color=FORM_BG)
        self.resizable(True, True)
        self.minsize(W, H)
        theme.maximize_window(self)
        self._auth = auth
        self.account = None
        self.guest = False
        self.remember = bool(last_user)
        self._mode = "login"
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        self.hero = HeroCanvas(self)
        self.hero.pack(side="left", fill="both", expand=True)
        self.hero.start()

        right_wrap = ctk.CTkFrame(self, fg_color=FORM_BG, corner_radius=0)
        right_wrap.pack(side="right", fill="both", expand=True)
        self._form = ctk.CTkFrame(right_wrap, fg_color=FORM_BG, corner_radius=0, width=400)
        self._form.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.82)

        self._tabs = ctk.CTkSegmentedButton(
            self._form,
            values=["Masuk", "Daftar"],
            command=self._on_tab,
            corner_radius=12,
            height=38,
            fg_color=FIELD_BG,
            selected_color="#0e7490",
            selected_hover_color="#0891b2",
            unselected_color=FIELD_BG,
            unselected_hover_color=theme.CARD,
            text_color=theme.TEXT,
            font=theme.FONT_B,
        )
        self._tabs.pack(fill="x", pady=(6, 0))
        self._tabs.set("Masuk")

        self._title = ctk.CTkLabel(self._form, text="", text_color=theme.TEXT, font=("Segoe UI", 20, "bold"), anchor="w")
        self._title.pack(fill="x", pady=(18, 2))
        self._sub = ctk.CTkLabel(self._form, text="", text_color=theme.MUTED, font=theme.FONT, anchor="w")
        self._sub.pack(fill="x", pady=(0, 14))

        self.user = Field(self._form, "Username")
        self.user.pack(fill="x")
        self.pw = Field(self._form, "Kata sandi", secret=True)
        self.pw.pack(fill="x", pady=(2, 0))
        self.meter = StrengthMeter(self._form)
        self.pw2 = Field(self._form, "Ulangi kata sandi", secret=True)

        self._opts = ctk.CTkFrame(self._form, fg_color="transparent")
        self._remember_var = tk.BooleanVar(value=bool(last_user))
        ctk.CTkCheckBox(
            self._opts,
            text="Ingat username",
            variable=self._remember_var,
            fg_color=theme.ACCENT,
            hover_color=theme.ACCENT_HOVER,
            border_color=theme.LINE,
            checkmark_color=theme.ON_ACCENT,
            text_color=theme.MUTED,
            font=theme.FONT_S,
            corner_radius=6,
            border_width=2,
            checkbox_width=18,
            checkbox_height=18,
        ).pack(side="left")

        self._status = ctk.CTkLabel(
            self._form,
            text="",
            text_color=theme.BAD,
            font=theme.FONT_S,
            anchor="w",
            wraplength=360,
            justify="left",
        )
        self._submit_btn = theme.SmoothButton(
            self._form, text="Masuk", command=self._submit, variant="primary", height=42, corner_radius=12
        )
        self._guest_btn = theme.SmoothButton(
            self._form, text="Main sebagai tamu", command=self._guest, variant="ghost", height=38, corner_radius=12
        )
        self._guest_note = ctk.CTkLabel(
            self._form,
            text="Progres tamu tidak terikat ke akun.",
            text_color=theme.MUTED,
            font=theme.FONT_S,
        )

        self.pw.entry.bind("<KeyRelease>", lambda _e: self.meter.update_for(self.pw.get()))
        for f in (self.user, self.pw, self.pw2):
            f.entry.bind("<Return>", lambda _e: self._submit())
            f.entry.bind("<Key>", lambda _e: self._clear_errors(), add="+")
        if last_user:
            self.user.set(last_user)
        self._set_mode("login")

    def _on_tab(self, value: str) -> None:
        self._set_mode("register" if value == "Daftar" else "login")

    def _set_mode(self, mode: str) -> None:
        self._mode = mode
        reg = mode == "register"
        self._tabs.set("Daftar" if reg else "Masuk")
        # Contrast text on selected vs unselected pill is handled automatically, keep dark text only if needed
        self._title.configure(text="Buat akun baru" if reg else "Selamat datang kembali")
        self._sub.configure(
            text="Simpan progres kampanyemu di akun sendiri." if reg else "Masuk untuk melanjutkan kampanye."
        )
        for w in (self.meter, self.pw2, self._opts, self._status, self._submit_btn, self._guest_btn, self._guest_note):
            w.pack_forget()
        if reg:
            self.meter.pack(fill="x", pady=(0, 8))
            self.pw2.pack(fill="x")
        else:
            self._opts.pack(fill="x", pady=(4, 0))
        self._status.pack(fill="x", pady=(4, 0))
        self._submit_btn.configure(text="Daftar dan Masuk" if reg else "Masuk")
        self._submit_btn.pack(fill="x", pady=(8, 10))
        self._guest_btn.pack(fill="x")
        self._guest_note.pack(pady=(6, 0))
        self._clear_errors()
        self.meter.update_for(self.pw.get())
        target = self.user if not self.user.get() else self.pw
        self.after(30, target.entry.focus_set)

    def _clear_errors(self) -> None:
        for f in (self.user, self.pw, self.pw2):
            f.error("")
        self._status.configure(text="")

    def _submit(self) -> None:
        self._clear_errors()
        u, p = self.user.get(), self.pw.get()
        if not u.strip():
            self.user.error("Username wajib diisi")
            return
        if not p:
            self.pw.error("Kata sandi wajib diisi")
            return
        try:
            if self._mode == "register":
                acc = self._auth.register(u, p, self.pw2.get())
            else:
                acc = self._auth.login(u, p)
        except UsernameTakenError as exc:
            self.user.error(str(exc))
        except InvalidInputError as exc:
            msg = str(exc)
            target = self.pw2 if "Konfirmasi" in msg else self.pw if "sandi" in msg else self.user
            target.error(msg)
        except InvalidCredentialsError as exc:
            self.pw.error(str(exc))
            self.pw.clear()
        except AuthError as exc:
            self._status.configure(text=str(exc))
        else:
            self.account = acc
            self.remember = self._remember_var.get()
            self.destroy()

    def _guest(self) -> None:
        self.guest = True
        self.destroy()

    def destroy(self) -> None:
        if hasattr(self, "hero"):
            self.hero.stop()
        theme.destroy_clean(self, super().destroy)
