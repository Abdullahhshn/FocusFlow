"""FocusFlow giriş noktası.  `python main.py [--minimized]`"""
import logging
import sys
from logging.handlers import RotatingFileHandler

from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication, QSystemTrayIcon

from app.config import APP_NAME, data_dir
from app.controller import Controller
from app.database.repository import Repository
from app.system import autostart
from app.ui.main_window import MainWindow
from app.ui.theme import STYLE


def main() -> int:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[RotatingFileHandler(data_dir() / "focusflow.log",
                                      maxBytes=500_000, backupCount=2, encoding="utf-8")])
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    app.setQuitOnLastWindowClosed(False)

    # Tek örnek: ikinci kez açılırsa çalışan pencere öne gelir (süre iki kez sayılmaz)
    socket = QLocalSocket()
    socket.connectToServer(APP_NAME)
    if socket.waitForConnected(300):
        return 0
    QLocalServer.removeServer(APP_NAME)
    server = QLocalServer()
    server.listen(APP_NAME)

    repo = Repository(data_dir() / "focusflow.db")
    autostart.set_enabled(repo.get("autostart") == "1")
    controller = Controller(repo)
    window = MainWindow(controller)
    server.newConnection.connect(window.reveal)
    app.aboutToQuit.connect(controller.shutdown)

    controller.start()
    if "--minimized" not in sys.argv or not QSystemTrayIcon.isSystemTrayAvailable():
        window.show()
    code = app.exec()
    repo.close()
    return code


if __name__ == "__main__":
    sys.exit(main())
