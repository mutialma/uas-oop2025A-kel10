"""Jendela Mode Attack (CTF · 30 Kota): Peta Kota Isometrik + Terminal, Web Inspector, File Explorer & Decoder."""
from __future__ import annotations

import tkinter as tk
import customtkinter as ctk

from Backend.Controller.attack_mode import (
    AttackCity,
    AttackCitySession,
    MAX_ATTACK_HINTS,
    compute_sha256,
    decode_base64,
    decode_hex,
    decode_rot13,
    load_attack_cities,
)
from Frontend.Layout import theme
from Frontend.Layout.character import CharacterAvatar
from Frontend.Page.panels.attack_map import AttackMapCanvas

DIFF_COLORS = {
    "Mudah": theme.OK,
    "Menengah": theme.WARN,
    "Sulit": "#fb923c",
    "Ahli": theme.BAD,
}


class AttackApp(ctk.CTk):
    """Dashboard Mode Attack (CTF): peta kota isometrik 3D + multi-tool investigasi celah."""

    def __init__(self, repo=None, player: str = "Tamu"):
        theme.apply_style()
        super().__init__()
        self.title("NETWATCH · Mode Attack (Capture The Flag · 30 Kota)")
        self.configure(fg_color=theme.BG)
        self.minsize(1160, 740)
        theme.maximize_window(self)

        self.repo = repo
        self.player = player
        self.switch_mode = False
        self.logged_out = False
        self._cities = load_attack_cities()
        self._filter = "Semua"
        self._tool_tab = "terminal"
        self._active_city: AttackCity = self._cities[0]
        self._prev_city_id: int | None = None
        self._session: AttackCitySession = AttackCitySession(self._active_city, self.repo)
        self._city_btns: dict[int, theme.SmoothButton] = {}
        self._caps_cache: dict = self._captured_map()

        self._build_ui()
        self._build_city_buttons()
        self._select_city(self._cities[0])
        self.protocol("WM_DELETE_WINDOW", self.destroy)

    def destroy(self):
        theme.destroy_clean(self, super().destroy)

    def _go_switch_mode(self):
        self.switch_mode = True
        self.after(10, self.destroy)

    def _go_logout(self):
        self.logged_out = True
        self.after(10, self.destroy)

    # ---------- tata letak ----------
    def _build_ui(self):
        # Top HUD
        top = ctk.CTkFrame(
            self, fg_color=theme.PANEL, corner_radius=theme.CARD_RADIUS, border_width=1, border_color=theme.LINE
        )
        top.pack(fill="x", padx=12, pady=(10, 8))

        left_t = ctk.CTkFrame(top, fg_color="transparent")
        left_t.pack(side="left", padx=14, pady=8)
        ctk.CTkLabel(
            left_t, text="NETWATCH · MODE ATTACK (CTF · 30 KOTA)", text_color=theme.BAD, font=theme.FONT_H, anchor="w"
        ).pack(anchor="w")
        self._progress_lbl = ctk.CTkLabel(
            left_t, text="Flag Direbut: 0/30  ·  Skor Attack: 0", text_color=theme.MUTED, font=theme.FONT_S, anchor="w"
        )
        self._progress_lbl.pack(anchor="w")

        self._prog_bar = ctk.CTkProgressBar(
            top, width=210, height=10, corner_radius=5, fg_color=theme.FIELD_BG, progress_color=theme.OK
        )
        self._prog_bar.pack(side="left", padx=16, pady=10)
        self._prog_bar.set(0.0)

        theme.SmoothButton(
            top, text=f"Keluar ({self.player})", command=self._go_logout, variant="ghost", width=120, height=34
        ).pack(side="right", padx=(4, 12), pady=8)
        theme.SmoothButton(
            top, text="Ganti Mode", command=self._go_switch_mode, variant="primary", width=112, height=34
        ).pack(side="right", padx=4, pady=8)

        # Area utama: Kiri (30 Kota) | Tengah (Peta Kota Isometrik + Submit Flag) | Kanan (Workbench 4 Tab)
        mid = ctk.CTkFrame(self, fg_color="transparent")
        mid.pack(fill="both", expand=True, padx=12, pady=(0, 10))

        # --- KOLOM KIRI: Daftar 30 Kota ---
        left = ctk.CTkFrame(
            mid, fg_color=theme.PANEL, corner_radius=theme.PANEL_RADIUS, border_width=1, border_color=theme.LINE, width=265
        )
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        ctk.CTkLabel(
            left, text="TARGET 30 KOTA", text_color=theme.ACCENT, font=theme.FONT_B, anchor="w"
        ).pack(fill="x", padx=12, pady=(10, 4))

        fbar = ctk.CTkFrame(left, fg_color="transparent")
        fbar.pack(fill="x", padx=8, pady=(0, 6))
        self._filter_btns = {}
        for diff, short in (("Semua", "All"), ("Mudah", "Mdh"), ("Menengah", "Mng"), ("Sulit", "Slt"), ("Ahli", "Ahli")):
            b = theme.SmoothButton(
                fbar,
                text=short,
                command=lambda d=diff: self._set_filter(d),
                variant="primary" if diff == "Semua" else "ghost",
                width=44,
                height=24,
                corner_radius=7,
                font=("Segoe UI", 9, "bold"),
            )
            b.pack(side="left", padx=2)
            self._filter_btns[diff] = b

        self._city_scroll = ctk.CTkScrollableFrame(
            left, fg_color=theme.FIELD_BG, corner_radius=10, border_width=1, border_color=theme.LINE_SOFT
        )
        self._city_scroll.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # --- KOLOM KANAN: Multi-Tool Workbench (Terminal | Web | File | Decoder) ---
        right = ctk.CTkFrame(
            mid, fg_color=theme.PANEL, corner_radius=theme.PANEL_RADIUS, border_width=1, border_color=theme.LINE, width=430
        )
        right.pack(side="right", fill="y", padx=(10, 0))
        right.pack_propagate(False)

        self._build_workbench(right)

        # --- KOLOM TENGAH: Peta Kota Isometrik + Info Misi + Submit Flag ---
        center = ctk.CTkFrame(
            mid, fg_color=theme.PANEL, corner_radius=theme.PANEL_RADIUS, border_width=1, border_color=theme.LINE
        )
        center.pack(side="left", fill="both", expand=True)

        hdr = ctk.CTkFrame(center, fg_color="transparent")
        hdr.pack(fill="x", padx=14, pady=(10, 4))
        self._map_title = ctk.CTkLabel(
            hdr, text="PETA TARGET", text_color=theme.ACCENT, font=theme.FONT_B, anchor="w"
        )
        self._map_title.pack(side="left")
        self._city_badge = ctk.CTkLabel(
            hdr, text="MUDAH", fg_color=theme.CARD, text_color=theme.OK, corner_radius=8,
            font=("Segoe UI", 10, "bold"), padx=10, pady=2
        )
        self._city_badge.pack(side="right")

        map_wrap = ctk.CTkFrame(
            center, fg_color="#0a1324", corner_radius=12, border_width=1, border_color=theme.LINE_SOFT
        )
        map_wrap.pack(fill="both", expand=True, padx=14, pady=(0, 8))
        self._map = AttackMapCanvas(map_wrap, self._session)
        self._map.pack(fill="both", expand=True, padx=6, pady=6)

        # Kartu Daftar Tahap Misi (Web, File, Foto, Decoder, Terminal)
        mission_card = ctk.CTkFrame(
            center, fg_color=theme.CARD, corner_radius=10, border_width=1, border_color=theme.LINE_SOFT
        )
        mission_card.pack(fill="x", padx=14, pady=(0, 8))
        mh = ctk.CTkFrame(mission_card, fg_color="transparent")
        mh.pack(fill="x", padx=10, pady=(6, 2))
        self._avatar = CharacterAvatar(mh, "MANTIS", size=34)
        self._avatar.pack(side="left", padx=(0, 8))
        self._brief_lbl = ctk.CTkLabel(
            mh, text="", text_color=theme.TEXT, font=theme.FONT_S, anchor="w", justify="left", wraplength=440
        )
        self._brief_lbl.pack(side="left", fill="x", expand=True)
        self._checklist_box = ctk.CTkTextbox(
            mission_card,
            height=96,
            fg_color=theme.FIELD_BG,
            text_color=theme.TEXT,
            font=("Segoe UI", 10),
            corner_radius=8,
            border_width=1,
            border_color=theme.LINE_SOFT,
            wrap="word",
            state="disabled",
        )
        self._checklist_box.tag_config("done", foreground=theme.OK)
        self._checklist_box.tag_config("todo", foreground=theme.TEXT)
        self._checklist_box.pack(fill="x", padx=10, pady=(2, 8))

        # Baris Submit Flag
        flag_row = ctk.CTkFrame(
            center, fg_color=theme.CARD, corner_radius=10, border_width=1, border_color=theme.LINE
        )
        flag_row.pack(fill="x", padx=14, pady=(0, 10))
        ctk.CTkLabel(flag_row, text="FLAG:", text_color=theme.WARN, font=theme.FONT_B).pack(
            side="left", padx=(12, 6), pady=8
        )
        self._flag_entry = ctk.CTkEntry(
            flag_row,
            placeholder_text="Masukkan FLAG{...} hasil investigasi Anda",
            fg_color=theme.FIELD_BG,
            border_color=theme.LINE,
            text_color=theme.OK,
            font=theme.MONO,
            height=34,
        )
        self._flag_entry.pack(side="left", fill="x", expand=True, padx=(0, 8), pady=8)
        self._flag_entry.bind("<Return>", self._submit_flag)
        theme.SmoothButton(
            flag_row, text="Submit Flag", command=self._submit_flag, variant="danger", width=112, height=34, corner_radius=9, click_sound=None
        ).pack(side="right", padx=(0, 10), pady=8)

    def _build_workbench(self, parent):
        # Tab bar: Terminal | Web | File | Foto | Decoder
        tbar = ctk.CTkFrame(parent, fg_color=theme.FIELD_BG, corner_radius=10, border_width=1, border_color=theme.LINE_SOFT)
        tbar.pack(fill="x", padx=10, pady=(10, 8))
        self._tool_btns = {}
        for key, label in (
            ("terminal", "Terminal"),
            ("web", "Web"),
            ("files", "File"),
            ("photo", "Foto"),
            ("decoder", "Decoder"),
        ):
            b = theme.SmoothButton(
                tbar,
                text=label,
                command=lambda k=key: self._switch_tool(k),
                variant="primary" if key == "terminal" else "ghost",
                width=74,
                height=30,
                corner_radius=8,
                font=("Segoe UI", 9, "bold"),
            )
            b.pack(side="left", fill="x", expand=True, padx=2, pady=3)
            self._tool_btns[key] = b

        self._tool_frames: dict[str, ctk.CTkFrame] = {}

        # 1. TAB TERMINAL
        tf = ctk.CTkFrame(parent, fg_color="transparent")
        self._out = ctk.CTkTextbox(
            tf,
            fg_color=theme.TERM_BG,
            text_color=theme.OK,
            font=theme.MONO,
            corner_radius=10,
            border_width=1,
            border_color=theme.LINE,
            wrap="word",
            state="disabled",
        )
        self._out.tag_config("tg", foreground=theme.WARN)
        self._out.tag_config("tc", foreground=theme.TEXT)
        self._out.tag_config("te", foreground=theme.BAD)
        self._out.tag_config("ok", foreground=theme.OK)
        self._out.pack(fill="both", expand=True, padx=10, pady=(0, 8))

        cmd_row = ctk.CTkFrame(tf, fg_color=theme.TERM_BG, corner_radius=10, border_width=1, border_color=theme.LINE)
        cmd_row.pack(fill="x", padx=10, pady=(0, 6))
        ctk.CTkLabel(cmd_row, text="$", text_color=theme.BAD, font=theme.MONO).pack(side="left", padx=(10, 4), pady=6)
        self._cmd_entry = ctk.CTkEntry(
            cmd_row, fg_color="transparent", border_width=0, text_color=theme.TEXT, font=theme.MONO, height=32
        )
        self._cmd_entry.pack(side="left", fill="x", expand=True, padx=(0, 4), pady=4)
        self._cmd_entry.bind("<Return>", self._run_cmd)
        theme.SmoothButton(
            cmd_row, text="Run", command=self._run_cmd, variant="primary", width=56, height=28, corner_radius=8, font=theme.FONT_S, click_sound=None
        ).pack(side="right", padx=(0, 6), pady=4)

        act_row = ctk.CTkFrame(tf, fg_color="transparent")
        act_row.pack(fill="x", padx=10, pady=(0, 10))
        self._hint_btn = theme.SmoothButton(
            act_row, text="Hint (0/2)", command=self._use_hint, variant="ghost", width=110, height=28, corner_radius=8, font=theme.FONT_S
        )
        self._hint_btn.pack(side="left")
        theme.SmoothButton(
            act_row, text="Reset Kota", command=self._reset_city, variant="ghost", width=100, height=28, corner_radius=8, font=theme.FONT_S
        ).pack(side="right")
        self._tool_frames["terminal"] = tf

        # 2. TAB WEB INSPECTOR
        wf = ctk.CTkFrame(parent, fg_color="transparent")
        url_row = ctk.CTkFrame(wf, fg_color=theme.CARD, corner_radius=10, border_width=1, border_color=theme.LINE)
        url_row.pack(fill="x", padx=10, pady=(0, 6))
        self._url_entry = ctk.CTkEntry(
            url_row, fg_color=theme.FIELD_BG, border_color=theme.LINE_SOFT, text_color=theme.ACCENT, font=theme.MONO, height=30
        )
        self._url_entry.pack(side="left", fill="x", expand=True, padx=(6, 6), pady=6)
        self._url_entry.bind("<Return>", self._load_web_url)
        theme.SmoothButton(
            url_row, text="Muat", command=self._load_web_url, variant="primary", width=62, height=28, corner_radius=8, font=theme.FONT_S
        ).pack(side="right", padx=(0, 6), pady=6)

        self._web_links_bar = ctk.CTkFrame(wf, fg_color="transparent")
        self._web_links_bar.pack(fill="x", padx=10, pady=(0, 6))

        ctk.CTkLabel(wf, text="HTTP HEADERS", text_color=theme.WARN, font=("Segoe UI", 10, "bold"), anchor="w").pack(
            fill="x", padx=12
        )
        self._web_hdr_box = ctk.CTkTextbox(
            wf, height=96, fg_color=theme.TERM_BG, text_color=theme.WARN, font=theme.MONO,
            corner_radius=8, border_width=1, border_color=theme.LINE_SOFT, state="disabled",
        )
        self._web_hdr_box.pack(fill="x", padx=10, pady=(2, 6))

        ctk.CTkLabel(wf, text="HTML / RESPONSE SOURCE", text_color=theme.ACCENT, font=("Segoe UI", 10, "bold"), anchor="w").pack(
            fill="x", padx=12
        )
        self._web_body_box = ctk.CTkTextbox(
            wf, fg_color=theme.TERM_BG, text_color=theme.TEXT, font=theme.MONO,
            corner_radius=8, border_width=1, border_color=theme.LINE_SOFT, wrap="word", state="disabled",
        )
        self._web_body_box.pack(fill="both", expand=True, padx=10, pady=(2, 10))
        self._tool_frames["web"] = wf

        # 3. TAB FILE & LOG EXPLORER
        ff = ctk.CTkFrame(parent, fg_color="transparent")
        ctk.CTkLabel(ff, text="BERKAS & LOG TARGET", text_color=theme.ACCENT, font=("Segoe UI", 10, "bold"), anchor="w").pack(
            fill="x", padx=12, pady=(0, 4)
        )
        self._file_list_bar = ctk.CTkFrame(ff, fg_color="transparent")
        self._file_list_bar.pack(fill="x", padx=10, pady=(0, 6))

        self._file_view = ctk.CTkTextbox(
            ff, fg_color=theme.TERM_BG, text_color=theme.OK, font=theme.MONO,
            corner_radius=10, border_width=1, border_color=theme.LINE, wrap="word", state="disabled",
        )
        self._file_view.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self._tool_frames["files"] = ff

        # 4. TAB FOTO / EXIF / STEGO
        pf = ctk.CTkFrame(parent, fg_color="transparent")
        self._photo_title = ctk.CTkLabel(
            pf, text="BUKTI FOTO TARGET", text_color=theme.ACCENT, font=("Segoe UI", 10, "bold"), anchor="w"
        )
        self._photo_title.pack(fill="x", padx=12, pady=(0, 4))
        self._photo_canvas = tk.Canvas(pf, height=168, bg="#070d18", highlightthickness=1, highlightbackground=theme.LINE)
        self._photo_canvas.pack(fill="x", padx=10, pady=(0, 8))
        pbtns = ctk.CTkFrame(pf, fg_color="transparent")
        pbtns.pack(fill="x", padx=10, pady=(0, 8))
        theme.SmoothButton(
            pbtns, text="Cek Metadata EXIF", command=lambda: self._scan_photo("exif"),
            variant="primary", height=32, corner_radius=8, font=theme.FONT_S,
        ).pack(side="left", fill="x", expand=True, padx=(0, 4))
        theme.SmoothButton(
            pbtns, text="Scan Stego / Strings", command=lambda: self._scan_photo("stego"),
            variant="danger", height=32, corner_radius=8, font=theme.FONT_S,
        ).pack(side="right", fill="x", expand=True, padx=(4, 0))
        self._photo_out = ctk.CTkTextbox(
            pf, fg_color=theme.TERM_BG, text_color=theme.WARN, font=theme.MONO,
            corner_radius=8, border_width=1, border_color=theme.LINE, wrap="word", state="disabled",
        )
        self._photo_out.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self._tool_frames["photo"] = pf

        # 5. TAB DECODER & TOOLS
        df = ctk.CTkFrame(parent, fg_color="transparent")
        ctk.CTkLabel(df, text="INPUT TEKS / SANDI (Base64, Hex, ROT13)", text_color=theme.ACCENT, font=("Segoe UI", 10, "bold"), anchor="w").pack(
            fill="x", padx=12, pady=(2, 4)
        )
        self._dec_in = ctk.CTkTextbox(
            df, height=130, fg_color=theme.TERM_BG, text_color=theme.TEXT, font=theme.MONO,
            corner_radius=8, border_width=1, border_color=theme.LINE, wrap="word",
        )
        self._dec_in.pack(fill="x", padx=10, pady=(0, 8))

        dbtn_row = ctk.CTkFrame(df, fg_color="transparent")
        dbtn_row.pack(fill="x", padx=10, pady=(0, 8))
        for lbl, fn in (("Base64", decode_base64), ("Hex", decode_hex), ("ROT13", decode_rot13), ("SHA256", compute_sha256)):
            theme.SmoothButton(
                dbtn_row, text=lbl, command=lambda f=fn: self._run_decoder(f),
                variant="primary", height=30, corner_radius=8, font=("Segoe UI", 10, "bold"),
            ).pack(side="left", fill="x", expand=True, padx=3)

        ctk.CTkLabel(df, text="HASIL DECODE", text_color=theme.OK, font=("Segoe UI", 10, "bold"), anchor="w").pack(
            fill="x", padx=12, pady=(2, 4)
        )
        self._dec_out = ctk.CTkTextbox(
            df, fg_color=theme.TERM_BG, text_color=theme.OK, font=theme.MONO,
            corner_radius=8, border_width=1, border_color=theme.LINE, wrap="word", state="disabled",
        )
        self._dec_out.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self._tool_frames["decoder"] = df

        self._tool_frames["terminal"].pack(fill="both", expand=True)

    def _switch_tool(self, key: str):
        if key == self._tool_tab:
            return
        self._tool_frames[self._tool_tab].pack_forget()
        self._tool_tab = key
        for k, b in self._tool_btns.items():
            b.set_variant("primary" if k == key else "ghost")
        self._tool_frames[key].pack(fill="both", expand=True)

    # ---------- daftar kota (reusable widgets, tanpa lag) ----------
    def _set_filter(self, diff: str):
        if diff == self._filter:
            return
        self._filter = diff
        for k, b in self._filter_btns.items():
            b.set_variant("primary" if k == diff else "ghost")
        self._apply_city_filter()

    def _captured_map(self) -> dict:
        return self.repo.load_attack_flags() if self.repo else {}

    def _refresh_progress(self):
        caps = self._caps_cache
        total = len(self._cities)
        n = len(caps)
        score = sum(int(v.get("score", 0)) for v in caps.values())
        self._progress_lbl.configure(text=f"Flag Direbut: {n}/{total}  ·  Skor Attack: {score}")
        self._prog_bar.set(n / max(1, total))

    def _city_label(self, city: AttackCity, done: bool) -> str:
        mark = "⚑" if done else "○"
        return f"{mark} #{city.id:02d} {city.name}\n    {city.topic} · {city.difficulty}"

    def _build_city_buttons(self):
        caps = self._caps_cache
        for city in self._cities:
            btn = theme.SmoothButton(
                self._city_scroll,
                text=self._city_label(city, city.id in caps),
                command=lambda c=city: self._select_city(c),
                variant="option",
                height=44,
                corner_radius=8,
                font=("Segoe UI", 9),
                anchor="w",
            )
            btn.pack(fill="x", pady=2, padx=2)
            self._city_btns[city.id] = btn
        self._refresh_progress()

    def _apply_city_filter(self):
        for city in self._cities:
            btn = self._city_btns[city.id]
            if self._filter == "Semua" or city.difficulty == self._filter:
                btn.pack(fill="x", pady=2, padx=2)
            else:
                btn.pack_forget()

    def _update_city_button(self, city_id: int):
        btn = self._city_btns.get(city_id)
        if btn is None:
            return
        city = self._cities[city_id - 1]
        done = city_id in self._caps_cache
        sel = city_id == self._active_city.id
        btn.set_variant("primary" if sel else "option")
        btn.configure(
            text=self._city_label(city, done),
            font=("Segoe UI", 9, "bold" if sel else "normal"),
        )

    # ---------- pemilihan kota & populate Web/File ----------
    def _select_city(self, city: AttackCity):
        old_id = self._prev_city_id
        self._active_city = city
        self._prev_city_id = city.id
        self._session = AttackCitySession(city, self.repo)
        captured = city.id in self._caps_cache

        if old_id is not None and old_id != city.id:
            self._update_city_button(old_id)
        self._update_city_button(city.id)

        self._map_title.configure(text=f"PETA TARGET: #{city.id:02d} {city.name.upper()} ({city.target_ip})")
        diff_col = DIFF_COLORS.get(city.difficulty, theme.WARN)
        self._city_badge.configure(
            text="⚑ TERKUASAI" if captured else f"{city.topic} · {city.difficulty}",
            text_color=theme.OK if captured else diff_col,
        )
        self._avatar.set_character("Sasha" if captured else "MANTIS")
        self._brief_lbl.configure(text=f"{city.brief}  |  Materi: {city.lesson}")
        self._map.set_session(self._session)
        self._render_checklist()
        self._render_photo_scene()

        # Populate Web Inspector links (grid 2 kolom agar tidak pernah terpotong)
        for w in self._web_links_bar.winfo_children():
            w.destroy()
        self._web_links_bar.grid_columnconfigure(0, weight=1)
        self._web_links_bar.grid_columnconfigure(1, weight=1)
        for idx, path in enumerate(city.web_pages):
            theme.SmoothButton(
                self._web_links_bar,
                text=path,
                command=lambda p=path: self._open_web_page(p),
                variant="ghost",
                width=10,
                height=26,
                corner_radius=7,
                font=("Consolas", 9),
            ).grid(row=idx // 2, column=idx % 2, sticky="ew", padx=2, pady=2)
        self._open_web_page("/", play_sound=False)

        # Populate File Explorer list (grid 2 kolom agar semua berkas selalu terlihat)
        for w in self._file_list_bar.winfo_children():
            w.destroy()
        self._file_list_bar.grid_columnconfigure(0, weight=1)
        self._file_list_bar.grid_columnconfigure(1, weight=1)
        first_file = None
        for idx, fname in enumerate(city.files):
            if first_file is None:
                first_file = fname
            theme.SmoothButton(
                self._file_list_bar,
                text=fname,
                command=lambda fn=fname: self._open_file(fn),
                variant="ghost",
                width=10,
                height=26,
                corner_radius=7,
                font=("Consolas", 9),
            ).grid(row=idx // 2, column=idx % 2, sticky="ew", padx=2, pady=2)
        if first_file:
            self._open_file(first_file, play_sound=False)

        # Reset Terminal & Flag
        self._out.configure(state="normal")
        self._out.delete("1.0", "end")
        self._out.configure(state="disabled")
        self._flag_entry.delete(0, "end")
        self._hint_btn.configure(text=f"Hint (0/{MAX_ATTACK_HINTS})", state="normal")

        self._say(f"=== TARGET: {city.name.upper()} ({city.target_ip}) ===", "ok")
        self._say("Selesaikan tahap [WEB], [FILE], [FOTO], [DECODER], & [TERMINAL] untuk menemukan FLAG!", "tg")
        self._say(self._session.goal_text(), "tg")
        theme.sound.play("terminal")

    def _render_checklist(self):
        self._checklist_box.configure(state="normal")
        self._checklist_box.delete("1.0", "end")
        for i, st in enumerate(self._session.city.steps):
            done = i in self._session.completed_steps or self._session.captured
            mark = "✔" if done else "○"
            self._checklist_box.insert("end", f"{mark} {st.goal}\n", "done" if done else "todo")
        self._checklist_box.configure(state="disabled")

    def _render_photo_scene(self):
        p = self._active_city.photo
        self._photo_title.configure(text=f"{p.title} ({p.filename})")
        c = self._photo_canvas
        c.delete("all")
        c.create_rectangle(0, 0, 420, 170, fill="#091325", outline="")
        # Garis scanline CCTV / kamera
        for y in range(8, 168, 12):
            c.create_line(0, y, 420, y, fill="#0f203a")
        if p.scene == "cctv":
            c.create_rectangle(36, 46, 140, 146, fill="#1e293b", outline="#38bdf8", width=1.5)
            c.create_rectangle(160, 28, 280, 146, fill="#1e3a5f", outline="#22d3ee", width=1.5)
            c.create_rectangle(298, 60, 380, 146, fill="#2e1065", outline="#a78bfa", width=1.5)
            for rx in (52, 86, 178, 212, 246, 314, 344):
                for ry in (64, 92, 118):
                    c.create_rectangle(rx, ry, rx + 16, ry + 12, fill="#38bdf8", outline="")
        elif p.scene == "server":
            for i, x in enumerate((44, 152, 260)):
                c.create_rectangle(x, 26, x + 84, 148, fill="#111827", outline="#334155", width=2)
                for y in range(38, 138, 18):
                    c.create_rectangle(x + 8, y, x + 76, y + 10, fill="#1f2937", outline="")
                    col = theme.OK if (i + y) % 3 else theme.BAD
                    c.create_oval(x + 12, y + 2, x + 18, y + 8, fill=col, outline="")
        elif p.scene == "aerial":
            c.create_polygon(205, 22, 360, 88, 205, 152, 50, 88, fill="#14332b", outline="#34d399", width=2)
            c.create_line(125, 55, 285, 120, fill="#22d3ee", width=2, dash=(4, 3))
            c.create_line(285, 55, 125, 120, fill="#f87171", width=2, dash=(4, 3))
            c.create_oval(188, 72, 222, 104, outline="#fbbf24", width=2)
        else:
            c.create_rectangle(90, 24, 320, 148, fill="#16213a", outline="#22d3ee", width=2)
            c.create_oval(112, 48, 168, 104, fill="#0b1526", outline="#38bdf8", width=2)
            c.create_text(140, 76, text="ID", fill="#38bdf8", font=("Segoe UI", 14, "bold"))
            c.create_text(242, 62, text=self._active_city.name.upper(), fill="#f8fafc", font=("Segoe UI", 10, "bold"))
            c.create_text(242, 86, text=self._active_city.target_ip, fill="#34d399", font=("Consolas", 10))
            c.create_text(242, 112, text=p.author, fill="#94a3b8", font=("Consolas", 9))
        # Overlay REC & GPS
        c.create_oval(12, 10, 20, 18, fill="#ef4444", outline="")
        c.create_text(26, 14, text=f"REC · {p.gps}", anchor="w", fill="#f8fafc", font=("Consolas", 8, "bold"))
        self._photo_out.configure(state="normal")
        self._photo_out.delete("1.0", "end")
        self._photo_out.insert("end", "Klik 'Cek Metadata EXIF' atau 'Scan Stego / Strings' untuk menganalisis foto ini.")
        self._photo_out.configure(state="disabled")

    def _scan_photo(self, mode: str):
        text, unlocked = self._session.inspect_photo(mode)
        self._photo_out.configure(state="normal")
        self._photo_out.delete("1.0", "end")
        self._photo_out.insert("end", text)
        self._photo_out.configure(state="disabled")
        theme.sound.play("attack" if unlocked else "investigate")
        if unlocked:
            self._say(f"[✔ FOTO] {unlocked}", "ok")
        self._render_checklist()
        self._map.refresh()

    def _reset_city(self):
        self._select_city(self._active_city)

    # ---------- Web Inspector & File Explorer & Decoder ----------
    def _load_web_url(self, _e=None):
        raw = self._url_entry.get().strip()
        if "://" in raw:
            parts = raw.split("/", 3)
            path = "/" + parts[3] if len(parts) > 3 else "/"
        else:
            path = raw or "/"
        self._open_web_page(path)

    def _open_web_page(self, path: str, play_sound: bool = True):
        ip = self._active_city.target_ip
        norm = path if path.startswith("/") else "/" + path
        self._url_entry.delete(0, "end")
        self._url_entry.insert(0, f"http://{ip}{norm}")
        page, unlocked = self._session.inspect_web(norm, record=play_sound)
        self._web_hdr_box.configure(state="normal")
        self._web_hdr_box.delete("1.0", "end")
        self._web_body_box.configure(state="normal")
        self._web_body_box.delete("1.0", "end")
        if page is None:
            self._web_hdr_box.insert("end", "HTTP/1.1 404 Not Found")
            self._web_body_box.insert("end", f"Endpoint {norm} tidak ditemukan di {ip}.")
        else:
            hdrs = f"HTTP/1.1 {page.status}\n" + "\n".join(f"{k}: {v}" for k, v in page.headers.items())
            self._web_hdr_box.insert("end", hdrs)
            self._web_body_box.insert("end", page.body)
            if play_sound:
                theme.sound.play("attack" if unlocked else "investigate")
                if unlocked:
                    self._say(f"[✔ WEB] {unlocked}", "ok")
                self._render_checklist()
                self._map.refresh()
        self._web_hdr_box.configure(state="disabled")
        self._web_body_box.configure(state="disabled")

    def _open_file(self, fname: str, play_sound: bool = True):
        content, unlocked = self._session.inspect_file(fname, record=play_sound)
        self._file_view.configure(state="normal")
        self._file_view.delete("1.0", "end")
        if content is not None:
            self._file_view.insert("end", f"=== {fname} ===\n\n{content}")
            if play_sound:
                theme.sound.play("attack" if unlocked else "investigate")
                if unlocked:
                    self._say(f"[✔ FILE] {unlocked}", "ok")
                self._render_checklist()
                self._map.refresh()
        self._file_view.configure(state="disabled")

    def _run_decoder(self, fn):
        src = self._dec_in.get("1.0", "end").strip()
        res = fn(src) if src else ""
        self._dec_out.configure(state="normal")
        self._dec_out.delete("1.0", "end")
        self._dec_out.insert("end", res)
        self._dec_out.configure(state="disabled")
        unlocked = self._session.check_decoded(res) if res else None
        theme.sound.play("attack" if unlocked else "term_ok")
        if unlocked:
            self._say(f"[✔ DECODER] {unlocked}", "ok")
            self._render_checklist()
            self._map.refresh()

    # ---------- Terminal & Submit Flag ----------
    def _say(self, text: str, tag: str | None = None):
        self._out.configure(state="normal")
        self._out.insert("end", text + "\n", tag or ())
        self._out.see("end")
        self._out.configure(state="disabled")

    def _use_hint(self):
        _, txt = self._session.use_hint(prefer_kind="terminal")
        self._say(txt, "tg")
        self._hint_btn.configure(
            text=f"Hint ({self._session.hints}/{MAX_ATTACK_HINTS})",
            state="disabled" if self._session.hints >= MAX_ATTACK_HINTS else "normal",
        )

    def _run_cmd(self, _e=None):
        raw = self._cmd_entry.get().strip()
        self._cmd_entry.delete(0, "end")
        if not raw:
            return
        self._say(f"$ {raw}", "tc")
        kind, out, next_goal = self._session.submit_command(raw)
        if kind == "wrong":
            theme.sound.play("term_err")
            self._say(out, "te")
        elif kind in ("ok", "done"):
            theme.sound.play("attack" if kind == "done" else "term_ok")
            self._say(out, "ok")
            if next_goal:
                self._say(next_goal, "tg")
            self._render_checklist()
            self._map.refresh()
        elif out:
            self._say(out, "tg" if kind == "hint" else "ok")
            self._hint_btn.configure(
                text=f"Hint ({self._session.hints}/{MAX_ATTACK_HINTS})",
                state="disabled" if self._session.hints >= MAX_ATTACK_HINTS else "normal",
            )
            self._render_checklist()
            self._map.refresh()

    def _submit_flag(self, _e=None):
        raw_flag = self._flag_entry.get().strip()
        if not raw_flag:
            return
        ok, msg, _pts = self._session.submit_flag(raw_flag)
        if ok:
            self._caps_cache = self._captured_map()
            theme.sound.play("win")
            self._say(f"[SUCCESS] {msg}", "ok")
            self._avatar.set_character("Sasha")
            self._brief_lbl.configure(text=msg)
            self._city_badge.configure(text="⚑ TERKUASAI", text_color=theme.OK)
            self._render_checklist()
            self._map.refresh()
            self._update_city_button(self._active_city.id)
            self._refresh_progress()
        else:
            theme.sound.play("term_err")
            self._say(f"[GAGAL] {msg}", "te")
