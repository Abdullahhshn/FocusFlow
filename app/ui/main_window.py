from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (QApplication, QButtonGroup, QFrame, QHBoxLayout,
                               QMainWindow, QMenu, QPushButton, QStackedWidget,
                               QSystemTrayIcon, QVBoxLayout, QWidget)

from app.config import APP_NAME
from app.ui import theme
from app.ui.pages.apps import AppsPage
from app.ui.pages.dashboard import DashboardPage
from app.ui.pages.focus import FocusPage
from app.ui.pages.reports import ReportsPage
from app.ui.pages.settings import SettingsPage
from app.ui.widgets import label


def make_icon() -> QIcon:
    """İkon kodla çizilir; ayrı bir dosya gerekmez."""
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.transparent)
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(theme.ACCENT))
    p.drawEllipse(2, 2, 60, 60)
    p.setBrush(QColor("white"))
    p.drawEllipse(22, 22, 20, 20)
    p.end()
    return QIcon(pixmap)


class MainWindow(QMainWindow):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(make_icon())
        self.resize(1100, 780)
        self._ticks = 0
        self._quitting = False
        self._hint_shown = False

        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(200)
        side = QVBoxLayout(sidebar)
        side.addWidget(label(APP_NAME, "brand"))
        self.stack = QStackedWidget()
        self.nav = QButtonGroup(self)
        pages = [("Dashboard", DashboardPage), ("Uygulamalar", AppsPage),
                 ("Odak", FocusPage), ("Raporlar", ReportsPage), ("Ayarlar", SettingsPage)]
        for index, (text, page) in enumerate(pages):
            button = QPushButton(text)
            button.setCheckable(True)
            self.nav.addButton(button, index)
            side.addWidget(button)
            self.stack.addWidget(page(controller))
        side.addStretch()
        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(root)
        self.nav.idClicked.connect(self.show_page)
        self.nav.button(0).setChecked(True)

        self._build_tray()
        controller.ticked.connect(self.on_tick)
        controller.notify.connect(
            lambda title, body: self.tray.showMessage(title, body, make_icon(), 6000))

    def _build_tray(self):
        self.tray = QSystemTrayIcon(make_icon(), self)
        self.tray.setToolTip(APP_NAME)
        menu = QMenu(self)
        menu.addAction("FocusFlow'u aç", self.reveal)
        pause = QAction("Takibi duraklat", self, checkable=True)
        pause.toggled.connect(lambda on: self.controller.set_tracking(not on))
        menu.addAction(pause)
        menu.addSeparator()
        menu.addAction("Çıkış", self.quit)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(
            lambda reason: reason == QSystemTrayIcon.Trigger and self.reveal())
        self.tray.show()

    def show_page(self, index: int):
        self.stack.setCurrentIndex(index)
        self.stack.currentWidget().refresh()

    def reveal(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()
        self.stack.currentWidget().refresh()

    def on_tick(self):
        self._ticks += 1
        if not self.isVisible() or self.isMinimized():
            return  # gizliyken ekran çizilmez, takip sürer
        page = self.stack.currentWidget()
        # Sayaç saniyede bir, ağır istatistik sayfaları daha seyrek yenilenir
        every = 1 if isinstance(page, FocusPage) else 30 if isinstance(page, ReportsPage) else 5
        if self._ticks % every == 0:
            page.refresh()

    def quit(self):
        self._quitting = True
        self.controller.shutdown()
        self.tray.hide()
        QApplication.quit()

    def closeEvent(self, event):
        if self._quitting or not QSystemTrayIcon.isSystemTrayAvailable():
            self.controller.shutdown()
            event.accept()
            QApplication.quit()
            return
        event.ignore()
        self.hide()
        if not self._hint_shown:
            self._hint_shown = True
            self.tray.showMessage(APP_NAME, "Takip sistem tepsisinde devam ediyor.")
