from datetime import date, timedelta

from PySide6.QtWidgets import QCheckBox, QComboBox, QHBoxLayout, QLineEdit, QPushButton

from app import analytics, config
from app.analytics import fmt
from app.ui.widgets import Card, Page, Table, label

RANGES = [("Bugün", 1), ("Son 7 gün", 7), ("Son 30 gün", 30)]
KINDS = [("Çalışma", "work"), ("Eğlence", "fun"), ("Diğer", "other")]


class AppsPage(Page):
    def __init__(self, controller):
        super().__init__("Uygulamalar")
        self.repo = controller.repo

        self.range = QComboBox()
        for text, days in RANGES:
            self.range.addItem(text, days)
        self.range.currentIndexChanged.connect(self.refresh)
        self.box.addWidget(self.range)

        usage = Card("Kullanım süreleri")
        self.table = Table(["Uygulama", "Kategori", "Süre"])
        usage.box.addWidget(self.table)
        self.box.addWidget(usage, 1)

        rule = Card("Uygulama kuralı")
        row = QHBoxLayout()
        self.app_combo, self.cat_combo = QComboBox(), QComboBox()
        self.app_combo.setMinimumWidth(230)
        self.excluded = QCheckBox("Takip dışı bırak")
        save = QPushButton("Kaydet")
        save.setObjectName("primary")
        save.clicked.connect(self.save_rule)
        self.app_combo.currentIndexChanged.connect(self.load_rule)
        for w in (self.app_combo, self.cat_combo, self.excluded, save):
            row.addWidget(w)
        row.addStretch()
        rule.box.addLayout(row)
        self.box.addWidget(rule)

        custom = Card("Yeni kategori")
        row = QHBoxLayout()
        self.new_name = QLineEdit()
        self.new_name.setPlaceholderText("Kategori adı (ör. Okul)")
        self.new_kind = QComboBox()
        for text, kind in KINDS:
            self.new_kind.addItem(f"Sayılacağı tür: {text}", kind)
        add = QPushButton("Ekle")
        add.clicked.connect(self.add_category)
        for w in (self.new_name, self.new_kind, add):
            row.addWidget(w)
        custom.box.addLayout(row)
        self.message = label("", "muted")
        custom.box.addWidget(self.message)
        self.box.addWidget(custom)

        self.reload_combos()

    def reload_combos(self):
        """Listeler yalnızca gerektiğinde yenilenir; kullanıcının seçimi korunur."""
        selected = self.app_combo.currentData()
        self.apps = {a.process: a for a in self.repo.apps()}
        self.app_combo.blockSignals(True)
        self.app_combo.clear()
        for process in self.apps:
            self.app_combo.addItem(process, process)
        self.app_combo.setCurrentIndex(max(0, self.app_combo.findData(selected)))
        self.app_combo.blockSignals(False)
        self.cat_combo.clear()
        self.cat_combo.addItem(config.UNCATEGORIZED, None)
        for c in self.repo.categories():
            self.cat_combo.addItem(c.name, c.id)
        self.load_rule()

    def load_rule(self):
        app = self.apps.get(self.app_combo.currentData())
        if app:
            self.cat_combo.setCurrentIndex(max(0, self.cat_combo.findData(app.category_id)))
            self.excluded.setChecked(app.excluded)

    def save_rule(self):
        process = self.app_combo.currentData()
        if process:
            self.repo.set_rule(process, self.cat_combo.currentData(), self.excluded.isChecked())
            self.reload_combos()
            self.refresh()

    def add_category(self):
        if self.repo.add_category(self.new_name.text(), self.new_kind.currentData()):
            self.message.setText("Kategori eklendi.")
            self.new_name.clear()
            self.reload_combos()
        else:
            self.message.setText("Ad boş olamaz ve mevcut bir kategoriyle aynı olamaz.")

    def showEvent(self, event):
        self.reload_combos()
        super().showEvent(event)

    def refresh(self):
        today = date.today()
        rows = self.repo.usage_between(today - timedelta(days=self.range.currentData() - 1), today)
        self.table.fill([[p, c, fmt(s)] for p, c, _, s in analytics.by_app(rows)])
