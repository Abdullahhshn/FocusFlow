from datetime import date

from PySide6.QtWidgets import QHBoxLayout

from app import analytics
from app.analytics import fmt
from app.ui.widgets import BarChart, Card, Page, StatCard, Table, label

STATUS = {"tracking": "Takip ediliyor", "idle": "Boşta: süre durduruldu",
          "locked": "Ekran kilitli", "excluded": "Hariç tutulan uygulama",
          "waiting": "Aktif uygulama bekleniyor"}


class DashboardPage(Page):
    def __init__(self, controller):
        super().__init__("Bugün")
        self.controller = controller
        self.status = label("", "muted")
        self.box.addWidget(self.status)

        row = QHBoxLayout()
        self.total = StatCard("Toplam kullanım")
        self.work = StatCard("Çalışma hedefi", progress=True)
        self.focus = StatCard("Odak hedefi", progress=True)
        self.fun = StatCard("Eğlence")
        for card in (self.total, self.work, self.focus, self.fun):
            row.addWidget(card)
        self.box.addLayout(row)

        chart_card = Card("Saatlere göre kullanım")
        self.chart = BarChart("dakika")
        chart_card.box.addWidget(self.chart)
        self.box.addWidget(chart_card)

        top = Card("En çok kullanılan uygulamalar")
        self.table = Table(["Uygulama", "Kategori", "Süre"])
        top.box.addWidget(self.table)
        self.box.addWidget(top, 1)

    def refresh(self):
        repo, today = self.controller.repo, date.today()
        rows = repo.usage_between(today, today)
        focus = repo.focus_between(today, today)
        focus_seconds = sum(f.seconds for f in focus)
        work = analytics.total(rows, "work")
        work_goal = repo.get_int("goal_work_minutes") * 60
        focus_goal = repo.get_int("goal_focus_minutes") * 60

        if not self.controller.tracking_enabled:
            text = "Takip duraklatıldı"
        else:
            tracker = self.controller.tracker
            text = STATUS[tracker.status]
            if tracker.current:
                text += f"  ·  {tracker.current}"
        self.status.setText(text)

        self.total.set(fmt(analytics.total(rows)), "bilgisayar başında")
        self.work.set(fmt(work), f"hedef {fmt(work_goal)}", work / max(work_goal, 1))
        self.focus.set(fmt(focus_seconds),
                       f"hedef {fmt(focus_goal)} · {sum(f.completed for f in focus)} oturum",
                       focus_seconds / max(focus_goal, 1))
        self.fun.set(fmt(analytics.total(rows, "fun")))
        self.chart.set_data([f"{h:02d}" for h in range(24)],
                            [s / 60 for s in analytics.by_hour(rows)])
        self.table.fill([[p, c, fmt(s)] for p, c, _, s in analytics.by_app(rows)[:10]])
