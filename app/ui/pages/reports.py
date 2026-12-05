from datetime import date, timedelta

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QScrollArea, QVBoxLayout, QWidget, QFrame

from app import analytics
from app.analytics import fmt
from app.ui.widgets import BarChart, Card, Page, StatCard, Table

DAYS = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]


def change_text(value):
    if value is None:
        return "önceki dönemde veri yok"
    return f"önceki döneme göre {'+' if value >= 0 else ''}{value:.0f}%"


class ReportsPage(Page):
    def __init__(self, controller):
        super().__init__("Raporlar")
        self.repo = controller.repo
        self.range = QComboBox()
        self.range.addItem("Haftalık (son 7 gün)", 7)
        self.range.addItem("Aylık (son 30 gün)", 30)
        self.range.currentIndexChanged.connect(self.refresh)
        self.box.addWidget(self.range)

        content = QWidget()
        body = QVBoxLayout(content)
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(14)

        row = QHBoxLayout()
        self.total = StatCard("Toplam kullanım")
        self.work = StatCard("Çalışma süresi")
        self.best = StatCard("En verimli saat")
        for card in (self.total, self.work, self.best):
            row.addWidget(card)
        body.addLayout(row)

        def chart(title):
            card = Card(title)
            widget = BarChart("saat")
            card.box.addWidget(widget)
            body.addWidget(card)
            return widget

        self.usage_chart = chart("Günlük toplam kullanım")
        self.work_chart = chart("Günlük çalışma süresi")

        def table(title, headers):
            card = Card(title)
            widget = Table(headers)
            widget.setMinimumHeight(210)
            card.box.addWidget(widget)
            body.addWidget(card)
            return widget

        self.categories = table("Kategori dağılımı", ["Kategori", "Süre", "Pay"])
        self.goals = table("Hedef geçmişi (14 gün)", ["Gün", "Odak", "Çalışma"])

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(content)
        self.box.addWidget(scroll, 1)

    def refresh(self):
        today, days = date.today(), self.range.currentData()
        data = analytics.compare(self.repo, today, days)
        rows, first = data["rows"], data["first"]
        total = analytics.total(rows)

        self.total.set(fmt(total), change_text(data["total_change"]))
        self.work.set(fmt(analytics.total(rows, "work")), change_text(data["work_change"]))
        hours = analytics.by_hour(rows, "work")
        if max(hours) > 0:
            best = hours.index(max(hours))
            self.best.set(f"{best:02d}:00 - {(best + 1) % 24:02d}:00", "en çok çalışma süresi")
        else:
            self.best.set("-", "henüz çalışma kaydı yok")

        dates = [first + timedelta(days=i) for i in range(days)]
        names = [DAYS[d.weekday()] if days == 7 else f"{d:%d}" for d in dates]
        self.usage_chart.set_data(names, [s / 3600 for s in analytics.by_day(rows, first, days)])
        self.work_chart.set_data(
            names, [s / 3600 for s in analytics.by_day(rows, first, days, "work")], "#4ade80")
        self.categories.fill([[name, fmt(s), f"{s / total * 100:.0f}%" if total else "-"]
                              for name, _, s in analytics.by_category(rows)])

        def goal(done, target):
            mark = "✓" if done >= target else "·"
            return f"{mark} {fmt(done)} / {fmt(target)}"

        self.goals.fill([[f"{g['day']:%d.%m.%Y}", goal(g["focus"], g["focus_goal"]),
                          goal(g["work"], g["work_goal"])]
                         for g in analytics.goal_history(self.repo, today)])
