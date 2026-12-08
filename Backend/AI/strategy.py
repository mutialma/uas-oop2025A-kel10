"""Pola Strategy: cara MANTIS memilih jenis dan target serangan."""
from __future__ import annotations

import math
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional

from Backend.Model.defenses import DefenseManager
from Backend.Model.events import ATTACK_KINDS


@dataclass
class AdaptInfo:
    weak: str
    strong: str
    shifted: int


def pick_target(kind: str, final_chapter: bool, rng: random.Random) -> str:
    if kind == "brute":
        return "db"
    if kind == "scan" or final_chapter:
        return rng.choice(["portal", "db", "lamp"])
    return rng.choice(["portal", "lamp"])


class MantisStrategy(ABC):
    """Kontrak: mengisi `type` dan `target` pada daftar WaveSpec."""

    @abstractmethod
    def assign(self, waves: list, attack_types: List[str], defenses: DefenseManager,
               final_chapter: bool, rng: random.Random) -> Optional[AdaptInfo]:
        ...


class RandomStrategy(MantisStrategy):
    def assign(self, waves, attack_types, defenses, final_chapter, rng):
        for w in waves:
            w.type = rng.choice(attack_types)
            w.target = pick_target(w.type, final_chapter, rng)
        return None


class KillChainStrategy(MantisStrategy):
    """Bab Kill Chain: urutan scan, brute force, lalu DDoS sebagai pengalih."""

    def assign(self, waves, attack_types, defenses, final_chapter, rng):
        n = len(waves)
        for i, w in enumerate(waves):
            w.type = attack_types[i * len(attack_types) // n]
            w.target = pick_target(w.type, final_chapter, rng)
        return None


class AdaptiveStrategy(RandomStrategy):
    """Membaca pertahanan pemain lalu mengalihkan ~40% gelombang ke jenis terlemah."""

    GAP = 0.25
    SHIFT = 0.4

    def assign(self, waves, attack_types, defenses, final_chapter, rng):
        super().assign(waves, attack_types, defenses, final_chapter, rng)
        order = sorted(ATTACK_KINDS, key=lambda k: defenses.mitigation(k))
        weak, strong = order[0], order[2]
        if defenses.mitigation(strong) - defenses.mitigation(weak) < self.GAP:
            return None
        cand = [w for w in waves if w.type != weak]
        cand.sort(key=lambda w: w.type != strong)  # jenis terkuat dialihkan lebih dulu
        n = min(len(cand), math.ceil(len(waves) * self.SHIFT))
        for w in cand[:n]:
            w.type = weak
            w.target = pick_target(weak, final_chapter, rng)
        return AdaptInfo(weak, strong, n)
