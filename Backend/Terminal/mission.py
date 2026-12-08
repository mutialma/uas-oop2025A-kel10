"""Data misi terminal."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from .validators import CommandValidator, build_validator


@dataclass
class TerminalStep:
    goal: str
    validator: CommandValidator
    output: str
    why: str
    hint: str
    answer: str

    def fill(self, text: str, ip: str) -> str:
        return text.replace("{ip}", ip)


@dataclass
class TerminalMission:
    title: str
    summary: str
    steps: List[TerminalStep]
    ip_prefix: Optional[str] = None

    @classmethod
    def from_dict(cls, d: dict) -> "TerminalMission":
        steps = [TerminalStep(s["goal"], build_validator(s["ok"]), s["out"], s["why"],
                              s["hint"], s["ans"]) for s in d["steps"]]
        return cls(d["title"], d["summary"], steps, d.get("pre"))
