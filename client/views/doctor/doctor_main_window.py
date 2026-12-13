
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QStackedWidget,
    QLabel,
    QFrame,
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

        self.setWindowTitle("Dental Care | Bác sĩ")
        self.resize(1250, 780)
        self.setMinimumSize(1050, 650)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #F4F7FB;
            }

            QWidget {
                font-family: "Segoe UI";
            }
        """)

        # ==============================
        # ROOT
        # ==============================

        root = QWidget()
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ==============================
        # SIDEBAR
        # ==============================

        sidebar = QFrame()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #172B4D;
                border: none;
            }
        """)

        side = QVBoxLayout(sidebar)
        side.setContentsMargins(18, 28, 18, 20)
        side.setSpacing(10)

        # BRAND
        brand = QLabel("DENTAL CARE")
        brand.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-size: 21px;
                font-weight: 800;
                letter-spacing: 1px;
                background: transparent;
            }
        """)
        side.addWidget(brand)

        subtitle = QLabel("HỆ THỐNG QUẢN LÝ PHÒNG KHÁM")
        subtitle.setStyleSheet("""
            QLabel {
                color: #AFC3DF;
                font-size: 9px;
                font-weight: 600;
                background: transparent;
            }
        """)
        side.addWidget(subtitle)

        side.addSpacing(28)

        # MENU TITLE
        menu_title = QLabel("CHỨC NĂNG")
        menu_title.setStyleSheet("""
            QLabel {
                color: #91A8C8;
                font-size: 10px;
                font-weight: bold;
                padding-left: 10px;
                background: transparent;
            }
        """)
        side.addWidget(menu_title)
        side.addSpacing(5)

        # ==============================
        # PAGES
        # ==============================

        self.stack = QStackedWidget()

        pages = [
            DashboardPage(controller),
            AppointmentsPage(controller),
            MedicalRecordsPage(controller),
        ]

        menu_items = [
            ("▦", "Tổng quan"),
            ("▣", "Lịch khám"),
            ("▤", "Hồ sơ bệnh án"),
        ]

        self.nav_buttons = []

        for index, (icon, name) in enumerate(menu_items):
            button = QPushButton(f"  {icon}      {name}")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setCheckable(True)
            button.setMinimumHeight(48)

            button.setStyleSheet("""
                QPushButton {
                    color: #D6E2F2;
                    background-color: transparent;
                    border: none;
                    border-radius: 9px;
                    text-align: left;
                    padding: 0 14px;
                    font-size: 13px;
                    font-weight: 500;
                }

                QPushButton:hover {
                    background-color: #29466F;
                    color: white;
                }

                QPushButton:checked {
                    background-color: #258F8A;
                    color: white;
                    font-weight: bold;
                    border-left: 4px solid #70E0D3;
                    padding-left: 10px;
                }
            """)

            button.clicked.connect(
                lambda checked=False, i=index: self.change_page(i)
            )

            self.nav_buttons.append(button)
            side.addWidget(button)
            self.stack.addWidget(pages[index])

        side.addStretch()

        # ==============================
        # ACCOUNT AREA
        # ==============================

        account_frame = QFrame()
        account_frame.setStyleSheet("""
            QFrame {
                background-color: #203A60;
                border: 1px solid #355477;
                border-radius: 10px;
            }
        """)

        account_layout = QVBoxLayout(account_frame)
        account_layout.setContentsMargins(13, 13, 13, 13)
        account_layout.setSpacing(7)

        account_title = QLabel("TÀI KHOẢN")
        account_title.setStyleSheet("""
            QLabel {
                color: #91A8C8;
                font-size: 10px;
                font-weight: bold;
                background: transparent;
                border: none;
            }
        """)
        account_layout.addWidget(account_title)

        full_name = (
            self.user_data.get("full_name")
            or self.user_data.get("username")
            or "Bác sĩ"
        )

        account_label = QLabel(f"👨‍⚕️  {full_name}")
        account_label.setWordWrap(True)
        account_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 13px;
                font-weight: 600;
                background: transparent;
                border: none;
            }
        """)
        account_layout.addWidget(account_label)

        side.addWidget(account_frame)
        side.addSpacing(10)

        # ==============================
        # LOGOUT
        # ==============================

        logout_button = QPushButton("↪    Đăng xuất")
        logout_button.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_button.setMinimumHeight(43)

        logout_button.setStyleSheet("""
            QPushButton {
                color: #F3CACA;
                background-color: transparent;
                border: 1px solid #526985;
                border-radius: 8px;
                text-align: left;
                padding-left: 14px;
                font-size: 13px;
                font-weight: 600;
            }

            QPushButton:hover {
                background-color: #9D3D49;
                border-color: #9D3D49;
                color: white;
            }

            QPushButton:pressed {
                background-color: #7F2935;
            }
        """)

        logout_button.clicked.connect(
            self.logout_requested.emit
        )

        side.addWidget(logout_button)

        # ==============================
        # MAIN CONTENT
        # Không sử dụng TOP BAR
        # ==============================

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        content_layout.addWidget(self.stack, 1)

        # ==============================
        # ROOT LAYOUT
        # ==============================

        root_layout.addWidget(sidebar)
        root_layout.addWidget(content, 1)

        self.setCentralWidget(root)

        # Mặc định mở Dashboard
        self.change_page(0)

    # ==============================
    # CHANGE PAGE
    # ==============================

    def change_page(self, index):
        if index < 0 or index >= self.stack.count():
            return

        self.stack.setCurrentIndex(index)

        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)
