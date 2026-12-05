"""Anlık görüntüleri kullanım oturumlarına çevirir. Qt ve Windows'tan bağımsızdır."""
from datetime import datetime, timedelta

from app.database.repository import Repository
from app.tracking.windows import Snapshot

# İki ölçüm arasında bundan uzun boşluk varsa (uyku, donma) o süre sayılmaz.
MAX_GAP = timedelta(seconds=10)


class Tracker:
    def __init__(self, repo: Repository):
        self.repo = repo
        self._row: int | None = None
        self._key: tuple | None = None
        self._start: datetime | None = None
        self._last: datetime | None = None
        self.current: str | None = None
        self.status = "waiting"  # tracking | idle | locked | excluded | waiting

    def stop(self) -> None:
        self._row = self._key = self._start = self._last = None
        self.current = None

    def tick(self, snap: Snapshot, now: datetime) -> None:
        if self._last and not timedelta(0) <= now - self._last <= MAX_GAP:
            self.stop()  # uyku veya sistem saati değişikliği

        if snap.locked:
            self._close(now, "locked")
            return
        threshold = self.repo.get_int("idle_seconds")
        if snap.idle_seconds >= threshold:
            # Son girdiden beri geçen, önceden sayılmış süreyi geri al
            if self._row is not None:
                last_input = now - timedelta(seconds=snap.idle_seconds)
                self.repo.extend_usage(self._row, max(last_input, self._start))
                self.stop()
            self.status = "idle"
            return
        if not snap.process:
            self._close(now, "waiting")
            return

        app = self.repo.app_for(snap.process)
        if app.excluded:
            self._close(now, "excluded")
            return

        title = snap.title if self.repo.get("save_titles") == "1" else None
        key = (app.id, title)
        new_day = self._start is not None and now.date() != self._start.date()

        if self._row is not None:
            if new_day:
                midnight = datetime.combine(now.date(), datetime.min.time())
                self.repo.extend_usage(self._row, midnight)
                self._open(app.id, key, midnight, title)
                self.repo.extend_usage(self._row, now)
            else:
                # Önceki ölçümden bu yana geçen süre önceki uygulamaya aittir
                self.repo.extend_usage(self._row, now)
        if self._row is None or key != self._key:
            self._open(app.id, key, now, title)

        self._last = now
        self.current = snap.process
        self.status = "tracking"

    def _open(self, app_id, key, start, title) -> None:
        self._row = self.repo.start_usage(app_id, start, title)
        self._key, self._start = key, start

    def _close(self, now: datetime, status: str) -> None:
        if self._row is not None:
            self.repo.extend_usage(self._row, now)
        self.stop()
        self.status = status
