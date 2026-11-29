from datetime import datetime
from zoneinfo import ZoneInfo

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QDateEdit,
    QTimeEdit,
    QTextEdit,
    QFrame,
    QMessageBox,
    QFormLayout
)

from PySide6.QtCore import QDate, QTime, Qt


class BookingPage(QWidget):

    def __init__(
        self,
        appointment_controller=None
    ):
        super().__init__()

        # ==========================================
        # VIEW NHẬN CONTROLLER
        # ==========================================

        self.appointment_controller = appointment_controller

        self.doctors = []
        self.services = []

        self.selected_doctor = None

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

            QFrame#bookingCard {
                background-color: white;
                border: 1px solid #E4EAF1;
                border-radius: 12px;
            }

            QLabel#pageTitle {
                font-size: 23px;
                font-weight: bold;
                color: #172B4D;
            }

            QLabel#description {
                font-size: 13px;
                color: #718096;
            }

            QLabel {
                font-size: 13px;
            }

            QComboBox, QDateEdit, QTimeEdit, QTextEdit {
                background-color: white;
                border: 1px solid #DCE5EF;
                border-radius: 7px;
                padding: 9px;
                font-size: 13px;
            }

            QComboBox:focus, QDateEdit:focus,
            QTimeEdit:focus, QTextEdit:focus {
                border: 1px solid #278F8B;
            }

            QPushButton#submitButton {
                background-color: #278F8B;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 13px 20px;
                font-weight: bold;
            }

            QPushButton#submitButton:hover {
                background-color: #207A77;
            }

            QPushButton#submitButton:disabled {
                background-color: #A0AEC0;
            }

            QPushButton#refreshButton {
                background-color: #E8F3F2;
                color: #278F8B;
                border: none;
                border-radius: 7px;
                padding: 9px 15px;
            }

            QPushButton#refreshButton:hover {
                background-color: #D5EAE8;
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

        main_layout.setSpacing(
            15
        )

        # =====================================
        # TIÊU ĐỀ
        # =====================================

        title = QLabel(
            "Đặt lịch khám"
        )

        title.setObjectName(
            "pageTitle"
        )

        subtitle = QLabel(
            "Vui lòng điền thông tin để đặt lịch thăm khám tại Dental Care."
        )

        subtitle.setObjectName(
            "description"
        )

        main_layout.addWidget(
            title
        )

        main_layout.addWidget(
            subtitle
        )

        # =====================================
        # KHUNG FORM
        # =====================================

        card = QFrame()

        card.setObjectName(
            "bookingCard"
        )

        card_layout = QVBoxLayout(
            card
        )

        card_layout.setContentsMargins(
            25, 22, 25, 22
        )

        card_layout.setSpacing(
            18
        )

        form = QFormLayout()

        form.setSpacing(
            16
        )

        form.setLabelAlignment(
            Qt.AlignLeft
        )

        # =====================================
        # CHỌN BÁC SĨ
        # =====================================

        self.doctor_combo = QComboBox()

        self.doctor_combo.setMinimumHeight(
            42
        )

        form.addRow(
            "Bác sĩ:",
            self.doctor_combo
        )

        # =====================================
        # CHỌN DỊCH VỤ
        # =====================================

        self.service_combo = QComboBox()

        self.service_combo.setMinimumHeight(
            42
        )

        form.addRow(
            "Dịch vụ khám:",
            self.service_combo
        )

        # =====================================
        # CHỌN NGÀY
        # =====================================

        self.date_edit = QDateEdit()

        self.date_edit.setCalendarPopup(
            True
        )

        self.date_edit.setDisplayFormat(
            "dd/MM/yyyy"
        )

        self.date_edit.setMinimumDate(
            QDate.currentDate()
        )

        self.date_edit.setDate(
            QDate.currentDate().addDays(1)
        )

        self.date_edit.setMinimumHeight(
            42
        )

        form.addRow(
            "Ngày khám:",
            self.date_edit
        )

        # =====================================
        # CHỌN GIỜ
        # =====================================

        self.time_edit = QTimeEdit()

        self.time_edit.setDisplayFormat(
            "HH:mm"
        )

        self.time_edit.setTime(
            QTime(8, 0)
        )

        self.time_edit.setMinimumHeight(
            42
        )

        form.addRow(
            "Giờ khám:",
            self.time_edit
        )

        # =====================================
        # LÝ DO KHÁM
        # =====================================

        self.reason_input = QTextEdit()

        self.reason_input.setPlaceholderText(
            "Ví dụ: Đau răng hàm, muốn kiểm tra răng miệng..."
        )

        self.reason_input.setFixedHeight(
            100
        )

        form.addRow(
            "Lý do khám:",
            self.reason_input
        )

        card_layout.addLayout(
            form
        )

        # =====================================
        # TRẠNG THÁI
        # =====================================

        self.status_label = QLabel(
            ""
        )

        self.status_label.setWordWrap(
            True
        )

        self.status_label.setStyleSheet(
            "color: #718096; font-size: 12px;"
        )

        card_layout.addWidget(
            self.status_label
        )

        # =====================================
        # CÁC NÚT
        # =====================================

        button_layout = QHBoxLayout()

        self.refresh_button = QPushButton(
            "Làm mới dữ liệu"
        )

        self.refresh_button.setObjectName(
            "refreshButton"
        )

        self.refresh_button.clicked.connect(
            self.load_data
        )

        self.submit_button = QPushButton(
            "XÁC NHẬN ĐẶT LỊCH"
        )

        self.submit_button.setObjectName(
            "submitButton"
        )

        self.submit_button.clicked.connect(
            self.submit_booking
        )

        button_layout.addWidget(
            self.refresh_button
        )

        button_layout.addStretch()

        button_layout.addWidget(
            self.submit_button
        )

        card_layout.addLayout(
            button_layout
        )

        main_layout.addWidget(
            card
        )

        main_layout.addStretch()

    # =====================================================
    # VIEW - HIỂN THỊ BÁC SĨ
    # =====================================================

    def display_doctors(
        self,
        doctors
    ):

        self.doctor_combo.clear()

        for doctor in doctors:

            name = (
                doctor.get("full_name")
                or doctor.get("username")
                or f"Bác sĩ {doctor.get('id')}"
            )

            self.doctor_combo.addItem(
                name,
                doctor.get("id")
            )

    # =====================================================
    # VIEW - HIỂN THỊ DỊCH VỤ
    # =====================================================

    def display_services(
        self,
        services
    ):

        self.service_combo.clear()

        for service in services:

            name = service.get(
                "name",
                "Dịch vụ"
            )

            price = service.get(
                "price",
                0
            )

            try:

                price_text = (
                    f"{float(price):,.0f} VNĐ"
                )

            except (
                ValueError,
                TypeError
            ):

                price_text = str(
                    price
                )

            self.service_combo.addItem(
                f"{name} - {price_text}",
                name
            )

    # =====================================================
    # VIEW -> CONTROLLER
    # TẢI DỮ LIỆU
    # =====================================================

    def load_data(self):

        if not self.appointment_controller:

            self.status_label.setText(
                "Chưa khởi tạo AppointmentController."
            )

            return

        self.refresh_button.setEnabled(
            False
        )

        self.status_label.setText(
            "Đang tải danh sách bác sĩ và dịch vụ..."
        )

        try:

            # =====================================
            # LẤY BÁC SĨ
            # =====================================

            doctor_result = (
                self.appointment_controller.get_doctors()
            )

            if not doctor_result.get(
                "success"
            ):

                self.status_label.setText(
                    doctor_result.get(
                        "message",
                        "Không tải được danh sách bác sĩ."
                    )
                )

                return

            self.doctors = doctor_result.get(
                "data",
                []
            )

            # =====================================
            # LẤY DỊCH VỤ
            # =====================================

            service_result = (
                self.appointment_controller.get_services()
            )

            if not service_result.get(
                "success"
            ):

                self.status_label.setText(
                    service_result.get(
                        "message",
                        "Không tải được danh sách dịch vụ."
                    )
                )

                return

            self.services = service_result.get(
                "data",
                []
            )

            # =====================================
            # HIỂN THỊ DỮ LIỆU
            # =====================================

            self.display_doctors(
                self.doctors
            )

            self.display_services(
                self.services
            )

            # =====================================
            # CHỌN LẠI BÁC SĨ
            # =====================================

            if self.selected_doctor:

                self.set_selected_doctor(
                    self.selected_doctor
                )

            # =====================================
            # THÔNG BÁO
            # =====================================

            if not self.doctors or not self.services:

                self.status_label.setText(
                    "Hiện chưa có đủ bác sĩ hoặc dịch vụ để đặt lịch."
                )

            else:

                self.status_label.setText(
                    f"Đã tải {len(self.doctors)} bác sĩ và "
                    f"{len(self.services)} dịch vụ."
                )

        except Exception as error:

            self.status_label.setText(
                f"Lỗi tải dữ liệu: {str(error)}"
            )

        finally:

            self.refresh_button.setEnabled(
                True
            )

    # =====================================================
    # NHẬN BÁC SĨ ĐƯỢC CHỌN TỪ TRANG BÁC SĨ
    # =====================================================

    def set_selected_doctor(
        self,
        doctor
    ):

        self.selected_doctor = doctor

        doctor_id = doctor.get(
            "id"
        )

        for index in range(
            self.doctor_combo.count()
        ):

            if self.doctor_combo.itemData(
                index
            ) == doctor_id:

                self.doctor_combo.setCurrentIndex(
                    index
                )

                break

    # =====================================================
    # VIEW -> CONTROLLER
    # ĐẶT LỊCH
    # =====================================================

    def submit_booking(self):

        # =====================================
        # LẤY DỮ LIỆU TỪ GIAO DIỆN
        # =====================================

        doctor_id = self.doctor_combo.currentData()

        service_name = self.service_combo.currentData()

        reason = self.reason_input.toPlainText().strip()

        selected_date = self.date_edit.date()

        selected_time = self.time_edit.time()

        # =====================================
        # CHUYỂN NGÀY GIỜ THÀNH DATETIME
        # =====================================

        appointment_date = datetime(
            selected_date.year(),
            selected_date.month(),
            selected_date.day(),
            selected_time.hour(),
            selected_time.minute(),
            tzinfo=ZoneInfo(
                "Asia/Ho_Chi_Minh"
            )
        )

        # =====================================
        # TẠO BOOKING DATA
        # =====================================

        booking_data = {
            "doctor": doctor_id,
            "service_name": service_name,
            "appointment_datetime": appointment_date.isoformat(),
            "reason": reason
        }

        # =====================================
        # KIỂM TRA CONTROLLER
        # =====================================

        if not self.appointment_controller:

            QMessageBox.warning(
                self,
                "Lỗi",
                "AppointmentController chưa được khởi tạo."
            )

            return

        # =====================================
        # TRẠNG THÁI GỬI
        # =====================================

        self.submit_button.setEnabled(
            False
        )

        self.submit_button.setText(
            "ĐANG GỬI..."
        )

        try:

            # View gửi dữ liệu cho Controller
            result = (
                self.appointment_controller.create_appointment(
                    booking_data
                )
            )

            # =====================================
            # ĐẶT LỊCH THÀNH CÔNG
            # =====================================

            if result.get(
                "success"
            ):

                QMessageBox.information(
                    self,
                    "Đặt lịch thành công",
                    "Lịch khám của bạn đã được gửi thành công."
                )

                self.reason_input.clear()

                self.status_label.setText(
                    "Đặt lịch thành công. "
                    "Trạng thái ban đầu: Chờ xác nhận."
                )

            # =====================================
            # ĐẶT LỊCH THẤT BẠI
            # =====================================

            else:

                error_data = result.get(
                    "data"
                ) or {}

                error_message = result.get(
                    "message",
                    "Không thể đặt lịch."
                )

                if isinstance(
                    error_data,
                    dict
                ) and error_data:

                    details = "\n".join(
                        f"{key}: {value}"
                        for key, value in error_data.items()
                    )

                    error_message = (
                        f"{error_message}\n\n{details}"
                    )

                QMessageBox.warning(
                    self,
                    "Đặt lịch thất bại",
                    error_message
                )

                self.status_label.setText(
                    error_message
                )

        except Exception as error:

            QMessageBox.warning(
                self,
                "Lỗi",
                f"Đã xảy ra lỗi khi đặt lịch:\n{error}"
            )

        finally:

            self.submit_button.setEnabled(
                True
            )

            self.submit_button.setText(
                "XÁC NHẬN ĐẶT LỊCH"
            )