
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QStackedWidget,
)
from PySide6.QtCore import Qt, Signal

from client.views.assistant.dashboard_page import DashboardPage
from client.views.assistant.preparation_page import PreparationPage
from client.views.assistant.support_page import SupportPage


class AssistantMainWindow(QMainWindow):
    logout_requested = Signal()

    def __init__(self, assistant_controller, user=None):
        super().__init__()

        self.assistant_controller = assistant_controller
        self.user = user or {}

        self.setWindowTitle("Dental Care - Phụ tá")
        self.resize(1200, 750)
        self.setMinimumSize(1000, 650)

        self.setup_ui()

    def setup_ui(self):
        # ==============================
        # CENTRAL WIDGET
        # ==============================

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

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

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 22, 15, 15)
        sidebar_layout.setSpacing(8)

        # Brand
        brand_label = QLabel("DENTAL CARE\nPHỤ TÁ")

        brand_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 20px;
                font-weight: bold;
                background: transparent;
            }
        """)

        sidebar_layout.addWidget(brand_label)
        sidebar_layout.addSpacing(25)

        # ==============================
        # NAVIGATION BUTTONS
        # ==============================

        self.dashboard_button = self.create_nav_button(
            "Tổng quan"
        )

        self.preparation_button = self.create_nav_button(
            "Chuẩn bị dụng cụ"
        )

        self.support_button = self.create_nav_button(
            "Hỗ trợ bác sĩ"
        )

        self.nav_buttons = [
            self.dashboard_button,
            self.preparation_button,
            self.support_button,
        ]

        for button in self.nav_buttons:
            sidebar_layout.addWidget(button)

        # ==============================
        # ACCOUNT SECTION
        # ==============================

        sidebar_layout.addStretch()

        account_title = QLabel(
            "♟  TÀI KHOẢN PHỤ TÁ"
        )

        account_title.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 12px;
                font-weight: bold;
                background: transparent;
                padding: 8px 4px;
            }
        """)

        sidebar_layout.addWidget(account_title)

        # Không hiển thị tên tài khoản ở đây

        # ==============================
        # LOGOUT BUTTON
        # ==============================

        self.logout_button = QPushButton(
            "↪   Đăng xuất"
        )

        self.logout_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.logout_button.setMinimumHeight(42)

        self.logout_button.setStyleSheet("""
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

        sidebar_layout.addWidget(self.logout_button)

        # ==============================
        # MAIN CONTENT
        # ==============================

        content_widget = QWidget()

        content_widget.setStyleSheet("""
            QWidget {
                background-color: #F4F6F9;
            }
        """)

        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(
            25, 20, 25, 25
        )
        content_layout.setSpacing(15)

        # Không thêm header_label ở đây,
        # vì mỗi page đã có tiêu đề riêng.

        # ==============================
        # STACKED WIDGET
        # ==============================

        self.stack = QStackedWidget()

        content_layout.addWidget(self.stack)

        # ==============================
        # PAGES
        # ==============================

        self.dashboard_page = DashboardPage(
            self.assistant_controller
        )

        self.preparation_page = PreparationPage(
            self.assistant_controller
        )

        # Đồng bộ lịch hẹn đang chọn giữa hai trang
        self.dashboard_page.appointment_selected.connect(
            self.preparation_page.set_selected_appointment
        )

        self.support_page = SupportPage(
            self.assistant_controller
        )

        self.stack.addWidget(
            self.dashboard_page
        )

        self.stack.addWidget(
            self.preparation_page
        )

        self.stack.addWidget(
            self.support_page
        )

        # ==============================
        # ADD TO MAIN LAYOUT
        # ==============================

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content_widget, 1)

        # ==============================
        # NAVIGATION EVENTS
        # ==============================

        self.dashboard_button.clicked.connect(
            lambda: self.switch_page(0)
        )

        self.preparation_button.clicked.connect(
            lambda: self.switch_page(1)
        )

        self.support_button.clicked.connect(
            lambda: self.switch_page(2)
        )

        self.logout_button.clicked.connect(
            self.logout
        )

        # Mặc định mở Tổng quan
        self.switch_page(0)

    # ==============================
    # CREATE NAVIGATION BUTTON
    # ==============================

    def create_nav_button(self, text):
        button = QPushButton(text)

        button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        button.setMinimumHeight(42)
        button.setCheckable(True)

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

        return button

    # ==============================
    # SWITCH PAGE
    # ==============================

    def switch_page(self, index):
        self.stack.setCurrentIndex(index)

        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)

        page = self.stack.widget(index)

        if index == 1:
            # Truyền lịch hẹn đang chọn sang trang chuẩn bị
            appointment_id = (
                self.dashboard_page.selected_appointment_id
            )

            self.preparation_page.set_selected_appointment(
                appointment_id
            )

        elif hasattr(page, "load_data"):
            page.load_data()
    # ==============================
    # LOGOUT
    # ==============================

    def logout(self):
        self.logout_requested.emit()
