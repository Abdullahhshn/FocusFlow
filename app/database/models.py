from datetime import date, datetime

from sqlalchemy import ForeignKey, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Category(Base):
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    kind: Mapped[str] = mapped_column(default="other")  # work | fun | other
    color: Mapped[str] = mapped_column(default="#94a3b8")


class AppEntry(Base):
    __tablename__ = "apps"
    id: Mapped[int] = mapped_column(primary_key=True)
    process: Mapped[str] = mapped_column(unique=True)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))
    excluded: Mapped[bool] = mapped_column(default=False)
    category: Mapped[Category | None] = relationship(lazy="joined")


class UsageSession(Base):
    __tablename__ = "usage_sessions"
    id: Mapped[int] = mapped_column(primary_key=True)
    app_id: Mapped[int] = mapped_column(ForeignKey("apps.id"), index=True)
    start: Mapped[datetime] = mapped_column(index=True)
    end: Mapped[datetime]
    title: Mapped[str | None]


class FocusSession(Base):
    __tablename__ = "focus_sessions"
    id: Mapped[int] = mapped_column(primary_key=True)
    start: Mapped[datetime] = mapped_column(index=True)
    planned_seconds: Mapped[int]  # 0 = serbest (manuel) oturum
    seconds: Mapped[int] = mapped_column(default=0)
    completed: Mapped[bool] = mapped_column(default=False)


class DailyGoal(Base):
    """Hedefin o günkü değeri; hedef sonradan değişse de geçmiş bozulmaz."""
    __tablename__ = "daily_goals"
    day: Mapped[date] = mapped_column(primary_key=True)
    focus_minutes: Mapped[int]
    work_minutes: Mapped[int]


class Setting(Base):
    __tablename__ = "settings"
    key: Mapped[str] = mapped_column(primary_key=True)
    value: Mapped[str]


def make_engine(path):
    engine = create_engine(f"sqlite:///{path}")

    @event.listens_for(engine, "connect")
    def _pragmas(conn, _record):
        cur = conn.cursor()
        cur.execute("PRAGMA journal_mode=WAL")  # çökmeye dayanıklı yazma
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

    Base.metadata.create_all(engine)
    return engine
