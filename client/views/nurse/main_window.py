from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QMainWindow,
    QStackedWidget,
    QWidget,
)

from client.controllers.nurse.medical_record_controller import NurseMedicalRecordController
from client.controllers.nurse.preparation_controller import PreparationController
from client.models.nurse.medical_record_model import NurseMedicalRecordModel
from client.models.nurse.nurse_appointment_model import NurseAppointmentModel
from client.models.nurse.preparation_model import PreparationModel
from client.views.nurse.components.nurse_sidebar import NurseSidebar
from client.views.nurse.pages.dashboard_page import NurseDashboardPage
from client.views.nurse.pages.medical_record_page import NurseMedicalRecordPage
from client.views.nurse.pages.patient_page import NursePatientPage
from client.views.nurse.pages.preparation_page import PreparationPage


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
            self.preparation_model,
        )

        self.medical_record_model = NurseMedicalRecordModel(socket_service)
        self.medical_record_controller = NurseMedicalRecordController(
            self.medical_record_model
        )

        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #F4F7FB;
            }
        """)

        central = QWidget()
        central.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.sidebar = NurseSidebar()
        self.sidebar.page_changed.connect(self._on_sidebar_page_changed)
        self.sidebar.logout_requested.connect(self.logout_requested.emit)
        root.addWidget(self.sidebar)

        content_container = QWidget()
        content_layout = QHBoxLayout(content_container)
        content_layout.setContentsMargins(24, 20, 24, 20)
        content_layout.setSpacing(0)

        self.stack = QStackedWidget()
        self.stack.setStyleSheet("""
            QStackedWidget {
                background-color: transparent;
                border: none;
            }
        """)

        self.dashboard_page = NurseDashboardPage(
            self.controller,
            self.open_patients,
        )

        self.patient_page = NursePatientPage(self.controller)
        self.preparation_page = PreparationPage(self.controller)
        self.patient_page.preparation_requested.connect(self.open_preparation)

        self.medical_record_page = NurseMedicalRecordPage(
            self.medical_record_controller
        )
        self.medical_record_page.set_back_callback(self.open_patients)

        self.stack.addWidget(self.dashboard_page)
        self.stack.addWidget(self.patient_page)
        self.stack.addWidget(self.preparation_page)
        self.stack.addWidget(self.medical_record_page)

        content_layout.addWidget(self.stack)
        root.addWidget(content_container, 1)

        self.open_dashboard()

    def _on_sidebar_page_changed(self, page_id: str):
        handlers = {
            "dashboard": self.open_dashboard,
            "patients": self.open_patients,
            "medical_record": self.open_medical_record,
        }
        handler = handlers.get(page_id)
        if handler:
            handler()

    def open_dashboard(self):
        self.sidebar.set_active_page("dashboard")
        self.stack.setCurrentWidget(self.dashboard_page)
        self.dashboard_page.load_data()

    def open_patients(self):
        self.sidebar.set_active_page("patients")
        self.stack.setCurrentWidget(self.patient_page)
        self.patient_page.load_data()

    def open_preparation(self, appointment):
        if not appointment:
            return

        self.sidebar.set_active_page("patients")
        self.preparation_page.set_appointment(appointment)
        self.stack.setCurrentWidget(self.preparation_page)

    def open_medical_record(self):
        appointment = self.patient_page.get_selected_appointment()
        if not appointment:
            self.sidebar.set_active_page(self.sidebar.current_page)
            return

        self.sidebar.set_active_page("medical_record")
        self.medical_record_page.set_appointment(appointment)
        self.stack.setCurrentWidget(self.medical_record_page)