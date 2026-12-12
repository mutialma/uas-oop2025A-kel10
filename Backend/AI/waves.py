"""Pembentuk jadwal gelombang serangan harian."""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import List, Optional

from Backend.Model.defenses import DefenseManager
from .strategy import (AdaptInfo, AdaptiveStrategy, KillChainStrategy,
                       MantisStrategy, RandomStrategy)

DAY_LENGTH = 30


@dataclass
class WaveSpec:
    start: int
    duration: int
    type: str = "scan"
    target: str = "portal"
    ip: str = ""
    confidence: int = 70
    legit: bool = False


@dataclass
class WaveSchedule:
    waves: List[WaveSpec] = field(default_factory=list)
    adapt: Optional[AdaptInfo] = None


class WaveGenerator:
    """Menyusun waktu kejadian, lalu menyerahkan pemilihan jenis ke strategi aktif."""

    def __init__(self, rng: random.Random = None, strategy: MantisStrategy = None):
        self._rng = rng or random.Random()
        self._override = strategy

    def set_strategy(self, strategy: Optional[MantisStrategy]) -> None:
        self._override = strategy

    def _choose_strategy(self, day: int, sequential: bool) -> MantisStrategy:
        if self._override is not None:
            return self._override
        if sequential:
            return KillChainStrategy()
        return AdaptiveStrategy() if day >= 2 else RandomStrategy()

    def generate(self, day: int, attack_types: List[str], sequential: bool,
                 final_chapter: bool, defenses: DefenseManager) -> WaveSchedule:
        rng = self._rng
        n = min(12, 3 + (day + 2) // 3 + (1 if day == 30 else 0))
        used = set()
        waves: List[WaveSpec] = []
        for _ in range(n):
            while True:
                st = 2 + rng.randrange(DAY_LENGTH - 12)
                if st not in used:
                    break
            used.add(st)
            waves.append(WaveSpec(start=st, duration=7 + rng.randrange(3)))
        waves.sort(key=lambda w: w.start)
        for w in waves:
            w.ip = f"10.66.{rng.randrange(255)}.{rng.randrange(255)}"
            w.confidence = 70 + rng.randrange(29)
        strategy = self._choose_strategy(day, sequential)
        adapt = strategy.assign(waves, attack_types, defenses, final_chapter, rng)
        if defenses.ids.level >= 1:
            for _ in range(2 if day > 2 else 1):
                while True:
                    st = 3 + rng.randrange(DAY_LENGTH - 10)
                    if st not in used:
                        break
                used.add(st)
                waves.append(WaveSpec(start=st, duration=6, type="legit", target="portal",
                                      ip=f"172.16.{rng.randrange(255)}.{rng.randrange(255)}",
                                      confidence=50 + rng.randrange(26), legit=True))
        return WaveSchedule(waves, adapt)
