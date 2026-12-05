"""Arka plan motoru: arayüz kapalıyken de takip ve zamanlayıcıyı yürütür."""
import logging
import time
from datetime import datetime

from PySide6.QtCore import QObject, QTimer, Signal

from app.database.repository import Repository
from app.focus.pomodoro import BREAK, FOCUS, FocusTimer
from app.tracking import windows
from app.tracking.tracker import Tracker

log = logging.getLogger(__name__)


class Controller(QObject):
    ticked = Signal()
    notify = Signal(str, str)

    def __init__(self, repo: Repository, snapshot=windows.snapshot):
        super().__init__()
        self.repo = repo
        self.snapshot = snapshot
        self.tracker = Tracker(repo)
        self.focus = FocusTimer(repo)
        self.tracking_enabled = True
        self._mono = time.monotonic()
        self._goal_day = None
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)

    def start(self) -> None:
        self._mono = time.monotonic()
        self.timer.start(1000)

    def shutdown(self) -> None:
        self.timer.stop()
        self.focus.stop()
        self.tracker.stop()

    def set_tracking(self, enabled: bool) -> None:
        self.tracking_enabled = enabled
        if not enabled:
            self.tracker.stop()

    def tick(self) -> None:
        mono = time.monotonic()
        delta, self._mono = mono - self._mono, mono
        now = datetime.now()
        try:
            if now.date() != self._goal_day:
                self.repo.snapshot_goal(now.date())
                self._goal_day = now.date()
            snap = self.snapshot()
            if self.tracking_enabled:
                self.tracker.tick(snap, now)
            if not (snap.locked and self.focus.phase == FOCUS):
                self._announce(self.focus.tick(delta))
            self._check_goal(now)
        except Exception:  # tek bir hata takibi durdurmamalı
            log.exception("Takip döngüsü hatası")
        self.ticked.emit()

    def _announce(self, ended: str | None) -> None:
        if ended == FOCUS:
            self._send("Odak oturumu tamamlandı", "Harika iş. Şimdi mola zamanı.")
        elif ended == BREAK:
            self._send("Mola bitti", "Yeni bir odak oturumuna hazır mısın?")

    def _check_goal(self, now: datetime) -> None:
        today = now.date().isoformat()
        if self.repo.get("goal_notified") == today:
            return
        done = sum(f.seconds for f in self.repo.focus_between(now.date(), now.date()))
        if done >= self.repo.get_int("goal_focus_minutes") * 60:
            self.repo.set("goal_notified", today)
            self._send("Günlük hedef tamam", "Bugünkü odak hedefine ulaştın.")

    def _send(self, title: str, body: str) -> None:
        if self.repo.get("notifications") == "1":
            self.notify.emit(title, body)
