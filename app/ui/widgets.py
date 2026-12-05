import pyqtgraph as pg
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QAbstractItemView, QFrame, QHeaderView, QLabel,
                               QProgressBar, QTableWidget, QTableWidgetItem,
                               QVBoxLayout, QWidget)

from app.ui import theme


def label(text: str = "", name: str = "") -> QLabel:
    widget = QLabel(text)
    widget.setTextFormat(Qt.PlainText)
    if name:
        widget.setObjectName(name)
    return widget


class Card(QFrame):
    def __init__(self, title: str = ""):
        super().__init__()
        self.setObjectName("card")
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(16, 14, 16, 14)
        self.box.setSpacing(8)
        if title:
            self.box.addWidget(label(title, "cardTitle"))


class StatCard(Card):
    def __init__(self, title: str, progress: bool = False):
        super().__init__(title)
        self.value = label("0 dk", "value")
        self.note = label("", "muted")
        self.box.addWidget(self.value)
        self.bar = None
        if progress:
            self.bar = QProgressBar()
            self.bar.setTextVisible(False)
            self.box.addWidget(self.bar)
        self.box.addWidget(self.note)
        self.box.addStretch()

    def set(self, value: str, note: str = "", ratio: float | None = None):
        self.value.setText(value)
        self.note.setText(note)
        if self.bar is not None and ratio is not None:
            self.bar.setValue(min(100, int(ratio * 100)))


class BarChart(pg.PlotWidget):
    def __init__(self, unit: str):
        super().__init__(background=theme.PANEL)
        self.setMouseEnabled(x=False, y=False)
        self.setMenuEnabled(False)
        self.hideButtons()
        self.setMinimumHeight(190)
        self.setLabel("left", unit, color=theme.MUTED)
        self.showGrid(y=True, alpha=0.15)

    def set_data(self, labels: list[str], values: list[float], color: str = theme.ACCENT):
        self.clear()
        xs = list(range(len(values)))
        self.addItem(pg.BarGraphItem(x=xs, height=values, width=0.62, brush=color, pen=None))
        step = max(1, len(labels) // 12)
        self.getAxis("bottom").setTicks([[(i, labels[i]) for i in xs[::step]]])
        self.setXRange(-0.6, len(values) - 0.4, padding=0)
        self.setYRange(0, max(max(values, default=0) * 1.15, 1), padding=0)


class Table(QTableWidget):
    def __init__(self, headers: list[str]):
        super().__init__(0, len(headers))
        self.setHorizontalHeaderLabels(headers)
        self.verticalHeader().hide()
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.NoSelection)
        self.setShowGrid(False)
        self.setAlternatingRowColors(True)
        self.setFocusPolicy(Qt.NoFocus)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.horizontalHeader().setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.setMinimumHeight(170)

    def fill(self, rows: list[list[str]]):
        self.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, text in enumerate(row):
                self.setItem(r, c, QTableWidgetItem(str(text)))


class Page(QWidget):
    def __init__(self, title: str):
        super().__init__()
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(24, 20, 24, 20)
        self.box.setSpacing(14)
        self.box.addWidget(label(title, "title"))

    def refresh(self):
        """Sayfa görünürken periyodik olarak çağrılır."""
