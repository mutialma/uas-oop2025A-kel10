"""Memuat seluruh konten permainan dari berkas JSON (teks tidak ditanam di kode)."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from Frontend.exceptions import ContentError
from Backend.Terminal.mission import TerminalMission

CONTENT_DIR = Path(__file__).parent / "content"
DAYS = 7


@dataclass(frozen=True)
class Chapter:
    name: str
    attack_types: Tuple[str, ...]
    sequential: bool
    say: str
    concept: str
    lesson_intro: str
    lesson_points: Tuple[str, str, str]


@dataclass(frozen=True)
class Quiz:
    question: str
    options: Tuple[str, ...]
    answer: int
    explanation: str


@dataclass(frozen=True)
class StoryBeat:
    title: str
    lines: Tuple[Tuple[str, str], ...]
    mantis: str


@dataclass(frozen=True)
class DecisionOption:
    text: str
    effect: str
    credits: int
    trust: int
    heal: int
    modifier: Optional[Dict[str, float]]
    label: str
    tag: str
    reward: str


@dataclass(frozen=True)
class Decision:
    speaker: str
    question: str
    options: Tuple[DecisionOption, ...]


@dataclass(frozen=True)
class Ending:
    title: str
    lines: Tuple[Tuple[str, str], ...]
    mantis: str


@dataclass(frozen=True)
class ChallengeText:
    text: str
    reward: int


class ContentRepository:
    """Read-only. Day ke-n memakai indeks n-1; cerita dan keputusan memakai n-2."""

    def __init__(self, directory: Path = CONTENT_DIR):
        self._dir = Path(directory)
        self.chapters = [self._chapter(c) for c in self._load("chapters")]
        self.quizzes = [[Quiz(q["question"], tuple(q["options"]), q["answer"], q["explanation"])
                         for q in day] for day in self._load("quizzes")]
        self.story = [StoryBeat(s["title"], tuple(tuple(x) for x in s["lines"]), s["mantis"])
                      for s in self._load("story")]
        self.decisions = [self._decision(d) for d in self._load("decisions")]
        self.endings = [Ending(e["title"], tuple(tuple(x) for x in e["lines"]), e["mantis"])
                        for e in self._load("endings")]
        self.challenges = [ChallengeText(c["text"], c["reward"]) for c in self._load("challenges")]
        self.daily_quests: List[str] = self._load("daily_quests")
        self._missions = self._load("terminal_missions")
        self._validate()

    def _load(self, name: str):
        path = self._dir / f"{name}.json"
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ContentError(f"konten {path.name} tidak dapat dibaca: {exc}") from exc

    @staticmethod
    def _chapter(c: dict) -> Chapter:
        les = c["lesson"]
        return Chapter(c["name"], tuple(c["attack_types"]), c["sequential"], c["say"],
                       c["concept"], les["intro"], tuple(les["points"]))

    @staticmethod
    def _decision(d: dict) -> Decision:
        opts = tuple(DecisionOption(o["text"], o["effect"], o["credits"], o["trust"], o["heal"],
                                    o["modifier"], o["label"], o["tag"], o["reward"])
                     for o in d["options"])
        return Decision(d["speaker"], d["question"], opts)

    def _validate(self) -> None:
        if len(self._missions) != DAYS or len(self.quizzes) != DAYS or len(self.daily_quests) != DAYS:
            raise ContentError("konten harus berisi 7 hari")
        if len(self.story) != DAYS - 1 or len(self.decisions) != DAYS - 1:
            raise ContentError("cerita dan keputusan harus 6 buah (hari 2-7)")

    # --- akses ---
    @staticmethod
    def chapter_index(day: int) -> int:
        return 0 if day <= 2 else 1 if day == 3 else 2 if day <= 5 else 3 if day == 6 else 4

    def chapter(self, day: int) -> Chapter:
        return self.chapters[self.chapter_index(day)]

    def quizzes_for(self, day: int) -> List[Quiz]:
        return self.quizzes[day - 1]

    def missions_for(self, day: int) -> List[TerminalMission]:
        return [TerminalMission.from_dict(m) for m in self._missions[day - 1]]

    def story_for(self, day: int) -> Optional[StoryBeat]:
        return self.story[day - 2] if 2 <= day <= DAYS else None

    def decision_for(self, day: int) -> Optional[Decision]:
        return self.decisions[day - 2] if 2 <= day <= DAYS else None

    def daily_quest_text(self, day: int) -> str:
        return self.daily_quests[day - 1]
