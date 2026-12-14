
from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QLabel,
    QPushButton
)

from PySide6.QtCore import Signal


class PatientSidebar(QFrame):
    page_changed = Signal(str)
    logout_requested = Signal()

    def __init__(self):
        super().__init__()

        self.setFixedWidth(245)
        self.setObjectName("patientSidebar")

        self.setStyleSheet("""
            QFrame#patientSidebar {
                background-color: #172B4D;
                border: none;
            }

            QLabel#brand {
                color: white;
                font-size: 21px;
                font-weight: bold;
            }

            QLabel#subtitle {
                color: #AFC0D5;
                font-size: 11px;
            }

            QLabel#section {
                color: #8296B2;
                font-size: 10px;
                font-weight: bold;
                padding-left: 10px;
            }

            QPushButton {
                color: #D4DDE9;
                background-color: transparent;
                border: none;
                border-radius: 6px;
                text-align: left;
                padding: 12px;
                font-size: 13px;
            }

            QPushButton:hover {
                background-color: #29466B;
                color: white;
            }

            QPushButton:checked {
                background-color: #278F8B;
                color: white;
                font-weight: bold;
            }

            QPushButton#logout_button {
                color: #FFB4B4;
                background-color: transparent;
                border: 1px solid #425675;
                border-radius: 6px;
                text-align: left;
                padding: 12px;
                font-size: 13px;
            }

            QPushButton#logout_button:hover {
                background-color: #8B3030;
                color: white;
                border: 1px solid #8B3030;
            }
        """)

        self.layout_main = QVBoxLayout(self)

        self.layout_main.setContentsMargins(
            15, 25, 15, 20
        )

        self.layout_main.setSpacing(8)

        self.create_brand()
        self.create_menu()

        self.layout_main.addStretch()

        self.create_user_info()
        self.create_logout_button()

    def create_brand(self):
        brand = QLabel("DENTAL CARE")
        brand.setObjectName("brand")

        subtitle = QLabel("PATIENT PORTAL")
        subtitle.setObjectName("subtitle")

        self.layout_main.addWidget(brand)
        self.layout_main.addWidget(subtitle)
        self.layout_main.addSpacing(30)

    def create_menu(self):
        section = QLabel("DỊCH VỤ BỆNH NHÂN")
        section.setObjectName("section")

        self.layout_main.addWidget(section)

        menus = [
            ("⌂", "Trang chủ", "home"),
            ("✚", "Dịch vụ nha khoa", "services"),
            ("♙", "Đội ngũ bác sĩ", "doctors"),
            ("▤", "Lịch sử khám", "history"),
            ("♧", "Thông báo quyền lợi", "benefits"),
            ("♧", "Tài khoản cá nhân", "account"),
            ("☆", "Đánh giá dịch vụ", "reviews"),
            ("★", "Đánh giá bác sĩ", "doctor_reviews"),
        ]

        self.buttons = {}

        for icon, title, page_id in menus:
            button = QPushButton(
                f"{icon}    {title}"
            )

            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, p=page_id:
                self.change_page(p)
            )

            self.layout_main.addWidget(button)

            self.buttons[page_id] = button

        self.buttons["home"].setChecked(True)

    def change_page(self, page_id):
        for button in self.buttons.values():
            button.setChecked(False)

        if page_id in self.buttons:
            self.buttons[page_id].setChecked(True)

        self.page_changed.emit(page_id)

    def create_user_info(self):
        user = QLabel("♙  TÀI KHOẢN BỆNH NHÂN")

        user.setStyleSheet("""
            color: white;
            font-weight: bold;
            padding: 10px;
        """)

        self.layout_main.addWidget(user)

    def create_logout_button(self):
        self.logout_button = QPushButton(
            "↪    Đăng xuất"
        )

        self.logout_button.setObjectName(
            "logout_button"
        )

        self.logout_button.clicked.connect(
            self.logout_requested.emit
        )

        self.layout_main.addWidget(
            self.logout_button
        )
