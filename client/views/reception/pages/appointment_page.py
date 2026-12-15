
from datetime import date
from tkinter import dialog

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QComboBox,
    QDateEdit,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
    QFrame,
    QDialog,
    QFormLayout,
    QDateTimeEdit,
    QTextEdit
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor


class AppointmentPage(QWidget):

    STATUS_LABELS = {
        "PENDING": "Chờ xác nhận",
        "WAITING": "Đang chờ",
        "CONFIRMED": "Đã xác nhận",
        "CHECKED_IN": "Đã tiếp nhận",
        "COMPLETED": "Hoàn thành",
        "CANCELLED": "Đã hủy",
        "NO_SHOW": "Vắng mặt"
    }

    STATUS_COLORS = {
        "PENDING": "#FFF4CC",
        "WAITING": "#FFF4CC",
        "CONFIRMED": "#DCEBFF",
        "CHECKED_IN": "#D8F5E5",
        "COMPLETED": "#E5E7EB",
        "CANCELLED": "#FEE2E2",
        "NO_SHOW": "#FCE7F3"
    }

    def __init__(self, controller=None, intake_controller=None):
        super().__init__()

        self.controller = controller
        self.intake_controller = intake_controller
        self.appointments = []

        self.setup_ui()

    # ==========================================
    # GIAO DIỆN
    # ==========================================

    def setup_ui(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(18)

        # Tiêu đề
        title = QLabel("Lịch hẹn & tiếp đón")

        title.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #172B4D;
        """)

        description = QLabel(
            "Quản lý lịch khám và tiếp nhận bệnh nhân tại phòng khám."
        )

        description.setStyleSheet("""
            color: #718096;
            font-size: 13px;
        """)

        main_layout.addWidget(title)
        main_layout.addWidget(description)

        # ======================================
        # BỘ LỌC
        # ======================================

        filter_frame = QFrame()

        filter_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E5EAF0;
                border-radius: 10px;
            }
        """)

        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(15, 15, 15, 15)
        filter_layout.setSpacing(12)

        # Ngày
        date_label = QLabel("Ngày khám:")

        self.date_filter = QDateEdit()

        self.date_filter.setCalendarPopup(True)
        self.date_filter.setDisplayFormat("dd/MM/yyyy")
        self.date_filter.setDate(QDate.currentDate())
        self.date_filter.setFixedWidth(130)

        # Trạng thái
        status_label = QLabel("Trạng thái:")

        self.status_filter = QComboBox()

        self.status_filter.addItem("Tất cả trạng thái", "")

        for status, label in self.STATUS_LABELS.items():
            self.status_filter.addItem(label, status)

        self.status_filter.setFixedWidth(155)

        # Lọc theo bác sĩ
        self.doctor_filter = QComboBox()
        self.doctor_filter.addItem("Tất cả bác sĩ", None)
        self.doctor_filter.setFixedWidth(175)
        self._doctors_loaded = False

        # Tìm kiếm
        self.search_input = QLineEdit()

        self.search_input.setPlaceholderText(
            "Nhập mã BN, tên hoặc số điện thoại..."
        )

        self.search_input.setMinimumWidth(220)

        self.search_input.returnPressed.connect(
            self.load_appointments
        )

        # Nút lọc
        self.filter_button = QPushButton("Tìm kiếm")

        self.filter_button.clicked.connect(
            self.load_appointments
        )

        self.refresh_button = QPushButton("↻ Làm mới")

        self.refresh_button.clicked.connect(
            self.reset_filters
        )

        for button in [
            self.filter_button,
            self.refresh_button
        ]:
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setFixedHeight(36)

        self.filter_button.setStyleSheet("""
            QPushButton {
                background-color: #2F80ED;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 0 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1769C2;
            }
        """)

        self.refresh_button.setStyleSheet("""
            QPushButton {
                background-color: #EDF2F7;
                color: #344054;
                border: none;
                border-radius: 6px;
                padding: 0 15px;
            }
            QPushButton:hover {
                background-color: #DCE3EB;
            }
        """)

        filter_layout.addWidget(date_label)
        filter_layout.addWidget(self.date_filter)
        filter_layout.addWidget(status_label)
        filter_layout.addWidget(self.status_filter)
        filter_layout.addWidget(QLabel("Bác sĩ:"))
        filter_layout.addWidget(self.doctor_filter)
        filter_layout.addWidget(self.search_input, 1)
        filter_layout.addWidget(self.filter_button)
        filter_layout.addWidget(self.refresh_button)

        main_layout.addWidget(filter_frame)

        # ======================================
        # THÔNG TIN SỐ LƯỢNG
        # ======================================

        self.result_label = QLabel("Danh sách lịch hẹn")

        self.result_label.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #172B4D;
        """)

        main_layout.addWidget(self.result_label)

        # ======================================
        # BẢNG LỊCH HẸN
        # ======================================

        self.table = QTableWidget()

        self.table.setColumnCount(8)

        self.table.setHorizontalHeaderLabels([
            "Mã lịch",
            "Thời gian",
            "Mã bệnh nhân",
            "Họ tên bệnh nhân",
            "Số điện thoại",
            "Dịch vụ",
            "Bác sĩ",
            "Trạng thái"
        ])

        self.table.setAlternatingRowColors(True)

        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.table.verticalHeader().setVisible(False)

        header = self.table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.Stretch
        )

        header.setSectionResizeMode(
            5,
            QHeaderView.ResizeMode.Stretch
        )

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                alternate-background-color: #F8FAFC;
                border: 1px solid #E5EAF0;
                border-radius: 8px;
                gridline-color: #EDF0F4;
                color: #344054;
                selection-background-color: #DCEBFF;
                selection-color: #172B4D;
            }

            QHeaderView::section {
                background-color: #F1F5F9;
                color: #344054;
                font-weight: bold;
                padding: 12px 8px;
                border: none;
                border-bottom: 1px solid #E5EAF0;
            }

            QTableWidget::item {
                padding: 8px;
            }
        """)

        main_layout.addWidget(self.table, 1)

        # ======================================
        # CÁC NÚT THAO TÁC
        # ======================================


        action_layout = QHBoxLayout()

        self.create_button = QPushButton("+ Tạo lịch hẹn")
        self.create_button.clicked.connect(self.open_create_appointment_dialog)
        self.create_button.setStyleSheet("QPushButton { background:#16A36A; color:white; border:0; border-radius:6px; padding:11px 18px; font-weight:bold; }")

        self.confirm_button = QPushButton("Xác nhận lịch hẹn")
        self.checkin_button = QPushButton("Tiếp nhận bệnh nhân")
        self.cancel_button = QPushButton("Hủy lịch hẹn")
        self.no_show_button = QPushButton("Đánh dấu vắng mặt")

        self.confirm_button.clicked.connect(
            self.confirm_appointment
        )
        self.checkin_button.clicked.connect(
            self.checkin_appointment
        )
        self.cancel_button.clicked.connect(
            self.cancel_appointment
        )
        self.no_show_button.clicked.connect(
            self.mark_no_show
        )

        self.confirm_button.setStyleSheet("""
            QPushButton {
                background-color: #2F80ED;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 11px 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1769C2;
            }
        """)

        self.checkin_button.setStyleSheet("""
            QPushButton {
                background-color: #16A36A;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 11px 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #128052;
            }
        """)

        self.cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #DC3545;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 11px 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #B02A37;
            }
        """)

        self.no_show_button.setStyleSheet("""
            QPushButton {
                background-color: #E67E22;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 11px 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #CA6F1E;
            }
        """)

        action_layout.addWidget(self.create_button)
        action_layout.addWidget(self.confirm_button)
        action_layout.addWidget(self.checkin_button)
        action_layout.addWidget(self.cancel_button)
        action_layout.addWidget(self.no_show_button)
        action_layout.addStretch()

        main_layout.addLayout(action_layout)


        self.status_message = QLabel("")

        self.status_message.setStyleSheet(
            "color: #718096; font-size: 12px;"
        )

        main_layout.addWidget(self.status_message)

    # ==========================================
    # TẢI DỮ LIỆU
    # ==========================================


    def load_doctors(self):
        if not self.controller or not hasattr(self.controller, "get_doctors"):
            self._doctors_loaded = True
            return

        result = self.controller.get_doctors()
        if result.get("success"):
            self.doctor_filter.blockSignals(True)
            current_id = self.doctor_filter.currentData()
            self.doctor_filter.clear()
            self.doctor_filter.addItem("Tất cả bác sĩ", None)
            for doctor in result.get("data") or []:
                doctor_id = doctor.get("id", doctor.get("doctor_id"))
                full_name = " ".join(
                    part for part in [
                        str(doctor.get("last_name") or "").strip(),
                        str(doctor.get("first_name") or "").strip(),
                    ] if part
                ) or doctor.get("full_name") or doctor.get("username") or f"Bác sĩ {doctor_id}"
                self.doctor_filter.addItem(str(full_name), doctor_id)
            index = self.doctor_filter.findData(current_id)
            if index >= 0:
                self.doctor_filter.setCurrentIndex(index)
            self.doctor_filter.blockSignals(False)
        self._doctors_loaded = True

    def load_appointments(self):

        if not self.controller:
            self.status_message.setText(
                "Chưa kết nối AppointmentController."
            )
            return

        selected_date = self.date_filter.date().toString(
            "yyyy-MM-dd"
        )

        if not self._doctors_loaded:
            self.load_doctors()

        selected_status = self.status_filter.currentData()
        selected_doctor = self.doctor_filter.currentData()

        result = self.controller.get_appointments(
            date=selected_date,
            status=selected_status,
            doctor_id=selected_doctor
        )

        if not result.get("success"):
            self.appointments = []
            self.render_appointments([])

            self.status_message.setText(
                result.get("message", "Không thể tải lịch hẹn.")
            )
            return

        self.appointments = result.get("data", [])

        # Tìm kiếm tại Client trong danh sách đã tải
        keyword = self.search_input.text().strip().lower()

        if keyword:
            self.appointments = [
                appointment
                for appointment in self.appointments
                if keyword in str(
                    appointment.get("patient_code", "")
                ).lower()
                or keyword in str(
                    appointment.get("patient_name", "")
                ).lower()
                or keyword in str(
                    appointment.get("patient_phone", "")
                ).lower()
            ]

        self.render_appointments(self.appointments)

        self.status_message.setText(
            result.get("message", "Đã tải danh sách lịch hẹn.")
        )

    # ==========================================
    # HIỂN THỊ BẢNG
    # ==========================================

    def render_appointments(self, appointments):

        self.table.setRowCount(0)

        self.result_label.setText(
            f"Danh sách lịch hẹn ({len(appointments)})"
        )

        for row, appointment in enumerate(appointments):

            self.table.insertRow(row)

            appointment_id = appointment.get(
                "id",
                appointment.get("appointment_id", "")
            )

            values = [
                appointment.get(
                    "appointment_code",
                    f"CA-{int(appointment_id):05d}"
                    if str(appointment_id).isdigit()
                    else str(appointment_id)
                ),
                appointment.get("appointment_datetime", ""),
                appointment.get("patient_code", ""),
                appointment.get("patient_name", ""),
                appointment.get("patient_phone", ""),
                appointment.get("service_name", ""),
                appointment.get("doctor_name", ""),
                self.STATUS_LABELS.get(
                    appointment.get("status", ""),
                    appointment.get("status", "")
                )
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value or ""))

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                if column == 7:
                    status = appointment.get("status", "")

                    item.setBackground(
                        QColor(
                            self.STATUS_COLORS.get(
                                status,
                                "#FFFFFF"
                            )
                        )
                    )

                    item.setForeground(QColor("#344054"))

                self.table.setItem(row, column, item)

    # ==========================================
    # LẤY LỊCH HẸN ĐANG CHỌN
    # ==========================================

    def get_selected_appointment(self):

        selected_rows = self.table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "Thông báo",
                "Vui lòng chọn một lịch hẹn."
            )
            return None

        row = selected_rows[0].row()

        if row >= len(self.appointments):
            return None

        return self.appointments[row]

    # ==========================================
    # CẬP NHẬT TRẠNG THÁI
    # ==========================================


    def update_status(self, new_status):

        appointment = self.get_selected_appointment()

        if not appointment:
            QMessageBox.warning(
                self,
                "Thông báo",
                "Vui lòng chọn một lịch hẹn."
            )
            return

        appointment_id = appointment.get(
            "id",
            appointment.get("appointment_id")
        )

        current_status = str(
            appointment.get("status", "")
        ).strip().upper()

        status_labels = {
            "CONFIRMED": "Đã xác nhận",
            "CHECKED_IN": "Đã tiếp nhận",
            "CANCELLED": "Đã hủy",
            "NO_SHOW": "Vắng mặt"
        }

        answer = QMessageBox.question(
            self,
            "Xác nhận thao tác",
            f"Bạn có chắc chắn muốn chuyển trạng thái "
            f"từ '{self.STATUS_LABELS.get(current_status, current_status)}' "
            f"sang '{status_labels.get(new_status, new_status)}'?"
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        result = self.controller.update_appointment_status(
            appointment_id,
            new_status,
            current_status=current_status
        )

        if result.get("success"):
            QMessageBox.information(
                self,
                "Thành công",
                result.get(
                    "message",
                    "Cập nhật trạng thái thành công."
                )
            )
            self.load_appointments()

        else:
            QMessageBox.warning(
                self,
                "Thất bại",
                result.get(
                    "message",
                    "Không thể cập nhật lịch hẹn."
                )
            )

    def confirm_appointment(self):
        self.update_status("CONFIRMED")

    def checkin_appointment(self):
        appointment = self.get_selected_appointment()
        if not appointment:
            return

        appointment_id = appointment.get("id", appointment.get("appointment_id"))
        current_status = str(appointment.get("status", "")).strip().upper()
        if current_status not in ("CONFIRMED", "CHECKED_IN"):
            QMessageBox.warning(
                self, "Không thể tiếp nhận",
                "Chỉ tiếp nhận lịch đã xác nhận hoặc đã tiếp nhận."
            )
            return

        answer = QMessageBox.question(
            self, "Xác nhận bệnh nhân đến",
            f"Xác nhận bệnh nhân {appointment.get('patient_name', '')} đã đến phòng khám?"
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        if not self.intake_controller:
            QMessageBox.warning(
                self, "Thiếu kết nối",
                "Chưa kết nối chức năng ghi nhận tiếp đón."
            )
            return

        # Lễ tân chỉ xác nhận bệnh nhân đến; điều dưỡng cập nhật sinh hiệu sau.
        result = self.intake_controller.check_in(appointment_id)
        if result and result.get("success"):
            QMessageBox.information(
                self, "Thành công",
                result.get("message", "Đã xác nhận bệnh nhân đến.")
            )
            self.load_appointments()
        else:
            QMessageBox.warning(
                self, "Không thể tiếp nhận",
                (result or {}).get("message", "Không thể xác nhận bệnh nhân đến.")
            )

    def cancel_appointment(self):
        self.update_status("CANCELLED")

    def mark_no_show(self):
        self.update_status("NO_SHOW")

    # ==========================================
    # LÀM MỚI
    # ==========================================

    def reset_filters(self):

        self.date_filter.setDate(QDate.currentDate())
        self.status_filter.setCurrentIndex(0)
        self.doctor_filter.setCurrentIndex(0)
        self.search_input.clear()

        self.load_appointments()


    # ==========================================
    # TẠO LỊCH HẸN CHO BỆNH NHÂN ĐÃ CÓ HỒ SƠ
    # ==========================================
    def open_create_appointment_dialog(self):
        if not self.controller:
            QMessageBox.warning(self, "Thiếu kết nối", "Chưa kết nối AppointmentController.")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Tạo lịch hẹn cho bệnh nhân")
        dialog.setMinimumWidth(480)
        form = QFormLayout(dialog)

        patient_search = QLineEdit()
        patient_search.setPlaceholderText(
            "Nhập mã BN, họ tên hoặc số điện thoại để tìm..."
        )

        patient_combo = QComboBox()
        patient_combo.setMinimumWidth(300)
        patient_combo.setEditable(False)

        doctor_combo = QComboBox()
        service_combo = QComboBox()
        datetime_edit = QDateTimeEdit(QDate.currentDate().addDays(1))
        datetime_edit.setCalendarPopup(True)
        datetime_edit.setDisplayFormat("dd/MM/yyyy HH:mm")
        datetime_edit.setDateTime(QDate.currentDate().addDays(1).startOfDay())
        reason_edit = QTextEdit()
        reason_edit.setPlaceholderText("Nhập lý do khám...")
        reason_edit.setFixedHeight(75)

        form.addRow("Tìm bệnh nhân:", patient_search)
        form.addRow("Chọn bệnh nhân:", patient_combo)
        form.addRow("Bác sĩ:", doctor_combo)
        form.addRow("Dịch vụ:", service_combo)
        form.addRow("Ngày giờ khám:", datetime_edit)
        form.addRow("Lý do khám:", reason_edit)

        buttons = QHBoxLayout()
        save_button = QPushButton("Tạo lịch hẹn")
        cancel_button = QPushButton("Hủy")
        buttons.addWidget(save_button)
        buttons.addWidget(cancel_button)
        form.addRow(buttons)

        def search_patients():
            result = self.controller.search_patients(patient_search.text().strip())
            patient_combo.clear()
            if not result.get("success"):
                QMessageBox.warning(dialog, "Không tìm được", result.get("message", "Lỗi tìm bệnh nhân."))
                return
            for patient in result.get("data", []):
                pid = patient.get("patient_id", patient.get("id"))
                label = f"{patient.get('patient_code', '')} - {patient.get('full_name', patient.get('patient_name', ''))} - {patient.get('phone_number', patient.get('phone', ''))}"
                if pid:
                    patient_combo.addItem(label, pid)
            if patient_combo.count() == 0:
                QMessageBox.information(dialog, "Thông báo", "Không có bệnh nhân phù hợp.")

        def load_doctors():
            result = self.controller.get_doctors()
            doctor_combo.clear()
            if not result.get("success"):
                QMessageBox.warning(dialog, "Lỗi", result.get("message", "Không tải được bác sĩ."))
                return
            for doctor in result.get("data", []):
                did = doctor.get("id", doctor.get("doctor_id"))
                name = doctor.get("full_name") or doctor.get("username") or f"Bác sĩ {did}"
                doctor_combo.addItem(name, (did, doctor.get("services", [])))
            load_services()

        def load_services():
            service_combo.clear()
            current = doctor_combo.currentData()
            if not current:
                return
            for service in current[1] or []:
                sid = service.get("id", service.get("service_id"))
                name = service.get("name", service.get("service_name", ""))
                if sid:
                    service_combo.addItem(name, sid)

        def save_appointment():
            patient_id = patient_combo.currentData()
            doctor_data = doctor_combo.currentData()
            doctor_id = doctor_data[0] if doctor_data else None
            service_id = service_combo.currentData()
            appointment_datetime = datetime_edit.dateTime().toString("yyyy-MM-dd HH:mm:ss")
            result = self.controller.create_appointment_for_patient(
                patient_id, doctor_id, service_id, appointment_datetime, reason_edit.toPlainText()
            )
            if result.get("success"):
                QMessageBox.information(dialog, "Thành công", result.get("message", "Đã tạo lịch hẹn."))
                dialog.accept()
                self.load_appointments()
            else:
                QMessageBox.warning(dialog, "Không thể tạo lịch", result.get("message", "Tạo lịch hẹn thất bại."))

        # Tự động tìm bệnh nhân khi nhập nội dung
        patient_search.textChanged.connect(search_patients)

        doctor_combo.currentIndexChanged.connect(load_services)
        save_button.clicked.connect(save_appointment)
        cancel_button.clicked.connect(dialog.reject)

        # Tự tải danh sách bệnh nhân khi mở form
        load_doctors()
        search_patients()

        dialog.exec()
