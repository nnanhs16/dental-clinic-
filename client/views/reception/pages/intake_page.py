
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QLineEdit,
    QTextEdit,
    QMessageBox,
    QGroupBox,
    QFormLayout,
)
from PySide6.QtCore import Qt


class IntakePage(QWidget):
    def __init__(self, intake_controller=None):
        super().__init__()

        self.controller = intake_controller
        self.appointment_controller = None
        self.rows = []

        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(14)

        title = QLabel("Tiếp nhận bệnh nhân")
        title.setStyleSheet(
            "font-size:22px;font-weight:700;color:#172B4D;"
        )
        root.addWidget(title)

        hint = QLabel(
            "Chọn lịch hẹn đã xác nhận để ghi nhận bệnh nhân đến phòng khám."
        )
        hint.setStyleSheet("color:#64748B;font-size:13px;")
        root.addWidget(hint)

        # Danh sách lịch hẹn
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([
            "Mã lịch",
            "Mã bệnh nhân",
            "Bệnh nhân",
            "Dịch vụ",
            "Thời gian",
            "Trạng thái",
        ])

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
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.itemSelectionChanged.connect(
            self._show_selected_info
        )

        root.addWidget(self.table, 3)

        # Thông tin lịch được chọn
        self.selected_info = QLabel(
            "Chưa chọn lịch hẹn."
        )
        self.selected_info.setWordWrap(True)
        self.selected_info.setStyleSheet(
            "padding:10px;background:#EFF6FF;"
            "border-radius:6px;color:#1E40AF;"
        )
        root.addWidget(self.selected_info)

        # Form tiếp nhận
        group = QGroupBox("Thông tin tiếp nhận")
        form = QFormLayout(group)

        self.temperature = QLineEdit()
        self.temperature.setPlaceholderText("Ví dụ: 36.5")

        self.pressure = QLineEdit()
        self.pressure.setPlaceholderText("Ví dụ: 120/80")

        self.note = QTextEdit()
        self.note.setPlaceholderText(
            "Nhập ghi chú ban đầu nếu có..."
        )
        self.note.setMaximumHeight(90)

        form.addRow("Nhiệt độ (°C):", self.temperature)
        form.addRow("Huyết áp (mmHg):", self.pressure)
        form.addRow("Ghi chú ban đầu:", self.note)

        root.addWidget(group)

        # Nút chức năng
        actions = QHBoxLayout()

        self.refresh_btn = QPushButton("Tải lịch hẹn")
        self.checkin_btn = QPushButton(
            "Xác nhận bệnh nhân đến"
        )

        self.refresh_btn.clicked.connect(self.load_data)
        self.checkin_btn.clicked.connect(self.check_in)

        self.checkin_btn.setStyleSheet(
            "background-color:#16A36A;color:white;"
            "font-weight:600;padding:10px 18px;border-radius:6px;"
        )

        actions.addWidget(self.refresh_btn)
        actions.addWidget(self.checkin_btn)
        actions.addStretch()

        root.addLayout(actions)

        self.message = QLabel("")
        self.message.setStyleSheet("color:#64748B;")
        root.addWidget(self.message)

    def load_data(self):
        if self.appointment_controller is None:
            self.message.setText(
                "Chưa kết nối bộ điều khiển lịch hẹn."
            )
            return

        result = self.appointment_controller.get_appointments()

        if not result or not result.get("success"):
            self.message.setText(
                (result or {}).get(
                    "message",
                    "Không tải được lịch hẹn."
                )
            )
            return

        data = result.get("data") or []

        self.rows = [
            item for item in data
            if str(item.get("status", "")).upper()
            in ("CONFIRMED", "CHECKED_IN")
        ]

        self.table.setRowCount(0)

        for row_index, appointment in enumerate(self.rows):
            self.table.insertRow(row_index)

            values = [
                appointment.get(
                    "appointment_id",
                    appointment.get("id", "")
                ),
                appointment.get("patient_code", ""),
                appointment.get("patient_name", ""),
                appointment.get("service_name", ""),
                appointment.get("appointment_datetime", ""),
                appointment.get("status", ""),
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value or ""))
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )
                self.table.setItem(row_index, column, item)

        self.selected_info.setText("Chưa chọn lịch hẹn.")

        self.message.setText(
            f"Có {len(self.rows)} lịch hẹn phù hợp."
        )

    def _show_selected_info(self):
        selected = self.table.selectionModel().selectedRows()

        if not selected:
            self.selected_info.setText("Chưa chọn lịch hẹn.")
            return

        appointment = self.rows[selected[0].row()]

        self.selected_info.setText(
            f"Mã lịch: {appointment.get('appointment_id', appointment.get('id', ''))}"
            f" | Bệnh nhân: {appointment.get('patient_name', '')}"
            f" | Trạng thái: {appointment.get('status', '')}"
        )

    def check_in(self):
        if self.controller is None:
            QMessageBox.warning(
                self,
                "Lỗi",
                "Chưa kết nối IntakeController."
            )
            return

        selected = self.table.selectionModel().selectedRows()

        if not selected:
            QMessageBox.information(
                self,
                "Thông báo",
                "Vui lòng chọn lịch hẹn cần tiếp nhận."
            )
            return

        appointment = self.rows[selected[0].row()]

        status = str(
            appointment.get("status", "")
        ).upper()

        if status not in ("CONFIRMED", "CHECKED_IN"):
            QMessageBox.warning(
                self,
                "Không thể tiếp nhận",
                "Chỉ tiếp nhận lịch đã xác nhận."
            )
            return

        appointment_id = appointment.get(
            "appointment_id",
            appointment.get("id")
        )

        confirm = QMessageBox.question(
            self,
            "Xác nhận tiếp nhận",
            f"Bạn có chắc muốn tiếp nhận bệnh nhân "
            f"{appointment.get('patient_name', '')}?"
        )

        if confirm != QMessageBox.StandardButton.Yes:
            return

        result = self.controller.check_in(
            appointment_id,
            self.temperature.text(),
            self.pressure.text(),
            self.note.toPlainText(),
        )

        if result and result.get("success"):
            QMessageBox.information(
                self,
                "Thành công",
                result.get(
                    "message",
                    "Đã ghi nhận bệnh nhân đến phòng khám."
                )
            )

            self.temperature.clear()
            self.pressure.clear()
            self.note.clear()

            self.load_data()

        else:
            QMessageBox.warning(
                self,
                "Không thành công",
                (result or {}).get(
                    "message",
                    "Có lỗi xảy ra khi tiếp nhận bệnh nhân."
                )
            )
