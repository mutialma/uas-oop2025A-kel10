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
    lambda s: s.defenses.firewall.level >= 2,
    lambda s: s.defenses.firewall.level >= 3,
    lambda s: s.defenses.rate_limiter.level >= 1,
    lambda s: s.defenses.ids.level >= 2,
    lambda s: s.defenses.rate_limiter.level >= 2,
    lambda s: len(s.stats.types) >= 3,
    lambda s: s.stats.min_health >= 20,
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
