"""Jendela utama NetwatchApp (tata letak). Logika permainan ada di GameController."""
import tkinter as tk
from tkinter import ttk

from Frontend.Layout import theme
from .panels import HudPanel, MapCanvas, MissionPanel, ShopPanel, ThreatFeedPanel, TimelineBar


class NetwatchApp(tk.Tk):
    def __init__(self, session, handlers, player: str = "Tamu"):
        super().__init__()
        self.title("NETWATCH · Operation Blackout")
        self.configure(bg=theme.BG)
        self.minsize(1040, 700)
        try:
            self.state("zoomed")
        except tk.TclError:
            pass
        theme.apply_style(self)
        self.session = session
        h = handlers
        self.hud = HudPanel(self, session)
        self.hud.pack(fill="x", padx=10, pady=(10, 6))
        mid = ttk.Frame(self)
        mid.pack(fill="both", expand=True, padx=10)
        left = ttk.Frame(self, style="Card.TFrame", padding=10)
        left.pack(in_=mid, side="left", fill="both", expand=True)
        ttk.Label(left, text="PETA JARINGAN ARUNIKA GRID", style="Head.TLabel").pack(anchor="w", pady=(0, 6))
        self.map = MapCanvas(left, session)
        self.map.pack()
        self.timeline = TimelineBar(left, session)
        self.timeline.pack(pady=(8, 0))
        right = ttk.Frame(mid)
        right.pack(side="right", fill="y", padx=(10, 0))
        self.missions = MissionPanel(right, session)
        self.missions.pack(fill="x", pady=(0, 8))
        self.feed = ThreatFeedPanel(right, session, h["block"], h["investigate"])
        self.feed.pack(fill="both", expand=True, pady=(0, 8))
        self.shop = ShopPanel(right, session, h["buy"])
        self.shop.pack(fill="x")
        bar = ttk.Frame(self, style="Card.TFrame", padding=10)
        bar.pack(fill="x", padx=10, pady=10)
        self._who = ttk.Label(bar, text="Sasha", style="Head.TLabel")
        self._who.pack(side="left")
        self._say = ttk.Label(bar, text="", style="Card.TLabel", wraplength=640, justify="left")
        self._say.pack(side="left", padx=10, fill="x", expand=True)
        self.go_btn = ttk.Button(bar, text="Mulai Hari", command=h["go"])
        self.go_btn.pack(side="right")
        self.materi_btn = ttk.Button(bar, text="Materi", style="Ghost.TButton", command=h["materi"])
        self.materi_btn.pack(side="right", padx=6)
        self.level_btn = ttk.Button(bar, text="Pilih Level", style="Ghost.TButton", command=h["levels"])
        self.level_btn.pack(side="right")
        self.logout_btn = ttk.Button(bar, text=f"Keluar ({player})", style="Ghost.TButton", command=h["logout"])
        self.logout_btn.pack(side="right", padx=6)

    def refresh(self, modal_open: bool = False):
        s = self.session
        self.hud.refresh()
        self.map.refresh()
        self.timeline.refresh()
        self.missions.refresh()
        self.feed.refresh()
        self.shop.refresh()
        self._who.configure(text=s.who)
        self._say.configure(text=s.say)
        idle = s.phase == "brief" and not modal_open
        self.go_btn.configure(text="Hari berjalan..." if s.phase == "running" else "Mulai Hari",
                              state="normal" if idle else "disabled")
        st = "normal" if idle else "disabled"
        self.materi_btn.configure(state=st)
        self.level_btn.configure(state=st)
        self.logout_btn.configure(state="normal" if s.phase != "running" else "disabled")
