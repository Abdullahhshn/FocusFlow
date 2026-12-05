from datetime import date, datetime, timedelta

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QPushButton

from app.analytics import fmt
from app.focus.pomodoro import BREAK, FOCUS, IDLE
from app.ui.widgets import Card, Page, Table, label


class FocusPage(Page):
    def __init__(self, controller):
        super().__init__("Odak")
        self.controller = controller
        timer = controller.focus

        card = Card()
        self.phase = label("", "muted")
        self.clock = label("25:00", "clock")
        for w in (self.phase, self.clock):
            w.setAlignment(Qt.AlignCenter)
            card.box.addWidget(w)
        row = QHBoxLayout()
        row.addStretch()

        def button(text, action, primary=False):
            b = QPushButton(text)
            if primary:
                b.setObjectName("primary")
            b.clicked.connect(lambda: (action(), self.refresh()))
            row.addWidget(b)
            return b

        button("Pomodoro başlat", lambda: timer.start_focus(datetime.now()), True)
        button("Serbest oturum", lambda: timer.start_focus(datetime.now(), free=True))
        button("Mola", timer.start_break)
        self.pause = button("Duraklat", timer.toggle_pause)
        self.stop = button("Bitir", timer.stop)
        row.addStretch()
        card.box.addLayout(row)
        self.box.addWidget(card)

        history = Card("Son 7 günün oturumları")
        self.table = Table(["Başlangıç", "Tür", "Süre", "Durum"])
        history.box.addWidget(self.table)
        self.box.addWidget(history, 1)

    def refresh(self):
        timer = self.controller.focus
        minutes, seconds = divmod(timer.display_seconds, 60)
        self.clock.setText(f"{minutes:02d}:{seconds:02d}")
        name = {IDLE: "Hazır", FOCUS: "Odaklanma", BREAK: "Mola"}[timer.phase]
        if timer.paused:
            name += " (duraklatıldı)"
        self.phase.setText(f"{name}  ·  tamamlanan tur: {timer.rounds}")
        self.pause.setText("Devam et" if timer.paused else "Duraklat")
        self.pause.setEnabled(timer.phase != IDLE)
        self.stop.setEnabled(timer.phase != IDLE)

        today = date.today()
        self.table.fill([
            [f"{s.start:%d.%m %H:%M}",
             f"Pomodoro {s.planned_seconds // 60} dk" if s.planned_seconds else "Serbest",
             fmt(s.seconds),
             "Tamamlandı" if s.completed else "Yarım"]
            for s in self.controller.repo.focus_between(today - timedelta(days=6), today)])
