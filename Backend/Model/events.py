"""Hierarki lalu lintas jaringan: TrafficEvent -> Attack -> PortScan/BruteForce/DDoSFlood,
dan LegitTraffic sebagai sumber false positive."""
from __future__ import annotations

import random
from abc import ABC, abstractmethod


class TrafficEvent(ABC):
    """Satu kejadian lalu lintas yang terlihat oleh sensor jaringan."""

    kind = "event"
    label = "Trafik"
    hostile = False

    def __init__(self, event_id: int, ip: str, target: str, start: int,
                 duration: int, confidence: int):
        self._id = event_id
        self._ip = ip
        self._target = target
        self._start = start
        self._duration = duration
        self._confidence = confidence
        self._left = duration
        self._blocked = False
        self._detected = False
        self._investigated = False
        self._evidence = ""
        self.will_detect = False
        self.detect_at = 0

    # --- properti baca-saja (enkapsulasi) ---
    @property
    def id(self) -> int:
        return self._id

    @property
    def ip(self) -> str:
        return self._ip

    @property
    def target(self) -> str:
        return self._target

    @property
    def start(self) -> int:
        return self._start

    @property
    def duration(self) -> int:
        return self._duration

    @property
    def confidence(self) -> int:
        return self._confidence

    @property
    def left(self) -> int:
        return self._left

    @property
    def blocked(self) -> bool:
        return self._blocked

    @property
    def detected(self) -> bool:
        return self._detected

    @property
    def investigated(self) -> bool:
        return self._investigated

    @property
    def evidence(self) -> str:
        return self._evidence

    @property
    def done(self) -> bool:
        return not self._blocked and self._left <= 0

    @property
    def active(self) -> bool:
        return not self._blocked and self._left > 0

    @property
    def progress(self) -> float:
        """Posisi 0..1 sepanjang jalur menuju target (dipakai peta)."""
        return (self._duration - self._left) / self._duration

    # --- perilaku ---
    def advance(self) -> None:
        if not self._blocked:
            self._left -= 1

    def block(self) -> None:
        self._blocked = True

    def mark_detected(self) -> None:
        self._detected = True

    def investigate(self, rng: random.Random) -> None:
        self._investigated = True
        self._evidence = self.make_evidence(rng)

    @abstractmethod
    def make_evidence(self, rng: random.Random) -> str:
        """Bukti yang tampil setelah pemain memilih Selidiki."""

    def alert_title(self) -> str:
        return self.label


class LegitTraffic(TrafficEvent):
    kind = "legit"
    label = "Trafik warga"

    def alert_title(self) -> str:
        return "Lonjakan trafik tidak biasa"

    def make_evidence(self, rng: random.Random) -> str:
        return (f"{900 + rng.randrange(900)} req/s · {85 + rng.randrange(12)}% transaksi selesai"
                " · browser dan lokasi beragam · jam Festival")


class Attack(TrafficEvent):
    """Serangan nyata. Turunan menentukan kerusakan dasar dan jenis mitigasinya."""

    hostile = True
    base_damage = 1.0
    trust_penalty = 0.1
    needs = ""

    def damage(self, day: int, mitigation: float, multiplier: float = 1.0) -> float:
        scale = 1 + day * 0.12
        return self.base_damage * scale * multiplier * (1 - min(0.9, mitigation))


class PortScan(Attack):
    kind = "scan"
    label = "Port scanning"
    base_damage = 2
    trust_penalty = 0.1
    needs = "Firewall"

    def make_evidence(self, rng):
        return (f"{80 + rng.randrange(120)} port berbeda dalam 3 detik · paket 40 byte"
                " · tanpa sesi lengkap")


class BruteForce(Attack):
    kind = "brute"
    label = "Brute force login"
    base_damage = 4
    trust_penalty = 0.4
    needs = "Rate Limiter"

    def make_evidence(self, rng):
        return (f"{60 + rng.randrange(200)} login gagal beruntun · username berganti-ganti"
                " · satu IP")


class DDoSFlood(Attack):
    kind = "ddos"
    label = "Banjir request (DDoS)"
    base_damage = 6
    trust_penalty = 0.1
    needs = "Rate Limiter dan Firewall"

    def make_evidence(self, rng):
        return (f"{3000 + rng.randrange(7000)} req/s · hanya {5 + rng.randrange(15)}% request"
                " menyelesaikan transaksi · pola identik")


_REGISTRY = {c.kind: c for c in (PortScan, BruteForce, DDoSFlood, LegitTraffic)}
ATTACK_KINDS = ("scan", "brute", "ddos")


def make_event(kind: str, **kwargs) -> TrafficEvent:
    """Pabrik sederhana: membuat event dari string jenisnya."""
    return _REGISTRY[kind](**kwargs)
