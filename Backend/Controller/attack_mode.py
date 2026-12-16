"""Engine Mode Attack (CTF · 30 Kota): misi multi-tahap (Web, File, Foto/EXIF, Decoder, Terminal)."""
from __future__ import annotations

import base64
import codecs
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from Backend.Database.data.content_repository import CONTENT_DIR
from Backend.Database.data.repository import SaveRepository

ATTACK_CITIES_PATH = CONTENT_DIR / "attack_cities.json"
MAX_ATTACK_HINTS = 2
DIFF_POINTS = {"Mudah": 100, "Menengah": 150, "Sulit": 200, "Ahli": 300}


@dataclass(frozen=True)
class AttackStep:
    kind: str                 # "web" | "file" | "photo" | "decoder" | "terminal"
    goal: str
    hint: str
    answer: str
    tokens: Tuple[str, ...]
    output: str
    why: str
    target: str = ""          # path web, nama file, "exif"/"stego", atau flag/kata kunci decoder


@dataclass(frozen=True)
class WebPage:
    path: str
    status: str
    headers: Dict[str, str]
    body: str


@dataclass(frozen=True)
class PhotoArtifact:
    filename: str
    title: str
    scene: str                # "cctv" | "server" | "aerial" | "badge"
    camera: str
    gps: str
    author: str
    exif_comment: str
    stego_data: str


@dataclass(frozen=True)
class AttackCity:
    id: int
    name: str
    topic: str
    difficulty: str
    target_ip: str
    brief: str
    lesson: str
    flag: str
    steps: Tuple[AttackStep, ...]
    web_pages: Dict[str, WebPage]
    files: Dict[str, str]
    photo: PhotoArtifact


def decode_base64(text: str) -> str:
    try:
        return base64.b64decode(text.strip().encode("utf-8")).decode("utf-8", errors="replace")
    except Exception as exc:
        return f"Gagal decode Base64: {exc}"


def decode_hex(text: str) -> str:
    try:
        cleaned = "".join(text.split())
        return bytes.fromhex(cleaned).decode("utf-8", errors="replace")
    except Exception as exc:
        return f"Gagal decode Hex: {exc}"


def decode_rot13(text: str) -> str:
    return codecs.decode(text, "rot_13")


def compute_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _build_artifacts(c: dict) -> Tuple[Dict[str, WebPage], Dict[str, str], PhotoArtifact]:
    """Bangun simulasi halaman web, berkas/log, dan foto EXIF/Stego realistis tiap kota."""
    cid = int(c["id"])
    name = c["name"]
    ip = c["target_ip"]
    topic = c["topic"]
    flag = c["flag"]
    b64_flag = base64.b64encode(flag.encode("utf-8")).decode("ascii")
    hex_flag = flag.encode("utf-8").hex()
    rot_flag = codecs.encode(flag, "rot_13")
    slug = name.lower().replace("kota ", "").replace(" ", "_")

    home_headers = {
        "Server": f"{slug.title()}Grid/2.4",
        "Content-Type": "text/html; charset=utf-8",
        "X-Node-IP": ip,
        "X-Topic": topic,
    }
    home_body = (
        f"<!DOCTYPE html>\n<html>\n<head><title>Portal {name}</title></head>\n<body>\n"
        f"  <h1>Sistem Layanan Publik {name}</h1>\n"
        f"  <p>Host: {ip} | Modul: {topic}</p>\n"
        f"  <p>Status gateway: AKTIF. Periksa endpoint web, berkas log, dan bukti foto EXIF.</p>\n"
        f"</body>\n</html>"
    )
    robots_body = "User-agent: *\nDisallow: /internal/\nDisallow: /backup/\n# Cek juga tab File & Log serta Foto / EXIF"
    status_body = json.dumps({"city": name, "ip": ip, "topic": topic, "services": ["http", "ssh", "metrics"]}, indent=2)

    pages: Dict[str, WebPage] = {
        "/": WebPage("/", "200 OK", dict(home_headers), home_body),
        "/robots.txt": WebPage("/robots.txt", "200 OK", {"Content-Type": "text/plain"}, robots_body),
        "/status": WebPage("/status", "200 OK", {"Content-Type": "application/json"}, status_body),
    }

    files: Dict[str, str] = {
        "catatan_intel.txt": (
            f"Target   : {name} ({ip})\n"
            f"Topik    : {topic}\n"
            f"Kesulitan: {c['difficulty']}\n"
            f"Ringkasan: {c['brief']}\n\n"
            f"Petunjuk: Ikuti daftar tahap misi (Web, File & Log, Foto/EXIF, Decoder, Terminal)."
        ),
        "access.log": (
            f"2026-12-16 08:10:02 {ip} GET / 200 OK\n"
            f"2026-12-16 08:11:15 {ip} GET /robots.txt 200 OK\n"
            f"2026-12-16 08:12:41 {ip} GET /status 200 OK\n"
        ),
    }

    scenes = ("cctv", "server", "aerial", "badge")
    scene = scenes[cid % len(scenes)]
    exif_comment = f"Arsip dokumentasi {name} · Host {ip} · Modul {topic}"
    stego_data = f"[LSB/Strings] Node={slug} | Integrity=OK | Ref=Cek endpoint /status atau berkas log."

    if cid == 1:
        pages["/banner.txt"] = WebPage(
            "/banner.txt", "200 OK", {"Content-Type": "text/plain"},
            f"=== ARUNIKA GATEWAY ===\nStatus: ONLINE\nCaptured: {flag}",
        )
        exif_comment = f"Foto Gerbang Arunika · endpoint banner aktif di /banner.txt"
    elif cid == 2:
        files["dns_zone.txt"] = f"lentera.grid. 300 IN A {ip}\nlentera.grid. 300 IN TXT \"{flag}\"\n"
        exif_comment = "Menara DNS Lentera · lihat catatan TXT pada dns_zone.txt"
    elif cid == 3:
        pages["/status"] = WebPage(
            "/status", "200 OK", {"Content-Type": "application/json", "X-Port": "8080"},
            json.dumps({"city": "Pelabuhan", "port": 8080, "flag": flag}, indent=2),
        )
        exif_comment = "CCTV Dermaga Pelabuhan · layanan status berjalan di port 8080 (/status)"
    elif cid == 4:
        h = dict(home_headers)
        h["X-City-Flag"] = flag
        pages["/"] = WebPage("/", "200 OK", h, home_body)
        exif_comment = "Foto Server Pasar · periksa HTTP Header X-City-Flag pada halaman /"
    elif cid == 5:
        pages["/robots.txt"] = WebPage(
            "/robots.txt", "200 OK", {"Content-Type": "text/plain"},
            "User-agent: *\nDisallow: /arsip-rahasia/flag.txt\n",
        )
        pages["/arsip-rahasia/flag.txt"] = WebPage(
            "/arsip-rahasia/flag.txt", "200 OK", {"Content-Type": "text/plain"}, flag,
        )
    elif cid == 6:
        pages["/"] = WebPage(
            "/", "200 OK", home_headers,
            home_body.replace("</body>", f"  <!-- debug note: {flag} -->\n</body>"),
        )
    elif cid in (7, 8, 9):
        fname = ".rahasia_kota" if cid == 7 else "peti_09.txt" if cid == 9 else "rak4_flag.txt"
        files[fname] = f"# Berkas ditemukan pada direktori {name}\nkode={flag}\n"
        stego_data = f"[Stego] Berkas tersembunyi terdeteksi: {fname} -> {flag}"
    elif cid in (10, 11, 12):
        files["access.log"] += (
            f"2026-12-16 09:11:04 {ip} ERROR node7 {flag}\n"
            f"2026-12-16 09:11:05 {ip} GET /api/token?note={flag} 200 OK\n"
        )
        exif_comment = f"Kamera Ruang Log {name} · anomali tercatat pukul 09:11 di access.log"
    elif cid == 13:
        files["sandi.b64"] = f"# Dekode Base64 ini di tab Decoder atau Terminal (base64 -d)\n{b64_flag}\n"
        exif_comment = f"Kartu Akses Sandi · Base64={b64_flag}"
    elif cid == 14:
        files["rot13.txt"] = f"# Teks disamarkan dengan ROT13 (gunakan tab Decoder -> ROT13)\n{rot_flag}\n"
        exif_comment = f"Foto Papan Kode · ROT13={rot_flag}"
    elif cid == 15:
        files["pesan.hex"] = f"# Ubah Hex ke ASCII (gunakan tab Decoder -> Hex)\n{hex_flag}\n"
        stego_data = f"[Hex Embedded] {hex_flag}"
    elif cid in (16, 17, 18):
        pages["/info"] = WebPage(
            "/info", "200 OK", {"Content-Type": "text/plain", "X-Internal-Port": "9090"},
            f"Service: {name}-Metrics | Token: {flag}",
        )
        files["services.txt"] = (
            f"LISTEN 0.0.0.0:22 sshd\nLISTEN 0.0.0.0:80 nginx\nLISTEN 0.0.0.0:9090 internal-metrics\n"
            f"worker --host={ip} --token={flag}\n"
        )
        exif_comment = f"Foto Rak Server {name} · port internal 9090 aktif (/info)"
    elif cid in (19, 20, 21):
        files["segel_lama.conf"] = "mode=standar\nport=443\naudit=off\n"
        files["segel_baru.conf"] = f"mode=audit\nport=443\naudit=on # {flag}\n"
        files["checksums.sha256"] = f"{compute_sha256(flag)}  brankas.txt\n"
        exif_comment = f"Bukti Segel Digital {name} · bandingkan segel_lama.conf dan segel_baru.conf"
    elif cid in (22, 23, 24):
        files["crontab.txt"] = "*/5 * * * * root /usr/local/bin/cek_kunci.sh\n"
        files["cek_kunci.sh"] = f"#!/bin/sh\n# Audit konfigurasi {name}\nAPP_CITY_FLAG={flag}\n"
        stego_data = f"[Audit EXIF] Cron aktif -> cek_kunci.sh | Flag={flag}"
    elif cid in (25, 26, 27):
        files["dump_strings.txt"] = (
            "ELF..header..symtab..init_grid\n"
            f"TX-TELEMETRY: {flag}\n"
            "end_of_stream\n"
        )
        stego_data = f"[Stego Telemetry] Payload tersembunyi di foto: {flag}"
    elif cid == 28:
        h = dict(home_headers)
        h["X-Backup-Path"] = "/backup/token.b64"
        pages["/"] = WebPage("/", "200 OK", h, home_body)
        pages["/backup/token.b64"] = WebPage(
            "/backup/token.b64", "200 OK", {"Content-Type": "text/plain"}, b64_flag
        )
        files["token.b64"] = f"{b64_flag}\n"
        stego_data = f"[Benteng Stego] Header X-Backup-Path -> /backup/token.b64 ({b64_flag})"
    elif cid == 29:
        files["citadel.log"] = f"2026-12-16 14:00:00 LISTEN :8443\nHEX_FLAG={hex_flag}\n"
        files["citadel.hex"] = f"{hex_flag}\n"
        exif_comment = f"Citadel Aerial Cam · HEX={hex_flag}"
    elif cid == 30:
        files["dns_blackout.txt"] = "blackout.grid. 60 IN TXT \"vault=/opt/blackout.bin\"\n"
        files["master.b64"] = f"{b64_flag}\n"
        pages["/status"] = WebPage(
            "/status", "200 OK", {"Content-Type": "application/json", "X-Master-Hint": "Cek Foto EXIF & master.b64"},
            json.dumps({"city": "Kota Blackout", "stage": "FINAL BOSS", "encoded_hint": b64_flag}, indent=2),
        )
        stego_data = f"[MASTER STEGO] Base64={b64_flag}"

    photo = PhotoArtifact(
        filename=f"bukti_{slug}.jpg",
        title=f"Bukti Visual · {name}",
        scene=scene,
        camera=f"ArunikaCam-X{10 + (cid % 9)} (ISO {100 * (1 + cid % 4)})",
        gps=f"-6.{100 + cid} S, 106.{800 + cid} E",
        author=f"unit-intel-{slug}",
        exif_comment=exif_comment,
        stego_data=stego_data,
    )
    return pages, files, photo


def _build_mixed_steps(c: dict, pages: Dict[str, WebPage], files: Dict[str, str], photo: PhotoArtifact) -> Tuple[AttackStep, ...]:
    """Bangun 3-4 tahap misi bervariasi (Web, File, Foto/EXIF, Decoder, Terminal) tiap kota."""
    cid = int(c["id"])
    flag = c["flag"]
    steps: List[AttackStep] = []

    # 1. Tambahkan tahap investigasi non-terminal (Web / File / Foto) sesuai karakteristik kota
    if cid in (1, 3, 4, 5, 6, 16, 18, 28, 30):
        web_target = (
            "/banner.txt" if "/banner.txt" in pages
            else "/arsip-rahasia/flag.txt" if "/arsip-rahasia/flag.txt" in pages
            else "/backup/token.b64" if "/backup/token.b64" in pages
            else "/info" if "/info" in pages
            else "/status" if cid in (3, 30)
            else "/"
        )
        steps.append(AttackStep(
            kind="web",
            goal=f"[WEB] Buka tab Web Inspector dan periksa endpoint {web_target} (cek Header & Source HTML).",
            hint=f"Pindah ke tab 'Web', lalu klik tombol {web_target} atau ketik {web_target} di URL bar.",
            answer=web_target,
            tokens=(web_target.lower(),),
            output=f"Endpoint {web_target} berhasil diinspeksi!",
            why="Memeriksa header HTTP, robots.txt, dan source HTML sering mengungkap celah informasi.",
            target=web_target,
        ))
    else:
        steps.append(AttackStep(
            kind="web",
            goal="[WEB] Buka tab Web Inspector dan periksa halaman /robots.txt atau /status target.",
            hint="Pindah ke tab 'Web', lalu klik tombol /robots.txt atau /status.",
            answer="/robots.txt",
            tokens=("/robots.txt", "/status"),
            output="Inspeksi web awal selesai.",
            why="Recon web membantu memetakan endpoint dan konfigurasi server target.",
            target="/robots.txt|/status",
        ))

    # 2. Tahap File & Log
    special_files = [fn for fn in files if fn != "catatan_intel.txt"]
    file_target = special_files[-1] if special_files else "access.log"
    steps.append(AttackStep(
        kind="file",
        goal=f"[FILE] Buka tab File lalu analisis isi berkas {file_target}.",
        hint=f"Buka tab 'File' di sebelah kanan, lalu klik tombol berkas '{file_target}'.",
        answer=file_target,
        tokens=(file_target.lower(),),
        output=f"Berkas {file_target} berhasil dianalisis!",
        why="Log akses, konfigurasi, dan berkas cadangan sering menyimpan petunjuk celah keamanan.",
        target=file_target,
    ))

    # 3. Tahap Foto / EXIF / Stego
    photo_mode = "stego" if cid in (7, 8, 9, 15, 22, 23, 24, 25, 26, 27, 28, 30) else "exif"
    mode_lbl = "Scan Stego / Strings" if photo_mode == "stego" else "Cek Metadata EXIF"
    steps.append(AttackStep(
        kind="photo",
        goal=f"[FOTO] Buka tab Foto lalu jalankan '{mode_lbl}' pada {photo.filename}.",
        hint=f"Buka tab 'Foto', lalu klik tombol '{mode_lbl}'.",
        answer=photo_mode,
        tokens=(photo_mode,),
        output=f"Analisis foto ({mode_lbl}) menemukan jejak tersembunyi!",
        why="Metadata EXIF dan string tersembunyi pada berkas gambar sering menjadi media forensik CTF.",
        target=photo_mode,
    ))

    # 4. Tahap Decoder untuk kota berbasis sandi/encoding/gabungan, atau tahap Terminal dari JSON
    if cid in (13, 14, 15, 28, 29, 30):
        algo = "ROT13" if cid == 14 else "Hex" if cid in (15, 29) else "Base64"
        steps.append(AttackStep(
            kind="decoder",
            goal=f"[DECODER] Salin string sandi yang ditemukan lalu dekode dengan {algo} di tab Decoder.",
            hint=f"Salin teks {algo} dari tab File/Foto/Web ke tab 'Decoder', lalu klik tombol '{algo}'.",
            answer=flag,
            tokens=(flag.lower(),),
            output=f"Dekode {algo} berhasil mengungkap FLAG!",
            why=f"Mengenali dan mendekode format {algo} adalah keterampilan dasar CTF.",
            target=flag,
        ))

    # Tambahkan juga tahap command Terminal dari JSON (maks 1-2 tahap agar total 4-5 tahap pas & seru)
    for raw_s in c["steps"][:2]:
        steps.append(AttackStep(
            kind="terminal",
            goal=f"[TERMINAL] {raw_s['goal']}",
            hint=raw_s["hint"],
            answer=raw_s["answer"],
            tokens=tuple(t.lower() for t in raw_s["tokens"]),
            output=raw_s["output"],
            why=raw_s["why"],
            target="terminal",
        ))

    return tuple(steps)


def load_attack_cities(path: Path = ATTACK_CITIES_PATH) -> List[AttackCity]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    cities: List[AttackCity] = []
    for c in raw:
        pages, files, photo = _build_artifacts(c)
        steps = _build_mixed_steps(c, pages, files, photo)
        cities.append(
            AttackCity(
                id=int(c["id"]),
                name=c["name"],
                topic=c["topic"],
                difficulty=c["difficulty"],
                target_ip=c["target_ip"],
                brief=c["brief"],
                lesson=c["lesson"],
                flag=c["flag"],
                steps=steps,
                web_pages=pages,
                files=files,
                photo=photo,
            )
        )
    return cities


class AttackCitySession:
    """Sesi CTF multi-tahap (Web, File, Foto/EXIF, Decoder, Terminal) untuk menaklukkan 1 kota."""

    def __init__(self, city: AttackCity, repo: Optional[SaveRepository] = None):
        self.city = city
        self.repo = repo
        self.completed_steps: set[int] = set()
        self._hint_level: Dict[int, int] = {}
        self.hints: int = 0
        self.flag_revealed: bool = False
        self.web_visited: set[str] = set()
        self.files_opened: set[str] = set()
        self.photo_scanned: set[str] = set()
        self.decoder_solved: bool = False
        self.last_beam_target: Optional[str] = None
        existing = repo.load_attack_flags() if repo else {}
        self.captured: bool = city.id in existing

    @property
    def total_steps(self) -> int:
        return len(self.city.steps)

    @property
    def step_idx(self) -> int:
        return len(self.completed_steps)

    @property
    def next_step(self) -> Optional[AttackStep]:
        for i, st in enumerate(self.city.steps):
            if i not in self.completed_steps:
                return st
        return None

    @property
    def current_step(self) -> Optional[AttackStep]:
        return self.next_step

    @property
    def breach_progress(self) -> float:
        if self.captured:
            return 1.0
        return min(0.95, len(self.completed_steps) / max(1, self.total_steps))

    def _mark_complete(self, idx: int, beam: str) -> None:
        self.completed_steps.add(idx)
        self.last_beam_target = beam
        if len(self.completed_steps) >= self.total_steps:
            self.flag_revealed = True
            self.last_beam_target = "vault"

    def goal_text(self) -> str:
        st = self.next_step
        if st is None:
            return "Semua tahap investigasi selesai! Masukkan FLAG{...} pada kolom Submit Flag."
        return f"[Progres {self.step_idx}/{self.total_steps}] {st.goal}"

    def inspect_web(self, path: str, record: bool = True) -> Tuple[Optional[WebPage], Optional[str]]:
        p = path.strip() or "/"
        if not p.startswith("/"):
            p = "/" + p
        page = self.city.web_pages.get(p)
        unlocked_msg = None
        if page is not None and record:
            self.web_visited.add(p)
            self.last_beam_target = "web"
            for i, st in enumerate(self.city.steps):
                if i not in self.completed_steps and st.kind == "web":
                    targets = [t.strip() for t in st.target.split("|")]
                    if p in targets:
                        self._mark_complete(i, "web")
                        unlocked_msg = st.output
                        break
        return page, unlocked_msg

    def inspect_file(self, filename: str, record: bool = True) -> Tuple[Optional[str], Optional[str]]:
        content = self.city.files.get(filename)
        unlocked_msg = None
        if content is not None and record:
            self.files_opened.add(filename)
            self.last_beam_target = "files"
            for i, st in enumerate(self.city.steps):
                if i not in self.completed_steps and st.kind == "file" and st.target == filename:
                    self._mark_complete(i, "files")
                    unlocked_msg = st.output
                    break
        return content, unlocked_msg

    def inspect_photo(self, mode: str) -> Tuple[str, Optional[str]]:
        p = self.city.photo
        self.photo_scanned.add(mode)
        self.last_beam_target = "files"
        unlocked_msg = None
        for i, st in enumerate(self.city.steps):
            if i not in self.completed_steps and st.kind == "photo" and st.target == mode:
                self._mark_complete(i, "files")
                unlocked_msg = st.output
                break
        if mode == "exif":
            text = (
                f"Berkas  : {p.filename}\n"
                f"Kamera  : {p.camera}\n"
                f"GPS     : {p.gps}\n"
                f"Author  : {p.author}\n"
                f"Comment : {p.exif_comment}"
            )
        else:
            text = f"Hasil Scan Stego / Strings ({p.filename}):\n{p.stego_data}"
        return text, unlocked_msg

    def check_decoded(self, decoded_text: str) -> Optional[str]:
        low = decoded_text.strip().lower()
        for i, st in enumerate(self.city.steps):
            if i not in self.completed_steps and st.kind == "decoder":
                if st.target.lower() in low:
                    self.decoder_solved = True
                    self._mark_complete(i, "vault")
                    return st.output
        return None

    def use_hint(self, prefer_kind: str = "") -> Tuple[str, str]:
        target_idx = None
        if prefer_kind:
            for i, st in enumerate(self.city.steps):
                if i not in self.completed_steps and st.kind == prefer_kind:
                    target_idx = i
                    break
        if target_idx is None:
            for i in range(len(self.city.steps)):
                if i not in self.completed_steps:
                    target_idx = i
                    break
        if target_idx is None:
            return ("hint", f"Semua tahap selesai! Flag kota ini: {self.city.flag}")
        if self.hints >= MAX_ATTACK_HINTS:
            return ("hint", f"Batas hint tercapai (maksimal {MAX_ATTACK_HINTS}x).")

        st = self.city.steps[target_idx]
        lv = self._hint_level.get(target_idx, 0) + 1
        self._hint_level[target_idx] = lv
        self.hints += 1

        if lv == 1:
            if st.kind == "terminal":
                clue = f"Fokus tahap Terminal: {st.goal.replace('[TERMINAL] ', '')} -> {st.hint}"
            else:
                clue = st.hint
        else:
            if st.kind == "terminal":
                clue = f"Jawaban perintah Terminal: {st.answer}"
            else:
                clue = f"Langkah pasti ({st.kind.upper()}): {st.hint} (Target: {st.answer})"
        return ("hint", f"Hint ({self.hints}/{MAX_ATTACK_HINTS}): {clue}")

    def submit_command(self, raw: str) -> Tuple[str, str, str]:
        """Menjalankan command di tab Terminal (bisa menyelesaikan tahap terminal mana pun yang cocok)."""
        cmd = " ".join(raw.strip().split())
        low = cmd.lower()
        if not cmd:
            return ("noop", "", "")
        if low == "help":
            return (
                "help",
                "Perintah bantu: ls, cat <berkas>, hint (maks 2x), atau jalankan command tahap [TERMINAL].",
                "",
            )
        if low == "hint":
            kind, txt = self.use_hint(prefer_kind="terminal")
            return (kind, txt, "")

        # Cek semua tahap terminal yang belum selesai
        for i, st in enumerate(self.city.steps):
            if i not in self.completed_steps and st.kind == "terminal" and all(tok in low for tok in st.tokens):
                out = st.output + f"\n[Materi] {st.why}"
                self._mark_complete(i, "vault" if len(self.completed_steps) + 1 >= self.total_steps else "router")
                if self.flag_revealed:
                    return ("done", out, "Semua tahap selesai! Masukkan FLAG{...} ke kolom Submit Flag.")
                return ("ok", out, self.goal_text())

        # Eksplorasi bebas (ls / cat <file>)
        if low == "ls":
            listing = "  ".join(sorted(self.city.files.keys()))
            self.last_beam_target = "files"
            return ("info", f"Berkas tersedia: {listing}", "")
        if low.startswith("cat "):
            fname = cmd[4:].strip()
            if fname in self.city.files:
                _, msg = self.inspect_file(fname, record=True)
                extra = f"\n[✔] {msg}" if msg else ""
                return ("info", self.city.files[fname] + extra, "")

        if self.next_step is None:
            return ("info", "Semua tahap selesai! Silakan submit FLAG{...} di bawah.", "")
        return ("wrong", "Command belum cocok dengan tahap [TERMINAL]. Cek juga tab Web, File & Log, Foto/EXIF, atau ketik 'hint'.", "")

    def submit_flag(self, submitted: str) -> Tuple[bool, str, int]:
        val = submitted.strip()
        if val != self.city.flag:
            return (False, "Flag salah! Periksa hasil Web, File & Log, Foto/EXIF, Decoder, atau Terminal.", 0)
        base = DIFF_POINTS.get(self.city.difficulty, 100)
        points = max(20, base - self.hints * 20)
        self.captured = True
        self.last_beam_target = "vault"
        if self.repo:
            self.repo.record_attack_flag(self.city.id, {
                "city": self.city.name,
                "topic": self.city.topic,
                "difficulty": self.city.difficulty,
                "flag": self.city.flag,
                "score": points,
                "hints": self.hints,
            })
        return (True, f"Kota {self.city.name} berhasil dikuasai! (+{points} skor Attack)", points)
