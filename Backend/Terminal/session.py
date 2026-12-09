"""Sesi interaktif satu misi terminal."""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Optional

from .mission import TerminalMission, TerminalStep
from .validators import normalize

HELP_TEXT = ("Ketik command sesuai misi. Perintah bantu: hint (petunjuk, maks 2x), "
             "skip (lewati dan lihat jawaban).")
MAX_HINTS = 2


@dataclass
class CommandResult:
    kind: str            # ok | wrong | hint | help | skip
    text: str = ""
    next_goal: str = ""
    finished: bool = False
    completed: bool = False


class TerminalSession:
    def __init__(self, mission: TerminalMission, rng: random.Random = None):
        rng = rng or random.Random()
        prefix = mission.ip_prefix or "10.66"
        self._mission = mission
        self._ip = f"{prefix}.{rng.randrange(255)}.{rng.randrange(255)}"
        self._index = 0
        self._hints = 0
        self._finished = False
        self._completed = False

    @property
    def mission(self) -> TerminalMission:
        return self._mission

    @property
    def ip(self) -> str:
        return self._ip

    @property
    def hints(self) -> int:
        return self._hints

    @property
    def finished(self) -> bool:
        return self._finished

    @property
    def completed(self) -> bool:
        return self._completed

    @property
    def step(self) -> TerminalStep:
        return self._mission.steps[self._index]

    @property
    def total(self) -> int:
        return len(self._mission.steps)

    def goal_text(self) -> str:
        s = self.step
        return f"[Misi {self._index + 1}/{self.total}] {s.fill(s.goal, self._ip)}"

    def hint(self) -> CommandResult:
        if self._hints >= MAX_HINTS:
            return CommandResult("hint", f"Batas hint tercapai (maksimal {MAX_HINTS} kali).")
        self._hints += 1
        return CommandResult("hint", "Hint: " + self.step.fill(self.step.hint, self._ip))

    def skip(self) -> CommandResult:
        self._finished = True
        return CommandResult("skip", finished=True)

    def submit(self, raw: str) -> CommandResult:
        raw = " ".join(raw.split())
        if raw == "help":
            return CommandResult("help", HELP_TEXT)
        if raw == "hint":
            return self.hint()
        if raw == "skip":
            return self.skip()
        step = self.step
        if step.validator.matches(normalize(raw), self._ip):
            out = step.fill(step.output, self._ip)
            self._index += 1
            if self._index >= self.total:
                self._finished = self._completed = True
                return CommandResult("ok", out, finished=True, completed=True)
            return CommandResult("ok", out, next_goal=self.goal_text())
        return CommandResult("wrong", "Command belum sesuai misi. Ketik hint untuk petunjuk.")

    def bonus_credits(self) -> int:
        if not self._completed:
            return 0
        return max(0, 40 - 20 * self._hints)

    def review(self):
        """Daftar (tujuan, jawaban, alasan) untuk layar Review Materi."""
        return [(s.fill(s.goal, self._ip), s.fill(s.answer, self._ip), s.why)
                for s in self._mission.steps]
