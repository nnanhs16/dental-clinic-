
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QStackedWidget,
    QLabel,
)
from PySide6.QtCore import Qt, Signal

from client.views.doctor.dashboard_page import DashboardPage
from client.views.doctor.appointments_page import AppointmentsPage
from client.views.doctor.examination_page import MedicalRecordsPage


class DoctorMainWindow(QMainWindow):
    logout_requested = Signal()

    def __init__(self, controller, user_data=None, parent=None):
        super().__init__(parent)

        self.user_data = user_data or {}

        self.setWindowTitle("Dental Care - Bác sĩ")
        self.resize(1150, 720)

        # ==============================
        # ROOT
        # ==============================

        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ==============================
        # SIDEBAR
        # ==============================

        sidebar = QWidget()
        sidebar.setFixedWidth(245)
        sidebar.setStyleSheet("""
            QWidget {
                background-color: #172B4D;
            }
        """)

        side = QVBoxLayout(sidebar)
        side.setContentsMargins(15, 22, 15, 15)
        side.setSpacing(8)

        # Brand
        brand = QLabel("DENTAL CARE\nBÁC SĨ")
        brand.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 20px;
                font-weight: bold;
                background: transparent;
            }
        """)
        side.addWidget(brand)

        side.addSpacing(25)

        # ==============================
        # PAGES
        # ==============================

        self.stack = QStackedWidget()

        pages = [
            DashboardPage(controller),
            AppointmentsPage(controller),
            MedicalRecordsPage(controller),
        ]

        page_names = [
            "Tổng quan",
            "Lịch khám",
            "Hồ sơ bệnh án",
        ]

        self.nav_buttons = []

        for index, (name, page) in enumerate(zip(page_names, pages)):
            button = QPushButton(name)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setMinimumHeight(42)

            button.setStyleSheet("""
                QPushButton {
                    color: white;
                    text-align: left;
                    padding: 10px 14px;
                    border: none;
                    border-radius: 6px;
                    background: transparent;
                    font-size: 13px;
                }

                QPushButton:hover {
                    background-color: #29466F;
                }

                QPushButton:checked {
                    background-color: #258F8A;
                    font-weight: bold;
                }
            """)

            button.setCheckable(True)
            button.clicked.connect(
                lambda checked=False, i=index: self.change_page(i)
            )

            self.nav_buttons.append(button)
            side.addWidget(button)
            self.stack.addWidget(page)

        self.change_page(0)

        # ==============================
        # BOTTOM ACCOUNT AREA
        # ==============================

        side.addStretch()

        account_title = QLabel("♟  TÀI KHOẢN BÁC SĨ")
        account_title.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 12px;
                font-weight: bold;
                background: transparent;
                padding: 8px 4px;
            }
        """)
        side.addWidget(account_title)

        full_name = (
            self.user_data.get("full_name")
            or self.user_data.get("username")
            # or "Bác sĩ"
        )

        account_label = QLabel(full_name)
        account_label.setWordWrap(True)
        account_label.setStyleSheet("""
            QLabel {
                color: #D7E3F4;
                font-size: 13px;
                background: transparent;
                padding: 4px;
            }
        """)
        side.addWidget(account_label)

        # Logout
        logout_button = QPushButton("↪   Đăng xuất")
        logout_button.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_button.setMinimumHeight(42)

        logout_button.setStyleSheet("""
            QPushButton {
                color: white;
                text-align: left;
                padding: 10px 14px;
                border: 1px solid #405577;
                border-radius: 6px;
                background: transparent;
                font-size: 13px;
            }

            QPushButton:hover {
                background-color: #29466F;
            }
        """)

        logout_button.clicked.connect(
            self.logout_requested.emit
        )

        side.addWidget(logout_button)

        # ==============================
        # MAIN LAYOUT
        # ==============================

        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)

        self.setCentralWidget(root)

    def change_page(self, index):
        self.stack.setCurrentIndex(index)

        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)
