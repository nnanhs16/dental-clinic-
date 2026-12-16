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
        appointment_controller=None,
        selected_service=None
    ):
        super().__init__()

        # ==========================================
        # VIEW NHẬN CONTROLLER
        # ==========================================

        self.appointment_controller = appointment_controller

        self.doctors = []
        self.services = []

        self.selected_doctor = None
        self.selected_service = selected_service
        self.all_doctors = []
        self.all_services = []
        self._doctor_is_locked = False
        self._service_is_locked = False
        self._selection_source = "direct"
        self._updating_combos = False
        self.busy_slots = []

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
        self.doctor_combo.currentIndexChanged.connect(self._on_doctor_changed)
        self.service_combo.currentIndexChanged.connect(self._on_service_changed)
        self.date_edit.dateChanged.connect(self.load_busy_slots)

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

        self.busy_label = QLabel("Chọn bác sĩ để xem các khung giờ đã có lịch.")
        self.busy_label.setWordWrap(True)
        self.busy_label.setStyleSheet("color: #B45309; font-size: 12px; background: #FFFBEB; padding: 9px; border-radius: 6px;")
        card_layout.addWidget(self.busy_label)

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
    @staticmethod
    def _normalise_value(value):
        return str(value).strip().casefold() if value is not None else None

    @classmethod
    def _doctor_service_values(cls, doctor):
        """Tập mã/tên dịch vụ được gán cho bác sĩ từ doctor_services."""
        values = set()
        if not isinstance(doctor, dict):
            return values
        for key in ("services", "service_names", "supported_services", "doctor_services", "service_list"):
            raw = doctor.get(key)
            if isinstance(raw, dict):
                raw = [raw]
            if isinstance(raw, str):
                value = cls._normalise_value(raw)
                if value:
                    values.add(value)
            elif isinstance(raw, list):
                for item in raw:
                    if isinstance(item, dict):
                        for field in ("id", "service_id", "name", "service_name", "title"):
                            value = cls._normalise_value(item.get(field))
                            if value:
                                values.add(value)
                    elif item is not None:
                        value = cls._normalise_value(item)
                        if value:
                            values.add(value)
        for key in ("service_ids", "services_ids"):
            raw = doctor.get(key)
            if isinstance(raw, list):
                values.update(v for v in (cls._normalise_value(x) for x in raw) if v)
            elif raw is not None:
                value = cls._normalise_value(raw)
                if value:
                    values.add(value)
        return values

    @classmethod
    def _service_values(cls, service):
        if not isinstance(service, dict):
            return set()
        return {
            value for value in
            (cls._normalise_value(service.get(key))
             for key in ("id", "service_id", "name", "service_name", "title"))
            if value
        }

    @staticmethod
    def _doctor_id(doctor):
        if not isinstance(doctor, dict):
            return None
        return doctor.get("id") or doctor.get("doctor_id") or doctor.get("user_id")

    @staticmethod
    def _service_id(service):
        if not isinstance(service, dict):
            return None
        return service.get("id") or service.get("service_id")

    def _find_doctor(self, doctor_id):
        wanted = self._normalise_value(doctor_id)
        for doctor in self.all_doctors:
            if self._normalise_value(self._doctor_id(doctor)) == wanted:
                return doctor
        return None

    def _find_service(self, service_id):
        wanted = self._normalise_value(service_id)
        for service in self.all_services:
            if self._normalise_value(self._service_id(service)) == wanted:
                return service
        return None

    def _on_doctor_changed(self, index):
        if self._updating_combos or index < 0 or self._doctor_is_locked:
            return
        doctor = self._find_doctor(self.doctor_combo.currentData())
        self.selected_doctor = doctor
        if doctor:
            allowed = self._doctor_service_values(doctor)
            matched = [s for s in self.all_services if allowed.intersection(self._service_values(s))]
            current_service_id = self.service_combo.currentData()
            current_service = self._find_service(current_service_id)
            if current_service and not allowed.intersection(self._service_values(current_service)):
                self.selected_service = None
            self.display_services(matched, preserve_selection=True)
            self.status_label.setText(f"Bác sĩ này có {len(matched)} dịch vụ phù hợp.")
            self.load_busy_slots()
        else:
            self.selected_service = None
            self.display_services(self.all_services)

    def _on_service_changed(self, index):
        if self._updating_combos or index < 0 or self._service_is_locked:
            return
        service = self._find_service(self.service_combo.currentData())
        self.selected_service = service
        if service:
            service_values = self._service_values(service)
            matched = [d for d in self.all_doctors if self._doctor_service_values(d).intersection(service_values)]
            current_doctor_id = self.doctor_combo.currentData()
            current_doctor = self._find_doctor(current_doctor_id)
            if current_doctor and current_doctor not in matched:
                self.selected_doctor = None
            self.display_doctors(matched, preserve_selection=True)
            self.status_label.setText(f"Có {len(matched)} bác sĩ thực hiện dịch vụ này.")
        else:
            self.selected_doctor = None
            self.display_doctors(self.all_doctors)

    def _filter_doctors_for_selected_service(self):
        if not self.selected_service:
            self.display_doctors(self.all_doctors)
            return
        selected_values = self._service_values(self.selected_service)
        matched = [d for d in self.all_doctors if self._doctor_service_values(d).intersection(selected_values)]
        self.display_doctors(matched)

    def _filter_services_for_selected_doctor(self):
        if not self.selected_doctor:
            self.display_services(self.all_services)
            return
        doctor_values = self._doctor_service_values(self.selected_doctor)
        matched = [s for s in self.all_services if doctor_values.intersection(self._service_values(s))]
        self.display_services(matched, preserve_selection=True)
        if not doctor_values:
            self.status_label.setText(
                "Server chưa trả về dịch vụ được phân công cho bác sĩ. Kiểm tra dữ liệu doctor_services."
            )
        elif not matched:
            self.status_label.setText("Không tìm thấy dịch vụ được phân công cho bác sĩ này.")

    def display_doctors(self, doctors, preserve_selection=False):
        current_id = self.doctor_combo.currentData() if preserve_selection else None
        self._updating_combos = True
        try:
            self.doctor_combo.clear()
            for doctor in doctors:
                doctor_id = self._doctor_id(doctor)
                name = (doctor.get("full_name") or doctor.get("doctor_name")
                        or doctor.get("username") or f"Bác sĩ {doctor_id}")
                self.doctor_combo.addItem(name, doctor_id)
            if current_id is not None:
                index = self.doctor_combo.findData(current_id)
                if index >= 0:
                    self.doctor_combo.setCurrentIndex(index)
            if self._doctor_is_locked:
                self.doctor_combo.setEnabled(False)
            else:
                self.doctor_combo.setEnabled(bool(doctors))
        finally:
            self._updating_combos = False

    def display_services(self, services, preserve_selection=False):
        current_id = self.service_combo.currentData() if preserve_selection else None
        if current_id is None and self.selected_service:
            current_id = self._service_id(self.selected_service)
        self._updating_combos = True
        try:
            self.service_combo.clear()
            for service in services:
                service_id = self._service_id(service)
                name = service.get("name") or service.get("service_name") or "Dịch vụ"
                price = service.get("price", 0)
                try:
                    price_text = f"{float(price):,.0f} VNĐ"
                except (ValueError, TypeError):
                    price_text = str(price or "Liên hệ")
                self.service_combo.addItem(f"{name} - {price_text}", service_id)
            if current_id is not None:
                index = self.service_combo.findData(current_id)
                if index >= 0:
                    self.service_combo.setCurrentIndex(index)
            if self._service_is_locked:
                self.service_combo.setEnabled(False)
            else:
                self.service_combo.setEnabled(bool(services))
        finally:
            self._updating_combos = False

    def clear_selection_context(self):
        """Đưa form về chế độ đặt lịch trực tiếp, bỏ mọi lựa chọn/khóa cũ."""
        self.selected_doctor = None
        self.selected_service = None
        self._doctor_is_locked = False
        self._service_is_locked = False
        self._selection_source = "direct"
        self.doctor_combo.setEnabled(True)
        self.service_combo.setEnabled(True)
        if self.all_doctors or self.all_services:
            self.display_doctors(self.all_doctors)
            self.display_services(self.all_services)
        self.status_label.setText("Chọn bác sĩ hoặc dịch vụ để lọc danh sách phù hợp.")

    def load_busy_slots(self, *_args):
        """Hiển thị các khoảng giờ bác sĩ đã có lịch trong ngày đang chọn."""
        doctor_id = (
            self._doctor_id(self.selected_doctor)
            if self._doctor_is_locked and self.selected_doctor
            else self.doctor_combo.currentData()
        )
        if not doctor_id or not hasattr(self.appointment_controller, "get_doctor_busy_slots"):
            self.busy_slots = []
            if hasattr(self, "busy_label"):
                self.busy_label.setText("Chọn bác sĩ để xem các khung giờ đã có lịch.")
            return

        selected_date = self.date_edit.date().toString("yyyy-MM-dd")
        result = self.appointment_controller.get_doctor_busy_slots(doctor_id, selected_date)
        if not result.get("success"):
            self.busy_slots = []
            self.busy_label.setText("Không thể tải lịch bận: " + result.get("message", "Lỗi không xác định."))
            return

        data = result.get("data") or []
        if isinstance(data, dict):
            data = data.get("results", [])
        self.busy_slots = data if isinstance(data, list) else []
        if not self.busy_slots:
            self.busy_label.setText("Ngày này bác sĩ chưa có lịch PENDING/CONFIRMED.")
            return

        lines = []
        for slot in self.busy_slots:
            try:
                start = datetime.fromisoformat(str(slot.get("start")))
                end = datetime.fromisoformat(str(slot.get("end")))
                lines.append(f"{start:%H:%M}–{end:%H:%M}")
            except (TypeError, ValueError):
                continue
        self.busy_label.setText(
            "Khung giờ đã có lịch: " + (", ".join(lines) if lines else "Không đọc được dữ liệu giờ.")
        )

    def _selected_time_conflicts(self, appointment_date):
        """Kiểm tra thời điểm người dùng chọn có giao với lịch bận hay không."""
        for slot in self.busy_slots:
            try:
                start = datetime.fromisoformat(str(slot.get("start")))
                end = datetime.fromisoformat(str(slot.get("end")))
                if start.tzinfo is not None:
                    start = start.replace(tzinfo=None)
                if end.tzinfo is not None:
                    end = end.replace(tzinfo=None)
                if start <= appointment_date.replace(tzinfo=None) < end:
                    return True, f"Bác sĩ đã có lịch từ {start:%H:%M} đến {end:%H:%M}. Vui lòng chọn giờ khác."
            except (TypeError, ValueError):
                continue
        return False, ""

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

            self.all_doctors = doctor_result.get("data", []) or []
            self.doctors = self.all_doctors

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

            self.all_services = service_result.get("data", []) or []
            self.services = self.all_services

            # =====================================
            # HIỂN THỊ DỮ LIỆU
            # =====================================

            # Áp dụng lại ngữ cảnh được chọn từ trang bác sĩ/dịch vụ.
            if self._selection_source == "doctor" and self.selected_doctor:
                doctor = self._find_doctor(self._doctor_id(self.selected_doctor)) or self.selected_doctor
                self.selected_doctor = doctor
                self._doctor_is_locked = True
                self.display_doctors([doctor])
                self._filter_services_for_selected_doctor()
            elif self._selection_source == "service" and self.selected_service:
                service = self._find_service(self._service_id(self.selected_service)) or self.selected_service
                self.selected_service = service
                self._service_is_locked = True
                self._filter_doctors_for_selected_service()
                self.display_services([service])
            else:
                self._doctor_is_locked = False
                self._service_is_locked = False
                self.display_doctors(self.all_doctors)
                self.display_services(self.all_services)

            # =====================================
            # THÔNG BÁO
            # =====================================

            if not self.doctors or not self.services:

                self.status_label.setText(
                    "Hiện chưa có đủ bác sĩ hoặc dịch vụ để đặt lịch."
                )

            else:

                if self.selected_doctor:
                    self.status_label.setText(
                        f"Đã tải bác sĩ và {self.service_combo.count()} dịch vụ phù hợp."
                    )
                else:
                    self.status_label.setText(
                        f"Đã tải {len(self.doctors)} bác sĩ và {len(self.services)} dịch vụ."
                    )

            self.load_busy_slots()

        except Exception as error:

            self.status_label.setText(
                f"Lỗi tải dữ liệu: {str(error)}"
            )

        finally:

            self.refresh_button.setEnabled(
                True
            )

    # =====================================================
    # NHẬN NGỮ CẢNH TỪ TRANG DỊCH VỤ / BÁC SĨ
    # =====================================================

    def set_selected_service(self, service):
        if not isinstance(service, dict):
            return
        self.selected_doctor = None
        self.selected_service = service
        self._doctor_is_locked = False
        self._service_is_locked = True
        self._selection_source = "service"
        if self.all_doctors:
            self._filter_doctors_for_selected_service()
        self.display_services([service])
        self.service_combo.setEnabled(False)

    def set_selected_doctor(self, doctor):
        if not isinstance(doctor, dict):
            return
        self.selected_service = None
        self.selected_doctor = doctor
        self._doctor_is_locked = True
        self._service_is_locked = False
        self._selection_source = "doctor"
        loaded = self._find_doctor(self._doctor_id(doctor))
        if loaded:
            self.selected_doctor = loaded
            doctor = loaded
        self.display_doctors([doctor])
        self.doctor_combo.setEnabled(False)
        if self.all_services:
            self._filter_services_for_selected_doctor()

    def submit_booking(self):

        # =====================================
        # LẤY DỮ LIỆU TỪ GIAO DIỆN
        # =====================================

        doctor_id = (
            self._doctor_id(self.selected_doctor)
            if self._doctor_is_locked and self.selected_doctor
            else self.doctor_combo.currentData()
        )
        service_id = self.service_combo.currentData()
        selected_service = self._find_service(service_id) if service_id is not None else None
        service_name = (selected_service or {}).get("name") or (selected_service or {}).get("service_name")

        if not doctor_id:
            QMessageBox.warning(self, "Thiếu thông tin", "Vui lòng chọn bác sĩ.")
            return
        if not service_name:
            QMessageBox.warning(
                self, "Thiếu thông tin",
                "Bác sĩ chưa có dịch vụ phù hợp hoặc bạn chưa chọn dịch vụ."
            )
            return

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
            # Giữ alias "doctor" để tương thích AppointmentController hiện tại.
            "doctor": doctor_id,
            "doctor_id": doctor_id,
            "service_id": service_id,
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

        has_conflict, conflict_message = self._selected_time_conflicts(appointment_date.replace(tzinfo=None))
        if has_conflict:
            QMessageBox.warning(self, "Khung giờ đã được đặt", conflict_message)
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
                    result.get("message", "Lịch khám của bạn đã được gửi thành công.")
                )

                self.reason_input.clear()
                self.load_busy_slots()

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