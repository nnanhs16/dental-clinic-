
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QStackedWidget,
)

from PySide6.QtCore import Signal

# COMPONENTS
from client.views.reception.components.reception_sidebar import ReceptionSidebar
from client.views.reception.components.reception_header import ReceptionHeader

# PAGES
from client.views.reception.pages.dashboard_page import DashboardPage
from client.views.reception.pages.patient_page import PatientPage
from client.views.reception.pages.appointment_page import AppointmentPage

# PATIENT MVC
from client.models.reception.patient_model import PatientModel
from client.controllers.reception.patient_controller import PatientController

# APPOINTMENT MVC
from client.models.reception.appointment_model import AppointmentModel
from client.controllers.reception.appointment_controller import AppointmentController

# INTAKE MVC (chỉ dùng để xác nhận bệnh nhân đến; sinh hiệu do Điều dưỡng cập nhật)
from client.models.reception.intake_model import IntakeModel
from client.controllers.reception.intake_controller import IntakeController


class ReceptionMainWindow(QMainWindow):

    logout_requested = Signal()

    def __init__(self, socket_service=None, user_data=None):
        super().__init__()

        self.socket_service = socket_service
        self.user_data = user_data or {}

        self.setWindowTitle("Dental Care - Hệ thống Lễ tân")
        self.setMinimumSize(1200, 750)

        self.setup_ui()

    def setup_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        root_layout = QHBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # SIDEBAR
        self.sidebar = ReceptionSidebar()
        root_layout.addWidget(self.sidebar)

        # RIGHT CONTENT
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # HEADER
        user_name = (
            self.user_data.get("full_name")
            or self.user_data.get("username")
            or "Lễ tân"
        )

        self.header = ReceptionHeader(user_name)
        right_layout.addWidget(self.header)

        # STACKED WIDGET
        self.stack = QStackedWidget()
        self.pages = {}

        # =========================
        # PATIENT MVC
        # =========================
        self.patient_model = PatientModel(self.socket_service)
        self.patient_controller = PatientController(self.patient_model)

        # =========================
        # APPOINTMENT MVC
        # =========================
        self.appointment_model = AppointmentModel(self.socket_service)
        self.appointment_controller = AppointmentController(
            self.appointment_model
        )

        # =========================
        # INTAKE MVC
        # =========================
        self.intake_model = IntakeModel(self.socket_service)
        self.intake_controller = IntakeController(self.intake_model)

        # =========================
        # DASHBOARD PAGE
        # =========================
        self.dashboard_page = DashboardPage(
            self.appointment_controller
        )

        self.register_page(
            "dashboard",
            self.dashboard_page,
            "Tổng quan hoạt động"
        )

        # =========================
        # PATIENT PAGE
        # =========================
        self.patient_page = PatientPage(
            patient_controller=self.patient_controller
        )

        self.register_page(
            "patients",
            self.patient_page,
            "Hồ sơ bệnh nhân"
        )

        # =========================
        # APPOINTMENT PAGE
        # =========================
        self.appointment_page = AppointmentPage(
            controller=self.appointment_controller,
            intake_controller=self.intake_controller
        )

        self.register_page(
            "appointments",
            self.appointment_page,
            "Lịch hẹn & tiếp đón"
        )

        # ADD STACK TO LAYOUT
        right_layout.addWidget(self.stack)
        root_layout.addWidget(right_widget)

        # SIDEBAR EVENTS
        self.sidebar.page_changed.connect(self.navigate_to)
        self.sidebar.logout_requested.connect(self.logout)

        # DEFAULT PAGE
        self.navigate_to("dashboard")

    def register_page(self, page_id, page, title):

        self.pages[page_id] = {
            "widget": page,
            "title": title
        }

        self.stack.addWidget(page)

    def navigate_to(self, page_id):

        if page_id not in self.pages:
            return

        page_info = self.pages[page_id]

        self.stack.setCurrentWidget(page_info["widget"])
        self.header.set_title(page_info["title"])

        # LOAD DATA
        page = page_info["widget"]

        if page_id == "appointments":
            self.appointment_page.load_appointments()

        elif hasattr(page, "load_data"):
            page.load_data()

    def logout(self):
        self.logout_requested.emit()
