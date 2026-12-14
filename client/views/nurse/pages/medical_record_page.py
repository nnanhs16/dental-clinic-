
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QGroupBox,
    QFormLayout, QTextEdit, QMessageBox,
    QTabWidget
)


class NurseMedicalRecordPage(QWidget):

    def __init__(self, controller):
        super().__init__()

        self.controller = controller
        self.appointment = None

        self.setup_ui()

    def setup_ui(self):
        root = QVBoxLayout(self)

        title = QLabel("Hồ sơ khám và chỉ định bác sĩ")
        title.setStyleSheet(
            "font-size:22px;font-weight:bold;"
        )
        root.addWidget(title)

        self.patient_label = QLabel("Chưa chọn bệnh nhân")
        self.patient_label.setStyleSheet(
            "font-size:15px;font-weight:bold;color:#2563eb;"
        )
        root.addWidget(self.patient_label)

        self.tabs = QTabWidget()

        # Tab hồ sơ khám
        record_tab = QWidget()
        record_layout = QVBoxLayout(record_tab)

        record_group = QGroupBox("Thông tin hồ sơ khám")
        record_form = QFormLayout(record_group)

        self.service_label = QLabel("-")
        self.date_label = QLabel("-")
        self.doctor_label = QLabel("-")
        self.follow_up_label = QLabel("-")

        record_form.addRow("Dịch vụ:", self.service_label)
        record_form.addRow("Ngày khám:", self.date_label)
        record_form.addRow("Bác sĩ:", self.doctor_label)
        record_form.addRow("Ngày tái khám:", self.follow_up_label)

        record_layout.addWidget(record_group)

        self.diagnosis_text = self.create_readonly_text()
        self.result_text = self.create_readonly_text()
        self.treatment_text = self.create_readonly_text()

        record_layout.addWidget(QLabel("Chẩn đoán"))
        record_layout.addWidget(self.diagnosis_text)

        record_layout.addWidget(QLabel("Kết quả khám"))
        record_layout.addWidget(self.result_text)

        record_layout.addWidget(QLabel("Phương pháp điều trị"))
        record_layout.addWidget(self.treatment_text)

        # Tab chỉ định
        instruction_tab = QWidget()
        instruction_layout = QVBoxLayout(instruction_tab)

        instruction_layout.addWidget(
            QLabel("Chỉ định và hướng dẫn của bác sĩ")
        )

        self.instruction_text = self.create_readonly_text()
        instruction_layout.addWidget(self.instruction_text)

        self.tabs.addTab(record_tab, "Hồ sơ khám")
        self.tabs.addTab(instruction_tab, "Chỉ định bác sĩ")

        root.addWidget(self.tabs)

        bottom = QHBoxLayout()

        self.message_label = QLabel("")
        bottom.addWidget(self.message_label)

        bottom.addStretch()

        back_button = QPushButton("Quay lại danh sách")
        back_button.clicked.connect(self.go_back)

        bottom.addWidget(back_button)
        root.addLayout(bottom)

        self.back_callback = None

    @staticmethod
    def create_readonly_text():
        widget = QTextEdit()
        widget.setReadOnly(True)
        widget.setMinimumHeight(90)
        return widget

    def set_back_callback(self, callback):
        self.back_callback = callback

    def set_appointment(self, appointment):
        self.appointment = appointment or {}

        appointment_id = self.appointment.get(
            "appointment_id",
            self.appointment.get("id")
        )

        patient_name = self.appointment.get(
            "patient_name", "Không rõ"
        )

        self.patient_label.setText(
            f"Bệnh nhân: {patient_name} | "
            f"Mã lịch: {appointment_id}"
        )

        self.load_data()

    def load_data(self):
        if not self.appointment:
            return

        appointment_id = self.appointment.get(
            "appointment_id",
            self.appointment.get("id")
        )

        record_result = self.controller.get_medical_record(
            appointment_id
        )

        instruction_result = self.controller.get_doctor_instructions(
            appointment_id
        )


        if record_result.get("success"):
            record = record_result.get("data") or {}

            self.service_label.setText(
                str(record.get("service_name") or "-")
            )

            self.date_label.setText(
                str(record.get("examination_date") or "-")
            )

            self.doctor_label.setText(
                str(record.get("doctor_name") or "-")
            )

            self.follow_up_label.setText(
                str(record.get("follow_up_date") or "Chưa có")
            )

            self.diagnosis_text.setPlainText(
                str(record.get("diagnosis") or "Bác sĩ chưa lập chẩn đoán.")
            )

            self.result_text.setPlainText(
                str(record.get("result") or "Bác sĩ chưa ghi nhận kết quả.")
            )

            self.treatment_text.setPlainText(
                str(record.get("treatment") or "Bác sĩ chưa ghi nhận phương pháp điều trị.")
            )
        else:
            self.clear_record()
            self.message_label.setText(
                record_result.get("message", "Không tải được dữ liệu.")
            )

        if instruction_result.get("success"):
            instruction = instruction_result.get("data") or {}

            content = (
                instruction.get("treatment")
                or instruction.get("instructions")
                or instruction.get("doctor_instructions")
                or instruction.get("result")
                or ""
            )

            self.instruction_text.setPlainText(
                str(content or "Bác sĩ chưa ghi nhận chỉ định.")
            )
        else:
            self.instruction_text.setPlainText(
                instruction_result.get(
                    "message",
                    "Không tải được chỉ định bác sĩ."
                )
            )

    def clear_record(self):
        self.service_label.setText("-")
        self.date_label.setText("-")
        self.doctor_label.setText("-")
        self.follow_up_label.setText("-")

        self.diagnosis_text.clear()
        self.result_text.clear()
        self.treatment_text.clear()

    def go_back(self):
        if self.back_callback:
            self.back_callback()
