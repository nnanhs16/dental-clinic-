"""Shared Dental Care workspace for personnel and system administration."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QMainWindow, QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)

from client.views.components.sidebar import Sidebar


class StaffWorkspace(QMainWindow):
    logout_requested = Signal()
    page_changed = Signal(str)

    def __init__(self, title, user=None):
        super().__init__()
        self.setWindowTitle(f"Dental Care - {title}")
        self.resize(1250, 750)
        self.setMinimumSize(1000, 650)
        container = QWidget()
        self.setCentralWidget(container)
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.sidebar = Sidebar(menus=(), account=title.upper())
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
        content.setStyleSheet("""
            QWidget#staffContent { background: #F4F6F9; }
            QLabel#staffTitle { color: #172B4D; font-size: 25px; font-weight: bold; }
            QLabel#staffStatus { color: #405577; }
            QPushButton { background: white; color: #172B4D; border: 1px solid #D9DEE7;
                          border-radius: 6px; padding: 7px 12px; }
            QPushButton:hover { background: #E8F0FE; }
            QPushButton:disabled { color: #8296B2; }
            QLineEdit, QComboBox { background: white; border: 1px solid #D9DEE7;
                                  border-radius: 6px; padding: 6px; }
            QTableWidget { background: white; alternate-background-color: #F4F6F9;
                           border: 1px solid #D9DEE7; gridline-color: #E2E8F0; }
            QHeaderView::section { background: #E8EFF6; color: #172B4D; border: 0;
                                   padding: 8px; font-weight: bold; }
        """)
        body = QVBoxLayout(content)
        body.setContentsMargins(24, 22, 24, 24)
        self.heading = QLabel()
        self.heading.setObjectName("staffTitle")
        body.addWidget(self.heading)
        self.status = QLabel()
        self.status.setObjectName("staffStatus")
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        body.addWidget(self.status)
        self.stack = QStackedWidget()
        body.addWidget(self.stack, 1)
        layout.addWidget(content, 1)
        self.workspace_pages = {}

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
