"""Layar Masuk / Daftar: panel hero jaringan di kiri, formulir di kanan."""
from __future__ import annotations

import math
import tkinter as tk

from Frontend.exceptions import AuthError, InvalidCredentialsError, InvalidInputError, UsernameTakenError
from Frontend.Layout import theme

W, H = 900, 640
HERO_W = 420
FORM_BG = theme.PANEL
FIELD_BG = "#0d1626"


class Field(tk.Frame):
    """Kolom isian dengan label, bingkai menyala saat fokus, pesan galat, dan opsi tampil/sembunyi."""

    def __init__(self, parent, label, secret=False):
        super().__init__(parent, bg=FORM_BG)
        tk.Label(self, text=label, bg=FORM_BG, fg=theme.MUTED, font=theme.FONT_S).pack(anchor="w")
        self._box = tk.Frame(self, bg=theme.LINE, padx=1, pady=1)
        self._box.pack(fill="x", pady=(3, 0))
        inner = tk.Frame(self._box, bg=FIELD_BG)
        inner.pack(fill="x")
        self._secret = secret
        self.entry = tk.Entry(inner, show="•" if secret else "", bg=FIELD_BG, fg=theme.TEXT,
                              insertbackground=theme.ACCENT, relief="flat", font=("Segoe UI", 11),
                              highlightthickness=0)
        self.entry.pack(side="left", fill="x", expand=True, ipady=7, padx=(10, 0))
        self.entry.bind("<FocusIn>", lambda e: self._box.configure(bg=theme.ACCENT))
        self.entry.bind("<FocusOut>", lambda e: self._box.configure(bg=theme.LINE if not self._err.cget("text") else theme.BAD))
        if secret:
            self._eye = tk.Label(inner, text="tampilkan", bg=FIELD_BG, fg=theme.MUTED, font=theme.FONT_S,
                                 cursor="hand2", padx=10)
            self._eye.pack(side="right")
            self._eye.bind("<Button-1>", self._toggle)
        self._err = tk.Label(self, text="", bg=FORM_BG, fg=theme.BAD, font=theme.FONT_S, anchor="w")
        self._err.pack(fill="x")

    def _toggle(self, _e):
        show = self.entry.cget("show") == ""
        self.entry.configure(show="•" if show else "")
        self._eye.configure(text="tampilkan" if show else "sembunyikan")

    def get(self):
        return self.entry.get()

    def set(self, value):
        self.entry.delete(0, "end")
        self.entry.insert(0, value)

    def clear(self):
        self.entry.delete(0, "end")

    def error(self, msg=""):
        self._err.configure(text=msg)
        self._box.configure(bg=theme.BAD if msg else theme.LINE)


class Button(tk.Label):
    """Tombol datar dengan efek hover."""

    def __init__(self, parent, text, command, primary=True):
        self._bg = theme.ACCENT if primary else FORM_BG
        self._hover = "#67e8f9" if primary else theme.CARD
        fg = theme.ON_ACCENT if primary else theme.MUTED
        super().__init__(parent, text=text, bg=self._bg, fg=fg, font=theme.FONT_B, cursor="hand2", pady=9)
        self._fg = fg
        self.bind("<Enter>", lambda e: self.configure(bg=self._hover, fg=fg if primary else theme.TEXT))
        self.bind("<Leave>", lambda e: self.configure(bg=self._bg, fg=fg))
        self.bind("<Button-1>", lambda e: command())


class StrengthMeter(tk.Canvas):
    LEVELS = [("", theme.LINE), ("Lemah", theme.BAD), ("Cukup", theme.WARN), ("Baik", "#a3e635"), ("Kuat", theme.OK)]

    def __init__(self, parent):
        super().__init__(parent, width=392, height=18, bg=FORM_BG, highlightthickness=0)

    @staticmethod
    def score(pw: str) -> int:
        if not pw:
            return 0
        pts = (len(pw) >= 6) + (len(pw) >= 10) + (any(c.isdigit() for c in pw) and any(c.isalpha() for c in pw)) \
            + (any(not c.isalnum() for c in pw) or (pw.lower() != pw and pw.upper() != pw))
        return max(1, min(4, pts))

    def update_for(self, pw):
        sc = self.score(pw)
        label, col = self.LEVELS[sc]
        self.delete("all")
        for i in range(4):
            self.create_rectangle(i * 84, 4, i * 84 + 78, 9, fill=col if i < sc else theme.LINE, outline="")
        self.create_text(392, 7, text=label, anchor="e", fill=col, font=theme.FONT_S)


class HeroCanvas(tk.Canvas):
    """Ilustrasi jaringan bernyala dengan paket data yang bergerak."""

    NODES = {"net": (70, 280), "fw": (150, 280), "rt": (240, 280), "p": (330, 190), "d": (340, 280), "l": (330, 370)}
    LINKS = [("net", "fw"), ("fw", "rt"), ("rt", "p"), ("rt", "d"), ("rt", "l")]

    def __init__(self, parent):
        super().__init__(parent, width=HERO_W, height=H, bg="#08101f", highlightthickness=0)
        self._t = 0
        for x in range(0, HERO_W, 30):
            self.create_line(x, 0, x, H, fill="#0e1a30")
        for y in range(0, H, 30):
            self.create_line(0, y, HERO_W, y, fill="#0e1a30")
        for a, b in self.LINKS:
            self.create_line(*self.NODES[a], *self.NODES[b], fill="#1e3a5f", width=2)
        cols = {"net": theme.MUTED, "fw": theme.WARN, "rt": theme.OK, "p": "#4a9bea", "d": "#8b5cf6", "l": theme.WARN}
        for k, (x, y) in self.NODES.items():
            self.create_oval(x - 14, y - 14, x + 14, y + 14, outline=cols[k], width=1)
            self.create_oval(x - 7, y - 7, x + 7, y + 7, fill=cols[k], outline="")
        self.create_text(36, 70, text="NETWATCH", anchor="w", fill=theme.ACCENT, font=("Segoe UI", 30, "bold"))
        self.create_text(38, 108, text="OPERATION BLACKOUT", anchor="w", fill=theme.MUTED, font=("Segoe UI", 10, "bold"))
        self.create_text(38, 450, anchor="nw", fill=theme.TEXT, font=("Segoe UI", 12), width=HERO_W - 70,
                         text="Lindungi Kota Arunika selama 7 hari.\nBaca pola serangan, blokir MANTIS, jaga layanan warga tetap hidup.")
        self.create_text(38, 600, anchor="w", fill=theme.MUTED, font=theme.FONT_S, text="PBO UNESA · Simulator pertahanan siber")
        self._pkts = [self.create_oval(0, 0, 0, 0, fill=c, outline="") for c in (theme.BAD, theme.WARN, theme.ACCENT)]
        self._jobs = None

    def start(self):
        self._tick()

    def stop(self):
        if self._jobs:
            try:
                self.after_cancel(self._jobs)
            except tk.TclError:
                pass

    def _tick(self):
        self._t += 1
        routes = [("net", "fw", "rt", "p"), ("net", "fw", "rt", "d"), ("net", "fw", "rt", "l")]
        for i, (pk, route) in enumerate(zip(self._pkts, routes)):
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


class LoginWindow(tk.Tk):
    """Hasil: self.account (Account) atau self.guest=True; keduanya kosong bila ditutup.
    self.remember berisi True bila 'ingat username' dicentang."""

    def __init__(self, auth, last_user: str = ""):
        super().__init__()
        self.title("NETWATCH · Masuk")
        self.configure(bg=FORM_BG)
        self.resizable(False, False)
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{W}x{H}+{max(0, (sw - W) // 2)}+{max(0, (sh - H) // 2)}")
        theme.apply_style(self)
        self._auth = auth
        self.account = None
        self.guest = False
        self.remember = bool(last_user)
        self._mode = "login"
        self.hero = HeroCanvas(self)
        self.hero.pack(side="left")
        self.hero.start()
        self._form = tk.Frame(self, bg=FORM_BG, padx=44)
        self._form.pack(side="left", fill="both", expand=True)
        self._build_tabs()
        self._title = tk.Label(self._form, bg=FORM_BG, fg=theme.TEXT, font=("Segoe UI", 18, "bold"), anchor="w")
        self._title.pack(fill="x", pady=(18, 2))
        self._sub = tk.Label(self._form, bg=FORM_BG, fg=theme.MUTED, font=theme.FONT, anchor="w")
        self._sub.pack(fill="x", pady=(0, 14))
        self.user = Field(self._form, "Username")
        self.user.pack(fill="x")
        self.pw = Field(self._form, "Kata sandi", secret=True)
        self.pw.pack(fill="x")
        self.meter = StrengthMeter(self._form)
        self.pw2 = Field(self._form, "Ulangi kata sandi", secret=True)
        self._opts = tk.Frame(self._form, bg=FORM_BG)
        self._remember_var = tk.BooleanVar(value=bool(last_user))
        tk.Checkbutton(self._opts, text="Ingat username", variable=self._remember_var, bg=FORM_BG, fg=theme.MUTED,
                       selectcolor=FIELD_BG, activebackground=FORM_BG, activeforeground=theme.TEXT,
                       font=theme.FONT_S, bd=0, highlightthickness=0).pack(side="left")
        self._status = tk.Label(self._form, bg=FORM_BG, fg=theme.BAD, font=theme.FONT_S, anchor="w",
                                wraplength=330, justify="left")
        self._submit_btn = Button(self._form, "", self._submit)
        self._guest_btn = Button(self._form, "Main sebagai tamu", self._guest, primary=False)
        self._guest_note = tk.Label(self._form, text="Progres tamu tidak terikat ke akun.", bg=FORM_BG,
                                    fg=theme.MUTED, font=theme.FONT_S)
        self.pw.entry.bind("<KeyRelease>", lambda e: self.meter.update_for(self.pw.get()))
        for f in (self.user, self.pw, self.pw2):
            f.entry.bind("<Return>", lambda e: self._submit())
            f.entry.bind("<Key>", lambda e: self._clear_errors(), add="+")
        if last_user:
            self.user.set(last_user)
        self._set_mode("login")

    # ---------- tab ----------
    def _build_tabs(self):
        bar = tk.Frame(self._form, bg=FORM_BG)
        bar.pack(fill="x", pady=(40, 0))
        self._tabs = {}
        for key, text in (("login", "Masuk"), ("register", "Daftar")):
            col = tk.Frame(bar, bg=FORM_BG)
            col.pack(side="left", padx=(0, 22))
            lab = tk.Label(col, text=text, bg=FORM_BG, font=theme.FONT_B, cursor="hand2")
            lab.pack()
            line = tk.Frame(col, height=2, bg=FORM_BG)
            line.pack(fill="x", pady=(4, 0))
            lab.bind("<Button-1>", lambda e, k=key: self._set_mode(k))
            self._tabs[key] = (lab, line)

    def _set_mode(self, mode):
        self._mode = mode
        reg = mode == "register"
        for k, (lab, line) in self._tabs.items():
            on = k == mode
            lab.configure(fg=theme.TEXT if on else theme.MUTED)
            line.configure(bg=theme.ACCENT if on else FORM_BG)
        self._title.configure(text="Buat akun baru" if reg else "Selamat datang kembali")
        self._sub.configure(text="Simpan progres kampanyemu di akun sendiri." if reg
                            else "Masuk untuk melanjutkan kampanye.")
        for w in (self.meter, self.pw2, self._opts, self._status, self._submit_btn, self._guest_btn, self._guest_note):
            w.pack_forget()
        if reg:
            self.meter.pack(fill="x", pady=(0, 6))
            self.pw2.pack(fill="x")
        else:
            self._opts.pack(fill="x", pady=(2, 0))
        self._status.pack(fill="x", pady=(4, 0))
        self._submit_btn.configure(text="Daftar dan Masuk" if reg else "Masuk")
        self._submit_btn.pack(fill="x", pady=(8, 10))
        self._guest_btn.pack(fill="x")
        self._guest_note.pack(pady=(6, 0))
        self._clear_errors()
        self.meter.update_for(self.pw.get())
        (self.user if not self.user.get() else self.pw).entry.focus_set()

    def _clear_errors(self):
        for f in (self.user, self.pw, self.pw2):
            f.error("")
        self._status.configure(text="")

    # ---------- aksi ----------
    def _submit(self):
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
            self._close()

    def _guest(self):
        self.guest = True
        self._close()

    def _close(self):
        self.hero.stop()
        self.destroy()
