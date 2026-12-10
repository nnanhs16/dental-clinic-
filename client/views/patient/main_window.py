from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QStackedWidget,
)

from PySide6.QtCore import Signal


# ==========================================================
# COMPONENTS
# ==========================================================

from client.views.patient.components.patient_sidebar import PatientSidebar
from client.views.patient.components.patient_header import PatientHeader


# ==========================================================
# PATIENT PAGES
# ==========================================================

from client.views.patient.pages.home_page import HomePage
from client.views.patient.pages.services_page import ServicesPage
from client.views.patient.pages.doctors_page import DoctorsPage
from client.views.patient.pages.booking_page import BookingPage
from client.views.patient.pages.history_page import HistoryPage
from client.views.patient.pages.account_page import AccountPage
from client.views.patient.pages.reviews_page import ReviewsPage


# ==========================================================
# HOME MVC
# ==========================================================

from client.models.patient.home_model import HomeModel
from client.controllers.patient.home_controller import HomeController


# ==========================================================
# SERVICES MVC
# ==========================================================

from client.models.patient.service_model import ServiceModel
from client.controllers.patient.service_controller import ServiceController


# ==========================================================
# DOCTORS MVC
# ==========================================================

from client.models.patient.doctor_model import DoctorModel
from client.controllers.patient.doctor_controller import DoctorController


# ==========================================================
# APPOINTMENT MVC
# ==========================================================

from client.models.patient.appointment_model import AppointmentModel
from client.controllers.patient.appointment_controller import AppointmentController


# ==========================================================
# HISTORY MVC
# ==========================================================

from client.models.patient.history_model import HistoryModel
from client.controllers.patient.history_controller import HistoryController


# ==========================================================
# ACCOUNT MVC
# ==========================================================

from client.models.patient.patient_model import PatientModel
from client.controllers.patient.patient_controller import PatientController


# ==========================================================
# REVIEWS MVC
# ==========================================================

from client.models.patient.review_model import ReviewModel
from client.controllers.patient.review_controller import ReviewController


# ==========================================================
# MAIN WINDOW
# ==========================================================

class PatientMainWindow(QMainWindow):

    # Signal báo đăng xuất về PatientLoginWindow
    logout_requested = Signal()

    def __init__(
        self,
        socket_service=None,
        user_data=None
    ):
        super().__init__()

        # ==================================================
        # DỮ LIỆU CHUNG
        # ==================================================

        self.socket_service = socket_service
        self.user_data = user_data or {}

        self.selected_doctor = None
        # Đánh dấu điều hướng đặt lịch xuất phát từ nút Đặt lịch ở trang bác sĩ/dịch vụ.
        self._booking_navigation_context = False

        # ==================================================
        # CẤU HÌNH WINDOW
        # ==================================================

        self.setWindowTitle(
            "Dental Care - Cổng thông tin bệnh nhân"
        )

        self.setMinimumSize(
            1200,
            750
        )

        self.setup_ui()

    # ======================================================
    # KHỞI TẠO GIAO DIỆN
    # ======================================================

    def setup_ui(self):

        # ==================================================
        # CENTRAL WIDGET
        # ==================================================

        central_widget = QWidget()

        self.setCentralWidget(
            central_widget
        )

        root_layout = QHBoxLayout(
            central_widget
        )

        root_layout.setContentsMargins(
            0, 0, 0, 0
        )

        root_layout.setSpacing(
            0
        )

        # ==================================================
        # 1. SIDEBAR
        # ==================================================

        self.sidebar = PatientSidebar()

        root_layout.addWidget(
            self.sidebar
        )

        # ==================================================
        # 2. KHU VỰC BÊN PHẢI
        # ==================================================

        right_widget = QWidget()

        right_layout = QVBoxLayout(
            right_widget
        )

        right_layout.setContentsMargins(
            0, 0, 0, 0
        )

        right_layout.setSpacing(
            0
        )

        # ==================================================
        # 3. HEADER
        # ==================================================

        user_name = (
            self.user_data.get("full_name")
            or self.user_data.get("username")
            or "Bệnh nhân"
        )

        self.header = PatientHeader(
            user_name
        )

        right_layout.addWidget(
            self.header
        )

        # ==================================================
        # 4. STACKED WIDGET
        # ==================================================

        self.stack = QStackedWidget()

        self.pages = {}

        # ==================================================
        # 5. TRANG CHỦ - HOME MVC
        # ==================================================

        self.home_model = HomeModel(
            self.socket_service
        )

        self.home_controller = HomeController(
            self.home_model
        )

        self.home_page = HomePage(
            user_data=self.user_data,
            home_controller=self.home_controller
        )

        self.home_page.booking_requested.connect(
            lambda: self.navigate_to("booking")
        )

        self.home_page.navigation_requested.connect(
            self.navigate_to
        )

        self.register_page(
            "home",
            self.home_page,
            "Trang chủ"
        )

        # ==================================================
        # 6. TRANG DỊCH VỤ - SERVICES MVC
        # ==================================================

        self.service_model = ServiceModel(
            self.socket_service
        )

        self.service_controller = ServiceController(
            self.service_model
        )

        self.services_page = ServicesPage(
            service_controller=self.service_controller
        )

        # Chọn dịch vụ -> mở form đặt lịch với dịch vụ đã chọn.
        self.services_page.booking_requested.connect(
            self.select_service_for_booking
        )

        self.register_page(
            "services",
            self.services_page,
            "Dịch vụ nha khoa"
        )

        # ==================================================
        # 7. TRANG BÁC SĨ - DOCTORS MVC
        # ==================================================

        self.doctor_model = DoctorModel(
            self.socket_service
        )

        self.doctor_controller = DoctorController(
            self.doctor_model
        )

        self.doctors_page = DoctorsPage(
            doctor_controller=self.doctor_controller
        )

        self.doctors_page.booking_requested.connect(
            self.select_doctor_for_booking
        )

        self.register_page(
            "doctors",
            self.doctors_page,
            "Đội ngũ bác sĩ"
        )

        # ==================================================
        # 8. TRANG ĐẶT LỊCH - APPOINTMENT MVC
        # ==================================================

        self.appointment_model = AppointmentModel(
            self.socket_service
        )

        self.appointment_controller = AppointmentController(
            self.appointment_model
        )

        self.booking_page = BookingPage(
            appointment_controller=self.appointment_controller
        )

        self.register_page(
            "booking",
            self.booking_page,
            "Đặt lịch khám"
        )

        # ==================================================
        # 9. TRANG LỊCH SỬ KHÁM - HISTORY MVC
        # ==================================================

        self.history_model = HistoryModel(
            self.socket_service
        )

        self.history_controller = HistoryController(
            self.history_model
        )

        self.history_page = HistoryPage(
            history_controller=self.history_controller
        )

        self.register_page(
            "history",
            self.history_page,
            "Lịch sử khám"
        )

        # ==================================================
        # 10. TRANG TÀI KHOẢN - PATIENT MVC
        # ==================================================

        self.patient_model = PatientModel(
            self.socket_service
        )

        self.patient_controller = PatientController(
            self.patient_model
        )

        self.account_page = AccountPage(
            patient_controller=self.patient_controller,
            user_data=self.user_data
        )

        self.register_page(
            "account",
            self.account_page,
            "Tài khoản cá nhân"
        )

        # ==================================================
        # 11. TRANG ĐÁNH GIÁ - REVIEWS MVC
        # ==================================================

        self.review_model = ReviewModel(
            self.socket_service
        )

        self.review_controller = ReviewController(
            self.review_model
        )

        self.reviews_page = ReviewsPage(
            review_controller=self.review_controller
        )

        self.register_page(
            "reviews",
            self.reviews_page,
            "Đánh giá dịch vụ"
        )

        # ==================================================
        # 12. HOÀN THIỆN LAYOUT
        # ==================================================

        right_layout.addWidget(
            self.stack
        )

        root_layout.addWidget(
            right_widget
        )

        # ==================================================
        # 13. KẾT NỐI SIDEBAR
        # ==================================================

        self.sidebar.page_changed.connect(
            self.navigate_to
        )

        # Kết nối nút đăng xuất
        self.sidebar.logout_requested.connect(
            self.logout
        )

        # ==================================================
        # 14. TRANG MẶC ĐỊNH
        # ==================================================

        self.navigate_to(
            "home"
        )

    # ======================================================
    # ĐĂNG KÝ TRANG
    # ======================================================

    def register_page(
        self,
        page_id,
        page,
        title
    ):

        self.pages[page_id] = {
            "widget": page,
            "title": title
        }

        self.stack.addWidget(
            page
        )

    # ======================================================
    # CHUYỂN TRANG
    # ======================================================

    def navigate_to(
        self,
        page_id
    ):

        if page_id not in self.pages:
            return

        page_info = self.pages[
            page_id
        ]

        # HIỂN THỊ TRANG
        self.stack.setCurrentWidget(
            page_info["widget"]
        )

        # CẬP NHẬT HEADER
        self.header.set_title(
            page_info["title"]
        )

        # LOAD DỮ LIỆU
        if page_id == "home":

            self.home_page.load_statistics()

        elif page_id == "services":

            self.services_page.load_services()

        elif page_id == "doctors":

            self.doctors_page.load_doctors()

        elif page_id == "booking":

            # Nếu người dùng mở trực tiếp từ menu/sidebar/home, bỏ lựa chọn bị khóa
            # của lần đặt lịch trước. Nếu đi từ trang bác sĩ/dịch vụ thì giữ ngữ cảnh.
            if not self._booking_navigation_context:
                self.booking_page.clear_selection_context()
            self._booking_navigation_context = False
            self.booking_page.load_data()

        elif page_id == "history":

            self.history_page.load_all_data()

        elif page_id == "account":

            self.account_page.load_profile()

        elif page_id == "reviews":

            self.reviews_page.load_services()
            self.reviews_page.load_reviews()

    # ======================================================
    # CHỌN DỊCH VỤ TỪ TRANG DỊCH VỤ ĐỂ ĐẶT LỊCH
    # ======================================================

    def select_service_for_booking(self, service):
        self.booking_page.set_selected_service(service)
        self._booking_navigation_context = True
        self.navigate_to("booking")

    # ======================================================
    # CHỌN BÁC SĨ ĐỂ ĐẶT LỊCH
    # ======================================================

    def select_doctor_for_booking(
        self,
        doctor
    ):

        self.selected_doctor = doctor

        self.booking_page.set_selected_doctor(
            doctor
        )

        self._booking_navigation_context = True
        self.navigate_to(
            "booking"
        )

    # ======================================================
    # ĐĂNG XUẤT
    # ======================================================

    def logout(self):

        # Gửi signal về PatientLoginWindow
        self.logout_requested.emit()