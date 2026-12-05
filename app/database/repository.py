"""Tüm veritabanı erişimi bu sınıftan geçer."""
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import config
from app.database.models import (AppEntry, Category, DailyGoal, FocusSession,
                                 Setting, UsageSession, make_engine)


@dataclass
class Usage:
    process: str
    category: str
    kind: str
    color: str
    start: datetime
    end: datetime

    @property
    def seconds(self) -> float:
        return (self.end - self.start).total_seconds()


class Repository:
    def __init__(self, path):
        self.engine = make_engine(path)
        self._seed()

    def _session(self) -> Session:
        return Session(self.engine, expire_on_commit=False)

    def _seed(self):
        with self._session() as s, s.begin():
            if not s.scalar(select(Category).limit(1)):
                cats = {n: Category(name=n, kind=k, color=c)
                        for n, k, c in config.DEFAULT_CATEGORIES}
                s.add_all(cats.values())
                s.flush()
                for cat, processes in config.DEFAULT_RULES.items():
                    s.add_all(AppEntry(process=p, category_id=cats[cat].id)
                              for p in processes)

    def close(self):
        self.engine.dispose()

    # ---- ayarlar ----
    def get(self, key: str) -> str:
        with self._session() as s:
            row = s.get(Setting, key)
            return row.value if row else config.DEFAULT_SETTINGS[key]

    def get_int(self, key: str) -> int:
        return int(self.get(key))

    def set(self, key: str, value) -> None:
        with self._session() as s, s.begin():
            s.merge(Setting(key=key, value=str(value)))

    # ---- uygulamalar ve kategoriler ----
    def app_for(self, process: str) -> AppEntry:
        with self._session() as s, s.begin():
            app = s.scalar(select(AppEntry).where(AppEntry.process == process))
            if not app:
                app = AppEntry(process=process, excluded=False)
                s.add(app)
            return app

    def apps(self) -> list[AppEntry]:
        with self._session() as s:
            return list(s.scalars(select(AppEntry).order_by(AppEntry.process)))

    def categories(self) -> list[Category]:
        with self._session() as s:
            return list(s.scalars(select(Category).order_by(Category.id)))

    def add_category(self, name: str, kind: str, color: str = "#fbbf24") -> bool:
        name = name.strip()
        if not name or name == config.UNCATEGORIZED:
            return False
        with self._session() as s, s.begin():
            if s.scalar(select(Category).where(Category.name == name)):
                return False
            s.add(Category(name=name, kind=kind, color=color))
        return True

    def set_rule(self, process: str, category_id: int | None, excluded: bool) -> None:
        self.app_for(process)
        with self._session() as s, s.begin():
            app = s.scalar(select(AppEntry).where(AppEntry.process == process))
            app.category_id = category_id
            app.excluded = excluded

    # ---- kullanım kayıtları ----
    def start_usage(self, app_id: int, start: datetime, title: str | None) -> int:
        with self._session() as s, s.begin():
            row = UsageSession(app_id=app_id, start=start, end=start, title=title)
            s.add(row)
            s.flush()
            return row.id

    def extend_usage(self, session_id: int, end: datetime) -> None:
        with self._session() as s, s.begin():
            row = s.get(UsageSession, session_id)
            if row:
                row.end = max(end, row.start)

    def usage_between(self, first: date, last: date) -> list[Usage]:
        """[first, last] günleri. Hariç tutulan uygulamalar listelenmez."""
        lo = datetime.combine(first, time.min)
        hi = datetime.combine(last + timedelta(days=1), time.min)
        query = (select(UsageSession, AppEntry)
                 .join(AppEntry, UsageSession.app_id == AppEntry.id)
                 .where(UsageSession.start >= lo, UsageSession.start < hi,
                        AppEntry.excluded.is_(False))
                 .order_by(UsageSession.start))
        with self._session() as s:
            result = []
            for row, app in s.execute(query).unique():
                c = app.category
                result.append(Usage(
                    app.process,
                    c.name if c else config.UNCATEGORIZED,
                    c.kind if c else "other",
                    c.color if c else "#64748b",
                    row.start, row.end))
            return result

    # ---- odak oturumları ----
    def start_focus(self, start: datetime, planned_seconds: int) -> int:
        with self._session() as s, s.begin():
            row = FocusSession(start=start, planned_seconds=planned_seconds)
            s.add(row)
            s.flush()
            return row.id

    def update_focus(self, session_id: int, seconds: int, completed: bool = False) -> None:
        with self._session() as s, s.begin():
            row = s.get(FocusSession, session_id)
            if row:
                row.seconds = seconds
                row.completed = completed

    def focus_between(self, first: date, last: date) -> list[FocusSession]:
        lo = datetime.combine(first, time.min)
        hi = datetime.combine(last + timedelta(days=1), time.min)
        with self._session() as s:
            return list(s.scalars(select(FocusSession)
                                  .where(FocusSession.start >= lo, FocusSession.start < hi)
                                  .order_by(FocusSession.start.desc())))

    # ---- hedefler ----
    def snapshot_goal(self, day: date) -> None:
        with self._session() as s, s.begin():
            s.merge(DailyGoal(day=day,
                              focus_minutes=self.get_int("goal_focus_minutes"),
                              work_minutes=self.get_int("goal_work_minutes")))

    def goals_between(self, first: date, last: date) -> list[DailyGoal]:
        with self._session() as s:
            return list(s.scalars(select(DailyGoal)
                                  .where(DailyGoal.day >= first, DailyGoal.day <= last)
                                  .order_by(DailyGoal.day.desc())))
