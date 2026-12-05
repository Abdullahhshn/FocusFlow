BG, PANEL, PANEL_2 = "#0f1117", "#181b24", "#222634"
TEXT, MUTED, ACCENT = "#e6e8ef", "#8b91a5", "#7c6cf6"

STYLE = f"""
QWidget {{ background: {BG}; color: {TEXT}; font-family: 'Segoe UI'; font-size: 13px; }}
QLabel {{ background: transparent; }}
#sidebar {{ background: {PANEL}; }}
#sidebar QPushButton {{ background: transparent; text-align: left; padding: 11px 16px;
    border: none; border-radius: 8px; color: {MUTED}; }}
#sidebar QPushButton:hover {{ background: {PANEL_2}; color: {TEXT}; }}
#sidebar QPushButton:checked {{ background: {ACCENT}; color: white; font-weight: 600; }}
#brand {{ font-size: 20px; font-weight: 700; padding: 8px 6px 18px; }}
#card {{ background: {PANEL}; border-radius: 12px; }}
#card QWidget {{ background: transparent; }}
#title {{ font-size: 24px; font-weight: 700; }}
#cardTitle {{ color: {MUTED}; font-size: 12px; }}
#value {{ font-size: 26px; font-weight: 700; }}
#muted {{ color: {MUTED}; }}
#clock {{ font-size: 76px; font-weight: 700; }}
QPushButton {{ background: {PANEL_2}; border: none; border-radius: 8px; padding: 9px 18px; }}
QPushButton:hover {{ background: #2d3244; }}
QPushButton#primary, #card QPushButton#primary {{ background: {ACCENT}; color: white; font-weight: 600; }}
#card QPushButton, #card QComboBox, #card QSpinBox, #card QLineEdit {{ background: {PANEL_2}; }}
QPushButton:disabled {{ color: #5b6072; }}
QProgressBar, #card QProgressBar {{ background: {PANEL_2}; border: none; border-radius: 4px;
    max-height: 8px; min-height: 8px; }}
QProgressBar::chunk {{ background: {ACCENT}; border-radius: 4px; }}
QTableWidget, #card QTableWidget {{ background: {PANEL}; border: none; gridline-color: transparent;
    alternate-background-color: #1c202b; }}
QHeaderView::section {{ background: {PANEL}; color: {MUTED}; border: none; padding: 8px; }}
QComboBox, QSpinBox, QLineEdit {{ background: {PANEL_2}; border: 1px solid #30354a;
    border-radius: 6px; padding: 6px 8px; min-height: 18px; }}
QComboBox QAbstractItemView {{ background: {PANEL_2}; selection-background-color: {ACCENT}; }}
QScrollArea {{ border: none; }}
QCheckBox::indicator {{ width: 14px; height: 14px; border: 1px solid #4a5068;
    border-radius: 4px; background: {PANEL_2}; }}
QCheckBox::indicator:checked {{ background: {ACCENT}; border-color: {ACCENT}; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 0; }}
QScrollBar::handle:vertical {{ background: #30354a; border-radius: 5px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
"""
