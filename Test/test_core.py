import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Backend.Database.data import ContentRepository, JsonSaveRepository, SqliteSaveRepository, SaveData
from Backend.Controller import GameSession, score, stars_for
from Frontend.exceptions import InsufficientCreditsError, MaxLevelError
from Backend.Model import DefenseManager, Treasury, PortScan, make_event
from Backend.Terminal import TerminalMission, TerminalSession, build_validator, normalize
import tempfile, os


class ModelTests(unittest.TestCase):
    def test_polymorphic_damage(self):
        d = DefenseManager()
        for kind, base in (("scan", 2), ("brute", 4), ("ddos", 6)):
            e = make_event(kind, event_id=1, ip="1.1.1.1", target="db", start=1, duration=5, confidence=80)
            self.assertAlmostEqual(e.damage(1, 0), base * 1.12)

    def test_purchase_and_limits(self):
        d, t = DefenseManager(), Treasury(500)
        for _ in range(3):
            d.purchase("fw", t)
        with self.assertRaises(MaxLevelError):
            d.purchase("fw", t)
        with self.assertRaises(InsufficientCreditsError):
            DefenseManager().purchase("fw", Treasury(5))

    def test_mitigation(self):
        d = DefenseManager(); d["fw"].set_level(2); d["rl"].set_level(1)
        self.assertAlmostEqual(d.mitigation("ddos"), 0.15 * 2 + 0.2)


class TerminalTests(unittest.TestCase):
    def test_block_ip_validator(self):
        v = build_validator({"type": "block_ip"})
        self.assertTrue(v.matches(normalize("sudo iptables -A INPUT -s 10.0.0.1 -j DROP"), "10.0.0.1"))
        self.assertFalse(v.matches(normalize("iptables -A INPUT -s 10.0.0.2 -j DROP"), "10.0.0.1"))

    def test_every_mission_has_answer_accepted(self):
        c = ContentRepository()
        for day in range(1, 31):
            for m in c.missions_for(day):
                ts = TerminalSession(m, random.Random(1))
                for step in m.steps:
                    r = ts.submit(step.fill(step.answer, ts.ip))
                    self.assertEqual(r.kind, "ok", (m.title, step.answer))
                self.assertTrue(ts.completed)


class EngineTests(unittest.TestCase):
    def play(self, seed):
        s = GameSession(ContentRepository(), rng=random.Random(seed))
        while True:
            s.start_day()
            while s.phase == "running":
                for a in s.alerts:
                    if a.hostile and a.active:
                        s.block(a.id)
                for k in ("fw", "rl", "ids"):
                    try: s.buy(k)
                    except Exception: pass
                if s.tick() == "terminal":
                    s.finish_terminal(s.start_terminal())
            if s.phase == "over" or s.campaign.is_last_day:
                return s
            s.advance_day(); s.apply_decision(0); s.end_story()

    def test_full_campaign(self):
        s = self.play(1)
        self.assertEqual(s.phase, "debrief")
        self.assertEqual(s.day, 30)
        self.assertEqual(len(s.campaign.stars), 30)

    def test_do_nothing_hurts(self):
        s = GameSession(ContentRepository(), rng=random.Random(2)); s.new_game(30)
        s.defenses.set_levels({"fw": 0, "rl": 0, "ids": 0, "auto": 0})
        s.start_day()
        while s.phase == "running":
            if s.tick() == "terminal":
                s.finish_terminal(s.start_terminal())
        self.assertLess(s.uptime, 60)

    def test_retry_restores(self):
        s = GameSession(ContentRepository(), rng=random.Random(2)); s.new_game(30)
        s.defenses.set_levels({"fw": 0, "rl": 0, "ids": 0, "auto": 0})
        cr = s.treasury.balance
        s.start_day()
        while s.phase == "running":
            if s.tick() == "terminal":
                s.finish_terminal(s.start_terminal())
        s.retry_day()
        self.assertEqual((s.phase, s.treasury.balance, s.uptime), ("brief", cr, 100))

    def test_scoring(self):
        self.assertEqual(stars_for(90, 90), 3); self.assertEqual(stars_for(60, 60), 2); self.assertEqual(stars_for(10, 90), 1)
        self.assertEqual(score(100, 100, {"fw": 3, "rl": 3, "ids": 3, "auto": 1}), 100)

    def test_adaptive_ai_targets_weak_spot(self):
        s = GameSession(ContentRepository(), rng=random.Random(5)); s.new_game(4)
        s.defenses.set_levels({"fw": 3, "rl": 0, "ids": 2, "auto": 0})
        s.start_day()
        self.assertIsNotNone(s.adapt)
        self.assertEqual(s.adapt.weak, "brute")


class RepositoryTests(unittest.TestCase):
    def test_roundtrip(self):
        d = tempfile.mkdtemp()
        for repo in (JsonSaveRepository(os.path.join(d, "a.json")), SqliteSaveRepository(os.path.join(d, "a.db"))):
            repo.save_campaign(SaveData(day=4, credits=77)); repo.record_stars(2, 3); repo.record_stars(2, 1)
            self.assertEqual(repo.load_campaign().credits, 77)
            self.assertEqual(repo.best_stars(), {2: 3})
            repo.clear_campaign(); self.assertIsNone(repo.load_campaign())

    def test_resume(self):
        s = GameSession(ContentRepository(), rng=random.Random(1))
        s.resume(SaveData(day=5, credits=120, levels={"fw": 2, "rl": 1, "ids": 2, "auto": 0}))
        self.assertEqual((s.day, s.treasury.balance, s.defenses["fw"].level), (5, 120, 2))



class AuthTests(unittest.TestCase):
    def setUp(self):
        from Backend.auth import AuthService, SqliteAccountStore
        self.auth = AuthService(SqliteAccountStore(os.path.join(tempfile.mkdtemp(), "a.db")))

    def test_register_login(self):
        self.auth.register("Sovia_1", "rahasia1", "rahasia1")
        self.assertEqual(self.auth.login("sovia_1", "rahasia1").username, "Sovia_1")

    def test_errors(self):
        from Frontend.exceptions import InvalidCredentialsError, InvalidInputError, UsernameTakenError
        self.auth.register("yoga", "abcdef", "abcdef")
        with self.assertRaises(UsernameTakenError): self.auth.register("YOGA", "abcdef", "abcdef")
        with self.assertRaises(InvalidInputError): self.auth.register("a", "abcdef", "abcdef")
        with self.assertRaises(InvalidInputError): self.auth.register("budi", "123", "123")
        with self.assertRaises(InvalidInputError): self.auth.register("budi", "abcdef", "abcdeg")
        with self.assertRaises(InvalidCredentialsError): self.auth.login("yoga", "salah")
        with self.assertRaises(InvalidCredentialsError): self.auth.login("nobody", "abcdef")


class AttackTests(unittest.TestCase):
    def test_counter_attack_ops(self):
        s = GameSession(ContentRepository(), rng=random.Random(2))
        s.treasury.set(300)
        s.start_day()
        s.attack("recon")
        self.assertEqual(s.mantis_hp, 85)
        self.assertGreater(s.attack_cd["recon"], 0)
        s.attack("sinkhole")
        self.assertEqual(s.mantis_hp, 60)
        s.attack("takedown")
        self.assertEqual(s.mantis_hp, 20)
        # Simulasikan cooldown selesai dan lumpuhkan MANTIS C2
        s.attack_cd["takedown"] = 0
        s.attack("takedown")
        self.assertEqual(s.mantis_hp, 0)
        self.assertTrue(s.mantis_disrupted)

    def test_attack_mode_30_cities_all_solvable(self):
        from Backend.Controller.attack_mode import AttackCitySession, load_attack_cities
        from Backend.Database.data.repository import MemorySaveRepository
        cities = load_attack_cities()
        self.assertEqual(len(cities), 30)
        self.assertEqual([c.id for c in cities], list(range(1, 31)))
        self.assertEqual(len({c.flag for c in cities}), 30)
        self.assertTrue({"Mudah", "Menengah", "Sulit", "Ahli"}.issubset({c.difficulty for c in cities}))
        repo = MemorySaveRepository()
        for city in cities:
            self.assertGreaterEqual(len(city.steps), 4, f"Kota {city.id} harus minimal 4 tahap")
            sess = AttackCitySession(city, repo)
            for st in city.steps:
                if st.kind == "web":
                    page, msg = sess.inspect_web(st.answer)
                    self.assertIsNotNone(page)
                    self.assertIsNotNone(msg)
                elif st.kind == "file":
                    content, msg = sess.inspect_file(st.answer)
                    self.assertIsNotNone(content)
                    self.assertIsNotNone(msg)
                elif st.kind == "photo":
                    txt, msg = sess.inspect_photo(st.answer)
                    self.assertTrue(bool(txt))
                    self.assertIsNotNone(msg)
                elif st.kind == "decoder":
                    msg = sess.check_decoded(st.answer)
                    self.assertIsNotNone(msg)
                else:
                    kind, out, _ = sess.submit_command(st.answer)
                    self.assertIn(kind, ("ok", "done"), f"Kota {city.id} gagal di step: {st.answer}")
            self.assertTrue(sess.flag_revealed)
            ok_bad, _, _ = sess.submit_flag("FLAG{salah}")
            self.assertFalse(ok_bad)
            ok, _, pts = sess.submit_flag(city.flag)
            self.assertTrue(ok)
            self.assertGreater(pts, 0)
        self.assertEqual(len(repo.load_attack_flags()), 30)


if __name__ == "__main__":
    unittest.main()
