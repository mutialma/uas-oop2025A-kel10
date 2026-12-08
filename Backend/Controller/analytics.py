"""Perekam analitik harian: garis waktu serangan dan wawasan untuk layar Debrief."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Set

LABEL = {"scan": "Port scanning", "brute": "Brute force login", "ddos": "Banjir request (DDoS)",
         "legit": "Trafik warga"}


@dataclass
class EventRecord:
    id: int
    kind: str
    legit: bool
    target: str
    start: int
    duration: int
    detected_at: Optional[int] = None
    blocked_at: Optional[int] = None
    auto: bool = False
    ended_at: Optional[int] = None
    damage: float = 0.0


@dataclass
class DayStats:
    attacks: int = 0
    stopped: int = 0
    mitigated: int = 0
    false_blocks: int = 0
    damage: float = 0.0
    types: Set[str] = field(default_factory=set)
    min_health: float = 100.0
    investigations: int = 0
    hints: int = 0
    terminal_done: bool = False
    min_uptime: int = 100
    uptime_series: List[int] = field(default_factory=list)
    trust_series: List[int] = field(default_factory=list)


class AnalyticsRecorder:
    def __init__(self):
        self.stats = DayStats()
        self.records: List[EventRecord] = []
        self._by_id = {}

    def open(self, event, t: int) -> None:
        rec = EventRecord(event.id, event.kind, not event.hostile, event.target, t, event.duration)
        self.records.append(rec)
        self._by_id[event.id] = rec
        if event.hostile:
            self.stats.attacks += 1

    def detected(self, event, t):
        self._by_id[event.id].detected_at = t

    def blocked(self, event, t, auto):
        r = self._by_id[event.id]
        r.blocked_at, r.auto, r.ended_at = t, auto, t
        if r.legit:
            self.stats.false_blocks += 1
        else:
            self.stats.stopped += 1
            self.stats.types.add(r.kind)

    def finished(self, event, t):
        r = self._by_id[event.id]
        r.ended_at = t
        if not r.legit:
            self.stats.mitigated += 1

    def damaged(self, event, amount):
        self._by_id[event.id].damage += amount
        self.stats.damage += amount

    def sample(self, network, trust):
        s = self.stats
        up = network.uptime()
        s.min_health = min(s.min_health, network.min_health())
        s.min_uptime = min(s.min_uptime, up)
        s.uptime_series.append(up)
        s.trust_series.append(round(trust))

    def insights(self, service_names) -> List[str]:
        """Kalimat analisis (teks biasa) berdasarkan rekaman hari ini."""
        E = self.records
        R = [r for r in E if not r.legit]
        det = [r for r in R if r.detected_at is not None]
        blk = [r for r in R if r.blocked_at is not None and r.detected_at is not None]
        miss = [r for r in R if r.detected_at is None]
        fb = [r for r in E if r.legit and r.blocked_at is not None]
        worst = max(R, key=lambda r: r.damage, default=None)
        up = self.stats.uptime_series
        out = []
        rt = sum(r.blocked_at - r.detected_at for r in blk) / len(blk) if blk else None
        resp = (f"Waktu respons rata-rata {rt:.1f} detik setelah alert muncul."
                if rt is not None else "Belum ada serangan yang kamu blokir.")
        out.append(f"Terdeteksi {len(det)} dari {len(R)} serangan. {resp}")
        if miss:
            out.append(f"{len(miss)} serangan tidak pernah memunculkan alert, jadi tidak bisa kamu "
                       "tangani. Naikkan level IDS agar serangan lebih cepat terlihat.")
        if worst and worst.damage >= 1:
            if worst.detected_at is None:
                why = "Serangan ini tidak terdeteksi sama sekali."
            elif worst.blocked_at is None:
                why = f"Alert muncul di detik {worst.detected_at} tetapi tidak kamu tindak."
            else:
                why = (f"Alert muncul di detik {worst.detected_at} dan diblokir di detik "
                       f"{worst.blocked_at}. Respons lebih cepat mengurangi kerusakan.")
            out.append(f"Kerusakan terbesar: {LABEL[worst.kind]} ke {service_names[worst.target]} "
                       f"({round(worst.damage)} poin kesehatan). {why}")
        if fb:
            extra = " (termasuk oleh Auto-Block)" if any(r.auto for r in fb) else ""
            out.append(f"Kamu memblokir trafik warga {len(fb)} kali{extra}. Pakai Selidiki: trafik "
                       "sah beragam dan transaksinya selesai.")
        mn = min(up) if up else 100
        at = up.index(mn) + 1 if up else 0
        sla = "di bawah batas SLA 70%" if mn < 70 else "masih di atas batas SLA 70%"
        out.append(f"Uptime terendah {mn}% pada detik {at}, {sla}.")
        return out
