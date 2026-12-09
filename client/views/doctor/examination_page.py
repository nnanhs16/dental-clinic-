
from PySide6.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QTextEdit,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QGroupBox,
)

from client.views.base.base_page import BasePage
from client.views.doctor.dashboard_page import text_value


class MedicalRecordsPage(BasePage):
    """Tra cứu và tạo hồ sơ bệnh án của bác sĩ."""

    def __init__(self, controller, parent=None):
        super().__init__(
            "Hồ sơ bệnh án",
            "Tra cứu hồ sơ và tạo bệnh án cho lịch khám đã hoàn thành.",
            parent,
        )

        self.controller = controller

        # ==================== FORM TẠO BỆNH ÁN ====================
        form_group = QGroupBox("Tạo hồ sơ bệnh án")
        form_layout = QVBoxLayout(form_group)

        appointment_label = QLabel("Lịch khám đã hoàn thành:")
        self.appointment_combo = QComboBox()
        self.appointment_combo.setMinimumWidth(350)

        diagnosis_label = QLabel("Chẩn đoán:")
        self.diagnosis_input = QTextEdit()
        self.diagnosis_input.setPlaceholderText(
            "Nhập triệu chứng, tình trạng răng và chẩn đoán..."
        )
        self.diagnosis_input.setMinimumHeight(100)

        form_layout.addWidget(appointment_label)
        form_layout.addWidget(self.appointment_combo)
        form_layout.addWidget(diagnosis_label)
        form_layout.addWidget(self.diagnosis_input)

        form_buttons = QHBoxLayout()

        self.create_button = QPushButton("Lưu bệnh án")
        self.create_button.clicked.connect(self.create_medical_record)

        form_buttons.addStretch()
        form_buttons.addWidget(self.create_button)

        form_layout.addLayout(form_buttons)

        self.add_content(form_group)

        # ==================== DANH SÁCH BỆNH ÁN ====================
        bar = QHBoxLayout()

        refresh_button = QPushButton("Làm mới")
        refresh_button.clicked.connect(self.load_data)

        bar.addStretch()
        bar.addWidget(refresh_button)

        self.add_layout(bar)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([
            "Mã hồ sơ",
            "Bệnh nhân",
            "Ngày khám",
            "Chẩn đoán",
        ])

        self.table.horizontalHeader().setStretchLastSection(True)

        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.add_content(self.table)

        self.load_data()

    # ==================== LẤY DỮ LIỆU ====================

    def load_data(self):
        """Tải lịch hẹn và hồ sơ bệnh án."""

        self.load_completed_appointments()
        self.load_medical_records()

    def load_completed_appointments(self):
        """Lấy lịch hẹn đã hoàn thành để tạo bệnh án."""

        self.appointment_combo.clear()

        result = self.controller.get_appointments()

        if not result["success"]:
            self.appointment_combo.addItem(
                "Không thể tải lịch hẹn",
                None,
            )
            return

        appointments = result["data"]

        for appointment in appointments:
            if not isinstance(appointment, dict):
                continue

            status = text_value(
                appointment.get("status")
            ).upper()

            if status != "COMPLETED":
                continue

            appointment_id = (
                appointment.get("id")
                or appointment.get("appointment_id")
            )

            if not appointment_id:
                continue

            patient_name = (
                appointment.get("patient_name")
                or appointment.get("patient")
                or appointment.get("patient_id")
                or "Bệnh nhân"
            )

            appointment_date = (
                appointment.get("appointment_datetime")
                or appointment.get("date_time")
                or appointment.get("date")
                or ""
            )

            display_text = (
                f"Lịch #{appointment_id} - "
                f"{text_value(patient_name)} - "
                f"{text_value(appointment_date)}"
            )

            self.appointment_combo.addItem(
                display_text,
                appointment_id,
            )

        if self.appointment_combo.count() == 0:
            self.appointment_combo.addItem(
                "Không có lịch khám đã hoàn thành",
                None,
            )

    def load_medical_records(self):
        """Tải danh sách hồ sơ bệnh án."""

        result = self.controller.get_medical_records()

        if not result["success"]:
            QMessageBox.warning(
                self,
                "Hồ sơ bệnh án",
                result["message"],
            )
            return

        records = result["data"]

        self.table.setRowCount(len(records))

        for row, record in enumerate(records):
            record = (
                record
                if isinstance(record, dict)
                else {}
            )

            values = [
                record.get("id")
                or record.get("record_id"),

                record.get("patient_name")
                or record.get("patient")
                or record.get("patient_id"),

                record.get("visit_date")
                or record.get("created_at")
                or record.get("date"),

                record.get("diagnosis")
                or record.get("diagnosis_text"),
            ]

            for column, value in enumerate(values):
                self.table.setItem(
                    row,
                    column,
                    QTableWidgetItem(text_value(value)),
                )

        self.table.resizeColumnsToContents()

    # ==================== TẠO BỆNH ÁN ====================

    def create_medical_record(self):
        """Gửi yêu cầu tạo bệnh án lên server."""

        appointment_id = self.appointment_combo.currentData()

        if not appointment_id:
            QMessageBox.warning(
                self,
                "Tạo bệnh án",
                "Vui lòng chọn lịch khám đã hoàn thành.",
            )
            return

        diagnosis = self.diagnosis_input.toPlainText().strip()

        if not diagnosis:
            QMessageBox.warning(
                self,
                "Tạo bệnh án",
                "Vui lòng nhập chẩn đoán.",
            )
            return

        confirm = QMessageBox.question(
            self,
            "Xác nhận",
            "Bạn có chắc muốn lưu hồ sơ bệnh án này?",
        )

        if confirm != QMessageBox.StandardButton.Yes:
            return

        data = {
            "appointment_id": appointment_id,
            "diagnosis": diagnosis,
        }

        result = self.controller.create_medical_record(data)

        if result["success"]:
            QMessageBox.information(
                self,
                "Tạo bệnh án",
                "Lưu hồ sơ bệnh án thành công.",
            )

            self.diagnosis_input.clear()

            self.load_data()

        else:
            QMessageBox.warning(
                self,
                "Tạo bệnh án",
                result["message"],
            )
