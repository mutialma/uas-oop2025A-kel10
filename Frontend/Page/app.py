"""Jendela utama NetwatchApp (tata letak CustomTkinter). Logika permainan ada di GameController."""
import tkinter as tk
import customtkinter as ctk

from Frontend.Layout import theme
from Frontend.Layout.character import CharacterAvatar
from .panels import HudPanel, MapCanvas, MissionPanel, ShopPanel, ThreatFeedPanel, TimelineBar


class NetwatchApp(ctk.CTk):
    def __init__(self, session, handlers, player: str = "Tamu"):
        theme.apply_style()
        super().__init__()
        self.title("NETWATCH · Operation Blackout")
        self.configure(fg_color=theme.BG)
        self.minsize(1080, 720)
        theme.maximize_window(self)
        self.session = session
        h = handlers

        self.hud = HudPanel(self, session)
        self.hud.pack(fill="x", padx=12, pady=(12, 8))

        mid = ctk.CTkFrame(self, fg_color="transparent")
        mid.pack(fill="both", expand=True, padx=12)

        left = ctk.CTkFrame(
            mid,
            fg_color=theme.PANEL,
            corner_radius=theme.PANEL_RADIUS,
            border_width=1,
            border_color=theme.LINE,
        )
        left.pack(side="left", fill="both", expand=True)

        hdr = ctk.CTkFrame(left, fg_color="transparent")
        hdr.pack(fill="x", padx=14, pady=(12, 6))
        ctk.CTkLabel(
            hdr,
            text="PETA JARINGAN ARUNIKA GRID",
            text_color=theme.ACCENT,
            font=theme.FONT_B,
        ).pack(side="left")

        legend = ctk.CTkFrame(
            hdr,
            fg_color=theme.CARD,
            corner_radius=10,
            border_width=1,
            border_color=theme.LINE,
        )
        legend.pack(side="right")
        for label, col in (("Scan", theme.WARN), ("Brute", theme.BAD), ("DDoS", theme.ACCENT), ("Warga", theme.OK)):
            ctk.CTkLabel(
                legend,
                text=f"● {label}",
                text_color=col,
                font=("Segoe UI", 11, "bold"),
            ).pack(side="left", padx=9, pady=4)

        map_wrap = ctk.CTkFrame(
            left,
            fg_color="#0a1324",
            corner_radius=12,
            border_width=1,
            border_color=theme.LINE_SOFT,
        )
        map_wrap.pack(fill="both", expand=True, padx=14, pady=(0, 8))
        self.map = MapCanvas(map_wrap, session)
        self.map.pack(fill="both", expand=True, padx=6, pady=6)

        tl_wrap = ctk.CTkFrame(
            left,
            fg_color=theme.CARD,
            corner_radius=10,
            border_width=1,
            border_color=theme.LINE,
        )
        tl_wrap.pack(fill="x", padx=14, pady=(0, 12))
        self.timeline = TimelineBar(tl_wrap, session)
        self.timeline.pack(fill="x", padx=8, pady=5)

        right = ctk.CTkFrame(mid, fg_color="transparent", width=350)
        right.pack(side="right", fill="y", padx=(10, 0))
        right.pack_propagate(False)
        self.missions = MissionPanel(right, session)
        self.missions.pack(fill="x", pady=(0, 8))
        self.shop = ShopPanel(right, session, h["buy"])
        self.shop.pack(side="bottom", fill="x")
        self.feed = ThreatFeedPanel(right, session, h["block"], h["investigate"])
        self.feed.pack(fill="both", expand=True, pady=(0, 8))

        bar = ctk.CTkFrame(
            self,
            fg_color=theme.PANEL,
            corner_radius=theme.CARD_RADIUS,
            border_width=1,
            border_color=theme.LINE,
        )
        bar.pack(fill="x", padx=12, pady=10)
        self._avatar = CharacterAvatar(bar, "Sasha", size=38)
        self._avatar.pack(side="left", padx=(10, 6), pady=8)
        self._phase_pill = ctk.CTkLabel(
            bar,
            text="SIAP",
            fg_color=theme.FIELD_BG,
            text_color=theme.ACCENT,
            corner_radius=8,
            font=("Segoe UI", 10, "bold"),
            width=74,
            height=26,
        )
        self._phase_pill.pack(side="left", padx=(2, 6), pady=10)
        self._who = ctk.CTkLabel(bar, text="Sasha", text_color=theme.ACCENT, font=theme.FONT_B)
        self._who.pack(side="left", padx=(4, 6), pady=10)
        self._say = ctk.CTkLabel(
            bar,
            text="",
            text_color=theme.TEXT,
            font=theme.FONT,
            wraplength=580,
            justify="left",
            anchor="w",
        )
        self._say.pack(side="left", padx=6, pady=10, fill="x", expand=True)

        self.go_btn = theme.SmoothButton(
            bar, text="Mulai Hari", command=h["go"], variant="primary", width=132, height=36, corner_radius=10
        )
        self.go_btn.pack(side="right", padx=(4, 12), pady=10)
        self.materi_btn = theme.SmoothButton(
            bar, text="Materi", command=h["materi"], variant="ghost", width=88, height=36, corner_radius=10
        )
        self.materi_btn.pack(side="right", padx=4, pady=10)
        self.history_btn = theme.SmoothButton(
            bar, text="Riwayat", command=h["history"], variant="ghost", width=88, height=36, corner_radius=10
        )
        self.history_btn.pack(side="right", padx=4, pady=10)
        self.level_btn = theme.SmoothButton(
            bar, text="Pilih Level", command=h["levels"], variant="ghost", width=98, height=36, corner_radius=10
        )
        self.level_btn.pack(side="right", padx=4, pady=10)
        self.mode_btn = theme.SmoothButton(
            bar, text="Ganti Mode", command=h["switch_mode"], variant="ghost", width=98, height=36, corner_radius=10
        )
        self.mode_btn.pack(side="right", padx=4, pady=10)
        self.logout_btn = theme.SmoothButton(
            bar,
            text=f"Keluar ({player})",
            command=h["logout"],
            variant="ghost",
            width=118,
            height=36,
            corner_radius=10,
        )
        self.logout_btn.pack(side="right", padx=(4, 4), pady=10)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

    def destroy(self):
        theme.destroy_clean(self, super().destroy)

    def refresh(self, modal_open: bool = False):
        s = self.session
        self.hud.refresh()
        self.map.refresh()
        self.timeline.refresh()
        self.missions.refresh()
        self.feed.refresh()
        self.shop.refresh()
        self._avatar.set_character(s.who)
        self._who.configure(
            text=f"{s.who}:",
            text_color=theme.WARN if s.who == "Pak Darma" else theme.ACCENT,
        )
        self._say.configure(text=s.say)
        phase_map = {
            "brief": ("SIAP", theme.ACCENT),
            "running": ("AKTIF", theme.OK),
            "terminal": ("TERMINAL", theme.WARN),
            "debrief": ("DEBRIEF", theme.ACCENT),
            "story": ("CERITA", theme.ACCENT),
            "over": ("GAGAL", theme.BAD),
        }
        ptxt, pcol = phase_map.get(s.phase, (s.phase.upper(), theme.MUTED))
        self._phase_pill.configure(text=ptxt, text_color=pcol)
        idle = s.phase == "brief" and not modal_open
        self.go_btn.configure(
            text="Hari berjalan..." if s.phase == "running" else "Mulai Hari",
            state="normal" if idle else "disabled",
        )
        st = "normal" if idle else "disabled"
        self.materi_btn.configure(state=st)
        self.history_btn.configure(state=st)
        self.level_btn.configure(state=st)
        self.mode_btn.configure(state="normal" if s.phase != "running" else "disabled")
        self.logout_btn.configure(state="normal" if s.phase != "running" else "disabled")
