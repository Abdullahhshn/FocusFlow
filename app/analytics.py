"""Ham kayıtlardan istatistik üretir. Arayüzden bağımsızdır."""
from collections import defaultdict
from datetime import date, timedelta

from app.database.repository import Repository, Usage


def fmt(seconds: float) -> str:
    minutes = int(seconds // 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours} sa {minutes:02d} dk" if hours else f"{minutes} dk"


def total(rows: list[Usage], kind: str | None = None) -> float:
    return sum(r.seconds for r in rows if kind is None or r.kind == kind)


def by_app(rows: list[Usage]) -> list[tuple[str, str, str, float]]:
    """(process, kategori, renk, saniye) - çoktan aza."""
    acc: dict[str, list] = {}
    for r in rows:
        item = acc.setdefault(r.process, [r.process, r.category, r.color, 0.0])
        item[3] += r.seconds
    return sorted((tuple(v) for v in acc.values()), key=lambda v: -v[3])


def by_category(rows: list[Usage]) -> list[tuple[str, str, float]]:
    acc: dict[str, list] = {}
    for r in rows:
        item = acc.setdefault(r.category, [r.category, r.color, 0.0])
        item[2] += r.seconds
    return sorted((tuple(v) for v in acc.values()), key=lambda v: -v[2])


def by_hour(rows: list[Usage], kind: str | None = None) -> list[float]:
    """24 saatlik dağılım; saat sınırını aşan kayıtlar bölünür."""
    hours = [0.0] * 24
    for r in rows:
        if kind and r.kind != kind:
            continue
        cursor = r.start
        while cursor < r.end:
            boundary = cursor.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
            step = min(boundary, r.end)
            hours[cursor.hour] += (step - cursor).total_seconds()
            cursor = step
    return hours


def by_day(rows: list[Usage], first: date, days: int, kind: str | None = None) -> list[float]:
    acc = defaultdict(float)
    for r in rows:
        if kind is None or r.kind == kind:
            acc[r.start.date()] += r.seconds
    return [acc[first + timedelta(days=i)] for i in range(days)]


def compare(repo: Repository, today: date, days: int) -> dict:
    """Son `days` gün ile ondan önceki eşit uzunluktaki dönem."""
    first = today - timedelta(days=days - 1)
    current = repo.usage_between(first, today)
    previous = repo.usage_between(first - timedelta(days=days), first - timedelta(days=1))

    def change(kind):
        old = total(previous, kind)
        return None if old == 0 else (total(current, kind) - old) / old * 100

    return {"first": first, "rows": current,
            "total_change": change(None), "work_change": change("work")}


def goal_history(repo: Repository, today: date, days: int = 14) -> list[dict]:
    first = today - timedelta(days=days - 1)
    work = defaultdict(float)
    for r in repo.usage_between(first, today):
        if r.kind == "work":
            work[r.start.date()] += r.seconds
    focus = defaultdict(float)
    for f in repo.focus_between(first, today):
        focus[f.start.date()] += f.seconds
    return [{"day": g.day,
             "focus": focus[g.day], "focus_goal": g.focus_minutes * 60,
             "work": work[g.day], "work_goal": g.work_minutes * 60}
            for g in repo.goals_between(first, today)]
