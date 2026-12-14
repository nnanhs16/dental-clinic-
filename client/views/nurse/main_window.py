from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QStackedWidget, QLabel, QFrame
)
from PySide6.QtCore import Qt, Signal

from client.models.nurse.nurse_appointment_model import NurseAppointmentModel
from client.models.nurse.preparation_model import PreparationModel
from client.controllers.nurse.preparation_controller import PreparationController

from client.views.nurse.pages.dashboard_page import NurseDashboardPage
from client.views.nurse.pages.patient_page import NursePatientPage
from client.views.nurse.pages.preparation_page import PreparationPage

from client.models.nurse.medical_record_model import NurseMedicalRecordModel
from client.controllers.nurse.medical_record_controller import NurseMedicalRecordController
from client.views.nurse.pages.medical_record_page import NurseMedicalRecordPage


class NurseMainWindow(QMainWindow):
    logout_requested = Signal()


    def __init__(self, socket_service=None, user_data=None):
        super().__init__()

        self.socket_service = socket_service
        self.user_data = user_data or {}

        self.setWindowTitle("Dental Care - Hệ thống Y tá")
        self.setMinimumSize(1200, 750)

        self.appointment_model = NurseAppointmentModel(socket_service)
        self.preparation_model = PreparationModel(socket_service)

        self.controller = PreparationController(
            self.appointment_model,
            self.preparation_model
        )

        self.medical_record_model = NurseMedicalRecordModel(socket_service)
        self.medical_record_controller = NurseMedicalRecordController(
            self.medical_record_model
        )

        self.nav_buttons = {}
        self.setup_ui()

    def create_nav_button(self, key, title, callback):
        button = QPushButton(title)
        button.setCursor(Qt.PointingHandCursor)
        button.setFixedHeight(60)
        button.setMinimumWidth(265)
        button.setProperty("navKey", key)
        button.clicked.connect(callback)

        self.nav_buttons[key] = button
        return button

    def set_active_nav(self, key):
        for button_key, button in self.nav_buttons.items():
            active = button_key == key
            button.setProperty("active", active)
            button.style().unpolish(button)
            button.style().polish(button)
            button.update()

    def setup_ui(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #F1F3F5;
            }

            QLabel {
                color: #1B3155;
            }

            QPushButton {
                font-size: 14px;
                font-weight: 600;
                border-radius: 10px;
                padding: 10px 16px;
            }

            QPushButton[navKey] {
                background-color: #29496F;
                color: white;
                border: 2px solid #29496F;
                text-align: left;
                padding-left: 22px;
            }

            QPushButton[navKey]:hover {
                background-color: #365B87;
                border-color: #365B87;
            }

            QPushButton[navKey][active="true"] {
                background-color: white;
                color: #2563EB;
                border: 2px solid #2563EB;
            }

            QPushButton[navKey][active="true"]:hover {
                background-color: #F8FAFF;
            }
        """)

        central = QWidget()
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(20, 15, 20, 15)
        root.setSpacing(25)

        # SIDEBAR
        sidebar_widget = QFrame()
        sidebar_widget.setFixedWidth(285)
        sidebar_widget.setStyleSheet("""
            QFrame {
                background-color: #F1F3F5;
                border: none;
            }
        """)

        sidebar = QVBoxLayout(sidebar_widget)
        sidebar.setContentsMargins(0, 35, 0, 15)
        sidebar.setSpacing(14)

        brand = QLabel("DENTAL CARE")
        brand.setAlignment(Qt.AlignCenter)
        brand.setFixedHeight(75)
        brand.setStyleSheet("""
            QLabel {
                background-color: #1B3155;
                color: white;
                font-size: 25px;
                font-weight: bold;
                border-radius: 0px;
            }
        """)

        subtitle = QLabel("HỆ THỐNG Y TÁ")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setFixedHeight(35)
        subtitle.setStyleSheet("""
            QLabel {
                color: #29496F;
                font-size: 15px;
                font-weight: bold;
            }
        """)

        sidebar.addWidget(brand)
        sidebar.addWidget(subtitle)

        separator = QFrame()
        separator.setFixedHeight(3)
        separator.setStyleSheet("background-color: #526987;")
        sidebar.addWidget(separator)
        sidebar.addSpacing(20)

        menu_title = QLabel("QUẢN LÝ")
        menu_title.setStyleSheet("""
            QLabel {
                background-color: #29496F;
                color: white;
                font-size: 14px;
                font-weight: bold;
                padding: 14px;
                border-radius: 8px;
            }
        """)
        sidebar.addWidget(menu_title)

        self.dashboard_button = self.create_nav_button(
            "dashboard", "Tổng quan", self.open_dashboard
        )
        self.patient_button = self.create_nav_button(
            "patients", "Danh sách bệnh nhân", self.open_patients
        )
        self.medical_record_button = self.create_nav_button(
            "medical_record", "Hồ sơ khám & chỉ định bác sĩ",
            self.open_medical_record
        )

        sidebar.addWidget(self.dashboard_button)
        sidebar.addWidget(self.patient_button)
        sidebar.addWidget(self.medical_record_button)

        sidebar.addStretch()

        logout_label = QLabel("PHÂN HỆ Y TÁ")
        logout_label.setAlignment(Qt.AlignCenter)
        logout_label.setStyleSheet("""
            QLabel {
                color: #64748B;
                border-top: 3px solid #526987;
                padding-top: 18px;
                font-size: 13px;
            }
        """)
        sidebar.addWidget(logout_label)
        logout = QPushButton("Đăng xuất")
        logout.setStyleSheet("QPushButton { color: white; padding: 8px; }")
        logout.clicked.connect(self.logout_requested.emit)
        sidebar.addWidget(logout)

        # CONTENT
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("""
            QStackedWidget {
                background-color: #F1F3F5;
                border: none;
            }
        """)

        self.dashboard_page = NurseDashboardPage(
            self.controller,
            self.open_patients
        )

        self.patient_page = NursePatientPage(self.controller)
        self.preparation_page = PreparationPage(self.controller)
        self.patient_page.preparation_requested.connect(
            self.open_preparation
        )

        self.medical_record_page = NurseMedicalRecordPage(
            self.medical_record_controller
        )
        self.medical_record_page.set_back_callback(
            self.open_patients
        )

        self.stack.addWidget(self.dashboard_page)
        self.stack.addWidget(self.patient_page)
        # PreparationPage vẫn được giữ nguyên và mở từ nút trong danh sách.
        self.stack.addWidget(self.preparation_page)
        self.stack.addWidget(self.medical_record_page)

        root.addWidget(sidebar_widget)
        root.addWidget(self.stack, 1)

        self.open_dashboard()

    def open_dashboard(self):
        self.set_active_nav("dashboard")
        self.stack.setCurrentWidget(self.dashboard_page)
        self.dashboard_page.load_data()

    def open_patients(self):
        self.set_active_nav("patients")
        self.stack.setCurrentWidget(self.patient_page)
        self.patient_page.load_data()

    def open_preparation(self, appointment):
        if not appointment:
            return

        # Vẫn mở trang Chuẩn bị khám riêng, nhưng không còn nút menu riêng.
        # Sidebar giữ trạng thái Danh sách bệnh nhân vì đây là nơi khởi chạy.
        self.set_active_nav("patients")
        self.preparation_page.set_appointment(appointment)
        self.stack.setCurrentWidget(self.preparation_page)

    def open_medical_record(self):
        appointment = self.patient_page.get_selected_appointment()
        if not appointment:
            return

        self.set_active_nav("medical_record")
        self.medical_record_page.set_appointment(appointment)
        self.stack.setCurrentWidget(self.medical_record_page)
