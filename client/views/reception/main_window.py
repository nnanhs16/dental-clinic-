from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QMainWindow,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

# =========================================================
# RECEPTION COMPONENTS
# =========================================================
from client.views.reception.components.reception_header import ReceptionHeader
from client.views.reception.components.reception_sidebar import ReceptionSidebar

# =========================================================
# RECEPTION PAGES
# =========================================================
from client.views.reception.pages.appointment_page import AppointmentPage
from client.views.reception.pages.dashboard_page import DashboardPage
from client.views.reception.pages.patient_page import PatientPage

# =========================================================
# RECEPTION MVC
# =========================================================
from client.controllers.reception.appointment_controller import AppointmentController
from client.controllers.reception.intake_controller import IntakeController
from client.controllers.reception.patient_controller import PatientController
from client.models.reception.appointment_model import AppointmentModel
from client.models.reception.intake_model import IntakeModel
from client.models.reception.patient_model import PatientModel

# ACCOUNTING MVC
from client.controllers.accounting.accounting_dashboard_controller import (
    AccountingDashboardController,
)
from client.controllers.accounting.invoice_controller import InvoiceController
from client.models.accounting.accounting_dashboard_model import (
    AccountingDashboardModel,
)
from client.models.accounting.invoice_model import InvoiceModel
from client.views.accounting.accounting_dashboard import AccountingDashboard
from client.views.accounting.invoice_page import InvoicePage

WINDOW_STYLESHEET = """
QMainWindow,
QWidget#ReceptionCentral,
QWidget#ReceptionContent,
QWidget#PageContainer {
    background-color: #F4F7FB;
    border: none;
}

QFrame#HeaderBottomDivider {
    background-color: #E2E8F0;
    border: none;
    max-height: 1px;
    min-height: 1px;
}

QStackedWidget#ReceptionPageStack {
    background-color: transparent;
    border: none;
}
"""


class ReceptionMainWindow(QMainWindow):
    logout_requested = Signal()

    def __init__(self, socket_service=None, user_data=None):
        super().__init__()

        # =================================================
        # INITIAL DATA
        # =================================================
        self.socket_service = socket_service
        self.user_data = user_data or {}

        # =================================================
        # WINDOW CONFIGURATION
        # =================================================
        self.setWindowTitle("Dental Care - Hệ thống Lễ tân")
        self.setMinimumSize(1200, 750)
        self.resize(1450, 900)

        # =================================================
        # INITIALIZE MVC OBJECTS
        # =================================================
        self.initialize_reception_mvc()
        self.initialize_accounting_mvc()

        # =================================================
        # SETUP UI
        # =================================================
        self.setup_ui()

    # =====================================================
    # INITIALIZE RECEPTION MVC
    # =====================================================
    def initialize_reception_mvc(self):
        # Patient
        self.patient_model = PatientModel(self.socket_service)
        self.patient_controller = PatientController(self.patient_model)

        # Appointment
        self.appointment_model = AppointmentModel(self.socket_service)
        self.appointment_controller = AppointmentController(self.appointment_model)

        # Intake
        self.intake_model = IntakeModel(self.socket_service)
        self.intake_controller = IntakeController(self.intake_model)

    # =====================================================
    # INITIALIZE ACCOUNTING MVC
    # =====================================================
    def initialize_accounting_mvc(self):
        # Model: gọi dữ liệu kế toán thông qua Socket Service
        self.accounting_dashboard_model = AccountingDashboardModel(self.socket_service)

        # View: giao diện Tổng quan doanh thu
        self.accounting_dashboard_page = AccountingDashboard()

        # Controller: kết nối Model với View
        self.accounting_dashboard_controller = AccountingDashboardController(
            self.accounting_dashboard_model,
            self.accounting_dashboard_page,
        )

        # ================= INVOICE MVC =================
        self.invoice_model = InvoiceModel(self.socket_service)
        self.invoice_page = InvoicePage()
        self.invoice_controller = InvoiceController(
            self.invoice_model,
            self.invoice_page,
        )
        self.invoice_page.controller = self.invoice_controller
        # Khi tạo hóa đơn thành công, tự động tải lại Dashboard
        self.invoice_controller.invoice_created.connect(
            self.accounting_dashboard_page.load_data
        )
    # =====================================================
    # SETUP MAIN UI
    # =====================================================
    def setup_ui(self):
        # Central widget
        central_widget = QWidget()
        central_widget.setObjectName("ReceptionCentral")
        central_widget.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setCentralWidget(central_widget)

        root_layout = QHBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # =================================================
        # SIDEBAR
        # =================================================
        self.sidebar = ReceptionSidebar()
        root_layout.addWidget(self.sidebar)

        # =================================================
        # RIGHT CONTENT
        # =================================================
        right_widget = QWidget()
        right_widget.setObjectName("ReceptionContent")
        right_widget.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # =================================================
        # HEADER
        # =================================================
        user_name = (
            self.user_data.get("full_name")
            or self.user_data.get("username")
            or "Lễ tân"
        )

        self.header = ReceptionHeader(user_name)
        right_layout.addWidget(self.header)

        header_divider = QFrame()
        header_divider.setObjectName("HeaderBottomDivider")
        header_divider.setFrameShape(QFrame.Shape.HLine)
        right_layout.addWidget(header_divider)

        # =================================================
        # PAGE CONTAINER
        # =================================================
        page_container = QWidget()
        page_container.setObjectName("PageContainer")
        page_container.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        page_layout = QVBoxLayout(page_container)
        page_layout.setContentsMargins(24, 18, 24, 20)
        page_layout.setSpacing(0)

        # =================================================
        # STACKED WIDGET
        # =================================================
        self.stack = QStackedWidget()
        self.stack.setObjectName("ReceptionPageStack")
        self.stack.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self.pages = {}

        # =================================================
        # CREATE PAGES
        # =================================================
        self.create_reception_pages()
        self.create_accounting_page()

        page_layout.addWidget(self.stack)
        right_layout.addWidget(page_container)
        root_layout.addWidget(right_widget)

        # =================================================
        # SIDEBAR EVENTS
        # =================================================
        self.sidebar.page_changed.connect(self.navigate_to)
        self.sidebar.logout_requested.connect(self.logout)

        # =================================================
        # GLOBAL STYLE
        # =================================================
        self.setStyleSheet(WINDOW_STYLESHEET)

        # =================================================
        # DEFAULT PAGE
        # =================================================
        self.navigate_to("dashboard")

    # =====================================================
    # CREATE RECEPTION PAGES
    # =====================================================
    def create_reception_pages(self):
        self.dashboard_page = DashboardPage(self.appointment_controller)
        self.register_page("dashboard", self.dashboard_page, "Tổng quan hoạt động")

        self.patient_page = PatientPage(patient_controller=self.patient_controller)
        self.register_page("patients", self.patient_page, "Hồ sơ bệnh nhân")

        self.appointment_page = AppointmentPage(
            controller=self.appointment_controller,
            intake_controller=self.intake_controller,
        )
        self.register_page("appointments", self.appointment_page, "Lịch hẹn & tiếp đón")

    # =====================================================
    # CREATE ACCOUNTING PAGE
    # =====================================================
    def create_accounting_page(self):
        self.register_page(
            "accounting_dashboard",
            self.accounting_dashboard_page,
            "Tổng quan doanh thu",
        )
        self.register_page(
            "accounting_invoice",
            self.invoice_page,
            "Lập hóa đơn",
        )

    # =====================================================
    # REGISTER PAGE
    # =====================================================
    def register_page(self, page_id, page, title):
        self.pages[page_id] = {
            "widget": page,
            "title": title,
        }
        self.stack.addWidget(page)

    # =====================================================
    # NAVIGATE PAGE
    # =====================================================
    def navigate_to(self, page_id):
        if page_id not in self.pages:
            return

        page_info = self.pages[page_id]
        page = page_info["widget"]

        self.stack.setCurrentWidget(page)
        self.header.set_title(page_info["title"])
        self.load_page_data(page_id, page)

    # =====================================================
    # LOAD PAGE DATA
    # =====================================================
    def load_page_data(self, page_id, page):
        try:
            if page_id == "appointments":
                self.appointment_page.load_appointments()
            elif page_id == "accounting_dashboard":
                self.accounting_dashboard_page.load_data()
            elif page_id == "accounting_invoice":
                self.invoice_controller.load_form_data()
            elif hasattr(page, "load_data"):
                page.load_data()
        except Exception as error:
            print(
                f"[RECEPTION MAIN WINDOW] "
                f"Không thể tải dữ liệu trang {page_id}: {error}"
            )

    # =====================================================
    # LOGOUT
    # =====================================================
    def logout(self):
        self.logout_requested.emit()