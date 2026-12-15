from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QDateEdit, QMessageBox
)
from PySide6.QtCore import QDate, Qt, Signal


class NursePatientPage(QWidget):
    """Danh sách bệnh nhân có lịch khám được phân công cho Nurse."""

    preparation_requested = Signal(object)

    HEADERS = [
        "Mã lịch",
        "Mã bệnh nhân",
        "Bệnh nhân",
        "Lý do khám",
        "Dịch vụ",
        "Thời gian",
        "Bác sĩ",
        "Trạng thái tiếp nhận",
        "Trạng thái chuẩn bị",
    ]

    APPOINTMENT_STATUS = {
        "PENDING": "Chờ xác nhận",
        "WAITING": "Chờ tiếp nhận",
        "CONFIRMED": "Đã xác nhận",
        "CHECKED_IN": "Đã tiếp nhận",
        "COMPLETED": "Đã hoàn thành",
        "CANCELLED": "Đã hủy",
        "NO_SHOW": "Không đến"
    }

    PREPARATION_STATUS = {
        "NOT_STARTED": "Chưa chuẩn bị",
        "IN_PROGRESS": "Đang chuẩn bị",
        "COMPLETED": "Đã chuẩn bị"
    }

    def __init__(self, controller):
        super().__init__()

        self.controller = controller
        self.appointments = []

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        title = QLabel("Danh sách bệnh nhân sắp khám")
        title.setStyleSheet(
            "font-size: 22px; font-weight: bold;"
        )
        layout.addWidget(title)

        # Bộ lọc ngày khám
        filters = QHBoxLayout()
        filters.addWidget(QLabel("Ngày khám:"))

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("dd/MM/yyyy")
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setMinimumWidth(130)

        self.refresh_button = QPushButton("Tải danh sách")
        self.refresh_button.clicked.connect(self.load_data)

        filters.addWidget(self.date_input)
        filters.addWidget(self.refresh_button)
        filters.addStretch()
        layout.addLayout(filters)

        # Bảng lịch khám
        self.table = QTableWidget(0, len(self.HEADERS))
        self.table.setHorizontalHeaderLabels(self.HEADERS)
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        header.setStretchLastSection(True)
        self.table.itemSelectionChanged.connect(
            self.update_action_buttons
        )
        layout.addWidget(self.table)

        # Thao tác trên bệnh nhân đang được chọn
        actions = QHBoxLayout()
        self.preparation_button = QPushButton("Chuẩn bị khám")
        self.preparation_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.preparation_button.setEnabled(False)
        self.preparation_button.clicked.connect(
            self.request_preparation
        )
        self.preparation_button.setStyleSheet(
            "QPushButton { background-color: #29496F; color: white; "
            "border: 1px solid #29496F; border-radius: 8px; "
            "padding: 10px 18px; font-weight: 600; }"
            "QPushButton:hover { background-color: #365B87; }"
            "QPushButton:disabled { background-color: #AAB6C5; "
            "border-color: #AAB6C5; color: #F5F5F5; }"
        )
        actions.addWidget(self.preparation_button)
        actions.addStretch()
        layout.addLayout(actions)

        # Trạng thái và hướng dẫn
        self.status_label = QLabel(
            "Chọn một bệnh nhân rồi nhấn Chuẩn bị khám."
        )
        self.status_label.setStyleSheet(
            "color: #555; font-size: 13px;"
        )
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        self.load_data()

    @staticmethod
    def format_appointment_status(status):
        status = str(status or "").upper()
        return NursePatientPage.APPOINTMENT_STATUS.get(
            status, status or "Chưa có"
        )

    @staticmethod
    def format_preparation_status(status):
        status = str(status or "NOT_STARTED").upper()
        return NursePatientPage.PREPARATION_STATUS.get(
            status, status
        )

    @staticmethod
    def display_datetime(value):
        if not value:
            return ""

        # MySQL datetime có thể trả về chuỗi hoặc datetime object.
        value = str(value).replace("T", " ")
        if "." in value:
            value = value.split(".", 1)[0]

        return value

    def load_data(self):
        selected_date = self.date_input.date().toString(
            "yyyy-MM-dd"
        )

        self.refresh_button.setEnabled(False)
        self.preparation_button.setEnabled(False)
        self.table.setRowCount(0)
        self.appointments = []
        self.status_label.setText("Đang tải danh sách bệnh nhân...")

        try:
            result = self.controller.get_appointments(
                date=selected_date
            )

            if not isinstance(result, dict) or not result.get("success"):
                message = (
                    result.get("message", "Không tải được danh sách.")
                    if isinstance(result, dict)
                    else "Phản hồi từ Server không hợp lệ."
                )
                self.status_label.setText(message)
                return

            appointments = result.get("data") or []
            print("\n========== NURSE DEBUG ==========")
            print("Ngày truy vấn:", selected_date)
            print("Kết quả:", result)
            print("Số lịch:", len(appointments) if isinstance(appointments, list) else "Không phải list")

            if isinstance(appointments, list) and appointments:
                print("Các key của lịch đầu tiên:", appointments[0].keys())
                print("Lịch đầu tiên:", appointments[0])

            print("================================\n")
            if not isinstance(appointments, list):
                appointments = []

            self.appointments = appointments
            self.table.setRowCount(len(appointments))

            for row, appointment in enumerate(appointments):
                values = [
                    appointment.get("appointment_id")
                    or appointment.get("id", ""),
                    appointment.get("patient_code", ""),
                    appointment.get("patient_name", ""),
                    appointment.get("reason", ""),
                    appointment.get("service_name", ""),
                    self.display_datetime(
                        appointment.get("appointment_datetime")
                    ),
                    appointment.get("doctor_name", ""),
                    self.format_appointment_status(
                        appointment.get("status")
                    ),
                    self.format_preparation_status(
                        appointment.get("preparation_status")
                    )
                ]

                for column, value in enumerate(values):
                    item = QTableWidgetItem(str(value or ""))
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignVCenter
                    )

                    if column == 0:
                        item.setData(
                            Qt.ItemDataRole.UserRole,
                            appointment
                        )

                    self.table.setItem(row, column, item)

            self.status_label.setText(
                f"Có {len(appointments)} lịch khám được phân công "
                f"trong ngày {self.date_input.date().toString('dd/MM/yyyy')}. "
                "Chọn một bệnh nhân rồi nhấn Chuẩn bị khám."
            )

        except Exception as error:
            self.status_label.setText(
                f"Lỗi tải danh sách: {error}"
            )

        finally:
            self.refresh_button.setEnabled(True)
            self.update_action_buttons()

    def update_action_buttons(self):
        has_selection = bool(
            self.table.selectionModel()
            and self.table.selectionModel().selectedRows()
        )
        self.preparation_button.setEnabled(has_selection)

    def request_preparation(self):
        appointment = self.get_selected_appointment()
        if appointment:
            self.preparation_requested.emit(appointment)

    def get_selected_appointment(self):
        rows = self.table.selectionModel().selectedRows()

        if not rows:
            QMessageBox.information(
                self,
                "Thông báo",
                "Vui lòng chọn một bệnh nhân."
            )
            return None

        row = rows[0].row()
        if row < 0 or row >= len(self.appointments):
            return None

        return self.appointments[row]
