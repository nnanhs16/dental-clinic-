
from PySide6.QtWidgets import (
    QHBoxLayout,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QComboBox,
    QWidget,
)

from client.views.base.base_page import BasePage
from client.views.doctor.dashboard_page import text_value


class AppointmentsPage(BasePage):
    """Màn hình xem và quản lý lịch hẹn của bác sĩ."""

    def __init__(self, controller, parent=None):
        super().__init__(
            "Lịch khám",
            "Danh sách lịch hẹn được server trả về cho phiên đăng nhập hiện tại.",
            parent,
        )

        self.controller = controller

        # Thanh công cụ
        bar = QHBoxLayout()

        refresh_button = QPushButton("Làm mới")
        refresh_button.clicked.connect(self.load_data)

        bar.addStretch()
        bar.addWidget(refresh_button)

        self.add_layout(bar)

        # Bảng lịch hẹn
        self.table = QTableWidget(0, 6)

        self.table.setHorizontalHeaderLabels([
            "Mã lịch",
            "Bệnh nhân",
            "Dịch vụ",
            "Ngày giờ",
            "Trạng thái",
            "Thao tác",
        ])

        self.table.horizontalHeader().setStretchLastSection(True)

        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.add_content(self.table)

        self.load_data()

    def load_data(self):
        """Lấy danh sách lịch hẹn từ Controller."""

        result = self.controller.get_appointments()

        if not result["success"]:
            QMessageBox.warning(
                self,
                "Lịch khám",
                result["message"],
            )
            return

        data = result["data"]

        self.table.setRowCount(len(data))

        for row, appointment in enumerate(data):
            appointment = (
                appointment
                if isinstance(appointment, dict)
                else {}
            )

            appointment_id = (
                appointment.get("id")
                or appointment.get("appointment_id")
            )

            patient_name = (
                appointment.get("patient_name")
                or appointment.get("patient")
                or appointment.get("patient_id")
            )

            service_name = (
                appointment.get("service_name")
                or appointment.get("service")
            )

            appointment_datetime = (
                appointment.get("appointment_datetime")
                or appointment.get("date_time")
                or appointment.get("date")
            )

            status = appointment.get("status")

            values = [
                appointment_id,
                patient_name,
                service_name,
                appointment_datetime,
                status,
            ]

            # Hiển thị thông tin lịch hẹn
            for column, value in enumerate(values):
                cell = QTableWidgetItem(text_value(value))
                self.table.setItem(row, column, cell)

            # Combobox chọn trạng thái
            status_combo = QComboBox()

            status_combo.addItems([
                "CONFIRMED",
                "COMPLETED",
                "CANCELLED",
            ])

            current_status = text_value(status).upper()

            index = status_combo.findText(current_status)

            if index >= 0:
                status_combo.setCurrentIndex(index)

            # Nút cập nhật
            update_button = QPushButton("Cập nhật")

            update_button.clicked.connect(
                lambda checked=False,
                aid=appointment_id,
                combo=status_combo:
                    self.update_status(aid, combo.currentText())
            )

            # Widget chứa combobox và nút
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)

            action_layout.setContentsMargins(4, 2, 4, 2)
            action_layout.addWidget(status_combo)
            action_layout.addWidget(update_button)

            self.table.setCellWidget(
                row,
                5,
                action_widget,
            )

        self.table.resizeColumnsToContents()

    def update_status(self, appointment_id, status):
        """Gửi yêu cầu cập nhật trạng thái lịch hẹn."""

        if not appointment_id:
            QMessageBox.warning(
                self,
                "Lịch khám",
                "Không tìm thấy mã lịch hẹn.",
            )
            return

        result = self.controller.update_appointment_status(
            appointment_id,
            status,
        )

        if result["success"]:
            QMessageBox.information(
                self,
                "Lịch khám",
                "Cập nhật trạng thái lịch hẹn thành công.",
            )

            self.load_data()

        else:
            QMessageBox.warning(
                self,
                "Lịch khám",
                result["message"],
            )
