
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QSizePolicy,
)
from PySide6.QtCore import Signal, Qt


class ReceptionSidebar(QWidget):

    page_changed = Signal(str)
    logout_requested = Signal()

    def __init__(self):
        super().__init__()

        self.setFixedWidth(250)
        self.setObjectName("ReceptionSidebar")

        self.buttons = {}
        self.current_page = "dashboard"

        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 20, 16, 20)
        main_layout.setSpacing(10)

        # =========================
        # LOGO
        # =========================
        logo = QLabel("DENTAL CARE")
        logo.setObjectName("SidebarLogo")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setMinimumHeight(58)
        logo.setMaximumHeight(58)
        logo.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )
        main_layout.addWidget(logo)

        subtitle = QLabel("HỆ THỐNG LỄ TÂN")
        subtitle.setObjectName("SidebarSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setMinimumHeight(30)
        subtitle.setMaximumHeight(30)
        subtitle.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )
        main_layout.addWidget(subtitle)

        main_layout.addSpacing(14)
        main_layout.addWidget(self.create_divider())

        # =========================
        # MENU TITLE
        # =========================
        menu_title = QLabel("QUẢN LÝ")
        menu_title.setObjectName("MenuTitle")
        menu_title.setAlignment(
            Qt.AlignmentFlag.AlignVCenter
            | Qt.AlignmentFlag.AlignLeft
        )
        menu_title.setMinimumHeight(36)
        menu_title.setMaximumHeight(36)
        main_layout.addWidget(menu_title)

        # =========================
        # MENU ITEMS
        # =========================
        menu_items = [
            ("dashboard", "▦    Tổng quan"),
            ("patients", "♙    Hồ sơ bệnh nhân"),
            ("appointments", "▤    Lịch hẹn"),
        ]

        for page_id, title in menu_items:
            button = QPushButton(title)
            button.setObjectName("SidebarMenuButton")
            button.setCheckable(True)
            button.setAutoExclusive(False)
            button.setMinimumHeight(49)
            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )
            button.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed
            )

            button.clicked.connect(
                lambda checked=False, pid=page_id:
                    self.change_page(pid)
            )

            self.buttons[page_id] = button
            main_layout.addWidget(button)

        # =========================
        # SPACER
        # =========================
        main_layout.addStretch()
        main_layout.addWidget(self.create_divider())

        # =========================
        # LOGOUT
        # =========================
        self.logout_button = QPushButton("←    Đăng xuất")
        self.logout_button.setObjectName("LogoutButton")
        self.logout_button.setMinimumHeight(45)
        self.logout_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.logout_button.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        self.logout_button.clicked.connect(
            self.logout_requested.emit
        )

        main_layout.addWidget(self.logout_button)

        # =========================
        # STYLESHEET
        # =========================
        self.setStyleSheet("""
            QWidget#ReceptionSidebar {
                background-color: #172B4D;
            }

            QLabel#SidebarLogo {
                background-color: #172B4D;
                color: #FFFFFF;
                font-size: 22px;
                font-weight: bold;
                padding: 0px;
                margin: 0px;
            }

            QLabel#SidebarSubtitle {
                background-color: #172B4D;
                color: #B8CBE8;
                font-size: 12px;
                font-weight: bold;
                padding: 0px;
                margin: 0px;
            }

            QLabel#MenuTitle {
                background-color: #294568;
                color: #FFFFFF;
                font-size: 12px;
                font-weight: bold;
                padding-left: 12px;
                padding-right: 8px;
                border-radius: 3px;
                margin: 0px;
            }

            QPushButton#SidebarMenuButton {
                background-color: #294568;
                color: #FFFFFF;
                border: 1px solid transparent;
                border-radius: 8px;
                text-align: left;
                padding-left: 14px;
                padding-right: 8px;
                font-size: 13px;
                font-weight: 600;
            }

            QPushButton#SidebarMenuButton:hover {
                background-color: #3B82F6;
                color: #FFFFFF;
                border: 1px solid #60A5FA;
            }

            QPushButton#SidebarMenuButton:checked {
                background-color: #FFFFFF;
                color: #2563EB;
                border: 2px solid #2563EB;
                font-weight: bold;
            }

            QPushButton#SidebarMenuButton:checked:hover {
                background-color: #EFF6FF;
                color: #1D4ED8;
                border: 2px solid #2563EB;
            }

            QPushButton#LogoutButton {
                background-color: transparent;
                color: #DCE6F5;
                border: none;
                text-align: left;
                padding-left: 14px;
                border-radius: 8px;
                font-size: 13px;
                font-weight: 600;
            }

            QPushButton#LogoutButton:hover {
                background-color: #A93232;
                color: #FFFFFF;
            }

            QFrame {
                background-color: #526783;
                border: none;
                max-height: 2px;
            }
        """)

        # =========================
        # DEFAULT PAGE
        # =========================
        self.change_page("dashboard")

    def create_divider(self):
        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setFixedHeight(2)
        return divider

    def change_page(self, page_id):
        if page_id not in self.buttons:
            return

        self.current_page = page_id

        # Chỉ một menu được chọn
        for key, button in self.buttons.items():
            button.setChecked(key == page_id)

        self.page_changed.emit(page_id)
