"""Pertahanan bertingkat. Defense abstrak; tiap turunan menghitung mitigasinya sendiri."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, List

from Frontend.exceptions import MaxLevelError


class Defense(ABC):
    key = ""
    name = ""
    costs: List[int] = []

    def __init__(self, level: int = 0):
        self._level = 0
        self.set_level(level)

    @property
    def level(self) -> int:
        return self._level

    @property
    def max_level(self) -> int:
        return len(self.costs)

    @property
    def next_cost(self):
        return self.costs[self._level] if self._level < self.max_level else None

    def set_level(self, level: int) -> None:
        self._level = max(0, min(self.max_level, int(level)))

    def upgrade(self) -> int:
        """Naikkan satu level dan kembalikan biayanya (pembayaran ada di DefenseManager)."""
        cost = self.next_cost
        if cost is None:
            raise MaxLevelError(f"{self.name} sudah level maksimum")
        self._level += 1
        return cost

    @abstractmethod
    def mitigation(self, attack_kind: str) -> float:
        """Fraksi kerusakan yang ditahan terhadap jenis serangan tertentu."""


class Firewall(Defense):
    key, name, costs = "fw", "Firewall", [40, 70, 110]
    _coef = {"scan": 0.3, "brute": 0.1, "ddos": 0.15}

    def mitigation(self, attack_kind):
        return self._coef.get(attack_kind, 0.0) * self._level


class RateLimiter(Defense):
    key, name, costs = "rl", "Rate Limiter", [40, 70, 110]
    _coef = {"scan": 0.0, "brute": 0.3, "ddos": 0.2}

    def mitigation(self, attack_kind):
        return self._coef.get(attack_kind, 0.0) * self._level


class IDS(Defense):
    key, name, costs = "ids", "IDS (deteksi)", [30, 60, 100]
    _prob = [0.3, 0.6, 0.8, 0.95]

    def mitigation(self, attack_kind):
        return 0.0

    def detect_probability(self, sense: bool = False) -> float:
        return 1.0 if sense else self._prob[self._level]


class AutoBlock(Defense):
    key, name, costs = "auto", "Auto-Block", [90]

    def mitigation(self, attack_kind):
        return 0.0

    @property
    def enabled(self) -> bool:
        return self._level > 0


class DefenseManager:
    """Mengelola keempat pertahanan dan pembayarannya lewat Treasury."""

    def __init__(self):
        self._defs: Dict[str, Defense] = {d.key: d for d in (Firewall(), RateLimiter(), IDS(), AutoBlock())}

    def __getitem__(self, key: str) -> Defense:
        return self._defs[key]

    def __iter__(self):
        return iter(self._defs.values())

    @property
    def firewall(self) -> Firewall:
        return self._defs["fw"]

    @property
    def rate_limiter(self) -> RateLimiter:
        return self._defs["rl"]

    @property
    def ids(self) -> IDS:
        return self._defs["ids"]

    @property
    def auto_block(self) -> AutoBlock:
        return self._defs["auto"]

    def levels(self) -> Dict[str, int]:
        return {k: d.level for k, d in self._defs.items()}

    def set_levels(self, levels: Dict[str, int]) -> None:
        for k, v in levels.items():
            self._defs[k].set_level(v)

    def mitigation(self, attack_kind: str) -> float:
        return sum(d.mitigation(attack_kind) for d in self._defs.values())

    def purchase(self, key: str, treasury) -> None:
        """Bayar lalu naikkan level; melempar InsufficientCreditsError/MaxLevelError."""
        d = self._defs[key]
        cost = d.next_cost
        if cost is None:
            raise MaxLevelError(f"{d.name} sudah level maksimum")
        treasury.spend(cost)
        d.upgrade()
