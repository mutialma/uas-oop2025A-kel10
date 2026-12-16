"""GameSession: model utama (komposisi Network, DefenseManager, Treasury, dst.).
Tidak mengimpor Tkinter, jadi bisa diuji tanpa GUI."""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Dict, List, Optional

from Backend.AI.strategy import AdaptInfo
from Backend.AI.waves import DAY_LENGTH, WaveGenerator
from Backend.Database.data.content_repository import ContentRepository, DAYS
from Backend.Database.data.repository import SaveData, SaveRepository
from Frontend.exceptions import InvalidActionError
from Backend.Model.defenses import DefenseManager
from Backend.Model.events import make_event
from Backend.Model.services import Network
from Backend.Model.treasury import Treasury
from Backend.Terminal.session import TerminalSession

from .analytics import AnalyticsRecorder, LABEL
from .campaign import Campaign
from .detector import ThreatDetector
from .quests import Objective, build_challenge, build_daily, CHALLENGE_COUNT
from .scoring import ending_index, score, stars_for

TICK_MS = 800
TERMINAL_AT = 12
INVESTIGATE_COST = 3
COUNTER_OPS = {
    "recon": {"name": "Counter-Scan", "cost": 20, "cd": 5, "dmg": 15, "desc": "Deteksi semua ancaman tersembunyi"},
    "sinkhole": {"name": "Sinkhole Strike", "cost": 35, "cd": 8, "dmg": 25, "desc": "Hentikan DDoS & Scan aktif"},
    "takedown": {"name": "C2 Takedown", "cost": 50, "cd": 10, "dmg": 40, "desc": "Serang balik server MANTIS"},
}

NEED = {"scan": "Firewall", "brute": "Rate Limiter", "ddos": "Rate Limiter dan Firewall"}

# fase: brief | story | running | terminal | debrief | over | ending
PHASES = ("brief", "story", "running", "terminal", "debrief", "over", "ending")


@dataclass
class Modifier:
    dmg: float = 1.0
    tl: float = 1.0
    free_inv: bool = False
    sense: bool = False
    label: str = ""

    @classmethod
    def from_option(cls, mod: Optional[dict], label: str = "") -> "Modifier":
        if not mod:
            return cls()
        return cls(mod.get("dmg", 1.0), mod.get("tl", 1.0), bool(mod.get("freeInv")),
                   bool(mod.get("sense")), label)

    def to_dict(self):
        return {"dmg": self.dmg, "tl": self.tl, "freeInv": self.free_inv,
                "sense": self.sense, "lb": self.label}

    @classmethod
    def from_dict(cls, d: dict) -> "Modifier":
        d = d or {}
        return cls(d.get("dmg", 1.0), d.get("tl", 1.0), bool(d.get("freeInv")),
                   bool(d.get("sense")), d.get("lb", ""))


@dataclass
class DayResult:
    stars: int
    uptime: int
    trust: int
    quests: List[tuple]          # (teks, tercapai)
    quest_bonus: int
    challenge_text: str
    challenge_ok: bool
    challenge_reward: int
    insights: List[str]
    next_budget: int
    won_campaign: bool


class GameSession:
    def __init__(self, content: ContentRepository, repo: Optional[SaveRepository] = None,
                 rng: Optional[random.Random] = None):
        self.content = content
        self.repo = repo
        self._rng = rng or random.Random()
        self.waves = WaveGenerator(self._rng)
        self.detector = ThreatDetector(self._rng)
        self.listeners: List[Callable[[str], None]] = []
        self.network = Network()
        self.defenses = DefenseManager()
        self.treasury = Treasury()
        self.campaign = Campaign()
        self.trust = 100.0
        self.last_block = None
        self.modifier = Modifier()
        self.recorder = AnalyticsRecorder()
        self.phase = "brief"
        self.new_game(1)

    # ---------- util ----------
    def subscribe(self, fn: Callable[[str], None]) -> None:
        self.listeners.append(fn)

    def _emit(self, what: str) -> None:
        for fn in list(self.listeners):
            fn(what)

    @property
    def stats(self):
        return self.recorder.stats

    @property
    def day(self) -> int:
        return self.campaign.day

    @property
    def chapter(self):
        return self.content.chapter(self.day)

    @property
    def uptime(self) -> int:
        return self.network.uptime()

    @property
    def score(self) -> int:
        return score(self.uptime, self.trust, self.defenses.levels())

    @property
    def active_events(self) -> list:
        return list(self._events)

    @property
    def schedule(self) -> list:
        return list(self._schedule)

    @property
    def alerts(self) -> list:
        return self.detector.alerts

    # ---------- siklus permainan ----------
    def new_game(self, day: int = 1) -> None:
        d = max(1, min(DAYS, day))
        self.campaign = Campaign(day=d)
        self.treasury.set(80 + (d - 1) * 15)
        self.trust = 100.0
        self.network.restore({"portal": 100, "db": 100, "lamp": 100})
        self.defenses.set_levels({
            "fw": min(3, 1 + int(d >= 5) + int(d >= 12)),
            "rl": min(3, int(d >= 4) + int(d >= 11) + int(d >= 20)),
            "ids": min(3, 1 + int(d >= 8) + int(d >= 16)),
            "auto": 0,
        })
        self.modifier = Modifier()
        self.reset_day()

    def reset_day(self) -> None:
        self.t = 0
        self._events: list = []
        self._schedule: list = []
        self._uid = 0
        self.detector.clear()
        self.recorder = AnalyticsRecorder()
        self.say = self.chapter.say
        self.who = "Sasha"
        self.adapt: Optional[AdaptInfo] = None
        self._warned = False
        self._sla_warned = False
        self.quiz_answer: Optional[int] = None
        self._terminal_done = False
        self.challenge_index = self._rng.randrange(CHALLENGE_COUNT)
        self.challenge: Objective = build_challenge(self.content, self.challenge_index)
        self.quests: List[Objective] = build_daily(self.content, self.day)
        qs = self.content.quizzes_for(self.day)
        self.quiz = self._shuffled(self._rng.choice(qs))
        self.result: Optional[DayResult] = None
        self.mantis_hp: int = 100
        self.mantis_disrupted: bool = False
        self.attack_cd: Dict[str, int] = {k: 0 for k in COUNTER_OPS}
        self.last_attack: Optional[str] = None
        self._snapshot = self._take_snapshot()
        self.phase = "brief"
        self._emit("reset")

    def _shuffled(self, q):
        order = list(range(len(q.options)))
        self._rng.shuffle(order)
        opts = [q.options[i] for i in order]
        return type(q)(q.question, tuple(opts), order.index(q.answer), q.explanation)

    def start_day(self) -> None:
        if self.phase not in ("brief",):
            raise InvalidActionError("hari hanya bisa dimulai dari fase briefing")
        sched = self.waves.generate(self.day, list(self.chapter.attack_types), self.chapter.sequential,
                                    self.content.chapter_index(self.day) == len(self.content.chapters) - 1,
                                    self.defenses)
        self._schedule = sched.waves
        self.adapt = sched.adapt
        if self.adapt:
            a = self.adapt
            self.say = (f"MANTIS membaca pertahananmu: {LABEL[a.strong]} sudah rapat, jadi {a.shifted} "
                        f"serangan dialihkan ke {LABEL[a.weak]}. Kelemahanmu ada di {NEED[a.weak]}.")
        else:
            self.say = "Pantau threat feed. Blokir IP yang benar-benar menyerang, jangan warga biasa."
        self.phase = "running"
        self._emit("start")

    def tick(self) -> str:
        """Satu detik permainan. Mengembalikan fase sesudahnya."""
        if self.phase != "running":
            return self.phase
        self.t += 1
        for k in self.attack_cd:
            if self.attack_cd[k] > 0:
                self.attack_cd[k] -= 1
        for w in [w for w in self._schedule if w.start == self.t]:
            self._uid += 1
            ev = make_event(w.type, event_id=self._uid, ip=w.ip, target=w.target, start=self.t,
                            duration=w.duration, confidence=w.confidence)
            self.detector.arm(ev, self.t, self.defenses, self.modifier.sense)
            self.recorder.open(ev, self.t)
            self._events.append(ev)
        for ev in list(self._events):
            if self.detector.scan(ev, self.t):
                self.recorder.detected(ev, self.t)
                if self.defenses.auto_block.enabled:
                    self._block(ev, auto=True)
            if not ev.blocked and ev.hostile:
                dmg = ev.damage(self.day, self.defenses.mitigation(ev.kind), self.modifier.dmg)
                if self.mantis_disrupted:
                    dmg *= 0.75
                self.network[ev.target].take_damage(dmg)
                self.recorder.damaged(ev, dmg)
                self.trust = max(0.0, self.trust - ev.trust_penalty * self.modifier.tl)
            if not ev.blocked:
                ev.advance()
                if ev.left <= 0:
                    self.recorder.finished(ev, self.t)
        self._events = [e for e in self._events if e.active]
        self.recorder.sample(self.network, self.trust)
        up = self.uptime
        if up < 70 and not self._sla_warned:
            self._sla_warned, self.who = True, "Sasha"
            self.say = "SLA uptime 70% dilanggar. Selamatkan layanan yang paling rusak dulu."
        if up < 50 and not self._warned:
            self._warned, self.who = True, "Pak Darma"
            self.say = "Layanan warga tidak boleh mati! Lakukan sesuatu sekarang!"
        if up <= 10 or self.trust <= 0:
            self._finish("over")
        elif self.t >= DAY_LENGTH:
            self._finish("day")
        elif self.t == TERMINAL_AT and not self._terminal_done:
            self._terminal_done = True
            self.phase = "terminal"
        self._emit("tick")
        return self.phase

    # ---------- aksi pemain ----------
    def _block(self, ev, auto: bool) -> None:
        if ev.blocked or ev.done:
            return
        ev.block()
        self.recorder.blocked(ev, self.t, auto)
        if not ev.hostile:
            self.trust = max(0.0, self.trust - (4 if auto else 8))
            self.who, self.say = "Sasha", "Itu trafik warga! Kita baru memutus layanan yang sah."
        else:
            self.treasury.add(5)
            self.say = f"IP {ev.ip} diblokir. {ev.label} berhenti."
        self.last_block = ev

    def block(self, event_id: int) -> None:
        ev = self.detector.find(event_id)
        if ev is None:
            raise InvalidActionError("alert tidak ditemukan")
        self._block(ev, auto=False)
        self._emit("block")

    def investigate(self, event_id: int) -> None:
        ev = self.detector.find(event_id)
        cost = 0 if self.modifier.free_inv else INVESTIGATE_COST
        if ev is None or ev.investigated:
            raise InvalidActionError("tidak bisa diselidiki")
        self.treasury.spend(cost)
        self.stats.investigations += 1
        ev.investigate(self._rng)
        self.who = "Sasha"
        self.say = ("Perhatikan: sebagian besar request selesai dan sumbernya beragam. Itu pola "
                    "pengguna sungguhan." if not ev.hostile
                    else "Pola ini tidak wajar untuk pengguna biasa. Itu ciri serangan.")
        self._emit("investigate")

    def buy(self, key: str) -> None:
        self.defenses.purchase(key, self.treasury)
        self.say = f"{self.defenses[key].name} ditingkatkan."
        self._emit("buy")

    def attack(self, op_key: str) -> str:
        """Luncurkan operasi serangan balik (Attack) terhadap infrastruktur MANTIS."""
        if self.phase != "running":
            raise InvalidActionError("serangan balik hanya bisa diluncurkan saat hari berjalan")
        if op_key not in COUNTER_OPS:
            raise InvalidActionError("operasi serangan tidak dikenal")
        if self.attack_cd.get(op_key, 0) > 0:
            raise InvalidActionError(f"masih cooldown {self.attack_cd[op_key]}s")
        op = COUNTER_OPS[op_key]
        self.treasury.spend(op["cost"])
        self.attack_cd[op_key] = op["cd"]
        self.last_attack = op_key
        msg = ""
        if op_key == "recon":
            revealed = 0
            for ev in self._events:
                if ev.active and not ev.detected:
                    ev.detected = True
                    self.recorder.detected(ev, self.t)
                    revealed += 1
            msg = f"Counter-Scan sukses! {revealed} trafik tersembunyi terdeteksi."
        elif op_key == "sinkhole":
            stopped = 0
            for ev in list(self._events):
                if ev.active and ev.hostile and ev.kind in ("ddos", "scan"):
                    self._block(ev, auto=True)
                    stopped += 1
            msg = f"Sinkhole Strike menghentikan {stopped} serangan DDoS/Scan."
        elif op_key == "takedown":
            hostiles = [ev for ev in self._events if ev.active and ev.hostile]
            if hostiles:
                self._block(hostiles[0], auto=True)
            msg = "C2 Takedown menghantam server komando MANTIS!"

        self.mantis_hp = max(0, self.mantis_hp - op["dmg"])
        if self.mantis_hp == 0 and not self.mantis_disrupted:
            self.mantis_disrupted = True
            self.treasury.add(30)
            msg += " Server MANTIS lumpuh! (+30 credits, damage musuh -25%)"
        self.who = "Sasha"
        self.say = msg
        self._emit("attack")
        return msg

    def answer_quiz(self, index: int) -> bool:
        if self.quiz_answer is not None:
            raise InvalidActionError("kuis sudah dijawab")
        self.quiz_answer = index
        ok = index == self.quiz.answer
        if ok:
            self.treasury.add(10)
        self._emit("quiz")
        return ok

    # ---------- misi terminal ----------
    def start_terminal(self) -> TerminalSession:
        missions = self.content.missions_for(self.day)
        return TerminalSession(self._rng.choice(missions), self._rng)

    def finish_terminal(self, term: TerminalSession) -> int:
        self.stats.hints = term.hints
        self.stats.terminal_done = term.completed
        bonus = term.bonus_credits()
        self.treasury.add(bonus)
        self.who = "Sasha"
        self.say = ("Bagus, kamu menangani insiden itu langsung dari terminal." if term.completed
                    else "Tidak apa-apa. Pelajari jawabannya, lalu coba lagi di hari berikutnya.")
        self.phase = "running"
        self._emit("terminal_done")
        return bonus

    # ---------- akhir hari ----------
    def _finish(self, kind: str) -> None:
        self._events = []
        c = self.campaign
        up = self.uptime
        if kind == "over":
            if self.repo:
                self.repo.record_history({
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "day": c.day,
                    "chapter": self.chapter.name,
                    "status": "Gagal",
                    "stars": 0,
                    "uptime": up,
                    "trust": round(self.trust),
                    "score": self.score,
                })
            self.phase = "over"
            return
        stars = stars_for(up, self.trust)
        c.stars[c.day] = stars
        if self.repo:
            self.repo.record_stars(c.day, stars)
            self.repo.record_history({
                "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "day": c.day,
                "chapter": self.chapter.name,
                "status": "Selesai",
                "stars": stars,
                "uptime": up,
                "trust": round(self.trust),
                "score": self.score,
            })
            if c.is_last_day:
                self.repo.clear_campaign()
        names = {n.service_id: n.name for n in self.network}
        qres = [(q.text, q.check(self)) for q in self.quests]
        qbonus = sum(q.reward for q, r in zip(self.quests, qres) if r[1])
        ch_ok = self.challenge.check(self)
        self.treasury.add(qbonus + (self.challenge.reward if ch_ok else 0))
        self.result = DayResult(stars, up, round(self.trust), qres, qbonus, self.challenge.text, ch_ok,
                                self.challenge.reward, self.recorder.insights(names),
                                30 + stars * 5, c.is_last_day)
        self.phase = "debrief"

    def advance_day(self) -> None:
        if self.phase != "debrief" or self.campaign.is_last_day:
            raise InvalidActionError("tidak bisa lanjut hari")
        stars = self.result.stars
        self.campaign.day += 1
        self.treasury.add(30 + stars * 5)
        self.trust = min(100.0, self.trust + 5)
        self.network.heal_all(40)
        self.modifier = Modifier()
        self.reset_day()
        self.campaign.pending = self.day
        self._save_campaign()
        self.phase = "story"
        self._emit("story")

    def retry_day(self) -> None:
        self._restore_snapshot()
        self.reset_day()
        self.modifier = self._snap_modifier
        self._snapshot = self._take_snapshot()

    # ---------- cerita ----------
    def current_decision(self):
        return self.content.decision_for(self.day) if self.campaign.pending == self.day else None

    def apply_decision(self, index: int) -> str:
        dec = self.content.decision_for(self.day)
        o = dec.options[index]
        if self.treasury.balance < -o.credits:
            raise InvalidActionError("credits kurang untuk pilihan ini")
        self.treasury.adjust(o.credits)
        self.trust = min(100.0, max(10.0, self.trust + o.trust))
        if o.heal:
            self.network.heal_all(o.heal)
        self.modifier = Modifier.from_option(o.modifier, o.label)
        self.campaign.tags.append(o.tag)
        self.campaign.pending = 0
        self._snapshot = self._take_snapshot()
        self._save_campaign()
        return o.reward

    def end_story(self) -> None:
        self.phase = "brief"
        self._emit("brief")

    def ending(self):
        c = self.campaign
        end = self.content.endings[ending_index(c.average_stars())]
        self.phase = "ending"
        return end

    # ---------- snapshot dan simpan ----------
    def _take_snapshot(self) -> dict:
        return {"cr": self.treasury.balance, "trust": self.trust, "hp": self.network.health_map(),
                "lv": self.defenses.levels(), "mod": self.modifier.to_dict()}

    def _restore_snapshot(self) -> None:
        s = self._snapshot
        self.treasury.set(s["cr"])
        self.trust = s["trust"]
        self.network.restore(s["hp"])
        self.defenses.set_levels(s["lv"])
        self._snap_modifier = Modifier.from_dict(s["mod"])

    def to_save(self) -> SaveData:
        c = self.campaign
        return SaveData(c.day, self.treasury.balance, self.trust, self.network.health_map(),
                        self.defenses.levels(), {str(k): v for k, v in c.stars.items()},
                        self.modifier.to_dict(), list(c.tags), c.pending)

    def _save_campaign(self) -> None:
        if self.repo:
            self.repo.save_campaign(self.to_save())

    def resume(self, data: SaveData) -> None:
        self.new_game(data.day)
        self.treasury.set(data.credits)
        self.trust = data.trust
        self.network.restore(data.health)
        self.defenses.set_levels(data.levels)
        self.campaign.stars = {int(k): v for k, v in data.stars.items()}
        self.campaign.tags = list(data.tags)
        self.reset_day()
        self.modifier = Modifier.from_dict(data.modifier)
        self.campaign.pending = data.pending
        self._snapshot = self._take_snapshot()
        self.phase = "story" if data.pending else "brief"
        self._emit("resume")

    def abandon_campaign(self) -> None:
        if self.repo:
            self.repo.clear_campaign()
