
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
from client.views.patient.pages.doctor_reviews_page import DoctorReviewsPage
from client.views.patient.pages.doctor_public_reviews_page import DoctorPublicReviewsPage
from client.views.patient.pages.benefits_page import BenefitsPage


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

    logout_requested = Signal()

    def __init__(
        self,
        socket_service=None,
        user_data=None
    ):
        super().__init__()

        self.socket_service = socket_service
        self.user_data = user_data or {}

        self.selected_doctor = None
        self._booking_navigation_context = False

        self.setWindowTitle(
            "Dental Care - Cổng thông tin bệnh nhân"
        )

        self.setMinimumSize(1200, 750)

        self.setup_ui()

    # ======================================================
    # KHỞI TẠO GIAO DIỆN
    # ======================================================

    def setup_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        root_layout = QHBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ==================================================
        # SIDEBAR
        # ==================================================

        self.sidebar = PatientSidebar()
        root_layout.addWidget(self.sidebar)

        # ==================================================
        # KHU VỰC BÊN PHẢI
        # ==================================================

        right_widget = QWidget()

        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # ==================================================
        # HEADER
        # ==================================================

        user_name = (
            self.user_data.get("full_name")
            or self.user_data.get("username")
            or "Bệnh nhân"
        )

        self.header = PatientHeader(user_name)
        right_layout.addWidget(self.header)

        # ==================================================
        # STACKED WIDGET
        # ==================================================

        self.stack = QStackedWidget()
        self.pages = {}

        # ==================================================
        # TRANG CHỦ
        # ==================================================

        self.home_model = HomeModel(self.socket_service)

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
        # TRANG DỊCH VỤ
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

        self.services_page.booking_requested.connect(
            self.select_service_for_booking
        )

        self.register_page(
            "services",
            self.services_page,
            "Dịch vụ nha khoa"
        )

        # ==================================================
        # TRANG BÁC SĨ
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

        self.doctors_page.doctor_review_requested.connect(
            self.open_doctor_public_reviews
        )

        self.register_page(
            "doctors",
            self.doctors_page,
            "Đội ngũ bác sĩ"
        )

        # ==================================================
        # TRANG ĐẶT LỊCH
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
        # TRANG LỊCH SỬ KHÁM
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
        # TRANG TÀI KHOẢN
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
        # TRANG ĐÁNH GIÁ DỊCH VỤ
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
        # TRANG ĐÁNH GIÁ BÁC SĨ
        # ==================================================

        self.doctor_reviews_page = DoctorReviewsPage(
            review_controller=self.review_controller
        )

        self.register_page(
            "doctor_reviews",
            self.doctor_reviews_page,
            "Đánh giá bác sĩ"
        )

        # ==================================================
        # TRANG ĐÁNH GIÁ CÔNG KHAI CỦA MỘT BÁC SĨ
        # Chỉ xem đánh giá, không có form gửi/sửa đánh giá.
        # ==================================================

        self.doctor_public_reviews_page = DoctorPublicReviewsPage(
            review_controller=self.review_controller
        )

        self.register_page(
            "doctor_public_reviews",
            self.doctor_public_reviews_page,
            "Đánh giá của khách hàng"
        )

        self.benefits_page = BenefitsPage(self.socket_service)
        self.register_page("benefits", self.benefits_page, "Thông báo & quyền lợi")

        # ==================================================
        # HOÀN THIỆN LAYOUT
        # ==================================================

        right_layout.addWidget(self.stack)
        root_layout.addWidget(right_widget)

        # ==================================================
        # KẾT NỐI SIDEBAR
        # ==================================================

        self.sidebar.page_changed.connect(
            self.navigate_to
        )

        self.sidebar.logout_requested.connect(
            self.logout
        )

        # ==================================================
        # TRANG MẶC ĐỊNH
        # ==================================================

        self.navigate_to("home")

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

        self.stack.addWidget(page)

    # ======================================================
    # CHUYỂN TRANG
    # ======================================================

    def navigate_to(self, page_id):

        if page_id not in self.pages:
            return

        page_info = self.pages[page_id]

        self.stack.setCurrentWidget(
            page_info["widget"]
        )

        self.header.set_title(
            page_info["title"]
        )

        # ==================================================
        # LOAD DỮ LIỆU THEO TỪNG TRANG
        # ==================================================

        if page_id == "home":

            self.home_page.load_statistics()

        elif page_id == "services":

            self.services_page.load_services()

        elif page_id == "doctors":

            self.doctors_page.load_doctors()

        elif page_id == "booking":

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

        elif page_id == "doctor_reviews":

            self.doctor_reviews_page.load_data()

        elif page_id == "benefits":
            self.benefits_page.load_data()

    # ======================================================
    # CHỌN DỊCH VỤ ĐỂ ĐẶT LỊCH
    # ======================================================

    def select_service_for_booking(self, service):

        self.booking_page.set_selected_service(service)

        self._booking_navigation_context = True

        self.navigate_to("booking")

    # ======================================================
    # CHỌN BÁC SĨ ĐỂ ĐẶT LỊCH
    # ======================================================

    def select_doctor_for_booking(self, doctor):

        self.selected_doctor = doctor

        self.booking_page.set_selected_doctor(
            doctor
        )

        self._booking_navigation_context = True

        self.navigate_to("booking")

    # ======================================================
    # MỞ TRANG ĐÁNH GIÁ BÁC SĨ
    # ======================================================

    def open_doctor_public_reviews(self, doctor=None):

        # Mở trang chỉ đọc và chỉ tải đánh giá của bác sĩ vừa được chọn.
        self.doctor_public_reviews_page.set_doctor(doctor or {})
        self.navigate_to("doctor_public_reviews")

    # ======================================================
    # ĐĂNG XUẤT
    # ======================================================

    def logout(self):

        self.logout_requested.emit()
