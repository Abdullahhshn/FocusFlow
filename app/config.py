"""Uygulama sabitleri ve dosya yolları."""
import os
import sys
from pathlib import Path

APP_NAME = "FocusFlow"


def data_dir() -> Path:
    """Veritabanı ve log klasörü. Windows'ta %LOCALAPPDATA%\\FocusFlow."""
    override = os.environ.get("FOCUSFLOW_DATA")
    if override:
        path = Path(override)
    elif sys.platform == "win32":
        path = Path(os.environ.get("LOCALAPPDATA", Path.home())) / APP_NAME
    else:
        path = Path.home() / ".local" / "share" / APP_NAME
    path.mkdir(parents=True, exist_ok=True)
    return path


DEFAULT_SETTINGS = {
    "idle_seconds": "180",
    "save_titles": "0",
    "autostart": "1",
    "notifications": "1",
    "focus_minutes": "25",
    "short_break_minutes": "5",
    "long_break_minutes": "15",
    "long_break_every": "4",
    "goal_focus_minutes": "100",
    "goal_work_minutes": "240",
    "goal_notified": "",  # hedef bildirimi gönderilen son gün
}

# (ad, tür, renk) - tür: work | fun | other
DEFAULT_CATEGORIES = [
    ("Çalışma", "work", "#4ade80"),
    ("Eğlence", "fun", "#f472b6"),
    ("İletişim", "other", "#60a5fa"),
    ("Diğer", "other", "#94a3b8"),
]

UNCATEGORIZED = "Sınıflandırılmamış"

DEFAULT_RULES = {
    "Çalışma": ["code.exe", "devenv.exe", "pycharm64.exe", "idea64.exe", "rider64.exe",
                "windowsterminal.exe", "ssms.exe", "winword.exe", "excel.exe",
                "powerpnt.exe", "rustrover64.exe"],
    "Eğlence": ["steam.exe", "steamwebhelper.exe", "epicgameslauncher.exe",
                "spotify.exe", "vlc.exe"],
    "İletişim": ["discord.exe", "slack.exe", "ms-teams.exe", "telegram.exe",
                 "whatsapp.exe", "outlook.exe"],
}
