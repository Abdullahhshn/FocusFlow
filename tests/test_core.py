from datetime import date, datetime, timedelta

import pytest

from app import analytics
from app.database.repository import Repository
from app.focus.pomodoro import BREAK, FOCUS, IDLE, FocusTimer
from app.tracking.tracker import Tracker
from app.tracking.windows import Snapshot

T0 = datetime(2026, 3, 10, 12, 0, 0)


@pytest.fixture
def repo(tmp_path):
    r = Repository(tmp_path / "t.db")
    yield r
    r.close()


def snap(process="code.exe", idle=0.0, locked=False, title="gizli"):
    return Snapshot(process, title, idle, locked)


def run(tracker, start, seconds, **kw):
    for i in range(seconds + 1):
        tracker.tick(snap(**kw), start + timedelta(seconds=i))


def usage(repo, day=T0.date()):
    return repo.usage_between(day, day)


def test_counts_time_per_app_and_category(repo):
    t = Tracker(repo)
    run(t, T0, 60)
    run(t, T0 + timedelta(seconds=61), 29, process="steam.exe")
    rows = usage(repo)
    assert analytics.total(rows, "work") == 61
    assert analytics.total(rows, "fun") == 29
    assert analytics.total(rows) == 90


def test_idle_time_is_removed_retroactively(repo):
    t = Tracker(repo)
    run(t, T0, 100)
    for i in range(101, 301):  # son girdi 100. saniyede
        t.tick(snap(idle=i - 100), T0 + timedelta(seconds=i))
    assert analytics.total(usage(repo)) == 100
    assert t.status == "idle"


def test_lock_and_sleep_are_not_counted(repo):
    t = Tracker(repo)
    run(t, T0, 10)
    t.tick(snap(locked=True), T0 + timedelta(seconds=11))
    run(t, T0 + timedelta(seconds=500), 10)
    run(t, T0 + timedelta(hours=2), 10)  # uyku
    assert analytics.total(usage(repo)) == 31


def test_midnight_split(repo):
    t = Tracker(repo)
    start = datetime(2026, 3, 10, 23, 59, 50)
    run(t, start, 20)
    assert analytics.total(usage(repo, date(2026, 3, 10))) == 10
    assert analytics.total(usage(repo, date(2026, 3, 11))) == 10


def test_excluded_app_and_title_privacy(repo):
    repo.set_rule("secret.exe", None, True)
    t = Tracker(repo)
    run(t, T0, 20, process="secret.exe")
    assert usage(repo) == []
    from sqlalchemy import select
    from sqlalchemy.orm import Session
    from app.database.models import UsageSession
    run(t, T0 + timedelta(seconds=30), 5)
    with Session(repo.engine) as s:
        assert all(r.title is None for r in s.scalars(select(UsageSession)))


def test_pomodoro_cycle(repo):
    repo.set("focus_minutes", 1)
    f = FocusTimer(repo)
    f.start_focus(T0)
    results = [f.tick(1.0) for _ in range(60)]
    assert results[-1] == FOCUS and f.phase == IDLE and f.rounds == 1
    saved = repo.focus_between(T0.date(), T0.date())[0]
    assert saved.completed and saved.seconds == 60
    f.start_break()
    assert f.phase == BREAK and f.planned == 300


def test_pause_sleep_and_early_stop(repo):
    f = FocusTimer(repo)
    f.start_focus(T0)
    f.tick(1.0)
    f.tick(3600.0)  # uyku sayılmaz
    f.toggle_pause()
    f.tick(1.0)
    f.stop()
    saved = repo.focus_between(T0.date(), T0.date())[0]
    assert saved.seconds == 1 and not saved.completed


def test_analytics_hours_and_comparison(repo):
    app = repo.app_for("code.exe")
    for start, minutes in [(T0.replace(hour=9, minute=30), 60), (T0 - timedelta(days=7), 30)]:
        row = repo.start_usage(app.id, start, None)
        repo.extend_usage(row, start + timedelta(minutes=minutes))
    hours = analytics.by_hour(usage(repo))
    assert hours[9] == hours[10] == 1800
    assert analytics.compare(repo, T0.date(), 7)["work_change"] == 100


def test_goal_history_keeps_old_target(repo):
    repo.snapshot_goal(date(2026, 3, 9))
    repo.set("goal_focus_minutes", 200)
    repo.snapshot_goal(T0.date())
    history = analytics.goal_history(repo, T0.date())
    assert [h["focus_goal"] for h in history] == [200 * 60, 100 * 60]


def test_custom_category(repo):
    assert repo.add_category("Okul", "work")
    assert not repo.add_category("Okul", "work")
    assert not repo.add_category("  ", "work")
