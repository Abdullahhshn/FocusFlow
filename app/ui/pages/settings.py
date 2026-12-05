from datetime import date

from PySide6.QtWidgets import (QAbstractSpinBox, QCheckBox, QFormLayout, QPushButton,
                               QSpinBox)

from app.config import data_dir
from app.system import autostart
from app.ui.widgets import Card, Page, label

NUMBERS = [("idle_seconds", "Boşta sayılma süresi (sn)", 30, 3600),
           ("focus_minutes", "Odak süresi (dk)", 1, 180),
           ("short_break_minutes", "Kısa mola (dk)", 1, 60),
           ("long_break_minutes", "Uzun mola (dk)", 1, 90),
           ("long_break_every", "Kaç turda bir uzun mola", 2, 10),
           ("goal_focus_minutes", "Günlük odak hedefi (dk)", 5, 960),
           ("goal_work_minutes", "Günlük çalışma hedefi (dk)", 5, 960)]
FLAGS = [("autostart", "Windows açıldığında başlat"),
         ("notifications", "Bildirimleri göster"),
         ("save_titles", "Pencere başlıklarını da kaydet (gizlilik: varsayılan kapalı)")]


class SettingsPage(Page):
    def __init__(self, controller):
        super().__init__("Ayarlar")
        self.repo = controller.repo
        card = Card()
        form = QFormLayout()
        form.setSpacing(10)
        self.spins, self.checks = {}, {}
        for key, text, low, high in NUMBERS:
            spin = QSpinBox()
            spin.setRange(low, high)
            spin.setButtonSymbols(QAbstractSpinBox.NoButtons)
            spin.setValue(self.repo.get_int(key))
            form.addRow(text, spin)
            self.spins[key] = spin
        for key, text in FLAGS:
            check = QCheckBox(text)
            check.setChecked(self.repo.get(key) == "1")
            form.addRow(check)
            self.checks[key] = check
        card.box.addLayout(form)
        save = QPushButton("Kaydet")
        save.setObjectName("primary")
        save.clicked.connect(self.save)
        card.box.addWidget(save)
        self.message = label("", "muted")
        card.box.addWidget(self.message)
        self.box.addWidget(card)
        self.box.addWidget(label(f"Veriler yalnızca bu bilgisayarda: {data_dir()}", "muted"))
        self.box.addStretch()

    def save(self):
        for key, spin in self.spins.items():
            self.repo.set(key, spin.value())
        for key, check in self.checks.items():
            self.repo.set(key, "1" if check.isChecked() else "0")
        self.repo.snapshot_goal(date.today())
        ok = autostart.set_enabled(self.checks["autostart"].isChecked())
        self.message.setText("Kaydedildi." if ok else
                             "Kaydedildi. (Otomatik başlatma ayarlanamadı.)")
