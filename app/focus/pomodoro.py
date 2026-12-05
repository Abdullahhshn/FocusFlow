"""Pomodoro ve serbest odak oturumu durum makinesi."""
from datetime import datetime

from app.database.repository import Repository

IDLE, FOCUS, BREAK = "idle", "focus", "break"
MAX_STEP = 10.0  # saniye; daha büyük atlamalar (uyku) sayılmaz


class FocusTimer:
    def __init__(self, repo: Repository):
        self.repo = repo
        self.phase = IDLE
        self.paused = False
        self.planned = 0      # 0 = serbest oturum (ileri sayar)
        self.elapsed = 0.0
        self.rounds = 0       # tamamlanan odak turu
        self._row: int | None = None

    @property
    def display_seconds(self) -> int:
        if self.phase == IDLE:
            return self.repo.get_int("focus_minutes") * 60
        if self.planned == 0:
            return int(self.elapsed)
        return max(0, int(self.planned - self.elapsed + 0.999))

    def start_focus(self, now: datetime, free: bool = False) -> None:
        self.stop()
        self.phase, self.paused, self.elapsed = FOCUS, False, 0.0
        self.planned = 0 if free else self.repo.get_int("focus_minutes") * 60
        self._row = self.repo.start_focus(now, self.planned)
        self.repo.snapshot_goal(now.date())

    def start_break(self) -> None:
        self.stop()
        every = self.repo.get_int("long_break_every")
        long = self.rounds > 0 and self.rounds % every == 0
        key = "long_break_minutes" if long else "short_break_minutes"
        self.phase, self.paused, self.elapsed = BREAK, False, 0.0
        self.planned = self.repo.get_int(key) * 60

    def toggle_pause(self) -> None:
        if self.phase != IDLE:
            self.paused = not self.paused

    def stop(self) -> None:
        if self.phase == FOCUS and self._row is not None:
            # Serbest oturum, kullanıcı bitirdiğinde tamamlanmış sayılır
            done = self.planned == 0 and self.elapsed >= 60
            self.repo.update_focus(self._row, int(self.elapsed), done)
        self.phase, self.paused, self._row = IDLE, False, None

    def tick(self, delta: float) -> str | None:
        """Süreyi ilerletir. Faz bittiyse biten fazın adını döndürür."""
        if self.phase == IDLE or self.paused or not 0 < delta <= MAX_STEP:
            return None
        self.elapsed += delta
        finished = self.planned > 0 and self.elapsed >= self.planned
        if finished:
            self.elapsed = float(self.planned)
        if self.phase == FOCUS:
            # Her saniye yazılır: uygulama çökse de süre korunur
            self.repo.update_focus(self._row, int(self.elapsed), finished)
        if not finished:
            return None
        ended = self.phase
        if ended == FOCUS:
            self.rounds += 1
        self.phase, self._row = IDLE, None
        return ended
