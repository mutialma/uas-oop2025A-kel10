"""Rumus skor, bintang, dan pemilihan akhir cerita."""
from typing import Dict


def score(uptime: int, trust: float, levels: Dict[str, int]) -> int:
    base = (levels["fw"] + levels["rl"] + levels["ids"]) / 9 * 25 + levels["auto"] * 5
    return round(uptime * 0.4 + trust * 0.3 + base)


def stars_for(uptime: int, trust: float) -> int:
    if uptime >= 80 and trust >= 80:
        return 3
    if uptime >= 50 and trust >= 50:
        return 2
    return 1


def ending_index(average_stars: float) -> int:
    return 0 if average_stars >= 2.7 else 1 if average_stars >= 1.8 else 2
