"""Warna dan font bersama (porting palet gelap v5)."""
BG, PANEL, CARD = "#0b1220", "#111a2e", "#16213a"
TEXT, MUTED = "#e6edf7", "#8b9ab8"
ACCENT, OK, WARN, BAD = "#22d3ee", "#34d399", "#fbbf24", "#f87171"
LINE, ON_ACCENT = "#2b3a5c", "#04202a"
TERM_BG = "#070d18"

FONT = ("Segoe UI", 10)
FONT_B = ("Segoe UI", 10, "bold")
FONT_H = ("Segoe UI", 13, "bold")
FONT_BIG = ("Segoe UI", 16, "bold")
FONT_S = ("Segoe UI", 9)
MONO = ("Consolas", 10)

KIND_COLOR = {"scan": WARN, "brute": BAD, "ddos": ACCENT, "legit": OK}
EVENT_COLOR = {"scan": "#ffd23f", "brute": "#ff3b3b", "ddos": "#ff4fd8", "legit": "#ff4fd8"}
SHORT = {"scan": "Scan", "brute": "Brute", "ddos": "DDoS", "legit": "Warga"}


def apply_style(root) -> None:
    from tkinter import ttk
    s = ttk.Style(root)
    s.theme_use("clam")
    s.configure(".", background=BG, foreground=TEXT, font=FONT, fieldbackground=CARD)
    s.configure("TFrame", background=BG)
    s.configure("Card.TFrame", background=PANEL, relief="flat")
    s.configure("TLabel", background=BG, foreground=TEXT)
    s.configure("Card.TLabel", background=PANEL, foreground=TEXT)
    s.configure("Muted.TLabel", background=PANEL, foreground=MUTED, font=FONT_S)
    s.configure("Head.TLabel", background=PANEL, foreground=ACCENT, font=FONT_B)
    s.configure("TButton", background=ACCENT, foreground=ON_ACCENT, font=FONT_B, padding=(10, 5), borderwidth=0)
    s.map("TButton", background=[("disabled", LINE), ("active", "#67e8f9")],
          foreground=[("disabled", MUTED)])
    s.configure("Ghost.TButton", background=CARD, foreground=TEXT, bordercolor=LINE)
    s.map("Ghost.TButton", background=[("active", LINE), ("disabled", CARD)], foreground=[("disabled", MUTED)])
    s.configure("Danger.TButton", background=BAD, foreground="#2a0707")
    s.map("Danger.TButton", background=[("active", "#fca5a5"), ("disabled", LINE)])
    s.configure("Up.Horizontal.TProgressbar", troughcolor=CARD, background=OK, borderwidth=0)
    s.configure("Warn.Horizontal.TProgressbar", troughcolor=CARD, background=WARN, borderwidth=0)
    s.configure("Bad.Horizontal.TProgressbar", troughcolor=CARD, background=BAD, borderwidth=0)
    s.configure("Trust.Horizontal.TProgressbar", troughcolor=CARD, background=WARN, borderwidth=0)
