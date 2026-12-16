"""GameController: menghubungkan GameSession (model) dengan view Tkinter."""
from __future__ import annotations

from Backend.Controller.session import GameSession, TICK_MS
from Frontend.exceptions import InvalidActionError, NetwatchError
from Frontend.Layout import theme

from .app import NetwatchApp
from Frontend.Dialogs import (BriefingDialog, DebriefDialog, EndingDialog, FailDialog, HistoryDialog, LevelMenuDialog,
                              ModalDialog, StoryDialog, TerminalDialog)


class GameController:
    def __init__(self, session: GameSession, repo=None, player: str = "Tamu"):
        self.logged_out = False
        self.switch_mode = False
        self.player = player
        self.s = session
        self.repo = repo
        self.app = NetwatchApp(session, {"go": self.go, "block": self.block, "investigate": self.investigate,
                                         "buy": self.buy, "attack": self.attack, "materi": self.show_briefing,
                                         "history": self.show_history, "switch_mode": self.go_mode_select,
                                         "levels": self.show_levels, "logout": self.logout}, player)
        self._job = None
        self._modal = None

    # ---------- siklus ----------
    def run(self):
        saved = self.repo.load_campaign() if self.repo else None
        if saved and saved.day > 1:
            self.s.resume(saved)
            self.refresh()
            if self.s.phase == "story":
                self.show_story()
        else:
            self.refresh()
        self.app.mainloop()

    def refresh(self):
        self.app.refresh(modal_open=self._modal is not None)

    def _open(self, dialog):
        self._modal = dialog
        dialog.bind("<Destroy>", self._on_modal_closed, add="+")
        self.refresh()

    def _on_modal_closed(self, e):
        if e.widget is self._modal:
            self._modal = None
            self.app.after(20, self.refresh)

    def logout(self):
        if self._job:
            self.app.after_cancel(self._job)
        self.logged_out = True
        self.app.destroy()

    def go_mode_select(self):
        if self._job:
            self.app.after_cancel(self._job)
        self.switch_mode = True
        self.app.destroy()

    # ---------- dialog ----------
    def show_briefing(self):
        if self.s.phase == "brief":
            self._open(BriefingDialog(self.app, self.s, on_start=self.refresh, on_levels=self.show_levels))

    def show_story(self):
        self._open(StoryDialog(self.app, self.s, on_pick=self._pick, on_continue=self._end_story))

    def _pick(self, i):
        try:
            reward = self.s.apply_decision(i)
        except InvalidActionError as exc:
            dlg = ModalDialog(self.app, "NETWATCH", 420, 220, closable=True)
            dlg.heading("Aksi Tidak Valid")
            dlg.card("", str(exc), "warn")
            dlg.add_button("Mengerti", dlg.close)
            return ""
        self.refresh()
        return reward

    def _end_story(self):
        self.s.end_story()
        self.refresh()
        self.show_briefing()

    def show_levels(self):
        if self.s.phase not in ("brief",):
            return
        best = self.repo.best_stars() if self.repo else {}
        saved = self.repo.load_campaign() if self.repo else None
        self._open(LevelMenuDialog(self.app, self.s, best, bool(saved and saved.day > 1),
                                   on_level=self.start_level, on_resume=self.resume))

    def show_history(self):
        if self.s.phase not in ("brief",):
            return
        best = self.repo.best_stars() if self.repo else {}
        history = self.repo.load_history() if self.repo else []
        self._open(HistoryDialog(self.app, self.s, best, history, self.player))

    def start_level(self, day):
        self.s.new_game(day)
        self.refresh()
        self.show_briefing()

    def resume(self):
        saved = self.repo.load_campaign()
        self.s.resume(saved)
        self.refresh()
        self.show_story() if self.s.phase == "story" else self.show_briefing()

    # ---------- jalannya hari ----------
    def go(self):
        try:
            self.s.start_day()
        except InvalidActionError:
            return
        self.refresh()
        self._schedule()

    def _schedule(self):
        self._job = self.app.after(TICK_MS, self._tick)

    def _tick(self):
        phase = self.s.tick()
        self.refresh()
        if phase == "running":
            self._schedule()
        elif phase == "terminal":
            term = self.s.start_terminal()
            self._open(TerminalDialog(self.app, self.s, term, on_done=self._resume_day))
        elif phase == "debrief":
            self._open(DebriefDialog(self.app, self.s, on_next=self._next_day))
        elif phase == "over":
            self._open(FailDialog(self.app, self.s, on_retry=self._retry, on_restart=self._restart,
                                  on_levels=self._levels_after_fail))

    def _resume_day(self):
        self.refresh()
        self._schedule()

    def _next_day(self):
        if self._modal:
            self._modal.close()
        if self.s.campaign.is_last_day:
            self._open(EndingDialog(self.app, self.s, on_again=self._restart, on_levels=self._levels_after_end))
            return
        self.s.advance_day()
        self.refresh()
        self.show_story()

    def _retry(self):
        self.s.retry_day()
        self.refresh()
        self.show_briefing()

    def _restart(self):
        if self.repo:
            self.repo.clear_campaign()
        self.s.new_game(1)
        self.refresh()
        self.show_briefing()

    def _levels_after_fail(self):
        self.s.retry_day()
        self.show_levels()

    def _levels_after_end(self):
        self.s.new_game(1)
        self.refresh()
        self.show_levels()

    # ---------- aksi pemain ----------
    def _safe(self, fn, *a):
        try:
            fn(*a)
        except NetwatchError as exc:
            self.s.say = str(exc)
        self.refresh()

    def block(self, event_id):
        self._safe(self.s.block, event_id)

    def investigate(self, event_id):
        self._safe(self.s.investigate, event_id)

    def buy(self, key):
        self._safe(self.s.buy, key)

    def attack(self, op_key):
        try:
            self.s.attack(op_key)
            theme.sound.play("attack")
        except NetwatchError as exc:
            self.s.say = str(exc)
        self.refresh()
