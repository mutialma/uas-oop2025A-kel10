"""Misi harian dan tantangan opsional. Syarat ditulis sebagai kode; teksnya dari JSON."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, List

from Backend.Database.data.content_repository import ContentRepository


@dataclass
class Objective:
    text: str
    check: Callable[["GameSession"], bool]  # noqa: F821
    reward: int


_DAILY_RULES = [
    lambda s: s.defenses.firewall.level >= 2,        # Hari 1
    lambda s: s.stats.stopped >= 2,                  # Hari 2
    lambda s: s.stats.terminal_done,                 # Hari 3
    lambda s: s.defenses.firewall.level >= 3,        # Hari 4
    lambda s: s.stats.min_health >= 50,              # Hari 5
    lambda s: s.stats.stopped >= 3,                  # Hari 6
    lambda s: s.defenses.rate_limiter.level >= 1,    # Hari 7
    lambda s: s.trust >= 90,                         # Hari 8
    lambda s: s.stats.terminal_done,                 # Hari 9
    lambda s: s.defenses.ids.level >= 2,             # Hari 10
    lambda s: s.stats.investigations >= 1,           # Hari 11
    lambda s: len(s.stats.types) >= 2,               # Hari 12
    lambda s: s.defenses.rate_limiter.level >= 2,    # Hari 13
    lambda s: s.stats.stopped >= 4,                  # Hari 14
    lambda s: s.stats.min_uptime >= 75,              # Hari 15
    lambda s: s.stats.investigations >= 2,           # Hari 16
    lambda s: s.defenses.ids.level >= 3,             # Hari 17
    lambda s: s.stats.min_health >= 40,              # Hari 18
    lambda s: len(s.stats.types) >= 3,               # Hari 19
    lambda s: s.stats.stopped >= 5,                  # Hari 20
    lambda s: s.stats.terminal_done,                 # Hari 21
    lambda s: s.defenses.rate_limiter.level >= 3,    # Hari 22
    lambda s: s.trust >= 85,                         # Hari 23
    lambda s: s.stats.min_uptime >= 80,              # Hari 24
    lambda s: s.stats.stopped >= 6,                  # Hari 25
    lambda s: s.stats.investigations >= 2,           # Hari 26
    lambda s: s.stats.min_health >= 35,              # Hari 27
    lambda s: len(s.stats.types) >= 3,               # Hari 28
    lambda s: s.stats.stopped >= 7,                  # Hari 29
    lambda s: s.stats.min_health >= 20,              # Hari 30
]

_CHALLENGE_RULES = [
    lambda s: s.stats.investigations == 0,
    lambda s: s.stats.damage == 0,
    lambda s: s.stats.stopped >= 3,
    lambda s: s.stats.terminal_done and s.stats.hints == 0,
    lambda s: s.treasury.balance >= 60,
    lambda s: s.trust >= 99.5,
    lambda s: s.defenses.auto_block.level == 0,
]

QUEST_REWARD = 15


def build_daily(content: ContentRepository, day: int) -> List[Objective]:
    return [
        Objective(content.daily_quest_text(day), _DAILY_RULES[day - 1], QUEST_REWARD),
        Objective("Tidak salah blokir trafik warga", lambda s: s.stats.false_blocks == 0, QUEST_REWARD),
        Objective("Jaga uptime di atas 70%", lambda s: s.network.uptime() >= 70, QUEST_REWARD),
    ]


def build_challenge(content: ContentRepository, index: int) -> Objective:
    c = content.challenges[index]
    return Objective(c.text, _CHALLENGE_RULES[index], c.reward)


CHALLENGE_COUNT = len(_CHALLENGE_RULES)
