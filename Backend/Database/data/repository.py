from __future__ import annotations

import json
import sqlite3
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from Frontend.exceptions import SaveFileError
from Backend.Database.data.content_repository import DAYS


@dataclass
class SaveData:
    day: int = 1
    credits: int = 80
    trust: float = 100.0
    health: Dict[str, float] = field(default_factory=lambda: {"portal": 100, "db": 100, "lamp": 100})
    levels: Dict[str, int] = field(default_factory=lambda: {"fw": 1, "rl": 0, "ids": 1, "auto": 0})
    stars: Dict[str, int] = field(default_factory=dict)
    modifier: Dict[str, object] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    pending: int = 0

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "SaveData":
        base = cls()
        for k in base.to_dict():
            if k in d:
                setattr(base, k, d[k])
        if not 1 <= int(base.day) <= DAYS:
            raise SaveFileError("hari pada berkas simpanan tidak valid")
        base.day = int(base.day)
        return base


class SaveRepository(ABC):
    @abstractmethod
    def load_campaign(self) -> Optional[SaveData]: ...

    @abstractmethod
    def save_campaign(self, data: SaveData) -> None: ...

    @abstractmethod
    def clear_campaign(self) -> None: ...

    @abstractmethod
    def best_stars(self) -> Dict[int, int]: ...

    @abstractmethod
    def record_stars(self, day: int, stars: int) -> None: ...

    def record_history(self, entry: dict) -> None:
        return None

    def load_history(self) -> List[dict]:
        return []

    def record_attack_flag(self, city_id: int, data: dict) -> None:
        return None

    def load_attack_flags(self) -> Dict[int, dict]:
        return {}


class MemorySaveRepository(SaveRepository):
    """Penyimpanan sementara di memori (untuk mode Tamu agar tidak tersimpan setelah logout)."""

    def __init__(self):
        self._campaign: Optional[SaveData] = None
        self._best: Dict[int, int] = {}
        self._history: List[dict] = []
        self._attack_flags: Dict[int, dict] = {}

    def load_campaign(self) -> Optional[SaveData]:
        return SaveData.from_dict(self._campaign.to_dict()) if self._campaign else None

    def save_campaign(self, data: SaveData) -> None:
        self._campaign = SaveData.from_dict(data.to_dict())

    def clear_campaign(self) -> None:
        self._campaign = None

    def best_stars(self) -> Dict[int, int]:
        return dict(self._best)

    def record_stars(self, day: int, stars: int) -> None:
        self._best[day] = max(self._best.get(day, 0), stars)

    def record_history(self, entry: dict) -> None:
        self._history.insert(0, entry)
        self._history = self._history[:50]

    def load_history(self) -> List[dict]:
        return list(self._history)

    def record_attack_flag(self, city_id: int, data: dict) -> None:
        self._attack_flags[int(city_id)] = dict(data)

    def load_attack_flags(self) -> Dict[int, dict]:
        return dict(self._attack_flags)


class JsonSaveRepository(SaveRepository):
    def __init__(self, path: Path):
        self._path = Path(path)

    def _read(self) -> dict:
        if not self._path.exists():
            return {}
        try:
            return json.loads(self._path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise SaveFileError(f"berkas simpanan rusak: {exc}") from exc

    def _write(self, d: dict) -> None:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(json.dumps(d, indent=2), encoding="utf-8")
        except OSError as exc:
            raise SaveFileError(f"gagal menulis simpanan: {exc}") from exc

    def load_campaign(self):
        c = self._read().get("campaign")
        return SaveData.from_dict(c) if c else None

    def save_campaign(self, data):
        d = self._read()
        d["campaign"] = data.to_dict()
        self._write(d)

    def clear_campaign(self):
        d = self._read()
        d.pop("campaign", None)
        self._write(d)

    def best_stars(self):
        return {int(k): v for k, v in self._read().get("best", {}).items()}

    def record_stars(self, day, stars):
        d = self._read()
        best = d.setdefault("best", {})
        best[str(day)] = max(best.get(str(day), 0), stars)
        self._write(d)

    def record_history(self, entry: dict) -> None:
        d = self._read()
        hist = d.setdefault("history", [])
        hist.insert(0, entry)
        d["history"] = hist[:50]
        self._write(d)

    def load_history(self) -> List[dict]:
        return list(self._read().get("history", []))

    def record_attack_flag(self, city_id: int, data: dict) -> None:
        d = self._read()
        flags = d.setdefault("attack_flags", {})
        flags[str(city_id)] = dict(data)
        self._write(d)

    def load_attack_flags(self) -> Dict[int, dict]:
        return {int(k): v for k, v in self._read().get("attack_flags", {}).items()}


class SqliteSaveRepository(SaveRepository):
    def __init__(self, path):
        self._path = str(path)
        try:
            with self._conn() as c:
                c.execute("CREATE TABLE IF NOT EXISTS campaign (id INTEGER PRIMARY KEY CHECK(id=1), body TEXT)")
                c.execute("CREATE TABLE IF NOT EXISTS best (day INTEGER PRIMARY KEY, stars INTEGER)")
                c.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT)")
                c.execute("CREATE TABLE IF NOT EXISTS attack_flags (city_id INTEGER PRIMARY KEY, body TEXT)")
        except sqlite3.Error as exc:
            raise SaveFileError(f"basis data tidak dapat dibuka: {exc}") from exc

    def _conn(self):
        return sqlite3.connect(self._path)

    def load_campaign(self):
        with self._conn() as c:
            row = c.execute("SELECT body FROM campaign WHERE id=1").fetchone()
        return SaveData.from_dict(json.loads(row[0])) if row else None

    def save_campaign(self, data):
        with self._conn() as c:
            c.execute("INSERT OR REPLACE INTO campaign(id, body) VALUES (1, ?)", (json.dumps(data.to_dict()),))

    def clear_campaign(self):
        with self._conn() as c:
            c.execute("DELETE FROM campaign")

    def best_stars(self):
        with self._conn() as c:
            return {d: s for d, s in c.execute("SELECT day, stars FROM best")}

    def record_stars(self, day, stars):
        with self._conn() as c:
            c.execute("INSERT INTO best(day, stars) VALUES (?, ?) ON CONFLICT(day) DO UPDATE "
                      "SET stars = MAX(stars, excluded.stars)", (day, stars))

    def record_history(self, entry: dict) -> None:
        with self._conn() as c:
            c.execute("INSERT INTO history(body) VALUES (?)", (json.dumps(entry),))

    def load_history(self) -> List[dict]:
        with self._conn() as c:
            rows = c.execute("SELECT body FROM history ORDER BY id DESC LIMIT 50").fetchall()
        return [json.loads(r[0]) for r in rows]

    def record_attack_flag(self, city_id: int, data: dict) -> None:
        with self._conn() as c:
            c.execute("INSERT OR REPLACE INTO attack_flags(city_id, body) VALUES (?, ?)", (int(city_id), json.dumps(data)))

    def load_attack_flags(self) -> Dict[int, dict]:
        with self._conn() as c:
            rows = c.execute("SELECT city_id, body FROM attack_flags").fetchall()
        return {int(cid): json.loads(body) for cid, body in rows}
