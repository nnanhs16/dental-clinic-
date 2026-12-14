"""Shared Dental Care workspace for personnel and system administration."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton, QSizePolicy, QStackedWidget, QVBoxLayout, QWidget,
)

from client.views.components.sidebar import Sidebar
from client.views.components.stat_card import StatCard


class StaffWorkspace(QMainWindow):
    CONTENT_STYLE = """
            QWidget#staffContent { background: #F4F6F9; }
            QFrame#staffHeader, QFrame#staffPanel {
                background: white; border: 1px solid #E2E8F0; border-radius: 10px;
            }
            QLabel { color: #334155; background: transparent; }
            QLabel#staffContext { color: #64748B; font-size: 12px; }
            QLabel#staffTitle { color: #172B4D; font-size: 25px; font-weight: bold; }
            QLabel#staffStatus { color: #405577; }
            QPushButton { background: white; color: #172B4D; border: 1px solid #D9DEE7;
                          border-radius: 6px; padding: 7px 12px; }
            QPushButton:hover { background: #E8F0FE; }
            QPushButton[primary="true"] { background: #278F8B; color: white;
                                         border-color: #278F8B; font-weight: bold; }
            QPushButton[primary="true"]:hover { background: #187B76; }
            QPushButton:disabled { color: #8296B2; }
            QLineEdit, QComboBox { background: white; color: #334155;
                                  border: 1px solid #D9DEE7; border-radius: 6px; padding: 6px; }
            QLineEdit { placeholder-text-color: #64748B; }
            QComboBox QAbstractItemView { background: white; color: #334155;
                                          selection-background-color: #DDF3F0; selection-color: #155E59; }
            QTableWidget { background: white; color: #334155; alternate-background-color: #F4F6F9;
                           border: 1px solid #E2E8F0; gridline-color: #EDF1F5;
                           selection-background-color: #DDF3F0; selection-color: #155E59; }
            QHeaderView::section { background: #E8EFF6; color: #172B4D; border: 0;
                                   padding: 8px; font-weight: bold; }
    """

    logout_requested = Signal()
    page_changed = Signal(str)

    def __init__(self, title, user=None):
        super().__init__()
        palette = self.palette()
        for role, color in {
            QPalette.ColorRole.Window: "#F4F6F9",
            QPalette.ColorRole.WindowText: "#334155",
            QPalette.ColorRole.Base: "#FFFFFF",
            QPalette.ColorRole.AlternateBase: "#F4F6F9",
            QPalette.ColorRole.Text: "#334155",
            QPalette.ColorRole.PlaceholderText: "#64748B",
            QPalette.ColorRole.Button: "#FFFFFF",
            QPalette.ColorRole.ButtonText: "#172B4D",
            QPalette.ColorRole.Highlight: "#DDF3F0",
            QPalette.ColorRole.HighlightedText: "#155E59",
        }.items():
            palette.setColor(role, QColor(color))
        self.setPalette(palette)
        self.setWindowTitle(f"Dental Care - {title}")
        self.resize(1250, 750)
        self.setMinimumSize(1000, 650)
        container = QWidget()
        self.setCentralWidget(container)
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.sidebar = Sidebar(menus=(), account=title.partition(" · ")[2].upper() or title.upper())
        self.sidebar.page_changed.connect(self.open_page)
        username = (user or {}).get("username")
        if username:
            name = QLabel(username)
            name.setTextFormat(Qt.TextFormat.PlainText)
            name.setStyleSheet("color: #AFC0D5; padding: 0 10px 8px;")
            self.sidebar.layout_main.addWidget(name)
        logout = QPushButton("Đăng xuất")
        logout.clicked.connect(self.logout_requested.emit)
        self.sidebar.layout_main.addWidget(logout)
        layout.addWidget(self.sidebar)

        content = QWidget()
        content.setObjectName("staffContent")
        content.setStyleSheet(self.CONTENT_STYLE)
        body = QVBoxLayout(content)
        body.setContentsMargins(24, 22, 24, 24)
        body.setSpacing(12)
        header = QFrame()
        header.setObjectName("staffHeader")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(18, 12, 18, 14)
        context = QLabel(title)
        context.setObjectName("staffContext")
        header_layout.addWidget(context)
        self.heading = QLabel()
        self.heading.setObjectName("staffTitle")
        header_layout.addWidget(self.heading)
        body.addWidget(header)
        self.status = QLabel()
        self.status.setObjectName("staffStatus")
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        body.addWidget(self.status)
        self.stack = QStackedWidget()
        body.addWidget(self.stack, 1)
        layout.addWidget(content, 1)
        self.workspace_pages = {}

    @staticmethod
    def render_metrics(layout, metrics):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()
        for title, value, description in metrics:
            card = StatCard(title, str(value), description)
            card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            layout.addWidget(card, 1)

    def add_workspace_page(self, key, title, widget):
        self.workspace_pages[key] = (title, widget)
        self.sidebar.add_menu_item(title, key)
        self.stack.addWidget(widget)
        if len(self.workspace_pages) == 1:
            self.sidebar.buttons[key].setChecked(True)
            self.heading.setText(title)

    def open_page(self, key):
        title, page = self.workspace_pages[key]
        self.heading.setText(title)
        self.status.clear()
        self.stack.setCurrentWidget(page)
        self.page_changed.emit(key)
