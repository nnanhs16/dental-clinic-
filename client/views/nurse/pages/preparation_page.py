
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTextEdit, QComboBox,
    QFormLayout, QMessageBox, QGroupBox
)


class PreparationPage(QWidget):
    """Ghi nhận thông tin ban đầu và theo dõi chuẩn bị khám."""

    STATUS_OPTIONS = [
        ("Chưa chuẩn bị", "NOT_STARTED"),
        ("Đang chuẩn bị", "IN_PROGRESS"),
        ("Đã chuẩn bị", "COMPLETED")
    ]

    def __init__(self, controller):
        super().__init__()

        self.controller = controller
        self.appointment = None

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        title = QLabel("Ghi nhận ban đầu và chuẩn bị khám")
        title.setStyleSheet(
            "font-size: 22px; font-weight: bold;"
        )
        layout.addWidget(title)

        self.patient_label = QLabel(
            "Chưa chọn lịch khám."
        )
        self.patient_label.setStyleSheet(
            "font-size: 14px; font-weight: bold; "
            "padding: 10px; background-color: #eef4ff; "
            "border-radius: 6px;"
        )
        self.patient_label.setWordWrap(True)
        layout.addWidget(self.patient_label)

        # Nhóm thông tin ban đầu
        initial_group = QGroupBox(
            "Thông tin ban đầu của bệnh nhân"
        )
        form = QFormLayout(initial_group)

        self.temperature_input = QLineEdit()
        self.temperature_input.setPlaceholderText(
            "Ví dụ: 36.5 °C"
        )

        self.blood_pressure_input = QLineEdit()
        self.blood_pressure_input.setPlaceholderText(
            "Ví dụ: 120/80 mmHg"
        )

        self.note_input = QTextEdit()
        self.note_input.setPlaceholderText(
            "Ghi nhận tình trạng ban đầu, lý do khám "
            "và các thông tin hỗ trợ..."
        )
        self.note_input.setMinimumHeight(120)

        form.addRow("Nhiệt độ:", self.temperature_input)
        form.addRow("Huyết áp:", self.blood_pressure_input)
        form.addRow("Ghi chú hỗ trợ:", self.note_input)

        layout.addWidget(initial_group)

        # Nhóm chuẩn bị khám
        preparation_group = QGroupBox(
            "Theo dõi tình trạng chuẩn bị khám"
        )
        preparation_form = QFormLayout(preparation_group)

        self.status_combo = QComboBox()

        for label, value in self.STATUS_OPTIONS:
            self.status_combo.addItem(label, value)

        preparation_form.addRow(
            "Trạng thái chuẩn bị:",
            self.status_combo
        )

        layout.addWidget(preparation_group)

        # Các nút thao tác
        buttons = QHBoxLayout()

        self.reload_button = QPushButton("Tải lại thông tin")
        self.reload_button.clicked.connect(self.load_intake)

        self.save_button = QPushButton("Lưu thông tin ban đầu")
        self.save_button.clicked.connect(self.save_intake)

        self.status_button = QPushButton(
            "Cập nhật trạng thái chuẩn bị"
        )
        self.status_button.clicked.connect(self.update_status)

        buttons.addWidget(self.reload_button)
        buttons.addWidget(self.save_button)
        buttons.addWidget(self.status_button)
        buttons.addStretch()

        layout.addLayout(buttons)
        layout.addStretch()

    def set_appointment(self, appointment):
        self.appointment = appointment or {}

        appointment_id = self.get_appointment_id()

        self.patient_label.setText(
            f"Bệnh nhân: "
            f"{self.appointment.get('patient_name', 'Chưa có thông tin')} | "
            f"Mã bệnh nhân: "
            f"{self.appointment.get('patient_code', 'Chưa có')} | "
            f"Mã lịch khám: {appointment_id or 'Chưa có'}"
        )

        self.clear_form()
        self.load_intake()

    def get_appointment_id(self):
        if not self.appointment:
            return None

        return (
            self.appointment.get("appointment_id")
            or self.appointment.get("id")
        )

    def clear_form(self):
        self.temperature_input.clear()
        self.blood_pressure_input.clear()
        self.note_input.clear()
        self.status_combo.setCurrentIndex(0)

    def load_intake(self):
        appointment_id = self.get_appointment_id()

        if not appointment_id:
            return

        self.reload_button.setEnabled(False)

        try:
            result = self.controller.get_intake(appointment_id)

            if not isinstance(result, dict) or not result.get("success"):
                message = (
                    result.get("message", "Không tải được thông tin.")
                    if isinstance(result, dict)
                    else "Phản hồi từ Server không hợp lệ."
                )
                QMessageBox.warning(
                    self, "Không tải được dữ liệu", message
                )
                return

            data = result.get("data") or {}

            self.temperature_input.setText(
                str(data.get("temperature") or "")
            )

            self.blood_pressure_input.setText(
                str(data.get("blood_pressure") or "")
            )

            self.note_input.setPlainText(
                str(data.get("initial_note") or "")
            )

            current_status = str(
                data.get("preparation_status") or "NOT_STARTED"
            ).upper()

            index = self.status_combo.findData(current_status)

            if index >= 0:
                self.status_combo.setCurrentIndex(index)

        except Exception as error:
            QMessageBox.warning(
                self,
                "Lỗi",
                f"Không thể tải thông tin tiếp nhận: {error}"
            )

        finally:
            self.reload_button.setEnabled(True)

    def save_intake(self):
        appointment_id = self.get_appointment_id()

        if not appointment_id:
            QMessageBox.warning(
                self,
                "Thông báo",
                "Vui lòng chọn bệnh nhân trước."
            )
            return

        temperature = self.temperature_input.text().strip()
        blood_pressure = self.blood_pressure_input.text().strip()
        initial_note = self.note_input.toPlainText().strip()

        if not temperature and not blood_pressure:
            QMessageBox.warning(
                self,
                "Thiếu thông tin",
                "Vui lòng nhập ít nhất một chỉ số sinh hiệu."
            )
            return

        if not initial_note:
            QMessageBox.warning(
                self,
                "Thiếu thông tin",
                "Vui lòng nhập ghi chú ban đầu."
            )
            return

        self.save_button.setEnabled(False)

        try:
            result = self.controller.save_intake(
                appointment_id,
                temperature,
                blood_pressure,
                initial_note
            )

            if isinstance(result, dict) and result.get("success"):
                QMessageBox.information(
                    self,
                    "Thành công",
                    "Đã lưu thông tin ban đầu của bệnh nhân."
                )
                self.load_intake()
            else:
                message = (
                    result.get("message", "Không thể lưu thông tin.")
                    if isinstance(result, dict)
                    else "Phản hồi từ Server không hợp lệ."
                )
                QMessageBox.warning(
                    self, "Không thể lưu", message
                )

        except Exception as error:
            QMessageBox.warning(
                self,
                "Lỗi",
                f"Lỗi lưu thông tin: {error}"
            )

        finally:
            self.save_button.setEnabled(True)

    def update_status(self):
        appointment_id = self.get_appointment_id()

        if not appointment_id:
            QMessageBox.warning(
                self,
                "Thông báo",
                "Vui lòng chọn bệnh nhân trước."
            )
            return

        status = self.status_combo.currentData()

        if status not in {
            "NOT_STARTED",
            "IN_PROGRESS",
            "COMPLETED"
        }:
            QMessageBox.warning(
                self,
                "Trạng thái không hợp lệ",
                "Vui lòng chọn trạng thái chuẩn bị hợp lệ."
            )
            return

        self.status_button.setEnabled(False)

        try:
            result = self.controller.update_status(
                appointment_id,
                status
            )

            if isinstance(result, dict) and result.get("success"):
                QMessageBox.information(
                    self,
                    "Thành công",
                    "Đã cập nhật trạng thái chuẩn bị khám."
                )
            else:
                message = (
                    result.get("message", "Không thể cập nhật.")
                    if isinstance(result, dict)
                    else "Phản hồi từ Server không hợp lệ."
                )
                QMessageBox.warning(
                    self, "Lỗi cập nhật", message
                )

        except Exception as error:
            QMessageBox.warning(
                self,
                "Lỗi",
                f"Không thể cập nhật trạng thái: {error}"
            )

        finally:
            self.status_button.setEnabled(True)
