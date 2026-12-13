from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QGridLayout,
    QScrollArea
)

from PySide6.QtCore import Qt, Signal


class DoctorsPage(QWidget):

    booking_requested = Signal(dict)
    doctor_review_requested = Signal(dict)

    def __init__(self, doctor_controller=None):
        super().__init__()

        # ==========================================
        # VIEW NHẬN CONTROLLER TỪ MAINWINDOW
        # ==========================================

        self.doctor_controller = doctor_controller

        self.doctors = []

        # ==========================================
        # STYLE
        # ==========================================

        self.setStyleSheet("""
            QWidget {
                background-color: #F4F7FB;
                color: #172B4D;
                font-family: Arial;
            }

            QLabel {
                background-color: transparent;
            }

            QFrame#doctorCard {
                background-color: white;
                border: 1px solid #E4EAF1;
                border-radius: 12px;
            }

            QLabel#doctorName {
                font-size: 18px;
                font-weight: bold;
                color: #172B4D;
            }

            QLabel#doctorInfo {
                font-size: 13px;
                color: #718096;
            }

            QLabel#doctorRole {
                color: #278F8B;
                font-size: 12px;
                font-weight: bold;
            }

            QPushButton {
                background-color: #278F8B;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 10px 15px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #207A77;
            }

            QPushButton:disabled {
                background-color: #A0AEC0;
            }
        """)

        self.setup_ui()

    # =====================================================
    # VIEW - GIAO DIỆN
    # =====================================================

    def setup_ui(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(
            30, 25, 30, 25
        )

        main_layout.setSpacing(18)

        # Tiêu đề
        title = QLabel(
            "Đội ngũ bác sĩ"
        )

        title.setStyleSheet(
            "font-size: 23px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Tìm hiểu thông tin đội ngũ bác sĩ tại Dental Care."
        )

        subtitle.setStyleSheet(
            "font-size: 13px; color: #718096;"
        )

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # =====================================
        # NÚT LÀM MỚI
        # =====================================

        top_layout = QHBoxLayout()

        top_layout.addStretch()

        self.refresh_button = QPushButton(
            "↻ Làm mới"
        )

        self.refresh_button.clicked.connect(
            self.load_doctors
        )

        top_layout.addWidget(
            self.refresh_button
        )

        main_layout.addLayout(
            top_layout
        )

        # =====================================
        # KHU VỰC DANH SÁCH
        # =====================================

        self.scroll_area = QScrollArea()

        self.scroll_area.setWidgetResizable(
            True
        )

        self.scroll_area.setFrameShape(
            QFrame.NoFrame
        )

        self.content_widget = QWidget()

        self.grid_layout = QGridLayout(
            self.content_widget
        )

        self.grid_layout.setSpacing(
            18
        )

        self.grid_layout.setContentsMargins(
            5, 5, 5, 5
        )

        self.scroll_area.setWidget(
            self.content_widget
        )

        main_layout.addWidget(
            self.scroll_area
        )

        # =====================================
        # TRẠNG THÁI
        # =====================================

        self.status_label = QLabel(
            ""
        )

        self.status_label.setStyleSheet(
            "font-size: 12px; color: #718096;"
        )

        main_layout.addWidget(
            self.status_label
        )

    # =====================================================
    # VIEW -> CONTROLLER
    # TẢI DỮ LIỆU BÁC SĨ
    # =====================================================

    def load_doctors(self):

        if not self.doctor_controller:

            self.status_label.setText(
                "Chưa khởi tạo DoctorController."
            )

            return

        self.refresh_button.setEnabled(
            False
        )

        self.status_label.setText(
            "Đang tải danh sách bác sĩ..."
        )

        try:

            # View gọi Controller
            result = self.doctor_controller.get_doctors()

            if not result:

                self.status_label.setText(
                    "Không nhận được phản hồi từ hệ thống."
                )

                return

            if not result.get("success"):

                error_data = result.get("data") or {}

                if isinstance(error_data, dict):

                    message = (
                        error_data.get("detail")
                        or error_data.get("message")
                        or result.get("message")
                    )

                else:

                    message = result.get("message")

                self.status_label.setText(
                    message
                    or "Không thể tải danh sách bác sĩ."
                )

                return

            self.doctors = result.get(
                "data", []
            )

            if not isinstance(
                self.doctors, list
            ):

                self.doctors = []

            # View hiển thị dữ liệu
            self.display_doctors()

        except Exception as e:

            self.status_label.setText(
                f"Lỗi tải danh sách bác sĩ: {str(e)}"
            )

        finally:

            self.refresh_button.setEnabled(
                True
            )

    # =====================================================
    # VIEW - HIỂN THỊ DANH SÁCH
    # =====================================================

    def display_doctors(self):

        # Xóa các thẻ cũ
        while self.grid_layout.count():

            item = self.grid_layout.takeAt(0)

            widget = item.widget()

            if widget:

                widget.deleteLater()

        # =====================================
        # KHÔNG CÓ DỮ LIỆU
        # =====================================

        if not self.doctors:

            empty_label = QLabel(
                "Hiện chưa có bác sĩ nào trong danh sách."
            )

            empty_label.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            self.grid_layout.addWidget(
                empty_label,
                0,
                0
            )

            self.status_label.setText(
                "Không có dữ liệu bác sĩ."
            )

            return

        # =====================================
        # TẠO CARD BÁC SĨ
        # =====================================

        for index, doctor in enumerate(
            self.doctors
        ):

            card = self.create_doctor_card(
                doctor
            )

            row = index // 2

            column = index % 2

            self.grid_layout.addWidget(
                card,
                row,
                column
            )

        self.status_label.setText(
            f"Tìm thấy {len(self.doctors)} bác sĩ."
        )

    # =====================================================
    # VIEW - TẠO CARD BÁC SĨ
    # =====================================================

    def create_doctor_card(
        self,
        doctor
    ):

        card = QFrame()

        card.setObjectName(
            "doctorCard"
        )

        card.setMinimumHeight(
            290
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            20, 18, 20, 18
        )

        layout.setSpacing(
            10
        )

        # =====================================
        # TÊN BÁC SĨ
        # =====================================

        name = QLabel(
            doctor.get("full_name")
            or doctor.get("doctor_name")
            or doctor.get("username")
            or "Bác sĩ"
        )

        name.setObjectName(
            "doctorName"
        )

        name.setWordWrap(
            True
        )

        # =====================================
        # CHỨC DANH
        # =====================================

        role = QLabel(
            "BÁC SĨ NHA KHOA"
        )

        role.setObjectName(
            "doctorRole"
        )

        # =====================================
        # EMAIL
        # =====================================

        specialty_value = (
            doctor.get("specialty")
            or doctor.get("specialization")
            or doctor.get("speciality")
            or doctor.get("expertise")
            or doctor.get("professional_title")
        )
        if isinstance(specialty_value, list):
            specialty_text = ", ".join(
                str(item.get("name") or item.get("service_name") or item)
                if isinstance(item, dict) else str(item)
                for item in specialty_value
            )
        else:
            specialty_text = str(specialty_value).strip() if specialty_value else ""

        specialty = QLabel(
            f"Chuyên môn: {specialty_text or 'Chưa cập nhật'}"
        )
        specialty.setObjectName("doctorInfo")
        specialty.setWordWrap(True)

        doctor_services = (
            doctor.get("services")
            or doctor.get("service_names")
            or doctor.get("supported_services")
            or doctor.get("doctor_services")
            or []
        )
        if isinstance(doctor_services, str):
            services_text = doctor_services
        elif isinstance(doctor_services, list):
            service_names = []
            for item in doctor_services:
                if isinstance(item, dict):
                    service_names.append(
                        str(item.get("name") or item.get("service_name")
                            or item.get("title") or item.get("id") or "")
                    )
                else:
                    service_names.append(str(item))
            services_text = ", ".join(name for name in service_names if name)
        else:
            services_text = ""

        services_label = QLabel(
            f"Dịch vụ thực hiện: {services_text or 'Chưa cập nhật'}"
        )
        services_label.setObjectName("doctorInfo")
        services_label.setWordWrap(True)

        email = QLabel(
            f"Email: {doctor.get('email') or 'Chưa cập nhật'}"
        )

        email.setObjectName(
            "doctorInfo"
        )

        email.setWordWrap(
            True
        )

        # =====================================
        # ĐIỆN THOẠI
        # =====================================

        phone = QLabel(
            f"Điện thoại: "
            f"{doctor.get('phone_number') or 'Chưa cập nhật'}"
        )

        phone.setObjectName(
            "doctorInfo"
        )

        phone.setWordWrap(
            True
        )

        # =====================================
        # MÃ BÁC SĨ
        # =====================================

        doctor_id = QLabel(
            f"Mã bác sĩ: {doctor.get('id', '')}"
        )

        doctor_id.setObjectName(
            "doctorInfo"
        )

        # =====================================
        # THÊM WIDGET
        # =====================================

        layout.addWidget(
            name
        )

        layout.addWidget(
            role
        )
        layout.addWidget(specialty)
        layout.addWidget(services_label)

        qualification_value = doctor.get("qualification")
        experience_value = doctor.get("experience_years")
        if qualification_value:
            qualification_label = QLabel(f"Bằng cấp: {qualification_value}")
            qualification_label.setObjectName("doctorInfo")
            qualification_label.setWordWrap(True)
            layout.addWidget(qualification_label)
        if experience_value is not None:
            experience_label = QLabel(f"Kinh nghiệm: {experience_value} năm")
            experience_label.setObjectName("doctorInfo")
            layout.addWidget(experience_label)

        layout.addWidget(
            email
        )

        layout.addWidget(
            phone
        )

        layout.addWidget(
            doctor_id
        )

        layout.addStretch()

        # =====================================
        # NÚT ĐẶT LỊCH
        # =====================================

        booking_button = QPushButton(
            "Đặt lịch với bác sĩ"
        )

        booking_button.clicked.connect(
            lambda checked=False, d=doctor:
            self.request_booking(d)
        )

        layout.addWidget(
            booking_button
        )

        review_button = QPushButton(
            "⭐ Xem đánh giá bác sĩ"
        )
        review_button.setStyleSheet("""
            QPushButton {
                background-color: #E6F4F3;
                color: #207D79;
                border: 1px solid #B7DEDA;
                border-radius: 7px;
                padding: 10px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #D5EFED;
            }
        """)
        review_button.clicked.connect(
            lambda checked=False, d=doctor:
            self.doctor_review_requested.emit(d)
        )
        layout.addWidget(review_button)

        return card

    # =====================================================
    # VIEW - GỬI YÊU CẦU ĐẶT LỊCH
    # =====================================================

    def request_booking(
        self,
        doctor
    ):

        # Phát tín hiệu cho MainWindow
        self.booking_requested.emit(
            doctor
        )